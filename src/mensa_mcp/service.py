"""All canteens of both providers behind one interface; the tools call this."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mensa_mcp.errors import UnknownMensaError
from mensa_mcp.eth.provider import Eth
from mensa_mcp.fetch import Fetcher
from mensa_mcp.text import slug
from mensa_mcp.uzh.provider import Uzh

if TYPE_CHECKING:
    import datetime as dt

    from mensa_mcp.models import Mensa, Menu


class Mensas:
    """UZH and ETH canteens and their menus."""

    def __init__(self, fetcher: Fetcher | None = None) -> None:
        """Fetch with ``fetcher`` (a default one if not given)."""
        self.fetcher = fetcher or Fetcher()
        self._uzh = Uzh(self.fetcher)
        self._eth = Eth(self.fetcher)

    async def list(self, campus: str | None = None, provider: str | None = None) -> list[Mensa]:
        """Every canteen, optionally only on ``campus`` or of ``provider`` ('uzh' or 'eth')."""
        found = self._uzh.mensas() + await self._eth.mensas()
        if campus:
            found = [m for m in found if m.campus == slug(campus)]
        if provider:
            found = [m for m in found if m.provider == provider.strip().lower()]
        return found

    async def resolve(self, name: str) -> Mensa:
        """The canteen whose id is ``name``, or whose name contains it."""
        everything = await self.list()
        wanted = slug(name.rsplit(":", maxsplit=1)[-1])
        exact = [m for m in everything if name.strip().lower() in (m.id, slug(m.name))]
        exact = exact or [m for m in everything if wanted in (m.id.split(":")[1], slug(m.name))]
        found = exact or [m for m in everything if wanted and wanted in m.id + slug(m.name)]
        if len(found) == 1:
            return found[0]
        options = ", ".join(m.id for m in found) or ", ".join(m.id for m in everything)
        msg = f"'{name}' matches {'several' if found else 'no'} canteens. Choose one of: {options}"
        raise UnknownMensaError(msg)

    async def menu(self, mensa: Mensa, day: dt.date, *, with_prices: bool = True) -> Menu:
        """The menu of ``mensa`` on ``day``; UZH prices cost one request per dish."""
        if mensa.provider == "uzh":
            return await self._uzh.menu(mensa.id, day, with_prices=with_prices)
        return await self._eth.menu(mensa.id, day)
