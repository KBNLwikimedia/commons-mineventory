"""Description of a cut-out by a vision-language model ("Wat staat hierop?"),
and an overview of a whole page ("Wat staat op deze pagina?") that suggests
search terms for SAM (functional design 6.2, 6.3 and 7.6). Taken over from the
Delpher Uitsnijder (docs/beeld-taalmodel.md there).

Only on request, per object, through POST; never automatically and never via
a GET. Uses Muse Spark on the same Meta Model API and key as SAM. Context for
the model is the Commons description, caption, visible categories and
existing depicts items, explicitly as help and not as the truth. The answer is
in Dutch and English, with at most three search terms for depicts
(`wikidata_suggesties`); the app looks those up on Wikidata for free and the
user chooses the item. The model never makes up Q-ids.

Model choice (6.3): the cheap Contributor variant (Meta may train on the
input) only for public-domain files (P6216 = Q19652 and a PD licence template,
no CC) without the labels trademark, personality rights or original under
discussion, and only when switched on; Standard otherwise.

Tested only with constructed responses; no live calls without explicit
permission from Olaf.
"""

import base64
import copy
from contextlib import nullcontext
import hashlib
import json
import time
import logging
import re
from pathlib import Path

from PIL import ImageDraw

from . import __version__, versies
from .detectie.meta_sam import extract_output_text
from .concept import MAX_CAPTION
from .detectie.basis import INTERNAL_LABELS, DetectionError
from .ids import QID
from .detectie.meta_api import MetaClient
from .export import encode
from .opruimen import cached_bytes, mark_used, sharded
from .commons import open_image
from .opslag import read_json, write_json
from .tijd import now_iso

logger = logging.getLogger(__name__)


def _is_dict(data):
    return isinstance(data, dict)


PROMPT_VERSION = 3  # 1: Dutch and English, wikidata_suggesties (0.1.0); 2: the cut-out's own caption (0.4.0); 3: fields in the order of thinking, rules for names, certainty, transcription and style, a fixed kind as a fact (0.59.0, backlog 18q)
MARGIN = 0.25  # share of the box added on every side, so text around the image comes along
MAX_MARGIN = 1.0  # the user may choose 0 to 100 % (in steps of 5 %)
MAX_SIDE = 1024  # pixels of the image sent to the model
MAX_PREVIEW_SIDE = 4000  # the larger preview in the lightbox, to read the text (never sent)
CONTEXT_CHARS = 800  # at most this much of the Commons description in the question
MAX_SUGGESTIONS = 10  # since 0.42.0 also what the longest description names (wish Olaf 17-11-2026)
BLOCKING_LABELS = {"merk", "persoonlijkheidsrechten", "ter_discussie"}  # no Contributor (6.3)

# USD per million tokens (input, output); docs/beeld-taalmodel.md of the Delpher Uitsnijder.
PRICES = {
    "muse-spark-1.3": (1.25, 4.25),
    "muse-spark-1.3-contributor": (0.10, 0.20),
    "muse-wonder-1.0": (4.00, 20.00),
}
# Input, output tokens per call, measured in the Delpher Uitsnijder (2-11-2026);
# the answer is now bilingual, so the output estimates are a little higher.
ESTIMATE_TOKENS = (1500, 2400)
ESTIMATE_OUTPUT_PER_EFFORT = {"minimal": 600, "low": 1100, "medium": 1800, "high": 3000}
# The reasoning efforts you may choose when asking a part of the page overview anew (wish Olaf
# 13-11-2026); higher costs more, so the scale stops at "high".
CHOSEN_EFFORTS = ("low", "medium", "high")
EFFORTS = ("minimal", "low", "medium", "high", "xhigh", "max")  # "none" gives HTTP 400 on Muse Spark

# The kinds of image the AI chooses from for a cut-out (soort): the form, technique or genre of the
# image, or the part of a page it is, not what it shows (that is the subject and Beeldt af).
# Revised 5-12-2026 (wish Olaf, backlog 18k) after a survey of the KB's files on Commons
# (docs/inventarisatie-soorten-kb.md); before, the list came from the Delpher Uitsnijder (newspapers)
# and also had subjects (gebouw, dier, plant). "persoon" went too (wish Olaf 6-12-2026): a figure is a subject, a portrait is the kind; older descriptions keep it, and rechten.PERSON_KINDS still counts it.
# Per kind: its Wikidata item (checked 5-12-2026) and a short English gloss for the prompt.
KIND_INFO = {
    "handschrift": ("Q87167", "page or text of a manuscript"),
    "drukwerk": ("Q1261026", "page or text of a printed book or document"),
    "titelpagina": ("Q1339862", "title page"),
    "boekband": ("Q1125338", "book binding or cover"),
    "albumbijdrage": ("Q48755281", "contribution to an album amicorum (friendship album)"),
    "kaart": ("Q4006", "map or atlas plate"),
    "plattegrond": ("Q18965", "plan of a town or building"),
    "prent": ("Q11060274", "print, technique unclear"),
    "gravure": ("Q11835431", "engraving or etching"),
    "houtsnede": ("Q18219090", "woodcut"),
    "litho": ("Q15123870", "lithograph"),
    "centsprent": ("Q1306119", "catchpenny print"),
    "boekillustratie": ("Q998555", "illustration or plate in a book"),
    "natuurhistorisch": ("Q11409001", "natural history or scientific illustration (plants, animals, insects)"),
    "tekening": ("Q93184", "drawing"),
    "lijntekening": ("Q365552", "line drawing"),
    "schilderij": ("Q3305213", "painting"),
    "miniatuur": ("Q282129", "miniature in a manuscript"),
    "foto": ("Q125191", "photograph"),
    "portret": ("Q134307", "portrait"),
    "stadsgezicht": ("Q1935974", "view of a town, castle or building"),
    "landschap": ("Q191163", "landscape"),
    "wapen": ("Q14659", "coat of arms"),
    "initiaal": ("Q378408", "decorated initial"),
    "ornament": ("Q335261", "ornament or border decoration"),
    "kalligrafie": ("Q12681", "calligraphy"),
    "gedicht": ("Q5185279", "poem"),
    "partituur": ("Q187947", "music notation"),
    "inscriptie": ("Q1640824", "inscription"),
    "grafiek": ("Q959962", "chart or diagram"),
    "strip": ("Q1004", "comic strip"),
    "advertentie": ("Q37038", "advertisement"),
    "logo": ("Q1886349", "logo"),
    "anders": (None, "something else"),
}
KINDS = list(KIND_INFO)
# How many kinds a user chose for a cut-out are kept to go back to (wish Olaf 5-12-2026).
MAX_KIND_HISTORY = 5
# Texts of a cut-out with earlier versions of their own, shown under the text (wish Olaf 6-12-2026: the
# subject; 9-12-2026: the text read in and around the image, a transcription corrected for other reasons
# than the description): part (as in the route) -> (list on the object, fields). The last MAX_TEXT_HISTORY of each.
TEXT_HISTORIES = {
    "onderwerp": ("onderwerp_geschiedenis", ("onderwerp", "onderwerp_en")),
    "tekst_in_beeld": ("tekst_in_beeld_geschiedenis", ("tekst_in_beeld",)),
    "tekst_rond_beeld": ("tekst_rond_beeld_geschiedenis", ("tekst_rond_beeld",)),
}
MAX_TEXT_HISTORY = 10
# The Dutch and the English description of a cut-out keep their own versions as well (wish Olaf 9-12-2026):
# its text at the length shown, kept when edited by hand or put back. "beschrijving_geschiedenis" keeps
# the whole answers (both languages, all four lengths), replaced by a new AI answer or an earlier one.
LANGUAGE_HISTORIES = {
    "beschrijving_nl": ("beschrijving_nl_geschiedenis", ("beschrijving",)),
    "beschrijving_en": ("beschrijving_en_geschiedenis", ("beschrijving_en",)),
}
# Every text of a cut-out with versions of its own, as in the routes …/objecten/{id}/<part>/geschiedenis.
OBJECT_TEXT_PARTS = {**TEXT_HISTORIES, **LANGUAGE_HISTORIES}


def _text_of(description, fields):
    return {field: (description or {}).get(field) or "" for field in fields}


def _same_fields(fields):
    return lambda a, b: all((a.get(field) or "") == (b.get(field) or "") for field in fields)


def _level_of(description):
    return (description or {}).get("beschrijvingsniveau") or "normaal"


def language_text(fields, description):
    """A version of one language of a description: its text and the length it belongs to."""
    return {**_text_of(description, fields), "beschrijvingsniveau": _level_of(description)}


def _object_part_same(part):
    fields = OBJECT_TEXT_PARTS[part][1]
    return _same_fields((*fields, "beschrijvingsniveau") if part in LANGUAGE_HISTORIES else fields)


def _object_part_text(part, description):
    fields = OBJECT_TEXT_PARTS[part][1]
    return language_text(fields, description) if part in LANGUAGE_HISTORIES else _text_of(description, fields)


# Parts of a description with versions of their own (wish Olaf 6-12-2026): an earlier description put
# back with "Deze gebruiken" brings its description, not these.
OWN_PARTS = ("onderwerp", "onderwerp_en", "soort", "soort_door", "tekst_in_beeld", "tekst_rond_beeld")
# Who chose the kind ("soort_door"): the AI (absent or "ai"), the user for this cut-out ("gebruiker"),
# or the kind fixed for the whole file ("vast", soorten.KindStore.fix; wish Olaf 8-12-2026).


def _keep_own_parts(chosen, current):
    """Keep the subject and kind there are now in `chosen` (with what the AI gave for the subject)."""
    if not current:
        return
    for field in OWN_PARTS:
        if field in current:
            chosen[field] = current[field]
        else:
            chosen.pop(field, None)
    original = {k: v for k, v in (chosen.get("ai_origineel") or {}).items() if k not in OWN_PARTS}
    original.update({k: v for k, v in (current.get("ai_origineel") or {}).items() if k in OWN_PARTS})
    if original:
        chosen["ai_origineel"] = original
    else:
        chosen.pop("ai_origineel", None)
    chosen["bewerkt"] = bool(original) if ("bewerkt" in chosen or original) else chosen.get("bewerkt")


def current_ai(description, fields=()):
    """Which earlier text or kind is the one of the AI answer the current description is based on
    (wish Olaf 6-12-2026): that one always stays, so you can always go back to it; texts of older
    AI answers (asked again since) and versions made by hand can go. An entry knows its answer by
    "tijdstempel"; an older entry without one counts as the current AI text when its `fields` are
    what the AI gave now (ai_origineel, else the text itself), and a kind without one always stays."""
    description = description or {}
    original = description.get("ai_origineel") or {}

    def kept(entry):
        if entry.get("door", "ai") != "ai":
            return False
        if "tijdstempel" in entry:
            return entry["tijdstempel"] == description.get("tijdstempel")
        return all((entry.get(f) or "") == (original.get(f, description.get(f)) or "") for f in fields)
    return kept


def description_edited(entry):
    """Whether the description itself (a text of it, at any length) was changed by hand; a subject or
    kind changed by hand does not count, they have versions of their own (wish Olaf 6-12-2026)."""
    entry = entry or {}
    if any(k not in OWN_PARTS for k in entry.get("ai_origineel") or {}):
        return True
    return any((length or {}).get("ai_origineel") for length in (entry.get("beschrijvingen") or {}).values())


def _ai_answer(current):
    """The earlier description that is the AI answer the current one is based on (same tijdstempel,
    its description not changed by hand): it always stays (wish Olaf 6-12-2026)."""
    stamp = (current or {}).get("tijdstempel")
    return lambda entry: bool(stamp) and entry.get("tijdstempel") == stamp and not description_edited(entry)


def description_text(description):
    """What an earlier description holds as a description (wish Olaf 6-12-2026): its texts (all lengths)
    and the name; not the subject, the kind or the text read in and around the image, which have versions
    of their own (9-12-2026), nor when or how it was asked."""
    d = description or {}
    lengths = d.get("beschrijvingen") or {}
    texts = {level: [(v or {}).get("nl") or "", (v or {}).get("en") or ""] for level, v in sorted(lengths.items())} if lengths else [d.get("beschrijving") or "", d.get("beschrijving_en") or ""]
    return json.dumps([texts, d.get("bedrijf_of_naam") or ""], ensure_ascii=False, sort_keys=True)


def _distinct_texts(entries, current):
    """Each description text once (newest first), and not the text there is now: versions that differ
    only in subject or kind (from before those had versions of their own) are no other description
    (wish Olaf 6-12-2026). Of the same text, the AI answer the current one is based on wins."""
    kept = _ai_answer(current)
    now = description_text(current) if current else None
    chosen = {}
    for entry in entries:
        key = description_text(entry)
        if key == now:
            continue
        if key not in chosen or (kept(entry) and not kept(chosen[key])):
            chosen[key] = entry
    picked = {id(e) for e in chosen.values()}
    return [e for e in entries if id(e) in picked]


def prune_history(obj):
    """Keep each description text once among the earlier descriptions of an object, and not the text
    there is now (wish Olaf 6-12-2026: versions that differ only in subject or kind, from before those
    had versions of their own, are no other description). Of the same text the AI answer the current
    one is based on stays, else the newest. Returns how many versions went."""
    history = obj.get("beschrijving_geschiedenis") or []
    kept = _distinct_texts(history, obj.get("beschrijving"))
    if len(kept) != len(history):
        obj["beschrijving_geschiedenis"] = kept
    return len(history) - len(kept)


def keep_texts(obj, before, after):
    """When a new AI answer, a hand edit or an earlier version changes a text of TEXT_HISTORIES, the
    text before goes on top of its list (each once, never the current one), with who made it ("ai"
    or "gebruiker") and when it was replaced ("bewaard_op"). The description has its earlier versions
    as a whole ("beschrijving_geschiedenis")."""
    for key, fields in TEXT_HISTORIES.values():
        old, new = _text_of(before, fields), _text_of(after, fields)
        gone = None
        if any(old.values()) and not _same_fields(fields)(old, new):
            edited = any(field in ((before or {}).get("ai_origineel") or {}) for field in fields)
            gone = {**old, "door": "gebruiker" if edited else "ai", "bewaard_op": now_iso(ms=True), "tijdstempel": (before or {}).get("tijdstempel")}
        versies.keep(obj, key, gone, _same_fields(fields), MAX_TEXT_HISTORY, current=new, kept=current_ai(after, fields))


def keep_language_texts(obj, before, after):
    """A hand edit (or an earlier version of one language put back) changes the Dutch or English
    description of a cut-out: the text before goes on top of the list of that language (wish Olaf
    9-12-2026), once, never the current one, with who made it and its length; the AI text always stays."""
    for part, (key, fields) in LANGUAGE_HISTORIES.items():
        same = _object_part_same(part)
        old, new = language_text(fields, before), language_text(fields, after)
        gone = None
        if any(old[f] for f in fields) and not same(old, new):
            edited = any(f in ((before or {}).get("ai_origineel") or {}) for f in fields)
            gone = {**old, "door": "gebruiker" if edited else "ai", "bewaard_op": now_iso(ms=True), "tijdstempel": (before or {}).get("tijdstempel")}
        versies.keep(obj, key, gone, same, MAX_TEXT_HISTORY, current=new, kept=current_ai(after, fields))


def _seeded(entries, fields, current, door_of):
    """Earlier texts out of earlier whole versions (newest first): each text once, not the current one,
    with who made it and an id ("bewaard_op") that stays the same every time it is made."""
    same, seen, out = _same_fields(fields), [], []
    for i, entry in enumerate(entries):
        text = _text_of(entry, fields)
        if not any(text.values()) or same(text, current) or any(same(text, other) for other in seen):
            continue
        seen.append(text)
        stamp = entry.get("bewerkt_op") or entry.get("tijdstempel") or f"versie-{i}"
        out.append({**text, "door": door_of(entry), "bewaard_op": stamp, "tijdstempel": entry.get("tijdstempel")})
    return out[:MAX_TEXT_HISTORY]


def seed_text_histories(store):
    """Once, for data from before the text read in the image had versions of its own (wish Olaf
    9-12-2026): its earlier texts come from the earlier descriptions, of each cut-out and of the whole
    image, so no correction is lost. Only where the list is not there yet; written with the next change."""
    for obj in (store.get("objecten") or []) + (store.get("prullenbak") or []):
        earlier = obj.get("beschrijving_geschiedenis") or []
        for part in ("tekst_in_beeld", "tekst_rond_beeld"):
            key, fields = TEXT_HISTORIES[part]
            if key in obj or not earlier:
                continue
            current = _text_of(obj.get("beschrijving"), fields)
            obj[key] = _seeded(earlier, fields, current, lambda e, f=fields: "gebruiker" if any(x in (e.get("ai_origineel") or {}) for x in f) else "ai")
        # Each language (wish Olaf 9-12-2026): from the earlier versions made by hand, which stay among the
        # earlier descriptions as well, so nothing is lost.
        for key, fields in LANGUAGE_HISTORIES.values():
            by_hand = [{**e, **language_text(fields, e)} for e in earlier if e.get("bewerkt_op") and any(e.get(f) for f in fields)]
            if key not in obj and by_hand:
                obj[key] = _seeded(
                    by_hand, (*fields, "beschrijvingsniveau"), language_text(fields, obj.get("beschrijving")),
                    lambda e, f=fields: "gebruiker" if any(x in (e.get("ai_origineel") or {}) for x in f) else "ai",
                )
    overview = store.get("inventaris") or {}
    if PAGE_TEXT_HISTORY not in store and store.get("inventaris_geschiedenis"):
        store[PAGE_TEXT_HISTORY] = _seeded(
            store["inventaris_geschiedenis"], (PAGE_TEXT,), _text_of(overview, (PAGE_TEXT,)),
            lambda e: "gebruiker" if PAGE_TEXT in (e.get("ai_origineel") or {}) else "ai",
        )
    # Each language (wish Olaf 9-12-2026): its earlier hand edits come from the earlier versions made
    # by hand, which stay among the earlier descriptions as well, so nothing is lost.
    for lang in PAGE_LANGUAGES:
        key, fields = PAGE_TEXT_PARTS[lang]
        by_hand = [e for e in store.get("inventaris_geschiedenis") or [] if e.get("bewerkt_op") and any(e.get(f) for f in fields)]
        if key not in store and by_hand:
            entries = [{**e, **page_part_text(lang, e)} for e in by_hand]
            store[key] = _seeded(
                entries, (*fields, "beschrijvingsniveau"), page_part_text(lang, overview),
                lambda e, f=fields: "gebruiker" if any(x in (e.get("ai_origineel") or {}) for x in f) else "ai",
            )


def kind_choices(own=()):
    """The values "soort" may have and the list for the prompt ("handschrift (page or text of a
    manuscript), …"): the fixed kinds, the own kinds added as Wikidata items (soorten.py, their
    Q-id with their name), and "anders" last."""
    entries = [(kind, gloss) for kind, (_, gloss) in KIND_INFO.items() if kind != "anders"]
    entries += [(k["q"], k.get("en") or k.get("nl") or k["q"]) for k in own]
    entries.append(("anders", KIND_INFO["anders"][1]))
    return [kind for kind, _ in entries], ", ".join(f"{kind} ({gloss})" for kind, gloss in entries)


KINDS_PROMPT = kind_choices()[1]

KIND_RULE = "what kind of image the object is (its form, technique or genre, or the part of a page it is; not what it shows), one of: {kinds}. Give only the value before the brackets."
KIND_RULE_FIXED = 'always "{key}": the user has fixed this kind for every cut-out of this file ({gloss}). Take it as a fact when you describe the object.'


def prompt_kinds(own=(), fixed=None):
    """The kinds as the model sees them (backlog 18q): (the values it may give, the rule for "soort"
    in the prompt, {value: kind as stored}). A fixed kind keeps its Dutch name; an own kind gets its
    readable name instead of a bare Q-id (made unique with -2, -3), with its Wikidata description.
    With `fixed` (a kind fixed for the file, 18p) the only value is that kind, given as a fact."""
    entries = [(kind, gloss, kind) for kind, (_, gloss) in KIND_INFO.items() if kind != "anders"]
    taken = {kind for kind, _, _ in entries} | {"anders"}
    for k in own:
        name = " ".join(str(k.get("en") or k.get("nl") or k["q"]).replace('"', "").split()).lower()[:60] or k["q"]
        key, n = name, 2
        while key in taken:
            key, n = f"{name}-{n}", n + 1
        taken.add(key)
        about = " ".join(str(k.get("omschrijving_en") or "").split())[:120]
        entries.append((key, f"own kind: {about}" if about else "own kind", k["q"]))
    entries.append(("anders", KIND_INFO["anders"][1], "anders"))
    mapping = {key: value for key, _, value in entries}
    if fixed:
        key, gloss, value = next(((k, g, v) for k, g, v in entries if v == fixed), (fixed, fixed, fixed))
        return [key], KIND_RULE_FIXED.format(key=key, gloss=gloss), {key: value}
    return list(mapping), KIND_RULE.format(kinds=", ".join(f"{key} ({gloss})" for key, gloss, _ in entries)), mapping


KIND_RULE_PROMPT = prompt_kinds()[1]
# The order in which the model writes the four lengths: the longest first, so the shorter ones can
# pick from it (each still written on its own).
DESCRIBE_ORDER = ("uitgebreid", "normaal", "caption", "kort")

SCHEMA = {
    "type": "object",
    # In the order of thinking (backlog 18q, Olaf 8-12-2026): the model writes the fields in this
    # order, so first it reads and looks, then it describes (the longest first), and only then it
    # names and classifies; before, it chose the kind before it had looked.
    "properties": {
        "tekst_in_beeld": {"type": ["string", "null"]},
        "tekst_rond_beeld": {"type": ["string", "null"]},
        # All four lengths of the description in one answer (wish Olaf 17-11-2026), as for the
        # whole image: the slider then switches between them for free.
        **{f"beschrijving_{level}{suffix}": {"type": "string"} for level in DESCRIBE_ORDER for suffix in ("", "_en")},
        "onderwerp": {"type": "string"},
        "onderwerp_en": {"type": "string"},
        "bedrijf_of_naam": {"type": ["string", "null"]},
        "soort": {"type": "string", "enum": KINDS},
        "zekerheid": {"type": "string", "enum": ["hoog", "middel", "laag"]},
        "wikidata_suggesties": {"type": "array", "items": {"type": "string"}, "maxItems": MAX_SUGGESTIONS},
    },
    "required": [
        "tekst_in_beeld", "tekst_rond_beeld",
        *(f"beschrijving_{level}{suffix}" for level in DESCRIBE_ORDER for suffix in ("", "_en")),
        "onderwerp", "onderwerp_en", "bedrijf_of_naam", "soort", "zekerheid", "wikidata_suggesties",
    ],
    "additionalProperties": False,
}
# The texts of a stored description; "beschrijving" and "beschrijving_en" hold the length shown.
TEXT_FIELDS = ["soort", "onderwerp", "onderwerp_en", "bedrijf_of_naam", "tekst_in_beeld", "tekst_rond_beeld", "beschrijving", "beschrijving_en", "zekerheid"]

INSTRUCTIONS = """You look at a cut-out from an image on Wikimedia Commons. The cut-out shows one object (for example a coat of arms, portrait, figure, drawing, initial, map or photograph) with a margin around it; the object is in the middle.

Answer in JSON with these fields, in this order: first read and look, then describe, then name and classify.
- tekst_in_beeld: the text that is legible inside the object itself, verbatim: keep the spelling, abbreviations and capitals as written (also old spelling), separate lines with " / " and write [?] for a part you cannot read. null if none.
- tekst_rond_beeld: legible text directly above, below or beside the object in the margin, verbatim in the same way. null if none.
{descriptions}
- onderwerp: what is depicted, as a short Dutch noun phrase of 2 to 8 words without an article, e.g. "wapen van de familie Van Bronckhorst", "heilige Catharina met rad". This becomes the caption.
- onderwerp_en: the same in English, e.g. "Coat of arms of the Van Bronckhorst family". This starts the new file name.
- bedrijf_of_naam: the person, family, company or place it belongs to, if a name is legible or clearly given in the context; otherwise null. Do not guess.
- soort: {kind_rule}
- zekerheid: how sure you are about the subject and the description: hoog (clearly visible and recognised, or confirmed by legible text or the context), middel (probably right, but partly interpreted), laag (largely guessed, or the image is unclear or damaged).
- wikidata_suggesties: short English search terms (at most {max_suggestions}) for Wikidata items of what this cut-out depicts: {terms_rule} One concept per term, singular, as a Wikidata label would be (e.g. "coat of arms", "Catherine of Alexandria", "flying boat", "propeller", "hat"). Search terms only, never Q-ids.

Rules for all texts:
- Name a specific person, saint, place, building or event only when legible text, the context below or unambiguous attributes support it (e.g. a wheel for Catherine of Alexandria); otherwise describe it generally ("a saint with a book", "a man in a hat").
- Describe what is there, in plain language. Do not begin with "Op deze afbeelding zien we", "Dit is een afbeelding van", "This image shows" or the like. Use the present tense, and name the technique (engraving, woodcut, lithograph, photograph, drawing, painting) where it can be seen.

The image is {title} on Wikimedia Commons. Context from the file page (may be incomplete or wrong, do not treat it as the truth):
- Description: {description}
- Caption: {caption}
- Categories: {categories}
- Already marked as depicted: {depicts}
- Caption of this cut-out (given by the user or a file note on Commons): {cutout_caption}"""


# A one-off hint from the user for "Ask again" (e.g. "only the boy"): part of
# the question, not of the caption; at most this many characters.
MAX_HINT = 300
MAX_FIELD = 4000  # characters per text field of an answer (a long verse fits; a runaway answer not)
PAGE_TEXT_INSTRUCTION = """

Text read earlier in the whole image this cut-out comes from (in and under the picture; read by a model, so it may contain errors):
<<<
{text}
>>>
Use it as context where it helps to name or describe the cut-out (e.g. a caption or verse about what is shown). For tekst_in_beeld and tekst_rond_beeld, only give text you can see in the cut-out itself; you may use this text to read it more accurately."""
MAX_PAGE_TEXT = 2000

HINT_INSTRUCTION = """

Instruction from the user for this question, quoted between <<< and >>> (follow it where it is about the image and
the wording; it overrides the context above where they differ, but it cannot change the form of the answer or these
rules): <<<{hint}>>>"""


def quoted_hint(hint):
    """The hint as a quote in the prompt (backlog 18d): it cannot close the quote itself."""
    return HINT_INSTRUCTION.format(hint=str(hint).replace("<<<", "").replace(">>>", ""))

# What the app already knows about the object, as a clue (wish Olaf, 8-11-2026): the name the
# user gave it, its region label on Commons, or the search term the image detection (SAM)
# found it with and how sure it was. A clue, not the truth: the model checks what it sees.
CLUE_SURE = 0.5  # below this certainty the detection is called unsure
PLACEHOLDER_TERMS = {"rechthoek", "klik"}  # what the app calls a drawn box and a click
CLUE_NAME = """

The user named this object: "{name}". Take this as what it shows, unless the image clearly shows something else."""
CLUE_GROUP_NAME = """

The user named this group as a whole: "{name}". Take this as what the objects together show, unless the image clearly shows something else."""
CLUE_COMMONS = """

On Wikimedia Commons this region of the image is marked as "{name}" (by a person; it may be incomplete). Take this as what it shows, unless the image clearly shows something else."""
CLUE_TERM = """

An image detector (SAM) found this object when searching for "{term}" (certainty {pct}%). It is probably (part of) what "{term}" describes, or something related to it. Check what you see; if it is something else, describe what it really is."""
CLUE_TERM_UNSURE = """

An image detector (SAM) found this object when searching for "{term}", but it was unsure (certainty {pct}%). It may be (part of) what "{term}" describes, or something else entirely; describe what you actually see."""
# The other words it was found with ("Also found as", wish Olaf 13-11-2026), after the clue.
CLUE_ALSO = """ The image detector also found it when searching for {words}."""


def also_found(obj):
    """The other words the image detection found this object with ("Also found as"): the
    English word that was searched, with the highest certainty, without its own term and
    without clicks or drawn boxes. [(word, score or None)], in the order found."""
    own = {str(obj.get(k) or "").strip().lower() for k in ("zoekterm", "label")}
    words = {}
    for entry in obj.get("ook") or []:
        word = " ".join(str(entry.get("label") or entry.get("zoekterm") or "").split())[:80]
        key = word.lower()
        if not word or key in own or key in INTERNAL_LABELS:
            continue
        score = entry.get("score")
        if key not in words or (score is not None and (words[key][1] is None or score > words[key][1])):
            words[key] = (word, score)
    return list(words.values())


def also_found_sentence(obj):
    """CLUE_ALSO for the words in also_found, or "" when there are none."""
    found = also_found(obj)
    if not found:
        return ""
    parts = [f'"{word}" (certainty {round(score * 100)}%)' if score is not None else f'"{word}"' for word, score in found]
    words = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return CLUE_ALSO.format(words=words)


def detection_clue(obj):
    """The clue sentence for an object (with its leading blank line), and what it was based on;
    ("", None) when there is none. A name the user gave (the pencil) always goes along, for
    every kind of object: found, drawn, clicked or a group (wish Olaf, 8-11-2026). Without a
    name there is none for a group (its members are named already), a drawn box or a click."""
    name = " ".join(str(obj.get("naam") or "").split())[:120]
    is_group = obj.get("bron") == "groep" or bool(obj.get("groep"))
    also = "" if is_group else also_found_sentence(obj)  # "Also found as" goes along (wish Olaf)
    if name:
        return (CLUE_GROUP_NAME if is_group else CLUE_NAME).format(name=name) + also, "naam"
    if is_group:
        return "", None
    if obj.get("bron") == "commons":
        label = " ".join(str(obj.get("label_item") or obj.get("label") or "").split())[:120]
        return (CLUE_COMMONS.format(name=label) + also, "commons") if label else ("", None)
    # A box drawn by hand ("rechthoek") or a click ("klik") has no real search term.
    if obj.get("bron") == "handmatig":
        return "", None
    term = " ".join(str(obj.get("zoekterm") or "").split())[:80]
    if not term or term.lower() in PLACEHOLDER_TERMS:
        return "", None
    score = obj.get("score")
    if score is None:
        return CLUE_TERM.format(term=term, pct="unknown").replace(" (certainty unknown%)", "") + also, "zoekterm"
    template = CLUE_TERM if score >= CLUE_SURE else CLUE_TERM_UNSURE
    return template.format(term=term, pct=round(score * 100)) + also, "zoekterm"


# A group (7.4): its box also shows what lies between its members, so the question
# says what the group is made of and to look at those only (wish Olaf, 5-11-2026).
GROUP_INSTRUCTION = """

This cut-out is a group of several objects that belong together: {members}. Describe only these objects, together; ignore everything else that is visible in the image, also between them."""
# With space around the cut-out (the margin slider), the surroundings are there to be used:
# as context, e.g. a caption printed under the picture, not as part of the subject.
GROUP_INSTRUCTION_CONTEXT = """

This cut-out is a group of several objects that belong together: {members}. Describe only these objects, together, as the subject. The image also shows some of their surroundings: use those only as context, for instance text printed around them (a caption), but do not describe other things as part of the subject."""


def group_members(obj):
    """What a group consists of, in English, e.g. "lemon (1), bunch of grapes (2)";
    "" for an object that is not a group."""
    counts = {}
    for member in (obj.get("groep") or {}).get("leden", []):
        description = member.get("beschrijving") or {}
        label = member.get("label_en") or member.get("label") or ""
        if label.lower() in INTERNAL_LABELS:
            label = ""
        name = member.get("naam") or description.get("onderwerp_en") or (member.get("bijschrift") or {}).get("tekst") or label or "object"
        name = " ".join(str(name).split())[:60]
        counts[name] = counts.get(name, 0) + 1
    return ", ".join(f"{name} ({count})" for name, count in counts.items())


# What the members of a group were described as before, alone (wish Olaf, 6-11-2026): context
# for the group as a whole. Marked as earlier answers that may be wrong, so the image counts.
GROUP_CONTEXT_INSTRUCTION = """

Earlier AI descriptions of these objects, each made of that object on its own (they may be wrong; what you see in the image counts):
{lines}"""
MAX_MEMBER_CONTEXT = 400  # characters per member
MAX_GROUP_CONTEXT = 2400  # characters for all members together


def member_context(member):
    """One member's earlier description as one line of context ("" without one):
    its subject and description in English, and the text read in and around it."""
    description = member.get("beschrijving") or {}
    text = " ".join(str(description.get("beschrijving_en") or "").split())
    if not text:
        return ""
    name = description.get("onderwerp_en") or (member.get("bijschrift") or {}).get("tekst") or member.get("label_en") or member.get("label") or "object"
    line = f"- {' '.join(str(name).split())[:60]}: {text}"
    for key, label in (("tekst_in_beeld", "Text in it"), ("tekst_rond_beeld", "Text around it")):
        read = " ".join(str(description.get(key) or "").split())
        if read:
            line += f' {label}: "{read}".'
    return line[:MAX_MEMBER_CONTEXT]


COMMONS_CONTEXT_INSTRUCTION = """
What Commons already says about this image, entered by people (use it as context, for names and meaning; still describe and list only what you can see, and do not copy it word for word):
{context}"""
MAX_COMMONS_CONTEXT = 1500


def commons_context(file):
    """The captions and the depicts (P180) items already on the file, as context
    for the AI (backlog 26); "" when there are none. Free: read with the file."""
    sdc_summary = file.get("sdc") or {}
    lines = []
    for lang, text in sorted((sdc_summary.get("captions") or {}).items()):
        if text:
            lines.append(f"- caption ({lang}): {' '.join(str(text).split())}")
    names = []
    for statement in sdc_summary.get("beeldt_af") or []:
        if statement.get("soort") != "item":
            continue
        name = statement.get("label_en") or statement.get("label") or statement.get("waarde")
        if name and name not in names:
            names.append(name)
    if names:
        lines.append(f"- depicts: {', '.join(names)}")
    return "\n".join(lines)[:MAX_COMMONS_CONTEXT]


def group_context(obj):
    """The earlier descriptions of a group's members, one line each; "" when none has one."""
    lines = [line for line in (member_context(m) for m in (obj.get("groep") or {}).get("leden", [])) if line]
    return "\n".join(lines)[:MAX_GROUP_CONTEXT]


# Earlier descriptions kept per object, newest first, to choose from again.
MAX_HISTORY = 30

# The texts of a description the user may change by hand, in both languages.
EDITABLE = ("onderwerp", "onderwerp_en", "bedrijf_of_naam", "beschrijving", "beschrijving_en", "tekst_in_beeld", "tekst_rond_beeld")


def price(model):
    return PRICES.get(model, PRICES["muse-spark-1.3"])


def cost(model, input_tokens, output_tokens):
    p_in, p_out = price(model)
    return round((input_tokens * p_in + output_tokens * p_out) / 1_000_000, 6)


def estimate(model, effort=None, input_tokens=None):
    output = ESTIMATE_OUTPUT_PER_EFFORT.get(effort, ESTIMATE_TOKENS[1])
    return cost(model, input_tokens or ESTIMATE_TOKENS[0], output)


# -- Page overview ("Wat staat op deze pagina?") --------------------------------

INVENTORY_VERSION = 3  # 2: kind and summary also in English; 3: the text in and under the image
PAGE_WIDTH = 1600  # pixels of the page image sent to the model
ESTIMATE_PAGE_INPUT = 3000  # tokens: a whole page at 1600 px plus the question
MAX_TERMS = 12

# How many kinds of objects the search terms ask for (the slider at "Beschrijf deze
# afbeelding", functional design 7.6): from the one main subject to many small details.
# Level -> (at most this many terms, the rule for the terms in the question).
# "normaal" is the question as it was before the slider, so its answers stay in the cache.
DETAIL_LEVELS = {
    "hoofdonderwerp": (1, "only the one main subject of the image: the single most important thing it shows."),
    "hoofdzaken": (3, "at most 3 distinct kinds of visual objects: only the main subjects, large and prominent."),
    "normaal": (MAX_TERMS, "at most 12 distinct kinds of visual objects, most frequent or most striking first."),
    "details": (20, "up to 20 distinct kinds of visual objects, also small details (such as insects, small animals, buttons, jewellery, ornaments, things in the background), most striking first."),
}
DEFAULT_DETAIL = "normaal"

CAPTION_MAX = MAX_CAPTION  # characters: the limit of a caption (label) in the structured data on Commons
CAPTION_ASK = 230  # what the question asks for, to leave some room


def cap_caption(text, limit=CAPTION_MAX):
    """A text of at most `limit` characters: cut after the last whole sentence that fits,
    else after the last whole word, with "…" (which counts)."""
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    head = text[:limit]
    end = max(head.rfind(". "), head.rfind("! "), head.rfind("? "))
    if end >= limit // 2:
        return head[: end + 1]
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:")
    return cut + "…"

# How long the description of the whole image is (the slider at "Beschrijving laten maken",
# wish Olaf 6-11-2026). Level -> (rule for samenvatting, rule for samenvatting_en).
# "normaal" is the question as it was before the slider, so its answers stay in the cache.
DESCRIPTION_LEVELS = {
    "kort": ("a few words in Dutch: what the image shows, at most one short sentence.", "the same in English."),
    "normaal": ("one sentence in Dutch about what is visible.", "the same sentence in English."),
    # A caption for the structured data on Commons (wish Olaf, 6-11-2026): at most 250 characters
    # (Commons:File captions). Asked a little shorter; cut to the limit afterwards if needed.
    "caption": (
        f"a caption in Dutch for Wikimedia Commons: one or two plain sentences about what is shown, as rich as fits (who or what, where, what happens, notable details), at most {CAPTION_ASK} characters, no markup, no links.",
        f"the same caption in English, also at most {CAPTION_ASK} characters.",
    ),
    "uitgebreid": (
        "a paragraph of three to five sentences in Dutch: what is shown, the composition, notable details, colours and style.",
        "the same paragraph in English.",
    ),
}
DEFAULT_DESCRIPTION_LEVEL = "normaal"
# A new description of the whole image is a Commons caption unless asked otherwise (wish Olaf,
# 11-11-2026): rich, but never longer than 250 characters, so it can go to Commons as it is.
PAGE_DEFAULT_DESCRIPTION_LEVEL = "caption"
# All four lengths come in one call (wish Olaf, 11-11-2026): the slider then switches between
# them for free. One field per length and language in the answer.
SUMMARY_FIELDS = tuple(f"samenvatting_{level}{suffix}" for level in DESCRIPTION_LEVELS for suffix in ("", "_en"))
SUMMARY_LINES = "\n".join(f"- samenvatting_{level}: {{rule_{level}}}\n- samenvatting_{level}_en: {{rule_{level}_en}}" for level in DESCRIPTION_LEVELS)
SUMMARY_RULES = {
    **{f"rule_{level}": rule for level, (rule, _) in DESCRIPTION_LEVELS.items()},
    **{f"rule_{level}_en": rule_en for level, (_, rule_en) in DESCRIPTION_LEVELS.items()},
}
SUMMARY_NOTE = "The four samenvatting lengths are separate descriptions of the same image: write each one on its own, do not just cut a longer one."

INVENTORY_SCHEMA = {
    "type": "object",
    "properties": {
        "paginasoort": {"type": "string"},
        "paginasoort_en": {"type": "string"},
        **{field: {"type": "string"} for field in SUMMARY_FIELDS},
        "tekst": {"type": "string"},
        "zoektermen": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "en": {"type": "string"},
                    "nl": {"type": "string"},
                    "aantal": {"type": "integer"},
                    "waar": {"type": "string"},
                },
                "required": ["en", "nl", "aantal", "waar"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["paginasoort", "paginasoort_en", *SUMMARY_FIELDS, "tekst", "zoektermen"],
    "additionalProperties": False,
}

INVENTORY_INSTRUCTIONS = """You look at one whole image on Wikimedia Commons: {publication}.

List the visual objects in this image (not text), so that an open-vocabulary object detector (SAM) can find them. Answer in JSON:
- paginasoort: the kind of image in Dutch, a few words (e.g. "albumblad met wapens", "prent", "kaart", "pagina uit een getijdenboek").
- paginasoort_en: the same in English.
{summaries}
- tekst: all text you can read in the image, including captions or verses printed under or around the picture, transcribed literally in its own language and spelling, with a newline between separate lines or blocks. Read it carefully; mark a word you cannot read with [?]. Leave it empty when there is no text.
- zoektermen: {terms_rule} For each:
  - en: a short English noun phrase for the detector, singular, 1-3 words, concrete and visual (e.g. "portrait", "coat of arms", "saint", "angel", "decorated initial", "ship", "map", "flower", "ornament").
  - nl: the same in Dutch.
  - aantal: how many you see (an estimate).
  - waar: where in the image, in Dutch (e.g. "linksboven", "onderste helft").
Only list what you can actually see; do not guess. In zoektermen, skip plain text and borders. {summary_note}"""


# The two parts of the overview that can be asked again (or removed) on their own
# (since 0.29.0): the description of the image, and the search terms for SAM.
INVENTORY_PARTS = {
    "beschrijving": ("paginasoort", "paginasoort_en", "samenvatting", "samenvatting_en", "tekst"),
    "zoektermen": ("zoektermen",),
}
# What each part asks the model for: the description asks all four lengths.
INVENTORY_ASK = {
    "beschrijving": ("paginasoort", "paginasoort_en", *SUMMARY_FIELDS, "tekst"),
    "zoektermen": ("zoektermen",),
}
PART_INTRO = {
    "beschrijving": "Describe this image. Answer in JSON:",
    "zoektermen": "List the visual objects in this image (not text), so that an open-vocabulary object detector (SAM) can find them. Answer in JSON:",
}


PART_LOG = {"beschrijving": " – beschrijving opnieuw", "zoektermen": " – zoektermen opnieuw"}


# The description of the image (the "beschrijving" part), and what says how it was made.
PAGE_DESCRIPTION = INVENTORY_PARTS["beschrijving"]
# The text read in and under the image has versions of its own (wish Olaf 9-12-2026): a version of the
# description is its kind and summary; the earlier texts are a list of their own on the page store.
PAGE_TEXT = "tekst"
PAGE_OWN = tuple(k for k in PAGE_DESCRIPTION if k != PAGE_TEXT)
PAGE_TEXT_HISTORY = "inventaris_tekst_geschiedenis"
# Each language of the description has versions of its own as well (wish Olaf 9-12-2026): its kind and
# summary at the length shown, kept when edited by hand or put back. "inventaris_geschiedenis" keeps the
# whole answers (both languages, all four lengths), replaced by a new AI answer or an earlier one.
PAGE_TEXT_PARTS = {
    "tekst": (PAGE_TEXT_HISTORY, (PAGE_TEXT,)),
    "nl": ("inventaris_nl_geschiedenis", ("paginasoort", "samenvatting")),
    "en": ("inventaris_en_geschiedenis", ("paginasoort_en", "samenvatting_en")),
}
PAGE_LANGUAGES = ("nl", "en")


def page_part_text(part, overview):
    """What a version of one text of the description of the whole image holds: its fields, and for a
    language the length it belongs to (a hand edit belongs to the length shown)."""
    text = _text_of(overview, PAGE_TEXT_PARTS[part][1])
    if part in PAGE_LANGUAGES:
        text["beschrijvingsniveau"] = (overview or {}).get("beschrijvingsniveau") or DEFAULT_DESCRIPTION_LEVEL
    return text


def _page_part_same(part):
    fields = PAGE_TEXT_PARTS[part][1]
    return _same_fields((*fields, "beschrijvingsniveau") if part in PAGE_LANGUAGES else fields)


def page_part_kept(part, overview):
    """The earlier text of this part that always stays: the one of the AI answer the description is based on."""
    fields = PAGE_TEXT_PARTS[part][1]
    stamp = page_description_made(overview).get("tijdstempel")
    original = (overview or {}).get("ai_origineel") or {}

    def kept(entry):
        if entry.get("door", "ai") != "ai":
            return False
        if entry.get("tijdstempel"):
            return entry["tijdstempel"] == stamp
        return all((entry.get(f) or "") == (original.get(f, (overview or {}).get(f)) or "") for f in fields)
    return kept
DESCRIPTION_META = ("bewerkt", "bewerkt_op", "ai_origineel")


def page_description_made(overview):
    """Model and time of the AI description: of the part asked anew, else of the overview."""
    overview = overview or {}
    return (overview.get("delen") or {}).get("beschrijving") or overview


def page_description_version(overview):
    """The id of the current description: when it was edited by hand, else made."""
    overview = overview or {}
    return overview.get("bewerkt_op") or page_description_made(overview).get("tijdstempel") or ""


SHOWN = (("nl", "samenvatting"), ("en", "samenvatting_en"))


def sync_description_length(overview, shown=SHOWN):
    """Write the shown summary (with its own AI original) back into its length in
    "beschrijvingen", so each length keeps its hand edits (wish Olaf, 11-11-2026).
    `shown`: the fields that show it (SHOWN for the image, OBJECT_SHOWN for a cut-out)."""
    lengths, level = overview.get("beschrijvingen"), overview.get("beschrijvingsniveau")
    if not isinstance(lengths, dict) or not lengths or level not in DESCRIPTION_LEVELS:
        return
    original = overview.get("ai_origineel") or {}
    entry = {lang: overview.get(field) or "" for lang, field in shown}
    ai = {lang: original[field] for lang, field in shown if field in original}
    if ai:
        entry["ai_origineel"] = ai
    lengths[level] = entry


def show_description_length(overview, level, shown=SHOWN):
    """Show another length: its text, with its own hand edits and AI original, becomes
    the summary of the overview (or the description of a cut-out, with OBJECT_SHOWN).
    Free; the other lengths stay as they are."""
    sync_description_length(overview, shown)
    entry = (overview.get("beschrijvingen") or {}).get(level) or {}
    for lang, field in shown:
        overview[field] = entry.get(lang) or ""
    shown_fields = {field for _, field in shown}
    original = {k: v for k, v in (overview.get("ai_origineel") or {}).items() if k not in shown_fields}
    original.update({field: entry["ai_origineel"][lang] for lang, field in shown if lang in (entry.get("ai_origineel") or {})})
    if original:
        overview["ai_origineel"] = original
    else:
        overview.pop("ai_origineel", None)
    if "bewerkt" in overview or original:
        overview["bewerkt"] = bool(original)
    overview["beschrijvingsniveau"] = level


def show_object_length(description, level):
    """Show the chosen length of a cut-out's description (made with all four): that one,
    else "normaal", else the first there is. An older description has only its own."""
    lengths = description.get("beschrijvingen") or {}
    if lengths:
        chosen = level if level in lengths else DEFAULT_DESCRIPTION_LEVEL if DEFAULT_DESCRIPTION_LEVEL in lengths else next(iter(lengths))
        show_description_length(description, chosen, OBJECT_SHOWN)
    return description


def page_description_snapshot(overview):
    """The description of the overview as a version for the history: all four lengths."""
    overview = copied(overview)
    sync_description_length(overview)
    made = page_description_made(overview)
    snapshot = {k: overview.get(k) or "" for k in PAGE_OWN}
    if overview.get("beschrijvingen"):
        snapshot["beschrijvingen"] = overview["beschrijvingen"]
    snapshot.update({"model": made.get("model"), "tijdstempel": made.get("tijdstempel"), "versie": page_description_version(overview)})
    # How long it was asked to be (the Length slider); before the slider every one was "normaal".
    snapshot["beschrijvingsniveau"] = overview.get("beschrijvingsniveau") or DEFAULT_DESCRIPTION_LEVEL
    snapshot.update({k: overview[k] for k in DESCRIPTION_META if overview.get(k)})
    original = {k: v for k, v in (snapshot.get("ai_origineel") or {}).items() if k != PAGE_TEXT}
    if original:
        snapshot["ai_origineel"] = original
    else:
        snapshot.pop("ai_origineel", None)
    return copied(snapshot)


def inventory_schema(part=None):
    """The answer format for the whole overview, or for one part of it."""
    if part is None:
        return INVENTORY_SCHEMA
    keys = INVENTORY_ASK[part]
    return {
        "type": "object",
        "properties": {k: v for k, v in INVENTORY_SCHEMA["properties"].items() if k in keys},
        "required": list(keys),
        "additionalProperties": False,
    }


def inventory_instructions(publication, part=None, detail=DEFAULT_DETAIL):
    """The question for the whole overview, or for one part: the same field
    descriptions as the whole question, so both parts stay alike. `detail`
    (DETAIL_LEVELS) says how many kinds of objects the search terms ask for.
    The description comes in all four lengths (DESCRIPTION_LEVELS) at once."""
    rules = {"terms_rule": DETAIL_LEVELS[detail][1], "summary_note": SUMMARY_NOTE, **SUMMARY_RULES}
    template = INVENTORY_INSTRUCTIONS.replace("{summaries}", SUMMARY_LINES)
    if part is None:
        return template.format(publication=publication, **rules)
    keys, kept, keep = INVENTORY_ASK[part], [], False
    for line in template.splitlines():
        field = re.match(r"- (\w+):", line)
        if field:
            keep = field.group(1) in keys
        elif not line.startswith("  "):
            keep = False
        if keep:
            kept.append(line)
    end = {
        "beschrijving": "Only describe what you can actually see; do not guess. {summary_note}",
        "zoektermen": "Only list what you can actually see; do not guess. In zoektermen, skip plain text and borders.",
    }[part]
    text = f"You look at one whole image on Wikimedia Commons: {{publication}}.\n\n{PART_INTRO[part]}\n" + "\n".join(kept) + "\n" + end
    return text.format(publication=publication, **rules)


def json_object(text):
    """The JSON object in an answer of the AI (also inside a ```json block), or None when there is
    none or it cannot be read. One place for every answer (wish Olaf 6-12-2026)."""
    match = re.search(r"\{.*\}", text or "", re.S)
    try:
        data = json.loads(match.group(0)) if match else None
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def copied(value):
    """A deep copy of stored JSON data (a description, a version), to change without touching the original."""
    return copy.deepcopy(value)


def parse_inventory(text, max_terms=MAX_TERMS):
    """The overview from the answer; terms are cleaned, de-duplicated and capped."""
    data = json_object(text)
    if not isinstance(data, dict):
        # Not JSON: "inventory" does not keep this as an answer (it says so and asks to retry).
        return {"paginasoort": "", "paginasoort_en": "", "samenvatting": " ".join((text or "").split())[:300], "samenvatting_en": "", "tekst": "", "zoektermen": [], "onleesbaar": True}
    terms, seen = [], set()
    for entry in data.get("zoektermen") or []:
        if not isinstance(entry, dict):
            continue
        en = " ".join(str(entry.get("en") or "").lower().split())
        if not en or en in seen or len(en) > 40:
            continue
        seen.add(en)
        try:
            count = max(1, int(entry.get("aantal") or 1))
        except (TypeError, ValueError):
            count = 1
        terms.append({"en": en, "nl": " ".join(str(entry.get("nl") or en).split()), "aantal": count, "waar": str(entry.get("waar") or "")})
        if len(terms) == max_terms:
            break
    clean = lambda key: " ".join(str(data.get(key) or "").split())  # noqa: E731
    lengths = {}
    for level in DESCRIPTION_LEVELS:
        nl, en = clean(f"samenvatting_{level}"), clean(f"samenvatting_{level}_en")
        if level == "caption":  # never longer than Commons allows
            nl, en = cap_caption(nl), cap_caption(en)
        if nl or en:
            lengths[level] = {"nl": nl, "en": en}
    return {
        "paginasoort": clean("paginasoort"),
        "paginasoort_en": clean("paginasoort_en"),
        # The shown length; "inventory" puts the chosen one here (an answer in the old format has it).
        "samenvatting": clean("samenvatting"),
        "samenvatting_en": clean("samenvatting_en"),
        "beschrijvingen": lengths,
        # The text in the image keeps its line breaks (verses, captions in two columns).
        "tekst": "\n".join(" ".join(line.split()) for line in str(data.get("tekst") or "").splitlines() if line.strip())[:2000],
        "zoektermen": terms,
    }


# ---------------------------------------------------------------------------
# Model choice
# ---------------------------------------------------------------------------


def choose_model(file, config):
    """The model for a file, with the reason (6.3). Contributor only when it
    is switched on, the file is public domain (P6216 and a PD template, no CC)
    and none of the labels trademark, personality rights or under discussion
    apply. Anything else goes to Standard.

    Returns {"model", "rechtenvrij", "reden", "reden_code", "labels"}: the
    reason as Dutch text (for logs and usage) and as a code the interface
    translates."""
    standard = config["BEELDMODEL"]
    rights = file.get("rechten") or {}
    blocking = BLOCKING_LABELS & set(rights.get("labels", []))
    free = bool(rights.get("publiek_domein")) and not blocking
    if free and config["BEELDMODEL_CONTRIBUTOR"]:
        return {
            "model": config["BEELDMODEL_RECHTENVRIJ"],
            "rechtenvrij": True,
            "reden": "Publiek domein: auteursrechtstatus Q19652 en een PD-sjabloon, zonder rechtenlabels.",
            "reden_code": "publiek_domein",
            "labels": [],
        }
    if free:
        code, reason = "contributor_uit", "Publiek domein, maar de goedkope Contributor-route staat uit (BEELDMODEL_CONTRIBUTOR)."
    elif blocking:
        code, reason = "rechtenlabel", "Rechtenlabel op het origineel: " + ", ".join(sorted(blocking)) + "."
    else:
        code, reason = "niet_vrij", "Niet (zeker) publiek domein: een licentie met voorwaarden, of geen auteursrechtstatus Q19652."
    return {"model": standard, "rechtenvrij": False, "reden": reason, "reden_code": code, "labels": sorted(blocking)}


# ---------------------------------------------------------------------------
# Request and response
# ---------------------------------------------------------------------------


MAX_OWN_PROMPT = 12000  # characters of a prompt of your own ("What is this?", wish Olaf)
MAX_PROMPT_HISTORY = 20  # earlier prompts of your own kept per object
MAX_PROMPT_LABEL = 100  # characters of the short description of a prompt of your own


def clean_own_prompt(text):
    """A prompt of your own: its lines kept (the app's prompt has a structure), trailing
    spaces and empty lines at the ends removed, at most MAX_OWN_PROMPT characters."""
    lines = [line.rstrip() for line in str(text or "").replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()[:MAX_OWN_PROMPT]


def clean_prompt_label(label):
    """The short description you give a prompt of your own (a title, a few tags, a version):
    one line, at most MAX_PROMPT_LABEL characters; "" when there is none (wish Olaf 2-12-2026)."""
    return " ".join(str(label or "").split())[:MAX_PROMPT_LABEL]


def unique_prompt_label(label, taken):
    """`label`, or with a number behind it, "(2)", "(3)" …, when another prompt of yours already has
    it (case and spaces do not count; wish Olaf 2-12-2026), so every description is unique."""
    if not label:
        return ""
    taken = {t.casefold() for t in taken if t}
    if label.casefold() not in taken:
        return label
    base = re.sub(r"\s*\(\d+\)$", "", label) or label
    number = 2
    while True:
        suffix = f" ({number})"
        candidate = base[: MAX_PROMPT_LABEL - len(suffix)].rstrip() + suffix
        if candidate.casefold() not in taken:
            return candidate
        number += 1


# Earlier prompts of your own (versies.py): one or all removed, and back with Undo.
MISSING_PROMPT = "Deze eerdere prompt bestaat niet (meer)."


def forget_prompts(holder, history_key="prompt_geschiedenis", version=None):
    """Remove one earlier prompt (its "bewaard_op") or, without `version`, all of them."""
    which = None if version is None else (lambda h: h.get("bewaard_op") == version)
    return versies.forget(holder, history_key, which, missing=MISSING_PROMPT)


def restore_prompts(holder, key="prompt_eigen", history_key="prompt_geschiedenis"):
    """Undo the last removal of earlier prompts (each text once, not your current prompt)."""
    current = (holder.get(key) or {}).get("tekst")
    versies.restore(
        holder, history_key, same=lambda a, b: a.get("tekst") == b.get("tekst"), is_current=lambda e: e.get("tekst") == current,
        order=lambda h: h.get("bewaard_op") or "", limit=MAX_PROMPT_HISTORY,
    )


def _same_text(a, b):
    """Whether two prompts of your own are the same (their text)."""
    return a.get("tekst") == b.get("tekst")


def apply_own_prompt(holder, text, key="prompt_eigen", history_key="prompt_geschiedenis", label=None):
    """Make `text` the prompt of your own on `holder` (an object, or a page store); None or
    "": back to the app's prompt. The one before goes on top of the history, each text once,
    at most MAX_PROMPT_HISTORY. `label`: your short description of it, kept with it (and in
    the history)."""
    text = clean_own_prompt(text)
    label = clean_prompt_label(label)
    history = versies.keep(holder, history_key, holder.get(key), _same_text, MAX_PROMPT_HISTORY, current={"tekst": text})
    # Unique among your other prompts (the one with this same text is replaced, so it does not count).
    label = unique_prompt_label(label, [h.get("label") for h in history])
    if text:
        holder[key] = {"tekst": text, "bewaard_op": now_iso(ms=True), **({"label": label} if label else {})}
    else:
        holder.pop(key, None)


# Your own prompt for asking a part of the page overview anew (wish Olaf 13-11-2026): the
# description and the search terms each have one, kept in the page store under these keys
# (your prompt, your earlier ones).
PAGE_PROMPT_KEYS = {
    "beschrijving": ("inventaris_prompt_eigen", "inventaris_prompt_geschiedenis"),
    "zoektermen": ("zoektermen_prompt_eigen", "zoektermen_prompt_geschiedenis"),
}


def clean_margin(margin):
    """The margin as a share of the box, 0 to MAX_MARGIN in steps of 0.05;
    MARGIN when not given or not a number."""
    try:
        value = float(margin)
    except (TypeError, ValueError):
        return MARGIN
    if value != value:  # NaN
        return MARGIN
    return round(min(MAX_MARGIN, max(0.0, value)) * 20) / 20


def model_input(page_image, page_width, box, margin=MARGIN, max_side=MAX_SIDE, outline=False):
    """(JPEG bytes, size) of the box plus a margin, at most `max_side` pixels:
    what the model sees. With `outline` the box is drawn in red, for the
    preview in the interface only (never sent to the model)."""
    scale = page_image.width / page_width
    dx, dy = box["w"] * margin, box["h"] * margin
    left = max(0, int((box["x"] - dx) * scale))
    top = max(0, int((box["y"] - dy) * scale))
    right = min(page_image.width, round((box["x"] + box["w"] + dx) * scale))
    bottom = min(page_image.height, round((box["y"] + box["h"] + dy) * scale))
    crop = page_image.crop((left, top, max(left + 1, right), max(top + 1, bottom))).convert("RGB")
    factor = max_side / max(crop.size)
    if factor < 1:
        crop = crop.resize((max(1, round(crop.width * factor)), max(1, round(crop.height * factor))))
    else:
        factor = 1.0
    if outline:
        draw = ImageDraw.Draw(crop)
        x0 = (box["x"] * scale - left) * factor
        y0 = (box["y"] * scale - top) * factor
        x1 = ((box["x"] + box["w"]) * scale - left) * factor
        y1 = ((box["y"] + box["h"]) * scale - top) * factor
        draw.rectangle((x0, y0, x1 - 1, y1 - 1), outline=(221, 51, 51), width=max(2, round(max(crop.size) / 250)))
    return encode(crop, "JPEG", quality=88), crop.size


def crop_with_margin(page_image, page_width, box, margin=MARGIN, max_side=MAX_SIDE):
    """JPEG data URL of the box plus a margin, at most `max_side` pixels."""
    data, size = model_input(page_image, page_width, box, margin, max_side)
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii"), size


def context(file):
    """The Commons context for the question (6.2): description, caption,
    visible categories and existing depicts items, shortened."""
    summary = file.get("sdc") or {}
    captions = summary.get("captions") or {}
    caption = captions.get("en") or captions.get("nl") or next(iter(captions.values()), None)
    description = " ".join((file.get("beschrijving") or "").split())
    if len(description) > CONTEXT_CHARS:
        description = description[:CONTEXT_CHARS].rstrip() + "…"
    depicts = [d.get("label_en") or d.get("label") for d in summary.get("beeldt_af", [])]
    return {
        "description": f'"{description}"' if description else "none",
        "caption": f'"{caption}"' if caption else "none",
        "categories": ", ".join(file.get("categorieen") or []) or "none",
        "depicts": ", ".join(dict.fromkeys(d for d in depicts if d)) or "none",
    }


def clean_hint(hint):
    """The user's hint as one line, at most MAX_HINT characters ("" if none)."""
    return " ".join(str(hint or "").split())[:MAX_HINT]


# How long the description of one object is (the Length slider in the AI modifiers, wish
# Olaf 6-11-2026): the same stops as for the whole image. "normaal" keeps the question as it
# was, so earlier answers stay in the cache.
OBJECT_DESCRIPTION_LEVELS = {
    "kort": ("a few words in Dutch: what the object is, at most one short sentence.", "the same in English."),
    "normaal": ("one or two sentences in Dutch describing what is shown.", "the same in English."),
    "caption": None,  # filled in below: the Commons caption rule of DESCRIPTION_LEVELS
    "uitgebreid": (
        "a paragraph of three to five sentences in Dutch: what is shown, notable details, colours and style.",
        "the same paragraph in English.",
    ),
}


OBJECT_DESCRIPTION_LEVELS["caption"] = DESCRIPTION_LEVELS["caption"]
# How many search terms for 'depicts' the AI gives for a cut-out (the Level of detail slider in
# AI steering, as for the whole image; wish Olaf 17-11-2026). Level -> (at most, the rule).
OBJECT_TERM_LEVELS = {
    "hoofdonderwerp": (1, "only the one main subject of this cut-out."),
    "hoofdzaken": (3, "first the main subject, then at most 2 other prominent people or things you name in beschrijving_uitgebreid."),
    "normaal": (10, "first the main subject, then every distinct person, animal, object, vehicle, building or place you name in beschrijving_uitgebreid."),
    "details": (
        20,
        "first the main subject, then every distinct person, animal, object, vehicle, building or place you name in beschrijving_uitgebreid, also small details (clothing, accessories, tools, ornaments, things in the background).",
    ),
}


def object_schema(detail=DEFAULT_DETAIL, kinds=None):
    """The answer format for a cut-out, with as many search terms as the level of detail allows,
    and the kinds to choose from (with the own kinds, kind_choices)."""
    schema = copied(SCHEMA)
    if kinds:
        schema["properties"]["soort"]["enum"] = list(kinds)
    schema["properties"]["wikidata_suggesties"]["maxItems"] = OBJECT_TERM_LEVELS[detail][0]
    return schema
OBJECT_SUMMARY_LINES = "\n".join(
    f"- beschrijving_{level}: {OBJECT_DESCRIPTION_LEVELS[level][0]}\n- beschrijving_{level}_en: {OBJECT_DESCRIPTION_LEVELS[level][1]}" for level in DESCRIBE_ORDER
) + "\n  The four beschrijving lengths are separate descriptions of the same cut-out, the longest first: write each one on its own, do not just cut a longer one."
# The fields of the stored description that show the chosen length.
OBJECT_SHOWN = (("nl", "beschrijving"), ("en", "beschrijving_en"))


def build_prompt(file, caption=None, hint=None, page_text=None, group=None, members_context=None, surroundings=False, description_level=DEFAULT_DESCRIPTION_LEVEL, clue="", detail=DEFAULT_DETAIL, kind_rule=KIND_RULE_PROMPT):
    # All four lengths are asked at once (wish Olaf 17-11-2026); description_level only says
    # which one is shown, so it no longer changes the question.
    caption = " ".join((caption or "").split())[:CONTEXT_CHARS]
    most, terms_rule = OBJECT_TERM_LEVELS.get(detail) or OBJECT_TERM_LEVELS[DEFAULT_DETAIL]
    prompt = INSTRUCTIONS.format(
        descriptions=OBJECT_SUMMARY_LINES,
        kind_rule=kind_rule,
        max_suggestions=most,
        terms_rule=terms_rule,
        title=f'"{file.get("naam") or file.get("titel")}"',
        cutout_caption=f'"{caption}"' if caption else "none",
        **context(file),
    )
    prompt += clue or ""  # what the app already knows about this object (detection_clue)
    # The markers that frame the text cannot occur in it (a text that "closes" its own block).
    page_text = (page_text or "").replace("<<<", "").replace(">>>", "").strip()[:MAX_PAGE_TEXT]
    if page_text:
        prompt += PAGE_TEXT_INSTRUCTION.format(text=page_text)
    if group:
        prompt += (GROUP_INSTRUCTION_CONTEXT if surroundings else GROUP_INSTRUCTION).format(members=group)
        if members_context:
            prompt += GROUP_CONTEXT_INSTRUCTION.format(lines=members_context)
    hint = clean_hint(hint)
    return prompt + quoted_hint(hint) if hint else prompt


def build_request(model, prompt, data_url, effort=None, schema=SCHEMA, name="beschrijving"):
    """Responses API body: one image and the question, JSON as output.
    `effort` sets `reasoning.effort`; without it the model chooses (and
    reasons a lot: ~2000 billed output tokens)."""
    body = {
        "model": model,
        "input": [
            {
                "type": "message",
                "role": "user",
                # Without an image only the text (search terms from a description, wish Olaf).
                "content": [{"type": "input_text", "text": prompt}, *([{"type": "input_image", "image_url": data_url}] if data_url else [])],
            }
        ],
        "text": {"format": {"type": "json_schema", "name": name, "schema": schema, "strict": True}},
        "stream": False,
    }
    if effort:
        body["reasoning"] = {"effort": effort}
    return body


# The text of a Responses API answer: the same for SAM and Muse Spark (meta_sam.py).
output_text = extract_output_text


def schema_name(schema):
    """The name of an answer format in the request: a cut-out, a page, or search terms only."""
    fields = schema.get("properties", {})
    return "beschrijving" if "soort" in fields else "pagina" if "paginasoort" in fields or "zoektermen" in fields else "zoektermen"


# Search terms for 'depicts' from a description that is already there (wish Olaf 17-11-2026): only
# the text goes to the AI, no image, so it costs less than describing anew.
TERMS_FROM_TEXT = """Below is a description of a cut-out from an image on Wikimedia Commons, written earlier by an AI. Its subject: {subject}.

<<<
{text}
>>>

Answer in JSON with one field:
- wikidata_suggesties: short English search terms (at most {max_suggestions}) for Wikidata items of what the cut-out depicts, as far as this description names it: {terms_rule} One concept per term, singular, as a Wikidata label would be (e.g. "coat of arms", "Catherine of Alexandria", "flying boat", "propeller", "hat"). Search terms only, never Q-ids. Do not add things the description does not name."""
TERMS_INPUT_TOKENS = 700  # a description and the question, without an image (for the estimate)


def terms_schema(detail=DEFAULT_DETAIL):
    return {
        "type": "object",
        "properties": {"wikidata_suggesties": {"type": "array", "items": {"type": "string"}, "maxItems": OBJECT_TERM_LEVELS[detail][0]}},
        "required": ["wikidata_suggesties"],
        "additionalProperties": False,
    }


def clean_terms(terms, limit):
    """Search terms as the model gave them: one line each, no Q-ids, each once, at most `limit`."""
    cleaned = []
    for term in terms if isinstance(terms, list) else []:
        term = " ".join(str(term or "").split())
        if term and len(term) <= 80 and not QID.fullmatch(term.upper()) and term.lower() not in {t.lower() for t in cleaned}:
            cleaned.append(term)
    return cleaned[:limit]


def parse_answer(text, max_suggestions=MAX_SUGGESTIONS, kinds=None):
    """The JSON object in the answer (also inside a ```json block). Unknown
    fields are dropped; an unreadable answer becomes the description itself
    with low certainty. Suggestions that look like Q-ids are dropped."""
    data = json_object(text)
    if not isinstance(data, dict):
        result = {key: None for key in TEXT_FIELDS}
        result.update(
            {
                "soort": "anders",
                "beschrijving": " ".join((text or "").split())[:500] or "Geen antwoord.",
                "zekerheid": "laag",
                "wikidata_suggesties": [],
            }
        )
        return result
    result = {}
    for key in TEXT_FIELDS:
        value = data.get(key)
        # Capped: an answer can never be longer than a field reasonably is (MAX_FIELD).
        result[key] = " ".join(value.split())[:MAX_FIELD] if isinstance(value, str) and value.strip() else None
    if isinstance(kinds, dict):  # the values the model saw (prompt_kinds) -> the kinds as stored
        result["soort"] = kinds.get(result["soort"]) or ("anders" if "anders" in kinds.values() else next(iter(kinds.values()), "anders"))
    elif result["soort"] not in (kinds or KINDS):
        result["soort"] = "anders"
    if result["zekerheid"] not in ("hoog", "middel", "laag"):
        result["zekerheid"] = "laag"
    result["beschrijving"] = result["beschrijving"] or ""
    # The four lengths (an answer in the old format has only "beschrijving"); a caption is
    # never longer than Commons allows.
    lengths = {}
    for level in OBJECT_DESCRIPTION_LEVELS:
        nl, en = (" ".join(str(data.get(f"beschrijving_{level}{suffix}") or "").split())[:MAX_FIELD] for suffix in ("", "_en"))
        if level == "caption":
            nl, en = cap_caption(nl), cap_caption(en)
        if nl or en:
            lengths[level] = {"nl": nl, "en": en}
    if lengths:
        result["beschrijvingen"] = lengths
    result["wikidata_suggesties"] = clean_terms(data.get("wikidata_suggesties"), max_suggestions)
    return result


def usage_tokens(body):
    """(input, output, reasoning) tokens; reasoning is part of output. A count that is no
    whole number of at least 0 (a string, NaN, a negative) is None: the cost is then estimated."""
    usage = body.get("usage") if isinstance(body.get("usage"), dict) else {}
    details = usage.get("output_tokens_details") if isinstance(usage.get("output_tokens_details"), dict) else {}

    def count(value):
        return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None

    input_tokens, output_tokens = count(usage.get("input_tokens")), count(usage.get("output_tokens"))
    if output_tokens is None:
        input_tokens = None  # half a count gives half a price: estimate instead
    return input_tokens, output_tokens, count(details.get("reasoning_tokens"))


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class DummyVision:
    """Free stand-in for development (DETECTIE_MODUS=dummy): a fixed answer
    built from the object's label, so the whole flow can be tried."""

    betaald = False

    def describe(self, model, prompt, data_url, obj, effort=None, schema=SCHEMA):
        if set(schema.get("properties", {})) == {"wikidata_suggesties"}:  # search terms from a text
            most = schema["properties"]["wikidata_suggesties"].get("maxItems", MAX_SUGGESTIONS)
            terms = ["flying boat", "propeller", "traveller", "hat", "suitcase"][:most]
            return {"output_text": json.dumps({"wikidata_suggesties": terms}), "usage": {"input_tokens": 0, "output_tokens": 0}}
        if "zoektermen" in schema.get("properties", {}) or "paginasoort" in schema.get("properties", {}):
            lengths = {
                "kort": ("Voorbeeld (dummy).", "Example (dummy)."),
                "normaal": ("Voorbeeldoverzicht (dummy, geen echt model).", "Example overview (dummy, no real model)."),
                "caption": ("Voorbeeldbijschrift voor Commons (dummy, geen echt model): wat er op de afbeelding te zien is.", "Example caption for Commons (dummy, no real model): what the image shows."),
                "uitgebreid": (
                    "Een uitgebreide voorbeeldbeschrijving (dummy, geen echt model). Ze noemt wat er te zien is, de compositie en opvallende details. Zo kun je de schuif uitproberen.",
                    "An extensive example description (dummy, no real model). It names what is shown, the composition and notable details. So you can try the slider.",
                ),
            }
            answer = {
                "paginasoort": "voorbeeldafbeelding (dummy)",
                "paginasoort_en": "example image (dummy)",
                **{f"samenvatting_{level}": nl for level, (nl, _) in lengths.items()},
                **{f"samenvatting_{level}_en": en for level, (_, en) in lengths.items()},
                "tekst": "Voorbeeldtekst onder de afbeelding (dummy).",
                "zoektermen": [
                    {"en": "coat of arms", "nl": "wapen", "aantal": 2, "waar": "bovenaan"},
                    {"en": "portrait", "nl": "portret", "aantal": 1, "waar": "midden"},
                    {"en": "decorated initial", "nl": "initiaal", "aantal": 1, "waar": "linksboven"},
                ],
            }
            if "small details" in prompt:  # the slider at "details": more terms, to try it
                answer["zoektermen"] += [
                    {"en": en, "nl": nl, "aantal": 1, "waar": "verspreid"}
                    for en, nl in (("flower", "bloem"), ("bird", "vogel"), ("ornament", "ornament"), ("insect", "insect"), ("button", "knoop"))
                ]
            return {"output_text": json.dumps(answer), "usage": {"input_tokens": 0, "output_tokens": 0}}
        label = obj.get("label_en") or obj.get("label") or "object"
        dutch = obj.get("label_nl") or label
        answer = {
            "soort": {"logo": "logo", "coat of arms": "wapen", "portrait": "portret"}.get(label, "anders"),
            "onderwerp": f"voorbeeld van een {dutch}",
            "onderwerp_en": label[:1].upper() + label[1:],
            "bedrijf_of_naam": None,
            "tekst_in_beeld": None,
            "tekst_rond_beeld": None,
            "beschrijving_kort": f"Een {dutch} (dummy).",
            "beschrijving_kort_en": f"A {label} (dummy).",
            "beschrijving_normaal": f"Voorbeeldbeschrijving (dummy, geen echt model) van een {dutch}.",
            "beschrijving_normaal_en": f"Example description (dummy, not a real model) of a {label}.",
            "beschrijving_caption": f"Voorbeeldbijschrift voor Commons (dummy, geen echt model): een {dutch}, zoals te zien in deze uitsnede.",
            "beschrijving_caption_en": f"Example caption for Commons (dummy, no real model): a {label}, as seen in this cut-out.",
            "beschrijving_uitgebreid": f"Een uitgebreide voorbeeldbeschrijving (dummy, geen echt model) van een {dutch}. Ze noemt wat er te zien is, opvallende details, kleuren en stijl. Zo kun je de schuif uitproberen.",
            "beschrijving_uitgebreid_en": f"An extensive example description (dummy, no real model) of a {label}. It names what is shown, notable details, colours and style. So you can try the slider.",
            "zekerheid": "laag",
            "wikidata_suggesties": [label, "hat", "propeller"],
        }
        # With an instruction from the user, another answer, as a real model would give (so earlier
        # versions differ, also in the description, and can be tried).
        hint = re.findall(r"<<<(.*?)>>>", prompt, re.S)[-1:] if "Instruction from the user" in prompt else []
        if hint and hint[0].strip():
            for key in [k for k in answer if k.startswith("beschrijving_")]:
                answer[key] += f" ({hint[0].strip()})"
        return {"output_text": json.dumps(answer), "usage": {"input_tokens": 0, "output_tokens": 0}}


class MetaVision:
    """Muse Spark via the Meta Model API (Responses API)."""

    betaald = True

    def __init__(self, api_key, base_url="https://api.meta.ai/v1", timeout=90, session=None):
        self.client = MetaClient(api_key, base_url, timeout, session)

    @property
    def session(self):
        return self.client.session

    def describe(self, model, prompt, data_url, obj, effort=None, schema=SCHEMA):
        return self.client.post_json(
            "/responses",
            build_request(model, prompt, data_url, effort, schema, schema_name(schema)),
            model,
            "Geen MODEL_API_KEY ingesteld; een beschrijving is niet mogelijk.",
            no_key_code="no_api_key",
            # Never fall back to the more expensive model silently.
            busy=f"Te veel verzoeken aan '{model}'; probeer het zo opnieuw, of kies Standard.",
        )


def make_vision(config):
    if config["DETECTIE_MODUS"] == "live":
        return MetaVision(config["MODEL_API_KEY"], base_url=config["META_API_BASE"])
    return DummyVision()


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


def effort_of(config):
    """The configured reasoning effort (BEELDMODEL_REDENEREN), or None when it is not one of EFFORTS."""
    effort = config.get("BEELDMODEL_REDENEREN")
    return effort if effort in EFFORTS else None


def _apply_hand_edit(target, changes):
    """Write hand-edited fields (already stripped) into `target` (a description or a
    page overview), keeping what the AI said under "ai_origineel" while a field
    differs from it, and mark the version as edited ("bewerkt", "bewerkt_op")."""
    original = target.setdefault("ai_origineel", {})
    for field, value in changes.items():
        if field not in original:
            original[field] = target.get(field) or ""
        target[field] = value
        if value == original[field]:
            original.pop(field)
    if not original:
        target.pop("ai_origineel")
    target["bewerkt"] = bool(original)
    target["bewerkt_op"] = now_iso(ms=True)  # unique per version


class DescriptionService:
    """Describe objects of the detection service and store the result on the
    object (`beschrijving`), cached per file SHA-1, object box, model and
    prompt version."""

    def __init__(self, vision, objects, config, cache_dir):
        self.vision = vision
        self.objects = objects  # DetectionService: object store, Commons client, usage
        self.config = config
        self.cache_dir = Path(cache_dir) / "beschrijvingen"
        self._combos = None  # (time, {(hint, margin)}) — see _asked_combinations
        self.kinds = None  # soorten.KindStore: the own kinds (set by the app; without it the fixed list)

    def _kind_choices(self):
        return kind_choices(self.kinds.own() if self.kinds else ())

    def _prompt_kinds(self, file):
        """The kinds as the model sees them for this file (prompt_kinds), with its fixed kind."""
        fixed = self.kinds.fixed_for(file.get("mid")) if self.kinds and file.get("mid") else None
        return prompt_kinds(self.kinds.own() if self.kinds else (), fixed), fixed

    def _model(self, file, wanted):
        choice = choose_model(file, self.config)
        if wanted in (None, "", "auto"):
            return choice
        if wanted == "standaard":
            return {"model": self.config["BEELDMODEL"], "rechtenvrij": choice["rechtenvrij"], "reden": "Standard gekozen.", "reden_code": "standaard_gekozen", "labels": []}
        if wanted == "contributor":
            if choice["model"] != self.config["BEELDMODEL_RECHTENVRIJ"]:
                raise DetectionError(f"Contributor is voor dit bestand niet toegestaan. {choice['reden']}", status=409, code="contributor_not_allowed")
            return choice
        raise DetectionError("Geef model als 'auto', 'standaard' of 'contributor'.", status=400)

    def _effort(self):
        return effort_of(self.config)

    def plan(self, file, n, object_id, user=None):
        """What a description would cost, without calling anything."""
        obj = self.objects._find(file, n, object_id)
        choice = choose_model(file, self.config)
        paid = self.vision.betaald
        return {
            "beschrijving": obj.get("beschrijving"),
            "model": choice["model"],
            "reden": choice["reden"],
            "reden_code": choice["reden_code"],
            "labels": choice["labels"],
            "rechtenvrij": choice["rechtenvrij"],
            "betaald": paid,
            "redeneren": self._effort(),
            "kosten_schatting_usd": estimate(choice["model"], self._effort()) if paid else 0.0,
            "kosten_standaard_usd": estimate(self.config["BEELDMODEL"], self._effort()) if paid else 0.0,
            # What a question costs per reasoning effort you may choose (AI steering, wish Olaf 17-11-2026),
            # and what search terms from the description cost (text only, no image).
            "kosten_per_redeneren": {e: (estimate(choice["model"], e) if paid else 0.0) for e in CHOSEN_EFFORTS},
            "kosten_zoektermen_per_redeneren": {e: (estimate(choice["model"], e, TERMS_INPUT_TOKENS) if paid else 0.0) for e in CHOSEN_EFFORTS},
            "budget": self.objects.verbruik.status(user),
        }

    @staticmethod
    def _caption(obj):
        return ((obj.get("bijschrift") or {}).get("tekst") or "").strip()

    def _page_text(self, file, n):
        """The text the page overview read in and under the whole image ("" if none)."""
        overview = self.objects._load_store(file, n).get("inventaris") or {}
        return (overview.get("tekst") or "").strip()[:MAX_PAGE_TEXT]

    def _cache_path(self, file, n, obj, model, hint="", margin=MARGIN, page_text="", effort=None):
        # The caption, a hint and the margin are part of the question, so another
        # one is another (cached) answer. With the defaults the key is as before.
        effort = self._effort() if effort is None else effort
        key = f"{file['sha1']}|{n}|{obj['box']}|{self._caption(obj)}|{model}|{effort}|{PROMPT_VERSION}"
        if hint:
            key += f"|hint:{hint}"
        if margin != MARGIN:
            key += f"|marge:{margin}"
        if page_text:
            key += f"|paginatekst:{hashlib.sha1(page_text.encode()).hexdigest()}"
        return sharded(self.cache_dir, hashlib.sha1(key.encode()).hexdigest(), ".json")

    def _source_image(self, file, n):
        """The page image to crop from: the original when it can be used,
        otherwise the largest standard rendering."""
        client = self.objects.client
        if file.get("uitsnijden_mogelijk"):
            return client.original_image(file, n)
        return open_image(client.page_image(file, n, 3840))

    def model_preview(self, file, n, object_id, margin=None, max_side=None):
        """JPEG of what the model would see with this margin, the box outlined
        in red. `max_side` (up to MAX_PREVIEW_SIDE) gives a larger version, to
        read and check the text in the image. Free: nothing is sent to the model."""
        obj = self.objects._find(file, n, object_id)
        side = max(MAX_SIDE, min(int(max_side or MAX_SIDE), MAX_PREVIEW_SIDE))
        margin = clean_margin(margin)
        # Made once per box, margin and size, then from the cache (cleaned up with the cut-outs).
        key = hashlib.sha1(f"{file['sha1']}|{n}|{obj['box']}|{margin}|{side}|invoer".encode()).hexdigest()

        def make():
            page = self.objects.client.load_page(file, n)
            return model_input(self._source_image(file, n), page["breedte"], obj["box"], margin, side, outline=True)[0]

        return cached_bytes(sharded(self.cache_dir.parent / "uitsneden", key, ".jpg"), make)

    def _question(self, file, n, obj, hint, margin, group_focus, description_level, detail=None):
        """The parts of the question about an object: the prompt as it goes to the model,
        and what goes into the cache key. Checks the description level and the level of detail
        of the search terms (without one: what the last answer used)."""
        if detail is None:
            detail = (obj.get("beschrijving") or {}).get("detailniveau") or DEFAULT_DETAIL
        if detail not in OBJECT_TERM_LEVELS:
            raise DetectionError(f"Onbekend detailniveau '{detail}'; kies uit {', '.join(OBJECT_TERM_LEVELS)}.", status=400, code="invalid_body")
        if description_level is None:
            description_level = (obj.get("beschrijving") or {}).get("beschrijvingsniveau") or DEFAULT_DESCRIPTION_LEVEL
        if description_level not in OBJECT_DESCRIPTION_LEVELS:
            raise DetectionError(f"Onbekend beschrijvingsniveau '{description_level}'; kies uit {', '.join(OBJECT_DESCRIPTION_LEVELS)}.", status=400, code="invalid_body")
        # The text read in the whole image (page overview) goes along as context.
        page_text = self._page_text(file, n)
        # A group: the instruction to look at its members only, unless switched off ("Only these
        # objects"); with space around it, the surroundings may serve as context (7.4).
        group = group_members(obj) if group_focus else ""
        members_context = group_context(obj) if group else ""
        surroundings = bool(group) and margin > 0
        clue, clue_source = detection_clue(obj)
        (kind_values, kind_rule, kind_map), fixed_kind = self._prompt_kinds(file)
        standard = build_prompt(file, self._caption(obj), hint, page_text, group, members_context, surroundings, description_level, clue, detail, kind_rule)
        own = ((obj.get("prompt_eigen") or {}).get("tekst") or "").strip()
        prompt = (own + quoted_hint(hint) if hint else own) if own else standard
        return {
            "prompt": prompt,
            "standard": standard,
            "own": own,
            "clue": "" if own else clue,
            "clue_source": None if own else clue_source,
            "beschrijvingsniveau": description_level,
            "detailniveau": detail,
            "page_text": page_text,
            "group": group,
            "members_context": members_context,
            "surroundings": surroundings,
            "kind_values": kind_values,
            "kind_map": kind_map,
            "fixed_kind": fixed_kind,
        }

    def prompt_preview(self, file, n, object_id, hint=None, margin=None, group_focus=True, description_level=None, detail=None):
        """The prompt a question about this object would send, with these settings (the image
        goes along separately). Free: nothing is sent to the model."""
        obj = self.objects._find(file, n, object_id)
        question = self._question(file, n, obj, clean_hint(hint), clean_margin(margin), group_focus, description_level, detail)
        return {
            "prompt": question["prompt"],
            # The app's own prompt for these settings, and the one you wrote (null: none).
            "standaard_prompt": question["standard"],
            "eigen": bool(question["own"]),
            "eigen_prompt": obj.get("prompt_eigen"),
            "geschiedenis": obj.get("prompt_geschiedenis") or [],
            "beschrijvingsniveau": question["beschrijvingsniveau"],
            "detailniveau": question["detailniveau"],
            "marge": clean_margin(margin),
            "aanwijzing": clean_hint(hint) or None,
        }

    def _set_own_prompt(self, file, n, object_id, text, label=None):
        """Make `text` the prompt of your own (None or "": back to the app's prompt); the
        one before goes on top of the history, each text once, at most MAX_PROMPT_HISTORY."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            apply_own_prompt(obj, text, label=label)

    def save_prompt(self, file, n, object_id, text, label=None):
        """Your own prompt for this object, with an optional short description (free; nothing
        goes to the model)."""
        self.objects._find(file, n, object_id)
        if not isinstance(text, str) or not text.strip():
            raise DetectionError("Geef een 'prompt' (tekst); terug naar de prompt van de app gaat met DELETE.", status=400, code="invalid_body")
        self._set_own_prompt(file, n, object_id, text, label)

    def reset_prompt(self, file, n, object_id):
        """Back to the app's prompt; yours goes to the history (free)."""
        self.objects._find(file, n, object_id)
        self._set_own_prompt(file, n, object_id, None)

    def forget_prompt_version(self, file, n, object_id, version):
        """Remove an earlier prompt from the history; `version` is its "bewaard_op" (free)."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            forget_prompts(obj, version=version)

    def forget_all_prompt_versions(self, file, n, object_id):
        """Remove all earlier prompts of this object at once; undo with restore_prompt_versions (free)."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            return forget_prompts(obj)

    def restore_prompt_versions(self, file, n, object_id):
        """Bring back the earlier prompts of the last wipe (free)."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            restore_prompts(obj)

    def _booking(self, user, model, effort, input_tokens=None):
        """A paid call books its estimated cost while it runs (Verbruik.reservation):
        parallel requests cannot together pass the daily limit or budget."""
        if not self.vision.betaald:
            return nullcontext()
        return self.objects.verbruik.reservation(1, user=user, cost=estimate(model, effort, input_tokens))

    def _tokens_and_cost(self, body, model, effort, input_tokens=None):
        """The tokens of an answer and what it cost: by the tokens, or else the estimate (free: 0)."""
        tokens_in, tokens_out, tokens_reasoning = usage_tokens(body)
        if not self.vision.betaald:
            amount = 0.0
        elif tokens_in is not None:
            amount = cost(model, tokens_in, tokens_out)
        else:
            amount = estimate(model, effort, input_tokens)
        return {"invoer": tokens_in, "uitvoer": tokens_out, "waarvan_redeneren": tokens_reasoning}, amount

    def _chosen_effort(self, effort):
        """The reasoning effort chosen in AI steering (CHOSEN_EFFORTS), else the configured one."""
        if effort is None:
            return self._effort()
        if effort not in CHOSEN_EFFORTS:
            raise DetectionError(f"Onbekend redeneerniveau '{effort}'; kies uit {', '.join(CHOSEN_EFFORTS)}.", status=400, code="invalid_body")
        return effort

    def describe(self, file, n, object_id, model=None, again=False, user=None, hint=None, margin=None, group_focus=True, description_level=None, detail=None, effort=None):
        """Describe an object (paid in live mode) and store the answer on it.
        `hint` is an extra instruction from the user for this question;
        `margin` the share of the box shown around it (default MARGIN); `detail` how many
        search terms (OBJECT_TERM_LEVELS); `effort` the reasoning effort (CHOSEN_EFFORTS)."""
        obj = self.objects._find(file, n, object_id)
        choice = self._model(file, model)
        hint = clean_hint(hint)
        margin = clean_margin(margin)
        effort = self._chosen_effort(effort)
        # The length of the description (the slider): without one, what the last answer used.
        question = self._question(file, n, obj, hint, margin, group_focus, description_level, detail)
        description_level, detail = question["beschrijvingsniveau"], question["detailniveau"]
        page_text, group, members_context, surroundings = question["page_text"], question["group"], question["members_context"], question["surroundings"]
        # The members (and what they were described as) go into the cache key too: an answer
        # from before the group instruction, or from before a member was described, is not reused.
        key_hint = hint + (f"|groep: {group}" + ("|omgeving" if surroundings else "") if group else "") + (f"|context: {hashlib.sha1(members_context.encode()).hexdigest()[:12]}" if members_context else "")
        key_hint += "|lengtes"  # since 0.42.0 all four lengths in one answer, whichever is shown
        if detail != DEFAULT_DETAIL:  # how many search terms is part of the question
            key_hint += f"|detail={detail}"
        if question["clue"]:  # the clue (name, label or search term) is part of the question
            key_hint += f"|aanwijzing detectie: {hashlib.sha1(question['clue'].encode()).hexdigest()[:12]}"
        if question["fixed_kind"]:  # a kind fixed for the file is part of the question (18p, 18q)
            key_hint += f"|soort vast: {question['fixed_kind']}"
        if question["own"]:  # another prompt is another question
            key_hint += f"|eigen prompt: {hashlib.sha1(question['own'].encode()).hexdigest()[:12]}"
        path = self._cache_path(file, n, obj, choice["model"], key_hint, margin, page_text, effort)
        # A saved answer that went meanwhile, or is unreadable (kept aside), counts as none.
        description = read_json(path, None, valid=_is_dict) if self.objects.counts_for_file(file, path) and not again else None
        if description is not None:
            mark_used(path)
            description["uit_cache"] = True
            return self._store(file, n, object_id, show_object_length(description, description_level), user)

        with self._booking(user, choice["model"], effort):
            page = self.objects.client.load_page(file, n)
            data_url, size = crop_with_margin(self._source_image(file, n), page["breedte"], obj["box"], margin)
            prompt = question["prompt"]

            body = self.vision.describe(choice["model"], prompt, data_url, self.objects.public(file, n, obj), effort, object_schema(detail, question["kind_values"]))
            tokens, amount = self._tokens_and_cost(body, choice["model"], effort)
            answer = parse_answer(output_text(body), OBJECT_TERM_LEVELS[detail][0], question["kind_map"])
            description = {
                **answer,
                # Which length is shown: set by show_object_length below (all four are there).
                **({} if answer.get("beschrijvingen") else {"beschrijvingsniveau": description_level}),
                "model": choice["model"],
                "model_reden": choice["reden"],
                "model_reden_code": choice["reden_code"],
                "model_reden_labels": choice["labels"],
                "rechtenvrij": choice["rechtenvrij"],
                "redeneren": effort,
                "tokens": tokens,
                "kosten_usd": amount,
                "verstuurde_afmetingen": list(size),
                "promptversie": PROMPT_VERSION,
                "aanwijzing": hint or None,
                "detailniveau": detail,  # how many search terms were asked (AI steering)
                "prompt_eigen": bool(question["own"]),  # asked with a prompt of your own
                "detectie_aanwijzing": question["clue_source"],  # naam, commons, zoekterm or None
                "alleen_naar": group or None,  # a group: the AI was asked to look at its members only
                "marge": margin,
                "paginatekst": bool(page_text),
                "tijdstempel": now_iso(),
                "appversie": __version__,
            }
            if self.vision.betaald:
                self.objects.verbruik.register_ai(
                    "beschrijving", file, n, f"Wat staat hierop? ({choice['model']})", choice["model"], amount, user,
                    object=object_id, redeneren=effort, tokens=description["tokens"],
                )
        write_json(path, description)
        description["uit_cache"] = False
        return self._store(file, n, object_id, show_object_length(description, description_level), user)

    def terms_from_description(self, file, n, object_id, user=None, detail=None, effort=None, again=False):
        """Search terms for 'depicts' from the description that is there (its longest length),
        without the image (paid in live mode, cached; wish Olaf 17-11-2026). They replace the
        description's wikidata_suggesties; the texts and the version stay as they are."""
        obj = self.objects._find(file, n, object_id)
        description = obj.get("beschrijving")
        if not description:
            raise DetectionError("Dit object heeft nog geen beschrijving.", status=409, code="no_description")
        detail = detail or description.get("detailniveau") or DEFAULT_DETAIL
        if detail not in OBJECT_TERM_LEVELS:
            raise DetectionError(f"Onbekend detailniveau '{detail}'; kies uit {', '.join(OBJECT_TERM_LEVELS)}.", status=400, code="invalid_body")
        effort = self._chosen_effort(effort)
        longest = (description.get("beschrijvingen") or {}).get("uitgebreid") or {}
        text = " ".join(str(longest.get("en") or longest.get("nl") or description.get("beschrijving_en") or description.get("beschrijving") or "").split())
        if not text:
            raise DetectionError("Deze beschrijving heeft geen tekst om zoektermen uit te halen.", status=409, code="no_description")
        text = text.replace("<<<", "").replace(">>>", "")[:MAX_FIELD]
        most, rule = OBJECT_TERM_LEVELS[detail]
        subject = description.get("onderwerp_en") or description.get("onderwerp") or "unknown"
        prompt = TERMS_FROM_TEXT.format(subject=subject, text=text, max_suggestions=most, terms_rule=rule)
        choice = self._model(file, None)
        key = f"termen|{text}|{subject}|{choice['model']}|{effort}|{detail}|1"
        path = sharded(self.cache_dir, hashlib.sha1(key.encode()).hexdigest(), ".json")
        found = read_json(path, None, valid=_is_dict) if self.objects.counts_for_file(file, path) and not again else None
        from_cache = found is not None
        if from_cache:
            mark_used(path)
        else:
            with self._booking(user, choice["model"], effort, TERMS_INPUT_TOKENS):
                body = self.vision.describe(choice["model"], prompt, None, self.objects.public(file, n, obj), effort, terms_schema(detail))
                tokens, amount = self._tokens_and_cost(body, choice["model"], effort, TERMS_INPUT_TOKENS)
                data = json_object(output_text(body)) or {}
                if not isinstance(data, dict) or not isinstance(data.get("wikidata_suggesties"), list):
                    raise DetectionError("Het antwoord van de AI was niet te lezen; probeer het opnieuw.", status=502, code="unreadable_answer")
                found = {
                    "wikidata_suggesties": clean_terms(data["wikidata_suggesties"], most),
                    "model": choice["model"], "redeneren": effort, "detailniveau": detail, "tokens": tokens, "kosten_usd": amount,
                    "tijdstempel": now_iso(),
                }
                if self.vision.betaald:
                    self.objects.verbruik.register_ai(
                        "beschrijving", file, n, f"Zoektermen uit de beschrijving ({choice['model']})", choice["model"], amount, user,
                        object=object_id, redeneren=effort, tokens=tokens,
                    )
            write_json(path, found)
        with self.objects.editing(file, n, object_id) as (_store, obj):
            current = obj.get("beschrijving")
            if current:
                current["wikidata_suggesties"] = list(found["wikidata_suggesties"])
                current["zoektermen_uit_tekst"] = {k: found.get(k) for k in ("model", "redeneren", "detailniveau", "tijdstempel")}
        return {"object": self.objects.public(file, n, obj), "uit_cache": from_cache, "budget": self.objects.verbruik.status(user)}

    # -- History of descriptions ------------------------------------------------

    @staticmethod
    def _same(a, b):
        """Whether two descriptions are the same version (same answer, question, edit and texts)."""
        a, b = a or {}, b or {}
        keys = ("tijdstempel", "bewerkt_op", "aanwijzing", "marge", "paginatekst", *EDITABLE)
        if a.get("beschrijvingen") and b.get("beschrijvingen"):  # the lengths, whichever one is shown
            keys = (*(k for k in keys if k not in ("beschrijving", "beschrijving_en")), "beschrijvingen")
        return all(a.get(k) == b.get(k) for k in keys)

    @staticmethod
    def version(description):
        """The id of a version: when it was made, by the AI (tijdstempel) or by hand (bewerkt_op)."""
        return (description or {}).get("bewerkt_op") or (description or {}).get("tijdstempel") or ""

    def _keep_in_history(self, obj):
        """Put the current description on top of the object's history (not twice)."""
        current = obj.get("beschrijving")
        if not current:
            return
        versies.keep(obj, "beschrijving_geschiedenis", current, self._same, MAX_HISTORY)

    def _asked_combinations(self):
        """Every (hint, margin) asked so far, from the description cache. Read
        once a minute at most: the cache can hold thousands of answers."""
        now = time.monotonic()
        if self._combos is None or now - self._combos[0] > 60:
            combos = set()
            for path in self.cache_dir.glob("*/*.json"):
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if "beschrijving" in data:
                    combos.add((data.get("aanwijzing") or "", clean_margin(data.get("marge"))))
            self._combos = (now, combos)
        return set(self._combos[1])

    def _cached_variants(self, file, n, obj):
        """Answers for this object that are still in the cache: one per
        combination of model, hint and margin asked so far. So descriptions
        from before the history existed can be chosen again too."""
        combos = {("", MARGIN)} | self._asked_combinations()
        models = dict.fromkeys([self.config["BEELDMODEL"], self.config["BEELDMODEL_RECHTENVRIJ"]])
        page_texts = dict.fromkeys(["", self._page_text(file, n)])
        found = []
        for model in models:
            for (hint, margin), page_text in ((c, p) for c in combos for p in page_texts):
                path = self._cache_path(file, n, obj, model, hint, margin, page_text)
                if self.objects.counts_for_file(file, path):
                    try:
                        found.append(json.loads(path.read_text(encoding="utf-8")))
                    except (OSError, ValueError):
                        continue
        return found

    def history(self, file, n, object_id):
        """Earlier descriptions of an object, newest first: the kept history,
        plus answers still in the cache. Without the current one. Free."""
        obj = self.objects._find(file, n, object_id)
        current = obj.get("beschrijving")
        entries = list(obj.get("beschrijving_geschiedenis", []))
        for variant in self._cached_variants(file, n, obj):
            if not any(self._same(variant, e) or e.get("tijdstempel") == variant.get("tijdstempel") for e in entries):
                entries.append({k: v for k, v in variant.items() if k != "uit_cache"})
        entries = [e for e in entries if not (current and self._same(e, current))]
        # Versions the user deleted stay away, also when the answer is still in the cache.
        hidden = set(obj.get("beschrijving_verborgen", []))
        entries = [e for e in entries if self.version(e) not in hidden]
        # Every version, by the AI or by hand, with its own id ("versie"), newest first.
        entries = sorted(({**e, "versie": self.version(e)} for e in entries), key=lambda e: e["versie"], reverse=True)
        return _distinct_texts(entries, current)

    def forget_version(self, file, n, object_id, version):
        """Delete one earlier version from the history. An AI answer still in the
        cache is hidden for this object (the cache itself is shared and stays).
        The current description cannot be deleted this way. Free."""
        entry = next((e for e in self.history(file, n, object_id) if e["versie"] == version), None)
        if entry is None:
            raise DetectionError("Die eerdere versie bestaat niet (meer).", status=404, code="not_found")
        with self.objects.editing(file, n, object_id) as (_store, obj):
            versies.refuse_kept(entry, _ai_answer(obj.get("beschrijving")))
            # Kept once, so this delete can be undone too (versies.py; restore_wiped_versions).
            versies.forget(obj, "beschrijving_geschiedenis", lambda h: self.version(h) == version, "beschrijving_verborgen", [version])
        return self.history(file, n, object_id)

    def forget_all_versions(self, file, n, object_id):
        """Delete every earlier version changed by hand at once (wish Olaf 2-12-2026); the AI answers
        always stay (wish Olaf 6-12-2026), so you can always go back to them. What went is kept once,
        so the last wipe can be undone (restore_wiped_versions). The current description stays. Free."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            kept = _ai_answer(obj.get("beschrijving"))
            entries = [e for e in self.history(file, n, object_id) if not kept(e)]
            versies.forget(obj, "beschrijving_geschiedenis", None, "beschrijving_verborgen", [e["versie"] for e in entries], keep=kept)
        return {"geschiedenis": self.history(file, n, object_id), "gewist": len(entries)}

    def restore_wiped_versions(self, file, n, object_id):
        """Undo the last "delete all versions": the kept ones come back, the hidden AI answers
        show again. Free."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            current = obj.get("beschrijving")
            versies.restore(
                obj, "beschrijving_geschiedenis", same=self._same, is_current=lambda e: bool(current) and self._same(e, current),
                order=self.version, limit=MAX_HISTORY, hidden_key="beschrijving_verborgen",
            )
        return {"geschiedenis": self.history(file, n, object_id)}

    def restore(self, file, n, object_id, timestamp=None, edited=None, version=None):
        """Make an earlier version the current one again: by its `version` (see
        version()), or by its tijdstempel (`edited` picks the hand-edited or the
        AI version when both exist). The current one goes into the history. Free."""
        entries = self.history(file, n, object_id)
        if version:
            candidates = [e for e in entries if e["versie"] == version]
        else:
            candidates = [e for e in entries if e.get("tijdstempel") == timestamp]
            if edited is not None:
                candidates = [e for e in candidates if bool(e.get("bewerkt")) == bool(edited)] or candidates
        if not candidates:
            raise DetectionError("Die eerdere beschrijving bestaat niet (meer).", status=404, code="not_found")
        chosen = candidates[0]
        with self.objects.editing(file, n, object_id) as (_store, obj):
            shown = (obj.get("beschrijving") or {}).get("beschrijvingsniveau")
            self._keep_in_history(obj)
            chosen = copied({k: v for k, v in chosen.items() if k != "versie"})
            _keep_own_parts(chosen, obj.get("beschrijving"))
            versies.take(obj, "beschrijving_geschiedenis", lambda h: self._same(h, chosen))
            # With all four lengths the slider stays where it was.
            if shown in (chosen.get("beschrijvingen") or {}) and shown != chosen.get("beschrijvingsniveau"):
                show_description_length(chosen, shown, OBJECT_SHOWN)
            keep_texts(obj, obj.get("beschrijving"), chosen)
            obj["beschrijving"] = chosen
            prune_history(obj)
        return self.objects.public(file, n, obj)

    def _store(self, file, n, object_id, description, user=None):
        fixed = self.kinds.fixed_for(file.get("mid")) if self.kinds and file.get("mid") else None
        with self.objects.editing(file, n, object_id) as (_store, obj):
            new = {k: v for k, v in description.items() if k != "uit_cache"}
            if fixed:
                self._fix_kind(obj, new, fixed)
            if not self._same(obj.get("beschrijving"), new):
                self._keep_in_history(obj)
            keep_texts(obj, obj.get("beschrijving"), new)
            obj["beschrijving"] = new
            prune_history(obj)
        result = self.objects.public(file, n, obj)
        return {"object": result, "uit_cache": description["uit_cache"], "budget": self.objects.verbruik.status(user)}

    def edit(self, file, n, object_id, changes):
        """Change the texts of the stored description by hand. The first time
        a field changes, its AI text is kept in "ai_origineel", so the UI can
        go back to it. Free: never calls the model. "beschrijvingsniveau" shows another of
        the four lengths (the slider, no new version); a text edited then belongs to that length."""
        changes = dict(changes or {})
        level = changes.pop("beschrijvingsniveau", None)
        unknown = set(changes) - set(EDITABLE)
        if (not changes and level is None) or unknown or not all(isinstance(v, str) for v in changes.values()):
            raise DetectionError(f"Alleen deze velden zijn te bewerken: {', '.join(EDITABLE)}, en beschrijvingsniveau.", status=400, code="invalid_body")
        if level is not None and level not in OBJECT_DESCRIPTION_LEVELS:
            raise DetectionError(f"Onbekend beschrijvingsniveau '{level}'; kies uit {', '.join(OBJECT_DESCRIPTION_LEVELS)}.", status=400, code="invalid_body")
        # Not objects.editing(): a new length is written at once and stays, also when the edit after
        # it is refused (editing() writes nothing after an error).
        with self.objects.lock:
            store = self.objects._load_store(file, n)
            obj = self.objects._find_in(store, object_id)
            description = obj.get("beschrijving")
            if not description:
                raise DetectionError("Dit object heeft nog geen beschrijving.", status=409, code="no_description")
            if level is not None and level != description.get("beschrijvingsniveau"):
                if not (description.get("beschrijvingen") or {}).get(level):
                    raise DetectionError("Deze lengte is nog niet gemaakt: vraag de beschrijving opnieuw, dan komen alle vier de lengtes.", status=409, code="length_not_made")
                description = obj["beschrijving"] = copied(description)
                show_description_length(description, level, OBJECT_SHOWN)
                self.objects._write_store(file, n, store)
            if description.get("beschrijvingsniveau") == "caption" and any(len(changes.get(field, "").strip()) > CAPTION_MAX for _, field in OBJECT_SHOWN):
                raise DetectionError(f"Een Commons-caption is hooguit {CAPTION_MAX} tekens.", status=400, code="invalid_body")
            if all((description.get(field) or "") == value.strip() for field, value in changes.items()):
                return self.objects.public(file, n, obj)  # nothing changes: no new version
            # A hand edit of the description itself goes into the list of its language (wish Olaf
            # 9-12-2026); only a change of the name still makes a whole version (Eerdere beschrijvingen).
            own = {field for _, field in OBJECT_SHOWN} | set(OWN_PARTS)
            if any(field not in own and (description.get(field) or "") != value.strip() for field, value in changes.items()):
                self._keep_in_history(obj)
                obj["beschrijving_geschiedenis"][0] = copied(obj["beschrijving_geschiedenis"][0])
            before = description
            description = obj["beschrijving"] = copied(description)
            _apply_hand_edit(description, {field: value.strip() for field, value in changes.items()})
            keep_texts(obj, before, description)
            keep_language_texts(obj, before, description)
            sync_description_length(description, OBJECT_SHOWN)  # the edit belongs to the length shown
            prune_history(obj)  # after the sync: a change of the subject alone is no new version of the description
            self.objects._write_store(file, n, store)
        return self.objects.public(file, n, obj)

    @staticmethod
    def _fix_kind(obj, new, fixed):
        """The kind fixed for the file wins over the AI (wish Olaf 8-12-2026): the description gets it,
        and what the AI chose goes into the earlier kinds as the AI version, which always stays, so
        you can still see and use it."""
        chosen = new.get("soort")
        new["soort"] = fixed
        new["soort_door"] = "vast"
        if chosen and chosen != fixed:
            gone = {"soort": chosen, "door": "ai", "bewaard_op": now_iso(ms=True), "tijdstempel": new.get("tijdstempel")}
            versies.keep(obj, "soort_geschiedenis", gone, lambda a, b: a.get("soort") == b.get("soort"), MAX_KIND_HISTORY, current={"soort": fixed}, kept=current_ai(new))

    def set_kind(self, file, n, object_id, kind):
        """Choose the kind of a described cut-out yourself (wish Olaf 5-12-2026): a fixed kind or an
        own kind (its Q-id, soorten.py). The kind before goes on top of "soort_geschiedenis" (each
        kind once, the last MAX_KIND_HISTORY), to go back to; it is no new version of the description."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            # A kind of the list, or one this cut-out had before (Undo, also of a kind from an older list).
            earlier = [h.get("soort") for h in obj.get("soort_geschiedenis") or []]
            if not isinstance(kind, str) or kind not in (*self._kind_choices()[0], *earlier):
                raise DetectionError("Onbekende soort; kies uit de lijst van soorten.", status=400, code="unknown_kind")
            description = obj.get("beschrijving")
            if not description:
                raise DetectionError("Dit object heeft nog geen beschrijving.", status=409, code="no_description")
            previous = description.get("soort")
            if previous == kind:
                return self.objects.public(file, n, obj)
            gone = {"soort": previous, "door": description.get("soort_door") or "ai", "bewaard_op": now_iso(ms=True), "tijdstempel": description.get("tijdstempel")} if previous else None
            versies.keep(obj, "soort_geschiedenis", gone, lambda a, b: a.get("soort") == b.get("soort"), MAX_KIND_HISTORY, current={"soort": kind}, kept=current_ai(description))
            description = obj["beschrijving"] = copied(description)
            description["soort"] = kind
            description["soort_door"] = "gebruiker"
        return self.objects.public(file, n, obj)

    def forget_kind_versions(self, file, n, object_id, version=None):
        """Remove one earlier kind (its "bewaard_op") or, without `version`, all of them; kept once
        for Undo (versies.py). Returns the object and how many went."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            which = None if version is None else (lambda h: h.get("bewaard_op") == version)
            gone = versies.forget(obj, "soort_geschiedenis", which, missing="Deze eerdere soort bestaat niet (meer).", keep=current_ai(obj.get("beschrijving")))
        return self.objects.public(file, n, obj), gone

    def restore_kind_versions(self, file, n, object_id):
        """Undo the last delete of earlier kinds (one or all), after any made since."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            current = (obj.get("beschrijving") or {}).get("soort")
            versies.restore(
                obj, "soort_geschiedenis", same=lambda a, b: a.get("soort") == b.get("soort"), is_current=lambda e: e.get("soort") == current,
                order=lambda h: h.get("bewaard_op") or "", limit=MAX_KIND_HISTORY,
            )
        return self.objects.public(file, n, obj)

    def forget_text_versions(self, part, file, n, object_id, version=None):
        """Remove one earlier version of a text of OBJECT_TEXT_PARTS (its "bewaard_op") or, without
        `version`, all of them; kept once for Undo (versies.py). Returns the object and how many went."""
        key, fields = OBJECT_TEXT_PARTS[part]
        with self.objects.editing(file, n, object_id) as (_store, obj):
            which = None if version is None else (lambda h: h.get("bewaard_op") == version)
            gone = versies.forget(obj, key, which, missing="Deze eerdere versie bestaat niet (meer).", keep=current_ai(obj.get("beschrijving"), fields))
        return self.objects.public(file, n, obj), gone

    def restore_text_versions(self, part, file, n, object_id):
        """Undo the last delete of earlier versions of a text (one or all), after any made since."""
        key, _fields = OBJECT_TEXT_PARTS[part]
        same = _object_part_same(part)
        with self.objects.editing(file, n, object_id) as (_store, obj):
            current = _object_part_text(part, obj.get("beschrijving"))
            versies.restore(obj, key, same=same, is_current=lambda e: same(e, current), order=lambda h: h.get("bewaard_op") or "", limit=MAX_TEXT_HISTORY)
        return self.objects.public(file, n, obj)

    def remove(self, file, n, object_id):
        """Forget the stored description (the cached answer stays, so asking
        again with the same model is free)."""
        with self.objects.editing(file, n, object_id) as (_store, obj):
            self._keep_in_history(obj)  # removed, but it can be chosen again
            obj.pop("beschrijving", None)
        return self.objects.public(file, n, obj)

    # -- Page overview ("Wat staat op deze pagina?") ---------------------------

    def inventory_plan(self, file, n, user=None):
        """The stored overview of a page (or None) and what a new one would
        cost. Free: never calls the model."""
        store = self.objects._load_store(file, n)
        choice = choose_model(file, self.config)
        paid = self.vision.betaald
        return {
            "inventaris": store.get("inventaris"),
            "model": choice["model"],
            "reden": choice["reden"],
            "redeneren": self._effort(),
            "betaald": paid,
            "kosten_schatting_usd": estimate(choice["model"], self._effort(), ESTIMATE_PAGE_INPUT) if paid else 0.0,
            # What asking a part anew costs per reasoning effort you may choose (wish Olaf).
            "kosten_per_redeneren": {e: (estimate(choice["model"], e, ESTIMATE_PAGE_INPUT) if paid else 0.0) for e in CHOSEN_EFFORTS},
            "budget": self.objects.verbruik.status(user),
        }

    def _inventory_cache_path(self, file, n, model, part=None, detail=DEFAULT_DETAIL):
        key = f"pagina|{file['sha1']}|{n}|{model}|{self._effort()}|{INVENTORY_VERSION}" + (f"|{part}" if part else "")
        # Each detail level has its own answer; "normaal" keeps the key from before the slider.
        if detail != DEFAULT_DETAIL and part != "beschrijving":
            key += f"|detail={detail}"
        # Since 0.39.0 the description comes in all four lengths: an answer of its own.
        if part != "zoektermen":
            key += "|lengtes"
        return sharded(self.cache_dir, hashlib.sha1(key.encode()).hexdigest(), ".json")

    def inventory(self, file, n, model=None, again=False, user=None, part=None, detail=None, description_level=None, hint=None, effort=None):
        """Ask the model what is on the whole page (paid in live mode, cached)
        and keep the overview in the page's store ("inventaris"). With `part`
        ("beschrijving" or "zoektermen") only that part is asked anew, always a
        new answer; the other part of the stored overview stays as it is.
        `detail` (DETAIL_LEVELS) sets how many kinds of objects the search
        terms ask for; without it, the level of the stored overview.
        Asking a part anew may also take a `hint` (an extra instruction, added at the end of the
        prompt) and an `effort` (CHOSEN_EFFORTS; else the configured one), wish Olaf 13-11-2026."""
        hint = clean_hint(hint) if part is not None else ""
        if effort is not None and (part is None or effort not in CHOSEN_EFFORTS):
            raise DetectionError(f"Onbekend redeneerniveau '{effort}'; kies uit {', '.join(CHOSEN_EFFORTS)} (alleen bij één deel).", status=400, code="invalid_body")
        if part is not None and part not in INVENTORY_PARTS:
            raise DetectionError(f"Onbekend deel '{part}'; kies uit {', '.join(INVENTORY_PARTS)}.", status=404, code="not_found")
        if detail is None:
            detail = (self.objects._load_store(file, n).get("inventaris") or {}).get("detailniveau") or DEFAULT_DETAIL
        if detail not in DETAIL_LEVELS:
            raise DetectionError(f"Onbekend detailniveau '{detail}'; kies uit {', '.join(DETAIL_LEVELS)}.", status=400, code="invalid_body")
        if description_level is None:
            description_level = (self.objects._load_store(file, n).get("inventaris") or {}).get("beschrijvingsniveau") or PAGE_DEFAULT_DESCRIPTION_LEVEL
        if description_level not in DESCRIPTION_LEVELS:
            raise DetectionError(f"Onbekend beschrijvingsniveau '{description_level}'; kies uit {', '.join(DESCRIPTION_LEVELS)}.", status=400, code="invalid_body")
        choice = self._model(file, model)
        path = self._inventory_cache_path(file, n, choice["model"], part, detail)
        # Asking a part anew may go with a prompt of your own (wish Olaf 13-11-2026).
        own = self._own_page_prompt(file, n, part) if part in PAGE_PROMPT_KEYS else ""
        overview = read_json(path, None, valid=_is_dict) if self.objects.counts_for_file(file, path) and not again and part is None else None
        if overview is not None:
            mark_used(path)
            if (overview.get("beschrijvingen") or {}).get(description_level):
                show_description_length(overview, description_level)
            return self._store_inventory(file, n, overview, cached=True, user=user)

        effort = effort or self._effort()
        with self._booking(user, choice["model"], effort, ESTIMATE_PAGE_INPUT):
            image = open_image(self.objects.client.page_image(file, n, PAGE_WIDTH)).convert("RGB")
            if image.width > PAGE_WIDTH:
                image = image.resize((PAGE_WIDTH, round(image.height * PAGE_WIDTH / image.width)))
            data_url = "data:image/jpeg;base64," + base64.b64encode(encode(image, "JPEG", quality=85)).decode("ascii")
            prompt = own or self._inventory_prompt(file, n, part, detail)
            if hint:
                prompt += quoted_hint(hint)

            body = self.vision.describe(choice["model"], prompt, data_url, None, effort, schema=inventory_schema(part))
            tokens, amount = self._tokens_and_cost(body, choice["model"], effort, ESTIMATE_PAGE_INPUT)
            parsed = parse_inventory(output_text(body), DETAIL_LEVELS[detail][0])
            # An answer that is not JSON, or a description without any text, is no answer: the
            # call is booked (it was made), but nothing is stored or cached, so asking again
            # really asks again instead of bringing back the broken answer for free.
            unreadable = parsed.pop("onleesbaar", False) or (
                part != "zoektermen" and not parsed.get("beschrijvingen") and not parsed.get("samenvatting") and not parsed.get("samenvatting_en")
            )
            if part is not None:
                keys = (*INVENTORY_PARTS[part], *(("beschrijvingen",) if part == "beschrijving" else ()))
                parsed = {k: parsed[k] for k in keys}
            if part != "beschrijving":
                parsed["detailniveau"] = detail
            if part != "zoektermen":
                lengths = parsed.get("beschrijvingen") or {}
                if lengths:  # show the chosen length, or else the first one there is
                    level = description_level if description_level in lengths else next(iter(lengths))
                    show_description_length(parsed, level)  # nothing shown yet, so nothing to keep
                else:
                    parsed["beschrijvingsniveau"] = description_level
            overview = {
                **parsed,
                **({"prompt_eigen": True} if own else {}),  # asked with a prompt of your own
                **({"aanwijzing": hint} if hint else {}),
                "model": choice["model"],
                "model_reden": choice["reden"],
                "redeneren": effort,
                "tokens": tokens,
                "kosten_usd": amount,
                "verstuurde_afmetingen": list(image.size),
                "versie": INVENTORY_VERSION,
                "tijdstempel": now_iso(ms=True),
                "appversie": __version__,
            }
            if self.vision.betaald:
                self.objects.verbruik.register_ai(
                    "inventaris", file, n, f"Wat staat op deze pagina?{PART_LOG.get(part, '')} ({choice['model']})", choice["model"], amount, user,
                    deel=part, redeneren=effort, tokens=overview["tokens"],
                )
        if unreadable:
            raise DetectionError(
                "Het antwoord van de AI was onleesbaar of zonder beschrijving; er is niets bewaard. Probeer het opnieuw.",
                status=502,
                retry=True,
                code="unreadable_answer",
            )
        write_json(path, overview)
        if part is not None:
            return self._store_inventory_part(file, n, part, overview, user=user)
        return self._store_inventory(file, n, overview, cached=False, user=user)

    def _inventory_prompt(self, file, n, part=None, detail=DEFAULT_DETAIL):
        """The app's prompt for the overview, or for one part: the question, and what people
        already put on Commons (backlog 26)."""
        publication = f'"{file.get("naam")}"' + (f", page {n}" if file.get("paginas", 1) > 1 else "")
        prompt = inventory_instructions(publication, part, detail)
        known = commons_context(file)
        if known:
            prompt += COMMONS_CONTEXT_INSTRUCTION.format(context=known)
        return prompt

    # -- Your own prompt for asking the description or the search terms anew (wish Olaf 13-11-2026) --
    # Like "What is this?" for an object: you change the app's prompt, the next "anew" of that
    # part uses it, and your earlier prompts are kept. The answer format (the fields) stays the
    # app's, so the answer still fits. Kept in the page store, so "Start over" removes it.

    @staticmethod
    def _prompt_keys(part):
        if part not in PAGE_PROMPT_KEYS:
            raise DetectionError(f"Onbekend deel '{part}'; kies uit {', '.join(PAGE_PROMPT_KEYS)}.", status=404, code="not_found")
        return PAGE_PROMPT_KEYS[part]

    def _own_page_prompt(self, file, n, part="beschrijving"):
        own = self.objects._load_store(file, n).get(self._prompt_keys(part)[0]) or {}
        return (own.get("tekst") or "").strip()

    def page_prompt_preview(self, file, n, part="beschrijving", detail=None):
        """The prompt asking this part anew would send for the whole image (the image goes along
        separately), the app's own, yours and your earlier ones. For the search terms the app's
        prompt follows `detail` (else the level of the stored overview). Free."""
        key, history_key = self._prompt_keys(part)
        store = self.objects._load_store(file, n)
        if part == "zoektermen":
            detail = detail or (store.get("inventaris") or {}).get("detailniveau") or DEFAULT_DETAIL
            if detail not in DETAIL_LEVELS:
                raise DetectionError(f"Onbekend detailniveau '{detail}'; kies uit {', '.join(DETAIL_LEVELS)}.", status=400, code="invalid_body")
        standard = self._inventory_prompt(file, n, part, detail or DEFAULT_DETAIL)
        own = self._own_page_prompt(file, n, part)
        return {
            "deel": part,
            "prompt": own or standard,
            "standaard_prompt": standard,
            "eigen": bool(own),
            "eigen_prompt": store.get(key),
            "geschiedenis": store.get(history_key) or [],
            **({"detailniveau": detail} if part == "zoektermen" else {}),
        }

    def _set_page_prompt(self, file, n, part, text, label=None):
        key, history_key = self._prompt_keys(part)
        with self.objects.editing_store(file, n) as store:
            apply_own_prompt(store, text, key, history_key, label)
        return self.page_prompt_preview(file, n, part)

    def save_page_prompt(self, file, n, text, part="beschrijving", label=None):
        """Your own prompt for asking this part anew, with an optional short description (free)."""
        self._prompt_keys(part)
        if not isinstance(text, str) or not text.strip():
            raise DetectionError("Geef een 'prompt' (tekst); terug naar de prompt van de app gaat met DELETE.", status=400, code="invalid_body")
        return self._set_page_prompt(file, n, part, text, label)

    def reset_page_prompt(self, file, n, part="beschrijving"):
        """Back to the app's prompt; yours goes to the history (free)."""
        return self._set_page_prompt(file, n, part, None)

    def forget_page_prompt_version(self, file, n, version, part="beschrijving"):
        """Remove an earlier prompt from the history; `version` is its "bewaard_op" (free)."""
        _key, history_key = self._prompt_keys(part)
        with self.objects.editing_store(file, n) as store:
            forget_prompts(store, history_key, version)
        return self.page_prompt_preview(file, n, part)

    def forget_all_page_prompt_versions(self, file, n, part="beschrijving"):
        """Remove all earlier prompts for this part at once; undo with restore_page_prompt_versions (free)."""
        _key, history_key = self._prompt_keys(part)
        with self.objects.editing_store(file, n) as store:
            gone = forget_prompts(store, history_key)
        return {**self.page_prompt_preview(file, n, part), "gewist": gone}

    def restore_page_prompt_versions(self, file, n, part="beschrijving"):
        """Bring back the earlier prompts of the last wipe for this part (free)."""
        key, history_key = self._prompt_keys(part)
        with self.objects.editing_store(file, n) as store:
            restore_prompts(store, key, history_key)
        return self.page_prompt_preview(file, n, part)

    def forget_inventory(self, file, n, part=None):
        """Remove the page overview from the page, or one part of it: the
        description ("beschrijving": kind, summary and the text read in and under
        the image, which then no longer goes along as context for "Wat staat
        hierop?") or the search terms ("zoektermen"). Without parts left, the
        overview goes entirely. The cached answer stays, so asking "Wat staat op
        deze pagina?" again brings the first answer back for free. Objects found
        with its terms stay. Free."""
        if part is not None and part not in INVENTORY_PARTS:
            raise DetectionError(f"Onbekend deel '{part}'; kies uit {', '.join(INVENTORY_PARTS)}.", status=404, code="not_found")
        with self.objects.editing_store(file, n) as store:
            overview = store.get("inventaris")
            if not overview:
                return {"verwijderd": False, "inventaris": None}
            if part in (None, "beschrijving"):
                self._keep_page_description(store)
                self._keep_page_part(store, "tekst", {})
            if part is None:
                store.pop("inventaris")
            else:
                if part == "beschrijving":
                    for key in (*DESCRIPTION_META, "beschrijvingen"):
                        overview.pop(key, None)
                for key in INVENTORY_PARTS[part]:
                    overview[key] = [] if key == "zoektermen" else ""
                (overview.get("delen") or {}).pop(part, None)
                if not any(overview.get(key) for keys in INVENTORY_PARTS.values() for key in keys):
                    store.pop("inventaris")
        return {"verwijderd": True, "inventaris": store.get("inventaris")}

    def _store_inventory_part(self, file, n, part, answer, user=None):
        """Put one newly asked part into the stored overview; the other part
        stays. When and how each part was asked anew is under "delen"."""
        fields = {k: answer[k] for k in INVENTORY_PARTS[part]}
        if part == "beschrijving":
            fields["beschrijvingen"] = answer.get("beschrijvingen") or {}
        meta = {k: v for k, v in answer.items() if k not in fields}
        own_prompt = meta.pop("prompt_eigen", False)  # kept per part, under "delen"
        part_hint = meta.pop("aanwijzing", "")
        with self.objects.editing_store(file, n) as store:
            current = dict(store.get("inventaris") or {})
            if part == "beschrijving":
                self._keep_page_description(store)
                self._keep_page_part(store, "tekst", fields)
                for key in DESCRIPTION_META:  # a new AI description: no hand edits on top
                    current.pop(key, None)
            empty = {k: [] if k == "zoektermen" else "" for keys in INVENTORY_PARTS.values() for k in keys}
            overview = {**empty, **meta, **current, **fields}
            overview.pop("prompt_eigen", None)
            overview.pop("aanwijzing", None)
            overview["delen"] = {**(overview.get("delen") or {}), part: {**meta, **({"prompt_eigen": True} if own_prompt else {}), **({"aanwijzing": part_hint} if part_hint else {})}}
            if "detailniveau" in answer:  # the search terms asked anew at another level
                overview["detailniveau"] = answer["detailniveau"]
            if "beschrijvingsniveau" in answer:  # the description asked anew at another length
                overview["beschrijvingsniveau"] = answer["beschrijvingsniveau"]
            store["inventaris"] = overview
        return {"inventaris": overview, "uit_cache": False, "budget": self.objects.verbruik.status(user)}

    def _store_inventory(self, file, n, overview, cached, user=None):
        with self.objects.editing_store(file, n) as store:
            if page_description_version(store.get("inventaris")) != page_description_version(overview):
                self._keep_page_description(store)
            self._keep_page_part(store, "tekst", overview)
            store["inventaris"] = overview
        return {"inventaris": overview, "uit_cache": cached, "budget": self.objects.verbruik.status(user)}

    # -- The description of the whole image: by hand, and its earlier versions --

    def _keep_page_description(self, store):
        """Put the current description of the page overview into its history
        ("inventaris_geschiedenis", newest first, at most 30), once per version."""
        overview = store.get("inventaris") or {}
        if not any(overview.get(k) for k in PAGE_OWN):
            return
        snapshot = page_description_snapshot(overview)
        versies.keep(store, "inventaris_geschiedenis", snapshot, lambda a, b: a.get("versie") == b.get("versie"), 30)

    def _keep_page_part(self, store, part, after):
        """A text of the description of the whole image (PAGE_TEXT_PARTS: the text read in and under it,
        the Dutch or the English description) is replaced by `after` (a dict with its fields: a new AI
        answer, a hand edit, an earlier version, removed): the text before goes on top of its own list
        (wish Olaf 9-12-2026), once, never the current one, with who made it; the AI text always stays."""
        key, fields = PAGE_TEXT_PARTS[part]
        overview = store.get("inventaris") or {}
        before = page_part_text(part, overview)
        after = {**page_part_text(part, overview), **_text_of(after, fields)}
        same = _page_part_same(part)
        gone = None
        if any(before[f] for f in fields) and not same(before, after):
            edited = any(f in (overview.get("ai_origineel") or {}) for f in fields)
            gone = {**before, "door": "gebruiker" if edited else "ai", "bewaard_op": now_iso(ms=True), "tijdstempel": page_description_made(overview).get("tijdstempel")}
        versies.keep(store, key, gone, same, MAX_TEXT_HISTORY, current=after, kept=page_part_kept(part, overview))

    @staticmethod
    def _page_part(part):
        if part not in PAGE_TEXT_PARTS:
            raise DetectionError(f"Onbekend deel '{part}'; kies uit {', '.join(PAGE_TEXT_PARTS)}.", status=404, code="not_found")
        return PAGE_TEXT_PARTS[part][0]

    def page_part_history(self, file, n, part="tekst"):
        """Earlier versions of one text of the description of the whole image (PAGE_TEXT_PARTS), newest
        first, each with its "bewaard_op" and whether it always stays ("blijft": the text of the AI). Free."""
        key = self._page_part(part)
        store = self.objects._load_store(file, n)
        kept = page_part_kept(part, store.get("inventaris"))
        return [{**entry, "blijft": kept(entry)} for entry in store.get(key) or []]

    def page_part_histories(self, file, n):
        """The earlier versions of every text of the description, as "<part>_geschiedenis"."""
        return {f"{part}_geschiedenis": self.page_part_history(file, n, part) for part in PAGE_TEXT_PARTS}

    def forget_page_part_versions(self, file, n, part="tekst", version=None):
        """Remove one earlier version (its "bewaard_op") or, without `version`, all made by hand; kept once
        for Undo (versies.py). Returns the list and how many went."""
        key = self._page_part(part)
        with self.objects.editing_store(file, n) as store:
            which = None if version is None else (lambda h: h.get("bewaard_op") == version)
            gone = versies.forget(store, key, which, missing="Deze eerdere versie bestaat niet (meer).", keep=page_part_kept(part, store.get("inventaris")))
        return {f"{part}_geschiedenis": self.page_part_history(file, n, part), "gewist": gone}

    def restore_page_part_versions(self, file, n, part="tekst"):
        """Undo the last delete of earlier versions of this text (one or all), after any made since."""
        key = self._page_part(part)
        same = _page_part_same(part)
        with self.objects.editing_store(file, n) as store:
            current = page_part_text(part, store.get("inventaris"))
            versies.restore(store, key, same=same, is_current=lambda e: same(e, current), order=lambda h: h.get("bewaard_op") or "", limit=MAX_TEXT_HISTORY)
        return {f"{part}_geschiedenis": self.page_part_history(file, n, part)}

    def edit_inventory(self, file, n, changes):
        """Change the description of the overview by hand (kind, summary, text
        read). The first time a field changes, its AI text is kept in
        "ai_origineel"; the version before goes into the history. Free.
        "beschrijvingsniveau" shows another of the four lengths (the slider, free,
        no new version); a summary edited then belongs to that length."""
        changes = dict(changes or {})
        level = changes.pop("beschrijvingsniveau", None)
        unknown = set(changes) - set(PAGE_DESCRIPTION)
        if (not changes and level is None) or unknown or not all(isinstance(v, str) for v in changes.values()):
            raise DetectionError(f"Alleen deze velden zijn te bewerken: {', '.join(PAGE_DESCRIPTION)}, en beschrijvingsniveau.", status=400, code="invalid_body")
        if any(len(v) > MAX_FIELD for v in changes.values()):
            raise DetectionError(f"Een tekst is hooguit {MAX_FIELD} tekens.", status=400, code="invalid_body")
        if level is not None and level not in DESCRIPTION_LEVELS:
            raise DetectionError(f"Onbekend beschrijvingsniveau '{level}'; kies uit {', '.join(DESCRIPTION_LEVELS)}.", status=400, code="invalid_body")
        # Not objects.editing_store(): a new length is written at once and stays, also when the edit
        # after it is refused (editing_store() writes nothing after an error).
        with self.objects.lock:
            store = self.objects._load_store(file, n)
            overview = store.get("inventaris")
            if not overview:
                raise DetectionError("Deze pagina heeft nog geen AI-overzicht.", status=409, code="no_overview")
            if level is not None and level != overview.get("beschrijvingsniveau"):
                if not (overview.get("beschrijvingen") or {}).get(level):
                    raise DetectionError("Deze lengte is nog niet gemaakt: vraag de beschrijving opnieuw, dan komen alle vier de lengtes.", status=409, code="length_not_made")
                overview = store["inventaris"] = copied(overview)
                show_description_length(overview, level)
                self.objects._write_store(file, n, store)
            changes = {field: value.strip() for field, value in changes.items()}
            if overview.get("beschrijvingsniveau") == "caption" and any(len(changes.get(field, "")) > CAPTION_MAX for _, field in SHOWN):
                raise DetectionError(f"Een Commons-caption is hooguit {CAPTION_MAX} tekens.", status=400, code="invalid_body")
            if all((overview.get(field) or "") == value for field, value in changes.items()):
                return {"inventaris": overview}  # nothing changes: no new version
            text = changes.pop(PAGE_TEXT, None)
            if text is not None and text != (overview.get(PAGE_TEXT) or ""):
                # The text has versions of its own (wish Olaf 9-12-2026): no new version of the description.
                self._keep_page_part(store, "tekst", {PAGE_TEXT: text})
                overview = store["inventaris"] = copied(overview)
                original = overview.setdefault("ai_origineel", {})
                original.setdefault(PAGE_TEXT, overview.get(PAGE_TEXT) or "")
                overview[PAGE_TEXT] = text
                if original[PAGE_TEXT] == text:
                    original.pop(PAGE_TEXT)
                if not original:
                    overview.pop("ai_origineel")
                overview["bewerkt"] = bool(original)
            changes = {field: value for field, value in changes.items() if (overview.get(field) or "") != value}
            if changes:
                # Each language keeps its own versions (wish Olaf 9-12-2026): a hand edit makes no new
                # version of the whole description; that list keeps the whole answers.
                for lang in PAGE_LANGUAGES:
                    if any(f in changes for f in PAGE_TEXT_PARTS[lang][1]):
                        self._keep_page_part(store, lang, {**overview, **changes})
                overview = store["inventaris"] = copied(overview)
                _apply_hand_edit(overview, changes)
                sync_description_length(overview)
            self.objects._write_store(file, n, store)
        return {"inventaris": overview}

    def inventory_history(self, file, n):
        """Earlier descriptions of the image (by the AI or by hand), newest first,
        each with its "versie"; the current one is left out. Free."""
        store = self.objects._load_store(file, n)
        overview = store.get("inventaris") or {}
        # Only a description that is there counts as current (a removed one is all history).
        current = page_description_version(overview) if any(overview.get(k) for k in PAGE_OWN) else None
        entries = [h for h in store.get("inventaris_geschiedenis", []) if h.get("versie") != current]
        return sorted(entries, key=lambda h: h.get("versie") or "", reverse=True)

    def restore_inventory(self, file, n, version):
        """Make an earlier description of the image the current one again; the
        current one goes into the history. The search terms stay. Free."""
        with self.objects.editing_store(file, n) as store:
            chosen = next((h for h in store.get("inventaris_geschiedenis", []) if h.get("versie") == version), None)
            if chosen is None:
                raise DetectionError("Die eerdere beschrijving bestaat niet (meer).", status=404, code="not_found")
            self._keep_page_description(store)
            overview = copied(store.get("inventaris") or {"zoektermen": []})
            shown = overview.get("beschrijvingsniveau")
            # The text read in the image stays as it is: it has versions of its own (wish Olaf 9-12-2026).
            text_original = {k: v for k, v in (overview.get("ai_origineel") or {}).items() if k == PAGE_TEXT}
            for key in (*DESCRIPTION_META, "beschrijvingen"):
                overview.pop(key, None)
            overview.update({k: chosen.get(k) or "" for k in PAGE_OWN})
            overview.update({k: chosen[k] for k in DESCRIPTION_META if chosen.get(k)})
            original = {**{k: v for k, v in (overview.get("ai_origineel") or {}).items() if k != PAGE_TEXT}, **text_original}
            if original:
                overview["ai_origineel"] = original
                overview["bewerkt"] = True
            else:
                overview.pop("ai_origineel", None)
            overview["beschrijvingsniveau"] = chosen.get("beschrijvingsniveau") or DEFAULT_DESCRIPTION_LEVEL
            if chosen.get("beschrijvingen"):  # all four lengths come back; the slider stays where it was
                overview["beschrijvingen"] = copied(chosen["beschrijvingen"])
                if shown in overview["beschrijvingen"] and shown != overview["beschrijvingsniveau"]:
                    show_description_length(overview, shown)
            overview["delen"] = {**(overview.get("delen") or {}), "beschrijving": {"model": chosen.get("model"), "tijdstempel": chosen.get("tijdstempel")}}
            overview.setdefault("model", chosen.get("model"))
            overview.setdefault("tijdstempel", chosen.get("tijdstempel"))
            store["inventaris"] = overview
            versies.take(store, "inventaris_geschiedenis", lambda h: h.get("versie") == version)
        return {"inventaris": overview, "geschiedenis": self.inventory_history(file, n)}

    def forget_inventory_version(self, file, n, version):
        """Delete one earlier description of the image. Free."""
        with self.objects.editing_store(file, n) as store:
            versies.forget(store, "inventaris_geschiedenis", lambda h: h.get("versie") == version, missing="Die eerdere beschrijving bestaat niet (meer).")
        return {"geschiedenis": self.inventory_history(file, n)}

    def restore_inventory_versions(self, file, n):
        """Undo the last delete of an earlier description of the image (wish Olaf 2-12-2026). Free."""
        with self.objects.editing_store(file, n) as store:
            versies.restore(store, "inventaris_geschiedenis", same=lambda a, b: a.get("versie") == b.get("versie"), order=lambda h: h.get("versie") or "", limit=30)
        return {"geschiedenis": self.inventory_history(file, n)}
