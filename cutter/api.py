"""REST API under /api/v1 (functional design, chapter 11). The UI is a client
of these same endpoints.

Conventions from the Delpher Uitsnijder: JSON errors {"fout": …} with a fixed
"code" the UI translates, X-Robots-Tag: noindex, 201 on creating, and a GET
never costs money and never changes anything.
"""

import errno
import hashlib
import json
import math
import re
from datetime import date
from functools import partial
from urllib.parse import quote

from flask import Blueprint, Response, current_app, g, jsonify, request, session
from PIL import Image, UnidentifiedImageError
from werkzeug.exceptions import HTTPException

from . import __version__, changelog as changelog_parser, concept, export, i18n, invoer, lokaal, origineel, weergave
from .cache import FetchError
from .commons import CommonsError, public as public_file
from .config import ROOT_DIR
from .detectie.basis import DetectionError
from .openapi import openapi_spec
from .ids import QID, require_mid, require_qid
from .slot import LockTimeout
from .verbruik import kind_of

api = Blueprint("api", __name__, url_prefix="/api/v1")

IMAGE_DEFAULT_WIDTH = 1280


@api.after_request
def _no_indexing(response):
    """Search engines and crawlers have no business in the API."""
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


def _client():
    return current_app.extensions["commons"]


def _service():
    return current_app.extensions["detectiedienst"]


def _descriptions():
    return current_app.extensions["beschrijvingsdienst"]


def _user():
    """The logged-in Commons user (phase 2: OAuth). Until then, in debug mode
    only, LOKALE_GEBRUIKER stands in for a login, so live mode can be tried
    locally; on a server (no debug) it is ignored."""
    # Phase 2: the user OAuth puts in the session. Nothing sets it yet, so it is not
    # read: a forged session cookie must never count as a login.
    return (current_app.debug and current_app.config.get("LOKALE_GEBRUIKER")) or None


def _allowed_users():
    """The access list: the allowed users and the first administrators."""
    return set(current_app.config["TOEGESTANE_GEBRUIKERS"]) | set(current_app.config["BEHEERDERS_START"])


def _text_field(body, key, message, strip=False):
    """A required, non-empty text in the body (with `strip`: not only spaces); 400 with `message` otherwise."""
    value = body.get(key)
    if not isinstance(value, str) or not (value.strip() if strip else value):
        raise DetectionError(message, status=400, code="invalid_body")
    return value


def _optional_text(body, *keys):
    """Optional texts in the body (missing, null or "" are fine); 400 for anything else
    (a number, a list, an object), before it reaches code that expects a text."""
    for key in keys:
        value = body.get(key)
        if value is not None and not isinstance(value, str):
            raise DetectionError(f"'{key}' is een tekst.", status=400, code="invalid_body")


def _check_mid(mid):
    require_mid(mid)


def _require_paid_access(paid):
    """Paid calls only for logged-in users on the access list (8.3). In dummy
    mode nothing is paid, so nothing is checked."""
    if not paid:
        return
    user = _user()
    if not user:
        raise DetectionError("Log in met je Commons-account om betaalde aanroepen te doen.", status=401, code="login_required")
    if user not in _allowed_users():
        raise DetectionError(
            "Je staat niet op de toegangslijst voor betaalde aanroepen. Vraag toegang aan.", status=403, code="not_on_access_list"
        )


def _require_trusted_user():
    """On a server (not in debug mode): only for a logged-in user on the access list.
    For what concerns everybody (the usage log with user names, emptying the whole
    trash) until OAuth separates users (phase 2). Locally nothing changes."""
    if current_app.debug or current_app.testing:
        return
    user = _user()
    if not user or user not in _allowed_users():
        raise DetectionError("Alleen voor ingelogde gebruikers op de toegangslijst.", status=403, code="not_on_access_list")


def _file(mid):
    return _client().load_file({"pageid": require_mid(mid)})


def _page_file(mid, n):
    file = _file(mid)
    _client().page_ref(file, n)
    return file


def _body():
    """The JSON body, with every text in it cleaned (invoer.py, backlog 18d): no control,
    invisible or emoji characters; 400 `input_too_long` when a text is over its limit."""
    if "cc_body" not in g:
        body = request.get_json(silent=True)
        g.cc_body = _clean(body) if isinstance(body, dict) else {}
    return g.cc_body


def _clean(value, key=None):
    try:
        return invoer.clean_value(value, key)
    except invoer.TooLong as exc:
        raise DetectionError(str(exc), status=400, code="input_too_long") from exc


def _text_arg(name):
    """A text from the query string, cleaned as a body text of the same name."""
    value = request.args.get(name)
    return _clean(value, name) if value is not None else None


@api.before_request
def _same_site_only():
    """A request that changes something (or costs money) only from the app's own
    pages: another website cannot make the browser POST, PATCH or DELETE here
    (CSRF). Browsers send Origin and Sec-Fetch-Site; scripts and tests may send
    neither. A body must be JSON."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None
    if request.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
        raise DetectionError("Alleen vanaf de eigen pagina's van de app.", status=403, code="cross_site")
    origin = request.headers.get("Origin")
    if origin and origin != request.host_url.rstrip("/"):
        raise DetectionError("Alleen vanaf de eigen pagina's van de app.", status=403, code="cross_site")
    if request.content_length and not request.is_json:
        raise DetectionError("Stuur de gegevens als JSON (Content-Type: application/json).", status=415, code="not_json")
    return None




# -- Errors -------------------------------------------------------------------------------


@api.errorhandler(CommonsError)
def _commons_error(exc):
    return jsonify({"fout": exc.message, "code": exc.code}), exc.status


def _budget():
    """The budget for an error answer; an error answer never fails on it (None then)."""
    try:
        return _service().verbruik.status(_user())
    except Exception:  # noqa: BLE001 - the error itself matters more
        current_app.logger.exception("Budget not available for an error answer")
        return None


@api.errorhandler(DetectionError)
def _detection_error(exc):
    return jsonify({"fout": exc.message, "code": exc.code, "opnieuw": exc.retry, "budget": _budget()}), exc.status


@api.errorhandler(LockTimeout)
def _lock_timeout(exc):
    """The object stores stay locked too long (another worker or the cleanup is stuck)."""
    current_app.logger.warning("Store lock timeout: %s", exc)
    return jsonify({"fout": "De opslag is bezet door een andere bewerking (bijv. het opruimen). Probeer het zo opnieuw.", "code": "store_busy", "opnieuw": True}), 503


@api.errorhandler(Image.DecompressionBombError)
def _image_too_large(exc):
    return jsonify({"fout": "De afbeelding is te groot om veilig te openen.", "code": "too_large"}), 413


@api.errorhandler(UnidentifiedImageError)
def _bad_image(exc):
    current_app.logger.warning("Unreadable image: %s", exc)
    return jsonify({"fout": "Een afbeelding is beschadigd of onvolledig en kan niet gelezen worden.", "code": "bad_image"}), 502


@api.errorhandler(OSError)
def _os_error(exc):
    """A full disk gets its own answer (507); any other OSError is an internal error."""
    if getattr(exc, "errno", None) in (errno.ENOSPC, getattr(errno, "EDQUOT", errno.ENOSPC)):
        current_app.logger.error("Disk full: %s", exc)
        return jsonify({"fout": "De schijf is vol: er kan niets worden opgeslagen. Maak ruimte vrij (bijv. met opruimen) en probeer het opnieuw.", "code": "disk_full"}), 507
    return _internal_error(exc)


@api.errorhandler(Exception)
def _internal_error(exc):
    """Anything unforeseen: logged with its stack trace, and a JSON answer in the API's own
    shape instead of an HTML page with a trace. HTTP errors (404, 405, 413 …) stay themselves."""
    if isinstance(exc, HTTPException):
        return exc
    current_app.logger.exception("Unexpected error in %s %s", request.method, request.path)
    return jsonify({"fout": "Er ging iets mis in de server. Probeer het opnieuw; blijft het misgaan, meld het dan.", "code": "internal_error"}), 500


@api.errorhandler(PermissionError)
def _permission_error(exc):
    """A file or folder of the output that something else keeps open (Windows: an Explorer
    window, a file watcher): say so, instead of a bare 500 ("Something went wrong", Olaf)."""
    current_app.logger.warning("Output in use: %s", exc)
    return jsonify({"fout": "Een bestand of map van de app is in gebruik (een Verkenner-venster of een ander programma?). Sluit dat en probeer het opnieuw.", "code": "files_in_use", "detail": str(exc)}), 409


@api.errorhandler(FetchError)
def _fetch_error(exc):
    current_app.logger.warning("Commons fetch failed: %s", exc)
    return jsonify({"fout": "Commons is traag of onbereikbaar. Probeer het opnieuw.", "code": "commons_unreachable", "detail": str(exc)}), 502


@api.app_errorhandler(404)
def _not_found(exc):
    if request.path.startswith("/api/"):
        return jsonify({"fout": "Deze bron bestaat niet in de API. Zie /api/v1/openapi.json.", "code": "not_found"}), 404
    return exc


@api.app_errorhandler(413)
def _request_too_large(exc):
    if request.path.startswith("/api/"):
        return jsonify({"fout": "Het verzoek is te groot.", "code": "too_large"}), 413
    return exc


@api.app_errorhandler(405)
def _method_not_allowed(exc):
    if request.path.startswith("/api/"):
        response = jsonify({"fout": f"Methode {request.method} is hier niet toegestaan.", "code": "method_not_allowed"})
        response.status_code = 405
        response.headers["Allow"] = ", ".join(exc.valid_methods or [])
        return response
    return exc


# -- Files and pages ------------------------------------------------------------------------


def _file_resource(file):
    public = public_file(file)
    public["pagina_lijst"] = [
        {"n": n, "afbeelding_url": f"/api/v1/bestand/{file['mid']}/pagina/{n}/afbeelding?w=120"} for n in range(1, file["paginas"] + 1)
    ]
    return public


@api.get("/bestand")
def find_file():
    """Normalise the input (url, titel or mid) and return the file."""
    text = request.args.get("url") or request.args.get("titel") or request.args.get("mid")
    if not text:
        raise CommonsError("Geef url=…, titel=… of mid=… mee.", code="empty_input")
    return jsonify(_file_resource(_client().load_file(text)))


@api.get("/bestand/<mid>")
def get_file(mid):
    return jsonify(_file_resource(_file(mid)))


@api.get("/bestand/<mid>/pagina/<int:n>/origineel")
def original_data(mid, n):
    """Depicts and captions for the whole image (9.7): what Commons has, the proposals of
    this app and the draft so far. Free; Wikidata lookups for the terms happen per term."""
    return jsonify(origineel.gather(_service(), _page_file(mid, n), n))


@api.put("/bestand/<mid>/pagina/<int:n>/origineel")
def original_draft(mid, n):
    """Keep the choices of the window as a draft (9.7). Free; nothing changes on Commons."""
    file = _page_file(mid, n)
    return jsonify({"concept": origineel.save_draft(_service(), file, n, _body())})


@api.post("/bestand/<mid>/opnieuw-lezen")
def read_file_again(mid):
    """Read the file from Commons again instead of from the cache (which keeps it a day),
    e.g. after adding a caption or depicts there. Free; only reads Commons."""
    with _client().fresh():
        return jsonify(_file_resource(_file(mid)))


@api.get("/bestand/<mid>/pagina/<int:n>")
def get_page(mid, n):
    """Page size, objects, and how many regions Commons has (7.5)."""
    file = _page_file(mid, n)
    page = _client().load_page(file, n)
    objects = [_service().public(file, n, o) for o in _service().page_objects(file, n)]
    trashed = {}
    for o in _service()._load_store(file, n)["prullenbak"]:
        if o.get("zoekterm"):
            trashed[o["zoekterm"]] = trashed.get(o["zoekterm"], 0) + 1
    return jsonify(
        {
            **page,
            "mid": file["mid"],
            "afbeelding_url": f"/api/v1/bestand/{file['mid']}/pagina/{n}/afbeelding",
            "regio_aantal": file["regio_aantal"] if n == 1 else 0,
            "notitie_aantal": file["notitie_aantal"] if n == 1 else 0,
            "objecten": objects,
            # Per search term: how many objects of this page are in the trash.
            "prullenbak_termen": trashed,
            # Copies of an unreadable objecten.json kept aside (the page was read as empty).
            "beschadigd": _service().damaged_copies(file, n),
        }
    )


@api.get("/bestand/<mid>/pagina/<int:n>/afbeelding")
def get_page_image(mid, n):
    """A reduced page image (a Commons thumbnail step of at least w, cached)."""
    try:
        width = int(request.args.get("w", IMAGE_DEFAULT_WIDTH))
    except ValueError:
        raise CommonsError("Parameter w moet een getal zijn.")
    file = _page_file(mid, n)
    data = _client().page_image(file, n, max(20, min(3840, width)))
    mimetype = "image/png" if data[:8] == b"\x89PNG\r\n\x1a\n" else "image/webp" if data[8:12] == b"WEBP" else "image/jpeg"
    response = Response(data, mimetype=mimetype)
    response.headers["Cache-Control"] = "public, max-age=86400"
    return response


# -- Detection ----------------------------------------------------------------------------


def _number(value, name):
    """A finite number from a request, else 400 (never NaN or infinity)."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise DetectionError(f"'{name}' moet een getal zijn.", status=400, code="invalid_body") from None
    if not math.isfinite(number):
        raise DetectionError(f"'{name}' moet een eindig getal zijn.", status=400, code="invalid_body")
    return number


def _hint(body):
    """The optional hint of a click or rectangle (a word for SAM); None when empty."""
    hint = body.get("hint")
    if hint is None:
        return None
    if not isinstance(hint, str):
        raise DetectionError("'hint' is een woord, bijv. 'car'.", status=400, code="invalid_body")
    return hint.strip() or None


def _minscore(value):
    score = _number(value or 0, "minscore")
    if not 0 <= score <= 1:
        raise DetectionError("Parameter minscore moet een getal tussen 0 en 1 zijn.", status=400, code="invalid_body")
    return score


@api.post("/bestand/<mid>/pagina/<int:n>/detecties")
def create_detection(mid, n):
    """Run a detection (7): {"prompt", "modus", "minscore"}, a
    click {"punt": {x, y}}, a manual rectangle {"rechthoek": {x, y, w, h}}
    (free), or a SAM mask for an object with a rectangle {"masker_voor": id}.
    A click or rectangle may carry a hint {"hint": "car"}: SAM then looks for that
    word at the click or inside the rectangle (paid, also for the rectangle).
    Only through POST, so link previews and crawlers can never cost money."""
    file = _page_file(mid, n)
    body = _body()
    service = _service()
    paid = service.detector.betaald
    if "punt" in body:
        point = body["punt"] if isinstance(body["punt"], dict) else {}
        if "x" not in point or "y" not in point:
            raise DetectionError("Geef punt.x en punt.y mee (pixels van het origineel).", status=400)
        x, y = _number(point["x"], "punt.x"), _number(point["y"], "punt.y")
        _require_paid_access(paid)
        result = service.point(file, n, x, y, user=_user(), hint=_hint(body))
    elif "rechthoek" in body:
        rect = body["rechthoek"] if isinstance(body["rechthoek"], dict) else {}
        hint = _hint(body)
        if hint:
            _require_paid_access(paid)
        result = service.rectangle(file, n, {k: _number(rect.get(k), f"rechthoek.{k}") for k in ("x", "y", "w", "h")}, hint=hint, user=_user())
    elif "masker_voor" in body:
        _require_paid_access(paid)
        result = service.refine_mask(file, n, str(body["masker_voor"]), user=_user())
    else:
        _optional_text(body, "prompt")
        modus = body.get("modus", "prompt")
        if modus != "commons":
            _require_paid_access(paid and service.plan(file, n, service.terms(body.get("prompt") or "", modus), body.get("vers") is True)["betaald"])
        result = service.detect(
            file, n, prompt=body.get("prompt") or "", modus=modus,
            minscore=_minscore(body.get("minscore")), user=_user(), items=body.get("items"), als=body.get("als"),
            fresh=body.get("vers") is True,  # "vers": true: ask SAM again, not its saved answer (wish Olaf)
        )
    return jsonify(result), 201


@api.get("/bestand/<mid>/pagina/<int:n>/detecties/raming")
def estimate_detection(mid, n):
    """What a detection would cost (paid calls, cached terms). Never calls the detector."""
    file = _page_file(mid, n)
    result = _service().detect(
        file, n, prompt=_text_arg("prompt") or "", modus=request.args.get("modus", "prompt"),
        minscore=_minscore(request.args.get("minscore")), dry_run=True, user=_user(),
        fresh=request.args.get("vers") == "1",
    )
    return jsonify(result)


@api.get("/bestand/<mid>/pagina/<int:n>/inventaris")
def inventory_plan(mid, n):
    """The stored overview ("Wat staat op deze pagina?") and what a new one would cost."""
    return jsonify(_descriptions().inventory_plan(_page_file(mid, n), n, user=_user()))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris")
def forget_inventory(mid, n):
    """Remove the whole page overview from the page. Free."""
    return jsonify(_descriptions().forget_inventory(_page_file(mid, n), n))


@api.patch("/bestand/<mid>/pagina/<int:n>/inventaris")
def edit_inventory(mid, n):
    """Change the description of the image by hand: paginasoort, paginasoort_en,
    samenvatting, samenvatting_en, tekst. Free."""
    body = _body()
    _optional_text(body, "beschrijvingsniveau")
    return jsonify(_descriptions().edit_inventory(_page_file(mid, n), n, body))


@api.get("/bestand/<mid>/pagina/<int:n>/inventaris/geschiedenis")
def inventory_history(mid, n):
    """Earlier descriptions of the image (whole answers), newest first, and the earlier versions of the
    text read in and under it, of the Dutch and of the English description, each a list of its own
    (wish Olaf 9-12-2026): tekst_geschiedenis, nl_geschiedenis, en_geschiedenis. Free."""
    file = _page_file(mid, n)
    return jsonify({"geschiedenis": _descriptions().inventory_history(file, n), **_descriptions().page_part_histories(file, n)})


def _page_part_routes(part):
    """The routes for the earlier versions of one text of the description of the whole image with versions
    of its own (beschrijving.PAGE_TEXT_PARTS: the text read in and under it, the Dutch and the English
    description; wish Olaf 9-12-2026): delete all made by hand (the AI text stays), delete one (its
    "bewaard_op"), and {"terugzetten": true} to undo the last delete. Free."""
    base = f"/bestand/<mid>/pagina/<int:n>/inventaris/{part}/geschiedenis"

    def delete_all(mid, n):
        return jsonify(_descriptions().forget_page_part_versions(_page_file(mid, n), n, part))

    def delete_one(mid, n, versie):
        return jsonify(_descriptions().forget_page_part_versions(_page_file(mid, n), n, part, versie))

    def restore_all(mid, n):
        _want_restore()
        return jsonify(_descriptions().restore_page_part_versions(_page_file(mid, n), n, part))

    api.add_url_rule(base, f"page_{part}_delete_all_versions", delete_all, methods=["DELETE"])
    api.add_url_rule(f"{base}/<versie>", f"page_{part}_delete_version", delete_one, methods=["DELETE"])
    api.add_url_rule(base, f"page_{part}_restore_versions", restore_all, methods=["POST"])


for _part in ("tekst", "nl", "en"):
    _page_part_routes(_part)


@api.post("/bestand/<mid>/pagina/<int:n>/inventaris/geschiedenis")
def restore_inventory_versions(mid, n):
    """{"terugzetten": true}: undo the last delete of an earlier description of the image. Free."""
    _want_restore()
    return jsonify(_descriptions().restore_inventory_versions(_page_file(mid, n), n))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris/geschiedenis/<versie>")
def delete_inventory_version(mid, n, versie):
    """Delete one earlier description of the image. Free."""
    return jsonify(_descriptions().forget_inventory_version(_page_file(mid, n), n, versie))


@api.put("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>")
def put_inventory_part(mid, n, deel):
    """Make an earlier description of the image current again: {"versie": …}
    (only the part "beschrijving" has versions). Free."""
    if deel != "beschrijving":
        raise DetectionError("Alleen de beschrijving heeft eerdere versies.", status=404, code="not_found")
    version = _text_field(_body(), "versie", "Geef de 'versie' uit de geschiedenis.")
    return jsonify(_descriptions().restore_inventory(_page_file(mid, n), n, version))


@api.get("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt")
def page_part_prompt(mid, n, deel):
    """The prompt asking this part anew (beschrijving or zoektermen) would send for the whole
    image (the image goes along separately); also the app's own prompt, yours and your earlier
    ones. For zoektermen ?detailniveau= sets the app's prompt. Free."""
    return jsonify(_descriptions().page_prompt_preview(_page_file(mid, n), n, deel, request.args.get("detailniveau") or None))


@api.put("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt")
def save_page_part_prompt(mid, n, deel):
    """Your own prompt for asking this part anew: {"prompt": "…", "label": "…"} (label: your
    short description, optional); the one before goes to the history. The next POST
    …/inventaris/{deel} uses it. Free."""
    body = _body()
    return jsonify(_descriptions().save_page_prompt(_page_file(mid, n), n, body.get("prompt"), deel, body.get("label")))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt")
def reset_page_part_prompt(mid, n, deel):
    """Back to the app's prompt; yours goes to the history. Free."""
    return jsonify(_descriptions().reset_page_prompt(_page_file(mid, n), n, deel))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt/geschiedenis")
def forget_all_page_part_prompts(mid, n, deel):
    """Remove all earlier prompts of your own for this part at once. Free."""
    return jsonify(_descriptions().forget_all_page_prompt_versions(_page_file(mid, n), n, deel))


@api.post("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt/geschiedenis")
def restore_page_part_prompts(mid, n, deel):
    """{"terugzetten": true}: undo the last "delete all earlier prompts". Free."""
    _want_restore()
    return jsonify(_descriptions().restore_page_prompt_versions(_page_file(mid, n), n, deel))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>/prompt/geschiedenis/<versie>")
def forget_page_part_prompt(mid, n, deel, versie):
    """Remove one earlier prompt of your own for this part (its "bewaard_op"). Free."""
    return jsonify(_descriptions().forget_page_prompt_version(_page_file(mid, n), n, versie, deel))


@api.delete("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>")
def forget_inventory_part(mid, n, deel):
    """Remove one part of the overview: beschrijving or zoektermen. Free."""
    return jsonify(_descriptions().forget_inventory(_page_file(mid, n), n, deel))


@api.post("/bestand/<mid>/pagina/<int:n>/inventaris/<deel>")
def inventory_part(mid, n, deel):
    """Ask one part of the overview anew (beschrijving or zoektermen); always
    a new answer, paid in live mode. The other part stays."""
    body = _body()
    _require_paid_access(_descriptions().vision.betaald)
    hint = body.get("aanwijzing")
    if hint is not None and not isinstance(hint, str):
        raise DetectionError("'aanwijzing' moet een tekst zijn.", status=400, code="invalid_body")
    return _ask_inventory(mid, n, body, again=True, part=deel, hint=hint, effort=body.get("redeneren"))


@api.post("/bestand/<mid>/pagina/<int:n>/inventaris")
def inventory(mid, n):
    """Ask Muse Spark what is on the page (paid in live mode, cached)."""
    body = _body()
    _require_paid_access(_descriptions().vision.betaald)
    return _ask_inventory(mid, n, body, again=bool(body.get("opnieuw")))


def _ask_inventory(mid, n, body, again, **extra):
    """Ask Muse Spark about the whole image (inventory), with the model and levels from the body."""
    _optional_text(body, "model", "detailniveau", "beschrijvingsniveau", "redeneren")
    return jsonify(
        _descriptions().inventory(
            _page_file(mid, n), n, body.get("model"), again=again, user=_user(),
            detail=body.get("detailniveau"), description_level=body.get("beschrijvingsniveau"), **extra,
        )
    )


# -- Objects ------------------------------------------------------------------------------


@api.post("/bestand/<mid>/pagina/<int:n>/groepen")
def make_group(mid, n):
    """Make one object of several (7.4): {"objecten": [ids]} or {"zoekterm": "…"},
    optionally with {"naam": "…"}. Free. 201 with the group and all objects of the page."""
    body = _body()
    result = _service().group(_page_file(mid, n), n, ids=body.get("objecten"), term=body.get("zoekterm"), name=body.get("naam"))
    return jsonify(result), 201


@api.delete("/bestand/<mid>/pagina/<int:n>/groepen/<object_id>")
def remove_group(mid, n, object_id):
    """Undo a group (7.4): its members come back. Free."""
    return jsonify({"objecten": _service().ungroup(_page_file(mid, n), n, object_id)})


@api.post("/bestand/<mid>/pagina/<int:n>/samenvoegingen")
def merge_duplicates(mid, n):
    """Merge the objects of the page that show the same picture (7.4, "Ontdubbelen").
    Body (optional): {"objecten": [id, …]} to look only among those objects. Free."""
    file = _page_file(mid, n)
    service = _service()
    ids = _body().get("objecten")
    if ids is not None and not (isinstance(ids, list) and all(isinstance(i, str) for i in ids)):
        raise DetectionError("'objecten' is een lijst van object-id's.", status=400, code="invalid_body")
    pairs = service.merge_duplicates(file, n, ids)
    # Which object went into which (wish Olaf): names as the list shows them.
    merged = [{"weg": service.public(file, n, gone), "in": service.public(file, n, kept)} for gone, kept in pairs]
    return jsonify({"objecten": [service.public(file, n, o) for o in service.page_objects(file, n)], "samengevoegd": len(pairs), "paren": merged})


@api.patch("/bestand/<mid>/pagina/<int:n>/objecten")
def patch_objects(mid, n):
    """{"geselecteerd": [ids]} (exactly these are selected) or {"objecten":
    [{"id", "status"}]}. Merging duplicates: POST …/samenvoegingen (7.4)."""
    file = _page_file(mid, n)
    body = _body()
    service = _service()
    if "geselecteerd" in body:
        objects = service.set_selection(file, n, body["geselecteerd"])
    elif isinstance(body.get("objecten"), list):
        objects = service.set_statuses(file, n, body["objecten"])
    else:
        raise DetectionError("Geef 'geselecteerd' (een lijst id's) of 'objecten' (een lijst {id, status}).", status=400)
    return jsonify({"objecten": objects})


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>")
def get_object(mid, n, object_id):
    return jsonify(_service().get_object(_page_file(mid, n), n, object_id))


@api.patch("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>")
def patch_object(mid, n, object_id):
    """{"bijschrift": {"tekst"} | null}, {"naam": "…" | null}, {"status": …},
    {"prullenbak": true | false} and/or {"item": {"q", "label"} | null}. The name is your own
    name for the object in the list; "item" links it to a Wikidata item (or removes the link)."""
    body = _body()
    fields = {"bijschrift", "naam", "status", "prullenbak", "item"}
    if not body or not set(body) <= fields:
        raise DetectionError("Te wijzigen: 'bijschrift', 'naam', 'status', 'prullenbak' en 'item'.", status=400)
    file = _page_file(mid, n)
    service = _service()
    # An object in the trash is not changed, except to take it out: it may have been put there in
    # another tab meanwhile (robustness test 4, Olaf 1-12-2026). The interface then reloads the list.
    if body.get("prullenbak") is not False and set(body) - {"prullenbak"} and service.in_trash(file, n, object_id):
        raise DetectionError("Dit object staat in de prullenbak, misschien weggezet in een ander tabblad; er is niets gewijzigd.", status=409, code="object_in_trash")
    if "prullenbak" in body:
        if not isinstance(body["prullenbak"], bool):
            raise DetectionError("'prullenbak' is true of false.", status=400)
        if body["prullenbak"] != service.in_trash(file, n, object_id):
            (service.delete_object if body["prullenbak"] else service.restore_object)(file, n, object_id)
    if "status" in body:
        service.set_statuses(file, n, [{"id": object_id, "status": body["status"]}])
    if "bijschrift" in body:
        service.set_caption(file, n, object_id, body["bijschrift"])
    if "naam" in body:
        service.set_name(file, n, object_id, body["naam"])
    if "item" in body:
        service.set_item(file, n, object_id, body["item"])
    return jsonify(service.get_object(file, n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>")
def delete_object(mid, n, object_id):
    """To the trash (it can be restored)."""
    file = _page_file(mid, n)
    objects = _service().delete_object(file, n, object_id)
    return jsonify({"verwijderd": object_id, "objecten": objects})


def _preview_width():
    value = request.args.get("w")
    if value in (None, "", "origineel"):
        return None
    try:
        return max(50, min(1600, int(value)))
    except ValueError:
        raise DetectionError("Parameter w moet een getal zijn, of 'origineel'.", status=400)


def _image(data, mimetype, filename=None):
    """An image response. With ?download=1 it is an attachment (the browser
    saves it), otherwise it is shown (inline)."""
    response = Response(data, mimetype=mimetype)
    response.headers["Cache-Control"] = "private, max-age=300"
    if filename:
        disposition = "attachment" if request.args.get("download") in ("1", "true", "ja") else "inline"
        # An ASCII fallback plus the full UTF-8 name (RFC 6266), e.g. with an en dash.
        fallback = "".join(c if 32 <= ord(c) < 127 and c not in '"\\' else "_" for c in filename)
        response.headers["Content-Disposition"] = f"{disposition}; filename=\"{fallback}\"; filename*=UTF-8''{quote(filename, safe='')}"
    return response


def _download_name(file, n, object_id, kind):
    """The file name of a download: the name in the Commons concept, with the right extension."""
    try:
        name = concept.concept(file, _service()._find(file, n, object_id))["bestandsnaam"]
    except DetectionError:
        return f"{object_id}.{kind}"
    return f"{name.rsplit('.', 1)[0]}.{kind}"


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/uitsnede.jpg")
def cutout_jpeg(mid, n, object_id):
    """The rectangle as JPG: at full resolution, or a preview with w=…."""
    file = _page_file(mid, n)
    width = _preview_width()
    if width:
        return _image(_service().cutout_jpeg(file, n, object_id, width), "image/jpeg")
    return _image(_service().saved_file(file, n, object_id, "jpg"), "image/jpeg", _download_name(file, n, object_id, "jpg"))


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/uitsnede.png")
def cutout_png(mid, n, object_id):
    """The shape of the object as transparent PNG, at full resolution."""
    file = _page_file(mid, n)
    return _image(_service().saved_file(file, n, object_id, "png"), "image/png", _download_name(file, n, object_id, "png"))


def _local_request():
    """The app runs on your own computer: debug mode, and the browser on the same machine."""
    return current_app.debug and request.remote_addr in ("127.0.0.1", "::1")


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/uitsnede/mapvenster")
def show_cutout_in_folder(mid, n, object_id):
    """Open a window of the file manager at the saved cut-out (wish Olaf). Only when the app runs
    on your own computer (debug mode, from the same machine); elsewhere, such as on Toolforge,
    403 `not_local`: there nobody can see the disk. 409 `not_saved` without a saved cut-out. Free."""
    if not _local_request():
        raise DetectionError("Alleen als de app op je eigen computer draait.", status=403, code="not_local")
    path = _service().saved_path(_page_file(mid, n), n, object_id)
    if path is None:
        raise DetectionError("Dit object heeft geen opgeslagen uitsnede.", status=409, code="not_saved")
    lokaal.show_in_folder(path)
    return Response(status=204)


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/masker.png")
def mask_image(mid, n, object_id):
    data = _service().mask_png(_page_file(mid, n), n, object_id)
    response = Response(data, mimetype="image/png")
    response.headers["Cache-Control"] = "public, max-age=86400"
    return response


# -- AI-completed version (Muse Image, 7.7) -------------------------------------------------


def _completions():
    return current_app.extensions["aanvuldienst"]


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aanvulling")
def completion_plan(mid, n, object_id):
    """The AI-completed version of the cut-out, if any, what a new one costs, and the
    prompt the app would send (to edit it). Free."""
    file = _page_file(mid, n)
    return jsonify({**_completions().plan(file, n, object_id), "standaard_prompt": _completions().default_prompt(file, n, object_id)})


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aanvulling")
def completion_make(mid, n, object_id):
    """Have Muse Image fill in what is missing in the cut-out (paid in live mode,
    cached; {"opnieuw": true} asks anew; {"prompt": "…"} sends your own prompt). The
    result is invented: never a source."""
    _require_paid_access(_completions().editor.betaald)
    body = _body()
    _optional_text(body, "prompt")
    result = _completions().complete(_page_file(mid, n), n, object_id, again=bool(body.get("opnieuw")), user=_user(), prompt=body.get("prompt"))
    return jsonify(result), 201


@api.put("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aanvulling")
def completion_use(mid, n, object_id):
    """An earlier AI-completed version becomes the current one again: {"sleutel": "…"}. Free."""
    key = _text_field(_body(), "sleutel", "Geef 'sleutel' van een eerdere versie.")
    return jsonify({"object": _completions().use_version(_page_file(mid, n), n, object_id, key)})


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/vorm")
def shape_remove(mid, n, object_id):
    """Remove the shape SAM gave a rectangle (a region from Commons or a drawn one):
    the object gets its own rectangle back. Free; nothing changes on Commons."""
    return jsonify(_service().remove_shape(_page_file(mid, n), n, object_id))


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/vorm/terug")
def shape_restore(mid, n, object_id):
    """Undo removing the shape: the shape SAM gave the rectangle comes back. Free."""
    return jsonify(_service().restore_shape(_page_file(mid, n), n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/ook/<woord>")
def also_drop(mid, n, object_id, woord):
    """Remove a word the object was also found with, where the detection was wrong (wish Olaf).
    Free; a new search for the word does not merge it in again."""
    return jsonify({"object": _service().drop_also(_page_file(mid, n), n, object_id, woord)})


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/ook")
def also_restore(mid, n, object_id):
    """Put a removed word back: {"woord": "…"} (Undo). Free."""
    word = _text_field(_body(), "woord", "Geef het woord: {\"woord\": \"…\"}.", strip=True)
    return jsonify({"object": _service().drop_also(_page_file(mid, n), n, object_id, word, restore=True)}), 201


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aanvulling")
def completion_forget(mid, n, object_id):
    """Remove the AI-completed version from the object. Free."""
    return jsonify({"object": _completions().forget(_page_file(mid, n), n, object_id)})


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aangevuld-ingevuld.png")
def completion_filled(mid, n, object_id):
    """What the AI filled in, as a transparent overlay for the AI-completed version (approximate)."""
    return _image(_completions().filled_overlay(_page_file(mid, n), n, object_id), "image/png")


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/aangevuld.png")
def completion_image(mid, n, object_id):
    """The PNG of the AI-completed version; ?sleutel= for an earlier version."""
    file = _page_file(mid, n)
    name = _download_name(file, n, object_id, "png").rsplit(".", 1)[0] + " (AI-augmented).png"
    return _image(_completions().image(file, n, object_id, request.args.get("sleutel") or None), "image/png", name)


# -- Description ----------------------------------------------------------------------------


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving")
def description_plan(mid, n, object_id):
    """The stored description (or null) and what a new one would cost. Free."""
    return jsonify(_descriptions().plan(_page_file(mid, n), n, object_id, user=_user()))


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving")
def describe_object(mid, n, object_id):
    """"Wat staat hierop?" (paid in live mode, cached). Body: {"model": "auto" |
    "standaard" | "contributor", "opnieuw": false, "aanwijzing": "…", "marge": 0.25,
    "alleen_groep": true, "beschrijvingsniveau": "kort|normaal|caption|uitgebreid"}; the optional hint is an extra instruction for the model ("only the
    boy"), the margin the share of the box shown around it (0-1); for a group, "alleen_groep":
    false leaves out the instruction to look at its members only."""
    body = _body()
    _optional_text(body, "aanwijzing", "model", "beschrijvingsniveau", "detailniveau", "redeneren")
    if not isinstance(body.get("alleen_groep", True), bool):
        raise DetectionError("'alleen_groep' is true of false.", status=400, code="invalid_body")
    _require_paid_access(_descriptions().vision.betaald)
    file = _page_file(mid, n)
    return jsonify(
        _descriptions().describe(
            file, n, object_id, body.get("model"), again=bool(body.get("opnieuw")), user=_user(),
            hint=body.get("aanwijzing"), margin=body.get("marge"), group_focus=body.get("alleen_groep", True),
            description_level=body.get("beschrijvingsniveau"), detail=body.get("detailniveau"), effort=body.get("redeneren"),
        )
    )


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/zoektermen")
def description_terms(mid, n, object_id):
    """Search terms for 'depicts' from the description that is there (its longest length), without
    the image (paid in live mode, cached). Body: {"detailniveau": "hoofdonderwerp|hoofdzaken|normaal|details",
    "redeneren": "low|medium|high", "opnieuw": false}. Replaces the description's wikidata_suggesties."""
    body = _body()
    _optional_text(body, "detailniveau", "redeneren")
    _require_paid_access(_descriptions().vision.betaald)
    return jsonify(
        _descriptions().terms_from_description(
            _page_file(mid, n), n, object_id, user=_user(), detail=body.get("detailniveau"), effort=body.get("redeneren"), again=bool(body.get("opnieuw")),
        )
    )


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/geschiedenis")
def description_history(mid, n, object_id):
    """Earlier descriptions of the object, newest first (free)."""
    return jsonify({"geschiedenis": _descriptions().history(_page_file(mid, n), n, object_id)})


def _want_restore():
    """The body of an Undo after "delete all": {"terugzetten": true}."""
    if _body().get("terugzetten") is not True:
        raise DetectionError("Geef {\"terugzetten\": true} om terug te zetten wat gewist is.", status=400, code="invalid_body")


# -- Earlier versions of an object: one set of routes for each history ----------------------
# (wish Olaf 6-12-2026: no copies). For a history under OBJECT/<part>/geschiedenis:
#   DELETE …/geschiedenis          all earlier versions (the current one stays) → {"object", "gewist"}
#   DELETE …/geschiedenis/<versie> one earlier version                         → {"object"}
#   POST   …/geschiedenis          {"terugzetten": true}: undo the last delete   → {"object"}
# `forget(file, n, object_id, version=None)` returns (object, how many went); `restore` the object.
# `version`: the name of the path part for one version ("versie", or "sleutel" for AI-completed ones).
# All free. Descriptions and prompts answer with their list of versions and keep their own routes.


def _object_history_routes(part, name, forget, restore, version="versie"):
    base = f"/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/{part}/geschiedenis"

    def delete_all(mid, n, object_id):
        obj, gone = forget()(_page_file(mid, n), n, object_id)
        return jsonify({"object": obj, "gewist": gone})

    def delete_one(mid, n, object_id, **which):
        obj, _gone = forget()(_page_file(mid, n), n, object_id, which[version])
        return jsonify({"object": obj})

    def restore_all(mid, n, object_id):
        _want_restore()
        return jsonify({"object": restore()(_page_file(mid, n), n, object_id)})

    api.add_url_rule(base, f"{name}_delete_all_versions", delete_all, methods=["DELETE"])
    api.add_url_rule(f"{base}/<{version}>", f"{name}_delete_version", delete_one, methods=["DELETE"])
    api.add_url_rule(base, f"{name}_restore_versions", restore_all, methods=["POST"])


_object_history_routes("bijschrift", "caption", lambda: _service().forget_caption_versions, lambda: _service().restore_caption_versions)
# Earlier names of your own (wish Olaf 10-12-2026).
_object_history_routes("naam", "name", lambda: _service().forget_name_versions, lambda: _service().restore_name_versions)
_object_history_routes("aanvulling", "completion", lambda: _completions().forget_versions, lambda: _completions().restore_versions, version="sleutel")
_object_history_routes("soort", "kind", lambda: _descriptions().forget_kind_versions, lambda: _descriptions().restore_kind_versions)
# Texts with earlier versions of their own (OBJECT_TEXT_PARTS): the subject, the text in and around the image,
# and the Dutch and the English description (wish Olaf 9-12-2026).
for _part in ("onderwerp", "tekst_in_beeld", "tekst_rond_beeld", "beschrijving_nl", "beschrijving_en"):
    _object_history_routes(_part, f"text_{_part}", lambda part=_part: partial(_descriptions().forget_text_versions, part), lambda part=_part: partial(_descriptions().restore_text_versions, part))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/geschiedenis")
def delete_all_description_versions(mid, n, object_id):
    """Delete every earlier version at once; the current description stays. Free."""
    return jsonify(_descriptions().forget_all_versions(_page_file(mid, n), n, object_id))


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/geschiedenis")
def restore_description_versions(mid, n, object_id):
    """{"terugzetten": true}: undo the last "delete all versions". Free."""
    _want_restore()
    return jsonify(_descriptions().restore_wiped_versions(_page_file(mid, n), n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/geschiedenis/<versie>")
def delete_description_version(mid, n, object_id, versie):
    """Delete one earlier version (its "versie" from the history). Free."""
    return jsonify({"geschiedenis": _descriptions().forget_version(_page_file(mid, n), n, object_id, versie)})


@api.put("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving")
def put_description(mid, n, object_id):
    """Make an earlier version from the history the current description:
    {"versie": …}. The current one goes into the history. Free."""
    version = _text_field(_body(), "versie", "Geef de 'versie' uit de geschiedenis.")
    return jsonify(_descriptions().restore(_page_file(mid, n), n, object_id, version=version))


def _prompt_answer(mid, n, object_id):
    return _descriptions().prompt_preview(
        _page_file(mid, n), n, object_id, hint=_text_arg("aanwijzing"), margin=request.args.get("marge"),
        group_focus=request.args.get("alleen_groep", "true") != "false",
        description_level=request.args.get("beschrijvingsniveau") or None,
        detail=request.args.get("detailniveau") or None,
    )


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt")
def description_prompt(mid, n, object_id):
    """The prompt "Wat staat hierop?" would send for this object, with ?beschrijvingsniveau=,
    ?marge= and ?aanwijzing= as in the POST (the image goes along separately); also the app's
    own prompt, yours and your earlier ones. Free."""
    return jsonify(_prompt_answer(mid, n, object_id))


@api.put("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt")
def save_description_prompt(mid, n, object_id):
    """Your own prompt for this object: {"prompt": "…", "label": "…"} (label: your short
    description, optional); the one before goes to the history. The next question uses it
    (your hint still comes on top). Free."""
    body = _body()
    _descriptions().save_prompt(_page_file(mid, n), n, object_id, body.get("prompt"), body.get("label"))
    return jsonify(_prompt_answer(mid, n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt")
def reset_description_prompt(mid, n, object_id):
    """Back to the app's prompt; yours goes to the history. Free."""
    _descriptions().reset_prompt(_page_file(mid, n), n, object_id)
    return jsonify(_prompt_answer(mid, n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt/geschiedenis")
def forget_all_description_prompts(mid, n, object_id):
    """Remove all earlier prompts of your own at once (the answer as for GET …/prompt). Free."""
    gone = _descriptions().forget_all_prompt_versions(_page_file(mid, n), n, object_id)
    return jsonify({**_prompt_answer(mid, n, object_id), "gewist": gone})


@api.post("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt/geschiedenis")
def restore_description_prompts(mid, n, object_id):
    """{"terugzetten": true}: undo the last "delete all earlier prompts". Free."""
    _want_restore()
    _descriptions().restore_prompt_versions(_page_file(mid, n), n, object_id)
    return jsonify(_prompt_answer(mid, n, object_id))


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/prompt/geschiedenis/<versie>")
def forget_description_prompt(mid, n, object_id, versie):
    """Remove one earlier prompt of your own (its "bewaard_op"). Free."""
    _descriptions().forget_prompt_version(_page_file(mid, n), n, object_id, versie)
    return jsonify(_prompt_answer(mid, n, object_id))


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving/invoer.jpg")
def description_input(mid, n, object_id):
    """What the image description would see: the box with ?marge= (0-1,
    default 0.25) around it, the box outlined in red. ?max= (up to 4000
    pixels) gives a larger version, to read the text in it. Free."""
    try:
        max_side = int(request.args.get("max") or 0) or None
    except ValueError:
        raise DetectionError("'max' is een aantal pixels.", status=400) from None
    data = _descriptions().model_preview(_page_file(mid, n), n, object_id, request.args.get("marge"), max_side)
    return _image(data, "image/jpeg")


@api.patch("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving")
def edit_description(mid, n, object_id):
    """Change the texts of the description by hand (free). Body: any of
    {"onderwerp", "onderwerp_en", "bedrijf_of_naam", "beschrijving", "beschrijving_en",
    "tekst_in_beeld", "tekst_rond_beeld"}, and "beschrijvingsniveau" to show another of the
    four lengths (kort, normaal, caption, uitgebreid; free, no new version)."""
    return jsonify(_descriptions().edit(_page_file(mid, n), n, object_id, _body()))


# -- Kinds of image (soorten.py, wish Olaf 5-12-2026) -----------------------------------------


def _kinds():
    return current_app.extensions["soorten"]


@api.get("/soorten")
def kinds_list():
    """The kinds the AI chooses from for a cut-out: the fixed list with their Wikidata item, and the
    kinds users added as Wikidata items ("eigen"). Free."""
    return jsonify(_kinds().listing())


@api.post("/soorten")
def kinds_add():
    """Add a Wikidata item as an own kind: {"q": "Q…"}; its names (nl, en) come from Wikidata.
    {"terugzetten": true} undoes the last removal. Free."""
    body = _body()
    if body.get("terugzetten") is True:
        return jsonify(_kinds().restore())
    q = require_qid(_text_field(body, "q", "Geef 'q', het Q-id van een Wikidata-item."))
    info = _client().item_info([q]).get(q) or {}
    label = info.get("label") or {}
    if not (label.get("nl") or label.get("en")):
        raise DetectionError("Dit Wikidata-item heeft geen naam in het Nederlands of Engels.", status=400, code="invalid_body")
    about = (info.get("beschrijving") or {}).get("en") or ""
    return jsonify(_kinds().add(q, label.get("nl") or "", label.get("en") or "", about)), 201


@api.delete("/soorten/<q>")
def kinds_remove(q):
    """Remove an own kind (descriptions that have it keep it); undo with POST {"terugzetten": true}. Free."""
    return jsonify(_kinds().remove(q))


@api.get("/bestand/<mid>/soort-vast")
def kind_fixed(mid):
    """The kind fixed for this file (wish Olaf 8-12-2026): {"mid", "vast": kind or null}. Free."""
    require_mid(mid)
    return jsonify({"mid": mid, "vast": _kinds().fixed_for(mid)})


@api.put("/bestand/<mid>/soort-vast")
def kind_fix(mid):
    """Fix a kind for this file: {"soort": kind}. Every cut-out of the file that gets a description
    from then on has this kind, whatever the AI chose; the AI's choice stays as an earlier kind.
    Descriptions made before keep their kind. Free; changes nothing on Commons."""
    kind = _text_field(_body(), "soort", "Geef 'soort', een soort uit de lijst.")
    return jsonify(_kinds().fix(mid, kind))


@api.delete("/bestand/<mid>/soort-vast")
def kind_loosen(mid):
    """Loosen the fixed kind of this file: the AI chooses again. Gives {"vast": null, "eerder"} (Undo: PUT eerder). Free."""
    return jsonify(_kinds().fix(mid, None))


@api.put("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/soort")
def kind_set(mid, n, object_id):
    """Choose the kind of a described cut-out yourself: {"soort": "gravure"} or an own kind's Q-id.
    The kind before goes to "soort_geschiedenis" (the last 5). Free."""
    kind = _text_field(_body(), "soort", "Geef 'soort'.")
    return jsonify({"object": _descriptions().set_kind(_page_file(mid, n), n, object_id, kind)})


@api.delete("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/beschrijving")
def delete_description(mid, n, object_id):
    return jsonify(_descriptions().remove(_page_file(mid, n), n, object_id))


@api.get("/wikidata/<q>/afbeelding")
def item_thumbnail(q):
    """A small thumbnail of the image (P18) of a Wikidata item, through the server (the
    browser loads nothing from Wikimedia). ?w= 60, 120 or 240. 404 without an image. Free."""
    return _item_image(q, "P18", {"60": 60, "240": 240}, 120, "Dit item heeft geen afbeelding (P18).")


@api.get("/wikidata/<q>/logo")
def item_logo(q):
    """The logo (P154) of a Wikidata item, e.g. of the collection or location of a work (wish
    Olaf), as a small PNG through the server (the browser loads nothing from Wikimedia). ?w= 32,
    64 or 120. 404 without a logo. Free."""
    return _item_image(q, "P154", {"32": 32, "120": 120}, 64, "Dit item heeft geen logo (P154).", svg=True)


def _item_image(q, prop, widths, default_width, missing, svg=False):
    """The image in `prop` of a Wikidata item through the server, at the width ?w= picks
    from `widths`; 404 with `missing` without one. With `svg` an SVG passes as SVG."""
    require_qid(q)
    width = widths.get(request.args.get("w", ""), default_width)
    data = _client().item_thumbnail(q, width, prop=prop)
    if not data:
        raise CommonsError(missing, status=404, code="not_found")
    if data[:4] == b"\x89PNG":
        kind = "image/png"
    elif svg and data.lstrip()[:1] == b"<":
        kind = "image/svg+xml"
    else:
        kind = "image/jpeg"
    response = _image(data, kind)
    response.headers["Cache-Control"] = "private, max-age=86400"
    return response


@api.get("/wikidata/zoek")
def search_wikidata():
    """Wikidata items for a search term (free), to choose depicts (6.2): 10 at a time; `vanaf` asks
    the next ones, `verder` says where they start (null: no more; wish Olaf 8-12-2026)."""
    language = request.args.get("taal", "en")
    if language not in ("nl", "en"):
        language = "en"
    start = request.args.get("vanaf", "0")
    start = int(start) if start.isdigit() and int(start) <= 10000 else 0
    hits, following = _client().search_page(_text_arg("q") or "", language, start)
    return jsonify({"resultaten": hits, "verder": following})


@api.get("/commons/categorieen")
def search_categories():
    """Categories on Commons that start with `categorie` (free, a read): 10 at a time with `vanaf`, `verder`
    where the next ones start (null: no more), for the category field (wish Olaf 8-12-2026)."""
    start = request.args.get("vanaf", "0")
    start = int(start) if start.isdigit() and int(start) <= 10000 else 0
    names, following = _client().search_categories(_text_arg("categorie") or "", start)
    return jsonify({"resultaten": [{"naam": name} for name in names], "verder": following})


@api.get("/wikidata/items")
def wikidata_items():
    """Label and description (nl, en, and "andere": another language when neither has one) of up
    to 50 items (free, cached): the window for the whole image shows the description of the item
    a row has now (wish Olaf 15-11-2026)."""
    ids = [q for q in dict.fromkeys((request.args.get("ids") or "").split("|")) if QID.fullmatch(q)][:50]
    info = _client().item_info(ids) if ids else {}
    return jsonify({"items": {q: {"label": v.get("label") or {}, "beschrijving": v.get("beschrijving") or {}} for q, v in info.items()}})


# -- Commons concept (9.1) --------------------------------------------------------------------


def _ai_texts(obj):
    description = obj.get("beschrijving") or {}
    if not description:
        return None
    return {
        "caption": {"nl": description.get("onderwerp") or "", "en": description.get("onderwerp_en") or ""},
        "beschrijving": {"nl": description.get("beschrijving") or "", "en": description.get("beschrijving_en") or ""},
    }


def _concept(file, n, obj):
    service = _service()
    stored = obj.get("commons") or {}
    try:
        facts = service.file_facts(file, n, obj, stored.get("formaat") or "jpg")
    except Exception:  # noqa: BLE001 - the SDC then simply lacks size and checksum
        current_app.logger.warning("No file facts for %s/%s/%s", file["mid"], n, obj["id"], exc_info=True)
        facts = None
    result = concept.concept(file, obj, facts, service.client.load_page(file, n))
    result.update(
        {
            # Items the window "Gestructureerde gegevens van deze afbeelding" has for this object (9.7).
            "in_venster": origineel.items_in_draft(service, file, n, obj["id"]),
            "id": obj["id"],
            "pagina": n,
            "opgeslagen": bool(obj.get("opgeslagen")),
            "bijschrift": (obj.get("bijschrift") or {}).get("tekst"),
            # What "Wat staat hierop?" said, so the UI can go back to it.
            "ai": _ai_texts(obj),
            # Label and short description of every depicts item, from Wikidata.
            "beeldt_af_info": _client().item_info([d["q"] for d in result["beeldt_af"]]) if result["beeldt_af"] else {},
            # Labels of the properties and items in the structured data, for the preview.
            "sdc_labels": _client().entity_labels(
                concept.sdc_entity_ids(result["sdc"]) + concept.sdc_entity_ids((result.get("origineel") or {}).get("sdc") or {})
                + [r["q"] for r in (result.get("origineel") or {}).get("regios", [])]
            ),
        }
    )
    return result


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/commons/weergave")
def render_concept(mid, n, object_id):
    """The wikitext of the concept as Commons would render it (action=parse,
    only reads), cleaned: no images, styles or scripts. Free."""
    file = _page_file(mid, n)
    result = concept.concept(file, _service()._find(file, n, object_id))
    html = _client().render_wikitext(result["wikitekst"], "File:" + result["bestandsnaam"])
    return jsonify({"html": weergave.clean_html(html)})


@api.get("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/commons")
def get_concept(mid, n, object_id):
    """The Commons concept of an object: name, texts, licence, categories,
    depicts, rights label, wikitext and SDC. Free."""
    file = _page_file(mid, n)
    return jsonify(_concept(file, n, _service()._find(file, n, object_id)))


@api.patch("/bestand/<mid>/pagina/<int:n>/objecten/<object_id>/commons")
def patch_concept(mid, n, object_id):
    """Change the concept; {"herstel": true} goes back to the proposal."""
    body = _body()
    file = _page_file(mid, n)
    service = _service()
    obj = service._find(file, n, object_id)
    if body.get("herstel") is True:
        stored = {}
    else:
        try:
            concept.validate_patch(body)
        except ValueError as exc:
            raise DetectionError(str(exc), status=400, code="invalid_concept")
        # Only what differs from the proposal of the app is kept (wish Olaf 8-12-2026): the editor
        # sends the whole concept, and a field kept as it was would no longer follow the proposal
        # (a caption written later, an AI description made later).
        before = obj.get("commons") or {}
        # A newly chosen subject (wish Olaf 10-12-2026): file name and captions follow it again, also
        # when they were changed by hand before; Undo in the app sends the old ones back.
        subject_changed = "onderwerp" in body and body["onderwerp"] != before.get("onderwerp")
        # Another length of the AI description (wish Olaf 10-12-2026): the description follows it.
        length_changed = "lengte" in body and body["lengte"] != before.get("lengte")
        if subject_changed:
            # What the editor only sends back unchanged goes; what differs from the concept now (Undo
            # sending the old texts) stays.
            now = concept.concept(file, obj)
            body = {key: value for key, value in body.items() if key not in ("bestandsnaam", "caption") or value != now.get(key)}
            before = {key: value for key, value in before.items() if key not in ("bestandsnaam", "caption")}
        if subject_changed or length_changed:
            # The description follows, per language, where it is still a proposal of the app or an AI
            # text (not one typed by hand).
            subject = body["onderwerp"] if subject_changed else before.get("onderwerp")
            length = body["lengte"] if length_changed else before.get("lengte")
            old_subject, old_length = before.get("onderwerp"), before.get("lengte")
            # Also the proposal without a subject: a description saved before 0.66.0 kept that one.
            olds = [concept.default_concept(file, obj, s, old_length)["beschrijving"] for s in (old_subject, None)]
            # and the words the app proposed before there was a caption or name: the detection's label.
            olds.append({"nl": (obj.get("label_nl") or obj.get("label") or "").capitalize(), "en": (obj.get("label_en") or "").capitalize()})
            # and every length the AI wrote.
            olds += [{"nl": v.get("nl") or "", "en": v.get("en") or ""} for v in ((obj.get("beschrijving") or {}).get("beschrijvingen") or {}).values() if isinstance(v, dict)]
            new = concept.default_concept(file, obj, subject, length)["beschrijving"]
            for source in (body, before):
                texts = source.get("beschrijving")
                if isinstance(texts, dict):
                    source["beschrijving"] = {lang: (new.get(lang, "") if any(value == old.get(lang) for old in olds) else value) for lang, value in texts.items()}
        merged = {**before, **body}
        proposal = concept.default_concept(file, obj, merged.get("onderwerp"), merged.get("lengte"))
        stored = {key: value for key, value in merged.items() if key not in proposal or proposal[key] != value}
    service.set_field(file, n, object_id, "commons", stored)
    return jsonify(_concept(file, n, service._find(file, n, object_id)))


def _saved_objects(file):
    """(page, object) for every saved object of the file, over all pages."""
    result = []
    for n in range(1, file["paginas"] + 1):
        result += [(n, o) for o in _service().page_objects(file, n) if o.get("opgeslagen")]
    return result


@api.get("/bestand/<mid>/commons")
def upload_menu(mid):
    """The upload menu (9.1): all saved cut-outs of the file with their concept."""
    file = _file(mid)
    items = [{**_concept(file, n, o), "object": _service().public(file, n, o)} for n, o in _saved_objects(file)]
    return jsonify(
        {
            "bestand": public_file(file),
            "upload_aan": current_app.config["COMMONS_UPLOAD"],
            "aantal": len(items),
            "uitsneden": items,
        }
    )


@api.get("/bestand/<mid>/commons/controle")
def check_before_upload(mid):
    """Check before upload (free, read-only on Commons): does the name exist,
    does the same image exist (SHA-1), do the categories exist.
    ?objecten=1:obj-a,2:obj-b (page:id); default: the chosen ones."""
    raw = request.args.get("objecten")
    wanted = None
    if raw is not None:
        wanted = []
        for item in filter(None, raw.split(",")):
            page, _, object_id = item.partition(":")
            if not object_id:
                raise DetectionError("'objecten' is een lijst pagina:id, gescheiden door komma's.", status=400, code="invalid_parameter")
            wanted.append({"pagina": page, "id": object_id})
    return jsonify({"controle": _check(mid, wanted)})


def _check(mid, wanted):
    file = _file(mid)
    saved = _saved_objects(file)
    if wanted is not None:
        if not isinstance(wanted, list):
            raise DetectionError("'objecten' moet een lijst zijn.", status=400, code="invalid_body")
        keys = {(int(_number(w.get("pagina", 1), "pagina")), str(w.get("id"))) for w in wanted if isinstance(w, dict)}
        saved = [(n, o) for n, o in saved if (n, o["id"]) in keys]
    concepts, sha1s = {}, {}
    for n, obj in saved:
        c = concept.concept(file, obj)
        if wanted is None and not c["gekozen"]:
            continue
        concepts[obj["id"]] = c
        data = _service().saved_file(file, n, obj["id"], c["formaat"])
        sha1s[obj["id"]] = hashlib.sha1(data).hexdigest()
    if not concepts:
        raise DetectionError("Er is niets om te controleren: sla eerst uitsneden op en vink ze aan.", status=400, code="nothing_selected")
    return concept.check(_client(), concepts, sha1s)


@api.post("/bestand/<mid>/commons/uploads")
def create_upload(mid):
    """Upload the chosen cut-outs (phase 2: OAuth, stash, SDC). Requires a
    login, {"bevestigd": true} and COMMONS_UPLOAD=aan."""
    _file(mid)
    if _body().get("bevestigd") is not True:
        raise DetectionError("Bevestig eerst dat je de beschrijving, licentie en rechten hebt gecontroleerd.", status=400, code="not_confirmed")
    if not current_app.config["COMMONS_UPLOAD"]:
        raise DetectionError(
            "Uploaden staat uit (COMMONS_UPLOAD=uit). Kopieer de wikitekst of download de zip.", status=503, code="upload_disabled"
        )
    if not _user():
        raise DetectionError("Log in met je Commons-account om te uploaden.", status=401, code="login_required")
    raise DetectionError("Uploaden naar Commons komt in fase 2.", status=501, code="not_implemented")


@api.get("/uploads/<task>")
def get_upload(task):
    raise DetectionError(f"Upload '{task}' bestaat niet.", status=404)


# -- Saving and export ------------------------------------------------------------------------


@api.post("/bestand/<mid>/pagina/<int:n>/uitsneden")
def create_cutouts(mid, n):
    """Save cut-outs of the given or selected objects, at full resolution."""
    file = _page_file(mid, n)
    return jsonify(_service().save_objects(file, n, _body().get("ids"))), 201


@api.get("/bestand/<mid>/pagina/<int:n>/uitsneden")
def list_cutouts(mid, n):
    file = _page_file(mid, n)
    saved = [_service().public(file, n, o) for o in _service().page_objects(file, n) if o.get("opgeslagen")]
    return jsonify({"aantal": len(saved), "uitsneden": saved})


@api.get("/bestand/<mid>/export")
def export_file(mid):
    """Everything saved for the file: formaat=zip (default, with the wikitext
    per cut-out) or json (file, objects and concepts)."""
    file = _file(mid)
    fmt = request.args.get("formaat", "zip")
    saved = _saved_objects(file)
    if fmt == "json":
        return jsonify(
            {
                "bestand": public_file(file),
                "objecten": [{**_service().public(file, n, o), "pagina": n, "commons": _concept(file, n, o)} for n, o in saved],
            }
        )
    if fmt != "zip":
        raise DetectionError("Formaat moet 'zip' of 'json' zijn (IIIF volgt later).", status=400)
    if not saved:
        raise DetectionError("Voor dit bestand is nog niets opgeslagen. Selecteer objecten en kies Selectie opslaan.", status=404, code="nothing_saved")
    wikitexts = {o["id"]: concept.concept(file, o)["wikitekst"] for _n, o in saved}
    data, _count = export.file_zip(_service()._file_dir(file), wikitexts)
    response = Response(data, mimetype="application/zip")
    response.headers["Content-Disposition"] = f'attachment; filename="{file["mid"]}.zip"'
    return response


@api.get("/bestand/<mid>/werk")
def work(mid):
    """What is kept for a file (all pages): objects, trash, saved cut-outs, AI suggestions,
    drafts for Commons. Free; reads only (for the confirmation of starting over)."""
    _check_mid(mid)
    return jsonify(_service().work_summary({"mid": mid}))


@api.delete("/bestand/<mid>/werk")
def start_over(mid):
    """Start an image over (wish Olaf): remove all objects, the trash, saved cut-outs, AI
    suggestions and drafts of the file. The cache stays; nothing changes on Commons. Free."""
    _require_trusted_user()
    _check_mid(mid)
    fresh = request.args.get("ai") == "opnieuw"  # ?ai=opnieuw: earlier AI answers no longer count
    return jsonify({"verwijderd": _service().start_over({"mid": mid}, fresh_ai=fresh)})


# -- Trash and overviews ------------------------------------------------------------------------


def _objects(trash):
    sources = {s for s in (request.args.get("bron") or "").split(",") if s}
    saved = {"1": True, "ja": True, "true": True, "0": False, "nee": False, "false": False}.get(request.args.get("opgeslagen", ""))
    objects = _service().all_objects(sources or None, trash=trash, mid=request.args.get("mid"), saved=saved)
    return jsonify({"aantal": len(objects), "prullenbak": trash, "objecten": objects})


@api.get("/prullenbak")
def trash():
    return _objects(True)


@api.delete("/prullenbak")
def empty_trash():
    """Permanently delete everything in the trash, or only {"objecten": [{"mid", "pagina", "id"}]}."""
    _require_trusted_user()
    targets = _body().get("objecten")
    if targets is not None and not isinstance(targets, list):
        raise DetectionError("'objecten' moet een lijst zijn.", status=400)
    deleted = _service().empty_trash(targets)
    return jsonify({"verwijderd": deleted, "over": len(_service().all_objects(trash=True))})


@api.delete("/prullenbak/<mid>/<int:n>/<object_id>")
def purge_from_trash(mid, n, object_id):
    _check_mid(mid)
    file = {"mid": mid}
    service = _service()
    if not service.in_trash(file, n, object_id):
        raise DetectionError(f"Object '{object_id}' staat niet in de prullenbak.", status=404)
    service.purge_object(file, n, object_id)
    return jsonify({"verwijderd": object_id, "over": len(service.all_objects(trash=True))})


@api.get("/objecten")
def all_objects():
    """All objects over all files; filters: bron (comma-separated), mid, opgeslagen."""
    return _objects(False)


def _date_param(value, name):
    if value and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise DetectionError(f"Parameter {name} moet een datum zijn (JJJJ-MM-DD).", status=400)
    return value or None


# -- Exports of the list pages (wish Olaf) -----------------------------------------------------

_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
OBJECT_COLUMNS = (
    "mid", "pagina", "id", "bestand_titel", "bestand_url", "bron", "status", "naam", "label_nl", "label_en", "zoekterm", "score",
    "x", "y", "breedte", "hoogte", "onderwerp", "onderwerp_en", "beschrijving", "beschrijving_en", "bijschrift",
    "opgeslagen", "aangevuld", "licentie", "app_url", "uitsnede_url",
)  # fmt: skip
# What q looks in for objects: what the search box on the page looks in (facets.js), not the links.
OBJECT_SEARCHED = ("mid", "bestand_titel", "naam", "label_nl", "label_en", "zoekterm", "licentie", "bijschrift", "onderwerp", "onderwerp_en", "beschrijving", "beschrijving_en")
USAGE_COLUMNS = ("datum", "tijd", "soort", "soort_naam", "bestand", "titel", "pagina", "term", "deel", "model", "afbeeldingen", "gebruiker", "kosten_usd")
CHANGELOG_COLUMNS = ("versie", "datum", "reeks", "soort", "tekst")


def _matching(rows, facets=(), flags=(), searched=None):
    """The rows the query string lets through, as the facets on the page do: within a facet
    (comma-separated) any value, between facets all, and every word of `q` must occur."""
    chosen = {name: {v for v in (request.args.get(name) or "").split(",") if v} for name in facets}
    wanted = [name for name in flags if request.args.get(name) == "1"]
    words = (request.args.get("q") or "").lower().split()

    def keep(row):
        if any(values and row.get(name) not in values for name, values in chosen.items()) or not all(row.get(name) for name in wanted):
            return False
        # A name of your own replaces the AI's search term (wish Olaf, 12-11-2026).
        values = row.values() if searched is None else [row.get(name) for name in searched if not (row.get("naam") and (name in ("zoekterm", "label_nl") or (name == "label_en" and row.get("bron") != "commons")))]
        text = " ".join(str(value) for value in values if value is not None).lower()
        return all(word in text for word in words)

    return [row for row in rows if keep(row)]


def _export_format():
    fmt = request.args.get("formaat", "json")
    if fmt not in ("json", "csv", "xlsx"):
        raise DetectionError("Formaat moet 'json', 'csv' of 'xlsx' zijn.", status=400)
    return fmt


def _table(rows, columns, name, fmt):
    if fmt == "csv":
        data, mimetype = export.table_csv(rows, columns), "text/csv"
    elif fmt == "xlsx":
        data, mimetype = export.table_xlsx(rows, columns), _XLSX
    else:
        body = {"aantal": len(rows), "rijen": [{column: row.get(column) for column in columns} for row in rows]}
        data, mimetype = json.dumps(body, ensure_ascii=False, indent=1).encode("utf-8"), "application/json"
    response = Response(data, mimetype=mimetype)
    response.headers["Content-Disposition"] = f'attachment; filename="commons-mineventory-{name}-{date.today().isoformat()}.{fmt}"'
    return response


def _object_row(obj):
    """One object as a flat row; the nested details stay in GET /objecten."""
    box, about, root = obj.get("box") or {}, obj.get("beschrijving") or {}, request.host_url.rstrip("/")
    return {
        **{key: obj.get(key) for key in ("mid", "pagina", "id", "bestand_titel", "bestand_url", "bron", "status", "label_nl", "label_en", "zoekterm", "licentie")},
        "naam": obj.get("naam") or (obj.get("groep") or {}).get("naam"),
        "score": round(obj["score"], 3) if obj.get("score") is not None else None,
        "x": box.get("x"),
        "y": box.get("y"),
        "breedte": box.get("w"),
        "hoogte": box.get("h"),
        **{key: about.get(key) for key in ("onderwerp", "onderwerp_en", "beschrijving", "beschrijving_en")},
        "bijschrift": (obj.get("bijschrift") or {}).get("tekst"),
        "opgeslagen": bool(obj.get("opgeslagen")),
        "aangevuld": bool(obj.get("aangevuld")),
        "app_url": root + obj["app_url"] if obj.get("app_url") else None,
        "uitsnede_url": root + obj["uitsnede_url"] if obj.get("uitsnede_url") else None,
    }


def _export_objects(trash):
    fmt = _export_format()
    rows = _matching([_object_row(o) for o in _service().all_objects(trash=trash)], facets=("bron", "mid"), flags=("opgeslagen", "aangevuld"), searched=OBJECT_SEARCHED)
    return _table(rows, OBJECT_COLUMNS, "prullenbak" if trash else "objecten", fmt)


@api.get("/objecten/export")
def export_objects():
    """All objects as a file: formaat=json|csv|xlsx; bron, mid (comma-separated), opgeslagen=1, aangevuld=1, q."""
    return _export_objects(False)


@api.get("/prullenbak/export")
def export_trash():
    return _export_objects(True)


@api.get("/verbruik/export")
def export_usage():
    """The whole usage log as a file, newest first: formaat=json|csv|xlsx; soort, datum, bestand, model, gebruiker (comma-separated), q."""
    _require_trusted_user()
    fmt = _export_format()
    texts = i18n.messages(g.get("taal", i18n.DEFAULT))
    rows = []
    for entry in reversed(_service().verbruik.entries()):
        kind = kind_of(entry)
        rows.append({**entry, "soort": kind, "soort_naam": texts.get(f"usage.kind_{kind}", kind), "datum": entry["tijd"][:10], "tijd": entry["tijd"].replace("T", " ")})
    return _table(_matching(rows, facets=("soort", "datum", "bestand", "model", "gebruiker")), USAGE_COLUMNS, "verbruik", fmt)


def _changelog():
    return changelog_parser.parse((ROOT_DIR / "CHANGELOG.md").read_text(encoding="utf-8"))


@api.get("/changelog")
def changelog():
    """The versions of CHANGELOG.md, newest first, each with its sections and changes (Markdown and plain text)."""
    versions = [
        {
            "versie": version["versie"],
            "datum": version["datum"] or None,
            "reeks": version["reeks"],
            "secties": [
                {"soort": section["soort"], "items": [{"markdown": item["markdown"].removeprefix("- "), "tekst": item["tekst"]} for item in section["items"]]}
                for section in version["secties"]
            ],
        }
        for version in _changelog()["versies"]
    ]
    return jsonify({"aantal": len(versions), "versies": versions})


@api.get("/changelog/export")
def export_changelog():
    """Every change as a row: formaat=json|csv|xlsx; soort, reeks, datum (comma-separated), q."""
    fmt = _export_format()
    rows = [
        {"versie": version["versie"], "datum": version["datum"], "reeks": version["reeks"], "soort": section["soort"], "tekst": item["markdown"].removeprefix("- ")}
        for version in _changelog()["versies"]
        for section in version["secties"]
        for item in section["items"]
    ]
    return _table(_matching(rows, facets=("soort", "reeks", "datum")), CHANGELOG_COLUMNS, "changelog", fmt)


@api.get("/verbruik")
def usage():
    """Paid calls per day; optional `van` and `tot` (inclusive)."""
    _require_trusted_user()
    usage = _service().verbruik
    summary = usage.summary(_date_param(request.args.get("van"), "van"), _date_param(request.args.get("tot"), "tot"))
    return jsonify({**summary, "vandaag": usage.status(_user()), "logboek": usage.entries()[-500:][::-1]})


@api.get("/verbruik/<datum>")
def usage_day(datum):
    _require_trusted_user()
    entries = _service().verbruik.day(_date_param(datum, "datum"))
    return jsonify(
        {
            "datum": datum,
            "aanroepen": sum(e.get("afbeeldingen", 1) for e in entries),
            "kosten_usd": round(sum(e.get("kosten_usd", 0) for e in entries), 4),
            "logboek": entries,
        }
    )


@api.get("/status")
def get_status():
    return jsonify(
        {
            "versie": __version__,
            "modus": current_app.config["DETECTIE_MODUS"],
            "detector": _service().detector.model,
            "upload": current_app.config["COMMONS_UPLOAD"],
            "gebruiker": _user(),
            "budget": _service().verbruik.status(_user()),
        }
    )


@api.get("/openapi.json")
def get_openapi():
    return jsonify(openapi_spec())
