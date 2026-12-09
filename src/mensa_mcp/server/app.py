"""Build the FastMCP server, or add the tools to another one (such as olat-mcp)."""

from __future__ import annotations

from fastmcp import FastMCP

from mensa_mcp import __version__
from mensa_mcp.server.tools import fetch, find_meal, get_menu, list_mensas, search
from mensa_mcp.service import Mensas

INSTRUCTIONS = """\
What's for lunch at University of Zurich (UZH) and ETH Zurich canteens.

list_mensas lists canteens; get_menu gives one canteen's dishes for a day; find_meal searches
every canteen with filters (vegan, allergens, student price). Dates default to today in Zurich.
Prices are CHF for students, staff and external guests. Allergens use one vocabulary for both
universities: gluten, crustaceans, eggs, fish, peanuts, soy, milk, nuts, celery, mustard,
sesame, sulphites, lupin, molluscs. Allergen data comes from the operators; tell users with
allergies to confirm at the counter.
"""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}
TOOLS = (list_mensas, get_menu, find_meal, search, fetch)


def register(server: FastMCP, service: Mensas | None = None) -> None:
    """Add every mensa tool to ``server``; olat-mcp can call this to include them."""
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
