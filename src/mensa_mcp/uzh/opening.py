"""A UZH canteen's hours on a day, from its zfv.ch page and the UZH semester dates."""

from __future__ import annotations

import datetime as dt

from mensa_mcp.holidays import holiday
from mensa_mcp.hours import Hours, day
from mensa_mcp.uzh import schedule, zfv

# UZH lecture periods (uzh.ch/en/explore/info/dates.html, checked Dec 2026). zfv.ch calls them
# "Hauptsemester"; the weeks between are "Zwischensemester". Extend this when UZH publishes more.
TERMS = (
    (dt.date(2026, 9, 14), dt.date(2026, 12, 19)),
    (dt.date(2027, 2, 22), dt.date(2027, 6, 4)),
    (dt.date(2027, 9, 20), dt.date(2027, 12, 23)),
    (dt.date(2028, 2, 21), dt.date(2028, 6, 2)),
    (dt.date(2028, 9, 18), dt.date(2028, 12, 22)),
)


def phase(date: dt.date) -> schedule.Phase | None:
    """'term' or 'break' on ``date``; None outside the known semester dates."""
    if not TERMS[0][0] <= date <= TERMS[-1][1]:
        return None
    return "term" if any(start <= date <= end for start, end in TERMS) else "break"


def hours(mensa_id: str, date: dt.date, page: str, url: str) -> Hours:
    """The hours of ``mensa_id`` on ``date`` according to its zfv.ch ``page``."""
    lines = zfv.lines(page)
    found = schedule.parse(lines)
    dated = [r for r in found if r.dates and r.dates[0] <= date <= r.dates[1]]
    if closure := next((r.text for r in dated if r.closed), None) or _holiday(date):
        return _with(day(mensa_id, date, [], url), closure)
    if not dated:
        now = phase(date)
        dated = [r for r in found if not r.dates and r.phase in ("any", now)]
        if not dated:
            note = f"zfv.ch gives no hours that apply on this date:\n{zfv.text(lines)}"
            unknown = Hours(mensa_id=mensa_id, date=date, status="unknown", source=url)
            return _with(unknown, note)
    periods = [p for r in dated if date.isoweekday() in r.days for p in r.periods]
    return _with(day(mensa_id, date, periods, url), "\n".join(r.text for r in dated if r.dates))


def _with(found: Hours, note: str) -> Hours:
    return found.model_copy(update={"note": note or None})


def _holiday(date: dt.date) -> str | None:
    name = holiday(date)
    return f"Public holiday: {name}" if name else None
