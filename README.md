# Mensa MCP

![Mensa MCP answering find_meal with ETH dishes without milk under CHF 9, with prices and allergens](https://raw.githubusercontent.com/patrickemoore/mensa-mcp/main/docs/hero.png)

[![CI](https://github.com/patrickemoore/mensa-mcp/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/patrickemoore/mensa-mcp/actions/workflows/ci.yml?query=branch%3Amain)
[![Coverage](https://codecov.io/gh/patrickemoore/mensa-mcp/graph/badge.svg)](https://codecov.io/gh/patrickemoore/mensa-mcp)
[![Licence](https://img.shields.io/github/license/patrickemoore/mensa-mcp)](LICENSE)
[![Release](https://img.shields.io/github/v/release/patrickemoore/mensa-mcp)](https://github.com/patrickemoore/mensa-mcp/releases)

An [MCP](https://modelcontextprotocol.io) server for the canteens of the University of Zurich
(UZH) and ETH Zurich. Ask Claude or ChatGPT what's vegan on Irchel today, or for the cheapest
gluten-free lunch at ETH Zentrum, and it reads the current menus for you.

![Architecture: an MCP client calls Mensa MCP on Cloud Run (or locally through uvx), which reads food2050, cookpit and zfv.ch; a budget cap on Google Cloud can stop it](https://raw.githubusercontent.com/patrickemoore/mensa-mcp/main/docs/architecture.svg)

It also knows when each canteen is open (closed over Christmas, say), which open canteen is
nearest to you, and the nutrition and climate ratings the operators publish per dish. No
account or login is needed, because both universities publish their menus openly. UZH
canteens are run by ZFV and publish on food2050, whose pages embed the menu as structured
data; ETH canteens publish through ETH's cookpit service, which returns JSON. Responses are
cached for an hour, with at most four requests in flight.

<!-- mcp-name: io.github.patrickemoore/mensa-mcp -->

## What it does

| Tool | Returns | Read-only |
| --- | --- | --- |
| `list_mensas` | Canteens that publish menus (17 UZH, 15 ETH), by campus or university, with address, coordinates and room | Yes |
| `get_menu` | One canteen's dishes and opening hours for a day, and where to find it: line, description, vegan or vegetarian, allergens, prices, nutrition, climate rating | Yes |
| `get_week` | The same for every day of a week, Monday to Sunday | Yes |
| `find_meal` | Matching dishes across all canteens: campus, text, vegan, vegetarian, allergens to avoid, maximum student price | Yes |
| `opening_hours` | When canteens are open on a day, closures (weekends, public holidays, semester breaks) and whether they are open at a given time | Yes |
| `nearest_mensa` | The canteens closest to a latitude and longitude, with distance and hours, open ones only by default | Yes |
| `search` | Today's menus matching a dish or canteen name (for ChatGPT connectors) | Yes |
| `fetch` | One menu as a text document, by the id `search` returned (for ChatGPT connectors) | Yes |

Dates default to today in Zurich and accept `YYYY-MM-DD`, `today` or `tomorrow`; times
default to now. Allergens use the 14 that Swiss law names, mapped the same way for both
universities, so "no milk" means the same thing at UZH and ETH. See
[docs/data.md](docs/data.md).

## Demo

The hosted server needs no account or install. In Claude,
[add it as a custom connector](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mensa%20MCP&connectorUrl=https%3A%2F%2Fmensa-mcp-995004435250.europe-west6.run.app%2Fmcp)
(the link fills in the name and URL), or paste this URL under Settings → Connectors in
Claude or ChatGPT:

```
https://mensa-mcp-995004435250.europe-west6.run.app/mcp
```

Then ask "Find something without milk under 9 francs at ETH today". The image at the top
shows the `find_meal` answer for that question on 9 December 2026.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then add the server
to Claude Code:

```sh
claude mcp add mensa -- uvx mensa-mcp
```

For Claude Desktop, add this to `claude_desktop_config.json` and restart it:

```json
{
  "mcpServers": {
    "mensa": {
      "command": "uvx",
      "args": ["mensa-mcp"]
    }
  }
}
```

To run it as a remote connector over streamable HTTP, use
`mensa-mcp --http --host 0.0.0.0 --port 8000`. The endpoint is `/mcp`.

The hosted instance runs on Google Cloud Run in Zurich, scales to zero and has a hard
spending cap; see [docs/hosting.md](docs/hosting.md) and [docs/cost.md](docs/cost.md). In
Claude Code: `claude mcp add --transport http mensa <URL>`.

## Check it works

```sh
uvx mensa-mcp --version
```

Then ask your assistant something like:

- "What's for lunch at the Polyterrasse today?"
- "Find a vegan lunch under 8 francs on Irchel tomorrow."

The tests run against recorded pages (see [docs/development.md](docs/development.md)). A
daily workflow also checks every canteen against the live sites; its last run is on the
Actions tab.

## Security

- It only reads public menu pages. The hosted server keeps no accounts or tool arguments;
  Cloud Run keeps standard request logs for 30 days ([privacy policy](docs/privacy.md)).
- Report security problems privately as described in [SECURITY.md](SECURITY.md).
- Requests are few and cached, and carry a User-Agent that links to this repository.
- food2050 has no public API, so its page format can change. If it does, the server returns
  a clear error instead of wrong menus, and the daily live check flags it.
- Allergen data comes from the operators. If you have an allergy, check at the counter.

## Docs

[Design](docs/design.md) · [data and allergens](docs/data.md) ·
[sources and their rules](docs/sources.md) · [hosting](docs/hosting.md) ·
[cost](docs/cost.md) · [privacy](docs/privacy.md) · [development](docs/development.md) ·
[contributing](CONTRIBUTING.md) · [changelog](CHANGELOG.md)

## Licence

[Apache-2.0](LICENSE). Copyright Patrick Moore.

## Disclaimer

Mensa MCP is an independent project, not affiliated with UZH, ETH Zurich, ZFV, SV Group or
food2050, and it comes with no warranty. You are responsible for using it within the menu
sources' terms. Menus, prices and allergens come from the operators and may be wrong, so
check allergens at the counter. See [docs/disclaimer.md](docs/disclaimer.md).
