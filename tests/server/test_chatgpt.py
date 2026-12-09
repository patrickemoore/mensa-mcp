from typing import Any

import pytest
from fake_sources import DAY
from fastmcp import Client

from mensa_mcp.server.app import build_server
from mensa_mcp.server.render import dish_line
from mensa_mcp.service import Mensas


async def call(service: Mensas, tool: str, **arguments: Any) -> Any:  # noqa: ANN401
    async with Client(build_server(service)) as client:
        result = await client.call_tool(tool, arguments)
    return result.structured_content


async def test_search_by_canteen_and_dish(service: Mensas, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("mensa_mcp.server.tools.search.today", lambda: DAY)
    found = await call(service, "search", query="Polyterrasse")
    assert found["results"][0]["id"] == "eth:mensa-polyterrasse@2026-12-09"
    dishes = await call(service, "search", query="raclette")
    assert any(r["title"].endswith("Raclette") for r in dishes["results"])


async def test_fetch(service: Mensas) -> None:
    document = await call(service, "fetch", id="uzh:obere-mensa@2026-12-09")
    assert document["id"] == "uzh:obere-mensa@2026-12-09"
    assert document["metadata"] == {"provider": "uzh", "campus": "zentrum"}
    assert "SEITAN BURRITO" in document["text"]
    closed = await call(service, "fetch", id="polyterrasse@2026-12-13")
    assert "No menu published" in closed["text"]


def test_dish_line_flags() -> None:
    from mensa_mcp.models import Dish  # noqa: PLC0415

    assert (
        dish_line(Dish(line="l", meal="lunch", name="n", vegetarian=True))
        == "[lunch] l: n | vegetarian"
    )
    assert dish_line(Dish(line="l", meal="lunch", name="n")) == "[lunch] l: n"
