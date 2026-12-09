"""Replace tests/fixtures with this week's responses: ``uv run python scripts/refresh_fixtures.py``.

Used by the Refresh fixtures workflow. Records the same canteens for this week's Wednesday
(next week's at weekends) and writes that day to ``tests/fixtures/recorded.json``.
"""

import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

from record_fixtures import COOKPIT, QUERY, fetch, scrub

from mensa_mcp.dates import today
from mensa_mcp.uzh import parse
from mensa_mcp.uzh.outlets import BASE, OUTLETS

FIXTURES = Path(__file__).parents[1] / "tests" / "fixtures"
WEEKS = {"food_obere_mensa.html": "obere-mensa", "food_mensa_irchel.html": "mensa-irchel"}
PAGE = 50
FACILITIES = f"{COOKPIT}/facilities?{QUERY}&rs-first=0&rs-size=100"


def recorded_day(now: dt.date) -> dt.date:
    """The Wednesday of ``now``'s week, or of the next week on a weekend."""
    monday = now - dt.timedelta(days=now.weekday())
    return monday + dt.timedelta(days=9 if now.weekday() >= 5 else 2)  # noqa: PLR2004


def week_pages(day: dt.date) -> dict[str, str]:
    """The food2050 week pages of the recorded canteens."""
    year, week, _ = day.isocalendar()
    paths = {outlet.key: outlet.path for outlet in OUTLETS}
    query = f"week={week}&year={year}"
    return {name: fetch(f"{BASE}/en{paths[key]}?{query}")[1] for name, key in WEEKS.items()}


def detail_page(week_page: str, day: dt.date) -> str:
    """The detail page (with prices) of the first dish on ``day`` that has one."""
    urls = [d.url for d in parse.week(week_page, "lunch").get(day.isoformat(), []) if d.url]
    if not urls:
        raise SystemExit(f"no dish with a detail page on {day}")  # noqa: EM102, TRY003
    return fetch(urls[0])[1]


def rotas(day: dt.date, keep: set[int]) -> list[dict[str, Any]]:
    """The cookpit rotas covering ``day`` of the facilities in ``keep``."""
    monday = day - dt.timedelta(days=day.weekday())
    found: list[dict[str, Any]] = []
    for first in range(0, 20 * PAGE, PAGE):
        url = f"{COOKPIT}/weeklyrotas?{QUERY}&rs-size={PAGE}&rs-first={first}&valid-after={monday}"
        found += (batch := json.loads(fetch(url)[1]).get("weekly-rota-array", []))
        if len(batch) < PAGE:
            break
    covering = [r for r in found if r["valid-from"] <= day.isoformat() <= r["valid-to"]]
    return [r for r in covering if r["facility-id"] in keep]


def write(name: str, data: Any) -> None:  # noqa: ANN401 - any JSON value
    """Write ``data`` (text, or JSON to format) to the fixture ``name``."""
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1)
    (FIXTURES / name).write_text(text if text.endswith("\n") else text + "\n", "utf-8")


def ids(name: str, key: str) -> set[int]:
    """The facility ids in the current fixture ``name`` (an array under ``key``)."""
    items = json.loads((FIXTURES / name).read_text("utf-8"))[key]
    return {item["facility-id"] for item in items}


def eth(day: dt.date) -> None:
    """Re-record the cookpit facilities and rotas of the canteens already recorded."""
    kept, keep = (
        ids("eth_facilities.json", "facility-array"),
        ids("eth_rotas.json", "weekly-rota-array"),
    )
    facilities = json.loads(scrub(fetch(FACILITIES)[1]))["facility-array"]
    write(
        "eth_facilities.json",
        {"facility-array": [f for f in facilities if f["facility-id"] in kept]},
    )
    write("eth_rotas.json", {"weekly-rota-array": rotas(day, keep)})


def main() -> int:
    """Fetch the recorded day's pages and overwrite the fixtures with them."""
    day = recorded_day(today())
    pages = week_pages(day)
    for name, page in pages.items():
        write(name, page)
    write("food_detail.html", detail_page(pages["food_obere_mensa.html"], day))
    eth(day)
    write("recorded.json", {"day": day.isoformat()})
    sys.stdout.write(f"Recorded fixtures for {day}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
