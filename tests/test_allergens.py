from mensa_mcp.allergens import from_cookpit, from_food2050, normalise


def test_food2050_ids() -> None:
    ids = ["cerealsContainingGluten", "wheat", "almond", "soybeans", "milk", "Unknown"]
    assert [from_food2050(i) for i in ids] == ["gluten", "gluten", "nuts", "soy", "milk", "unknown"]


def test_cookpit_descriptions() -> None:
    descs = ["gluten wheat", "milk, lactose", "peanuts", "nuts", "soya", "sulfites", "Other"]
    assert [from_cookpit(d) for d in descs] == [
        "gluten", "milk", "peanuts", "nuts", "soy", "sulphites", "other"
    ]  # fmt: skip


def test_normalise_orders_and_dedupes() -> None:
    assert normalise(["zinc", "milk", "gluten", "milk", "apple"]) == [
        "gluten",
        "milk",
        "apple",
        "zinc",
    ]
