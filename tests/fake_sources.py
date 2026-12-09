"""A fake food2050 and cookpit built from recorded responses (see fixtures/recorded.json)."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    import respx

FIXTURES = Path(__file__).parent / "fixtures"
RECORDED = json.loads((FIXTURES / "recorded.json").read_text("utf-8"))
DAY = dt.date.fromisoformat(RECORDED["day"])  # the Wednesday of the recorded week
MONDAY, SATURDAY, SUNDAY = (DAY + dt.timedelta(days=n) for n in (-2, 3, 4))
FOOD = "https://app.food2050.ch"
COOKPIT = "https://idapps.ethz.ch/cookpit-pub-services/v1"
ZFV = "https://www.zfv.ch/de/essen-gehen/"
ZFV_HOURS = json.loads((FIXTURES / "zfv_hours.json").read_text("utf-8"))


def fixture(name: str) -> str:
    """The text of a recorded response."""
    return (FIXTURES / name).read_text("utf-8")


PAGES = {  # food2050 URL part -> recorded page; other outlets answer 404
    "/obere-mensa/menu/week/": "food_obere_mensa.html",
    "~campus-irchel/mensa/menu/week/": "food_mensa_irchel.html",
    "/items/": "food_detail.html",
}


def food2050(request: httpx.Request) -> httpx.Response:
    """The recorded food2050 page for ``request``."""
    url = str(request.url)
    name = next((page for part, page in PAGES.items() if part in url), None)
    return httpx.Response(200, text=fixture(name)) if name else httpx.Response(404)


def zfv(request: httpx.Request) -> httpx.Response:
    """A zfv.ch page with the recorded opening hours of the canteen in ``request``."""
    hours = ZFV_HOURS.get(str(request.url).removeprefix(ZFV))
    return httpx.Response(200, text=f"<html>{hours}</html>") if hours else httpx.Response(404)


def install(router: respx.MockRouter) -> None:
    """Answer food2050, zfv.ch and cookpit requests from fixtures."""
    router.get(url__startswith=FOOD).mock(side_effect=food2050)
    router.get(url__startswith=ZFV).mock(side_effect=zfv)
    json = {"content-type": "application/json"}
    router.get(url__startswith=f"{COOKPIT}/facilities").respond(
        text=fixture("eth_facilities.json"), headers=json
    )
    router.get(url__startswith=f"{COOKPIT}/weeklyrotas").respond(
        text=fixture("eth_rotas.json"), headers=json
    )


def flight_html(*rows: str) -> str:
    """A page whose RSC payload has ``rows`` (each '<id>:<json>')."""
    payload = "\n".join(rows) + "\n"
    escaped = payload.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'<script>self.__next_f.push([1,"{escaped}"])</script>'


def failing(router: respx.MockRouter) -> None:
    """Every request fails to connect."""
    router.route().mock(side_effect=httpx.ConnectError("offline"))
