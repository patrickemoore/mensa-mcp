"""Check a container image answers MCP over HTTP: ``python3 scripts/container_smoke.py IMAGE``.

Starts the image, sends ``initialize`` and ``tools/list`` to /mcp, and expects the five tools.
"""

import contextlib
import json
import subprocess
import sys
import time
import urllib.request
from typing import Any

TIMEOUT = 60.0
PORT = 18080  # on the host; the server listens on 8080 in the container
URL = f"http://127.0.0.1:{PORT}/mcp"
TOOLS = {
    "list_mensas", "get_menu", "get_week", "find_meal", "opening_hours", "nearest_mensa",
    "search", "fetch",
}  # fmt: skip
PARAMS = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smoke"}}
HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never via a proxy


def _docker(*args: str, capture: bool = True) -> str:
    out = subprocess.PIPE if capture else None
    result = subprocess.run(["docker", *args], check=True, stdout=out, text=True)  # noqa: S603, S607
    return (result.stdout or "").strip()


def _post(url: str, message: dict[str, Any], session: str) -> tuple[str, Any]:
    headers = HEADERS | ({"Mcp-Session-Id": session} if session else {})
    request = urllib.request.Request(url, json.dumps(message).encode(), headers)  # noqa: S310
    with _OPENER.open(request, timeout=10) as response:
        text = response.read().decode()
        events = [line[5:] for line in text.splitlines() if line.startswith("data:")]
        body = events[-1] if events else text
        return response.headers.get("Mcp-Session-Id", session), json.loads(body) if body else None


def check(url: str) -> set[str]:
    """Initialise an MCP session at ``url`` and return the names of its tools."""
    session, _ = _post(
        url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": PARAMS}, ""
    )
    _post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
    _, reply = _post(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, session)
    return {tool["name"] for tool in reply["result"]["tools"]}


def _wait(container: str) -> set[str]:
    deadline = time.monotonic() + TIMEOUT
    while time.monotonic() < deadline:
        with contextlib.suppress(OSError):
            return check(URL)
        if _docker("inspect", "--format", "{{.State.Running}}", container) != "true":
            break
        time.sleep(1)
    msg = f"no MCP answer within {TIMEOUT:.0f}s"
    raise RuntimeError(msg)


def _expect(names: set[str]) -> None:
    if names != TOOLS:
        msg = f"unexpected tools {sorted(names)}"
        raise RuntimeError(msg)


def main(image: str) -> int:
    """Start ``image``, list its tools, print its logs on failure, and remove it."""
    container = _docker("run", "-d", "-p", f"127.0.0.1:{PORT}:8080", image)
    try:
        names = _wait(container)
        _expect(names)
        sys.stdout.write(f"ok   {URL} lists {sorted(names)}\n")
    except (RuntimeError, OSError, ValueError, KeyError) as error:
        sys.stderr.write(f"FAIL {error}\n--- container logs ---\n")
        _docker("logs", container, capture=False)
        return 1
    finally:
        _docker("rm", "--force", container)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
