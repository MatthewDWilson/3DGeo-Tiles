# ADR 0150: one combined change to the output fields for v1.0

- **Status:** accepted. The owner, hub #65, 13:34Z 29 December 2026: "ADR 150 approved."
- **Date:** 30 December 2026

## Context

At least six pieces of v1.0 work add fields to the products (the owner's v1.0 work plan, 29 December, "Order of work" step 1):

1. an overall licence, software version and commit for every product;
2. each tree's model version, digest and credit (ADR 0149, accepted but not built);
3. where each tree's species came from (vegetation from land cover);
4. the evidence type of each main property, and a link to the provenance graph;
5. user-supplied buildings, with their licence and evidence type;
6. heights in a second, global datum (the datum decision of 25 December).

Done one at a time, each would need its own approval, rebuild and change for users. This ADR settles them together, so the owner approves once and every site is rebuilt once. The style pack version on each building is already recorded, from 0.259.0 (ADR 0149, #315).

This ADR fixes **names, values and where each field lives**. How each value is computed is designed in the work items that fill them (`docs/V1-PLAN.md`). The provenance graph file gets its own ADR (V5b).

## Decision

### 1. Product labels: licence, credits, version and commit

**The overall licence is worked out from the sources actually used,** never from a fixed setting:
- **ODbL-1.0** if any feature or property came from OpenStreetMap, directly or through Overture. Gap-filling counts. This is the default case.
- **Otherwise:** the licence the user asks for (`--licence`), accepted only if every source allows it. With no request, the most permissive licence that every source allows, from a short table kept in `licences.py` (for example CC-BY-4.0 when every source is CC BY 4.0, CC0 or public domain).
- **Restricted sources** (ADR 0105) keep their marking. If a restricted source's terms conflict with ODbL (for example CC BY-NC-SA together with OpenStreetMap data), the product is marked `private use only` and `publish` refuses it.
- All licence wording lives in one place, so a ruling by the OSMF Licensing Working Group changes one file.

**Where each label goes:**

| Field | glTF tiles (`asset`) | `tileset.json` (`asset.extras`) | Manifest and `attribution.json` | Viewer |
|---|---|---|---|---|
| Overall licence, for example `ODbL-1.0` | in `copyright` | `licence` | `licence`, plus the reason (the source IDs that require it) | shown with the credits |
| Short credits ("© OpenStreetMap contributors; Overture; LINZ; …") | in `copyright` | `credits` | the full credit list (as today) | on screen, from `copyright` |
| Software version | `generator`, as today | `software_version` | `software_version` | |
| Git commit | | `software_commit`: the full SHA, or `unknown`, with `+dirty` for uncommitted changes | `software_commit` | |
| Product ID | | `product_id` | as today | |

- **Why the commit isn't inside each glTF file:** the licence and credits depend only on the sources, which are already in the stage fingerprints, so writing them into the tiles costs no extra rebuild. The commit changes with every change to the code. Written into each glTF file, it would force every tile to be rewritten. It is written by the final, cheap publish step into `tileset.json` and the manifest, which every client reads first. A new commit with no other change therefore re-runs only that step (03-licences, part 1, point 6).
- **Generator string:** today it carries the version, which already changes the tiles at each release. It becomes `3dgeo-tiles` plus the `algorithm_version` of the tiles stage, so a release that changes no tile code reuses the tiles. The full version moves to `tileset.json`.

### 2. Trees: model and species

New companion columns, also in the tree instance metadata (the `EXT_instance_features` property table):

| Field | Values | Set by |
|---|---|---|
| `model_name` | the library model, for example `oak_medium`. This is today's `style_choices.detail_model`, which stays as well | vegetation stage |
| `model_version` | for example `1.2.0` (ADR 0149) | vegetation stage |
| `model_sha256` | the model's digest (ADR 0149). Companion only, not in the tile tables: see the note below | vegetation stage |
| `species_source` | `user`, `recorded`, `city`, `local_land_cover`, `global_land_cover` or `generic` | vegetation stage (vegetation from land cover) |

- **Manifest:** the `models` list of ADR 0149 (`name`, `version`, `sha256`, `licence`, `credit`), sorted by name.
- **The digest stays out of the tiles (note, 31 December 2026, PR #404).** In the tiles each tree carries `model_name` and `model_version`; the manifest's `models` list maps that pair to the digest (with the model's scientific name, licence and credit), and every pair in the tiles appears exactly once there (a test checks it). Measured on the Kaiapoi fixture with instancing on, the four fields in every table made the detail tiles 15.8% larger (417,576 to 483,368 bytes), and the digest was most of it: 111,744 bytes raw (64 bytes in each of 1,746 instance rows), against 27,600 for name and version. Without the digest in the tables the detail tiles are 5.9% larger than before (442,372 bytes). Re-measured on top of the evidence columns (0.296.0): 451,440 to 476,236 bytes, 5.5% larger (the same 24,796 bytes). The companion keeps all three, at about 1 kB.
- **QA:** the share of trees for each `species_source` value, and the number of trees that found no species matching their shape.
- **Before species from land cover is built,** `species_source` is `city` where a city mix was used, `recorded` for inventory or OSM taxa, `user` for user areas, and otherwise `generic`.

### 3. Evidence type of each main property

Four new companion columns on every feature, each `observed`, `modelled` or `invented`:

| Column | Meaning |
|---|---|
| `evidence_position` | where the feature is |
| `evidence_shape` | its outline or form |
| `evidence_height` | its height |
| `evidence_appearance` | its colour and material |

- **Definitions:**
  - `observed`: measured from a locked source at this place (LiDAR, an official model, an orthophoto sample, a mapped outline);
  - `modelled`: computed from observed data by a stated method, or taken from a lower-accuracy global product (GLO-30, GEDTM30, Google Open Buildings heights, the canopy raster);
  - `invented`: generated by rule or seed with no measurement at this place (style choices, template storeys, the 6 m default height).
- **Derived from existing fields,** as a table in code covering every case. For example: `height_source` `lidar` gives observed, `model` gives modelled, and `procedural` gives invented. `synthetic_appearance` 1 gives invented. A sampled `roof_colour_observed` gives observed.
- **Tile metadata:** the four values travel in the feature property tables too, so the viewer can filter by them.
- **QA:** the share of each value per layer.

### 4. Recipe link

- **Column and property:** `recipe_id`, a short ID (the first 16 hex characters of a sha256) on every feature, in the companion and in the tile property tables.
- **What it identifies:** features made the same way share one recipe (the same sources, stage, algorithm version, style version and evidence types).
- **What stays on the feature:** values that differ per feature (seeds, measurements).
- **Where recipes live:** the recipes, and the graph that links them to sources and software, are in the provenance file designed in V5b. This ADR reserves the field, so the rebuild for v1.0 carries it.

### 5. User-supplied buildings

- **Sources:** a user can supply buildings as 3D Tiles or CityJSON, with their licence, reference system and evidence type. This extends the official-buildings path of ADR 0046 and ADR 0141.
- **`height_source`:** a new value, `supplied`, alongside `official`.
- **New companion column `supplied_evidence`:** `official`, `reconstructed_from_imagery` or `user_model`, as the user declares. Never called "official" unless it is.
- **Licence:** the supplied source enters the licence calculation of section 1 like any locked source. If it is restricted, the restricted-source check applies.

### 6. A second, global height

New companion columns on buildings, trees and canopy, beside the existing heights in the output datum:
- `lon_deg` and `lat_deg`: the representative point, in WGS 84;
- `ground_elev_egm2008_m`: the ground height in EGM2008.

`vertical_datum` keeps naming the datum of every other `*_elev_*` column. From v1.0, that is the elevation source's datum or the user's choice.

### Versions and compatibility

- **Feature metadata schema:** 1.4.0 becomes **1.6.0** (first written as 1.5.0, a number the seasonal schema already used for 1.4.0 plus phenology; the seasonal schema becomes 1.7.0; renumbered 31 December 2026, no field changed). Every change is an addition. A reader of 1.4.0 still works, and readers treat a missing column as unknown.
- **Companion schema:** gains these columns, all nullable.
- **Old products** stay valid and are not rewritten. They are rebuilt once, after the v1.0 work items that fill these fields have merged ("rebuild once, then validate").
- **Size:** one extra string per feature for `recipe_id` and four short strings for evidence. The overhead is measured on Christchurch before merge and reported, against the plan's 25% budget for optional detail.

## Consequences

- One approval, one rebuild, one change for users.
- **The fields land in order,** each with its own small PR, determinism check and validator run:
  1. labels (section 1);
  2. tree model fields (section 2, needs m12's catalogue versions);
  3. evidence types (section 3);
  4. `recipe_id` (section 4, with V5b);
  5. supplied buildings (section 5);
  6. the global height (section 6, with the datum work).
- **What triggers the rebuild:** a field may merge before its values are complete, for example `species_source` before land cover. The sites are rebuilt only when all six are in.
- Plan §5.4–5.6 gains an amendment note listing these fields, approved by the owner.

## Alternatives considered

- **One approval per field as each piece of work arrives:** rejected, because it means six approvals and up to six rebuilds.
- **The commit inside every glTF file:** rejected, because it rewrites every tile at every commit. `tileset.json` is read first by every client, and the glTF `copyright` still carries the licence.
- **A single `evidence` JSON column:** rejected, because four plain columns can be filtered directly in GIS tools and in the viewer.
