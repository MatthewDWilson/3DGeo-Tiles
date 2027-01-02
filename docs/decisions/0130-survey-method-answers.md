# ADR 0130: Building-style survey, answers to the method questions

- Status: accepted
- Date: 2026-12-27
- Workstream: I (regional building styles, ADR 0114)
- Context: `docs/reference/building-styles/README.md`, "Method questions the first pass raised", 1 to 8; FINDINGS.md item 13. The owner asked for the findings' open items to be worked through (hub #41, 26 December 2026, 21:49Z).

## Context

The first pass and the country-wide surveys raised eight method questions. They were left open, and every compiler answered them a little differently in each row's note. These are survey rules, inside workstream I's remit, so they are decided here and recorded, not put to the owner. Nothing here changes a pack, the pack schema, or a product.

## Decision

1. **`stock_share`'s denominator: a new column `stock_basis`.** Values: `dwellings`, `buildings`, `households`, `floor_area`, or empty when the share is empty or its basis is not stated.
   - The share is kept as the source gives it, rather than converted, because conversion needs figures the sources lack.
   - A share from a dwelling count is the preferred basis, and the note says so when another is used.
2. **Evidence per group of columns: a new column `evidence_detail`.** It is a list `group=evidence;...`.
   - Groups: `storeys`, `eras`, `walls`, `roofs`, `colours`, `windows`, `sizes`.
   - Values: the five evidence terms of the `evidence` column.
   - `evidence` stays as it is: the strongest evidence behind the row, for sorting.
   - `evidence_detail` is filled from the row's note. A group the note says nothing about is left out.
3. **Classes the seven do not hold:**
   - **Low blocks of flats** (two-storey multi-dwelling buildings: plexes, two-flats, four-in-a-block, garden flats) go in `terrace_row`. Like terraces, they are joined dwellings under one roof at house height.
   - **Mobile homes** go in `detached_house`.
   - **Informal housing** is a look of the class whose form it has (usually `terrace_row` or `detached_house`), named in the note. No eighth class is added: the pack format has eight archetypes and needs no more for this.
4. **Shops under flats:** `apartment` when there are two or more storeys of flats above the shop, otherwise `shop_commercial`. Rows written before this rule are not reclassified; their notes already say which reading was taken.
5. **Missing vocabulary:** these terms join the free vocabulary of the class table. The join script does not restrict terms; this list is for compilers.
   - `roof_forms`: `flat_parapet` (a low roof behind a parapet).
   - `roof_materials`: `earth` (beaten earth or mud on a flat roof), `paved_terrace`.
   - `wall_materials`: `tile_faced` (ceramic tile on the facade), `slate_hung`, `rammed_earth`, `cob`, `metal_siding`, `brick_veneer` (against `brick`, which means solid brick).
   - `shutters`: `roller` and `hinged`.

   The pack format's own gaps (an earth roof material, among others) are a separate matter: FINDINGS.md items 12 and 14, for the Phase 2 agent's schema.
6. **Era bins stay national.** Eras are descriptive (ADR 0115 §3) and nothing is conditioned on them, so each row keeps its source's bins and no harmonisation is attempted.
7. **Belts that cut across ISO 3166-2 units stay in words,** in the region's note: the Alps, the limestone belt, an arid interior. A unit still belongs to exactly one region.
8. **Wall material against wall look: a new column `wall_basis`,** with values `finish` (what the eye sees), `structure` (what the statistics count: load-bearing walls, frame) or empty.
   - Packs need the finish. Where the column says `structure`, the pack writer reads the finish from the note and the photographs, as was done for China (brick-concrete structure under tiled or rendered fronts).

## Consequences

- **The class tables gain three columns at the end,** in every country: `stock_basis`, `evidence_detail` and `wall_basis`.
  - The join script checks their vocabularies, and checks that `evidence_detail` names known groups and terms.
  - The new columns were filled in the same change, row by row from what each note says. Nothing is invented: a note that is silent leaves the cell empty. Of 1,498 rows, 1,170 have `evidence_detail`, 296 `stock_basis` and 171 `wall_basis`.
  - **Reading rules used:** where a group mixes evidence, the strongest is recorded, as for `evidence`. A note that calls a share judgement keeps judgement. Shutters and balconies count under `windows`, eaves under `roofs`. A wall share that separates render from bare block records the `finish`, even where the masonry total comes from structure statistics.
- **The survey README** replaces the open questions with these answers and links here.
- **No pack, schema or product changes.**
