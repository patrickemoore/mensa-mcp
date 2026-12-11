import json

import pytest
from fake_sources import fixture, flight_html
from hypothesis import given
from hypothesis import strategies as st

from mensa_mcp.errors import SourceError
from mensa_mcp.uzh import flight


def test_rows_skips_text_rows_and_bad_json() -> None:
    html = flight_html('1:{"a":1}', "2:T5,hello", "3:[broken", '4:["$","div",null,{"x":2}]')
    assert flight.rows(html) == {"1": {"a": 1}, "4": ["$", "div", None, {"x": 2}]}


def test_resolve_follows_props_and_indexes() -> None:
    table = flight.rows(
        flight_html('a:["$","div",null,{"items":[{"n":1}]}]', '1:{"r":"$a:props:items:0"}')
    )
    assert flight.resolve(table, table["1"]) == {"r": {"n": 1}}
    assert flight.resolve(table, ["$a:props:items:0:n", "$L38", "$$"]) == [1, "$L38", "$$"]


def test_resolve_whole_row_and_missing_target() -> None:
    table = {"b": {"k": "v"}}
    assert flight.resolve(table, "$b") == {"k": "v"}
    assert flight.resolve(table, "$c:x") is None
    assert flight.resolve(table, "$b:missing") is None


def test_resolve_stops_on_cycles() -> None:
    with pytest.raises(SourceError, match="nests too deeply"):
        flight.resolve({"a": {"self": "$a"}}, "$a")


def test_find_and_find_all_on_a_real_week_page() -> None:
    table = flight.rows(fixture("food_obere_mensa.html"))
    outlet = flight.find(table, "Outlet")
    assert outlet is not None
    assert outlet["name"] == "Upper Mensa"
    dishes = flight.find_all(table, "OutletMenuItemDish")
    assert len(dishes) == 15
    assert flight.find(table, "NoSuchType") is None


JSON = st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(),
    lambda inner: st.lists(inner, max_size=3) | st.dictionaries(st.text(), inner, max_size=3),
    max_leaves=10,
)


@given(st.dictionaries(st.integers(0, 4095).map("{:x}".format), st.dictionaries(st.text(), JSON)))
def test_rows_reads_back_any_json_objects(table: dict[str, object]) -> None:
    lines = [f"{key}:{json.dumps(value, separators=(',', ':'))}" for key, value in table.items()]
    assert flight.rows(flight_html(*lines)) == table
