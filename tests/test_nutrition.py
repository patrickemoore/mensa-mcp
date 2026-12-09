from mensa_mcp import nutrition


def test_cookpit_values_per_100g() -> None:
    meal = {"energy": "509", "energy-outdated": "122", "protein": "6.0", "salt": "0.51"}
    found = nutrition.from_cookpit(meal)
    assert found is not None
    assert (found.energy_kcal, found.protein_g, found.salt_g, found.fibre_g) == (
        122.0, 6.0, 0.5, None
    )  # fmt: skip


def test_cookpit_zeros_mean_no_data() -> None:
    assert nutrition.from_cookpit({"energy-outdated": "0.0", "protein": "0.0"}) is None
    assert nutrition.from_cookpit({}) is None


def test_food2050_without_energy() -> None:
    assert nutrition.from_food2050(None) is None
    assert nutrition.from_food2050({"energy": None}) is None


def test_number() -> None:
    assert (nutrition.number("1.26"), nutrition.number(None), nutrition.number("n/a")) == (
        1.3, None, None
    )  # fmt: skip
