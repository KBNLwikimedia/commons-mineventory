"""Clean text that comes in (wish Olaf 1-12-2026, backlog 18d).

Every text in a request body passes through here before the app uses it: invisible and
control characters and emoji go, short fields become one line, and a text longer than its
limit is refused. The browser already shows what you type as text (never as HTML) and
nothing goes into a database query, so this is about tidy, safe text and short hints for
the AI, not about escaping. The limits match the ones in frontend/limits.js.
"""

import re
import unicodedata

# The longest text per field; one line each. Any other text: LONG, lines allowed.
SHORT = {
    "naam": 100,  # the name of an object or group
    "zoekterm": 100,
    "woord": 100,  # "also found as"
    "term": 100,
    "label": 200,
    "q": 100,  # an own search on Wikidata
    "categorie": 255,  # a category on Commons (a page title: at most 255 bytes there)
    "bijschrift": 250,  # as a caption on Commons
    "hint": 300,  # a hint for the AI
    "aanwijzing": 300,
}
LONG = 20000  # descriptions, text read from a page, an own prompt (that one is cut at 12000 later)

# Emoji: the pictographs of the supplementary planes (with flags), the dingbats, the
# variation selectors and the keycap mark, and the emoji among the miscellaneous symbols.
# The signs of biology and astronomy there stay (☉ ☿ ♀ ♁ ♂ ♃ ♄ ♅ ♆ ♇), as do © ® ™ °.
_EMOJI_RANGES = (
    (0x1F000, 0x1FAFF), (0x2700, 0x27BF), (0xFE00, 0xFE0F), (0x20E3, 0x20E3), (0x2B50, 0x2B50), (0x2B55, 0x2B55),
    (0x231A, 0x231B), (0x23E9, 0x23F3), (0x23F8, 0x23FA), (0x2600, 0x2608), (0x260A, 0x263E), (0x2648, 0x26FF),
)
_EMOJI = re.compile("[" + "".join(f"{re.escape(chr(a))}-{re.escape(chr(b))}" for a, b in _EMOJI_RANGES) + "]")


class TooLong(ValueError):
    """A text longer than its limit."""

    def __init__(self, key, limit):
        super().__init__(f"'{key}' is te lang: hooguit {limit} tekens.")
        self.key = key
        self.limit = limit


def clean(text, one_line=False):
    """The text without control, invisible or emoji characters; one line when `one_line`."""
    text = unicodedata.normalize("NFC", str(text)).replace("\r\n", "\n").replace("\r", "\n")
    text = _EMOJI.sub("", text)
    kept = []
    for char in text:
        if char in "\n\t":
            kept.append(" " if one_line else char)
        elif unicodedata.category(char) in ("Cc", "Cf", "Co", "Cs"):
            continue  # control, invisible (zero-width, text direction), private and broken characters
        else:
            kept.append(char)
    text = "".join(kept)
    return " ".join(text.split()) if one_line else text.strip()


def clean_value(value, key=None):
    """`value` with every text in it cleaned (also inside lists and objects); TooLong when a
    text is longer than the limit of its field."""
    if isinstance(value, str):
        limit = SHORT.get(key, LONG)
        text = clean(value, one_line=key in SHORT)
        if len(text) > limit:
            raise TooLong(key or "tekst", limit)
        return text
    if isinstance(value, dict):
        # {"bijschrift": {"tekst": …}}: the text counts as the field it belongs to.
        return {k: clean_value(v, key if k == "tekst" and key in SHORT else k) for k, v in value.items()}
    if isinstance(value, list):
        return [clean_value(v, key) for v in value]
    return value
