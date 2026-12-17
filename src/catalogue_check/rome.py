"""Rome time (CET, or CEST in summer) for the dates and times shown to readers.

The data files keep UTC ISO 8601 timestamps; only what is displayed is
converted. The EU rule is applied directly, so no time-zone database is needed:
summer time (CEST, UTC+2) runs from 01:00 UTC on the last Sunday of March to
01:00 UTC on the last Sunday of October; the rest of the year is CET (UTC+1).
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta


def _last_sunday(year: int, month: int) -> date:
    d = date(year, month, 31)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def to_rome(value: str | datetime) -> tuple[datetime, str]:
    """The Rome wall-clock time of a UTC instant, with its label (CET or CEST)."""
    t = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if t.tzinfo is None:
        t = t.replace(tzinfo=UTC)
    t = t.astimezone(UTC)
    start = datetime.combine(_last_sunday(t.year, 3), datetime.min.time(), UTC) + timedelta(hours=1)
    end = datetime.combine(_last_sunday(t.year, 10), datetime.min.time(), UTC) + timedelta(hours=1)
    summer = start <= t < end
    label = "CEST" if summer else "CET"
    return (t + timedelta(hours=2 if summer else 1)).replace(tzinfo=None), label


def rome_time(value: str | datetime | None) -> str:
    """For example '17 December 2026, 17:27 CET'. Unreadable values come back unchanged."""
    if not value:
        return ""
    try:
        t, label = to_rome(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{t.day} {t:%B %Y, %H:%M} {label}"


def rome_date(value: str | datetime | None) -> str:
    """The Rome calendar date of a timestamp, as YYYY-MM-DD."""
    if not value:
        return ""
    try:
        return f"{to_rome(value)[0]:%Y-%m-%d}"
    except (TypeError, ValueError):
        return str(value)[:10]


def rome_now() -> datetime:
    """The current Rome wall-clock time (naive), for labels and file names."""
    return to_rome(datetime.now(UTC))[0]
