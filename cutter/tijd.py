"""Timestamps: one function for every time the app stores (wish Olaf 6-12-2026: no copies).
Always UTC in ISO 8601; with milliseconds where a time must tell versions apart (bewaard_op,
bewerkt_op), in seconds elsewhere. Each field keeps the precision it had."""

from datetime import datetime, timezone


def now_iso(ms=False):
    """Now, UTC, ISO 8601: "2026-12-06T12:34:56+00:00", or with ms ".789" before the zone."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds" if ms else "seconds")
