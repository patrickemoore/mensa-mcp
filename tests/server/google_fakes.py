"""Stand-ins for Google: OIDC signing keys, the metadata server and the Cloud Billing API."""

from __future__ import annotations

import base64
import json
import time

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from mensa_mcp.server.budget import CREDENTIALS_URL

BASE = "https://mensa-mcp-123.europe-west6.run.app"
BUDGET = "mensa-mcp-budget@my-project.iam.gserviceaccount.com"
ENV = {
    "MENSA_MCP_BASE_URL": BASE + "/",
    "MENSA_MCP_BUDGET_SERVICE_ACCOUNT": BUDGET,
    "GOOGLE_CLOUD_PROJECT": "my-project",
}
BILLING = "https://cloudbilling.googleapis.com/v1/projects/my-project/billingInfo"
SIGNING_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


class StaticKeys(jwt.PyJWKClient):
    """Hands out the test signing key instead of fetching Google's."""

    def __init__(self) -> None:
        super().__init__("https://example.invalid/certs")

    def get_signing_key_from_jwt(self, token: str | bytes) -> jwt.PyJWK:
        del token
        jwk = jwt.algorithms.RSAAlgorithm.to_jwk(SIGNING_KEY.public_key(), as_dict=True)
        return jwt.PyJWK.from_dict(jwk, algorithm="RS256")


def oidc(**overrides: object) -> str:
    """A Google-style OIDC token of the budget push account, with ``overrides`` applied."""
    now = int(time.time())
    claims = {
        "iss": "https://accounts.google.com",
        "aud": BASE,
        "email": BUDGET,
        "email_verified": True,
        "iat": now,
        "exp": now + 300,
        **overrides,
    }
    return jwt.encode(claims, SIGNING_KEY, algorithm="RS256")


REFUSED_CALLERS = [
    (None, 401),
    ("Basic abc", 401),
    ("Bearer not-a-jwt", 403),
    (f"Bearer {oidc(email='someone@example.com')}", 403),
    (f"Bearer {oidc(email_verified=False)}", 403),
    (f"Bearer {oidc(iss='https://evil.example')}", 403),
    (f"Bearer {oidc(aud='https://elsewhere.example')}", 403),
]
"""Authorization headers (or none) that ``/budget`` refuses, with the status."""


def push(cost: float, budget: float = 5.0) -> dict[str, object]:
    """A Pub/Sub push envelope carrying a budget notification."""
    notice = {"costAmount": cost, "budgetAmount": budget, "currencyCode": "USD"}
    data = base64.b64encode(json.dumps(notice).encode()).decode()
    return {"message": {"data": data, "messageId": "1"}, "subscription": "s"}


class FakeGoogle:
    """The metadata server and Cloud Billing API, recording what they were asked."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.billing_status = 200

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if str(request.url) == CREDENTIALS_URL:
            return httpx.Response(200, json={"access_token": "ya29.token", "expires_in": 3599})
        if str(request.url) == BILLING:
            return httpx.Response(self.billing_status, json={})
        return httpx.Response(404)
