"""Plain-text menus for the ChatGPT-style fetch tool."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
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
    ]
    return " | ".join(part for part in parts if part)


def menu_text(menu: Menu) -> str:
    """``menu`` as plain text, one dish per line."""
    head = f"{menu.mensa.name} ({menu.mensa.campus}), {menu.date.isoformat()}"
    if menu.mensa.location:
        head += f"\nWhere: {menu.mensa.location.where}"
    body = [dish_line(d) for d in menu.dishes] or [menu.note or ""]
    return "\n".join([head, *body])
