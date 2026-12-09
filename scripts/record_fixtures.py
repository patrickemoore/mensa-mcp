"""Record raw responses from food2050, zfv.ch, mensa.uzh.ch and ETH cookpit for the tests.

Runs in CI (the sources are not reachable from every sandbox) and writes to the folder given
as the first argument. Personal data (facility managers' names and phones) is removed.
"""

import json
import sys
import urllib.request
from pathlib import Path

FOOD = "https://app.food2050.ch"
ZENTRUM = "/zfv/universitat-zurich~campus-zentrum/obere-mensa"
COOKPIT = "https://idapps.ethz.ch/cookpit-pub-services/v1"
QUERY = "client-id=ethz-wcms&lang=en"
ROTAS = f"{COOKPIT}/weeklyrotas?{QUERY}&rs-size=50&valid-after=2026-12-07"
PAGES = {
    "uzh_locations.html": "https://www.mensa.uzh.ch/en/Standorte-und-Verpflegung.html",
    "zfv_obere_mensa.html": "https://www.zfv.ch/de/essen-gehen/obere-mensa-uzh",
    "zfv_untere_mensa.html": "https://www.zfv.ch/de/essen-gehen/untere-mensa-uzh",
    "food_week_de.html": f"{FOOD}/de{ZENTRUM}/menu/week/mittagsverpflegung",
    "food_week_en.html": f"{FOOD}/en{ZENTRUM}/menu/week/mittagsverpflegung",
    "food_week_next.html": f"{FOOD}/en{ZENTRUM}/menu/week/mittagsverpflegung?week=51&year=2026",
    "food_v2_irchel.html": (
        f"{FOOD}/de/v2/zfv/universitat-zurich%2Ccampus-irchel/mensa/mittagsverpflegung/menu/weekly"
    ),
    "food_detail.html": f"{FOOD}/en{ZENTRUM}/items/mittagsverpflegung~unten~farm/2026-12-09",
    "eth_facilities.json": f"{COOKPIT}/facilities?{QUERY}&rs-first=0&rs-size=100",
    "eth_rotas_0.json": f"{ROTAS}&rs-first=0",
    "eth_rotas_1.json": f"{ROTAS}&rs-first=50",
}
OUTLETS = Path(__file__).parents[1] / "src" / "mensa_mcp" / "uzh" / "outlets.json"
ZFV = "https://www.zfv.ch/de/essen-gehen/"
PAGES |= {
    f"zfv_{slug}.html": f"{ZFV}{slug}"
    for slug in sorted({row["zfv"] for row in json.loads(OUTLETS.read_text("utf-8"))})
}
PRIVATE = ("manager-surname", "manager-given-name", "phone")


def fetch(url: str) -> tuple[str, str]:
    """Return the final URL and body of ``url``."""
    request = urllib.request.Request(url, headers={"User-Agent": "mensa-mcp-fixtures"})  # noqa: S310
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
        return response.geturl(), response.read().decode("utf-8")


def scrub(body: str) -> str:
    """Drop personal fields from a cookpit facilities response."""
    data = json.loads(body)
    for facility in data.get("facility-array", []):
        for key in PRIVATE:
            facility.pop(key, None)
    return json.dumps(data, ensure_ascii=False, indent=1)


def main() -> int:
    """Fetch every page and write it, plus the final URL of each, to the target folder."""
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    finals = {}
    for name, url in PAGES.items():
        final, body = fetch(url)
        finals[name] = final
        (target / name).write_text(scrub(body) if name.endswith(".json") else body, "utf-8")
    (target / "final_urls.json").write_text(json.dumps(finals, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
