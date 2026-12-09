"""Run ``mensa-mcp --http`` as a child process for tests that need a real HTTP server."""

from __future__ import annotations

import contextlib
import socket
import subprocess
import sys
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

TIMEOUT = 30.0


def free_port() -> int:
    """A TCP port nothing listens on right now."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def _wait(process: subprocess.Popen[bytes], port: int) -> None:
    deadline = time.monotonic() + TIMEOUT
    while time.monotonic() < deadline and process.poll() is None:
        with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), 1):
            return
        time.sleep(0.2)
    msg = f"mensa-mcp --http did not listen on port {port} (exit code {process.poll()})"
    raise RuntimeError(msg)


@contextlib.contextmanager
def serve() -> Iterator[str]:
    """Start the server on a free port, yield its MCP URL, and stop it afterwards."""
    port = free_port()
    command = [sys.executable, "-m", "mensa_mcp", "--http", "--port", str(port)]
    process = subprocess.Popen(command)  # noqa: S603 - our own command
    try:
        _wait(process, port)
        yield f"http://127.0.0.1:{port}/mcp"
    finally:
        process.terminate()
        process.wait(timeout=10)
