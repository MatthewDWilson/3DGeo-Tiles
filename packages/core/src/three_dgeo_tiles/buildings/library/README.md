# Building style library

Regional building style packs and the materials they draw on (ADR 0115; workstream I, ADR 0114).

A build reads a pack only when the style chosen with `--style` names it with `building.pack` (ADR 0115 step 2); no shipped style does, so default products are unchanged by anything here. To make or improve a pack, see `docs/ADD-A-STYLE-PACK.md`.

## Files

| File | Content |
|---|---|
| `VERSION` | The library's version. Any change to a locked file is a new version. |
| `materials.json` | Wall and roof materials, shared by all packs: a generator name, its parameters in metres, the real repeat, roughness and credit. |
| `packs/<region_id>.json` | One pack per survey region; ids are those of `docs/reference/building-styles/tables/regions.csv`. For a country without survey regions, one country-wide pack `<iso3>-country`: revised from the country's survey page (`docs/reference/building-styles/<ISO3>.md`, one region for the whole country). |
| `shared.json` | Looks that are the same in many countries (ids start `intl-`): a curtain-wall tower, a steel portal shed. A pack takes one with `{"use": id, "weight": w}` and may override `typical`, `wall_palette` and `roof`. |
| `national/<iso3>.json` | Looks used in more than one region of a country, taken the same way by that country's packs. |
| `pack.schema.json`, `shared.schema.json`, `national.schema.json`, `materials.schema.json` | JSON Schemas. `three_dgeo_tiles.buildings.packs` validates every file and adds the cross-checks a schema cannot express. |
| `catalogue.json`, `catalogue/<pack_id>.json` | What people write: for each look, a description, the evidence behind it and the survey page; for each material, notes. Shared and national looks and the materials are in `catalogue.json`; each pack's own looks are in its file under `catalogue/`. |
| `geography.json` | Where each pack applies (P2-57): ISO 3166-2 subdivisions for a regional pack, GSS codes (`gss`) for England's: its ONS regions and every county and district in them, from `tables/GBR-gss.csv`, the ISO 3166-1 code alone for a country pack; `auto: false` for a pack reached only by name. Generated from the survey tables by `scripts/catalogue/building_geography.py`, never edited by hand. Locked, but not part of a pack's hash. |
| `library.lock` | The sha256 of `VERSION`, `materials.json`, the shared and national looks and every pack. A unit test compares it with the files. |

## A pack

A pack holds, per archetype (ADR 0075), **five to seven looks** (three to seven for towers), each with a weight. A look bundles what goes together:
- the wall material and its colours;
- window, frame and trim parameters, with `bay_m` and `storey_m` (the wall fitting of ADR 0078);
- the roof materials, and the colours used where the orthophoto could not show the roof;
- door colours;
- `typical`: the look's typical building (storeys, width, depth, roof form), which the gallery draws.

`no_lidar` gives storeys, storey height, roof forms and pitch for sites without LiDAR.

Looks are few because each distinct look in a tile costs texture bytes; variety comes from the colours, which are free. `eaves_m`, `balcony`, `porch`, `base` and `ground` are kept in the format; the products draw them as the facade renderer (workstream H) adds each one. `base` takes one fixed `colour`, a `palette` that varies from building to building (drawn from the look's own `base` seed sub-stream) or a `lightness` relative to the wall, in that order of precedence. `balcony` may give a `form` (`open`, the default, or `enclosed`) and a `palette` drawn per building from the look's own `balcony` seed sub-stream; without a palette the renderer uses its documented fallback colour.

A pack is a **prior** from the building-style survey (`docs/reference/building-styles/`), not a measurement. Its `evidence` block and `catalogue.json` say what stands behind each look.

## Changing the library

1. Edit `materials.json`, a pack or `catalogue.json`.
2. Bump `VERSION` and add a line to `CHANGELOG.md`.
3. Refresh the lock: `pixi run python -m three_dgeo_tiles.buildings.packs --write-lock`.
4. Build the gallery and look: `pixi run python scripts/catalogue/building_gallery.py --out <dir> --serve <port>` (see `docs/catalogue/building-gallery.md`).

## Licence

See `LICENCE.md`.
