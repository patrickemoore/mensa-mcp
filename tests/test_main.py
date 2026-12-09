from typing import Any

import pytest

from mensa_mcp import __main__, __version__


class FakeServer:
    def __init__(self) -> None:
        self.runs: list[dict[str, Any]] = []

    def run(self, **kwargs: Any) -> None:  # noqa: ANN401
        self.runs.append(kwargs)


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert __main__.main(["--version"]) == 0
    assert __version__ in capsys.readouterr().out


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        ([], {"show_banner": False}),
        (
            ["--http", "--port", "9000"],
            {"transport": "http", "host": "127.0.0.1", "port": 9000, "show_banner": False},
        ),
    ],
)
def test_serves(monkeypatch: pytest.MonkeyPatch, argv: list[str], expected: dict[str, Any]) -> None:
    server = FakeServer()
    monkeypatch.setattr("mensa_mcp.server.app.build_server", lambda: server)
    assert __main__.main(argv) == 0
    assert server.runs == [expected]


def test_http_adds_budget_cap_when_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    server = FakeServer()
    installed: list[object] = []
    monkeypatch.setattr("mensa_mcp.server.app.build_server", lambda: server)
    monkeypatch.setattr("mensa_mcp.server.budget.install", lambda s, _env: installed.append(s))
    assert __main__.main(["--http"]) == 0
    assert installed == [server]
