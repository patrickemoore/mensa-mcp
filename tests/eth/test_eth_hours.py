import datetime as dt
from typing import Any

from mensa_mcp.eth.hours import NO_ROTA, hours

FACILITY = {"facility-id": 9, "facility-url": "https://ethz.ch/poly"}
WEDNESDAY = dt.date(2026, 12, 9)


def rota(start: str, end: str, opening: list[dict[str, Any]]) -> dict[str, Any]:
    days = [{"day-of-week-code": 3, "opening-hour-array": opening}, {"day-of-week-code": 6}]
    return {"facility-id": 9, "valid-from": start, "valid-to": end, "day-of-week-array": days}


LUNCH = {
    "time-from": "11:15", "time-to": "19:30",
    "meal-time-array": [{"name": "Lunch", "time-from": "11:15", "time-to": "14:00"}],
}  # fmt: skip


def test_narrowest_rota_wins() -> None:
    rotas = [rota("2026-09-01", "2027-06-30", []), rota("2026-12-07", "2026-12-13", [LUNCH])]
    found = hours("eth:p", rotas, FACILITY, WEDNESDAY)
    assert found.status == "open"
    assert [(p.opens, p.closes, p.label) for p in found.periods] == [
        ("11:15", "19:30", ""), ("11:15", "14:00", "lunch")
    ]  # fmt: skip
    assert found.source == "https://ethz.ch/poly"


def test_closed_on_a_day_without_hours() -> None:
    rotas = [rota("2026-12-07", "2026-12-13", [LUNCH])]
    assert hours("eth:p", rotas, FACILITY, dt.date(2026, 12, 12)).status == "closed"
    assert hours("eth:p", rotas, FACILITY, dt.date(2026, 12, 13)).status == "closed"


def test_unknown_without_a_rota() -> None:
    found = hours("eth:p", [], {"facility-id": 9}, WEDNESDAY)
    assert (found.status, found.note, found.source) == ("unknown", NO_ROTA, "https://ethz.ch")
