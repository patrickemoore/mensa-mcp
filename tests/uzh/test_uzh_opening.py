import datetime as dt

import pytest
from fake_sources import ZFV_HOURS

from mensa_mcp.hours import Hours
from mensa_mcp.uzh import opening

VENDING = "(24/7 Automatenverpflegung offen)"

VENDING = "(24/7 Automatenverpflegung offen)"


def hours(slug: str, day: str) -> Hours:
    return opening.hours("uzh:x", dt.date.fromisoformat(day), ZFV_HOURS[slug], "https://zfv")


def spans(found: Hours) -> list[str]:
    return [f"{p.opens}-{p.closes} {p.label}".strip() for p in found.periods]


def test_term_hours_with_serving_times() -> None:
    found = hours("obere-mensa-uzh", "2026-12-09")
    assert (found.status, spans(found)) == ("open", ["11:00-15:00", "11:00-14:30 Essensausgabe"])


@pytest.mark.parametrize(
    ("slug", "day", "note"),
    [
        ("obere-mensa-uzh", "2026-12-12", None),  # Saturday
        ("obere-mensa-uzh", "2026-12-23", "21.12.2026-03.01.2027"),  # Betriebsferien
        ("cafeteria-uzh-cityport", "2026-08-03", f"27.06. - 13.09.2026 {VENDING}"),
        ("cafeteria-uzh-botanischer-garten", "2026-12-25", "Public holiday: Christmas Day"),
    ],
)  # fmt: skip
def test_closed(slug: str, day: str, note: str | None) -> None:
    found = hours(slug, day)
    assert (found.status, found.periods, found.note) == ("closed", [], note)


def test_break_hours_differ_from_term() -> None:
    assert spans(hours("cafeteria-uzh-irchel-seerose", "2027-01-12")) == ["07:30-17:00"]
    assert spans(hours("cafeteria-uzh-irchel-seerose", "2027-03-01")) == ["07:30-19:30"]


def test_dated_hours_in_a_break() -> None:
    found = hours("obere-mensa-uzh", "2026-06-10")
    assert spans(found) == ["11:00-14:30"]
    assert "keine Menüausgabe" in (found.note or "")


def test_unknown_when_no_rule_applies() -> None:
    found = hours("obere-mensa-uzh", "2027-01-12")
    assert found.status == "unknown"
    assert "Hauptsemester" in (found.note or "")
    assert hours("raemi-59", "2030-03-04").status == "unknown"  # past the known semesters


def test_labels_and_weekdays() -> None:
    assert spans(hours("mensa-bim11", "2026-12-07"))[-1] == "11:30-18:00 Bar"
    assert spans(hours("mensa-bim11", "2026-12-09"))[-1] == "11:30-19:00 Bar"
    assert spans(hours("mensa-uzh-binzmuehle", "2026-12-11")) == ["07:45-14:30 Mensa"]
    assert spans(hours("yard", "2026-12-09")) == ["09:00-14:00", "11:00-13:30 Mittagsservice"]
    assert spans(hours("cafeteria-uzh-tierspital", "2026-12-11")) == ["06:30-15:30"]


def test_phase() -> None:
    assert opening.phase(dt.date(2026, 12, 9)) == "term"
    assert opening.phase(dt.date(2027, 1, 12)) == "break"
    assert opening.phase(dt.date(2026, 1, 12)) is None
