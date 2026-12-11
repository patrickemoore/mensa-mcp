"""Render docs/hero.png: a real find_meal answer from the recorded menus, framed with a tagline.

Steps and requirements are in docs/hero.md.
"""

import asyncio
import html
import os
import sys
from pathlib import Path
from typing import Any

import respx
from fastmcp import Client

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tests"))
from fake_sources import DAY, install  # noqa: E402

from mensa_mcp.fetch import Fetcher  # noqa: E402
from mensa_mcp.server.app import build_server  # noqa: E402
from mensa_mcp.service import Mensas  # noqa: E402

QUESTION = {
    "date": DAY.isoformat(), "provider": "eth", "exclude_allergens": ["milk"],
    "max_price_student": 9,
}  # fmt: skip
STYLE = (HERE / "hero.css").read_text("utf-8")


async def find_meal() -> list[dict[str, Any]]:
    """The hits find_meal returns for QUESTION, from the recorded pages."""
    with respx.mock(assert_all_called=False) as router:
        install(router)
        fetcher = Fetcher()
        async with Client(build_server(Mensas(fetcher))) as client:
            result = await client.call_tool("find_meal", QUESTION)
        await fetcher.aclose()
    hits: list[dict[str, Any]] = (result.structured_content or {})["hits"]
    return hits


def row(hit: dict[str, Any]) -> str:
    """One dish: name, canteen, student price and allergens."""
    dish, mensa = hit["dish"], hit["mensa"]
    price = next((p["amount"] for p in dish["prices"] if p["group"] == "student"), None)
    campus = mensa["campus"].title().replace("oe", "ö")
    chips = "".join(f"<span class=chip>{html.escape(a)}</span>" for a in dish["allergens"])
    return (
        f"<li><div><b>{html.escape(dish['name'])}</b>"
        f"<small>{html.escape(mensa['name'])} · {campus}</small></div>"
        f"<div class=right><em>{f'CHF {price:.2f}' if price else ''}</em>{chips}</div></li>"
    )


def page(hits: list[dict[str, Any]]) -> str:
    """The whole hero as one HTML page."""
    call = ", ".join(f"{key}={value!r}" for key, value in QUESTION.items() if key != "date")
    rows = "".join(map(row, hits[:5]))
    return (
        f"<!doctype html><meta charset=utf-8><style>{STYLE}</style><main><section>"
        "<h1>Mensa MCP</h1><p>What's for lunch at UZH and ETH Zurich, for Claude and ChatGPT."
        "</p></section><figure><header><i></i><i></i><i></i><code>find_meal"
        f"({html.escape(call)})</code></header><ol>{rows}</ol>"
        f"<footer>{len(hits)} ETH dishes without milk under CHF 9 on {DAY:%A} {DAY.day} {DAY:%B}"
        "</footer></figure></main>"
    )


def screenshot(markup: str) -> None:
    """Write docs/hero.png at 2x from ``markup``."""
    from playwright.sync_api import sync_playwright  # type: ignore[import-not-found,unused-ignore]  # noqa: PLC0415

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        tab = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=2)
        tab.set_content(markup)
        tab.screenshot(path=HERE / "hero.png")
        browser.close()


if __name__ == "__main__":
    screenshot(page(asyncio.run(find_meal())))
