import pytest
from fake_sources import ZFV_HOURS

from mensa_mcp.errors import SourceError
from mensa_mcp.uzh import zfv


def test_lines_and_headings() -> None:
    lines = zfv.lines(ZFV_HOURS["obere-mensa-uzh"])
    assert lines[0] == zfv.Line(0, "Zwischensemester:", heading=True)
    assert lines[-1] == zfv.Line(2, "21.12.2026-03.01.2027", heading=False)
    assert "Essensausgabe: 11.0-14.30 Uhr" in zfv.text(lines)


def test_text_without_paragraphs() -> None:
    page = '<div class="field--name-field-venue-opening-hours"><div class="field__item">'
    lines = zfv.lines(page + "Mo-Fr 8.00-17.00 Uhr&nbsp;<br><br>Sa 9.00-12.00</div>")
    assert [line.text for line in lines] == ["Mo-Fr 8.00-17.00 Uhr", "Sa 9.00-12.00"]


def test_fails_loudly_without_hours() -> None:
    with pytest.raises(SourceError, match="no opening hours"):
        zfv.lines("<html>Kontakt</html>")
