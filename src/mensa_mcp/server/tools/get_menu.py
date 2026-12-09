"""get_menu: one canteen's menu on one day."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.dates import parse_day
from mensa_mcp.models import Menu  # noqa: TC001 - FastMCP reads the return type at run time
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


TITLE = "Get a canteen's menu"


def tool(service: Mensas) -> Callable[..., Awaitable[Menu]]:
    """The get_menu tool for ``service``."""

    @reported
    async def get_menu(mensa: str, date: str | None = None) -> Menu:
        """Get a canteen's dishes on a day, with prices, allergens and vegan/vegetarian flags.

        Args:
            mensa: An id from list_mensas ('uzh:obere-mensa') or a name ('Polyterrasse').
            date: YYYY-MM-DD, 'today' or 'tomorrow'. Defaults to today in Zurich.
        """
        return await service.menu(await service.resolve(mensa), parse_day(date))

    return get_menu
