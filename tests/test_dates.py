import datetime as dt

import pytest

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
