"""find_meal: dishes across every canteen that match the filters."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from pydantic import BaseModel

from mensa_mcp.allergens import from_cookpit
from mensa_mcp.errors import SourceError
from mensa_mcp.models import Dish, Hit, Mensa, Menu

if TYPE_CHECKING:
    import datetime as dt

    from mensa_mcp.service import Mensas


@dataclass(frozen=True)
class Filters:
    """What a dish must be. Empty fields match everything."""

    vegan: bool = False
    vegetarian: bool = False
    exclude_allergens: list[str] = field(default_factory=list)
    max_price_student: float | None = None
    query: str = ""

    def match(self, dish: Dish) -> bool:
        """Whether ``dish`` passes every filter."""
        avoid = {from_cookpit(a) for a in self.exclude_allergens}
        text = f"{dish.name} {dish.description} {dish.line}".lower()
        return (
            (dish.vegan or not self.vegan)
            and (dish.vegetarian or not self.vegetarian)
            and not avoid.intersection(dish.allergens)
            and self.query.lower() in text
            and self._affordable(dish)
        )

    def _affordable(self, dish: Dish) -> bool:
        if self.max_price_student is None:
            return True
        student = [p.amount for p in dish.prices if p.group == "student"]
        return bool(student) and min(student) <= self.max_price_student


class Found(BaseModel):
    """find_meal's answer: the matching dishes, and canteens that could not be read."""

    hits: list[Hit]
    unavailable: list[str]


async def find(service: Mensas, mensas: list[Mensa], day: dt.date, filters: Filters) -> Found:
    """Dishes served on ``day`` in any of ``mensas`` that pass ``filters``."""
    priced = filters.max_price_student is not None
    loose = Filters(
        filters.vegan, filters.vegetarian, filters.exclude_allergens, None, filters.query
    )

    async def one(mensa: Mensa) -> Menu | str:
        try:
            menu = await service.menu(mensa, day, with_prices=False)
            if priced and any(loose.match(d) for d in menu.dishes):
                menu = await service.menu(mensa, day)
        except SourceError as exc:
            return f"{mensa.id}: {exc}"
        return menu

    results = await asyncio.gather(*(one(m) for m in mensas))
    menus = [r for r in results if isinstance(r, Menu)]
    hits = [
        Hit(mensa=m.mensa, date=day, dish=d) for m in menus for d in m.dishes if filters.match(d)
    ]
    return Found(hits=hits, unavailable=[r for r in results if isinstance(r, str)])
