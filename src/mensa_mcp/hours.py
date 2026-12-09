"""Opening hours: whether a canteen is open on a day, and at a given time."""

from __future__ import annotations

import datetime as dt  # noqa: TC003 - pydantic needs it at run time
from typing import Literal

from pydantic import BaseModel, Field

Status = Literal["open", "closed", "unknown"]


class Period(BaseModel):
    """One stretch of a day when (part of) a canteen is open, in Zurich time."""

    opens: str = Field(description="HH:MM")
    closes: str = Field(description="HH:MM")
    label: str = Field(default="", description="What is open, e.g. 'lunch', 'Essensausgabe'")


class Hours(BaseModel):
    """A canteen's opening hours on one day, as its operator publishes them."""

    mensa_id: str
    date: dt.date
    status: Status = Field(
        description="open, closed (weekend, holidays, semester break) or unknown"
    )
    periods: list[Period] = Field(default_factory=list)
    time: str | None = Field(default=None, description="The time is_open refers to (HH:MM)")
    is_open: bool | None = Field(default=None, description="Open at `time`; null if unknown")
    note: str | None = Field(default=None, description="Closure reason or the operator's text")
    source: str = Field(description="The page or service the hours come from")


def day(mensa_id: str, date: dt.date, periods: list[Period], source: str) -> Hours:
    """Hours that are open in ``periods``, or closed when there are none."""
    status: Status = "open" if periods else "closed"
    return Hours(mensa_id=mensa_id, date=date, status=status, periods=periods, source=source)


def at(hours: Hours, time: dt.time | None) -> Hours:
    """``hours`` with ``is_open`` answered for ``time`` (unchanged if ``time`` is None)."""
    if time is None:
        return hours
    hhmm = time.strftime("%H:%M")
    is_open: bool | None = None
    if hours.status != "unknown":
        is_open = any(p.opens <= hhmm < p.closes for p in hours.periods)
    return hours.model_copy(update={"time": hhmm, "is_open": is_open})


def hhmm(hour: str, minute: str) -> str:
    """'7', '3' as '07:03'; also repairs '11.0' style minutes."""
    return f"{int(hour):02d}:{int(minute.ljust(2, '0')):02d}"
