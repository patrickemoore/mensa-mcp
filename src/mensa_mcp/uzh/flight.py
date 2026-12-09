"""Read the React Server Components payload in food2050's Next.js pages.

The HTML carries it in ``self.__next_f.push([1, "..."])`` chunks; joined, they are rows
``<hex id>:<json>``. ``"$<id>:<path>"`` points into a row (``props``: a React element's props).
"""

from __future__ import annotations

import contextlib
import json
import re
from typing import Any

from mensa_mcp.errors import SourceError

CHUNK = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
ROW = re.compile(r"^([0-9a-f]+):([\[{].*)$", re.MULTILINE)
REF = re.compile(r"^\$([0-9a-f]+)(?::(.+))?$")
MAX_DEPTH = 64


def rows(html: str) -> dict[str, Any]:
    """Every JSON row of the payload in ``html``, by row id."""
    text = "".join(json.loads(f'"{chunk}"') for chunk in CHUNK.findall(html))
    found: dict[str, Any] = {}
    for row_id, body in ROW.findall(text):
        with contextlib.suppress(json.JSONDecodeError):
            found[row_id] = json.loads(body)
    return found


def _step(node: Any, key: str) -> Any:  # noqa: ANN401 - payload values are untyped JSON
    if isinstance(node, list):
        if key == "props" and node[:1] == ["$"]:
            return node[3]
        return node[int(key)]
    return node[key]


def _follow(table: dict[str, Any], ref: re.Match[str]) -> Any:  # noqa: ANN401
    node = table[ref.group(1)]
    for key in ref.group(2).split(":") if ref.group(2) else ():
        node = _step(node, key)
    return node


def resolve(table: dict[str, Any], value: Any, depth: int = 0) -> Any:  # noqa: ANN401
    """``value`` with every row reference replaced by what it points to."""
    if depth > MAX_DEPTH:
        msg = "food2050 payload nests too deeply"
        raise SourceError(msg)
    if isinstance(value, str) and (ref := REF.match(value)):
        try:
            return resolve(table, _follow(table, ref), depth + 1)
        except (KeyError, IndexError, ValueError, TypeError):
            return None
    if isinstance(value, list):
        return [resolve(table, item, depth + 1) for item in value]
    if isinstance(value, dict):
        return {key: resolve(table, item, depth + 1) for key, item in value.items()}
    return value


def find(table: dict[str, Any], typename: str) -> dict[str, Any] | None:
    """The first object in the payload whose ``__typename`` is ``typename``, resolved."""
    for value in table.values():
        if (hit := _search(value, typename)) is not None:
            found: dict[str, Any] = resolve(table, hit)
            return found
    return None


def find_all(table: dict[str, Any], typename: str) -> list[dict[str, Any]]:
    """Every object in the payload whose ``__typename`` is ``typename``, resolved, once by id."""
    found: dict[str, dict[str, Any]] = {}
    for value in table.values():
        for hit in _collect(resolve(table, value), typename):
            found.setdefault(str(hit.get("id", len(found))), hit)
    return list(found.values())


def _collect(node: Any, typename: str) -> list[dict[str, Any]]:  # noqa: ANN401
    if isinstance(node, dict):
        own = [node] if node.get("__typename") == typename else []
        return own + [hit for item in node.values() for hit in _collect(item, typename)]
    if isinstance(node, list):
        return [hit for item in node for hit in _collect(item, typename)]
    return []


def _search(node: Any, typename: str) -> Any:  # noqa: ANN401
    if isinstance(node, dict):
        if node.get("__typename") == typename:
            return node
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            if (hit := _search(item, typename)) is not None:
                return hit
    return None
