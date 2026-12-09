"""Menus of ETH canteens from the cookpit service that ethz.ch itself uses."""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING, Any

from mensa_mcp.errors import SourceError
from mensa_mcp.eth import parse
from mensa_mcp.models import Mensa, Menu

if TYPE_CHECKING:
    from mensa_mcp.fetch import Fetcher

API = "https://idapps.ethz.ch/cookpit-pub-services/v1"
# The client id ethz.ch's own pages send. Public, but not documented for third parties, so
# requests are few and cached.
QUERY = "client-id=ethz-wcms&lang=en"
PAGE = 50
MAX_PAGES = 10
MENUS = 1  # publication type: "lines with meals"; the rest only publish opening hours
EMPTY = "No menu published for this day (closed, a holiday, or not published yet)."


class Eth:
    """Reads ETH menus through ``fetcher``."""

    def __init__(self, fetcher: Fetcher) -> None:
        """Fetch with ``fetcher``."""
        self._fetcher = fetcher

    async def mensas(self) -> list[Mensa]:
        """Every ETH canteen that publishes menus."""
        return [parse.mensa(f) for f in await self._facilities()]

    async def menu(self, mensa_id: str, day: dt.date) -> Menu:
        """The menu of ``mensa_id`` on ``day``."""
        facilities = {parse.mensa(f).id: f for f in await self._facilities()}
        facility = facilities[mensa_id]
        monday = day - dt.timedelta(days=day.weekday())
        rotas = await self._fetcher.memo(f"eth-rotas:{monday}", lambda: self._rotas(monday))
        times = parse.day_lines(rotas, facility["facility-id"], day)
        dishes = parse.dishes(times, facility.get("facility-url") or "")
        mensa = parse.mensa(facility)
        return Menu(mensa=mensa, date=day, dishes=dishes, note=None if dishes else EMPTY)

    async def _facilities(self) -> list[dict[str, Any]]:
        data = await self._fetcher.json(f"{API}/facilities?{QUERY}&rs-first=0&rs-size=100")
        found = _array(data, "facility-array")
        return [f for f in found if f.get("publication-type-code") == MENUS]

    async def _rotas(self, monday: dt.date) -> list[dict[str, Any]]:
        rotas: list[dict[str, Any]] = []
        for page in range(MAX_PAGES):
            query = f"rs-first={page * PAGE}&rs-size={PAGE}&valid-after={monday}"
            url = f"{API}/weeklyrotas?{QUERY}&{query}"
            batch = _array(await self._fetcher.json(url), "weekly-rota-array")
            rotas.extend(batch)
            if len(batch) < PAGE:
                break
        return rotas


def _array(data: Any, key: str) -> list[dict[str, Any]]:  # noqa: ANN401 - untyped JSON
    found = data.get(key) if isinstance(data, dict) else None
    if not isinstance(found, list):
        msg = f"cookpit changed its format: no {key} in the response"
        raise SourceError(msg)
    return found
