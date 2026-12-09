"""What the tools return. Field names are stable: other servers may embed these tools."""

from __future__ import annotations

import datetime as dt  # noqa: TC003 - pydantic needs it at run time
from typing import Literal

from pydantic import BaseModel, Field

Group = Literal["student", "staff", "external"]
Provider = Literal["uzh", "eth"]


class Mensa(BaseModel):
    """A canteen, or one meal service of it (some serve lunch and dinner separately)."""

    id: str = Field(
        description="Pass this to get_menu, e.g. 'uzh:obere-mensa' or 'eth:mensa-polyterrasse'"
    )
    name: str
    provider: Provider
    campus: str = Field(description="zentrum, irchel, oerlikon, hoenggerberg, basel or other")
    url: str = Field(description="The operator's public page for this canteen")


class Price(BaseModel):
    """What one customer group pays."""

    group: Group
    amount: float
    currency: str = "CHF"


class Dish(BaseModel):
    """One dish on one line (counter) of a menu."""

    line: str = Field(description="Counter or menu line, e.g. 'farm', 'GARDEN'")
    meal: str = Field(description="lunch or dinner")
    name: str
    description: str = ""
    vegan: bool = False
    vegetarian: bool = False
    allergens: list[str] = Field(default_factory=list, description="Shared vocabulary, see docs")
    prices: list[Price] = Field(default_factory=list)
    climate: str | None = Field(default=None, description="food2050 climate rating (UZH only)")
    url: str | None = None


class Menu(BaseModel):
    """Everything one canteen serves on one day."""

    mensa: Mensa
    date: dt.date
    dishes: list[Dish]
    note: str | None = Field(default=None, description="Why the menu is empty, when it is")


class Hit(BaseModel):
    """A dish found by find_meal, with where and when it is served."""

    mensa: Mensa
    date: dt.date
    dish: Dish
