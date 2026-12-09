# mensa-mcp

An [MCP](https://modelcontextprotocol.io) server for the canteens of the University of Zurich
(UZH) and ETH Zurich. Ask Claude or ChatGPT what's vegan on Irchel today, or for the cheapest
gluten-free lunch at ETH Zentrum, and it reads the current menus for you.

It also knows when each canteen is open (closed over Christmas, say), which open canteen is
nearest to you, and the nutrition and climate ratings the operators publish per dish. No
account or login is needed, because both universities publish their menus openly.

![Architecture: an MCP client talks to mensa-mcp, which reads UZH menus from food2050 and ETH menus from cookpit, with a one-hour in-memory cache](https://raw.githubusercontent.com/patrickemoore/mensa-mcp/main/docs/architecture.svg)

UZH canteens are run by ZFV and publish on food2050, whose pages embed the menu as
structured data. ETH canteens publish through ETH's cookpit service, which returns JSON.
Responses are cached for an hour, with at most four requests in flight.

<!-- mcp-name: io.github.patrickemoore/mensa-mcp -->

## What it does

| Tool | Returns |
| --- | --- |
| `list_mensas` | Canteens that publish menus (17 UZH, 15 ETH), by campus or university, with address, coordinates and room |
| `get_menu` | One canteen's dishes and opening hours for a day, and where to find it: line, description, vegan or vegetarian, allergens, prices, nutrition, climate rating |
| `get_week` | The same for every day of a week, Monday to Sunday |
| `find_meal` | Matching dishes across all canteens: campus, text, vegan, vegetarian, allergens to avoid, maximum student price |
| `opening_hours` | When canteens are open on a day, closures (weekends, public holidays, semester breaks) and whether they are open at a given time |
| `nearest_mensa` | The canteens closest to a latitude and longitude, with distance and hours, open ones only by default |
| `search` | Today's menus matching a dish or canteen name (for ChatGPT connectors) |
| `fetch` | One menu as a text document, by the id `search` returned (for ChatGPT connectors) |

All tools are read-only. Dates default to today in Zurich and accept `YYYY-MM-DD`, `today`
or `tomorrow`; times default to now. Opening hours come from cookpit for ETH and from each
canteen's zfv.ch page for UZH. Allergens use the 14 that Swiss law names, mapped the same way for both
universities, so "no milk" means the same thing at UZH and ETH. See
[docs/data.md](docs/data.md).

## Quick setup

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

### Hosted

Nothing to install. In Claude, [add it as a custom connector](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mensa%20MCP&connectorUrl=https%3A%2F%2Fmensa-mcp-995004435250.europe-west6.run.app%2Fmcp)
(the link fills in the name and URL), or paste this URL under Settings → Connectors in
Claude or ChatGPT, or run `claude mcp add --transport http mensa URL` in Claude Code.

```
https://mensa-mcp-995004435250.europe-west6.run.app/mcp
```

It runs on Google Cloud Run in Zurich, needs no sign-in, scales to zero and has a hard
spending cap; see [docs/hosting.md](docs/hosting.md) and [docs/cost.md](docs/cost.md).

## Check that it works

```sh
uvx mensa-mcp --version
```

Then ask your assistant something like:

- "What's for lunch at the Polyterrasse today?"
- "Find a vegan lunch under 8 francs on Irchel tomorrow."
- "Which ETH Zentrum canteens have something without gluten or milk today, and where are they?"
- "Compare the Obere Mensa and the Untere Mensa menus for Friday."

The tests run against recorded pages (see [docs/development.md](docs/development.md)). A
daily workflow also checks every canteen against the live sites; its last run is on the
Actions tab.

## Good to know

- It only reads public menu pages and keeps nothing about you beyond request logs.
- Requests are few and cached, and carry a User-Agent that links to this repository.
- food2050 has no public API, so its page format can change. If it does, the server returns
  a clear error instead of wrong menus, and the daily live check flags it.
- Allergen data comes from the operators. If you have an allergy, check at the counter.

More: [design](docs/design.md) · [data and allergens](docs/data.md) ·
[sources and their rules](docs/sources.md) · [hosting](docs/hosting.md) ·
[cost](docs/cost.md) · [development](docs/development.md)

## Privacy and support

The hosted server keeps no accounts or tool arguments; Cloud Run keeps standard request logs
for 30 days. See the [privacy policy](docs/privacy.md). For help, open an
[issue](https://github.com/patrickemoore/mensa-mcp/issues); report security problems
privately as described in [SECURITY.md](SECURITY.md).

## Disclaimer

mensa-mcp is an independent project, not affiliated with UZH, ETH Zurich, ZFV, SV Group or
food2050. It comes with no warranty, and menus, prices and allergens may be wrong or out of
date. Use it in line with the sources' terms. See [docs/disclaimer.md](docs/disclaimer.md).
