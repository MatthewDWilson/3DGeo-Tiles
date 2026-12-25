# Building style library: changelog

## 0.7.0 — 2026-12-26

- France, Mexico and Japan (pack version 0.3.0): wall and roof colours of the commoner looks corrected against 97 Wikimedia Commons photographs (`docs/reference/building-styles/photos/`). Changes include lighter, browner northern French brick and weathered roofs; dustier, more varied Mexican colonia colours; and dark sidings on Japanese houses.

## 0.6.0 — 2026-12-26

- The last 38 country-wide packs revised from their country surveys (pack version 0.2.0), so all 128 rest on a survey. 25 packs in all are at medium confidence and 103 at low.

## 0.5.0 — 2026-12-25

- 90 country-wide packs revised from their country surveys (pack version 0.2.0): weights between looks now follow census and register figures where they exist, some looks were added or dropped, and each look's catalogue entry names its evidence. 22 packs are at medium confidence and 68 at low; colours and windows are judgement in all of them, because no photograph could be viewed.

## 0.4.0 — 2026-12-25

- Country-wide packs `<iso3>-country` for 128 countries the survey does not cover yet (Europe, Asia, the Pacific, Latin America and the Caribbean, Africa and the Middle East; 6,028 looks). They are first drafts from general knowledge, with no sources consulted: confidence is low, and each pack's note says which regions would need their own pack.
- The catalogue entries of the packs moved from `catalogue.json` to one file per pack, `catalogue/<pack_id>.json` (the single file had passed the repository's 2 MB limit). `packs.load_catalogue()` reads both.

## 0.3.0 — 2026-12-24

- A pack for every region of the survey: 71 packs, 3,425 looks.
- National looks: `national/<iso3>.json`, one file per country, for looks used in more than one of its regions (321 looks). Packs take them with `use`, as they take shared looks, and may now override `roof` as well as `typical` and `wall_palette`.
- Materials: log wall, timber wall shingle, pebbledash (22 wall and 17 roof materials).

## 0.2.0 — 2026-12-24

- After the owner's look at the first pack (hub #41, 2026-12-23): 5 to 7 looks per class (the schema allows 7), dark buildings as looks of their own, houses that are not rectangles, and clearer doors.
- Pack schema, all optional: `typical.plan` (`rect`, `L`, `T`, `U`) and `typical.wing_m`; `porch` (stoop, porch, veranda, recessed, canopy, arcade); `door.kind`, `door.width_m`, `door.height_m`; four more roof forms for a look's typical building (`half_hip`, `gambrel`, `mansard`, `sawtooth`). `no_lidar.roof_forms` is unchanged.
- Materials: 7 more wall materials (vertical timber boards, hung tile or slate, flint, flat metal panel, adobe, bare hollow clay block, ceramic tile) and 5 more roof materials (plain clay tile, timber shingle, thatch, stone slab, green roof). 19 wall and 17 roof materials in all.
- Packs: `nzl-canterbury` 0.2.0, and a first pack for each of the other nine pilot countries.

## 0.1.0 — 2026-12-23

- The first library: 12 wall and 12 roof materials, the pack and materials schemas, and the first New Zealand packs. Nothing in a build reads it yet (ADR 0115).
