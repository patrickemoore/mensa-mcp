from __future__ import annotations

import base64
import json
import logging
from typing import TYPE_CHECKING

import httpx
import pytest
from google_fakes import BASE, BILLING, ENV, REFUSED_CALLERS, FakeGoogle, StaticKeys, oidc, push

from mensa_mcp.server import budget
from mensa_mcp.server.app import build_server

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from mensa_mcp.service import Mensas

AUTH = {"Authorization": f"Bearer {oidc()}"}


@pytest.fixture
def google() -> FakeGoogle:
    return FakeGoogle()


@pytest.fixture
async def http(service: Mensas, google: FakeGoogle) -> AsyncIterator[httpx.AsyncClient]:
    server = build_server(service)
    assert budget.install(server, ENV, StaticKeys(), httpx.MockTransport(google))
    app = server.http_app(path="/mcp", stateless_http=True)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=BASE) as client:
        yield client


def test_not_installed_without_configuration(service: Mensas) -> None:
    assert not budget.install(build_server(service), {"GOOGLE_CLOUD_PROJECT": "p"})


@pytest.mark.parametrize(("authorization", "status"), REFUSED_CALLERS)
async def test_budget_rejects_other_callers(
    http: httpx.AsyncClient, google: FakeGoogle, authorization: str | None, status: int
) -> None:
    headers = {"Authorization": authorization} if authorization else {}
    assert (await http.post("/budget", headers=headers, json=push(9.0))).status_code == status
    assert google.requests == []


async def test_below_budget_leaves_billing_alone(
    http: httpx.AsyncClient, google: FakeGoogle
) -> None:
    assert (await http.post("/budget", headers=AUTH, json=push(4.99))).status_code == 204
    assert google.requests == []


@pytest.mark.parametrize("cost", [5.0, 7.5])
async def test_reaching_budget_unlinks_billing(
    http: httpx.AsyncClient, google: FakeGoogle, caplog: pytest.LogCaptureFixture, cost: float
) -> None:
    with caplog.at_level(logging.WARNING):
        assert (await http.post("/budget", headers=AUTH, json=push(cost))).status_code == 204
    token, unlink = google.requests
    assert token.headers["Metadata-Flavor"] == "Google"
    assert (unlink.method, str(unlink.url)) == ("PUT", BILLING)
    assert json.loads(unlink.content) == {"billingAccountName": ""}
    assert unlink.headers["Authorization"] == "Bearer ya29.token"
    assert f"cost {cost} USD reached budget 5.0" in caplog.text


async def test_failed_unlink_asks_pubsub_to_retry(
    http: httpx.AsyncClient, google: FakeGoogle
) -> None:
    google.billing_status = 403
    assert (await http.post("/budget", headers=AUTH, json=push(6.0))).status_code == 500


@pytest.mark.parametrize(
    "body",
    [
        b"not json",
        b"[]",
        b'{"message": {}}',
        b'{"message": {"data": "%%%"}}',
        json.dumps({"message": {"data": base64.b64encode(b'{"costAmount": 1}').decode()}}).encode(),
        json.dumps({"message": {"data": base64.b64encode(b"nope").decode()}}).encode(),
    ],
)
async def test_malformed_push_is_rejected(
    http: httpx.AsyncClient, google: FakeGoogle, body: bytes
) -> None:
    assert (await http.post("/budget", headers=AUTH, content=body)).status_code == 400
    assert google.requests == []
