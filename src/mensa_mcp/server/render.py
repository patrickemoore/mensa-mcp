"""Plain-text menus for the ChatGPT-style fetch tool."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mensa_mcp.hours import Hours
    from mensa_mcp.models import Dish, Menu


def menu_id(menu: Menu) -> str:
    """The id that fetch takes for ``menu``: '<mensa id>@<date>'."""
    return f"{menu.mensa.id}@{menu.date.isoformat()}"


def dish_line(dish: Dish) -> str:
    """One dish on one line."""
    flags = "vegan" if dish.vegan else "vegetarian" if dish.vegetarian else ""
    prices = " / ".join(f"{p.group} {p.amount:.2f}" for p in dish.prices)
    parts = [
        f"[{dish.meal}] {dish.line}: {dish.name}",
        dish.description,
        flags,
        f"CHF {prices}" if prices else "",
        f"allergens: {', '.join(dish.allergens)}" if dish.allergens else "",
        f"{dish.nutrition.energy_kcal:.0f} kcal/100 g"
        if dish.nutrition and dish.nutrition.energy_kcal
        else "",
        f"climate {dish.climate}" if dish.climate else "",
        f"eco score {dish.eco_score}" if dish.eco_score else "",
    ]
    return " | ".join(part for part in parts if part)


def hours_line(hours: Hours) -> str:
    """'Open 11:00-14:00 (lunch)', 'Closed: Public holiday: ...' or 'Hours unknown'."""
    if hours.status == "closed":
        return f"Closed{': ' + hours.note if hours.note else ''}"
    if hours.status == "unknown":
        return "Hours unknown"
    times = ", ".join(
        f"{p.opens}-{p.closes}" + (f" ({p.label})" if p.label else "") for p in hours.periods
    )
    return f"Open {times}"


def menu_text(menu: Menu) -> str:
    """``menu`` as plain text, one dish per line."""
    head = f"{menu.mensa.name} ({menu.mensa.campus}), {menu.date.isoformat()}"
    if menu.mensa.location:
        head += f"\nWhere: {menu.mensa.location.where}"
    if menu.hours:
        head += f"\n{hours_line(menu.hours)}"
    body = [dish_line(d) for d in menu.dishes] or [menu.note or ""]
    return "\n".join([head, *body])
