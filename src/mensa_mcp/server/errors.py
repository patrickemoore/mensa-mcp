"""Report expected failures to the model in plain words; the server masks everything else."""

from __future__ import annotations

import functools
from typing import TYPE_CHECKING

from fastmcp.exceptions import ToolError

from mensa_mcp.errors import SourceError, UnknownMensaError

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

EXPECTED = (SourceError, UnknownMensaError, ValueError)


def reported[**P, R](function: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    """``function``, raising a ToolError with the message of any expected failure."""

    @functools.wraps(function)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await function(*args, **kwargs)
        except EXPECTED as exc:
            raise ToolError(str(exc)) from exc

    return wrapper
