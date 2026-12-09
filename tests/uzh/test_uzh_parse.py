import datetime as dt

import pytest
from fake_sources import DAY, MONDAY, fixture, flight_html

from mensa_mcp.errors import SourceError
from mensa_mcp.uzh import parse


def test_week_reads_every_day() -> None:
    days = parse.week(fixture("food_obere_mensa.html"), "lunch")
    assert list(days)[:2] == [str(MONDAY), str(MONDAY + dt.timedelta(days=1))]
    assert [len(d) for d in days.values()] == [3, 3, 3, 3, 3, 0, 0]


def test_dish_fields() -> None:
    burrito = parse.week(fixture("food_obere_mensa.html"), "lunch")[str(DAY)][0]
    assert burrito.name == "SEITAN BURRITO"
    assert burrito.line == "farm"
    assert (burrito.vegan, burrito.vegetarian) == (True, True)
    assert burrito.allergens == ["gluten", "sulphites"]
    assert burrito.climate == "LOW"
    assert burrito.url is not None
    assert burrito.url.startswith("https://app.food2050.ch/en/zfv/")


def test_dish_with_missing_fields() -> None:
    dish = parse.dish({"category": None, "served": None}, "dinner")
    assert (dish.name, dish.line, dish.meal, dish.url, dish.climate) == (
        "",
        "",
        "dinner",
        None,
        None,
    )


def test_vegetarian_only() -> None:
    dish = parse.dish({"served": {"isVegan": None, "isVegetarian": True}}, "lunch")
    assert (dish.vegan, dish.vegetarian) == (False, True)


@pytest.mark.parametrize(
    "html",
    [flight_html('1:{"x":1}'), flight_html('1:{"__typename":"Outlet","menuChannel":null}')],
)
def test_week_fails_loudly_without_menu_data(html: str) -> None:
    with pytest.raises(SourceError, match="changed its page format"):
        parse.week(html, "lunch")


def test_prices_by_group() -> None:
    prices = parse.prices(fixture("food_detail.html"))
    assert [(p.group, p.amount) for p in prices] == [
        ("student", 6.1), ("staff", 9.0), ("external", 13.0)
    ]  # fmt: skip


def test_price_group_names() -> None:
    names = ["Studierende", "Mitarbeitende", "Employees", "Gäste", ""]
    assert [parse._group(n) for n in names] == ["student", "staff", "staff", "external", "external"]  # noqa: SLF001
