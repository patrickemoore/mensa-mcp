# Changelog

What changed for people using Mensa MCP. Versions follow [semantic versioning](https://semver.org).

## Unreleased

- Tools have human-readable titles, and the server has an icon.
- The README opens with a screenshot of the server at work, and lists a hosted demo.

## 0.2.0 (9 December 2026)

- New tools: `opening_hours` (open or closed on a day, holidays and semester breaks),
  `nearest_mensa` (the closest open canteens to a point) and `get_week` (Monday to Sunday).
- Menus include opening hours, and dishes include nutrition per 100 g and climate ratings
  where the operator publishes them.
- Every canteen has an address, coordinates and a room.

## 0.1.0 (9 December 2026)

- First release: `list_mensas`, `get_menu`, `find_meal`, `search` and `fetch` for 17 UZH and
  15 ETH canteens, with allergens, prices for students, staff and guests, and a one-hour cache.
- On PyPI (`uvx mensa-mcp`), the MCP Registry and ghcr.io, and hosted on Cloud Run.
