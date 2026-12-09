"""List UZH menu pages: mensa.uzh.ch links to zfv.ch, whose pages embed food2050 iframes.

Prints one JSON object per menu page with the zfv slug and the canonical food2050 URL (after
redirects). Used to refresh the outlet registry in src/mensa_mcp/uzh/outlets.py.
"""

import json
import re
import sys
import urllib.request

INDEX = "https://www.mensa.uzh.ch/en/Standorte-und-Verpflegung.html"
ZFV = re.compile(r"zfv\.ch/de/essen-gehen/([a-z0-9-]+)")
FRAME = re.compile(r"https://app\.food2050\.ch/[^\"'\s<>]+")


def fetch(url: str) -> tuple[str, str]:
    """Return the final URL and body of ``url``."""
    request = urllib.request.Request(url, headers={"User-Agent": "mensa-mcp-discovery"})  # noqa: S310
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
        return response.geturl(), response.read().decode("utf-8")


def discover() -> list[dict[str, str]]:
    """Every menu page: zfv slug, iframe URL and canonical food2050 URL."""
    found = []
    for slug in dict.fromkeys(ZFV.findall(fetch(INDEX)[1])):
        page = fetch(f"https://www.zfv.ch/de/essen-gehen/{slug}")[1]
        for frame in dict.fromkeys(FRAME.findall(page)):
            final = fetch(frame.replace("&amp;", "&"))[0]
            found.append({"slug": slug, "frame": frame, "final": final})
    return found


def main() -> int:
    """Print every menu page linked from the UZH locations page, one JSON object per line."""
    for page in discover():
        sys.stdout.write(json.dumps(page) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
