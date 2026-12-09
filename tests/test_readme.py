"""The README's tool table lists exactly the tools the server registers."""

import re
from pathlib import Path

from fastmcp import Client

from mensa_mcp.server.app import build_server

README = Path(__file__).parents[1] / "README.md"


def readme_tools() -> set[str]:
    section = README.read_text(encoding="utf-8").split("## What it does")[1].split("\n## ")[0]
    rows = [line for line in section.splitlines() if line.startswith("| `")]
    return {name for row in rows for name in re.findall(r"`(\w+)`", row.split("|")[1])}


async def test_readme_lists_every_registered_tool() -> None:
    async with Client(build_server()) as client:
        registered = {tool.name for tool in await client.list_tools()}
    assert readme_tools() == registered
