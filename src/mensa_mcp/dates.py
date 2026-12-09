"""Dates as the tools take them, in Zurich time."""

from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

ZURICH = ZoneInfo("Europe/Zurich")
_WORDS = {"today": 0, "tomorrow": 1, "yesterday": -1}


def today() -> dt.date:
    """Today's date in Zurich."""
    return dt.datetime.now(ZURICH).date()


def parse_day(value: str | None) -> dt.date:
    """``value`` as a date: an ISO date, 'today', 'tomorrow', 'yesterday' or None for today."""
    text = (value or "today").strip().lower()
    if text in _WORDS:
        return today() + dt.timedelta(days=_WORDS[text])
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        msg = f"'{value}' is not a date; use YYYY-MM-DD, 'today' or 'tomorrow'"
        raise ValueError(msg) from None


def parse_time(value: str | None, day: dt.date) -> dt.time | None:
    """``value`` as a time: 'HH:MM' or 'now'. None means now if ``day`` is today, else no time."""
    text = (value or "").strip().lower().replace(".", ":")
    if text == "now" or (not text and day == today()):
        return dt.datetime.now(ZURICH).time().replace(second=0, microsecond=0)
    if not text:
        return None
    try:
        return dt.time.fromisoformat(text)
    except ValueError:
        msg = f"'{value}' is not a time; use HH:MM (Zurich time) or 'now'"
        raise ValueError(msg) from None
