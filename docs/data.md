# Data and allergens

## Ids and campuses

Canteen ids are `uzh:<key>` (from `uzh/outlets.json`) and `eth:<slug of the name>`, for
example `uzh:obere-mensa` and `eth:mensa-polyterrasse`. Tools also accept names, matched
case-insensitively ("Polyterrasse", "obere mensa").

Campuses: `zentrum`, `irchel`, `oerlikon`, `hoenggerberg`, `basel`, `other`. ETH campuses come
from the canteen's page on ethz.ch, or its postcode. UZH campuses are set by hand.

Untere Mensa and Cafeteria Seerose serve lunch and dinner from separate menus, so each has a
`-dinner` entry as well.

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
