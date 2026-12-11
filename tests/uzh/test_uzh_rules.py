import datetime as dt

from hypothesis import given
from hypothesis import strategies as st

from mensa_mcp.uzh import rules

DAY = st.integers(1, 7)


def test_parse_reads_dates_days_times_and_closures() -> None:
    parts = rules.parse("Mittag 22.12. - 2.1.2027 Montag bis Freitag 11.00 - 14:00", "Mensa")
    assert parts.dates == (dt.date(2026, 12, 22), dt.date(2027, 1, 2))
    assert parts.days == frozenset(range(1, 6))
    assert [(p.opens, p.closes, p.label) for p in parts.periods] == [("11:00", "14:00", "Mittag")]
    assert not parts.closed
    assert rules.parse("Samstag geschlossen", "Mensa").closed


@given(DAY, DAY)
def test_a_range_of_days_names_every_day_in_it(first: int, last: int) -> None:
    text = f"{rules.NAMES[first - 1].title()} bis {rules.NAMES[last - 1]}"
    assert rules.weekdays(text) == frozenset(range(first, last + 1)) | {first, last}


@given(st.lists(DAY, min_size=1, max_size=7))
def test_short_names_joined_by_commas_name_only_those_days(days: list[int]) -> None:
    text = ", ".join(rules.SHORT[day - 1].upper() for day in days)
    assert rules.weekdays(text) == frozenset(days)
