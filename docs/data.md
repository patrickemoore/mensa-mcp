# Data and allergens

## Ids and campuses

Canteen ids are `uzh:<key>` (from `uzh/outlets.json`) and `eth:<slug of the name>`, for
example `uzh:obere-mensa` and `eth:mensa-polyterrasse`. Tools also accept names, matched
case-insensitively ("Polyterrasse", "obere mensa").

Campuses: `zentrum`, `irchel`, `oerlikon`, `hoenggerberg`, `basel`, `other`. ETH campuses come
from the canteen's page on ethz.ch, or its postcode. UZH campuses are set by hand.

Untere Mensa and Cafeteria Seerose serve lunch and dinner from separate menus, so each has a
`-dinner` entry as well.

## Locations

Every canteen carries a `location`: street `address`, `lat`/`lon` (WGS84), the `building`,
`floor` and `room` as signposted on site, a `where` line that reads like a room sign
("MM B 79, Leonhardstrasse 34, Under the Polyterrasse, ...") and a `map_url` to the
university's own plan of that room. They live in `locations.json`, checked by hand in
December 2026:

- UZH: building, floor, room and building coordinates from the UZH building plans
  (plaene.uzh.ch), street addresses from each canteen's zfv.ch page.
- ETH: room codes from each canteen's page on ethz.ch, coordinates from ETH's room locator
  (ethz.ch/en/utils/location.html), addresses from cookpit.

An ETH canteen that appears in cookpit but not yet in `locations.json` still gets its
building, floor and address from cookpit, without coordinates. A test fails when the
canteen list and `locations.json` drift apart.

## Prices

One entry per customer group: `student`, `staff`, `external`, in CHF. cookpit groups such as
"internal & students" or "all visitors" are expanded into each group they cover.

## Allergens

Both sources are mapped to the 14 allergens of Swiss and EU food law:

`gluten`, `crustaceans`, `eggs`, `fish`, `peanuts`, `soy`, `milk`, `nuts`, `celery`,
`mustard`, `sesame`, `sulphites`, `lupin`, `molluscs`.

| food2050 `externalId` | cookpit description | ours |
| --- | --- | --- |
| `cerealsContainingGluten`, `wheat`, `rye`, `barley`, `oats`, `spelt` | gluten wheat | `gluten` |
| `soybeans` | soya | `soy` |
| `almond`, `hazelnut`, `walnut`, ... | nuts | `nuts` |
| `sulphurDioxideAndSulphites` | sulfites | `sulphites` |
| `milk` | milk, lactose | `milk` |

Anything not recognised is passed through in lower case. `exclude_allergens` accepts the same
words, plus cookpit's spellings ("soya", "lactose").

## Flags

`vegan` and `vegetarian` come from food2050's `isVegan`/`isVegetarian` and cookpit's meal
classes "Vegan"/"Vegetarian". Vegan dishes are always vegetarian too. UZH dishes also carry
food2050's climate rating (`LOW`, `MEDIUM`, `HIGH`).

## Nutrition and climate

Each dish can carry `nutrition`: energy (kcal), protein, fat, saturated fat, carbohydrates,
sugar, fibre and salt, all per 100 g as the operators publish them.

- UZH: from the dish's food2050 detail page, so only where prices are fetched (`get_menu`,
  `get_week`, not `find_meal` without a price filter). food2050 adds the serving weight and
  its energy (`serving_g`, `serving_kcal`), the climate rating, and `balanced`, its
  balanced-plate rating after the Swiss Society for Nutrition's plate model.
- ETH: from cookpit, which gives kJ and kcal per 100 g (we use kcal) but no fibre, plus
  `co2_kg` (kg CO2-eq per serving) and `eco_score` (A+ best, E- worst). Some dishes carry
  only zeros; those get no nutrition rather than zeros.

## Opening hours

`opening_hours`, `nearest_mensa` and every menu (`hours`) say whether a canteen is `open`,
`closed` or `unknown` on a day, with the `periods` it is open (labelled, e.g. `lunch`,
`Essensausgabe`, `Bar`) and, for a given time, `is_open`.

- ETH: cookpit's weekly rotas. The narrowest rota covering the date wins; a weekday without
  hours is closed; no rota means `unknown`.
- UZH: the free-text hours on each canteen's zfv.ch page, read line by line. Date ranges
  marked "geschlossen" or listed under "Betriebsferien" are closures. Hours under
  "Hauptsemester" apply during UZH's lecture periods, those under "Zwischensemester" or
  "Nebensemester" between them, unlabelled ones always. Public holidays of the canton of
  Zurich (Christmas, Easter, Ascension, Whit Monday, 1 August, ...) are closed. When no rule
  covers the date (e.g. a page that only lists term hours, in a break), the answer is
  `unknown` and `note` carries the page's own text, so the assistant can read it.
- When a source can't be read, hours are `unknown` with the reason; the menu still comes back.

`nearest_mensa` ranks canteens with coordinates by straight-line distance and, by default,
keeps only those known to be open at the time (or that day when no time is given).
