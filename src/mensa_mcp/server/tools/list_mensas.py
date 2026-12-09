"""list_mensas: the canteens this server knows."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.models import Mensa  # noqa: TC001 - FastMCP reads the return type at run time
from mensa_mcp.server.errors import reported

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from mensa_mcp.service import Mensas


TITLE = "List canteens"


def tool(service: Mensas) -> Callable[..., Awaitable[list[Mensa]]]:
    """The list_mensas tool for ``service``."""

    @reported
    async def list_mensas(campus: str | None = None, provider: str | None = None) -> list[Mensa]:
        """List UZH and ETH Zurich canteens with campus, address, coordinates and room.

        Args:
            campus: Only this campus: zentrum, irchel, oerlikon, hoenggerberg or basel.
            provider: Only 'uzh' or 'eth'.
        """
        return await service.list(campus, provider)

    return list_mensas
