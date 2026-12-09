"""An ETH canteen's hours on a day, from the cookpit weekly rotas."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from mensa_mcp.hours import Hours, Period, day

if TYPE_CHECKING:
    import datetime as dt

NO_ROTA = "ETH has not published opening hours for this date yet."


def hours(
    mensa_id: str, rotas: list[dict[str, Any]], facility: dict[str, Any], date: dt.date
) -> Hours:
    """The hours of ``facility`` on ``date``, from the narrowest rota that covers the date."""
    source = facility.get("facility-url") or "https://ethz.ch"
    rota = _rota(rotas, facility["facility-id"], date)
    if rota is None:
        return Hours(mensa_id=mensa_id, date=date, status="unknown", note=NO_ROTA, source=source)
    weekday: dict[str, Any] = next(
        (
            w
            for w in rota.get("day-of-week-array") or []
            if w.get("day-of-week-code") == date.isoweekday()
        ),
        {},
    )
    return day(mensa_id, date, periods(weekday.get("opening-hour-array") or []), source)


def _rota(rotas: list[dict[str, Any]], facility_id: int, date: dt.date) -> dict[str, Any] | None:
    iso = date.isoformat()
    covering = [
        r for r in rotas
        if r["facility-id"] == facility_id and r["valid-from"] <= iso <= r["valid-to"]
    ]  # fmt: skip
    return min(covering, key=lambda r: (r["valid-to"], r["valid-from"]), default=None)


def periods(opening: list[dict[str, Any]]) -> list[Period]:
    """The opening hours of one weekday, then its meal times (labelled 'lunch', 'dinner')."""
    found = [Period(opens=h["time-from"], closes=h["time-to"]) for h in opening]
    return found + [
        Period(opens=t["time-from"], closes=t["time-to"], label=(t.get("name") or "").lower())
        for h in opening
        for t in h.get("meal-time-array") or []
    ]
