"""opening_hours: when canteens are open, and whether they are open at a time."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from mensa_mcp.dates import parse_day, parse_time
from mensa_mcp.hours import Hours, at
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Awaitable, Callable

    from mensa_mcp.models import Mensa
    from mensa_mcp.service import Mensas


async def collect(
    service: Mensas, mensas: list[Mensa], day: dt.date, time: str | None
) -> list[Hours]:
    """The hours of ``mensas`` on ``day``, answering is_open for ``time``."""
    when = parse_time(time, day)
    found = await asyncio.gather(*(service.hours_or_unknown(m, day) for m in mensas))
    return [at(hours, when) for hours in found]


TITLE = "Check opening hours"


def tool(service: Mensas) -> Callable[..., Awaitable[list[Hours]]]:
    """The opening_hours tool for ``service``."""

    @reported
    async def opening_hours(
        mensa: str | None = None,
        date: str | None = None,
        time: str | None = None,
        campus: str | None = None,
        provider: str | None = None,
    ) -> list[Hours]:
        """Opening hours and closures (weekends, holidays, semester breaks) of canteens on a day.

        Args:
            mensa: One canteen (id or name). Leave out for every canteen.
            date: YYYY-MM-DD, 'today' or 'tomorrow'. Defaults to today in Zurich.
            time: HH:MM or 'now' to answer is_open for. Defaults to now when the date is today.
            campus: Only this campus: zentrum, irchel, oerlikon, hoenggerberg or basel.
            provider: Only 'uzh' or 'eth'.
        """
        mensas = [await service.resolve(mensa)] if mensa else await service.list(campus, provider)
        return await collect(service, mensas, parse_day(date), time)

    return opening_hours
