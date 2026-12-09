"""Read a food2050 dish detail page: prices per customer group and nutrition."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from mensa_mcp import nutrition
from mensa_mcp.models import Group, Price
from mensa_mcp.uzh import flight

if TYPE_CHECKING:
    from mensa_mcp.models import Nutrition

# Price category names in food2050's English and German pages, by word stem.
_GROUPS: tuple[tuple[str, Group], ...] = (
    ("stud", "student"), ("staff", "staff"), ("employ", "staff"), ("mitarb", "staff"),
)  # fmt: skip


def read(html: str) -> tuple[list[Price], Nutrition | None]:
    """The prices and nutrition on a dish's detail page."""
    table = flight.rows(html)
    return prices(table), nutrition.from_food2050(flight.find(table, "RecipeStatsModel"))


def prices(table: dict[str, Any]) -> list[Price]:
    """The prices in a detail page's payload, one per customer group."""
    found: dict[Group, Price] = {}
    for price in flight.find_all(table, "ResolvedPrice"):
        group = _group((price.get("priceCategory") or {}).get("name") or "")
        found.setdefault(
            group, Price(group=group, amount=float(price["amount"]), currency=price["currency"])
        )
    return list(found.values())


def _group(name: str) -> Group:
    lower = name.lower()
    return next((group for stem, group in _GROUPS if stem in lower), "external")
