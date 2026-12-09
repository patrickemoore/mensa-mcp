"""HTTP access to the menu sources, with a small in-memory cache and a politeness limit."""

from __future__ import annotations

import asyncio
import time
from typing import TYPE_CHECKING, Any

import httpx

from mensa_mcp import __version__
from mensa_mcp.errors import SourceError

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

USER_AGENT = f"mensa-mcp/{__version__} (+https://github.com/patrickemoore/mensa-mcp)"
HOUR = 3600.0


class Fetcher:
    """Fetches pages and JSON, caching each response for ``ttl`` seconds."""

    def __init__(
        self, client: httpx.AsyncClient | None = None, *, ttl: float = HOUR, parallel: int = 4
    ) -> None:
        """Use ``client`` (a default one if not given); at most ``parallel`` requests at once."""
        self._client = client or httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True
        )
        self._ttl = ttl
        self._limit = asyncio.Semaphore(parallel)
        self._cache: dict[str, tuple[float, Any]] = {}

    async def text(self, url: str) -> str:
        """The body of ``url`` as text."""
        body: str = await self._cached(url, lambda response: response.text)
        return body

    async def json(self, url: str) -> Any:  # noqa: ANN401 - the sources' JSON is untyped
        """The body of ``url`` parsed as JSON."""
        return await self._cached(url, lambda response: response.json())

    async def memo(self, key: str, make: Callable[[], Awaitable[Any]]) -> Any:  # noqa: ANN401
        """Cache the result of ``make()`` under ``key`` like a response."""
        hit = self._cache.get(key)
        if hit is not None and hit[0] > time.monotonic():
            return hit[1]
        value = await make()
        self._cache[key] = (time.monotonic() + self._ttl, value)
        return value

    async def _cached(self, url: str, read: Callable[[httpx.Response], Any]) -> Any:  # noqa: ANN401
        return await self.memo(url, lambda: self._get(url, read))

    async def _get(self, url: str, read: Callable[[httpx.Response], Any]) -> Any:  # noqa: ANN401
        async with self._limit:
            try:
                response = await self._client.get(url)
                response.raise_for_status()
                return read(response)
            except (httpx.HTTPError, ValueError) as exc:
                host = httpx.URL(url).host
                msg = f"could not read {host}: {exc}"
                raise SourceError(msg) from exc

    async def aclose(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()
