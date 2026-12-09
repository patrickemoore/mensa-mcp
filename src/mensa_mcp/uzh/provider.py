"""Menus of UZH canteens from food2050."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from mensa_mcp.locations import LOCATIONS
from mensa_mcp.models import Dish, Mensa, Menu
from mensa_mcp.uzh import detail, opening, parse
from mensa_mcp.uzh.outlets import BASE, OUTLETS, ZFV, Outlet

if TYPE_CHECKING:
    import datetime as dt

    from mensa_mcp.fetch import Fetcher
    from mensa_mcp.hours import Hours

EMPTY = "No menu published for this day (closed, a holiday, or not published yet)."


def mensa(outlet: Outlet) -> Mensa:
    """The public description of ``outlet``."""
    return Mensa(
        id=f"uzh:{outlet.key}", name=outlet.name, provider="uzh", campus=outlet.campus,
        url=f"{ZFV}{outlet.zfv}", location=LOCATIONS.get(f"uzh:{outlet.key}"),
    )  # fmt: skip


class Uzh:
    """Reads UZH menus through ``fetcher``."""

    def __init__(self, fetcher: Fetcher) -> None:
        """Fetch pages with ``fetcher``."""
        self._fetcher = fetcher
        self._outlets = {f"uzh:{outlet.key}": outlet for outlet in OUTLETS}

    def mensas(self) -> list[Mensa]:
        """Every UZH canteen with a published menu."""
        return [mensa(outlet) for outlet in self._outlets.values()]

    async def menu(self, mensa_id: str, day: dt.date, *, with_prices: bool = True) -> Menu:
        """The menu of ``mensa_id`` on ``day``, with prices from each dish's page if asked."""
        outlet = self._outlets[mensa_id]
        year, week, _ = day.isocalendar()
        url = f"{BASE}/en{outlet.path}?week={week}&year={year}"
        dishes = parse.week(await self._fetcher.text(url), outlet.meal).get(day.isoformat(), [])
        if with_prices:
            dishes = list(await asyncio.gather(*(self._priced(d) for d in dishes)))
        note = None if dishes else EMPTY
        return Menu(mensa=mensa(outlet), date=day, dishes=dishes, note=note)

    async def hours(self, mensa_id: str, day: dt.date) -> Hours:
        """The opening hours of ``mensa_id`` on ``day``, from its zfv.ch page."""
        url = mensa(self._outlets[mensa_id]).url
        return opening.hours(mensa_id, day, await self._fetcher.text(url), url)

    async def _priced(self, dish: Dish) -> Dish:
        if dish.url is None:
            return dish
        prices, nutrition = detail.read(await self._fetcher.text(dish.url))
        return dish.model_copy(update={"prices": prices, "nutrition": nutrition})
