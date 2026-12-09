from typing import Any

import pytest
from fake_sources import DAY
from fastmcp import Client
from fastmcp.exceptions import ToolError

from mensa_mcp.server.app import build_server
from mensa_mcp.service import Mensas


async def call(service: Mensas, tool: str, **arguments: Any) -> Any:  # noqa: ANN401
    async with Client(build_server(service)) as client:
        result = await client.call_tool(tool, arguments)
    return result.structured_content


async def test_tools_are_read_only(service: Mensas) -> None:
    async with Client(build_server(service)) as client:
        tools = await client.list_tools()
    assert {t.name for t in tools} == {
        "list_mensas", "get_menu", "get_week", "find_meal", "opening_hours", "nearest_mensa",
        "search", "fetch",
    }  # fmt: skip
    assert all(t.annotations and t.annotations.read_only_hint for t in tools)


async def test_list_mensas(service: Mensas) -> None:
    result = await call(service, "list_mensas", campus="zentrum", provider="eth")
    assert "eth:mensa-polyterrasse" in [m["id"] for m in result["result"]]


async def test_get_menu(service: Mensas) -> None:
    menu = await call(service, "get_menu", mensa="Obere Mensa", date=DAY.isoformat())
    assert menu["dishes"][0]["prices"][0] == {"group": "student", "amount": 6.1, "currency": "CHF"}


async def test_find_meal(service: Mensas) -> None:
    found = await call(service, "find_meal", date=str(DAY), campus="zentrum", provider="eth",
                       exclude_allergens=["milk"], max_price_student=9)  # fmt: skip
    assert found["hits"]
    assert all("milk" not in h["dish"]["allergens"] for h in found["hits"])


async def test_errors_reach_the_model(service: Mensas) -> None:
    with pytest.raises(ToolError, match="matches no canteens"):
        await call(service, "get_menu", mensa="pizza hut")
    with pytest.raises(ToolError, match="not a date"):
        await call(service, "get_menu", mensa="obere mensa", date="someday")


async def test_get_week(service: Mensas) -> None:
    week = (await call(service, "get_week", mensa="Polyterrasse", date=str(DAY)))["result"]
    assert [m["date"] for m in week][2] == str(DAY)
    assert len(week) == 7
    assert week[2]["hours"]["status"] == "open"
    assert week[5]["hours"]["status"] == "closed"


async def test_opening_hours(service: Mensas) -> None:
    one = await call(service, "opening_hours", mensa="obere mensa", date=str(DAY), time="12:00")
    assert one["result"][0]["is_open"] is True
    zentrum = await call(service, "opening_hours", date=str(DAY), campus="zentrum")
    assert len(zentrum["result"]) > 1


async def test_nearest_mensa(service: Mensas) -> None:
    found = await call(service, "nearest_mensa", lat=47.3762, lon=8.5467, date=str(DAY),
                       time="12:00", provider="eth", limit=2)  # fmt: skip
    ids = [n["mensa"]["id"] for n in found["mensas"]]
    assert ids[0] == "eth:mensa-polyterrasse"
    assert len(ids) <= 2


async def test_every_tool_has_a_title(service: Mensas) -> None:
    async with Client(build_server(service)) as client:
        tools = await client.list_tools()
    assert all(t.title and t.annotations and t.annotations.title == t.title for t in tools)
    assert all(t.annotations and t.annotations.destructive_hint is False for t in tools)
