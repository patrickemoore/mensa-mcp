"""The README's tool table lists exactly the tools the server registers, and which are read-only."""

import re
from pathlib import Path

from fastmcp import Client

from mensa_mcp.server.app import build_server

README = Path(__file__).parents[1] / "README.md"


def readme_tools() -> dict[str, bool]:
    """Each tool in the table, and whether the table says it is read-only."""
    section = README.read_text(encoding="utf-8").split("## What it does")[1].split("\n## ")[0]
    rows = [line.split("|") for line in section.splitlines() if line.startswith("| `")]
    return {re.findall(r"`(\w+)`", row[1])[0]: row[3].strip() == "Yes" for row in rows}


async def test_readme_lists_every_registered_tool() -> None:
    async with Client(build_server()) as client:
        tools = await client.list_tools()
    registered = {t.name: bool(t.annotations and t.annotations.read_only_hint) for t in tools}
    assert readme_tools() == registered
