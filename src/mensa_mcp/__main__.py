"""Command-line entry point: ``mensa-mcp`` serves over stdio, ``--http`` over streamable HTTP."""

from __future__ import annotations

import argparse
import os

from mensa_mcp import __version__


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mensa-mcp", description=__doc__)
    parser.add_argument("-V", "--version", action="version", version=f"mensa-mcp {__version__}")
    parser.add_argument("--http", action="store_true", help="serve streamable HTTP, not stdio")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP host (default 127.0.0.1)")
    port = int(os.environ.get("PORT", "8000"))
    parser.add_argument("--port", type=int, default=port, help="HTTP port (default $PORT or 8000)")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the server with ``argv`` (default ``sys.argv[1:]``); return the exit code."""
    try:
        args = _parser().parse_args(argv)
    except SystemExit as exc:  # --help, --version and usage errors
        return int(exc.code or 0)
    from mensa_mcp.server import budget  # noqa: PLC0415 - keeps --version fast
    from mensa_mcp.server.app import build_server  # noqa: PLC0415

    server = build_server()
    if args.http:
        budget.install(server, os.environ)
        server.run(transport="http", host=args.host, port=args.port, show_banner=False)
    else:
        server.run(show_banner=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
