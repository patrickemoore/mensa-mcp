"""The real ``mensa-mcp --http`` server, driven by a real MCP client against the live sources.

Starts the command on a free port (or uses ``MENSA_MCP_URL``, e.g. a deployed server) and
calls every tool over streamable HTTP, as Claude or ChatGPT would.
"""

import os
from collections.abc import AsyncIterator, Iterator
from typing import Any

import pytest
from fastmcp import Client
from http_server import serve

from mensa_mcp.dates import today

pytestmark = pytest.mark.live
TOOLS = {
    "list_mensas", "get_menu", "get_week", "find_meal", "opening_hours", "nearest_mensa",
    "search", "fetch",
}  # fmt: skip


@pytest.fixture(scope="module")
def url() -> Iterator[str]:
    if deployed := os.environ.get("MENSA_MCP_URL"):
        yield deployed
        return
    with serve() as local:
        yield local


@pytest.fixture
async def client(url: str) -> AsyncIterator[Client[Any]]:
    async with Client(url, timeout=120) as connected:
        yield connected


async def call(client: Client[Any], tool: str, **arguments: Any) -> Any:  # noqa: ANN401
    return (await client.call_tool(tool, arguments)).structured_content


async def test_tools_are_listed(client: Client[Any]) -> None:
    tools = await client.list_tools()
    assert {tool.name for tool in tools} == TOOLS


async def test_list_mensas_covers_both_universities(client: Client[Any]) -> None:
    mensas = (await call(client, "list_mensas"))["result"]
    assert {m["provider"] for m in mensas} == {"uzh", "eth"}


async def test_get_menu_for_each_university(client: Client[Any]) -> None:
    for name in ("Obere Mensa", "Polyterrasse"):
        menu = await call(client, "get_menu", mensa=name, date=today().isoformat())
        assert menu["mensa"]["name"]
        assert menu["dishes"] or menu["note"]


async def test_find_meal(client: Client[Any]) -> None:
    found = await call(client, "find_meal", date=today().isoformat(), vegetarian=True)
    assert all(h["dish"]["vegetarian"] or h["dish"]["vegan"] for h in found["hits"])


async def test_search_then_fetch(client: Client[Any]) -> None:
    results = (await call(client, "search", query="Polyterrasse"))["results"]
    assert results, "search found no canteen called Polyterrasse"
    document = await call(client, "fetch", id=results[0]["id"])
    assert document["id"] == results[0]["id"]
    assert document["text"]


async def test_week_hours_and_nearest(client: Client[Any]) -> None:
    week = (await call(client, "get_week", mensa="Polyterrasse"))["result"]
    assert len(week) == 7
    hours = (await call(client, "opening_hours", provider="eth"))["result"]
    assert all(h["status"] in {"open", "closed", "unknown"} for h in hours)
    near = await call(client, "nearest_mensa", lat=47.3763, lon=8.5477, open_only=False)
    assert near["mensas"][0]["distance_m"] < 1000
