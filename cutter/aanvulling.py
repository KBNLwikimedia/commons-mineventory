"""The AI-completed version of a cut-out (functional design 7.7, backlog 19b).

Where something stood in front of an object in the original (the boy on the back
of the cat), its cut-out has holes. Muse Image (Meta Model API) can fill them in,
but it *invents* what is missing: the result is not a source. So it is kept apart
from the cut-out, marked as made by AI, and never goes to Commons as a cut-out.

Paid in live mode ($0.01 per image, flat), cached per sent image and question, so
asking again for the same cut-out costs nothing unless "again" is asked.
"""

import base64
import hashlib
import io
from contextlib import nullcontext
from datetime import datetime, timezone

import numpy as np
from PIL import Image, ImageDraw

from . import __version__
from .detectie.basis import INTERNAL_LABELS, DetectionError
from .detectie.meta_api import MetaClient
from .export import encode
from .commons import CommonsError, open_image
from .opruimen import cached_bytes, mark_used, sharded
from .opslag import write_atomic

MODEL = "muse-image-1.0"
PRICE_USD = 0.01  # per generated image, whatever the prompt or tools (Meta's price list)
SEND_SIDE = 1536  # longest side of the cut-out sent to the model, in pixels
PROMPT_VERSION = 2  # 2: "Complete it" (the subject may be "an object"); your own name first
WHITE = 236  # a pixel with every channel at or above this counts as background
FILLED_COLOUR = (230, 0, 140, 150)  # magenta, half transparent: what the AI filled in

PROMPT = (
    "This is a cut-out of {name} from a historical image on Wikimedia Commons. "
    "Some parts of it are missing and show as plain white, because something else was in front of it in the original. "
    "Complete it: fill in only the missing parts, in exactly the same drawing style, technique, colours and line work, "
    "so that it looks whole. Do not change anything that is already there, do not add any other objects or text, "
    "and keep the background plain white."
)


def build_request(model, prompt, data_url, size):
    """The JSON body for POST /v1/images/edits: one image back, as PNG, without
    web or image search (the cut-out is the only reference) and without code."""
    return {
        "model": model,
        "prompt": prompt,
        "images": [{"image_url": data_url}],
        "n": 1,
        "size": size,
        "output_format": "png",
        "reasoning_strength": "high",
        "tool_enablement": {"enable_image_search": False, "enable_web_search": False, "enable_shell": False},
    }


class DummyImageEditor:
    """Free stand-in (DETECTIE_MODUS=dummy): the sent image with "AI (dummy)"
    written on it, so the whole flow can be tried without a model."""

    betaald = False

    def edit(self, model, prompt, png, size):
        image = Image.open(io.BytesIO(png)).convert("RGB")
        draw = ImageDraw.Draw(image)
        draw.rectangle([0, 0, min(image.width, 220), 28], fill=(51, 102, 204))
        draw.text((8, 8), "AI-aangevuld (dummy)", fill=(255, 255, 255))
        return encode(image, "PNG")


class MetaImageEditor:
    """Muse Image via the Meta Model API (POST /v1/images/edits)."""

    betaald = True

    def __init__(self, api_key, base_url="https://api.meta.ai/v1", timeout=180, session=None):
        self.client = MetaClient(api_key, base_url, timeout, session)

    @property
    def session(self):
        return self.client.session

    def edit(self, model, prompt, png, size):
        data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        response = self.client.post(
            "/images/edits",
            build_request(model, prompt, data_url, size),
            model,
            "Geen MODEL_API_KEY ingesteld; aanvullen is niet mogelijk.",
            no_key_code="no_api_key",
        )
        try:
            return base64.b64decode(response.json()["data"][0]["b64_json"])
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise DetectionError("Muse Image gaf geen afbeelding terug.", retry=True) from exc


def make_image_editor(config):
    if config["DETECTIE_MODUS"] == "live":
        return MetaImageEditor(config["MODEL_API_KEY"], base_url=config["META_API_BASE"])
    return DummyImageEditor()


def prepare(png, side=SEND_SIDE):
    """The cut-out as sent: on white (the holes and the background become plain
    white), at most `side` pixels on its longest side. Returns (png bytes, "WxH")."""
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    scale = min(1.0, side / max(image.size))
    if scale < 1:
        image = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.LANCZOS)
    white = Image.new("RGBA", image.size, (255, 255, 255, 255))
    white.alpha_composite(image)
    return encode(white.convert("RGB"), "PNG", optimize=True), f"{image.width}x{image.height}"


def white_background(pixels, keep=None, side=400):
    """Where an image on white has its background: the white that is connected to the
    edge of the image, so white inside the subject (a white chest, a highlight) stays.
    The connection is worked out on a copy of at most `side` pixels (fast with numpy
    alone), then applied to the full size. `keep` (a boolean array of the same size)
    is never background: the shape of the original cut-out. Returns a boolean array."""
    height, width = pixels.shape[:2]
    white = pixels.min(axis=2) >= WHITE
    scale = min(1.0, side / max(width, height))
    small_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    small = np.asarray(Image.fromarray(white.astype(np.uint8) * 255, "L").resize(small_size, Image.BOX)) >= 250
    reached = np.zeros_like(small)
    reached[0, :], reached[-1, :], reached[:, 0], reached[:, -1] = small[0, :], small[-1, :], small[:, 0], small[:, -1]
    for _ in range(small.size):  # grow from the edge through white, until nothing changes
        grown = reached.copy()
        grown[1:, :] |= reached[:-1, :]
        grown[:-1, :] |= reached[1:, :]
        grown[:, 1:] |= reached[:, :-1]
        grown[:, :-1] |= reached[:, 1:]
        grown &= small
        if (grown == reached).all():
            break
        reached = grown
    outside = np.asarray(Image.fromarray(reached.astype(np.uint8) * 255, "L").resize((width, height), Image.NEAREST)) >= 128
    background = outside & white
    if keep is not None:
        background &= ~keep
    return background


def subject(obj):
    """What the cut-out shows, for the question: the name you gave it, else the subject of
    its description (English), its caption, for a group its own name or its members (e.g.
    "cardboard box and boy"), else its search term; "an object" when there is only a label
    the app gave itself (a click, a rectangle)."""
    description = obj.get("beschrijving") or {}
    own = obj.get("naam") or description.get("onderwerp_en") or (obj.get("bijschrift") or {}).get("tekst")
    if own:
        return own
    group = obj.get("groep")
    if group:
        if group.get("naam"):
            return group["naam"]
        names = list(dict.fromkeys(subject(m) for m in group.get("leden", [])))
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    label = obj.get("label_en") or obj.get("label") or ""
    return label if label and label.lower() not in INTERNAL_LABELS else "an object"


MAX_PROMPT = 2000  # characters of your own prompt
MAX_HISTORY = 20  # earlier AI-completed versions kept per object


def clean_prompt(text):
    return " ".join(str(text or "").split())[:MAX_PROMPT]


class CompletionService:
    """Ask, keep and serve the AI-completed version of an object's cut-out."""

    def __init__(self, editor, objects, cache_dir):
        self.editor = editor
        self.objects = objects  # DetectionService: object store, Commons client, usage
        self.cache_dir = cache_dir / "aanvullingen"

    def plan(self, file, n, object_id):
        """What is there and what a new one would cost. Free."""
        obj = self.objects._find(file, n, object_id)
        paid = self.editor.betaald
        return {"aangevuld": obj.get("aangevuld"), "model": MODEL, "betaald": paid, "kosten_usd": PRICE_USD if paid else 0.0}

    def _path(self, key):
        return sharded(self.cache_dir, key, ".png")

    def default_prompt(self, file, n, object_id):
        """The prompt the app would send, with the object's subject (free)."""
        return PROMPT.format(name=subject(self.objects._find(file, n, object_id)))

    def complete(self, file, n, object_id, again=False, user=None, prompt=None):
        """Make the AI-completed version (paid in live mode, cached) and note it on
        the object ("aangevuld"). With `again` the model is really asked anew. With
        `prompt` your own (edited) prompt goes to the model instead of the app's; the
        version before goes to the history ("aangevuld_geschiedenis")."""
        obj = self.objects._find(file, n, object_id)
        sent, size = prepare(self.objects.saved_file(file, n, object_id, "png"))
        name = subject(obj)
        default = PROMPT.format(name=name)
        own = clean_prompt(prompt)
        prompt = own or default
        key = hashlib.sha1(f"{MODEL}|{PROMPT_VERSION}|{prompt}|{hashlib.sha1(sent).hexdigest()}".encode()).hexdigest()
        path = self._path(key)
        cached = path.exists() and not again
        cost = 0.0
        if cached:
            mark_used(path)
        else:
            paid = self.editor.betaald
            booking = self.objects.verbruik.reservation(1, user=user, cost=PRICE_USD) if paid else nullcontext()
            with booking:
                result = self.editor.edit(MODEL, prompt, sent, size)
                if paid:
                    cost = PRICE_USD
                    self.objects.verbruik.register(
                        {"soort": "aanvulling", "bestand": file["mid"], "titel": file["titel"], "pagina": n, "term": f"AI-aangevulde versie ({MODEL})", "model": MODEL},
                        cost=PRICE_USD,
                        user=user,
                    )
            # Always a PNG, whatever came back; bytes that are no image are a clear error.
            try:
                image = open_image(result)
            except CommonsError as exc:
                raise DetectionError("Muse Image gaf geen afbeelding terug.", retry=True) from exc
            write_atomic(path, encode(image.convert("RGB"), "PNG", optimize=True))
        with Image.open(path) as image:
            dimensions = list(image.size)
        note = {
            "sleutel": key,
            "model": MODEL,
            "onderwerp": name,
            "prompt": prompt,  # exactly what went to the model, to show it
            "prompt_versie": PROMPT_VERSION,
            "prompt_eigen": bool(own) and own != default,  # your own, edited prompt
            "afmetingen": dimensions,
            "kosten_usd": cost,
            "uit_cache": cached,
            "tijdstempel": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "appversie": __version__,
        }
        return {"object": self._set_current(file, n, object_id, note), "uit_cache": cached, "budget": self.objects.verbruik.status(user)}

    def _set_current(self, file, n, object_id, note):
        """Make `note` the current version (None: none); the one before goes on top of
        the history, each version once, at most MAX_HISTORY."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            previous = obj.get("aangevuld")
            keep = {note["sleutel"]} if note else set()
            history = [h for h in obj.get("aangevuld_geschiedenis") or [] if h.get("sleutel") not in keep]
            if previous and previous.get("sleutel") not in keep:
                history = [previous] + [h for h in history if h.get("sleutel") != previous.get("sleutel")]
            obj["aangevuld"] = note
            obj["aangevuld_geschiedenis"] = history[:MAX_HISTORY]
        return self.objects.public(file, n, obj)

    def _version(self, file, n, object_id, key):
        """The note of a version: the current one or one from the history; 404 otherwise."""
        obj = self.objects._find(file, n, object_id)
        for note in [obj.get("aangevuld"), *(obj.get("aangevuld_geschiedenis") or [])]:
            if note and note.get("sleutel") == key:
                return note
        raise DetectionError("Deze versie van de AI-aangevulde versie bestaat niet (meer).", status=404, code="not_found")

    def use_version(self, file, n, object_id, key):
        """An earlier version becomes the current one again (free, from the cache)."""
        note = self._version(file, n, object_id, key)
        if not self._path(key).exists():
            raise DetectionError("Het beeld van deze versie is niet meer bewaard (bewaartermijn); vraag opnieuw.", status=410, code="expired")
        return self._set_current(file, n, object_id, {**note, "uit_cache": True})

    def delete_version(self, file, n, object_id, key):
        """Remove an earlier version from the history (the image stays in the cache)."""
        self._version(file, n, object_id, key)
        with self.objects.editing(file, n, object_id) as (_store, obj):
            history = obj.get("aangevuld_geschiedenis") or []
            obj["aangevuld_geschiedenis"] = [h for h in history if h.get("sleutel") != key]
            obj["aangevuld_gewist"] = [h for h in history if h.get("sleutel") == key]  # for Undo (wish Olaf 2-12-2026)
        return self.objects.public(file, n, obj)

    def delete_all_versions(self, file, n, object_id):
        """Remove all earlier versions at once (the images stay in the cache); the current one
        stays. Undo with restore_versions. Free (wish Olaf 2-12-2026)."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            history = obj.get("aangevuld_geschiedenis") or []
            obj["aangevuld_gewist"] = history
            obj["aangevuld_geschiedenis"] = []
        return self.objects.public(file, n, obj), len(history)

    def restore_versions(self, file, n, object_id):
        """Bring back the versions of the last delete (one or all), after any made since. Free."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            wiped = obj.pop("aangevuld_gewist", None)
            if not wiped:
                raise DetectionError("Er is niets om terug te zetten.", status=404, code="not_found")
            current = (obj.get("aangevuld") or {}).get("sleutel")
            history = list(obj.get("aangevuld_geschiedenis") or [])
            for note in wiped:
                if note.get("sleutel") != current and not any(h.get("sleutel") == note.get("sleutel") for h in history):
                    history.append(note)
            history.sort(key=lambda h: h.get("tijdstempel") or "", reverse=True)
            obj["aangevuld_geschiedenis"] = history[:MAX_HISTORY]
        return self.objects.public(file, n, obj)

    def _completed_path(self, file, n, object_id, key=None):
        note = self._version(file, n, object_id, key) if key else self.objects._find(file, n, object_id).get("aangevuld")
        path = self._path(note["sleutel"]) if note else None
        if not path or not path.exists():
            raise DetectionError("Er is (nog) geen AI-aangevulde versie van dit object.", status=404, code="not_found")
        mark_used(path)
        return path

    def image(self, file, n, object_id, key=None):
        """The PNG of the AI-completed version with a transparent background, like the
        cut-out (Muse Image always returns an opaque image on white); 404 when there is
        none (or it expired). Made once and cached next to the image itself. With `key`
        an earlier version (for the carousel)."""
        completed_path = self._completed_path(file, n, object_id, key)

        def make():
            completed = Image.open(completed_path).convert("RGB")
            shape = self._cutout_shape(file, n, object_id, completed.size)
            background = white_background(np.asarray(completed), keep=shape)
            rgba = completed.convert("RGBA")
            rgba.putalpha(Image.fromarray(np.where(background, 0, 255).astype(np.uint8), "L"))
            return encode(rgba, "PNG", optimize=True)

        return cached_bytes(completed_path.with_name(completed_path.stem + "_transparant.png"), make)

    def _cutout_shape(self, file, n, object_id, size):
        """Where the saved cut-out is opaque, stretched to `size` (a boolean array)."""
        cutout = Image.open(io.BytesIO(self.objects.saved_file(file, n, object_id, "png"))).convert("RGBA")
        return np.asarray(cutout.getchannel("A").resize(size, Image.BILINEAR)) >= 128

    def filled_overlay(self, file, n, object_id):
        """A transparent PNG, the size of the AI-completed version, that colours what
        the AI filled in: where the cut-out had no shape (outside its mask) and the
        completed version is not white. Approximate: the model draws the whole image
        anew and may shift it a little. Cached next to the completed version."""
        completed_path = self._completed_path(file, n, object_id)

        def make():
            completed = Image.open(completed_path).convert("RGB")
            shape = self._cutout_shape(file, n, object_id, completed.size)
            painted = np.asarray(completed).min(axis=2) < WHITE
            filled = painted & ~shape
            overlay = np.zeros(filled.shape + (4,), dtype=np.uint8)
            overlay[filled] = FILLED_COLOUR
            return encode(Image.fromarray(overlay, "RGBA"), "PNG", optimize=True)

        return cached_bytes(completed_path.with_name(completed_path.stem + "_ingevuld.png"), make)

    def forget(self, file, n, object_id):
        """Remove the current version from the object; it goes to the history, and the
        image stays in the cache (free to get back with "Use this version")."""
        self.objects._find(file, n, object_id)
        return self._set_current(file, n, object_id, None)

