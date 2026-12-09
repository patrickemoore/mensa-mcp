"""Public holidays in the canton of Zurich, when UZH and its canteens are closed."""

from __future__ import annotations

import datetime as dt

FIXED = {
    (1, 1): "New Year's Day", (1, 2): "Berchtoldstag", (5, 1): "Labour Day",
    (8, 1): "Swiss National Day", (12, 25): "Christmas Day", (12, 26): "St Stephen's Day",
}  # fmt: skip
AFTER_EASTER = {-2: "Good Friday", 1: "Easter Monday", 39: "Ascension Day", 50: "Whit Monday"}


def easter(year: int) -> dt.date:
    """Easter Sunday of ``year`` (Gregorian, anonymous algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    month, day = divmod(h + m - 7 * ((a + 11 * h + 22 * m) // 451) + 114, 31)
    return dt.date(year, month, day + 1)


def holiday(date: dt.date) -> str | None:
    """The name of the public holiday on ``date``, if it is one."""
    if name := FIXED.get((date.month, date.day)):
        return name
    return AFTER_EASTER.get((date - easter(date.year)).days)
