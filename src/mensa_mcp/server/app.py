"""Build the FastMCP server."""

from __future__ import annotations

from fastmcp import FastMCP

from mensa_mcp import __version__
from mensa_mcp.server.tools import (
    fetch,
    find_meal,
    get_menu,
    get_week,
    list_mensas,
    nearest_mensa,
    opening_hours,
    search,
)
from mensa_mcp.service import Mensas

INSTRUCTIONS = """\
What's for lunch at University of Zurich (UZH) and ETH Zurich canteens.

list_mensas lists canteens; get_menu gives one canteen's dishes and hours for a day, get_week
for Monday to Sunday; find_meal searches every canteen with filters (vegan, allergens, student
price). opening_hours says when canteens are open or closed (holidays, semester breaks), and
nearest_mensa finds the closest open ones to a latitude/longitude. Dates and times default to
now in Zurich. Each canteen has a campus and a location: address, coordinates and room.
Dishes carry nutrition per 100 g and climate ratings where the operator publishes them.
Prices are CHF for students, staff and external guests. Allergens use one vocabulary for both
universities: gluten, crustaceans, eggs, fish, peanuts, soy, milk, nuts, celery, mustard,
sesame, sulphites, lupin, molluscs. Allergen data comes from the operators; tell users with
allergies to confirm at the counter.
"""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}
TOOLS = (list_mensas, get_menu, get_week, find_meal, opening_hours, nearest_mensa, search, fetch)


def register(server: FastMCP, service: Mensas | None = None) -> None:
    """Add every mensa tool to ``server``."""
    service = service or Mensas()
    for module in TOOLS:
        server.tool(module.tool(service), annotations=READ_ONLY)


def build_server(service: Mensas | None = None) -> FastMCP:
    """A server with only the mensa tools."""
    server = FastMCP(
        "Mensa", instructions=INSTRUCTIONS, version=__version__, mask_error_details=True
    )
    register(server, service)
    return server
