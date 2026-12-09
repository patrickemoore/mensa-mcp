"""The rules in a zfv.ch opening-hours text: which hours hold in term, in breaks, on dates."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, NamedTuple

from mensa_mcp.uzh import rules

if TYPE_CHECKING:
    import datetime as dt

    from mensa_mcp.hours import Period
    from mensa_mcp.uzh.zfv import Line

Phase = Literal["any", "term", "break", "holiday"]
_HEADINGS: tuple[tuple[str, Phase], ...] = (
    ("hauptsemester", "term"), ("zwischensemester", "break"), ("nebensemester", "break"),
    ("betriebsferien", "holiday"),
)  # fmt: skip


class Rule(NamedTuple):
    """Hours (or a closure) that hold in ``phase``, on ``days``, within ``dates`` if set."""

    phase: Phase
    dates: tuple[dt.date, dt.date] | None
    days: frozenset[int]
    periods: list[Period]
    closed: bool
    text: str


class _State:
    def __init__(self) -> None:
        self.phase: Phase = "any"
        self.label, self.days, self.paragraph = "", rules.WORKDAYS, -1

    def heading(self, text: str) -> None:
        lower = text.lower()
        phase = next((p for word, p in _HEADINGS if word in lower), None)
        if phase:
            self.phase, self.label = phase, ""
        else:
            self.label = text.rstrip(":").strip()

    def paragraph_starts(self, number: int) -> None:
        if number != self.paragraph:
            self.paragraph, self.label, self.days = number, "", rules.WORKDAYS
            self.phase = "any" if self.phase == "holiday" else self.phase


def parse(lines: list[Line]) -> list[Rule]:
    """Every rule in ``lines``; lines that say nothing about hours are left out."""
    state, found = _State(), []
    for line in lines:
        state.paragraph_starts(line.paragraph)
        if line.heading:
            state.heading(line.text)
            continue
        parts = rules.parse(line.text, state.label)
        state.days = parts.days or state.days
        closed = parts.dates is not None and (parts.closed or state.phase == "holiday")
        if parts.periods or closed:
            rule = Rule(state.phase, parts.dates, state.days, parts.periods, closed, line.text)
            found.append(rule)
    return found
