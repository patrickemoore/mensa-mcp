import datetime as dt

import pytest
from hypothesis import given
from hypothesis import strategies as st

from mensa_mcp import dates


def test_words_and_iso() -> None:
    today = dates.today()
    assert dates.parse_day(None) == today
    assert dates.parse_day(" Tomorrow ") == today + dt.timedelta(days=1)
    assert dates.parse_day("yesterday") == today - dt.timedelta(days=1)
    assert dates.parse_day("2026-12-09") == dt.date(2026, 12, 9)


def test_bad_date() -> None:
    with pytest.raises(ValueError, match="not a date"):
        dates.parse_day("next friday")


def test_times() -> None:
    today, later = dates.today(), dates.today() + dt.timedelta(days=3)
    assert dates.parse_time("12:30", later) == dt.time(12, 30)
    assert dates.parse_time("12.30", later) == dt.time(12, 30)
    assert dates.parse_time(None, later) is None
    assert dates.parse_time(None, today) is not None
    assert dates.parse_time("now", later) is not None


def test_bad_time() -> None:
    with pytest.raises(ValueError, match="not a time"):
        dates.parse_time("lunchtime", dates.today())


@given(st.dates())
def test_any_iso_date_parses_to_itself(day: dt.date) -> None:
    assert dates.parse_day(f" {day.isoformat()} ") == day


@given(st.times().map(lambda t: t.replace(second=0, microsecond=0)), st.booleans())
def test_any_time_parses_with_a_colon_or_a_dot(time: dt.time, dot: bool) -> None:  # noqa: FBT001
    text = time.strftime("%H.%M" if dot else "%H:%M")
    assert dates.parse_time(text, dt.date(2026, 1, 1)) == time
