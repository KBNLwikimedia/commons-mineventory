"""Earlier versions of something the user keeps: one place for every history in the app (wish Olaf
2-12-2026). Descriptions of a cut-out and of the whole image, prompts of your own, AI-completed
versions and captions all keep a list of earlier versions on their holder (an object or a page
store), newest first. These helpers keep a version that is replaced (keep), remove one or all of
them and bring the last removal back (Undo), with the same rules and messages everywhere (wish Olaf
6-12-2026: one module, no separate code per history).

A history is a list of dicts under `history_key`; what was removed last is kept once under
"<history_key>_gewist" (and, for histories that also hide answers still in a cache, the ids hidden by
it under "<history_key>_verborgen_gewist").
"""

from .detectie.basis import DetectionError


def _wiped(history_key):
    return f"{history_key}_gewist"


def _unhidden(history_key):
    return f"{history_key}_verborgen_gewist"


def keep(holder, history_key, previous, same, limit, current=None, kept=None):
    """Keep `previous`, the version that is being replaced, on top of the history: newest first,
    each version once (`same(a, b)`), never the version that becomes current (`current`), at most
    `limit`. Without a `previous` (or when it is the same as `current`) only the duplicates go.
    `kept(entry)`: versions that always stay (the text of the AI): past `limit` the oldest of the
    others go first. Returns the new history."""
    def dup(entry, other):
        return other is not None and same(entry, other)

    if previous and dup(previous, current):
        previous = None
    history = [h for h in holder.get(history_key) or [] if not dup(h, current) and not (previous and dup(h, previous))]
    if previous:
        history.insert(0, previous)
    while len(history) > limit:
        others = [i for i, h in enumerate(history) if not (kept and kept(h))]
        if not others:
            break
        del history[others[-1]]
    holder[history_key] = history
    return holder[history_key]


def take(holder, history_key, which):
    """An earlier version becomes current again: it leaves the history (every entry for which
    `which(entry)` is true). Not kept for Undo: it is the current version now. Returns what went."""
    history = list(holder.get(history_key) or [])
    taken = [h for h in history if which(h)]
    holder[history_key] = [h for h in history if not which(h)]
    return taken


KEPT = "Een tekst van de AI blijft altijd bewaard, zodat je er altijd naar terug kunt; die kun je niet verwijderen."


def refuse_kept(entry, keep):
    """409 when `entry` is one that always stays (`keep(entry)`; the text of the AI, wish Olaf 6-12-2026)."""
    if keep and entry is not None and keep(entry):
        raise DetectionError(KEPT, status=409, code="ai_version_kept")


def forget(holder, history_key, which=None, hidden_key=None, hide=(), missing="Deze eerdere versie bestaat niet (meer).", keep=None):
    """Remove the versions for which `which(entry)` is true, or all of them when `which` is None.
    They are kept once for Undo (restore). `hidden_key` and `hide`: ids to add to a list of hidden
    versions as well (answers still in a cache), undone together. One version that is not there
    (nor among `hide`): 404 with `missing`. `keep(entry)`: versions that always stay (the text of the
    AI): deleting one gives 409, deleting all leaves them. Returns how many went."""
    history = list(holder.get(history_key) or [])
    if which is not None:
        for entry in history:
            if which(entry):
                refuse_kept(entry, keep)
    gone = [h for h in history if (which is None or which(h)) and not (keep and keep(h))]
    if which is not None and not gone and not hide:
        raise DetectionError(missing, status=404, code="not_found")
    holder[history_key] = [h for h in history if h not in gone]
    holder[_wiped(history_key)] = gone
    if hidden_key:
        hidden = holder.setdefault(hidden_key, [])
        added = [v for v in hide if v not in hidden]
        hidden.extend(added)
        del hidden[:-500]  # the most recent 500 are plenty
        holder[_unhidden(history_key)] = added
    return max(len(gone), len(hide) if which is not None else 0)


def restore(holder, history_key, same, is_current=lambda entry: False, order=None, limit=30, hidden_key=None):
    """Undo the last `forget`: the removed versions come back, after any made since (each once, not
    the current version); `order(entry)` sorts the list again, newest first. 404 when there is
    nothing to bring back."""
    wiped = holder.pop(_wiped(history_key), None)
    unhide = holder.pop(_unhidden(history_key), None) if hidden_key else None
    if not wiped and not unhide:
        raise DetectionError("Er is niets om terug te zetten.", status=404, code="not_found")
    history = list(holder.get(history_key) or [])
    for entry in wiped or []:
        if not is_current(entry) and not any(same(h, entry) for h in history):
            history.append(entry)
    if order:
        history.sort(key=order, reverse=True)
    holder[history_key] = history[:limit]
    if unhide:
        gone = set(unhide)
        holder[hidden_key] = [v for v in holder.get(hidden_key) or [] if v not in gone]
