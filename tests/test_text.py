from mensa_mcp.text import slug


def test_slug() -> None:
    assert slug("food&lab") == "food-lab"
    assert slug(" Hönggerberg ") == "hoenggerberg"
    assert slug("Rämi 59") == "raemi-59"
