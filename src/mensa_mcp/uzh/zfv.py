"""Read the opening-hours text on a canteen's zfv.ch page into lines.

The text is free-form German, e.g. ``Hauptsemester`` / ``Montag-Freitag: 11.00-15.00 Uhr`` /
``Betriebsferien`` / ``21.12.2026-03.01.2027``. Bold lines are headings.
"""

from __future__ import annotations

import html
import re
from typing import NamedTuple

from mensa_mcp.errors import SourceError

FIELD = re.compile(
    r'field--name-field-venue-opening-hours".*?<div class="field__item">(.*?)</div>', re.DOTALL
)
PARAGRAPH = re.compile(r"<p>(.*?)</p>", re.DOTALL)
BREAK = re.compile(r"<br\s*/?>")
STRONG = re.compile(r"^\s*<strong>(.*?)</strong>\s*$", re.DOTALL)
TAG = re.compile(r"<[^>]+>")


class Line(NamedTuple):
    """One line of the text: its paragraph number, words, and whether it is a heading."""

    paragraph: int
    text: str
    heading: bool


def lines(page: str) -> list[Line]:
    """The opening-hours lines of a zfv.ch page. Raises SourceError if the page has none."""
    field = FIELD.search(page)
    if not field:
        msg = "zfv.ch changed its page format: no opening hours found"
        raise SourceError(msg)
    found = []
    for number, paragraph in enumerate(PARAGRAPH.findall(field.group(1)) or [field.group(1)]):
        for part in BREAK.split(paragraph):
            heading = STRONG.match(part)
            text = _clean(heading.group(1) if heading else part)
            if text:
                found.append(Line(number, text, heading=bool(heading)))
    return found


def text(found: list[Line]) -> str:
    """The lines as the operator wrote them, one per line."""
    return "\n".join(line.text for line in found)


def _clean(part: str) -> str:
    return " ".join(html.unescape(TAG.sub("", part)).replace("\xa0", " ").split())
