"""nearest_mensa: canteens by straight-line distance, optionally only open ones."""

from __future__ import annotations

import asyncio
import math
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

from mensa_mcp.hours import Hours, at
from mensa_mcp.models import Mensa  # noqa: TC001 - pydantic needs it at run time

if TYPE_CHECKING:
    import datetime as dt

    from mensa_mcp.service import Mensas

EARTH_M = 6_371_000
MAX_LAT, MAX_LON = 90, 180


class Near(BaseModel):
    """A canteen, how far it is, and its hours."""

    mensa: Mensa
    distance_m: int = Field(description="Straight-line distance in metres")
    hours: Hours


class Nearest(BaseModel):
    """nearest_mensa's answer, nearest first."""

    mensas: list[Near]


def distance_m(lat: float, lon: float, other_lat: float, other_lon: float) -> int:
    """The great-circle distance between two points, in metres (haversine)."""
    p1, p2 = math.radians(lat), math.radians(other_lat)
    dp, dl = p2 - p1, math.radians(other_lon - lon)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * EARTH_M * math.asin(math.sqrt(a)))


def check(lat: float, lon: float) -> None:
    """Raise ValueError unless ``lat``/``lon`` are WGS84 coordinates."""
    if not (-MAX_LAT <= lat <= MAX_LAT and -MAX_LON <= lon <= MAX_LON):
        msg = f"{lat}, {lon} are not coordinates; give latitude and longitude in degrees"
        raise ValueError(msg)


def is_open(hours: Hours) -> bool:
    """Open at the asked time if there is one, otherwise open at some point that day."""
    return hours.is_open is True if hours.time else hours.status == "open"


async def nearest(  # noqa: PLR0913 - the tool's arguments
    service: Mensas, mensas: list[Mensa], lat: float, lon: float, *, day: dt.date,
    time: dt.time | None, open_only: bool, limit: int,
) -> Nearest:  # fmt: skip
    """The ``limit`` canteens nearest to ``lat``/``lon``, open ones only if ``open_only``."""
    check(lat, lon)
    by_distance = sorted(
        (
            (distance_m(lat, lon, m.location.lat, m.location.lon), m)
            for m in mensas
            if m.location and m.location.lat is not None and m.location.lon is not None
        ),
        key=lambda pair: pair[0],
    )
    hours = await asyncio.gather(*(service.hours_or_unknown(m, day) for _, m in by_distance))
    found = [
        Near(mensa=m, distance_m=d, hours=at(h, time))
        for (d, m), h in zip(by_distance, hours, strict=True)
    ]  # fmt: skip
    return Nearest(mensas=[n for n in found if is_open(n.hours) or not open_only][:limit])
