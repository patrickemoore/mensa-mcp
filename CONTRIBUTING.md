# Contributing

Bug reports and fixes are welcome. For anything bigger than a small fix, such as a new tool
or a new canteen operator, please open an issue first so we can agree on the approach.

## Setup

Install [uv](https://docs.astral.sh/uv/), then:

```sh
uv sync
uv run pytest --cov
```

The tests run against recorded pages in `tests/fixtures/`, so they need no network.

## Checks

A change must pass the same checks CI runs on every push:

```sh
uv run ruff check && uv run ruff format --check   # lint and format
uv run mypy                                        # strict types
uv run pytest --cov                                # tests, 90% branch coverage
uv run pytest -m e2e --no-cov                      # the real server over HTTP
uv run python scripts/check_size.py                # files <= 100 lines, functions <= 20
uv run vulture && uv run deptry src                # dead code, unused dependencies
uv run actionlint                                  # workflows
```

`uv run pytest -m live` talks to the real food2050 and ETH sites. Run it when you change a
parser; CI also runs it every weekday.

## Making a change

- Keep each change small and focused, with tests for new behaviour.
- New tools also go in the README's tool table, `scripts/container_smoke.py` and
  `tests/live/test_live_http.py`.
- Note anything users will notice in [CHANGELOG.md](CHANGELOG.md) under "Unreleased".

More detail, including how fixtures are recorded: [docs/development.md](docs/development.md).
