import respx
from fake_sources import DAY, SATURDAY

from mensa_mcp.fetch import Fetcher
from mensa_mcp.models import Dish
from mensa_mcp.uzh.provider import Uzh


def test_mensas_have_ids_and_pages() -> None:
    mensas = Uzh(Fetcher()).mensas()
    ids = [m.id for m in mensas]
    assert "uzh:obere-mensa" in ids
    assert "uzh:untere-mensa-dinner" in ids
    assert all(m.url.startswith("https://www.zfv.ch/") for m in mensas)


async def test_menu_with_prices(sources: respx.MockRouter) -> None:
    menu = await Uzh(Fetcher()).menu("uzh:obere-mensa", DAY)
    assert menu.dishes[0].name == "SEITAN BURRITO"
    assert menu.dishes[0].prices[0].amount == 6.1
    assert menu.note is None
    assert f"week={DAY.isocalendar().week}&year={DAY.year}" in str(sources.calls[0].request.url)


async def test_menu_without_prices(sources: respx.MockRouter) -> None:
    menu = await Uzh(Fetcher()).menu("uzh:mensa-irchel", DAY, with_prices=False)
    assert len(menu.dishes) == 7
    assert all(not d.prices for d in menu.dishes)
    assert sources.calls.call_count == 1


async def test_closed_day_has_a_note(sources: respx.MockRouter) -> None:
    assert sources is not None
    menu = await Uzh(Fetcher()).menu("uzh:obere-mensa", SATURDAY)
    assert menu.dishes == []
    assert menu.note is not None


async def test_dish_without_page_keeps_no_prices() -> None:
    dish = Dish(line="x", meal="lunch", name="y")
    assert await Uzh(Fetcher())._priced(dish) is dish  # noqa: SLF001
