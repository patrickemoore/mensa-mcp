"""Every place that names the version agrees, so a tag publishes one consistent release."""

import json
import re
import tomllib
from pathlib import Path

from mensa_mcp import __version__

ROOT = Path(__file__).parents[1]


def test_versions_match() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    server = json.loads((ROOT / "server.json").read_text("utf-8"))
    assert {project["version"], server["version"], server["packages"][0]["version"]} == {
        __version__
    }


def test_readme_names_the_registry_entry() -> None:
    server = json.loads((ROOT / "server.json").read_text("utf-8"))
    assert f"mcp-name: {server['name']}" in (ROOT / "README.md").read_text("utf-8")


def test_citation_names_the_version() -> None:
    citation = (ROOT / "CITATION.cff").read_text("utf-8")
    assert re.search(r"^version: (.+)$", citation, re.MULTILINE)[1] == __version__  # type: ignore[index]


def test_changelog_has_an_entry_for_the_version() -> None:
    assert f"## {__version__} (" in (ROOT / "CHANGELOG.md").read_text("utf-8")
