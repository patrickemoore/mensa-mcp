"""nearest_mensa: the canteens closest to a place, open ones first."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.dates import parse_day, parse_time
from mensa_mcp.nearby import Nearest, nearest
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


class _NearestMensa:
    """Holds the service; FastMCP registers the bound ``nearest_mensa`` method."""

    def __init__(self, service: Mensas) -> None:
        self._service = service

    @reported
    async def nearest_mensa(  # noqa: PLR0913 - each filter is a tool argument
        self,
        lat: float,
        lon: float,
        date: str | None = None,
        time: str | None = None,
        *,
        provider: str | None = None,
        limit: int = 5,
        open_only: bool = True,
    ) -> Nearest:
        """Find the canteens nearest to a place, with distance and opening hours.

        Args:
            lat: Latitude of the place (WGS84), e.g. 47.3743 for ETH Zentrum.
            lon: Longitude of the place, e.g. 8.5480.
            date: YYYY-MM-DD, 'today' or 'tomorrow'. Defaults to today in Zurich.
            time: HH:MM or 'now'. Defaults to now when the date is today.
            provider: Only 'uzh' or 'eth'.
            limit: How many canteens to return.
            open_only: Only canteens known to be open at that time (or that day if no time).
        """
        day = parse_day(date)
        mensas = await self._service.list(provider=provider)
        when = parse_time(time, day)
        return await nearest(
            self._service, mensas, lat, lon, day=day, time=when, open_only=open_only, limit=limit
        )


TITLE = "Find the nearest open canteen"


def tool(service: Mensas) -> Callable[..., Awaitable[Nearest]]:
    """The nearest_mensa tool for ``service``."""
    return _NearestMensa(service).nearest_mensa
