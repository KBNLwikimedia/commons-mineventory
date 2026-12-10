"""REST API (functional design 11) and pages, with recorded Commons responses."""

import io
import json
import time
import re
from urllib.parse import quote
import zipfile
from pathlib import Path

import pytest
from conftest import ALBUM, ALBUM_MID, BOOK_OF_HOURS_MID

from cutter.openapi import openapi_spec

PAGE = f"/api/v1/bestand/{ALBUM_MID}/pagina/1"
BOOK = f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/pagina/1"


def test_find_file_by_url_title_and_mid(http):
    by_title = http.get("/api/v1/bestand", query_string={"titel": ALBUM}).get_json()
    by_url = http.get("/api/v1/bestand", query_string={"url": "https://commons.wikimedia.org/wiki/" + ALBUM.replace(" ", "_")}).get_json()
    by_mid = http.get(f"/api/v1/bestand/{ALBUM_MID}").get_json()
    assert by_title["mid"] == by_url["mid"] == by_mid["mid"] == ALBUM_MID
    assert by_mid["pagina_lijst"] == [{"n": 1, "afbeelding_url": f"/api/v1/bestand/{ALBUM_MID}/pagina/1/afbeelding?w=120"}]
    assert not any(key.startswith("_") for key in by_mid)


def test_errors_are_json_with_a_code(http):
    response = http.get("/api/v1/bestand")
    assert response.status_code == 400 and response.get_json()["code"] == "empty_input"
    response = http.get("/api/v1/bestand/X12")
    assert response.status_code == 400 and response.get_json()["code"] == "bad_mid"
    response = http.get("/api/v1/bestaat-niet")
    assert response.status_code == 404 and response.get_json()["code"] == "not_found"
    response = http.get("/api/v1/bestand", query_string={"url": "https://example.org/wiki/File:A.jpg"})
    assert response.status_code == 422 and response.get_json()["code"] == "not_commons"
    response = http.delete("/api/v1/status")
    assert response.status_code == 405 and response.get_json()["code"] == "method_not_allowed"


def test_commons_unreachable_gives_502(http):
    response = http.get("/api/v1/bestand", query_string={"titel": "File:Not recorded.jpg"})
    assert response.status_code == 502 and response.get_json()["code"] == "commons_unreachable"


def test_api_is_not_indexed(http):
    assert http.get("/api/v1/status").headers["X-Robots-Tag"] == "noindex, nofollow"


def test_page_and_image(http):
    page = http.get(PAGE).get_json()
    assert (page["breedte"], page["hoogte"], page["objecten"]) == (2000, 1429, [])
    image = http.get(PAGE + "/afbeelding?w=200")
    assert image.status_code == 200 and image.mimetype == "image/jpeg"
    assert http.get(PAGE + "/afbeelding?w=x").status_code == 400
    assert http.get(f"/api/v1/bestand/{ALBUM_MID}/pagina/2").status_code == 404


def test_get_never_detects(http):
    estimate = http.get(PAGE + "/detecties/raming", query_string={"prompt": "wapen"}).get_json()
    assert estimate["dry_run"] and estimate["aanroepen"]["termen"] == 1
    assert http.get(PAGE).get_json()["objecten"] == []
    assert http.get(PAGE + "/detecties").status_code == 405


def test_detect_select_save_and_export(http):
    created = http.post(PAGE + "/detecties", json={"prompt": "wapen en portret"})
    assert created.status_code == 201
    objects = created.get_json()["objecten"]
    ids = [o["id"] for o in objects]
    assert ids and all(o["masker_url"].endswith("/masker.png") for o in objects)

    chosen = http.patch(PAGE + "/objecten", json={"geselecteerd": ids[:1]}).get_json()["objecten"]
    assert [o["id"] for o in chosen if o["status"] == "geselecteerd"] == ids[:1]
    assert http.patch(PAGE + "/objecten", json={}).status_code == 400

    saved = http.post(PAGE + "/uitsneden", json={})
    assert saved.status_code == 201 and saved.get_json()["opgeslagen"] == ids[:1]
    listed = http.get(PAGE + "/uitsneden").get_json()
    assert listed["aantal"] == 1

    jpg = http.get(f"{PAGE}/objecten/{ids[0]}/uitsnede.jpg")
    png = http.get(f"{PAGE}/objecten/{ids[0]}/uitsnede.png")
    assert jpg.mimetype == "image/jpeg" and png.mimetype == "image/png"
    assert http.get(f"{PAGE}/objecten/{ids[0]}/uitsnede.jpg?w=100").status_code == 200
    assert http.get(f"{PAGE}/objecten/{ids[0]}/masker.png").mimetype == "image/png"

    # Show in folder: only on your own computer (debug, loopback), never on a server.
    from cutter import lokaal
    opened = []
    original = lokaal.show_in_folder
    lokaal.show_in_folder = opened.append
    app = http.application
    try:
        debug = app.debug
        app.debug = False
        assert http.post(f"{PAGE}/objecten/{ids[0]}/uitsnede/mapvenster").get_json()["code"] == "not_local"
        app.debug = True
        assert http.post(f"{PAGE}/objecten/{ids[0]}/uitsnede/mapvenster", environ_base={"REMOTE_ADDR": "10.0.0.5"}).status_code == 403
        assert http.post(f"{PAGE}/objecten/{ids[0]}/uitsnede/mapvenster").status_code == 204
        assert opened and opened[0].name.startswith(ids[0]) and opened[0].is_file()
        unsaved = [i for i in ids if i != ids[0]]
        if unsaved:
            assert http.post(f"{PAGE}/objecten/{unsaved[0]}/uitsnede/mapvenster").get_json()["code"] == "not_saved"
    finally:
        app.debug = debug
        lokaal.show_in_folder = original

    archive = zipfile.ZipFile(io.BytesIO(http.get(f"/api/v1/bestand/{ALBUM_MID}/export").data))
    names = archive.namelist()
    assert "LEESMIJ.txt" in names and "bestand.json" in names
    assert f"pagina_1/jpg/{ids[0]}.jpg" in names
    wikitext = archive.read(f"wikitekst/{ids[0]}.txt").decode("utf-8")
    assert "{{Extracted from|" + ALBUM + "}}" in wikitext
    exported = http.get(f"/api/v1/bestand/{ALBUM_MID}/export?formaat=json").get_json()
    assert exported["objecten"][0]["commons"]["bestandsnaam"].endswith(".png")  # with a shape: PNG, as on the Cut-out tab (Olaf 8-12-2026)
    assert http.get(f"/api/v1/bestand/{ALBUM_MID}/export?formaat=iiif").status_code == 400


def test_export_without_saved_objects(http):
    response = http.get(f"/api/v1/bestand/{ALBUM_MID}/export")
    assert response.status_code == 404 and response.get_json()["code"] == "nothing_saved"


def test_point_rectangle_and_mask(http):
    point = http.post(PAGE + "/detecties", json={"punt": {"x": 500, "y": 500}}).get_json()
    assert point["object"]["label"] == "klik"
    rect = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 10, "y": 10, "w": 300, "h": 200}}).get_json()
    assert rect["object"]["bron"] == "handmatig"
    refined = http.post(PAGE + "/detecties", json={"masker_voor": rect["object"]["id"]}).get_json()
    assert refined["object"]["masker"] is not None
    assert http.post(PAGE + "/detecties", json={"punt": {"x": "a"}}).status_code == 400


def test_regions_from_commons_and_their_concept(http):
    page = http.get(BOOK).get_json()
    assert page["regio_aantal"] == 13
    result = http.post(BOOK + "/detecties", json={"modus": "commons"}).get_json()
    regions = [o for o in result["objecten"] if o["bron"] == "commons"]
    assert len(regions) == 13
    catherine = next(o for o in regions if o["wikidata"] == "Q179718")
    concept = http.get(f"{BOOK}/objecten/{catherine['id']}/commons").get_json()
    assert concept["bestandsnaam"].startswith("Catherine of Alexandria – extracted from Book of Hours")
    assert concept["beeldt_af"][0]["q"] == "Q179718"

    changed = http.patch(f"{BOOK}/objecten/{catherine['id']}/commons", json={"formaat": "png", "caption": {"nl": "Catharina", "en": "Catherine"}}).get_json()
    assert changed["bestandsnaam"].endswith(".png") and changed["caption"]["nl"] == "Catharina"
    assert http.patch(f"{BOOK}/objecten/{catherine['id']}/commons", json={"formaat": "gif"}).get_json()["code"] == "invalid_concept"
    reset = http.patch(f"{BOOK}/objecten/{catherine['id']}/commons", json={"herstel": True}).get_json()
    assert reset["formaat"] == "jpg"


def test_upload_menu_check_and_no_upload(http):
    regions = http.post(BOOK + "/detecties", json={"modus": "commons"}).get_json()["objecten"]
    ids = [o["id"] for o in regions[:2]]
    http.post(BOOK + "/uitsneden", json={"ids": ids})
    menu = http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/commons").get_json()
    assert menu["aantal"] == 2 and menu["upload_aan"] is False
    assert all(item["gekozen"] for item in menu["uitsneden"])
    # The check only reads from Commons; unrecorded titles count as unreachable.
    check = http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/commons/controle")
    assert check.status_code in (200, 502)
    assert http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/commons/controle?objecten=geen-pagina").get_json()["code"] == "invalid_parameter"
    upload = http.post(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/commons/uploads", json={})
    assert upload.get_json()["code"] == "not_confirmed"
    upload = http.post(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/commons/uploads", json={"bevestigd": True})
    assert upload.status_code == 503 and upload.get_json()["code"] == "upload_disabled"


def test_object_patch_trash_and_restore(http):
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    assert http.patch(url, json={"bijschrift": {"tekst": "  Een   wapen "}}).get_json()["bijschrift"]["tekst"] == "Een wapen"
    assert http.patch(url, json={"onbekend": 1}).status_code == 400
    assert http.delete(url).get_json()["verwijderd"] == obj["id"]
    assert http.get(url).get_json()["in_prullenbak"] is True
    assert http.get("/api/v1/prullenbak").get_json()["aantal"] == 1
    # Put in the trash in another tab: renaming it in the first tab changes nothing (test 4, Olaf 1-12-2026).
    renamed = http.patch(url, json={"naam": "nog hier?"})
    assert renamed.status_code == 409 and renamed.get_json()["code"] == "object_in_trash"
    assert http.get(url).get_json().get("naam") is None
    assert http.patch(url, json={"prullenbak": True}).status_code == 200
    assert http.patch(url, json={"prullenbak": False}).get_json()["in_prullenbak"] is False
    http.delete(url)
    assert http.delete(f"/api/v1/prullenbak/{ALBUM_MID}/1/{obj['id']}").get_json()["over"] == 0


def test_description_with_dummy(http):
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/beschrijving"
    plan = http.get(url).get_json()
    assert plan["beschrijving"] is None and plan["betaald"] is False
    described = http.post(url, json={}).get_json()
    assert described["object"]["beschrijving"]["onderwerp_en"] == "Coat of arms"
    first = described["object"]["beschrijving"]
    other = http.post(url, json={"opnieuw": True, "aanwijzing": "alleen de rand"}).get_json()["object"]["beschrijving"]
    history = http.get(url + "/geschiedenis").get_json()["geschiedenis"]
    assert history[0]["tijdstempel"] == first["tijdstempel"] and other["aanwijzing"] == "alleen de rand"
    back = http.put(url, json={"versie": history[0]["versie"]}).get_json()["beschrijving"]
    assert back["tijdstempel"] == first["tijdstempel"] and back.get("aanwijzing") is None
    history = http.get(url + "/geschiedenis").get_json()["geschiedenis"]
    assert any(h.get("aanwijzing") == "alleen de rand" for h in history)
    assert http.put(url, json={"versie": "nooit"}).status_code == 404
    assert http.put(url, json={}).status_code == 400
    # One version of the history has a path of its own; an AI answer always stays (wish Olaf 6-12-2026).
    refused = http.delete(f"{url}/geschiedenis/{quote(history[0]['versie'], safe='')}")
    assert refused.status_code == 409 and refused.get_json()["code"] == "ai_version_kept"
    preview = http.get(url + "/invoer.jpg?marge=0.5")
    assert preview.status_code == 200 and preview.mimetype == "image/jpeg"
    # A larger version for the lightbox (never larger than the original piece; at most 4000 px).
    from PIL import Image as PILImage

    small = PILImage.open(io.BytesIO(preview.data)).size
    large = PILImage.open(io.BytesIO(http.get(url + "/invoer.jpg?marge=0.5&max=3000").data)).size
    assert max(large) >= max(small) and max(large) <= 3000
    assert http.get(url + "/invoer.jpg?max=veel").status_code == 400
    # The prompt the question would send, with the settings of the bulk describe dialog (free).
    shown = http.get(url + "/prompt?beschrijvingsniveau=caption&marge=0&aanwijzing=alleen%20het%20wapen").get_json()
    assert shown["beschrijvingsniveau"] == "caption" and shown["marge"] == 0 and shown["aanwijzing"] == "alleen het wapen"
    assert "alleen het wapen" in shown["prompt"]
    assert "alleen het wapen" not in http.get(url + "/prompt").get_json()["prompt"]
    assert http.get(url + "/prompt?beschrijvingsniveau=enorm").status_code == 400
    # A prompt of your own (pencil in "What is this?"): saved, used, rolled back, history.
    standard = http.get(url + "/prompt").get_json()
    assert standard["eigen"] is False and standard["prompt"] == standard["standaard_prompt"]
    mine = http.put(url + "/prompt", json={"prompt": "Describe the coat of arms.\n\nOnly the shield. "}).get_json()
    assert mine["eigen"] is True and mine["prompt"] == "Describe the coat of arms.\n\nOnly the shield."
    assert "alleen de rand" in http.get(url + "/prompt?aanwijzing=alleen%20de%20rand").get_json()["prompt"]
    asked = http.post(url, json={"opnieuw": True}).get_json()["object"]["beschrijving"]
    assert asked["prompt_eigen"] is True
    second = http.put(url + "/prompt", json={"prompt": "Second prompt"}).get_json()
    assert [h["tekst"] for h in second["geschiedenis"]] == ["Describe the coat of arms.\n\nOnly the shield."]
    back = http.delete(url + "/prompt").get_json()
    assert back["eigen"] is False and back["eigen_prompt"] is None and len(back["geschiedenis"]) == 2
    gone = http.delete(f"{url}/prompt/geschiedenis/{quote(back['geschiedenis'][0]['bewaard_op'], safe='')}").get_json()
    assert len(gone["geschiedenis"]) == 1
    assert http.delete(f"{url}/prompt/geschiedenis/nooit").status_code == 404
    assert http.put(url + "/prompt", json={"prompt": "  "}).status_code == 400
    wide = http.post(url, json={"opnieuw": True, "marge": 0.5}).get_json()
    assert wide["object"]["beschrijving"]["marge"] == 0.5
    hinted = http.post(url, json={"opnieuw": True, "aanwijzing": "alleen het wapen"}).get_json()
    assert hinted["object"]["beschrijving"]["aanwijzing"] == "alleen het wapen"
    assert http.post(url, json={"aanwijzing": 5}).status_code == 400
    described = http.post(url, json={"opnieuw": True}).get_json()
    assert described["object"]["beschrijving"]["aanwijzing"] is None
    ai_text = described["object"]["beschrijving"]["beschrijving_en"]
    edited = http.patch(url, json={"beschrijving_en": " A coat of arms. ", "onderwerp": "Wapen"}).get_json()["beschrijving"]
    assert edited["beschrijving_en"] == "A coat of arms." and edited["bewerkt"] is True
    assert edited["ai_origineel"]["beschrijving_en"] == ai_text
    # Back to the AI text: nothing is edited any more.
    back = http.patch(url, json={"beschrijving_en": ai_text, "onderwerp": edited["ai_origineel"]["onderwerp"]}).get_json()["beschrijving"]
    assert back["bewerkt"] is False and "ai_origineel" not in back
    assert http.patch(url, json={"soort": "x"}).status_code == 400
    typed = http.patch(url, json={"tekst_rond_beeld": "Wapen van X"}).get_json()["beschrijving"]
    assert typed["tekst_rond_beeld"] == "Wapen van X" and typed["bewerkt"] is True
    cleared = http.patch(url, json={"tekst_rond_beeld": ""}).get_json()["beschrijving"]
    assert not cleared["tekst_rond_beeld"]
    assert "beschrijving" not in http.delete(url).get_json()
    assert http.patch(url, json={"beschrijving": "x"}).status_code == 409
    overview = http.post(PAGE + "/inventaris", json={}).get_json()
    assert overview["inventaris"]["zoektermen"]
    # A new description of the image is a Commons caption by default (wish Olaf), at most 250 characters.
    assert overview["inventaris"]["beschrijvingsniveau"] == "caption"
    assert len(overview["inventaris"]["samenvatting"]) <= 250
    # One part of the overview: its own path.
    assert http.delete(PAGE + "/inventaris/zoektermen").get_json()["inventaris"]["zoektermen"] == []
    assert http.post(PAGE + "/inventaris/zoektermen", json={}).get_json()["inventaris"]["zoektermen"]
    assert http.delete(PAGE + "/inventaris/alles").status_code == 404
    # The detail level (the slider): fewer or more search terms, remembered with the overview.
    one = http.post(PAGE + "/inventaris/zoektermen", json={"detailniveau": "hoofdonderwerp"}).get_json()["inventaris"]
    assert len(one["zoektermen"]) == 1 and one["detailniveau"] == "hoofdonderwerp"
    many = http.post(PAGE + "/inventaris/zoektermen", json={"detailniveau": "details"}).get_json()["inventaris"]
    assert len(many["zoektermen"]) > 3 and many["detailniveau"] == "details"
    assert http.post(PAGE + "/inventaris/zoektermen", json={"detailniveau": "alles"}).status_code == 400
    http.post(PAGE + "/inventaris/zoektermen", json={"detailniveau": "normaal"})
    long = http.post(PAGE + "/inventaris/beschrijving", json={"beschrijvingsniveau": "uitgebreid"}).get_json()["inventaris"]
    assert long["beschrijvingsniveau"] == "uitgebreid"
    history = http.get(PAGE + "/inventaris/geschiedenis").get_json()["geschiedenis"]
    assert all("beschrijvingsniveau" in h for h in history)
    assert http.post(PAGE + "/inventaris/beschrijving", json={"beschrijvingsniveau": "eindeloos"}).status_code == 400
    # The description of the image by hand, with its earlier versions.
    first = http.get(PAGE + "/inventaris").get_json()["inventaris"]
    edited = http.patch(PAGE + "/inventaris", json={"samenvatting": "Met de hand."}).get_json()["inventaris"]
    assert edited["samenvatting"] == "Met de hand." and edited["bewerkt"] and edited["ai_origineel"]["samenvatting"] == first["samenvatting"]
    assert edited["zoektermen"] == first["zoektermen"] or edited["zoektermen"]
    answer = http.get(PAGE + "/inventaris/geschiedenis").get_json()
    history = answer["geschiedenis"]
    assert all(h["samenvatting"] != "Met de hand." for h in history)  # a hand edit is no whole version
    nl = answer["nl_geschiedenis"]
    assert nl[0]["samenvatting"] == first["samenvatting"] and nl[0]["blijft"] and answer["en_geschiedenis"] == []
    # Each language keeps its own versions (wish Olaf 9-12-2026): the AI text stays, one by hand can go.
    nl_path = PAGE + "/inventaris/nl/geschiedenis"
    assert http.delete(f"{nl_path}/{quote(nl[0]['bewaard_op'], safe='')}").status_code == 409
    http.patch(PAGE + "/inventaris", json={"samenvatting": "Nog eens."})
    gone = http.delete(nl_path).get_json()
    assert gone["gewist"] == 1 and [v["samenvatting"] for v in gone["nl_geschiedenis"]] == [first["samenvatting"]]
    assert len(http.post(nl_path, json={"terugzetten": True}).get_json()["nl_geschiedenis"]) == 2
    assert http.delete(PAGE + "/inventaris/fr/geschiedenis").status_code in (404, 405)
    assert http.patch(PAGE + "/inventaris", json={"onbekend": "x"}).status_code == 400
    back = http.put(PAGE + "/inventaris/beschrijving", json={"versie": history[0]["versie"]}).get_json()
    assert back["inventaris"]["samenvatting"] == first["samenvatting"] and not back["inventaris"].get("bewerkt")
    assert any(h["samenvatting"] == "Nog eens." for h in back["geschiedenis"])
    assert http.put(PAGE + "/inventaris/zoektermen", json={"versie": "x"}).status_code == 404
    gone = http.delete(f"{PAGE}/inventaris/geschiedenis/{quote(back['geschiedenis'][0]['versie'], safe='')}").get_json()["geschiedenis"]
    assert len(gone) == len(back["geschiedenis"]) - 1


def test_merge_duplicates_and_overviews(http):
    http.post(PAGE + "/detecties", json={"modus": "alles"})
    merged = http.post(PAGE + "/samenvoegingen", json={}).get_json()
    assert merged["samengevoegd"] >= 0
    all_objects = http.get("/api/v1/objecten?bron=dummy").get_json()
    assert all_objects["aantal"] == len(merged["objecten"])
    assert http.get("/api/v1/objecten?opgeslagen=1").get_json()["aantal"] == 0
    status = http.get("/api/v1/status").get_json()
    assert status["modus"] == "dummy" and status["upload"] is False and status["gebruiker"] is None
    usage = http.get("/api/v1/verbruik").get_json()
    assert usage["totaal"]["aanroepen"] == 0
    assert http.get("/api/v1/verbruik/2026-11-03").get_json()["aanroepen"] == 0
    assert http.get("/api/v1/verbruik?van=gisteren").status_code == 400


def test_paid_calls_need_a_login(app, http):
    app.extensions["detectiedienst"].detector.betaald = True
    try:
        response = http.post(PAGE + "/detecties", json={"prompt": "wapen"})
        assert response.status_code == 401 and response.get_json()["code"] == "login_required"
        # A session cookie is not a login (until OAuth sets one): even a forged one counts for nothing.
        with http.session_transaction() as session:
            session["gebruiker"] = "OlafJanssen"
        assert http.post(PAGE + "/detecties", json={"prompt": "wapen"}).status_code == 401
        # Locally, in debug mode, LOKALE_GEBRUIKER stands in for a login; not on the list: 403.
        app.debug = True
        app.config["LOKALE_GEBRUIKER"] = "Iemand"
        response = http.post(PAGE + "/detecties", json={"prompt": "wapen"})
        assert response.status_code == 403 and response.get_json()["code"] == "not_on_access_list"
        app.debug = False
        app.config["LOKALE_GEBRUIKER"] = ""
        # Free things stay free without a login.
        assert http.post(PAGE + "/detecties", json={"rechthoek": {"x": 0, "y": 0, "w": 50, "h": 50}}).status_code == 201
    finally:
        app.extensions["detectiedienst"].detector.betaald = False


# -- OpenAPI in sync with the routes (CLAUDE.md) ---------------------------------------------


def _flask_routes(app):
    routes = set()
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/api/v1"):
            continue
        path = re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", rule.rule[len("/api/v1"):])
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            routes.add((method.lower(), path))
    return routes


def test_openapi_describes_every_route_and_nothing_else(app):
    described = {(method, path) for path, ops in openapi_spec()["paths"].items() for method in ops}
    assert described == _flask_routes(app)


def test_openapi_served(http):
    spec = http.get("/api/v1/openapi.json").get_json()
    assert spec["openapi"].startswith("3.1") and spec["info"]["title"] == "Commons Mineventory API"


def test_docs_api_md_mentions_every_path(app):
    from cutter.config import ROOT_DIR

    text = (ROOT_DIR / "docs" / "api.md").read_text(encoding="utf-8")
    for _method, path in _flask_routes(app):
        assert path in text, path


# -- Pages -------------------------------------------------------------------------------------


def test_privacy_statement_in_both_languages(http):
    assert "Wat de app van jou verwerkt" in http.get("/privacy?uselang=nl").get_data(as_text=True)
    assert "What the app processes about you" in http.get("/privacy?uselang=en").get_data(as_text=True)


@pytest.mark.parametrize("path", ["/", "/objecten", "/commons?mid=M1", "/verbruik", "/docs", "/privacy", "/changelog", "/sitemap"])
def test_pages_render(http, path):
    response = http.get(path)
    assert response.status_code == 200
    assert "Commons Mineventory" in response.get_data(as_text=True)


def test_page_language_follows_uselang_then_session_then_browser(http):
    english = http.get("/", headers={"Accept-Language": "en-GB"}).get_data(as_text=True)
    assert '<html lang="en">' in english and "This is an experiment" in english
    dutch = http.get("/?uselang=nl").get_data(as_text=True)
    assert '<html lang="nl">' in dutch and "Dit is een experiment" in dutch
    remembered = http.get("/", headers={"Accept-Language": "en"}).get_data(as_text=True)
    assert '<html lang="nl">' in remembered


def test_page_embeds_config_and_texts(http):
    page = http.get("/?uselang=en&mid=M5").get_data(as_text=True)
    match = re.search(r'<script id="cutter-config" type="application/json">(.*?)</script>', page, re.S)
    config = json.loads(match.group(1))
    assert config["taal"] == "en" and config["teksten"]["input.open"] == "Open"
    assert config["start"]["mid"] == "M5" and config["modus"] == "dummy"
    assert "snel_zoeken" not in config  # removed in 0.21.0


def test_pages_use_built_assets_without_cdn(http):
    page = http.get("/").get_data(as_text=True)
    assert "unpkg" not in page and "jsdelivr" not in page and "cdn." not in page


def test_robots_and_sitemap(http):
    robots = http.get("/robots.txt").get_data(as_text=True)
    assert "Disallow: /api/" in robots and "Disallow: /commons" in robots
    sitemap = http.get("/sitemap.xml").get_data(as_text=True)
    assert "<loc>http://localhost/docs</loc>" in sitemap and "/api/" not in sitemap


def test_local_user_only_counts_in_debug_mode(app, http):
    app.config["LOKALE_GEBRUIKER"] = "OlafJanssen"
    app.extensions["detectiedienst"].detector.betaald = True
    try:
        app.debug = False
        assert http.get("/api/v1/status").get_json()["gebruiker"] is None
        assert http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["code"] == "login_required"
        app.debug = True
        assert http.get("/api/v1/status").get_json()["gebruiker"] == "OlafJanssen"
        assert "OlafJanssen (" in http.get("/").get_data(as_text=True)
    finally:
        app.debug = False
        app.extensions["detectiedienst"].detector.betaald = False


def test_back_link_on_every_page_but_the_start(http):
    assert 'class="cc-terug"' not in http.get("/").get_data(as_text=True)
    objects = http.get("/objecten?uselang=nl").get_data(as_text=True)
    assert 'href="/" data-terug>' in objects and "Terug naar de Commons Mineventory" in objects
    assert 'href="/?mid=M5">' in http.get("/commons?mid=M5").get_data(as_text=True)


def test_concept_carries_the_ai_texts(http):
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    assert http.get(url + "/commons").get_json()["ai"] is None
    http.post(url + "/beschrijving", json={})
    ai = http.get(url + "/commons").get_json()["ai"]
    assert ai["caption"]["en"] == "Coat of arms" and ai["beschrijving"]["nl"].startswith("Voorbeeldbeschrijving")


def test_own_caption_goes_through_the_concept_until_there_is_an_ai_description(http):
    """Olaf 8-12-2026: a caption written by hand (no AI description) becomes the Commons caption, the
    start of the file name and the description; saving the concept (the editor sends all of it) keeps
    only what differs from the proposal, so a caption written later still comes through."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    draft = http.get(url + "/commons").get_json()
    editable = {k: draft[k] for k in ("bestandsnaam", "formaat", "beschrijving", "caption", "datum", "maker", "categorieen")}
    editable["categorieen"] = draft["categorieen"] + [{"naam": "Coats of arms", "gekozen": True}]
    http.patch(url + "/commons", json=editable)  # the whole concept, with one change: a category
    http.patch(url, json={"bijschrift": {"tekst": "man met gekke spencer"}})
    after = http.get(url + "/commons").get_json()
    assert after["caption"]["nl"] == "man met gekke spencer"
    assert after["beschrijving"]["nl"] == "man met gekke spencer"
    assert after["bestandsnaam"].lower().startswith("man met gekke spencer")
    assert any(c["naam"] == "Coats of arms" for c in after["categorieen"])  # the change stays
    http.post(url + "/beschrijving", json={})  # an AI description: that one comes first again
    assert http.get(url + "/commons").get_json()["caption"]["nl"] != "man met gekke spencer"


def test_cutout_view_or_download_with_the_concept_name(http):
    obj = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 0, "y": 0, "w": 200, "h": 100}}).get_json()["object"]
    url = f"{PAGE}/objecten/{obj['id']}/uitsnede.jpg"
    shown = http.get(url).headers["Content-Disposition"]
    saved = http.get(url + "?download=1").headers["Content-Disposition"]
    assert shown.startswith("inline;") and saved.startswith("attachment;")
    # "Detail – extracted from …": an ASCII fallback and the full UTF-8 name.
    assert 'filename="Detail _ extracted from Album amicorum' in saved
    assert "filename*=UTF-8''Detail%20%E2%80%93%20extracted%20from%20Album" in saved and saved.endswith(".jpg")
    png = http.get(f"{PAGE}/objecten/{obj['id']}/uitsnede.png?download=1").headers["Content-Disposition"]
    assert png.endswith(".png")


def test_changes_only_from_the_app_itself(http):
    """CSRF: another website cannot make the browser change something or spend money."""
    url = PAGE + "/detecties"
    body = {"rechthoek": {"x": 0, "y": 0, "w": 50, "h": 50}}
    assert http.post(url, json=body, headers={"Origin": "https://evil.example"}).status_code == 403
    assert http.post(url, json=body, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert http.post(url, data="{}", headers={"Content-Type": "text/plain"}).status_code == 415
    assert http.post(url, json=body, headers={"Origin": "http://localhost", "Sec-Fetch-Site": "same-origin"}).status_code == 201
    assert http.get(PAGE, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 200  # reading stays open


def test_config_in_the_page_cannot_break_out_of_its_script(http):
    page = http.get("/?url=%3C!--%3Cscript%3E%3C/script%3E").get_data(as_text=True)
    config = page.split('<script id="cutter-config" type="application/json">', 1)[1].split("</script>", 1)[0]
    assert "<" not in config and "\\u003c!--" in config


@pytest.mark.parametrize("body", [
    {"punt": {"x": "NaN", "y": 1}},
    {"punt": {"x": 1}},
    {"punt": "midden"},
    {"rechthoek": {"x": "inf", "y": 0, "w": 10, "h": 10}},
    {"prompt": "wapen", "minscore": 2},
])
def test_wrong_detection_input_is_a_400(http, body):
    assert http.post(PAGE + "/detecties", json=body).status_code == 400


def test_wrong_ids_are_a_400(http):
    assert http.patch(PAGE + "/objecten", json={"geselecteerd": [["x"]]}).status_code == 400
    assert http.delete("/api/v1/prullenbak", json={"objecten": [{"mid": "M1"}]}).status_code == 400


def test_usage_and_emptying_the_trash_need_the_access_list_on_a_server(app, http):
    """On a server (no debug) the usage log (user names) and emptying everybody's trash
    are only for users on the access list; locally (debug) nothing changes."""
    testing = app.testing
    app.debug, app.testing = False, False  # as on a server
    try:
        assert http.get("/api/v1/verbruik").status_code == 403
        assert http.delete("/api/v1/prullenbak").status_code == 403
        app.debug = True  # locally
        assert http.get("/api/v1/verbruik").status_code == 200
    finally:
        app.debug, app.testing = False, testing


def test_old_paths_are_gone(http):
    """The paths from before 0.29.0 are gone since 0.33.9 (backlog 12e)."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    assert http.get(f"{PAGE}/object/{obj['id']}").status_code == 404
    new = http.get(f"{PAGE}/objecten/{obj['id']}")
    assert new.status_code == 200 and "Deprecation" not in new.headers
    assert http.patch(PAGE + "/objecten", json={"samenvoegen": True}).status_code == 400


def test_group_and_ungroup(http):
    found = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "flower"}).get_json()
    flowers = [o for o in found["objecten"] if o["zoekterm"] == "flower"]
    assert len(flowers) >= 1
    http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "bird"})
    page = http.get(PAGE).get_json()["objecten"]
    assert http.post(PAGE + "/groepen", json={"objecten": [page[0]["id"]]}).status_code == 400
    ids = [o["id"] for o in page[:2]]
    http.patch(f"{PAGE}/objecten/{ids[0]}", json={"bijschrift": {"tekst": "Boy in white sailor suit with box"}})
    made = http.post(PAGE + "/groepen", json={"objecten": ids})
    assert made.status_code == 201
    group = made.get_json()["object"]
    assert group["bron"] == "groep" and group["groep"]["aantal"] == 2 and group["masker"]["codering"] == "png"
    after = made.get_json()["objecten"]
    assert group["id"] in [o["id"] for o in after] and not set(ids) & {o["id"] for o in after}
    # The group's box holds both members; its mask PNG can be made.
    for member in group["groep"]["leden"]:
        b, g = member["box"], group["box"]
        assert g["x"] <= b["x"] and g["y"] <= b["y"] and b["x"] + b["w"] <= g["x"] + g["w"] and b["y"] + b["h"] <= g["y"] + g["h"]
    assert http.get(f"{PAGE}/objecten/{group['id']}/masker.png").status_code == 200
    # The members' cut-outs can still be shown (the ungroup confirmation lists them).
    assert http.get(f"{PAGE}/objecten/{ids[0]}/uitsnede.jpg?w=96").status_code == 200
    assert group["groep"]["leden"][0]["label_nl"]
    # A new search does not put the members back on their own.
    http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "flower, bird"})
    assert not set(ids) & {o["id"] for o in http.get(PAGE).get_json()["objecten"]}
    # The members keep what names them: the ungroup confirmation names them as the list does.
    assert any((m.get("bijschrift") or {}).get("tekst") == "Boy in white sailor suit with box" for m in group["groep"]["leden"])
    back = http.delete(f"{PAGE}/groepen/{group['id']}").get_json()["objecten"]
    assert next(o for o in back if o["id"] == ids[0])["bijschrift"]["tekst"] == "Boy in white sailor suit with box"
    assert set(ids) <= {o["id"] for o in back} and group["id"] not in [o["id"] for o in back]
    assert http.delete(f"{PAGE}/groepen/{ids[0]}").status_code == 400
    # Group all objects of one search term.
    named = http.post(PAGE + "/groepen", json={"objecten": ids, "naam": "  Vogels  en bloemen "}).get_json()["object"]
    assert named["label_nl"] == named["label_en"] == "Vogels en bloemen"
    http.delete(f"{PAGE}/groepen/{named['id']}")
    by_term = http.post(PAGE + "/groepen", json={"zoekterm": "bird"})
    birds = [o for o in back if o["zoekterm"] == "bird"]
    assert by_term.status_code == (201 if len(birds) >= 2 else 400)


def test_no_completion_without_a_shape(http):
    """A drawn rectangle has no transparent part: completing it is refused, nothing is paid (wish Olaf 9-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 10, "y": 10, "w": 200, "h": 150}}).get_json()["object"]
    answer = http.post(f"{PAGE}/objecten/{obj['id']}/aanvulling", json={})
    assert answer.status_code == 409 and answer.get_json()["code"] == "no_shape"


def test_ai_completed_version(http):
    found = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "cat"}).get_json()
    obj = found["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    plan = http.get(url + "/aanvulling").get_json()
    assert plan["aangevuld"] is None and plan["model"] == "muse-image-1.0" and plan["betaald"] is False
    assert http.get(url + "/aangevuld.png").status_code == 404
    made = http.post(url + "/aanvulling", json={})
    assert made.status_code == 201
    note = made.get_json()["object"]["aangevuld"]
    assert note["model"] == "muse-image-1.0" and note["uit_cache"] is False and note["afmetingen"][0] > 0
    assert note["onderwerp"] in note["prompt"] and "missing parts" in note["prompt"]
    image = http.get(url + "/aangevuld.png")
    assert image.status_code == 200 and image.data[:4] == b"\x89PNG"
    assert "(AI-augmented).png" in image.headers.get("Content-Disposition", "")
    overlay = http.get(url + "/aangevuld-ingevuld.png")
    assert overlay.status_code == 200 and overlay.data[1:4] == b"PNG"
    assert http.post(url + "/aanvulling", json={}).get_json()["uit_cache"] is True  # the same cut-out: from the cache
    assert http.delete(url + "/aanvulling").get_json()["object"]["aangevuld"] is None


def test_completion_request_has_no_search():
    from cutter.aanvulling import build_request, prepare

    body = build_request("muse-image-1.0", "x", "data:image/png;base64,", "10x10")
    assert body["tool_enablement"] == {"enable_image_search": False, "enable_web_search": False, "enable_shell": False}
    import io
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGBA", (3000, 1000), (0, 0, 0, 0)).save(buffer, format="PNG")
    sent, size = prepare(buffer.getvalue())
    assert size == "1536x512" and Image.open(io.BytesIO(sent)).getpixel((5, 5)) == (255, 255, 255)



def test_white_background_keeps_white_inside():
    import numpy as np
    from cutter.aanvulling import white_background

    pixels = np.full((60, 80, 3), 255, dtype=np.uint8)
    pixels[10:50, 20:60] = (90, 60, 30)  # a brown subject
    pixels[25:35, 35:45] = 255  # with a white patch inside
    background = white_background(pixels)
    assert background[0, 0] and background[59, 79]  # the edge is background
    assert not background[30, 40]  # the white patch inside is not
    assert not background[15, 25]  # nor the subject



def test_completion_subject_of_a_group():
    from cutter.aanvulling import subject

    group = {"label": "groep", "groep": {"leden": [{"label": "cardboard box"}, {"label": "boy", "bijschrift": {"tekst": "Boy in white sailor suit"}}]}}
    assert subject(group) == "cardboard box and Boy in white sailor suit"
    assert subject({**group, "groep": {**group["groep"], "naam": "Boy with box"}}) == "Boy with box"
    assert subject({**group, "beschrijving": {"onderwerp_en": "boy carrying a box"}}) == "boy carrying a box"



def test_rename_object(http):
    found = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "basket"}).get_json()
    obj = found["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    assert http.patch(url, json={"naam": "  Mand met  fruit "}).get_json()["naam"] == "Mand met fruit"
    assert http.patch(url, json={"naam": 3}).status_code == 400
    assert "naam" not in http.patch(url, json={"naam": ""}).get_json()


def test_link_object_to_an_item_and_back(http):
    """PATCH {"item": {"q", "label"}} links an object to a depicts item (rename to its word,
    wish Olaf); null removes the link."""
    found = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "basket"}).get_json()
    url = f"{PAGE}/objecten/{found['objecten'][0]['id']}"
    linked = http.patch(url, json={"naam": "doll", "item": {"q": "Q168658", "label": "doll", "via": "naam"}}).get_json()
    assert linked["naam"] == "doll" and linked["wikidata"] == "Q168658"
    # How it got linked, for "Wat staat hierop?" (wish Olaf 10-12-2026); without "via": by hand.
    assert linked["herkomst"]["item"] == "Q168658" and linked["herkomst"]["item_via"] == "naam"
    assert http.patch(url, json={"item": {"q": "doll"}}).status_code == 400
    assert http.patch(url, json={"item": {"q": "Q168658", "via": "ai"}}).status_code == 400
    by_hand = http.patch(url, json={"item": {"q": "Q168658", "label": "doll"}}).get_json()
    assert by_hand["herkomst"]["item_via"] == "hand"
    unlinked = http.patch(url, json={"item": None}).get_json()
    assert not unlinked.get("wikidata") and "item_via" not in unlinked["herkomst"]



def test_detection_says_where_hits_went(http):
    first = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "grape bunch"}).get_json()
    assert first["nieuw"] and first["elders"] == {"samengevoegd": [], "in_groep": [], "in_prullenbak": []}
    # One of them to the trash: searching again does not bring it back, and says so.
    gone = first["nieuw"][0]
    http.delete(f"{PAGE}/objecten/{gone}")
    again = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "grape bunch"}).get_json()
    assert gone not in again["nieuw"] and gone in again["elders"]["in_prullenbak"]


def test_a_hit_merged_into_a_trashed_object_names_that_object_to_restore(http):
    """A hit that is a merged duplicate of an object in the trash: "in_prullenbak" names the object in
    the trash, so Restore finds it (Olaf 10-12-2026: Restore said "Not found")."""
    import json as _json, os
    from pathlib import Path
    first = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "grape bunch"}).get_json()
    gone = first["nieuw"][0]
    http.delete(f"{PAGE}/objecten/{gone}")
    # As after a merge: the thrown-away object has another id and holds the hit's id as a duplicate.
    path = next(Path(os.environ["UITVOER_DIR"]).glob("**/pagina_1/objecten.json"))
    data = _json.loads(path.read_text(encoding="utf-8"))
    holder = next(o for o in data["prullenbak"] if o["id"] == gone)
    holder["id"] = "obj-houder0001"
    holder["ook"] = [{"id": gone, "label": holder.get("label")}]
    path.write_text(_json.dumps(data), encoding="utf-8")
    again = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "grape bunch"}).get_json()
    assert again["elders"]["in_prullenbak"] == ["obj-houder0001"]
    assert http.patch(f"{PAGE}/objecten/obj-houder0001", json={"prullenbak": False}).status_code == 200



def test_completion_subject_never_an_internal_label():
    from cutter.aanvulling import subject

    assert subject({"label": "klik"}) == "an object"
    assert subject({"label": "klik", "naam": "lute"}) == "lute"
    assert subject({"label": "rechthoek", "bijschrift": {"tekst": "Een luit"}}) == "Een luit"
    assert subject({"label": "lute"}) == "lute"


def test_detect_a_depicts_item_links_the_found_objects(http):
    """Backlog 26: a search for a depicts item already on Commons gives what is found that item."""
    result = http.post(PAGE + "/detecties", json={"prompt": "church", "items": {"Church": "Q16970"}}).get_json()
    fresh = [o for o in result["objecten"] if o["id"] in result["nieuw"]]
    assert fresh and all(o["wikidata"] == "Q16970" for o in fresh)
    concept = http.get(f"{PAGE}/objecten/{fresh[0]['id']}/commons").get_json()
    assert concept["beeldt_af"][0]["q"] == "Q16970"
    bad = http.post(PAGE + "/detecties", json={"prompt": "church", "items": {"church": "kerk"}})
    assert bad.status_code == 400 and bad.get_json()["code"] == "invalid_body"


def test_detect_a_depicts_item_takes_its_dutch_label(http):
    result = http.post(BOOK + "/detecties", json={"prompt": "saint", "items": {"saint": "Q179718"}}).get_json()
    fresh = [o for o in result["objecten"] if o["id"] in result["nieuw"]]
    assert fresh and all(o["wikidata"] == "Q179718" for o in fresh)
    assert all(o["label_nl"] == "Catharina van Alexandrië" for o in fresh), [o["label_nl"] for o in fresh]
    # Stored, not only shown: the concept (read back from the page store) has the Dutch label.
    concept = http.get(f"{BOOK}/objecten/{fresh[0]['id']}/commons").get_json()
    assert concept["beeldt_af"][0] == {"q": "Q179718", "label": "Catharina van Alexandrië"}


def test_remove_only_the_sam_shape_of_a_region(http):
    """Removing the transparent PNG of a region with a SAM shape (free), and Undo."""
    regions = http.post(BOOK + "/detecties", json={"modus": "commons"}).get_json()["objecten"]
    region = next(o for o in regions if o["bron"] == "commons")
    original = region["box"]
    shaped = http.post(BOOK + "/detecties", json={"masker_voor": region["id"]}).get_json()["object"]
    assert shaped["masker"] and shaped["box_regio"] == original
    nothing = http.post(f"{BOOK}/objecten/{region['id']}/vorm/terug")
    assert nothing.status_code == 409 and nothing.get_json()["code"] == "no_removed_shape"
    back = http.delete(f"{BOOK}/objecten/{region['id']}/vorm").get_json()["object"]
    assert back["masker"] is None and back["box"] == original and "box_regio" not in back
    assert back["vorm_terug"] is True and "vorm_weg" not in back
    again = http.delete(f"{BOOK}/objecten/{region['id']}/vorm")
    assert again.status_code == 409 and again.get_json()["code"] == "no_shape"
    # Undo: the same shape comes back, without a new (paid) call to SAM.
    restored = http.post(f"{BOOK}/objecten/{region['id']}/vorm/terug").get_json()["object"]
    assert restored["masker"] == shaped["masker"] and restored["box"] == shaped["box"] and restored["box_regio"] == original
    assert "vorm_terug" not in restored
    assert http.get(f"{BOOK}/objecten/{region['id']}/uitsnede.png").status_code == 200


def test_read_a_file_again_from_commons(http, app):
    """A POST (it replaces the cache) that reads the file again; GET stays from the cache."""
    first = http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}").get_json()
    again = http.post(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/opnieuw-lezen", json={})
    assert again.status_code == 200 and again.get_json()["mid"] == first["mid"]
    assert again.get_json()["sdc"]["captions"] == first["sdc"]["captions"]
    assert http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}/opnieuw-lezen").status_code == 405


def test_fresh_reads_skip_the_cache():
    from cutter.commons import CommonsClient

    asked = []

    class Fetcher:
        def get(self, url, max_age=None, store=True):
            asked.append(max_age)
            return b'{"query": {}}'

    client = CommonsClient(Fetcher(), max_age=86400)
    client._json({"titles": "File:X.jpg"})
    with client.fresh():
        client._json({"titles": "File:X.jpg"})
    client._json({"titles": "File:X.jpg"})
    assert asked == [86400, 0, 86400]


def test_describe_an_object_with_a_length(http):
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    result = http.post(f"{PAGE}/objecten/{obj['id']}/beschrijving", json={"beschrijvingsniveau": "caption"}).get_json()
    assert result["object"]["beschrijving"]["beschrijvingsniveau"] == "caption"
    bad = http.post(f"{PAGE}/objecten/{obj['id']}/beschrijving", json={"beschrijvingsniveau": "roman"})
    assert bad.status_code == 400


def test_deduplicate_only_among_some_objects(app, http):
    """Ontdubbelen with a list of ids: only duplicates among those are merged."""
    from cutter.api import _page_file, _service

    http.post(PAGE + "/detecties", json={"prompt": "wapen"})
    with app.test_request_context():
        service = _service()
        file = _page_file(ALBUM_MID, 1)
        store = service._load_store(file, 1)
        base = store["objecten"][0]
        store["objecten"].append({**base, "id": "obj-tweeling", "bron": "handmatig", "masker": None})
        service._write_store(file, 1, store)
    alone = http.post(PAGE + "/samenvoegingen", json={"objecten": ["obj-tweeling"]}).get_json()
    assert alone["samengevoegd"] == 0
    both = http.post(PAGE + "/samenvoegingen", json={"objecten": [base["id"], "obj-tweeling"]}).get_json()
    assert both["samengevoegd"] == 1
    assert http.post(PAGE + "/samenvoegingen", json={"objecten": "a"}).status_code == 400


def test_duplicates_of_a_group_member_merge_into_that_member(app, http):
    """A find that shows the same as a member of a group goes into that member, which stays itself
    and keeps the depicts item; Ontdubbelen does the same and says which went into which (wish Olaf)."""
    from cutter.api import _page_file, _service

    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    http.post(PAGE + "/detecties", json={"prompt": "bird"})
    page = http.get(PAGE).get_json()["objecten"]
    members = [o["id"] for o in page[:2]]
    group = http.post(PAGE + "/groepen", json={"objecten": members}).get_json()["object"]
    with app.test_request_context():
        service = _service()
        file = _page_file(ALBUM_MID, 1)
        store = service._load_store(file, 1)
        stored = next(o for o in store["objecten"] if o["id"] == group["id"])
        first = stored["groep"]["leden"][0]
        twin = {**first, "id": "obj-koffer", "zoekterm": "suitcase", "label": "suitcase", "score": 0.99, "wikidata": "Q200814", "masker": None}
        twin.pop("ook", None)
        # A new find: through the same path as a detection.
        service._merge_into_page(file, 1, [dict(twin)])
        after = service._load_store(file, 1)
        top = [o["id"] for o in after["objecten"]]
        assert "obj-koffer" not in top
        member = next(o for o in after["objecten"] if o["id"] == group["id"])["groep"]["leden"][0]
        assert member["id"] == first["id"] and member["wikidata"] == "Q200814"
        assert "obj-koffer" in [e["id"] for e in member["ook"]]
        # A duplicate already on the page: Ontdubbelen puts it into the member.
        after["objecten"].append({**twin, "id": "obj-koffer-2"})
        service._write_store(file, 1, after)
    result = http.post(PAGE + "/samenvoegingen", json={}).get_json()
    assert result["samengevoegd"] == 1
    assert result["paren"][0]["weg"]["id"] == "obj-koffer-2" and result["paren"][0]["in"]["id"] == first["id"]
    assert "obj-koffer-2" not in [o["id"] for o in result["objecten"]]
    shown = next(o for o in result["objecten"] if o["id"] == group["id"])
    assert shown["groep"]["leden"][0]["wikidata"] == "Q200814"


def test_remove_a_wrong_also_found_word_and_undo(app, http):
    """The doll was also found as "boy": remove that word, it stays away on a new search, and Undo brings it back."""
    from cutter.api import _page_file, _service

    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    with app.test_request_context():
        service = _service()
        file = _page_file(ALBUM_MID, 1)
        store = service._load_store(file, 1)
        doll = store["objecten"][0]
        doll["ook"] = [{"id": "obj-boy", "bron": "sam", "label": "boy", "zoekterm": "boy", "score": 0.5, "box": doll["box"]}, {"id": "obj-child", "bron": "sam", "label": "child", "zoekterm": "child", "score": 0.5, "box": doll["box"]}]
        service._write_store(file, 1, store)
    base = f"{PAGE}/objecten/{doll['id']}"
    gone = http.delete(base + "/ook/Boy")
    assert gone.status_code == 200
    assert [e["zoekterm"] for e in gone.get_json()["object"]["ook"]] == ["child"]
    assert http.delete(base + "/ook/boy").status_code == 404
    with app.test_request_context():
        # Found again by a new search: it does not come back on its own, nor merge in again.
        service._merge_into_page(file, 1, [{"id": "obj-boy", "bron": "sam", "zoekterm": "boy", "label": "boy", "score": 0.9, "box": doll["box"], "status": "kandidaat"}])
        after = service._load_store(file, 1)
        assert "obj-boy" not in [o["id"] for o in after["objecten"]]
        assert [e["zoekterm"] for e in next(o for o in after["objecten"] if o["id"] == doll["id"])["ook"]] == ["child"]
    back = http.post(base + "/ook", json={"woord": "boy"})
    assert back.status_code == 201 and {e["zoekterm"] for e in back.get_json()["object"]["ook"]} == {"child", "boy"}
    assert http.post(base + "/ook", json={}).status_code == 400


def test_start_an_image_over(app, http):
    """GET …/werk says what is kept; DELETE removes it all (objects, trash, saved cut-outs), keeps the cache."""
    from cutter.api import _page_file, _service

    found = http.post(PAGE + "/detecties", json={"prompt": "flower"}).get_json()["objecten"]
    http.delete(f"{PAGE}/objecten/{found[0]['id']}")
    http.post(PAGE + "/uitsneden", json={"ids": [found[1]["id"]]})
    kept = http.get(f"/api/v1/bestand/{ALBUM_MID}/werk").get_json()
    assert kept["paginas"] == 1 and kept["prullenbak"] == 1 and kept["objecten"] == len(found) - 1 and kept["opgeslagen"] == 1
    gone = http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk").get_json()["verwijderd"]
    assert gone == {**kept, "ai_opnieuw": False}
    assert http.get(f"/api/v1/bestand/{ALBUM_MID}/werk").get_json()["objecten"] == 0
    assert http.get(PAGE).get_json()["objecten"] == []
    with app.test_request_context():
        assert not list(_service()._file_dir(_page_file(ALBUM_MID, 1)).glob("pagina_*"))
    # The same search again comes from the cache: the objects are back.
    assert http.post(PAGE + "/detecties", json={"prompt": "flower"}).get_json()["objecten"]
    assert http.delete("/api/v1/bestand/X1/werk").status_code == 400


def test_start_over_with_asking_the_ai_anew(app, http, monkeypatch):
    """With ?ai=opnieuw the earlier AI answers in the cache no longer count for the image; new ones do."""
    from cutter.api import _page_file, _service

    first = http.post(PAGE + "/inventaris", json={}).get_json()
    assert http.post(PAGE + "/inventaris", json={}).get_json()["uit_cache"] is True
    assert first["uit_cache"] is False
    http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk")  # keep earlier answers
    assert http.post(PAGE + "/inventaris", json={}).get_json()["uit_cache"] is True
    time.sleep(0.05)
    gone = http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk?ai=opnieuw").get_json()["verwijderd"]
    assert gone["ai_opnieuw"] is True
    time.sleep(0.05)
    assert http.post(PAGE + "/inventaris", json={}).get_json()["uit_cache"] is False  # a new answer
    assert http.post(PAGE + "/inventaris", json={}).get_json()["uit_cache"] is True  # which counts again
    with app.test_request_context():
        folder = _service()._file_dir(_page_file(ALBUM_MID, 1))
    http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk")
    assert not (folder / "ai_opnieuw_vanaf.json").exists()


def test_start_over_gets_past_a_locked_empty_folder(app, http, monkeypatch):
    """An empty folder Windows keeps locked does not stop starting over; the mark for asking anew is written."""
    import shutil as real_shutil

    from cutter.api import _page_file, _service

    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    original = real_shutil.rmtree

    def stubborn(path, ignore_errors=False, **kw):
        original(path, ignore_errors=True)
        (Path(path) / "jpg").mkdir(parents=True, exist_ok=True)  # an empty folder that stays behind
        if not ignore_errors:
            raise PermissionError("locked")

    monkeypatch.setattr("cutter.detectie.dienst.shutil.rmtree", stubborn)
    gone = http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk?ai=opnieuw")
    assert gone.status_code == 200 and gone.get_json()["verwijderd"]["ai_opnieuw"] is True
    with app.test_request_context():
        assert (_service()._file_dir(_page_file(ALBUM_MID, 1)) / "ai_opnieuw_vanaf.json").exists()
    assert http.get(PAGE).get_json()["objecten"] == []


def test_fresh_detection_skips_the_saved_answer(app, http, monkeypatch):
    """"vers": true asks the detector again for a term that has a saved answer (wish Olaf)."""
    service = app.extensions["detectiedienst"]
    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    estimate = http.get(PAGE + "/detecties/raming?prompt=flower").get_json()["aanroepen"]
    assert estimate["in_cache"] == 1 and estimate["uit_cache"] == 1 and not estimate["vers"]
    fresh = http.get(PAGE + "/detecties/raming?prompt=flower&vers=1").get_json()["aanroepen"]
    assert fresh["in_cache"] == 1 and fresh["uit_cache"] == 0 and fresh["vers"]
    calls = []
    original = service.detector.detect

    def counting(*args, **kwargs):
        calls.append(args[1])
        return original(*args, **kwargs)

    monkeypatch.setattr(service.detector, "detect", counting)
    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    assert calls == []  # from the saved answer
    assert http.post(PAGE + "/detecties", json={"prompt": "flower", "vers": True}).status_code == 201
    assert calls == ["flower"]


def test_start_over_moves_the_page_folder_aside_first(app, http):
    """The page folder goes under another name first, so a locked leftover never blocks the page."""
    from cutter.api import _page_file, _service

    http.post(PAGE + "/detecties", json={"prompt": "flower"})
    with app.test_request_context():
        folder = _service()._file_dir(_page_file(ALBUM_MID, 1))
        (folder / "_weg_pagina_1_old").mkdir()  # left over from an earlier start-over
    http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk")
    assert not list(folder.glob("pagina_*")) and not list(folder.glob("_weg_*"))
    assert http.post(PAGE + "/detecties", json={"prompt": "flower"}).status_code == 201


def test_a_locked_file_gives_a_clear_message(app, http, monkeypatch):
    """Permission denied (a folder Windows keeps open) is a 409 with its own code, not a bare 500."""
    service = app.extensions["detectiedienst"]

    def locked(*args, **kwargs):
        raise PermissionError(13, "Permission denied", "uitvoer/M1/pagina_1/sam")

    monkeypatch.setattr(service, "detect", locked)
    answer = http.post(PAGE + "/detecties", json={"prompt": "flower"})
    assert answer.status_code == 409 and answer.get_json()["code"] == "files_in_use"


def test_start_over_only_for_trusted_users_on_a_server(app, http):
    app.testing = False
    assert http.delete(f"/api/v1/bestand/{ALBUM_MID}/werk").status_code == 403


def test_merging_keeps_the_depicts_item(app):
    """Car (located for Q1420) merged into vintage car keeps the link to the item."""
    from cutter.api import _page_file, _service

    with app.test_request_context():
        service = _service()
        file = _page_file(ALBUM_MID, 1)
        box = {"x": 10, "y": 10, "w": 100, "h": 100}
        a = {"id": "obj-a", "bron": "sam", "score": 0.9, "box": box, "zoekterm": "vintage car", "status": "kandidaat"}
        b = {"id": "obj-b", "bron": "sam", "score": 0.5, "box": box, "zoekterm": "car", "wikidata": "Q1420", "status": "kandidaat"}
        merged = service._absorb(file, 1, a, b)
        assert merged["id"] == "obj-a" and merged["wikidata"] == "Q1420"


def test_item_labels_and_descriptions(app, http, monkeypatch):
    """GET /wikidata/items: label and description per item, only valid Q-ids, at most 50."""
    client = app.extensions["commons"]
    asked = []

    def info(ids):
        asked.append(ids)
        return {q: {"label": {"nl": "koplamp", "en": "headlamp"}, "beschrijving": {"nl": "lamp voorop", "en": "lamp at the front"}} for q in ids}

    monkeypatch.setattr(client, "item_info", info)
    items = http.get("/api/v1/wikidata/items?ids=Q869713|kerk|Q869713").get_json()["items"]
    assert items == {"Q869713": {"label": {"nl": "koplamp", "en": "headlamp"}, "beschrijving": {"nl": "lamp voorop", "en": "lamp at the front"}}}
    assert asked == [["Q869713"]]
    assert http.get("/api/v1/wikidata/items").get_json() == {"items": {}}


def test_logo_of_an_item_through_the_server(app, http, monkeypatch):
    """GET /wikidata/{q}/logo: the logo (P154) as an image through the server; 404 without one."""
    client = app.extensions["commons"]
    asked = []

    def thumbnail(qid, width=120, prop="P18"):
        asked.append((qid, width, prop))
        return b"\x89PNG fake" if qid == "Q1526131" else None

    monkeypatch.setattr(client, "item_thumbnail", thumbnail)
    found = http.get("/api/v1/wikidata/Q1526131/logo?w=32")
    assert found.status_code == 200 and found.mimetype == "image/png"
    assert asked[-1] == ("Q1526131", 32, "P154")
    assert http.get("/api/v1/wikidata/Q42/logo").status_code == 404
    assert http.get("/api/v1/wikidata/X1/logo").status_code == 400


def test_item_files_skip_deprecated_statements(client, monkeypatch):
    entities = [("Q1", {"claims": {"P154": [{"rank": "deprecated", "mainsnak": {"datavalue": {"value": "Old.svg"}}}, {"rank": "normal", "mainsnak": {"datavalue": {"value": "KB logo.svg"}}}]}}), ("Q2", {"claims": {}})]
    monkeypatch.setattr(client, "_wikidata_entities", lambda ids, props, **kw: entities)
    assert client.item_files(["Q1", "Q2"], "P154") == {"Q1": "KB logo.svg"}


def test_original_data_and_draft(http):
    """The window for the whole image (9.7): proposals and a draft; nothing goes to Commons."""
    found = http.post(BOOK + "/detecties", json={"modus": "commons"}).get_json()
    data = http.get(BOOK + "/origineel").get_json()
    assert data["op_commons"]["beeldt_af"] and data["concept"] is None
    chosen = {row["q"]: row for row in data["gekozen"]}
    assert "Q179718" in chosen and chosen["Q179718"]["objecten"][0]["positie"].startswith("pct:")
    body = {
        "beeldt_af": [{"q": "Q179718", "label": "Catharina", "met_positie": True, "objecten": [found["objecten"][0]["id"]], "bron": "gekozen"}],
        "positie_bij_bestaande": [],
        "captions": {"nl": {"keuze": "toevoegen", "tekst": "Een getijdenboek  met heiligen."}},
    }
    saved = http.put(BOOK + "/origineel", json=body).get_json()["concept"]
    assert saved["captions"]["nl"]["tekst"] == "Een getijdenboek met heiligen." and saved["bewaard_op"]
    assert http.get(BOOK + "/origineel").get_json()["concept"]["beeldt_af"][0]["q"] == "Q179718"
    too_long = {**body, "captions": {"nl": {"keuze": "toevoegen", "tekst": "x" * 251}}}
    assert http.put(BOOK + "/origineel", json=too_long).status_code == 400
    assert http.put(BOOK + "/origineel", json={"beeldt_af": [{"q": "kerk"}]}).status_code == 400
    # Boxes for an existing statement: which of the found objects (wish Olaf 13-11-2026);
    # a bare Q-id (older drafts) still works.
    boxes = {**body, "positie_bij_bestaande": [{"q": "Q40662", "objecten": ["a", "b"]}, "Q1"]}
    kept = http.put(BOOK + "/origineel", json=boxes).get_json()["concept"]["positie_bij_bestaande"]
    assert kept == [{"q": "Q40662", "objecten": ["a", "b"]}, {"q": "Q1", "objecten": None}]
    assert http.put(BOOK + "/origineel", json={**body, "positie_bij_bestaande": [{"q": "hoed"}]}).status_code == 400
    # A caption in another language, your own text (wish Olaf 13-11-2026); not a language name.
    other = {**body, "captions": {"de": {"keuze": "toevoegen", "tekst": "Ein Stundenbuch."}, "zh-hans": {"keuze": "toevoegen", "tekst": "时祷书"}}}
    assert set(http.put(BOOK + "/origineel", json=other).get_json()["concept"]["captions"]) == {"de", "zh-hans"}
    assert http.put(BOOK + "/origineel", json={**body, "captions": {"Duits": {"keuze": "toevoegen", "tekst": "x"}}}).status_code == 400


def test_ai_completed_versions_and_own_prompt(http):
    """Your own prompt for the AI-completed version, and earlier versions to use again."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    plan = http.get(url + "/aanvulling").get_json()
    assert "Complete it" in plan["standaard_prompt"]
    first = http.post(url + "/aanvulling", json={}).get_json()["object"]["aangevuld"]
    own = http.post(url + "/aanvulling", json={"prompt": "Complete the  shield only."}).get_json()["object"]
    assert own["aangevuld"]["prompt"] == "Complete the shield only." and own["aangevuld"]["prompt_eigen"] is True
    assert [h["sleutel"] for h in own["aangevuld_geschiedenis"]] == [first["sleutel"]]
    assert http.get(url + f"/aangevuld.png?sleutel={first['sleutel']}").status_code == 200
    back = http.put(url + "/aanvulling", json={"sleutel": first["sleutel"]}).get_json()["object"]
    assert back["aangevuld"]["sleutel"] == first["sleutel"] and back["aangevuld_geschiedenis"][0]["sleutel"] == own["aangevuld"]["sleutel"]
    removed = http.delete(url + "/aanvulling").get_json()["object"]
    assert removed["aangevuld"] is None and len(removed["aangevuld_geschiedenis"]) == 2
    gone = http.delete(url + f"/aanvulling/geschiedenis/{first['sleutel']}").get_json()["object"]
    assert [h["sleutel"] for h in gone["aangevuld_geschiedenis"]] == [own["aangevuld"]["sleutel"]]
    assert http.put(url + "/aanvulling", json={"sleutel": "onbekend"}).status_code == 404


def test_window_and_concept_know_of_each_other(http):
    """Rules 1 and 4 of 9.7: the window marks objects whose upload brings their region, and
    the Commons concept names the items the window has for the object."""
    found = http.post(BOOK + "/detecties", json={"modus": "commons"}).get_json()["objecten"]
    region = next(o for o in found if o.get("wikidata") == "Q179718")
    http.post(f"{BOOK}/uitsneden", json={"ids": [region["id"]]})
    row = next(r for r in http.get(BOOK + "/origineel").get_json()["gekozen"] if r["q"] == "Q179718")
    assert next(o for o in row["objecten"] if o["id"] == region["id"])["upload"] is True
    http.put(BOOK + "/origineel", json={"beeldt_af": [{"q": "Q179718", "label": "Catharina", "met_positie": True, "objecten": [region["id"]], "bron": "gekozen"}], "captions": {}})
    concept = http.get(f"{BOOK}/objecten/{region['id']}/commons").get_json()
    assert concept["in_venster"] == ["Q179718"]


def test_item_thumbnail_through_the_server(http):
    """The image (P18) of a Wikidata item goes through the server; a bad Q-id is a 400."""
    from cutter.commons import CommonsClient

    asked = []

    class Fetcher:
        def get(self, url, max_age=None, store=True):
            asked.append(url)
            if "wbgetentities" in url:
                return json.dumps({"entities": {"Q144": {"claims": {"P18": [{"mainsnak": {"datavalue": {"value": "Dog.jpg"}}}]}}}}).encode()
            if "imageinfo" in url:
                return json.dumps({"query": {"pages": [{"imageinfo": [{"thumburl": "https://upload.wikimedia.org/x/120px-Dog.jpg"}]}]}}).encode()
            return b"JPEG"

    client = CommonsClient(Fetcher())
    assert client.item_thumbnail("Q144") == b"JPEG"
    assert any("iiurlwidth=120" in u for u in asked)
    assert http.get("/api/v1/wikidata/kerk/afbeelding").status_code == 400


def test_search_skips_the_ai_term_of_a_renamed_object(http):
    """A name of your own replaces the AI's search term in the search of the export (wish Olaf, 12-11-2026)."""
    found = http.post(PAGE + "/detecties", json={"modus": "prompt", "prompt": "cardboard box"}).get_json()
    object_id = found["nieuw"][0]
    hits = lambda q: [row["id"] for row in http.get(f"/api/v1/objecten/export?formaat=json&q={q}").get_json()["rijen"]]  # noqa: E731
    assert object_id in hits("cardboard")
    assert http.patch(f"{PAGE}/objecten/{object_id}", json={"naam": "suitcase"}).status_code == 200
    assert object_id not in hits("cardboard")
    assert object_id in hits("suitcase")


def test_point_and_rectangle_take_a_hint(http):
    rect = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 400, "y": 300, "w": 600, "h": 500}, "hint": "car"}).get_json()
    assert rect["gevonden"] and rect["object"]["zoekterm"] == "car"
    point = http.post(PAGE + "/detecties", json={"punt": {"x": 1, "y": 1}, "hint": "car"}).get_json()
    assert point["hint"] == "car"
    assert http.post(PAGE + "/detecties", json={"punt": {"x": 1, "y": 1}, "hint": 5}).status_code == 400


def test_own_prompt_label_over_the_api(http):
    """PUT …/beschrijving/prompt takes an optional label (wish Olaf 2-12-2026); it comes back
    with the prompt and, after going back to the app's prompt, in the history."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/beschrijving/prompt"
    answer = http.put(url, json={"prompt": "Describe the shield only.", "label": "alleen schild"}).get_json()
    assert answer["eigen_prompt"]["label"] == "alleen schild"
    back = http.delete(url).get_json()
    assert back["geschiedenis"][0]["label"] == "alleen schild"
    assert http.put(url, json={"prompt": "x", "label": "y" * 201}).status_code == 400


def test_delete_all_description_versions_and_undo(http):
    """All earlier versions changed by hand at once (wish Olaf 2-12-2026), and back with Undo; the
    current one and the AI answers stay (wish Olaf 6-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/beschrijving"
    for hint in ("", "alleen het schild"):
        assert http.post(url, json={"opnieuw": True, "aanwijzing": hint}).status_code == 200
    for text in ("Een.", "Twee.", "Drie."):
        http.patch(url, json={"bedrijf_of_naam": text})  # a new name: a whole version (a text goes per language)
    before = http.get(url + "/geschiedenis").get_json()["geschiedenis"]
    current = http.get(url).get_json()["beschrijving"]
    # Only the AI answer the current text is based on stays; an older AI answer (asked again since) goes too.
    base = [e["versie"] for e in before if not e.get("bewerkt") and e["tijdstempel"] == current["tijdstempel"]]
    assert base and len(before) - len(base) >= 2
    wiped = http.delete(url + "/geschiedenis").get_json()
    assert [e["versie"] for e in wiped["geschiedenis"]] == base and wiped["gewist"] == len(before) - len(base)
    assert http.post(url + "/geschiedenis", json={}).status_code == 400
    back = http.post(url + "/geschiedenis", json={"terugzetten": True}).get_json()["geschiedenis"]
    assert [e["versie"] for e in back] == [e["versie"] for e in before]
    assert http.post(url + "/geschiedenis", json={"terugzetten": True}).status_code == 404


def test_delete_all_earlier_prompts_and_undo(http):
    """All earlier prompts at once (wish Olaf 2-12-2026), for an object and for the whole image;
    Undo brings them back; the current prompt stays."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    for url in (f"{PAGE}/objecten/{obj['id']}/beschrijving/prompt", f"{PAGE}/inventaris/beschrijving/prompt"):
        if "inventaris" in url:
            http.post(PAGE + "/inventaris", json={})
        for i in range(7):
            assert http.put(url, json={"prompt": f"Prompt {i}.", "label": f"v{i}"}).status_code == 200
        before = http.get(url).get_json()
        assert len(before["geschiedenis"]) == 6
        wiped = http.delete(url + "/geschiedenis").get_json()
        assert wiped["geschiedenis"] == [] and wiped["gewist"] == 6 and wiped["eigen_prompt"]["tekst"] == "Prompt 6."
        back = http.post(url + "/geschiedenis", json={"terugzetten": True}).get_json()
        assert [h["label"] for h in back["geschiedenis"]] == [h["label"] for h in before["geschiedenis"]]
        assert http.post(url + "/geschiedenis", json={"terugzetten": True}).status_code == 404


def test_one_deleted_version_comes_back_with_undo(http):
    """Deleting one earlier description (or prompt) can be undone too (wish Olaf 2-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/beschrijving"
    for hint in ("", "alleen het schild"):
        http.post(url, json={"opnieuw": True, "aanwijzing": hint})
    http.patch(url, json={"bedrijf_of_naam": "Een."})
    http.patch(url, json={"bedrijf_of_naam": "Twee."})
    before = http.get(url + "/geschiedenis").get_json()["geschiedenis"]
    gone = next(e["versie"] for e in before if e.get("bewerkt"))
    after = http.delete(f"{url}/geschiedenis/{quote(gone, safe='')}").get_json()["geschiedenis"]
    assert gone not in [e["versie"] for e in after]
    back = http.post(url + "/geschiedenis", json={"terugzetten": True}).get_json()["geschiedenis"]
    assert [e["versie"] for e in back] == [e["versie"] for e in before]
    for i in range(2):
        http.put(url + "/prompt", json={"prompt": f"P{i}.", "label": f"p{i}"})
    entry = http.get(url + "/prompt").get_json()["geschiedenis"][0]
    http.delete(f"{url}/prompt/geschiedenis/{quote(entry['bewaard_op'], safe='')}")
    back = http.post(url + "/prompt/geschiedenis", json={"terugzetten": True}).get_json()
    assert [h["label"] for h in back["geschiedenis"]] == ["p0"]


def test_deleted_image_description_version_comes_back(http):
    """An earlier description of the whole image, deleted, comes back with Undo (wish Olaf 2-12-2026)."""
    http.post(PAGE + "/inventaris", json={})
    http.post(PAGE + "/inventaris", json={"opnieuw": True})
    before = http.get(PAGE + "/inventaris/geschiedenis").get_json()["geschiedenis"]
    assert before
    gone = before[0]["versie"]
    http.delete(f"{PAGE}/inventaris/geschiedenis/{quote(gone, safe='')}")
    back = http.post(PAGE + "/inventaris/geschiedenis", json={"terugzetten": True}).get_json()["geschiedenis"]
    assert [e["versie"] for e in back] == [e["versie"] for e in before]


def test_delete_all_completed_versions_and_undo(http):
    """All earlier AI-completed versions at once, and one; both come back with Undo (wish Olaf
    2-12-2026). The current version stays."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/aanvulling"
    for prompt in ("A.", "B.", "C."):
        http.post(url, json={"prompt": prompt})
    assert http.post(url + "/geschiedenis", json={}).status_code == 400
    obj_now = http.delete(url + "/geschiedenis").get_json()
    assert obj_now["gewist"] == 2 and obj_now["object"]["aangevuld_geschiedenis"] == []
    assert obj_now["object"]["aangevuld"]["prompt"] == "C."
    back = http.post(url + "/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    keys = [h["sleutel"] for h in back["aangevuld_geschiedenis"]]
    assert len(keys) == 2
    one = http.delete(f"{url}/geschiedenis/{keys[0]}").get_json()["object"]
    assert [h["sleutel"] for h in one["aangevuld_geschiedenis"]] == keys[1:]
    again = http.post(url + "/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    assert [h["sleutel"] for h in again["aangevuld_geschiedenis"]] == keys
    assert http.post(url + "/geschiedenis", json={"terugzetten": True}).status_code == 404


def test_caption_history(http):
    """Every new caption puts the one before in its history; one or all can go, and back with Undo
    (wish Olaf 2-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    for text in ("een", "twee", "drie", "twee"):
        result = http.patch(url, json={"bijschrift": {"tekst": text}}).get_json()
    assert result["bijschrift"]["tekst"] == "twee"
    assert [h["tekst"] for h in result["bijschrift_geschiedenis"]] == ["drie", "een"]
    one = result["bijschrift_geschiedenis"][0]["bewaard_op"]
    after = http.delete(f"{url}/bijschrift/geschiedenis/{quote(one, safe='')}").get_json()["object"]
    assert [h["tekst"] for h in after["bijschrift_geschiedenis"]] == ["een"]
    back = http.post(url + "/bijschrift/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    assert [h["tekst"] for h in back["bijschrift_geschiedenis"]] == ["drie", "een"]
    wiped = http.delete(url + "/bijschrift/geschiedenis").get_json()
    assert wiped["gewist"] == 2 and wiped["object"]["bijschrift_geschiedenis"] == []
    assert http.post(url + "/bijschrift/geschiedenis", json={"terugzetten": True}).status_code == 200


def test_own_kinds_add_remove_and_undo(app, http, monkeypatch):
    """Kinds of image added as Wikidata items (wish Olaf 5-12-2026): names from Wikidata, no
    duplicates or fixed kinds, removing can be undone, and the AI gets them in its question."""
    monkeypatch.setattr(app.extensions["commons"], "item_info", lambda ids: {q: {"label": {"nl": "ex libris", "en": "bookplate"}} for q in ids})
    listing = http.get("/api/v1/soorten").get_json()
    assert {"soort": "gravure", "q": "Q11835431"} in listing["vast"] and listing["eigen"] == []
    added = http.post("/api/v1/soorten", json={"q": "Q1056001"})
    assert added.status_code == 201
    assert added.get_json()["eigen"][0] | {"toegevoegd_op": None} == {"soort": "Q1056001", "q": "Q1056001", "nl": "ex libris", "en": "bookplate", "toegevoegd_op": None}
    assert http.post("/api/v1/soorten", json={"q": "Q1056001"}).status_code == 409
    assert http.post("/api/v1/soorten", json={"q": "Q11835431"}).get_json()["code"] == "kind_exists"
    assert http.post("/api/v1/soorten", json={"q": "gravure"}).status_code == 400
    kinds, text = app.extensions["beschrijvingsdienst"]._kind_choices()
    assert kinds[-2:] == ["Q1056001", "anders"] and "Q1056001 (bookplate)" in text
    assert http.delete("/api/v1/soorten/Q1056001").get_json()["eigen"] == []
    assert [k["q"] for k in http.post("/api/v1/soorten", json={"terugzetten": True}).get_json()["eigen"]] == ["Q1056001"]
    assert http.delete("/api/v1/soorten/Q999").status_code == 404


def test_choose_kind_with_history(app, http, monkeypatch):
    """Choosing the kind of a cut-out yourself keeps the kinds before (the last 5), each once; one
    or all can go, and back with Undo."""
    monkeypatch.setattr(app.extensions["commons"], "item_info", lambda ids: {q: {"label": {"en": "bookplate"}} for q in ids})
    http.post("/api/v1/soorten", json={"q": "Q1056001"})
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    assert http.put(url + "/soort", json={"soort": "gravure"}).get_json()["code"] == "no_description"
    first = http.post(url + "/beschrijving", json={}).get_json()["object"]["beschrijving"]["soort"]
    for kind in ("gravure", "prent", "Q1056001", "kaart", "wapen", "titelpagina", "prent"):
        result = http.put(url + "/soort", json={"soort": kind}).get_json()["object"]
    assert result["beschrijving"]["soort"] == "prent" and result["beschrijving"]["soort_door"] == "gebruiker"
    assert [h["soort"] for h in result["soort_geschiedenis"]] == ["titelpagina", "wapen", "kaart", "Q1056001", "gravure"]
    assert http.put(url + "/soort", json={"soort": "gebouw"}).get_json()["code"] == "unknown_kind"
    one = result["soort_geschiedenis"][0]["bewaard_op"]
    after = http.delete(f"{url}/soort/geschiedenis/{quote(one, safe='')}").get_json()["object"]
    assert [h["soort"] for h in after["soort_geschiedenis"]] == ["wapen", "kaart", "Q1056001", "gravure"]
    back = http.post(url + "/soort/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    assert back["soort_geschiedenis"][0]["soort"] == "titelpagina"
    wiped = http.delete(url + "/soort/geschiedenis").get_json()
    assert wiped["gewist"] == 5 and wiped["object"]["soort_geschiedenis"] == []
    assert http.post(url + "/soort/geschiedenis", json={"terugzetten": True}).status_code == 200
    assert first  # the AI chose a kind first


def test_kind_fixed_for_a_file(http):
    """A kind fixed for a file (wish Olaf 8-12-2026) wins over the AI for every description made after
    it; what the AI chose stays as the earlier kind of the AI. Loosening gives the AI its choice back."""
    mid = PAGE.split("/bestand/")[1].split("/")[0]
    fixed_url = f"/api/v1/bestand/{mid}/soort-vast"
    assert http.get(fixed_url).get_json()["vast"] is None
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    ai_kind = http.post(url + "/beschrijving", json={}).get_json()["object"]["beschrijving"]["soort"]
    pinned = "kaart" if ai_kind != "kaart" else "prent"
    assert http.put(fixed_url, json={"soort": "gebouw"}).get_json()["code"] == "unknown_kind"
    answer = http.put(fixed_url, json={"soort": pinned}).get_json()
    assert answer["vast"] == pinned and answer["eerder"] is None
    assert http.get(fixed_url).get_json()["vast"] == pinned
    result = http.post(url + "/beschrijving", json={"opnieuw": True}).get_json()["object"]
    assert result["beschrijving"]["soort"] == pinned and result["beschrijving"]["soort_door"] == "vast"
    # The AI is told the fixed kind as a fact (backlog 18q), so it gives that kind itself.
    assert all(h.get("soort") != pinned for h in result.get("soort_geschiedenis") or [])
    loose = http.delete(fixed_url).get_json()
    assert loose["vast"] is None and loose["eerder"] == pinned
    again = http.post(url + "/beschrijving", json={"opnieuw": True}).get_json()["object"]["beschrijving"]
    assert again["soort"] == ai_kind and again.get("soort_door", "ai") == "ai"
    assert http.get("/api/v1/bestand/X1/soort-vast").get_json()["code"] == "bad_mid"


def test_a_fixed_kind_wins_over_another_kind_of_the_ai():
    """When the AI still gives another kind (an own prompt without the rule), the fixed kind wins and
    the AI's choice goes into the earlier kinds as the AI version (18p)."""
    from cutter.beschrijving import DescriptionService

    obj = {}
    new = {"soort": "gravure", "tijdstempel": "t1"}
    DescriptionService._fix_kind(obj, new, "prent")
    assert new["soort"] == "prent" and new["soort_door"] == "vast"
    assert obj["soort_geschiedenis"][0]["soort"] == "gravure" and obj["soort_geschiedenis"][0]["door"] == "ai"


def test_subject_history(http):
    """The subject of a cut-out keeps its earlier versions (wish Olaf 6-12-2026): a hand edit puts
    the AI subject on top, going back to it takes it out again; one or all can go, and back with Undo."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}"
    ai = http.post(url + "/beschrijving", json={}).get_json()["object"]["beschrijving"]["onderwerp"]
    edited = http.patch(url + "/beschrijving", json={"onderwerp": "zonnetje"}).get_json()
    assert [(h["onderwerp"], h["door"]) for h in edited["onderwerp_geschiedenis"]] == [(ai, "ai")]
    again = http.patch(url + "/beschrijving", json={"onderwerp": "zon"}).get_json()
    assert [(h["onderwerp"], h["door"]) for h in again["onderwerp_geschiedenis"]] == [("zonnetje", "gebruiker"), (ai, "ai")]
    # The text of the AI always stays (wish Olaf 6-12-2026): not one by one, not with all at once.
    kept = again["onderwerp_geschiedenis"][1]["bewaard_op"]
    assert http.delete(f"{url}/onderwerp/geschiedenis/{quote(kept, safe='')}").get_json()["code"] == "ai_version_kept"
    back = http.patch(url + "/beschrijving", json={"onderwerp": ai}).get_json()
    assert [h["onderwerp"] for h in back["onderwerp_geschiedenis"]] == ["zon", "zonnetje"]
    assert "ai_origineel" not in back["beschrijving"]
    one = back["onderwerp_geschiedenis"][0]["bewaard_op"]
    after = http.delete(f"{url}/onderwerp/geschiedenis/{quote(one, safe='')}").get_json()["object"]
    assert [h["onderwerp"] for h in after["onderwerp_geschiedenis"]] == ["zonnetje"]
    restored = http.post(url + "/onderwerp/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    assert [h["onderwerp"] for h in restored["onderwerp_geschiedenis"]] == ["zon", "zonnetje"]
    wiped = http.delete(url + "/onderwerp/geschiedenis").get_json()
    assert wiped["gewist"] == 2 and wiped["object"]["onderwerp_geschiedenis"] == []


def test_thrown_away_proposals_stay_away(http):
    """Proposals for depicts thrown away with the bin are kept with the concept of the cut-out, so
    they stay away after a reload (Olaf 6-12-2026); only Q-ids."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/commons"
    assert http.get(url).get_json()["voorstellen_verborgen"] == []
    assert http.patch(url, json={"voorstellen_verborgen": ["Q115175710"]}).get_json()["voorstellen_verborgen"] == ["Q115175710"]
    assert http.get(url).get_json()["voorstellen_verborgen"] == ["Q115175710"]
    assert http.patch(url, json={"voorstellen_verborgen": ["wolk"]}).status_code == 400


def test_a_rectangle_with_the_hint_of_a_depicts_item_is_linked_to_it(http):
    """A rectangle drawn with a hint that is the word of an item already in Depicts on Commons is linked
    to that item, also when the search found nothing there (Olaf 10-12-2026: a pipe drawn with the hint
    'pijp' stayed "not localised")."""
    file = http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}").get_json()
    items = [s for s in (file.get("sdc") or {}).get("beeldt_af", []) if s.get("soort") == "item" and s.get("label") != s.get("waarde")]
    assert items, "the fixture has items in Depicts"
    item = items[0]
    made = http.post(BOOK + "/detecties", json={"rechthoek": {"x": 5, "y": 5, "w": 60, "h": 40}, "hint": item["label"]}).get_json()["object"]
    assert made["wikidata"] == item["waarde"]
    assert made["herkomst"]["item"] == item["waarde"] and made["herkomst"]["item_via"] == "hint"
    # A hint that names no depicts item links nothing.
    other = http.post(BOOK + "/detecties", json={"rechthoek": {"x": 80, "y": 80, "w": 60, "h": 40}, "hint": "xyzzy"}).get_json()["object"]
    assert not other.get("wikidata")


def test_an_older_drawn_rectangle_with_a_depicts_hint_is_linked_when_read(http, app):
    """Rectangles drawn with a hint before 0.65.4 were left unlinked; reading the page links them."""
    file = http.get(f"/api/v1/bestand/{BOOK_OF_HOURS_MID}").get_json()
    item = next(s for s in file["sdc"]["beeldt_af"] if s.get("soort") == "item" and s.get("label") != s.get("waarde"))
    made = http.post(BOOK + "/detecties", json={"rechthoek": {"x": 5, "y": 5, "w": 60, "h": 40}, "hint": item["label"]}).get_json()["object"]
    # As it was stored before: no link.
    import json as _json
    from pathlib import Path
    import os
    store_path = next(Path(os.environ["UITVOER_DIR"]).glob(f"**/{BOOK_OF_HOURS_MID}/pagina_1/objecten.json"))
    data = _json.loads(store_path.read_text(encoding="utf-8"))
    for obj in data["objecten"]:
        if obj["id"] == made["id"]:
            obj.pop("wikidata", None); obj.pop("label_item", None); obj["herkomst"].pop("item", None); obj["herkomst"].pop("item_via", None)
    store_path.write_text(_json.dumps(data), encoding="utf-8")
    page = http.get(BOOK).get_json()
    again = next(o for o in page["objecten"] if o["id"] == made["id"])
    assert again["wikidata"] == item["waarde"] and again["herkomst"]["item_via"] == "hint"



def test_earlier_names_are_kept_and_can_be_removed_and_restored(http):
    """Each new name of your own puts the one before in naam_geschiedenis (wish Olaf 10-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 0, "y": 0, "w": 80, "h": 60}}).get_json()["object"]
    url = f"{PAGE}/objecten/{obj['id']}"
    for name in ("child", "boy", "sailor", "person"):
        latest = http.patch(url, json={"naam": name}).get_json()
    assert latest["naam"] == "person"
    assert [h["naam"] for h in latest["naam_geschiedenis"]] == ["sailor", "boy", "child"]
    # The same name again changes nothing; an earlier one used again leaves the list.
    assert http.patch(url, json={"naam": "person"}).get_json()["naam_geschiedenis"] == latest["naam_geschiedenis"]
    back = http.patch(url, json={"naam": "boy"}).get_json()
    assert [h["naam"] for h in back["naam_geschiedenis"]] == ["person", "sailor", "child"]
    one = back["naam_geschiedenis"][-1]["bewaard_op"]
    after = http.delete(f"{url}/naam/geschiedenis/{one}").get_json()["object"]
    assert [h["naam"] for h in after["naam_geschiedenis"]] == ["person", "sailor"]
    restored = http.post(f"{url}/naam/geschiedenis", json={"terugzetten": True}).get_json()["object"]
    assert "child" in [h["naam"] for h in restored["naam_geschiedenis"]]


def test_a_chosen_subject_sets_file_name_and_captions(http):
    """The subject chosen in the concept (wish Olaf 10-12-2026): file name and captions follow it, also
    after a caption was changed by hand; null goes back to the app's own choice."""
    obj = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 0, "y": 0, "w": 80, "h": 60}}).get_json()["object"]
    url = f"{PAGE}/objecten/{obj['id']}/commons"
    http.patch(url, json={"caption": {"nl": "met de hand", "en": "by hand"}})
    chosen = http.patch(url, json={"onderwerp": {"en": "boy", "nl": "jongen", "bron": "item", "q": "Q3010"}}).get_json()
    assert chosen["bestandsnaam"].startswith("Boy – extracted from")
    assert chosen["caption"] == {"nl": "jongen", "en": "boy"}
    assert chosen["onderwerp"]["q"] == "Q3010"
    back = http.patch(url, json={"onderwerp": None}).get_json()
    assert not back["bestandsnaam"].startswith("Boy") and back["onderwerp"] is None
    assert http.patch(url, json={"onderwerp": {"en": "x", "bron": "fantasie"}}).status_code == 400


def test_a_chosen_subject_also_sets_the_description_in_both_languages(http):
    """Without an AI description the description follows the subject, in Dutch and English (Olaf 10-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"rechthoek": {"x": 0, "y": 0, "w": 80, "h": 60}}).get_json()["object"]
    url = f"{PAGE}/objecten/{obj['id']}/commons"
    whole = http.get(url).get_json()
    sent = {key: whole[key] for key in ("bestandsnaam", "caption", "beschrijving")}
    chosen = http.patch(url, json={**sent, "onderwerp": {"en": "boy", "nl": "jongen", "bron": "item", "q": "Q3010"}}).get_json()
    assert chosen["beschrijving"] == {"nl": "Jongen", "en": "Boy"}
    typed = http.patch(url, json={"beschrijving": {"nl": "Een jongen in matrozenpak", "en": "Boy"}}).get_json()
    again = http.patch(url, json={**{k: typed[k] for k in ("beschrijving",)}, "onderwerp": {"en": "sailor", "nl": "zeeman", "bron": "item"}}).get_json()
    assert again["beschrijving"] == {"nl": "Een jongen in matrozenpak", "en": "Sailor"}


def test_the_concept_takes_the_chosen_length_of_the_description(http):
    """The length slider in the concept (wish Olaf 10-12-2026): the description follows the chosen
    AI length; text typed by hand stays; a length that is not one of the four is refused."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    lengths = http.post(f"{PAGE}/objecten/{obj['id']}/beschrijving", json={}).get_json()["object"]["beschrijving"]["beschrijvingen"]
    url = f"{PAGE}/objecten/{obj['id']}/commons"
    whole = http.get(url).get_json()
    assert whole["beschrijving"]["nl"] == lengths["uitgebreid"]["nl"] and whole["lengte"] is None
    short = http.patch(url, json={"beschrijving": whole["beschrijving"], "lengte": "kort"}).get_json()
    assert short["beschrijving"] == {"nl": lengths["kort"]["nl"], "en": lengths["kort"]["en"]}
    typed = http.patch(url, json={"beschrijving": {"nl": "Met de hand", "en": short["beschrijving"]["en"]}}).get_json()
    normal = http.patch(url, json={"beschrijving": typed["beschrijving"], "lengte": "normaal"}).get_json()
    assert normal["beschrijving"] == {"nl": "Met de hand", "en": lengths["normaal"]["en"]}
    assert http.patch(url, json={"lengte": "roman"}).status_code == 400


def test_the_concept_says_which_texts_the_ai_wrote(http):
    """For the AI mark at the captions and the description (wish Olaf 10-12-2026)."""
    obj = http.post(PAGE + "/detecties", json={"prompt": "wapen"}).get_json()["objecten"][0]
    url = f"{PAGE}/objecten/{obj['id']}/commons"
    assert http.get(url).get_json()["door_ai"]["caption"] == {"nl": False, "en": False}
    http.post(f"{PAGE}/objecten/{obj['id']}/beschrijving", json={})
    whole = http.get(url).get_json()
    assert whole["door_ai"] == {"caption": {"nl": True, "en": True}, "beschrijving": {"nl": True, "en": True}}
    typed = http.patch(url, json={"caption": {"nl": "Met de hand", "en": whole["caption"]["en"]}}).get_json()
    assert typed["door_ai"]["caption"] == {"nl": False, "en": True}
