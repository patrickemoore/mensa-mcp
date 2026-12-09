"""Replace tests/fixtures with this week's responses: ``uv run python scripts/refresh_fixtures.py``.

Runs in the Refresh fixtures workflow, which opens a pull request with the result. It records
the same canteens as before, for the Wednesday of the current week (next week at weekends),
and writes that day to ``tests/fixtures/recorded.json`` so the tests follow it.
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
    outlets = {outlet.key: outlet for outlet in OUTLETS}
    urls = {
        name: f"{BASE}/en{outlets[key].path}?week={week}&year={year}" for name, key in WEEKS.items()
    }
    return {name: fetch(url)[1] for name, url in urls.items()}


def detail_page(week_page: str, day: dt.date) -> str:
    """The detail page (with prices) of the first dish on ``day`` that has one."""
    urls = [d.url for d in parse.week(week_page, "lunch").get(day.isoformat(), []) if d.url]
    if not urls:
        msg = f"no dish with a detail page on {day}"
        raise SystemExit(msg)
    return fetch(urls[0])[1]


def rotas(day: dt.date, keep: set[int]) -> list[dict[str, Any]]:
    """The cookpit rotas covering ``day`` of the facilities in ``keep``."""
    monday = day - dt.timedelta(days=day.weekday())
    found: list[dict[str, Any]] = []
    for first in range(0, 20 * PAGE, PAGE):
        url = f"{COOKPIT}/weeklyrotas?{QUERY}&rs-size={PAGE}&rs-first={first}&valid-after={monday}"
        batch = json.loads(fetch(url)[1]).get("weekly-rota-array", [])
        found += batch
        if len(batch) < PAGE:
            break
    covering = [r for r in found if r["valid-from"] <= day.isoformat() <= r["valid-to"]]
    return [r for r in covering if r["facility-id"] in keep]


def write(name: str, data: Any) -> None:  # noqa: ANN401 - any JSON value
    """Write ``data`` (text, or JSON to format) to the fixture ``name``."""
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1)
    (FIXTURES / name).write_text(text if text.endswith("\n") else text + "\n", "utf-8")


def main() -> int:
    """Fetch the recorded day's pages and overwrite the fixtures with them."""
    day = recorded_day(today())
    old = json.loads((FIXTURES / "eth_rotas.json").read_text("utf-8"))["weekly-rota-array"]
    pages = week_pages(day)
    for name, page in pages.items():
        write(name, page)
    write("food_detail.html", detail_page(pages["food_obere_mensa.html"], day))
    write("eth_facilities.json", scrub(fetch(FACILITIES)[1]))
    write("eth_rotas.json", {"weekly-rota-array": rotas(day, {r["facility-id"] for r in old})})
    write("recorded.json", {"day": day.isoformat()})
    sys.stdout.write(f"Recorded fixtures for {day}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
