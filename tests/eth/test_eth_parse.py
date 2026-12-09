import datetime as dt
import json

from fake_sources import DAY, SUNDAY, fixture

from mensa_mcp.eth import parse

ROTAS = json.loads(fixture("eth_rotas.json"))["weekly-rota-array"]
FACILITIES = {
    f["facility-id"]: f for f in json.loads(fixture("eth_facilities.json"))["facility-array"]
}


def test_mensa_campus_from_page_or_postcode() -> None:
    assert parse.mensa(FACILITIES[9]).model_dump(exclude={"location"}) == {
        "id": "eth:mensa-polyterrasse", "name": "Mensa Polyterrasse", "provider": "eth",
        "campus": "zentrum", "url": FACILITIES[9]["facility-url"],
    }  # fmt: skip
    assert parse.mensa(FACILITIES[15]).campus == "hoenggerberg"  # bellavista-ethz.ch, 8093
    assert parse.mensa({"facility-name": "X", "address-line-3": "3000 Bern"}).campus == "other"


def test_lines_of_a_day() -> None:
    times = parse.day_lines(ROTAS, 9, DAY)
    assert [t["name"] for t in times] == ["Lunch", "Dinner"]
    assert parse.day_lines(ROTAS, 9, SUNDAY) == []
    assert parse.day_lines(ROTAS, 9, DAY + dt.timedelta(days=90)) == []  # no rota yet


def test_dishes_of_a_day() -> None:
    dishes = parse.dishes(parse.day_lines(ROTAS, 9, DAY), "https://ethz.ch/x")
    raclette = dishes[0]
    assert (raclette.line, raclette.meal, raclette.name) == ("LOCAL", "lunch", "Raclette")
    assert (raclette.vegan, raclette.vegetarian) == (False, True)
    assert raclette.allergens == ["milk", "mustard", "sulphites"]
    assert [(p.group, p.amount) for p in raclette.prices] == [
        ("student", 10.5), ("staff", 12.5), ("external", 16.5)
    ]  # fmt: skip
    assert {d.meal for d in dishes} == {"lunch", "dinner"}


def test_placeholders_and_shared_prices() -> None:
    times = [{"name": "Lunch", "line-array": [
        {"name": "A", "meal": {"name": "novalue"}},
        {"name": "B", "meal": None},
        {"name": " C ", "meal": {"name": " Soup ", "meal-class-array": [{"desc": "Vegan"}],
         "meal-price-array": [{"price": 5, "customer-group-desc": "all visitors"},
                              {"price": 4, "customer-group-desc": "internal & students"},
                              {"price": 1, "customer-group-desc": "unknown"}]}},
    ]}]  # fmt: skip
    (soup,) = parse.dishes(times, "")
    assert (soup.line, soup.name, soup.vegan, soup.vegetarian, soup.url) == (
        "C",
        "Soup",
        True,
        True,
        None,
    )
    assert [p.group for p in soup.prices] == ["student", "staff", "external", "student", "staff"]


def test_dish_nutrition_and_climate() -> None:
    meal = {
        "name": "Dal", "energy-outdated": "169", "fat": "6.2", "saturated-fatty-acids": "2.4",
        "carbohydrates": "22", "sugar": "2.1", "carbon-dioxide-eq": "0.50",
        "eco-score": {"desc-short": "A-"},
    }  # fmt: skip
    dal = parse.dish("Green", "lunch", meal, "")
    assert (dal.co2_kg, dal.eco_score) == (0.5, "A-")
    assert dal.nutrition is not None
    found = dal.nutrition
    assert (found.energy_kcal, found.fat_g, found.saturated_fat_g) == (169.0, 6.2, 2.4)
    assert (found.carbohydrates_g, found.sugar_g) == (22.0, 2.1)
    assert parse.dish("Green", "lunch", {"name": "Bread"}, "").co2_kg is None
