# Sources and their rules

Checked December 2026. This is our reading, not legal advice.

| Source | Used for | Access |
| --- | --- | --- |
| app.food2050.ch | UZH menus and prices | Public pages, no login. No robots.txt (404). No public API. |
| idapps.ethz.ch/cookpit-pub-services | ETH canteens and menus | Public JSON, no login. |
| www.mensa.uzh.ch | Finding UZH menu pages | Public pages; only read by `scripts/discover_uzh.py` in CI. |
| www.zfv.ch | UZH opening hours and closures; UZH addresses | Public pages, one per canteen, fetched at most once an hour. Addresses copied by hand. |
| uzh.ch semester dates | Which zfv.ch hours (term or break) apply | Copied by hand into `uzh/opening.py`; a live test fails when fewer than six months remain. |
| plaene.uzh.ch, ethz.ch room locator | Canteen rooms and coordinates | Public plans, copied by hand into `locations.json`; never fetched at run time. |

- **cookpit client id.** Requests send `client-id=ethz-wcms`, the id ethz.ch's own menu pages
  send. It is public but not documented for third parties. We keep volume low: facilities
  and each week's rotas are fetched at most once an hour per running server.
- **food2050.** We read the same page a browser gets, once per canteen and week, plus one
  detail page per dish when prices are needed, all cached for an hour.
- **Politeness.** At most four requests at a time; a User-Agent that names this project and
  links to the repository.
- **Content.** Menus are factual information published for the public. The server passes
  them to the user's assistant on request and does not republish or store them.

Superseded sources: `mensa.uzh.ch/de/menueplaene/...` (404 since the switch to food2050) and
`webservices.ethz.ch/gastro/v1/...` (redirects elsewhere). The pyMensa package used both.
