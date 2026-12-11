import datetime as dt

import pytest
from fake_sources import DAY
from hypothesis import given
from hypothesis import strategies as st

from mensa_mcp.nearby import check, distance_m, nearest
from mensa_mcp.service import Mensas

POLY = (47.376194, 8.546714)
OBERE = (47.373959, 8.548329)


def test_distance() -> None:
    assert 270 < distance_m(*POLY, *OBERE) < 285
    assert distance_m(*POLY, *POLY) == 0


def test_check_rejects_non_coordinates() -> None:
    with pytest.raises(ValueError, match="not coordinates"):
        check(147.0, 8.5)


async def test_nearest_open_at_lunch(service: Mensas) -> None:
    mensas = await service.list()
    found = await nearest(
        service, mensas, *OBERE, day=DAY, time=dt.time(12), open_only=True, limit=3
    )
    assert [n.mensa.id for n in found.mensas][:1] == ["uzh:obere-mensa"]
    assert all(n.hours.is_open for n in found.mensas)
    distances = [n.distance_m for n in found.mensas]
    assert distances == sorted(distances)


async def test_open_only_drops_closed(service: Mensas) -> None:
    mensas = await service.list(provider="uzh")
    saturday = DAY + dt.timedelta(days=3)
    closed = await nearest(
        service, mensas, *OBERE, day=saturday, time=None, open_only=True, limit=5
    )
    every = await nearest(
        service, mensas, *OBERE, day=saturday, time=None, open_only=False, limit=5
    )
    assert closed.mensas == []
    assert len(every.mensas) == 5


LAT = st.floats(-90, 90)
LON = st.floats(-180, 180)


@given(LAT, LON, LAT, LON)
def test_distance_is_symmetric_and_never_negative(a: float, b: float, c: float, d: float) -> None:
    assert distance_m(a, b, c, d) == distance_m(c, d, a, b) >= 0
    assert distance_m(a, b, a, b) == 0
