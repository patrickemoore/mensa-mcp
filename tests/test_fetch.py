import httpx
import pytest
import respx
from fake_sources import failing

from mensa_mcp.errors import SourceError
from mensa_mcp.fetch import Fetcher

URL = "https://example.org/menu"


async def test_caches_responses() -> None:
    with respx.mock() as router:
        route = router.get(URL).respond(json={"a": 1})
        fetcher = Fetcher()
        assert await fetcher.json(URL) == {"a": 1}
        assert await fetcher.json(URL) == {"a": 1}
        await fetcher.aclose()
    assert route.call_count == 1


async def test_expired_entries_are_refetched() -> None:
    with respx.mock() as router:
        route = router.get(URL).respond(text="hi")
        fetcher = Fetcher(httpx.AsyncClient(), ttl=-1)
        assert await fetcher.text(URL) == "hi"
        assert await fetcher.text(URL) == "hi"
    assert route.call_count == 2


@pytest.mark.parametrize("status", [404, 500])
async def test_http_errors(status: int) -> None:
    with respx.mock() as router:
        router.get(URL).respond(status)
        with pytest.raises(SourceError, match=r"could not read example\.org"):
            await Fetcher().text(URL)


async def test_offline_and_bad_json() -> None:
    with respx.mock() as router:
        failing(router)
        with pytest.raises(SourceError, match="offline"):
            await Fetcher().text(URL)
    with respx.mock() as router:
        router.get(URL).respond(text="not json")
        with pytest.raises(SourceError):
            await Fetcher().json(URL)
