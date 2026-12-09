"""Turn cookpit facilities and weekly rotas into canteens and dishes."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from mensa_mcp import locations
from mensa_mcp.allergens import from_cookpit, normalise
from mensa_mcp.models import Dish, Group, Mensa, Price
from mensa_mcp.nutrition import from_cookpit as from_cookpit_meal
from mensa_mcp.nutrition import number
from mensa_mcp.text import slug

if TYPE_CHECKING:
    import datetime as dt

_CAMPUS = re.compile(r"restaurants-and-cafeterias/([a-z]+)/")
_POSTCODES = {"8092": "zentrum", "8006": "zentrum", "8093": "hoenggerberg", "4056": "basel"}
_GROUPS: dict[str, tuple[Group, ...]] = {
    "students": ("student",), "internal": ("staff",), "external": ("external",),
    "internal & students": ("student", "staff"), "all visitors": ("student", "staff", "external"),
}  # fmt: skip
PLACEHOLDER = "novalue"  # cookpit's name for a dish not announced yet


def mensa(facility: dict[str, Any]) -> Mensa:
    """A cookpit facility as a canteen."""
    url = facility.get("facility-url") or ""
    found = _CAMPUS.search(url)
    postcode = (facility.get("address-line-3") or "")[:4]
    campus = found.group(1) if found else _POSTCODES.get(postcode, "other")
    name = facility["facility-name"]
    mensa_id = f"eth:{slug(name)}"
    location = locations.LOCATIONS.get(mensa_id) or locations.from_cookpit(facility)
    return Mensa(id=mensa_id, name=name, provider="eth", campus=campus, url=url, location=location)


def day_lines(rotas: list[dict[str, Any]], facility_id: int, day: dt.date) -> list[Any]:
    """The meal times served at ``facility_id`` on ``day``, from the narrowest matching rota."""
    iso = day.isoformat()
    matching = [
        rota for rota in rotas
        if rota["facility-id"] == facility_id and rota["valid-from"] <= iso <= rota["valid-to"]
    ]  # fmt: skip
    matching.sort(key=lambda rota: (rota["valid-to"], rota["valid-from"]))
    for rota in matching:
        for weekday in rota.get("day-of-week-array") or []:
            if weekday.get("day-of-week-code") == day.isoweekday():
                times = [
                    t
                    for h in weekday.get("opening-hour-array") or []
                    for t in h.get("meal-time-array") or []
                ]
                if any(t.get("line-array") for t in times):
                    return times
    return []


def dishes(meal_times: list[dict[str, Any]], url: str) -> list[Dish]:
    """Every announced dish of ``meal_times``."""
    found = []
    for meal_time in meal_times:
        for line in meal_time.get("line-array") or []:
            meal = line.get("meal") or {}
            if meal.get("name") and meal["name"] != PLACEHOLDER:
                found.append(
                    dish(line["name"].strip(), (meal_time.get("name") or "").lower(), meal, url)
                )
    return found


def dish(line: str, meal_time: str, meal: dict[str, Any], url: str) -> Dish:
    """One cookpit meal."""
    classes = {c.get("desc", "").lower() for c in meal.get("meal-class-array") or []}
    prices = [
        Price(group=group, amount=float(p["price"]))
        for p in meal.get("meal-price-array") or []
        for group in _GROUPS.get(p.get("customer-group-desc", ""), ())
    ]  # fmt: skip
    return Dish(
        line=line, meal=meal_time, name=meal["name"].strip(),
        description=meal.get("description") or "",
        vegan="vegan" in classes, vegetarian=bool(classes & {"vegan", "vegetarian"}),
        allergens=normalise([from_cookpit(a["desc"]) for a in meal.get("allergen-array") or []]),
        prices=prices, url=url or None, nutrition=from_cookpit_meal(meal),
        co2_kg=number(meal.get("carbon-dioxide-eq")) or None,
        eco_score=(meal.get("eco-score") or {}).get("desc-short"),
    )  # fmt: skip
