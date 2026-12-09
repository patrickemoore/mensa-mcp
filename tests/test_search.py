from fake_sources import DAY

from mensa_mcp.models import Dish, Price
from mensa_mcp.search import Filters, find
from mensa_mcp.service import Mensas

CHEAP = Dish(line="farm", meal="lunch", name="Curry", vegan=True, vegetarian=True,
             allergens=["soy"], prices=[Price(group="student", amount=6.1)])  # fmt: skip


def test_filters() -> None:
    assert Filters().match(CHEAP)
    assert Filters(vegan=True, vegetarian=True, query="curr").match(CHEAP)
    assert not Filters(exclude_allergens=["Soya"]).match(CHEAP)
    assert Filters(max_price_student=7).match(CHEAP)
    assert not Filters(max_price_student=6).match(CHEAP)
    assert not Filters(max_price_student=99).match(Dish(line="", meal="", name="no price"))
    assert not Filters(vegan=True).match(Dish(line="", meal="", name="meat"))
    assert not Filters(vegetarian=True).match(Dish(line="", meal="", name="meat"))


async def test_find_across_providers(service: Mensas) -> None:
    mensas = [await service.resolve(n) for n in ("mensa-irchel", "polyterrasse", "the yard")]
    found = await find(service, mensas, DAY, Filters(vegan=True))
    assert {h.mensa.id for h in found.hits} == {"uzh:mensa-irchel", "eth:mensa-polyterrasse"}
    assert all(h.dish.vegan for h in found.hits)
    (missing,) = found.unavailable
    assert missing.startswith("uzh:the-yard: could not read app.food2050.ch: Client error '404")


async def test_price_filter_fetches_uzh_prices(service: Mensas) -> None:
    mensas = [await service.resolve("obere mensa")]
    found = await find(service, mensas, DAY, Filters(max_price_student=6.5))
    assert len(found.hits) == 3  # the recorded detail page answers for every dish
    assert all(h.dish.prices for h in found.hits)
    none = await find(service, mensas, DAY, Filters(max_price_student=6.5, query="nothing"))
    assert none.hits == []
