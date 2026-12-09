"""Checks against the real food2050, cookpit, mensa.uzh.ch and zfv.ch. Run: pytest -m live."""

import datetime as dt
import runpy
from collections.abc import AsyncIterator
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from mensa_mcp.dates import today
from mensa_mcp.service import Mensas
from mensa_mcp.uzh import opening
from mensa_mcp.uzh.outlets import OUTLETS

pytestmark = pytest.mark.live
SCRIPTS = Path(__file__).parents[2] / "scripts"


@pytest.fixture
async def live() -> AsyncIterator[Mensas]:
    service = Mensas()
    yield service
    await service.fetcher.aclose()


async def test_every_canteen_menu_parses(live: Mensas) -> None:
    for mensa in await live.list():
        menu = await live.menu(mensa, today(), with_prices=False)  # raises if the format changed
        assert menu.mensa == mensa


async def test_some_canteen_serves_this_week(live: Mensas) -> None:
    monday = today().fromisocalendar(*today().isocalendar()[:2], 1)
    menus = [await live.menu(m, monday) for m in await live.list(campus="zentrum")]
    if not any(m.dishes for m in menus):
        pytest.skip("No canteen in Zentrum publishes a menu this week (semester break?)")
    priced = [d for m in menus for d in m.dishes if d.prices]
    assert priced, "dishes but no prices: the detail page format may have changed"


def test_outlet_list_matches_mensa_uzh_ch() -> None:
    discovered = runpy.run_path(str(SCRIPTS / "discover_uzh.py"))["discover"]()
    live_paths = {urlsplit(page["final"]).path.removeprefix("/de") for page in discovered}
    assert live_paths == {outlet.path for outlet in OUTLETS}


async def test_every_canteen_has_readable_hours(live: Mensas) -> None:
    for mensa in await live.list():
        await live.hours(mensa, today())  # raises if zfv.ch or cookpit changed format


def test_semester_dates_reach_half_a_year_ahead() -> None:
    assert opening.TERMS[-1][1] - today() > dt.timedelta(days=180), "add new UZH semester dates"
