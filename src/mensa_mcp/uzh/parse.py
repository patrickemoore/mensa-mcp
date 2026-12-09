"""Turn food2050 pages into dishes and prices."""

from __future__ import annotations

from typing import Any
from urllib.parse import urljoin

from mensa_mcp.allergens import from_food2050, normalise
from mensa_mcp.errors import SourceError
from mensa_mcp.models import Dish, Group, Price
from mensa_mcp.uzh import flight
from mensa_mcp.uzh.outlets import BASE

# Price category names in food2050's English and German pages, by word stem.
_GROUPS: tuple[tuple[str, Group], ...] = (
    ("stud", "student"), ("staff", "staff"), ("employ", "staff"), ("mitarb", "staff"),
)  # fmt: skip


def week(html: str, meal: str) -> dict[str, list[Dish]]:
    """The dishes on a week page by ISO date. Raises SourceError if the page has no menu data."""
    outlet = flight.find(flight.rows(html), "Outlet")
    try:
        daily = outlet["menuChannel"]["calendar"]["week"]["daily"] if outlet else None
    except (KeyError, TypeError):
        daily = None
    if not isinstance(daily, list):
        msg = "food2050 changed its page format: no weekly menu found"
        raise SourceError(msg)
    return {
        day["from"]["dateLocal"][:10]: [dish(i, meal) for i in day["menuItems"]] for day in daily
    }


def dish(item: dict[str, Any], meal: str) -> Dish:
    """One food2050 ``OutletMenuItemDish``."""
    served = item.get("served") or {}
    vegan = served.get("isVegan") is True
    stats = served.get("stats") or {}
    return Dish(
        line=(item.get("category") or {}).get("name") or "",
        meal=meal,
        name=served.get("name") or "",
        description=served.get("description") or "",
        vegan=vegan,
        vegetarian=vegan or served.get("isVegetarian") is True,
        allergens=normalise(
            [from_food2050(a["externalId"]) for a in served.get("allergens") or []]
        ),
        climate=(stats.get("legacyClimateImpact") or {}).get("rating"),
        url=urljoin(BASE, item["detailUrl"]) if item.get("detailUrl") else None,
    )


def prices(html: str) -> list[Price]:
    """The prices on a dish's detail page, one per customer group."""
    found: dict[Group, Price] = {}
    for price in flight.find_all(flight.rows(html), "ResolvedPrice"):
        group = _group((price.get("priceCategory") or {}).get("name") or "")
        found.setdefault(
            group, Price(group=group, amount=float(price["amount"]), currency=price["currency"])
        )
    return list(found.values())


def _group(name: str) -> Group:
    lower = name.lower()
    return next((group for stem, group in _GROUPS if stem in lower), "external")
