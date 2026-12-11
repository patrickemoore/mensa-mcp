import httpx
import pytest
from fastmcp import Client
from http_server import serve

pytestmark = pytest.mark.e2e


async def test_the_command_serves_mcp_over_http() -> None:
    with serve() as url:
        async with Client(url) as client:
            tools = await client.list_tools()
    assert "get_menu" in {tool.name for tool in tools}


def test_the_server_has_a_favicon() -> None:
    with serve() as url:
        base = url.removesuffix("/mcp")
        favicon = httpx.get(f"{base}/favicon.ico")
        icon = httpx.get(f"{base}/icon.svg")
    assert favicon.status_code == 200
    assert favicon.headers["content-type"] == "image/png"
    assert icon.content.startswith(b"<svg")
