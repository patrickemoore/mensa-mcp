"""Checks that a request comes from one of our own Google service accounts.

The hosted service is public at the Google IAM level (MCP clients cannot send Google tokens),
so routes called by Google, such as the Pub/Sub budget push, check its OIDC token here.
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

import jwt
from starlette.responses import Response

if TYPE_CHECKING:
    from starlette.requests import Request

GOOGLE_CERTS = "https://www.googleapis.com/oauth2/v3/certs"
GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
REQUIRED_CLAIMS = ["exp", "iat", "aud", "iss", "email"]
logger = logging.getLogger(__name__)


class GoogleCaller:
    """Accepts only OIDC tokens that Google issued to ``email`` for ``audience``."""

    def __init__(self, audience: str, email: str, jwks: jwt.PyJWKClient | None = None) -> None:
        """Trust Google's signing keys, or ``jwks`` in tests."""
        self._audience = audience
        self._email = email
        self._jwks = jwks or jwt.PyJWKClient(GOOGLE_CERTS, cache_keys=True)

    def allowed(self, token: str) -> bool:
        """Whether ``token`` is a valid Google OIDC token of the expected service account."""
        try:
            claims = jwt.decode(
                token,
                self._jwks.get_signing_key_from_jwt(token).key,
                algorithms=["RS256"],
                audience=self._audience,
                issuer=GOOGLE_ISSUERS,
                options={"require": REQUIRED_CLAIMS},
            )
        except jwt.PyJWTError as error:
            _refused(token, str(error))
            return False
        if claims.get("email") == self._email and claims.get("email_verified") is True:
            return True
        _refused(token, "wrong account")
        return False

    async def refusal(self, request: Request) -> Response | None:
        """401 without a bearer token, 403 for someone else's token, ``None`` to go ahead."""
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        if scheme.lower() != "bearer" or not token:
            return Response(status_code=401)
        if not await asyncio.to_thread(self.allowed, token):
            return Response(status_code=403)
        return None


def _refused(token: str, reason: str) -> None:
    """Log why a token was refused, with its audience and account but never the token."""
    try:
        claims = jwt.decode(token, options={"verify_signature": False})
    except jwt.PyJWTError:
        claims = {}
    keys = ("aud", "email", "email_verified")
    logger.warning("Refused Google token (%s): %s", reason, {k: claims.get(k) for k in keys})
