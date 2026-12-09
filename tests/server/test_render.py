import datetime as dt

from mensa_mcp.hours import Hours, Period
from mensa_mcp.models import Dish, Nutrition
from mensa_mcp.server.render import dish_line, hours_line

DAY = dt.date(2026, 12, 9)


def test_hours_line() -> None:
    lunch = Period(opens="11:00", closes="14:00", label="lunch")
    hours = Hours(mensa_id="eth:x", date=DAY, status="open", periods=[lunch], source="u")
    assert hours_line(hours) == "Open 11:00-14:00 (lunch)"
    closed = hours.model_copy(update={"status": "closed", "periods": [], "note": "Holiday"})
    assert hours_line(closed) == "Closed: Holiday"
    assert hours_line(closed.model_copy(update={"note": None})) == "Closed"
    assert hours_line(hours.model_copy(update={"status": "unknown"})) == "Hours unknown"


def test_dish_line_ratings() -> None:
    dish = Dish(
        line="l", meal="lunch", name="n", climate="LOW", eco_score="B+",
        nutrition=Nutrition(energy_kcal=148.9),
    )  # fmt: skip
    assert dish_line(dish) == "[lunch] l: n | 149 kcal/100 g | climate LOW | eco score B+"
