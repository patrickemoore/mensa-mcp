"""Re-record the opening-hours text of every UZH canteen: ``uv run python scripts/refresh_zfv.py``.

Writes the hours field of each zfv.ch page to ``tests/fixtures/zfv_hours.json``, by page slug.
The rest of the page (navigation, images, contact names) is left out.
"""

import json
import sys
from pathlib import Path

from record_fixtures import fetch

from mensa_mcp.uzh.outlets import OUTLETS, ZFV
from mensa_mcp.uzh.zfv import FIELD

TARGET = Path(__file__).parents[1] / "tests" / "fixtures" / "zfv_hours.json"


def field(page: str) -> str:
    """The opening-hours markup of a zfv.ch page."""
    found = FIELD.search(page)
    if not found:
        msg = "zfv.ch page without opening hours"
        raise SystemExit(msg)
    return found.group(0)


def main() -> int:
    """Fetch every canteen's zfv.ch page and keep its hours."""
    slugs = sorted({outlet.zfv for outlet in OUTLETS})
    hours = {slug: field(fetch(f"{ZFV}{slug}")[1]) for slug in slugs}
    TARGET.write_text(json.dumps(hours, ensure_ascii=False, indent=1) + "\n", "utf-8")
    sys.stdout.write(f"Recorded hours of {len(hours)} zfv.ch pages\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
