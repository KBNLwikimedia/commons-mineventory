"""The one place for earlier versions (cutter/versies.py, wish Olaf 2-12-2026)."""

import pytest

from cutter import versies
from cutter.detectie.basis import DetectionError

same = lambda a, b: a["t"] == b["t"]


def test_forget_one_and_all_and_restore():
    holder = {"h": [{"t": "c", "v": 3}, {"t": "b", "v": 2}, {"t": "a", "v": 1}]}
    assert versies.forget(holder, "h", lambda e: e["v"] == 2) == 1
    assert [e["t"] for e in holder["h"]] == ["c", "a"]
    versies.restore(holder, "h", same, order=lambda e: e["v"])
    assert [e["t"] for e in holder["h"]] == ["c", "b", "a"]
    assert versies.forget(holder, "h") == 3 and holder["h"] == []
    versies.restore(holder, "h", same, is_current=lambda e: e["t"] == "c", order=lambda e: e["v"])
    assert [e["t"] for e in holder["h"]] == ["b", "a"]  # the current version does not come back as an earlier one
    with pytest.raises(DetectionError):
        versies.restore(holder, "h", same)  # nothing left to bring back
    with pytest.raises(DetectionError):
        versies.forget(holder, "h", lambda e: e["v"] == 99)


def test_hidden_versions_come_back_too():
    holder = {"h": [], "verborgen": []}
    versies.forget(holder, "h", lambda e: False, "verborgen", ["x"])
    assert holder["verborgen"] == ["x"]
    versies.restore(holder, "h", same, hidden_key="verborgen")
    assert holder["verborgen"] == []
