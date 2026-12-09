"""Where each canteen is: coordinates, address and room, from locations.json.

UZH rooms and building coordinates come from the UZH building plans (plaene.uzh.ch),
addresses from zfv.ch. ETH rooms, coordinates and addresses come from the canteen pages and
room locator on ethz.ch and from cookpit. docs/sources.md lists them; last checked Dec 2026.
"""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

from mensa_mcp.models import Location


def _load() -> dict[str, Location]:
    rows = json.loads(files(__package__).joinpath("locations.json").read_text("utf-8"))
    return {mensa_id: located(**row) for mensa_id, row in rows.items()}


def located(**row: Any) -> Location:  # noqa: ANN401 - JSON fields
    """A Location whose ``where`` reads like a room sign: 'MEN A 15, Künstlergasse 10'."""
    code = " ".join(row.get(k) or "" for k in ("building", "floor", "room")).strip()
    where = ", ".join(
        part for part in (code, row["address"].split(",")[0], row.get("note")) if part
    )
    return Location(where=where, **{k: v for k, v in row.items() if k != "note"})


def from_cookpit(facility: dict[str, Any]) -> Location | None:
    """A rough Location for an ETH facility missing from locations.json: no coordinates."""
    street = (facility.get("address-line-2") or "").replace("\u200b", "").strip()
    if not street:
        return None
    town = (facility.get("address-line-3") or "").strip()
    address = f"{street}, {town}" if town else street
    return located(address=address, building=facility.get("building"), floor=facility.get("floor"))


LOCATIONS = _load()
