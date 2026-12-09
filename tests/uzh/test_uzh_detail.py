from fake_sources import fixture, flight_html

from mensa_mcp.uzh import detail


def test_prices_by_group() -> None:
    prices, _ = detail.read(fixture("food_detail.html"))
    assert [(p.group, p.amount) for p in prices] == [
        ("student", 6.1), ("staff", 9.0), ("external", 13.0)
    ]  # fmt: skip


def test_price_group_names() -> None:
    names = ["Studierende", "Mitarbeitende", "Employees", "Gäste", ""]
    groups = [detail._group(n) for n in names]  # noqa: SLF001
    assert groups == ["student", "staff", "staff", "external", "external"]


def test_nutrition_per_100g_and_serving() -> None:
    _, nutrition = detail.read(fixture("food_detail.html"))
    assert nutrition is not None
    assert (nutrition.energy_kcal, nutrition.protein_g, nutrition.fibre_g) == (149.0, 6.9, 2.3)
    assert (nutrition.serving_g, nutrition.serving_kcal) == (625.0, 931.2)


def test_no_nutrition_without_stats() -> None:
    assert detail.read(flight_html('0:{"a":1}')) == ([], None)
