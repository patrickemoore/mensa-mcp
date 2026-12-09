"""Turn one line of zfv.ch opening hours into its parts: dates, weekdays, times, label."""

from __future__ import annotations

import datetime as dt
import itertools
import re
from typing import NamedTuple

from mensa_mcp.hours import Period, hhmm

DATES = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})?\s*[-\u2013]\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")
TIMES = re.compile(
    r"(\d{1,2})[.:](\d{1,2})\s*(?:uhr\s*)?(?:-|\u2013|bis)\s*(\d{1,2})[.:](\d{2})", re.IGNORECASE
)
NAMES = ("montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag")
SHORT = ("mo", "di", "mi", "do", "fr", "sa", "so")
DAYS = re.compile(
    rf"\b(?i:{'|'.join(NAMES)})\b|\b(?:{'|'.join(s.title() + '|' + s.upper() for s in SHORT)})\b"
)
FILLER = re.compile(r"[\s,:]*\b(?:von|jeweils|ab)?[\s,:]*$", re.IGNORECASE)
WORKDAYS = frozenset(range(1, 6))


class Parts(NamedTuple):
    """What one line says."""

    dates: tuple[dt.date, dt.date] | None
    days: frozenset[int] | None
    periods: list[Period]
    closed: bool


def parse(line: str, label: str) -> Parts:
    """The parts of ``line``; periods take the line's own label, or ``label``."""
    dates = DATES.search(line)
    rest = DATES.sub(" ", line)
    first = min((m.start() for m in (DAYS.search(rest), TIMES.search(rest)) if m), default=0)
    own = FILLER.sub("", rest[:first]).strip(" ,:")
    periods = [
        Period(opens=hhmm(a, b), closes=hhmm(c, d), label=own or label)
        for a, b, c, d in TIMES.findall(rest)
    ]  # fmt: skip
    return Parts(_dates(dates), weekdays(rest), periods, "geschlossen" in line.lower())


def weekdays(text: str) -> frozenset[int] | None:
    """ISO weekdays named in ``text`` ('Montag bis Freitag', 'MO-FR', 'Montag und Dienstag')."""
    found = list(DAYS.finditer(text))
    if not found:
        return None
    days = {_number(m) for m in found}
    for left, right in itertools.pairwise(found):
        between = text[left.end() : right.start()].lower()
        if "bis" in between or "-" in between or "\u2013" in between:
            days |= set(range(_number(left), _number(right) + 1))
    return frozenset(days)


def _number(match: re.Match[str]) -> int:
    word = match.group(0).lower()
    return (NAMES.index(word) if word in NAMES else SHORT.index(word)) + 1


def _dates(match: re.Match[str] | None) -> tuple[dt.date, dt.date] | None:
    if not match:
        return None
    d1, m1, y1, d2, m2, y2 = match.groups()
    end = dt.date(int(y2), int(m2), int(d2))
    year = int(y1) if y1 else end.year - (int(m1) > end.month)
    return dt.date(year, int(m1), int(d1)), end
