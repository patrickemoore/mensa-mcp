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
