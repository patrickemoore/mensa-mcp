import datetime as dt

from mensa_mcp.hours import Hours, Period, at, day, hhmm

DAY = dt.date(2026, 12, 9)
LUNCH = [Period(opens="11:00", closes="14:00", label="lunch")]


def test_day_is_open_only_with_periods() -> None:
    assert day("eth:x", DAY, LUNCH, "u").status == "open"
    assert day("eth:x", DAY, [], "u").status == "closed"


def test_at_a_time() -> None:
    hours = day("eth:x", DAY, LUNCH, "u")
    assert at(hours, None) is hours
    assert at(hours, dt.time(12, 30)).is_open is True
    assert at(hours, dt.time(14, 0)).is_open is False
    assert at(hours, dt.time(9, 5)).time == "09:05"


def test_unknown_stays_unknown() -> None:
    hours = Hours(mensa_id="uzh:x", date=DAY, status="unknown", source="u")
    assert at(hours, dt.time(12)).is_open is None


def test_hhmm_repairs_short_minutes() -> None:
    assert (hhmm("7", "30"), hhmm("11", "0"), hhmm("14", "05")) == ("07:30", "11:00", "14:05")
