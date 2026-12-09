"""search: ChatGPT connector search over today's menus."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel

from mensa_mcp.dates import today
from mensa_mcp.search import Filters, find
from mensa_mcp.server.errors import reported
from mensa_mcp.text import slug

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


class Result(BaseModel):
    """One search result: a menu that fetch can read."""

    id: str
    title: str
    url: str


class Results(BaseModel):
    """search's answer."""

    results: list[Result]


async def results(service: Mensas, query: str, day: dt.date) -> Results:
    """Menus on ``day`` of canteens named like ``query``, then of dishes matching it."""
    mensas, wanted = await service.list(), slug(query)
    found = {
        f"{m.id}@{day}": Result(id=f"{m.id}@{day}", title=m.name, url=m.url)
        for m in mensas
        if wanted and wanted in slug(m.name)
    }
    for hit in (await find(service, mensas, day, Filters(query=query.strip()))).hits:
        title = f"{hit.mensa.name}: {hit.dish.name}"
        result = Result(id=f"{hit.mensa.id}@{day}", title=title, url=hit.mensa.url)
        found.setdefault(result.id, result)
    return Results(results=list(found.values()))


TITLE = "Search menus"


def tool(service: Mensas) -> Callable[..., Awaitable[Results]]:
    """The search tool for ``service``."""

    @reported
    async def search(query: str) -> Results:
        """Search today's UZH and ETH menus by dish or canteen name; fetch reads a result.

        Args:
            query: Words in a dish ('curry', 'vegan') or a canteen name ('Polyterrasse').
        """
        return await results(service, query, today())

    return search
