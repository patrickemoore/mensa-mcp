import re

from hypothesis import given
from hypothesis import strategies as st

from mensa_mcp.text import slug


def test_slug() -> None:
    assert slug("food&lab") == "food-lab"
    assert slug(" Hönggerberg ") == "hoenggerberg"
    assert slug("Rämi 59") == "raemi-59"


@given(st.text())
def test_slug_is_a_clean_id(name: str) -> None:
    result = slug(name)
    assert re.fullmatch(r"([a-z0-9]+(-[a-z0-9]+)*)?", result)
    assert slug(result) == result
