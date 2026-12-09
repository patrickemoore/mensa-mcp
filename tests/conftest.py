"""Shared fixtures: the fake sources and a service that talks to them."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import respx
from fake_sources import install

from mensa_mcp.fetch import Fetcher
from mensa_mcp.service import Mensas

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterator


@pytest.fixture
def sources() -> Iterator[respx.MockRouter]:
    """The fake food2050 and cookpit."""
    with respx.mock(assert_all_called=False) as router:
        install(router)
        yield router


@pytest.fixture
async def service(sources: respx.MockRouter) -> AsyncIterator[Mensas]:
    """A service reading the fake sources."""
    assert sources is not None
    fetcher = Fetcher()
    yield Mensas(fetcher)
    await fetcher.aclose()
