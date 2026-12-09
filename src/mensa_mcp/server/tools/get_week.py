"""get_week: one canteen's menus for a whole week."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.dates import parse_day
from mensa_mcp.models import Menu  # noqa: TC001 - FastMCP reads the return type at run time
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


TITLE = "Get a canteen's week"


def tool(service: Mensas) -> Callable[..., Awaitable[list[Menu]]]:
    """The get_week tool for ``service``."""

    @reported
    async def get_week(mensa: str, date: str | None = None) -> list[Menu]:
        """Get a canteen's menus and opening hours for each day, Monday to Sunday.

        Args:
            mensa: An id from list_mensas ('uzh:obere-mensa') or a name ('Polyterrasse').
            date: Any day of the week wanted: YYYY-MM-DD, 'today' or 'tomorrow'. Defaults to
                this week in Zurich.
        """
        return await service.week(await service.resolve(mensa), parse_day(date))

    return get_week
