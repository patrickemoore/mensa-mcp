import datetime as dt

import pytest
import respx
from fake_sources import COOKPIT, DAY, MONDAY, SUNDAY

from mensa_mcp.errors import SourceError
from mensa_mcp.eth.provider import Eth
from mensa_mcp.fetch import Fetcher


async def test_only_canteens_with_menus(sources: respx.MockRouter) -> None:
    assert sources is not None
    ids = [m.id for m in await Eth(Fetcher()).mensas()]
    assert "eth:mensa-polyterrasse" in ids
    assert "eth:bellavista" not in ids  # opening hours only
    assert len(ids) == 15


async def test_menu(sources: respx.MockRouter) -> None:
    menu = await Eth(Fetcher()).menu("eth:mensa-polyterrasse", DAY)
    assert menu.dishes[0].name == "Raclette"
    assert menu.note is None
    rotas = [c for c in sources.calls if "weeklyrotas" in str(c.request.url)]
    assert f"valid-after={MONDAY}" in str(rotas[0].request.url)


async def test_empty_day(sources: respx.MockRouter) -> None:
    assert sources is not None
    menu = await Eth(Fetcher()).menu("eth:mensa-polyterrasse", SUNDAY)
    assert menu.dishes == []
    assert menu.note is not None


async def test_pages_through_rotas() -> None:
    rota = {"facility-id": 1, "valid-from": "2026-01-01", "valid-to": "2026-01-02"}
    with respx.mock() as router:
        router.get(url__regex=r".*rs-first=0&.*").respond(json={"weekly-rota-array": [rota] * 50})
        router.get(url__regex=r".*rs-first=50&.*").respond(json={"weekly-rota-array": [rota]})
        rotas = await Eth(Fetcher())._rotas(dt.date(2026, 1, 1))  # noqa: SLF001
    assert len(rotas) == 51


async def test_unexpected_format() -> None:
    with respx.mock() as router:
        router.get(url__startswith=f"{COOKPIT}/facilities").respond(json={"error": "x"})
        with pytest.raises(SourceError, match="no facility-array"):
            await Eth(Fetcher()).mensas()


async def test_stops_after_max_pages() -> None:
    rota = {"facility-id": 1, "valid-from": "2026-01-01", "valid-to": "2026-01-02"}
    with respx.mock() as router:
        route = router.get(url__startswith=COOKPIT).respond(json={"weekly-rota-array": [rota] * 50})
        await Eth(Fetcher())._rotas(dt.date(2026, 1, 1))  # noqa: SLF001
    assert route.call_count == 10
