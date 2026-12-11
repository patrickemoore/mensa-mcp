# Development

```sh
uv sync
uv run pytest --cov          # unit and end-to-end tests against recorded responses
uv run ruff check && uv run ruff format --check && uv run mypy
uv run python scripts/check_size.py   # files <= 100 lines, functions <= 20
```

## Tests

- Unit tests mirror `src/`.
- `tests/fake_sources.py` is a fake food2050 and cookpit that answers from `tests/fixtures/`
  (recorded in week 50 of 2026). `tests/server/` drives the real FastMCP server through an
  in-memory client against it.
- `tests/test_http_server.py` starts the real `mensa-mcp --http` command and lists its tools
  with a FastMCP client over streamable HTTP. It is marked `e2e` and runs in CI's own
  end-to-end job: `uv run pytest -m e2e --no-cov`.
- `tests/live/` talks to the real sites. It is marked `live`, skipped by default, and run by
  the Live workflow every weekday, on every push and on demand:
  `uv run pytest -m live`. `test_live.py` checks every canteen through the service;
  `test_live_http.py` starts `mensa-mcp --http` and calls all five tools through a real MCP
  client, as Claude or ChatGPT would. Set `MENSA_MCP_URL` (e.g. to a deployed `/mcp` URL) to
  run the same checks against another server; the Live workflow does this for the public
  Cloud Run instance once it is deployed.

## Refreshing the fixtures

`tests/fixtures/recorded.json` holds the day the fixtures were recorded, and every test date
is relative to it. The Refresh fixtures workflow runs every Monday (or on demand): it runs
`scripts/refresh_fixtures.py`, which re-records the same canteens for that week's Wednesday,
runs the tests against the new recordings, and opens or updates a pull request from the
`fixtures-refresh` branch with the results. Tests that name dishes, prices or counts may need
updating before it merges. The Live workflow also runs the recorder on every push,
without committing, so a change that breaks it shows up early.

## Recording raw pages

The sources are not reachable from every sandbox, so recording runs in GitHub Actions: push
to the `record-fixtures` branch (or run the "Record fixtures" workflow). It fetches the pages
listed in `scripts/record_fixtures.py`, removes personal fields, runs
`scripts/discover_uzh.py`, and pushes the result to the `fixtures-recorded` branch. Copy what
you need into `tests/fixtures/` (trim cookpit rotas to a few canteens).

## Refreshing the UZH outlet list

`scripts/discover_uzh.py` prints every food2050 menu page linked from mensa.uzh.ch. The live
tests fail when it finds a page that `uzh/outlets.json` does not list, or the reverse.
