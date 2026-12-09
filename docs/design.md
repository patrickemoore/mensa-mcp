# Design

## Layout

```
src/mensa_mcp/
  uzh/         food2050: RSC payload reader (flight.py), page parser, provider, outlets.json
  eth/         cookpit: parser and provider
  fetch.py     shared httpx client, one-hour cache, four requests at a time
  service.py   both providers behind one interface; name matching
  search.py    find_meal's filters and fan-out across canteens
  server/      FastMCP app, one module per tool, plain-text rendering for fetch
```

## Decisions

- **Read food2050's server-rendered payload, not its HTML.** The week page is a Next.js app
  router page. The menu sits in `self.__next_f.push(...)` chunks as React Server Components
  rows. Repeated objects are written as references (`"$25:props:outlet:..."`) to an earlier
  row, so the reader resolves them before walking the tree by `__typename` (`Outlet`,
  `OutletMenuItemDish`, `ResolvedPrice`). This is sturdier than CSS selectors and needs no
  browser.
- **Fail loudly.** If a week page has no `Outlet` with a weekly calendar, the tool raises
  "food2050 changed its page format" instead of reporting a closed canteen. An empty week with
  the structure present is a real closure (holidays) and gives an empty menu with a note.
- **English pages.** food2050 serves English dish names and price categories under `/en/`.
- **Other weeks by query.** A week page takes `?week=<ISO week>&year=<ISO year>`.
- **Prices cost a request per dish.** food2050 only shows prices on each dish's detail page.
  `get_menu` fetches them (three to seven requests per canteen, cached). `find_meal` skips
  them unless a price limit is given, and then only for canteens with a candidate dish.
- **A fixed outlet list.** Discovering outlets means crawling mensa.uzh.ch, then zfv.ch, then
  following redirects on food2050, about 40 requests. That runs in CI
  (`scripts/discover_uzh.py`), and the result lives in `uzh/outlets.json`.
- **cookpit rotas.** `weeklyrotas?valid-after=<monday>` returns every rota still valid, in
  pages of 50, mixed: long ones carry only opening hours, one-week ones carry dishes. For a
  day the server takes the narrowest rota that has dishes for that weekday. A dish named
  `novalue` is a placeholder for one not announced yet and is skipped.
- **Only canteens with menus.** ETH facilities with publication type 2 publish opening hours
  only, and five UZH places embed no menu, so neither is listed.
- **Embeddable.** `register(server)` adds the tools to any FastMCP server, so olat-mcp can
  include them without running a second server.
- **Errors.** Source and input errors reach the model as plain messages; anything else is
  masked by FastMCP. `find_meal` lists canteens it could not read under `unavailable`
  instead of failing the whole search.
