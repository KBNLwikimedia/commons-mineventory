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


def test_keep_puts_the_previous_version_on_top_once():
    same = lambda a, b: a["t"] == b["t"]
    holder = {"h": [{"t": "b"}, {"t": "a"}, {"t": "c"}]}
    # The replaced version on top, its older copy gone, the one that becomes current not kept.
    assert versies.keep(holder, "h", {"t": "a"}, same, 3, current={"t": "c"}) == [{"t": "a"}, {"t": "b"}]
    # Replacing a version by itself keeps nothing new.
    assert versies.keep(holder, "h", {"t": "x"}, same, 3, current={"t": "x"}) == [{"t": "a"}, {"t": "b"}]
    # Without a previous version only duplicates of the current one go; the limit holds.
    assert versies.keep(holder, "h", None, same, 3, current={"t": "b"}) == [{"t": "a"}]
    holder = {"h": [{"t": str(i)} for i in range(5)]}
    assert len(versies.keep(holder, "h", {"t": "new"}, same, 3)) == 3


def test_take_removes_the_version_that_becomes_current():
    holder = {"h": [{"v": 1}, {"v": 2}, {"v": 1}]}
    assert versies.take(holder, "h", lambda e: e["v"] == 1) == [{"v": 1}, {"v": 1}]
    assert holder["h"] == [{"v": 2}]
    assert "h_gewist" not in holder
