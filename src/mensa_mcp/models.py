"""What the tools return. Field names are stable: other servers may embed these tools."""

from __future__ import annotations

import datetime as dt  # noqa: TC003 - pydantic needs it at run time
from typing import Literal

from pydantic import BaseModel, Field

from mensa_mcp.hours import Hours  # noqa: TC001 - pydantic needs it at run time

Group = Literal["student", "staff", "external"]
Provider = Literal["uzh", "eth"]


class Location(BaseModel):
    """Where a canteen is, down to the room."""

    address: str = Field(description="Street address, e.g. 'Künstlergasse 10, 8001 Zürich'")
    lat: float | None = Field(default=None, description="Latitude (WGS84)")
    lon: float | None = Field(default=None, description="Longitude (WGS84)")
    building: str | None = Field(default=None, description="Building code, e.g. 'MEN', 'MM'")
    floor: str | None = Field(default=None, description="Floor as signposted, e.g. 'B'")
    room: str | None = None
    where: str = Field(description="How to find it, e.g. 'MM B 79, Leonhardstrasse 34'")
    map_url: str | None = Field(default=None, description="The university's plan of the room")


class Mensa(BaseModel):
    """A canteen, or one meal service of it (some serve lunch and dinner separately)."""

    id: str = Field(
        description="Pass this to get_menu, e.g. 'uzh:obere-mensa' or 'eth:mensa-polyterrasse'"
    )
    name: str
    provider: Provider
    campus: str = Field(description="zentrum, irchel, oerlikon, hoenggerberg, basel or other")
    url: str = Field(description="The operator's public page for this canteen")
    location: Location | None = None


class Price(BaseModel):
    """What one customer group pays."""

    group: Group
    amount: float
    currency: str = "CHF"


class Nutrition(BaseModel):
    """Nutrients per 100 g, as the operator publishes them; per serving where known."""

    energy_kcal: float | None = None
    protein_g: float | None = None
    fat_g: float | None = None
    saturated_fat_g: float | None = None
    carbohydrates_g: float | None = None
    sugar_g: float | None = None
    fibre_g: float | None = None
    salt_g: float | None = None
    serving_g: float | None = Field(default=None, description="Weight of one serving")
    serving_kcal: float | None = Field(default=None, description="Energy of one serving")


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
    climate: str | None = Field(default=None, description="food2050 climate rating: LOW to HIGH")
    co2_kg: float | None = Field(default=None, description="kg CO2-eq per serving (ETH)")
    eco_score: str | None = Field(default=None, description="ETH eco score, A+ (best) to E")
    balanced: bool | None = Field(default=None, description="food2050 balanced-plate rating")
    nutrition: Nutrition | None = None
    url: str | None = None


class Menu(BaseModel):
    """Everything one canteen serves on one day."""

    mensa: Mensa
    date: dt.date
    dishes: list[Dish]
    note: str | None = Field(default=None, description="Why the menu is empty, when it is")
    hours: Hours | None = Field(default=None, description="Opening hours that day")


class Hit(BaseModel):
    """A dish found by find_meal, with where and when it is served."""

    mensa: Mensa
    date: dt.date
    dish: Dish
