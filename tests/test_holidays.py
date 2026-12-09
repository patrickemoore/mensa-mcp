import datetime as dt

import pytest

from mensa_mcp.holidays import easter, holiday


def test_easter() -> None:
    assert [easter(y) for y in (2025, 2026, 2027)] == [
        dt.date(2025, 4, 20), dt.date(2026, 4, 5), dt.date(2027, 3, 28)
    ]  # fmt: skip


@pytest.mark.parametrize(
    ("day", "name"),
    [
        ("2026-12-25", "Christmas Day"), ("2027-01-02", "Berchtoldstag"),
        ("2027-03-26", "Good Friday"), ("2027-05-06", "Ascension Day"),
        ("2027-05-17", "Whit Monday"), ("2026-12-09", None),
    ],
)  # fmt: skip
def test_holiday(day: str, name: str | None) -> None:
    assert holiday(dt.date.fromisoformat(day)) == name
