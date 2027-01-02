# ADR 0019: M9 style profile, companion, QA report, publish and LOD tuning

- **Status:** accepted
- **Date:** 2026-12-10
- **Context:** plan §5.6, §5.8, §5.10 and §7 M9. The plan fixes what M9 delivers. This ADR records the choices it leaves open and the measured evidence.

## Decisions

1. **Style profile (`styles/schema.json`, `styles/default.json`).**
   - **Format:** JSON Schema 2020-12, validated with `jsonschema`. Every object rejects unknown keys.
   - **Rules beyond the schema:** every palette or weight group needs a positive sum, and weights are normalised to 1. Tree archetype bands need an `inf` band as the fallback.
   - **What the style controls:**
     - building facade palettes by group (residential, commercial, industrial, other);
     - the roof fallback palette, plus facade and roof roughness;
     - road surface colour and roughness by class, and road widths;
     - tree archetype weights by height band, crown palette, trunk and canopy colours;
     - water colour, alpha and roughness.
   - These keys left `config/pipeline.yml`, which now holds only algorithm parameters.
   - **Measured first:** a roof keeps its orthophoto colour whenever at least 30 pixels observe it (99.8% of buildings). Only unobserved roofs get a seeded fallback colour. Facades are always generated, so `synthetic_appearance = 1`.
   - **Facade groups:** from the Overture `subtype`, then `class`. Residential takes residential/house/terrace/detached/apartments; commercial takes commercial/retail/office; industrial takes industrial/warehouse. Everything else, including the 99.6% of footprints with no class, is `other`.
   - **Seeds (§5.10):** `int(sha256(f"{feature_id}|{id}@{version}|{global_seed}")[:16], 16)`, used with PCG64. Each building or tree gets one generator, and its choices are drawn in a fixed order. Seeds and choices are stored in the companion as `style_seed` and `style_choices` (JSON).
   - **Provenance:** every generated feature carries `style_profile = <id>@<version>`, both in the tile property table and in the companion.
   - **Scope is advisory:** a profile whose scope excludes the AOI's country logs a warning and never blocks.
   - **Default water roughness:** 0.35 instead of M7's 0.2, to soften the specular glint seen in the M7 screenshots.

2. **Style fingerprints.**
   - A stage with `consumes_style = True` puts the profile's sha256 (of its canonical JSON) into its fingerprint. Those stages are buildings, transport, water, vegetation and tiles; tiles copies the profile into the product.
   - **Tested:** on the fixture, a profile with a new id and seed re-ran exactly those five stages. `prepare`, `features` and `terrain` kept their fingerprints. Every tree kept its ID and geometry and got a new seed.

3. **Companion layer.**
   - **Field dictionary:** `three_dgeo_tiles.companion.FIELDS` documents every column, and the tiles stage writes it to `metadata/FIELDS.md`. The product check reports any undocumented column, and a test fails on one.
   - **GPKG:** `--gpkg`, or config `tiles.gpkg`, also writes `metadata/features.gpkg`. List columns (`tile_ids`) become JSON strings there.
   - **Join check (`check_product`):**
     - It walks every tileset from the root, so every URI must resolve. It parses every GLB and collects their feature IDs.
     - The IDs must equal the companion IDs both ways, and each feature's `tile_ids` must equal the tiles that hold it.
     - Terrain tiles carry one `terrain:<tile>` ID each and are excluded, as the plan says.
     - Full AOI: 23,000 IDs in tiles and 23,000 in the companion, with 0 mismatches.

4. **QA report (`qa/qa-report.json` and `.md`).**
   - **Built from the product alone**, so `3dgeo-tiles qa <product>` can re-create it later. Publish copies in `qa/stages.json` (fingerprint, seconds and peak RSS per stage) and each stage's `*_qa.json`.
   - **Contents:**
     - every design §16.5/§18.5 item;
     - the §6.4 and §6.6 thresholds and the ADR 0017 road checks;
     - §5.8 budgets and attribution completeness;
     - integrity and join results, and the validator summary.
   - **Terrain area check (exact AOI clip):** the plan area of each terrain level, summed from the GLB triangles in ENU and compared with the AOI's NZTM area, within 0.5%.
     - Measured: 0.079% at every level.
     - That equals the NZTM grid scale factor at Kaiapoi (k ≈ 0.9996, so k² ≈ 0.9992), as expected. It is an independent check on the product, not on the stage.
   - **Vertical chain:** |(h − H_dem) − N| at the anchor ≤ 0.15 m. Measured: 0.064 m.
   - **Blockers:**
     - integrity or join failure;
     - validator errors;
     - missing attribution;
     - any threshold with status `fail`;
     - any budget over 2× its limit.
   - Warnings, and budgets between 1× and 2×, are reported but do not block.
   - **Peak RSS:** `getrusage` gives the lifetime maximum of the process and its children. So the per-stage figure is "peak so far", and the build's peak is the largest of them.
   - **Remote sources:** sources read remotely (the imagery COGs, via range requests) are shown as `remote`, since the lock has no local size for them.

5. **Publish and `latest.json`.**
   - **Steps:**
     1. The tiles output is hard-linked into `build/<aoi>/.staging-<fp16>-<pid>/`.
     2. `qa/` is added: the stage records, the validator report with paths made relative and `$HOME` written as `~`, and the QA report.
     3. The staging dir is renamed to `build/<aoi>/<fp16>/`.
     4. `latest.json` is replaced (tmp plus `os.replace`) only when there are no blockers.
   - **A blocked build:** its product dir still appears for inspection, but `latest.json` keeps pointing at the previous product, and `build` exits with status 1 (tested).
   - **Same fingerprint:** if the product dir already exists, it is swapped for the fresh copy. The content is identical; only `qa/` runtime numbers change.
   - **Validator:** it runs by default before publishing; `--no-validate` skips it.
   - **Profile check:** `build --profile` checks the profile id against the one the lock records. A mismatch is an error.

6. **Determinism (two clean full-AOI runs).**
   - **Setup:** two fresh data dirs. Run 1 resolved and acquired with no lock; run 2 used `acquire --lock` with run 1's lock.
   - **Same fingerprints:** every stage fingerprint, including the product `2dc5db84fc596a27`, was identical across the runs.
   - **Byte-identical:** all GLBs and tilesets for terrain (148), transport (29), water (14) and vegetation (98), plus the root tileset.
   - **Buildings: roofer 1.0.0 is not bit-reproducible** (ADR 0016 item 7, accepted at R3):
     - the feature IDs were the same in all 94 GLBs, but 28 GLBs differ in vertex count;
     - ground and base heights are identical;
     - 1 of 4,647 buildings changed LOD (LoD1 ↔ LoD2.2);
     - 8 roof heights differ by more than 2 mm, at most 0.215 m (0.14 m in M6);
     - the LoD2.2 share was 98.14% and 98.11%.
   - The fixture test keeps the tolerance comparison for buildings and the byte-exact comparison for everything else.

7. **LOD tuning: keep SSE 16 and the §5.3 geometric errors.**
   - **Setup:** the viewer accepts `?sse=<n>`. The overview, a residential view and the town centre were each rendered at SSE 8, 16, 24 and 32 (`docs/evidence/m9/sse-sweep.jpg` and `.json`).
   - **SSE 8:** sharper distant terrain, but 1.5–2.6× the texture memory of SSE 16 at the street views (84–145 MB against 50–56 MB), for little visible gain.
   - **SSE 24 and 32:** the overview selects only 17–24 tiles, and roads and trees vanish from it. At Mansfield the terrain drops to the blurrier L2 texture, and distant trees disappear.
   - **SSE 16:** the foreground and mid-ground are sharp at every view, and every layer loads at the overview distance (91 tiles; 39 MB of geometry, 34 MB of textures).
   - **Result:** `maximumScreenSpaceError` stays 16 (`viewer/app.js`, constant `SSE`).
   - **Final values:**
     - terrain: measured per tile (max L0 6.13 m, L1 2.63 m, L2 1.01 m, L3 0.75 m), root 2× L0;
     - buildings: root 60, L1 4.0, L3 0;
     - transport: root 30, L2 0;
     - water: root 60, L2 0;
     - vegetation: root 40, L3 0;
     - root tileset: 1000.

## Consequences
- Changing the style profile re-runs about 1.5 min of stages on the full AOI; roofer is the largest part. The 4 min `prepare` stage does not re-run.
- A product directory is self-describing:
  - its lock, style, manifest, attribution and field dictionary;
  - QA, with the stage QA files and the validator report.
- Building geometry from two identical builds can differ slightly (item 6). Anyone diffing products must compare buildings within tolerance.
