from fastmcp import Client
from http_server import serve


async def test_the_command_serves_mcp_over_http() -> None:
    with serve() as url:
        async with Client(url) as client:
            tools = await client.list_tools()
    assert "get_menu" in {tool.name for tool in tools}
