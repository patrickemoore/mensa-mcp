import pytest
import respx
from fake_sources import DAY, failing

from mensa_mcp.errors import UnknownMensaError
from mensa_mcp.service import Mensas
from mensa_mcp.uzh.outlets import OUTLETS
from mensa_mcp.uzh.provider import mensa


async def test_list_filters(service: Mensas) -> None:
    everything = await service.list()
    assert {m.provider for m in everything} == {"uzh", "eth"}
    irchel = await service.list(campus="Irchel")
    assert irchel
    assert all(m.campus == "irchel" for m in irchel)
    assert {m.provider for m in await service.list(provider=" ETH ")} == {"eth"}
    assert [m.id for m in await service.list(campus="Hönggerberg", provider="uzh")] == []


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("uzh:obere-mensa", "uzh:obere-mensa"),
        ("Mensa Polyterrasse", "eth:mensa-polyterrasse"),
        ("polyterrasse", "eth:mensa-polyterrasse"),
        ("obere mensa", "uzh:obere-mensa"),
        ("untere-mensa", "uzh:untere-mensa"),
        ("food&lab", "eth:food-lab"),
    ],
)
async def test_resolve(service: Mensas, name: str, expected: str) -> None:
    assert (await service.resolve(name)).id == expected


@pytest.mark.parametrize(("name", "word"), [("mensa", "several"), ("pizza hut", "no")])
async def test_resolve_explains_misses(service: Mensas, name: str, word: str) -> None:
    with pytest.raises(UnknownMensaError, match=f"matches {word} canteens"):
        await service.resolve(name)


async def test_menu_routes_by_provider(service: Mensas) -> None:
    uzh = await service.menu(await service.resolve("obere mensa"), DAY, with_prices=False)
    eth = await service.menu(await service.resolve("polyterrasse"), DAY)
    assert uzh.dishes[0].name == "SEITAN BURRITO"
    assert eth.dishes[0].name == "Raclette"


async def test_hours_unknown_when_source_fails() -> None:
    with respx.mock() as router:
        failing(router)
        service = Mensas()
        hours = await service.hours_or_unknown(mensa(OUTLETS[0]), DAY)
    assert hours.status == "unknown"
    assert "could not read www.zfv.ch" in (hours.note or "")
