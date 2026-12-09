"""UZH canteens with a food2050 menu, listed in outlets.json.

scripts/discover_uzh.py finds them (last run Dec 2026); the Live workflow fails when the list
drifts. Paths are canonical food2050 week pages without the language prefix. Lichthof,
Uniturm, Cafe Complet, Irchel Bar and Restaurant Forum publish no menu, so they are left out.
"""

from __future__ import annotations

import json
from importlib.resources import files
from typing import NamedTuple

BASE = "https://app.food2050.ch"
ZFV = "https://www.zfv.ch/de/essen-gehen/"


class Outlet(NamedTuple):
    """One menu page: a canteen's lunch or dinner service."""

    key: str
    name: str
    campus: str
    path: str
    zfv: str
    meal: str = "lunch"


def load() -> tuple[Outlet, ...]:
    """Every outlet in outlets.json."""
    rows = json.loads(files(__package__).joinpath("outlets.json").read_text("utf-8"))
    return tuple(Outlet(**row) for row in rows)


OUTLETS = load()
