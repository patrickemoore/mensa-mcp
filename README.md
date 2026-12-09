# mensa-mcp

An [MCP](https://modelcontextprotocol.io) server that answers "what's for lunch?" for the
canteens of the University of Zurich (UZH) and ETH Zurich. Ask Claude or ChatGPT for today's
vegan options on Irchel, or the cheapest meal at ETH Zentrum without gluten, and it reads the
current menus for you.

It needs no account and no login: both universities publish their menus openly. Run it on
your own computer, host it as a public connector, or add its tools to another server such as
[olat-mcp](https://github.com/patrickemoore/olat-mcp).

## What it does

| Tool | Returns | Read-only |
| --- | --- | --- |
| `list_mensas` | Canteens that publish menus (17 UZH, 15 ETH), filtered by campus or university | yes |
| `get_menu` | One canteen's dishes for a day: line, description, vegan/vegetarian, allergens, student/staff/external prices | yes |
| `find_meal` | Dishes across all canteens matching filters: campus, text, vegan, vegetarian, allergens to avoid, maximum student price | yes |
| `search` | Today's menus matching a dish or canteen name (for ChatGPT connectors) | yes |
| `fetch` | One menu as a text document, by the id `search` returned (for ChatGPT connectors) | yes |

Dates default to today in Zurich and accept `YYYY-MM-DD`, `today` or `tomorrow`. Allergens
use one vocabulary for both universities (the 14 allergens Swiss law names), so "no milk"
works the same at UZH and ETH. Details in [docs/data.md](docs/data.md).

Where the data comes from:

- **UZH** canteens are run by ZFV and publish on food2050. Their pages embed the menu as
  structured data, which the server reads with a plain HTTP request.
- **ETH** canteens publish through ETH's cookpit service, which returns JSON.

Responses are cached for an hour, and requests are limited to four at a time.

## Quick setup

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). Then, for Claude Code:

```sh
claude mcp add mensa -- uvx --from git+https://github.com/patrickemoore/mensa-mcp mensa-mcp
```

For Claude Desktop, add this to `claude_desktop_config.json` and restart it:

```json
{
  "mcpServers": {
    "mensa": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/patrickemoore/mensa-mcp", "mensa-mcp"]
    }
  }
}
```

To serve it over streamable HTTP instead (for a remote connector), run
`mensa-mcp --http --host 0.0.0.0 --port 8000`; the endpoint is `/mcp`.

### Hosted

A public instance runs on Google Cloud Run in Zurich, scales to zero and has a hard spending
cap; see [docs/hosting.md](docs/hosting.md) and [docs/cost.md](docs/cost.md).

### Inside another server

```python
from mensa_mcp.server.app import register

register(my_fastmcp_server)  # adds list_mensas, get_menu, find_meal, search, fetch
```

## Check that it works

```sh
uvx --from git+https://github.com/patrickemoore/mensa-mcp mensa-mcp --version
```

Then ask your assistant "What's for lunch at the Polyterrasse today?". The tests run against
recorded pages (see [docs/development.md](docs/development.md)); a daily workflow also checks
every canteen against the live sites, and its last run shows on the Actions tab.

## Good to know

- Read-only: the server only reads public menu pages. It stores nothing about you.
- Requests are few and cached, and it identifies itself with a User-Agent that links here.
- food2050 has no public API, so its page format can change. The server then fails with a
  clear error rather than returning wrong menus, and the daily live check flags it.
- Allergen data comes from the operators. If you have an allergy, confirm at the counter.

More: [design](docs/design.md) · [data and allergens](docs/data.md) ·
[sources and their rules](docs/sources.md) · [hosting](docs/hosting.md) ·
[cost](docs/cost.md) · [development](docs/development.md)

## Disclaimer

mensa-mcp is an independent project, not affiliated with UZH, ETH Zurich, ZFV, SV Group or
food2050. It comes with no warranty; menus, prices and allergens may be wrong or out of date.
Use it in line with the sources' terms. See [docs/disclaimer.md](docs/disclaimer.md).
