"""find_meal: matching dishes across every canteen."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.dates import parse_day
from mensa_mcp.search import Filters, Found, find
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


class _FindMeal:
    """Holds the service; FastMCP registers the bound ``find_meal`` method."""

    def __init__(self, service: Mensas) -> None:
        self._service = service

    @reported
    async def find_meal(  # noqa: PLR0913 - each filter is a tool argument
        self,
        date: str | None = None,
        campus: str | None = None,
        provider: str | None = None,
        query: str = "",
        *,
        vegan: bool = False,
        vegetarian: bool = False,
        exclude_allergens: list[str] | None = None,
        max_price_student: float | None = None,
    ) -> Found:
        """Find dishes across UZH and ETH canteens on a day.

        Args:
            date: YYYY-MM-DD, 'today' or 'tomorrow'. Defaults to today in Zurich.
            campus: Only this campus: zentrum, irchel, oerlikon, hoenggerberg or basel.
            provider: Only 'uzh' or 'eth'.
            query: Text the dish name, description or line must contain, e.g. 'curry'.
            vegan: Only vegan dishes.
            vegetarian: Only vegetarian (or vegan) dishes.
            exclude_allergens: Allergens to avoid, e.g. ['gluten', 'milk', 'nuts'].
            max_price_student: Highest student price in CHF.
        """
        filters = Filters(vegan, vegetarian, exclude_allergens or [], max_price_student, query)
        mensas = await self._service.list(campus, provider)
        return await find(self._service, mensas, parse_day(date), filters)


TITLE = "Find meals"


def tool(service: Mensas) -> Callable[..., Awaitable[Found]]:
    """The find_meal tool for ``service``."""
    return _FindMeal(service).find_meal
