"""Kinds of image: the fixed list (beschrijving.KIND_INFO) and the kinds users added themselves,
as Wikidata items (wish Olaf 5-12-2026, backlog 18k). The own kinds hold for the whole app and live
in one JSON file (<UITVOER_DIR>/soorten.json); in phase 2 they move to the database of the admin
panel. An own kind is stored as its Q-id, which is also the value of "soort" in a description.
Removing one can be undone (versies.py), like every other removal in the app.
"""

import threading
from pathlib import Path

from . import versies
from .beschrijving import KIND_INFO
from .ids import QID, require_qid
from .opslag import read_json, write_json
from .detectie.basis import DetectionError
from .tijd import now_iso

# With many more kinds the AI chooses less reliably and every question gets longer (backlog 18k).
MAX_OWN = 25
MAX_LABEL = 120
FIXED_ITEMS = {q: kind for kind, (q, _) in KIND_INFO.items() if q}


class KindStore:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()

    def _read(self):
        # The shared store helpers (opslag.py): an unreadable file is kept aside, not lost.
        data = read_json(self.path, default={}, valid=lambda d: isinstance(d, dict))
        data.setdefault("eigen", [])
        return data

    def _write(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        write_json(self.path, data, indent=1)

    def own(self):
        """The own kinds, newest first: [{"soort": Q, "q": Q, "nl", "en", "toegevoegd_op"}]."""
        return [k for k in self._read()["eigen"] if isinstance(k, dict) and QID.fullmatch(str(k.get("q") or ""))]

    def keys(self):
        """Every value "soort" may have: the fixed kinds, then the own ones."""
        return [*KIND_INFO, *(k["q"] for k in self.own())]

    def listing(self):
        """The fixed kinds with their Wikidata item, and the own kinds (for the API and the app)."""
        return {
            "vast": [{"soort": kind, "q": q} for kind, (q, _) in KIND_INFO.items()],
            "eigen": self.own(),
            "max_eigen": MAX_OWN,
        }

    def add(self, q, nl="", en=""):
        """Add a Wikidata item as an own kind. 400 for a wrong Q-id or no name; 409 when it is
        already a kind (fixed or own); 400 when there are MAX_OWN own kinds already."""
        require_qid(q)
        names = {lang: " ".join(str(value or "").split())[:MAX_LABEL] for lang, value in (("nl", nl), ("en", en))}
        if not any(names.values()):
            raise DetectionError("Geef een naam voor de soort (nl of en).", status=400, code="invalid_body")
        if q in FIXED_ITEMS:
            raise DetectionError(f"Deze soort staat al in de vaste lijst ({FIXED_ITEMS[q]}).", status=409, code="kind_exists")
        with self.lock:
            data = self._read()
            if any(k.get("q") == q for k in data["eigen"]):
                raise DetectionError("Deze soort is al toegevoegd.", status=409, code="kind_exists")
            if len(data["eigen"]) >= MAX_OWN:
                raise DetectionError(f"Er zijn al {MAX_OWN} eigen soorten; verwijder er eerst een.", status=400, code="too_many_kinds")
            data["eigen"].insert(0, {"soort": q, "q": q, **names, "toegevoegd_op": now_iso(ms=True)})
            self._write(data)
        return self.listing()

    def remove(self, q):
        """Remove an own kind; kept once for Undo (restore). Descriptions that have it keep it."""
        with self.lock:
            data = self._read()
            versies.forget(data, "eigen", lambda k: k.get("q") == q, missing="Deze eigen soort bestaat niet (meer).")
            self._write(data)
        return self.listing()

    def restore(self):
        """Undo the last removal."""
        with self.lock:
            data = self._read()
            versies.restore(data, "eigen", same=lambda a, b: a.get("q") == b.get("q"), order=lambda k: k.get("toegevoegd_op") or "", limit=MAX_OWN)
            self._write(data)
        return self.listing()
