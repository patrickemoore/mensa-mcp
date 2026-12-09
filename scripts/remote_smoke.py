"""Check a deployed instance: ``python3 scripts/remote_smoke.py https://.../mcp``.

Expects the five tools at /mcp, and that /budget refuses a caller without a Google token.
"""

import sys
import urllib.error
import urllib.request
from http import HTTPStatus

from container_smoke import _OPENER, TOOLS, check


def main(url: str) -> int:
    """Return 0 if ``url`` lists the tools and its budget route is locked."""
    names = check(url)
    if names != TOOLS:
        sys.stderr.write(f"FAIL unexpected tools {sorted(names)}\n")
        return 1
    budget = urllib.request.Request(url.removesuffix("/mcp") + "/budget", b"{}", method="POST")  # noqa: S310
    try:
        _OPENER.open(budget, timeout=10)
    except urllib.error.HTTPError as error:
        if error.code == HTTPStatus.UNAUTHORIZED:
            sys.stdout.write(f"ok   {url} lists {sorted(names)}; /budget refuses strangers\n")
            return 0
    sys.stderr.write("FAIL /budget did not answer 401\n")
    return 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
