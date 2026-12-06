"""Ids of Wikidata and Commons: one pattern and one check each (wish Olaf 6-12-2026: no copies).
A Q-id names a Wikidata item (Q144), an M-id a file on Commons (its page id with an M, M28830642)."""

import re

from .detectie.basis import DetectionError

# Use with fullmatch.
QID = re.compile(r"Q[1-9]\d*")
MID = re.compile(r"[Mm]([1-9]\d{0,11})")


def require_qid(q):
    """The Q-id itself, or a 400 (code "bad_qid") for anything else."""
    if not isinstance(q, str) or not QID.fullmatch(q):
        raise DetectionError("Geef het Q-id van een Wikidata-item, bijvoorbeeld Q144.", status=400, code="bad_qid")
    return q


def require_mid(mid):
    """The page id (an int) of an M-id ("M28830642", also "m…"), or a 400 (code "bad_mid")."""
    match = MID.fullmatch(mid or "") if isinstance(mid, str) or mid is None else None
    if not match:
        raise DetectionError(f"'{mid}' is geen M-id (bijv. M28830642).", status=400, code="bad_mid")
    return int(match.group(1))
