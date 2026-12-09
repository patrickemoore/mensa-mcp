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
- `tests/live/` talks to the real sites. It is marked `live`, skipped by default, and run by
  the Live workflow every day and on demand: `uv run pytest -m live`.

## Recording new fixtures

The sources are not reachable from every sandbox, so recording runs in GitHub Actions: push
to the `record-fixtures` branch (or run the "Record fixtures" workflow). It fetches the pages
listed in `scripts/record_fixtures.py`, removes personal fields, runs
`scripts/discover_uzh.py`, and pushes the result to the `fixtures-recorded` branch. Copy what
you need into `tests/fixtures/` (trim cookpit rotas to a few canteens).

## Refreshing the UZH outlet list

`scripts/discover_uzh.py` prints every food2050 menu page linked from mensa.uzh.ch. The live
tests fail when it finds a page that `uzh/outlets.json` does not list, or the reverse.
