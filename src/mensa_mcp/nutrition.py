"""Nutrition values from food2050 recipe stats and cookpit meals, in one shape."""

from __future__ import annotations

from typing import Any

from mensa_mcp.models import Nutrition

# Our field -> food2050 RecipeStatsModel field / cookpit meal field (both per 100 g).
FOOD2050 = {
    "energy_kcal": "energy", "protein_g": "protein", "fat_g": "fat",
    "saturated_fat_g": "saturatedFat", "carbohydrates_g": "carbohydrates", "sugar_g": "sugar",
    "fibre_g": "fibers", "salt_g": "salt",
}  # fmt: skip
COOKPIT = {
    "energy_kcal": "energy-outdated", "protein_g": "protein", "fat_g": "fat",
    "saturated_fat_g": "saturated-fatty-acids", "carbohydrates_g": "carbohydrates",
    "sugar_g": "sugar", "salt_g": "salt",
}  # fmt: skip


def number(value: Any) -> float | None:  # noqa: ANN401 - JSON value
    """``value`` as a rounded float, or None if it is missing or not a number."""
    try:
        return round(float(value), 1)
    except (TypeError, ValueError):
        return None


def from_food2050(stats: dict[str, Any] | None) -> Nutrition | None:
    """A food2050 ``RecipeStatsModel`` (dish detail page) as Nutrition."""
    if not stats or not stats.get("energy"):
        return None
    values = {
        ours: number((stats.get(theirs) or {}).get("amountPer100g"))
        for ours, theirs in FOOD2050.items()
    }
    return Nutrition(
        **values,
        serving_g=number((stats.get("servingWeight") or {}).get("amount")),
        serving_kcal=number(stats["energy"].get("amountTotal")),
    )


def from_cookpit(meal: dict[str, Any]) -> Nutrition | None:
    """A cookpit meal's nutrients as Nutrition; None when cookpit gives none (or only zeros)."""
    values = {ours: number(meal.get(theirs)) for ours, theirs in COOKPIT.items()}
    if not any(values.values()):
        return None
    return Nutrition(**values)
