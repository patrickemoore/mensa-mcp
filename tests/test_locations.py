import json

import pytest
from fake_sources import fixture

from mensa_mcp.eth import parse
from mensa_mcp.locations import LOCATIONS, from_cookpit
from mensa_mcp.uzh.outlets import OUTLETS

FACILITIES = json.loads(fixture("eth_facilities.json"))["facility-array"]
MENU_FACILITIES = [f for f in FACILITIES if f["publication-type-code"] == 1]
# Zurich and Basel, generously: catches swapped or mistyped coordinates
BOUNDS = {"zuerich": (47.33, 47.43, 8.45, 8.60), "basel": (47.53, 47.58, 7.55, 7.62)}


def test_every_canteen_has_a_location() -> None:
    ids = {f"uzh:{o.key}" for o in OUTLETS} | {parse.mensa(f).id for f in MENU_FACILITIES}
    assert ids == set(LOCATIONS)


@pytest.mark.parametrize("mensa_id", sorted(LOCATIONS))
def test_coordinates_match_the_town(mensa_id: str) -> None:
    location = LOCATIONS[mensa_id]
    assert location.lat is not None
    assert location.lon is not None
    south, north, west, east = BOUNDS["basel" if "Basel" in location.address else "zuerich"]
    assert south < location.lat < north
    assert west < location.lon < east
    assert location.building
    assert location.map_url
    assert location.map_url.startswith(("https://www.plaene.uzh.ch/", "https://ethz.ch/"))


def test_where_reads_like_a_room_sign() -> None:
    assert LOCATIONS["eth:mensa-polyterrasse"].where.startswith("MM B 79, Leonhardstrasse 34")
    assert LOCATIONS["uzh:obere-mensa"].where.startswith("MEN A 15, Künstlergasse 10")
    poly = LOCATIONS["eth:mensa-polyterrasse"]
    assert (poly.building, poly.floor, poly.room) == ("MM", "B", "79")
    assert LOCATIONS["uzh:untere-mensa-dinner"] == LOCATIONS["uzh:untere-mensa"]


def test_unknown_eth_facility_falls_back_to_cookpit() -> None:
    facility = {
        "facility-name": "New Bar", "building": "HG", "floor": "E",
        "address-line-2": "R\u200bämistrasse 101", "address-line-3": "8092 Zürich",
    }  # fmt: skip
    location = parse.mensa(facility).location
    assert location is not None
    assert location.address == "Rämistrasse 101, 8092 Zürich"
    assert location.where == "HG E, Rämistrasse 101"
    assert location.lat is None
    assert from_cookpit({"facility-name": "X"}) is None
