"""fetch: ChatGPT connector fetch of one menu found by search."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel

from mensa_mcp.dates import parse_day
from mensa_mcp.server.errors import reported
from mensa_mcp.server.render import menu_id, menu_text

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


class Document(BaseModel):
    """A menu as a document."""

    id: str
    title: str
    text: str
    url: str
    metadata: dict[str, str]


TITLE = "Read a menu"


def tool(service: Mensas) -> Callable[..., Awaitable[Document]]:
    """The fetch tool for ``service``."""

    @reported
    async def fetch(id: str) -> Document:  # noqa: A002 - the name ChatGPT connectors expect
        """Read a menu by the id search returned ('uzh:obere-mensa@2026-12-09').

        Args:
            id: A search result id: a canteen id or name, optionally '@' and a date.
        """
        name, _, day = id.partition("@")
        menu = await service.menu(await service.resolve(name), parse_day(day or None))
        title = f"{menu.mensa.name}, {menu.date.isoformat()}"
        meta = {"provider": menu.mensa.provider, "campus": menu.mensa.campus}
        return Document(
            id=menu_id(menu), title=title, text=menu_text(menu), url=menu.mensa.url, metadata=meta
        )

    return fetch
