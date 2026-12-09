"""One allergen vocabulary for both providers: the 14 allergens EU and Swiss law name.

Values: gluten, crustaceans, eggs, fish, peanuts, soy, milk, nuts, celery, mustard, sesame,
sulphites, lupin, molluscs. Anything else is passed through in lower case.
"""

from __future__ import annotations

ALLERGENS = (
    "gluten", "crustaceans", "eggs", "fish", "peanuts", "soy", "milk",
    "nuts", "celery", "mustard", "sesame", "sulphites", "lupin", "molluscs",
)  # fmt: skip

# food2050 externalId values that are not already one of ours. Cereals and tree nuts are
# also listed one by one; they fold into gluten and nuts.
_FOOD2050 = {
    "cerealsContainingGluten": "gluten", "soybeans": "soy", "sesameSeeds": "sesame",
    "sulphurDioxideAndSulphites": "sulphites",
    **dict.fromkeys(("wheat", "rye", "barley", "oats", "spelt", "kamut"), "gluten"),
    **dict.fromkeys(
        ("almond", "hazelnut", "walnut", "cashew", "pecan", "brazilNut", "pistachio", "macadamia"),
        "nuts",
    ),
}  # fmt: skip
# Word stems in cookpit's English descriptions ("gluten wheat", "milk, lactose", "soya").
_STEMS = (
    ("peanut", "peanuts"), ("gluten", "gluten"), ("crustacean", "crustaceans"),
    ("egg", "eggs"), ("fish", "fish"), ("soy", "soy"), ("milk", "milk"), ("lactose", "milk"),
    ("nut", "nuts"), ("celery", "celery"), ("mustard", "mustard"), ("sesame", "sesame"),
    ("sulph", "sulphites"), ("sulf", "sulphites"), ("lupin", "lupin"), ("mollus", "molluscs"),
)  # fmt: skip


def from_food2050(external_id: str) -> str:
    """Our name for a food2050 allergen ``externalId``."""
    return _FOOD2050.get(external_id, external_id.lower())


def from_cookpit(description: str) -> str:
    """Our name for a cookpit allergen description."""
    text = description.lower()
    return next((name for stem, name in _STEMS if stem in text), text)


def normalise(names: list[str]) -> list[str]:
    """``names`` without duplicates, known allergens first in the order above."""
    unique = dict.fromkeys(names)
    known = [name for name in ALLERGENS if name in unique]
    return known + sorted(name for name in unique if name not in ALLERGENS)
