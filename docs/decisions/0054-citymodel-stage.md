# ADR 0054: the `citymodel` stage (CityJSON phase 1)

- **Status:** implemented in PR 18, opt-in. The ADR 0053 decisions it builds on are item P2-1 in Decisions batch 1 (#16), and the PR merges only after approval (an additive output-contract change).
- **Context:** ADR 0053 chose CityJSON 2.0, with CityGML 3.0 by conversion, from the spike on issue 12. This ADR records how phase 1 (Phase 2 plan, workstream A1) implements it, and where it departs from ADR 0053's stage design.

## Decisions

1. **A stage of its own, opt-in.**
   - `three_dgeo_tiles/citymodel/` runs after `barriers` and before `tiles`. Its upstream is `terrain`, `buildings` and `water`.
   - It is off by default (`citymodel.enabled: false`) and turned on with `build --citymodel` (CityGML too with `--citymodel-xml`). Disabled, it writes nothing, and the manifest does not list it.
   - The tiles stage now has `citymodel` upstream, so its fingerprint changed once (algorithm version 9). It changes with every release anyway (ADR 0051), so no default product gains anything it didn't have.
2. **It reads the stage outputs and leaves the buildings stage unchanged.** This departs from ADR 0053, which had the buildings stage write a CityJSONSeq fragment.
   - The companion already holds every choice the stage made: `lod`, `base_elev_m`, the roof colour and `style_choices`.
   - roofer's own CityJSONSeq stays in the stage directory (`_batches/*/roofer/out/`).
   - Changing the buildings stage would re-run it for every site, with nothing gained in the tiles.
   - What the city-model stage repeats:
     - the floor snap (vertices within 1 cm of the lowest move to `base_elev_m`);
     - keeping roofer's LoD2.2 only where the stage did;
     - for official buildings, decoding the locked source again (2.6 s Luxembourg, 9.5 s Zurich in the spike), with the same reader.
3. **One file per level-1 tile.** `citymodel/1/<ix>_<iy>.city.json`, plus `.city.gml` with XML.
   - Each object goes in the tile that holds its representative point; a terrain TIN goes in the ancestor of its level-3 cell.
   - Each file stands alone: its own transform (translate at the tile's corner, 1 mm scale), its own materials, and the `+sources` of the layers it holds.
   - The folder also has `3dgeo-tiles.ext.json`, a copy of the versioned Extension schema the files name.
   - Objects are sorted by feature ID and vertices are numbered in that order, so a file depends only on its content. Re-running the stage writes the same bytes (fixture test).
4. **CRS.**
   - **`referenceSystem`:** the EPSG compound code where the pinned PROJ database has one:
     - Luxembourg: 9897;
     - **New Zealand: 11460**, NZTM + NZVD2016. This code is in EPSG 12 and PROJ 9.9; the spike's tools did not know it.
     - Zurich: none for LV95 + LN02, so its files give 2056.
   - **`+verticalReferenceSystem`:** every file also carries it.
   - **XML:** always the two-part compound URN (`urn:ogc:def:crs,crs:EPSG::<h>,crs:EPSG::<v>`). citygml-tools and 3DCityDB may have older EPSG databases.
5. **Validity (option (a), the human on issue 12).**
   - val3dity runs on every file before it is written; every building with that LoD gets `lod22_valid` and `lod12_valid`.
   - The invalid ones also get `lod22_val3dity_errors` or `lod12_val3dity_errors` (comma-separated codes). Nothing is dropped.
   - `lod12_valid` is the addition ADR 0053 suggested (P2-1).
   - With `citymodel.validity: true` (the default), val3dity is required. `validity: false` builds without it and without the attributes.
6. **QA** (`citymodel_qa.json`, copied into the product's `qa/stages/`).
   - **Recorded:** val3dity by object type and error code, with the invalid feature IDs; counts of the validity attributes.
   - **Publishing is blocked (QA report) if:**
     - cjval finds a file not valid;
     - a CityGML file fails schema validation;
     - any `WaterBody` or `TINRelief` is invalid.
   - Invalid buildings are flagged, not failed. Their share is recorded (1.8% Kaiapoi, up to 4.2% Auckland in the spike).
   - Without cjval the files are not schema-checked, and the QA says so as a warning.
7. **The QA tools are pinned and kept out of the main environment.**
   - val3dity 2.7.0 (GPL-3.0), cjval 0.10.0 (MIT) and citygml-tools 2.5.0 (Apache-2.0) run as separate programs.
   - `scripts/install_citymodel_tools.sh` (`pixi run install-citymodel-tools`) installs them into `tools/` from `tools/citymodel/pixi.toml` and its own lock file:
     - val3dity from its tagged source (commit checked);
     - cjval with `cargo install --locked`;
     - citygml-tools from the release zip (sha256 checked), on OpenJDK 21.
   - val3dity and cjval publish no Linux binaries, and none of the three is on conda-forge. Keeping them apart saves the main environment a compiler toolchain and a JDK.
   - `doctor` checks their versions; they are optional unless `--citymodel` is used.
   - The tool versions are part of the stage's fingerprint, through an optional `extra_fingerprint` hook on a stage; stages without the hook keep their fingerprints.
8. **Colours.**
   - Exact per-building colours, theme `3dgeo-tiles`, de-duplicated per file.
   - `citymodel.material_palette: <n>` reduces each file to at most n colours (median cut) for viewers such as ninja, which show nothing above about 200 materials.
   - On Kaiapoi's busiest tile, 192 colours changed a median of 3 and at most 91 of 255 per channel. The largest changes are rare, outlying colours.
9. **3DCityDB is not part of the pipeline.**
   - `scripts/citydb_roundtrip.sh <product>` imports every file into a throw-away 3DCityDB 5.1.4 (port 5439, a random password that is never stored), exports it again and compares the counts.
   - It is the opt-in docker test (plan A3) and the how-to (`docs/CITYMODEL.md`).

## Results

| Site | Files | Objects (buildings / water / terrain) | CityJSON | CityGML | Invalid buildings | LoD2.2 invalid, LoD1.2 valid | Stage time |
|---|---|---|---|---|---|---|---|
| Kaiapoi | 12 | 4,642 / 24 / 100 | 33.6 MB | 358 MB | 83 (1.8%) | 79 of 83 | 25 s |
| Christchurch | 30 | 22,209 / 280 / 340 | 134.4 MB | 1,342 MB | 643 (2.9%) | 603 of 640 | 82 s |
| Auckland | 63 | 52,485 / 1,915 / 768 | 553.3 MB | 5,742 MB | 2,079 (4.0%) | 1,890 of 2,063 | 272 s |
| Luxembourg | 9 | 5,455 / 46 / 110 | 114.5 MB | 1,241 MB | 4 (0.07%) | 3 of 4 | 117 s |
| Zurich | 9 | 5,121 / 34 / 92 | 219.3 MB | 3,300 MB | 24 (0.47%) | 1 of 1 (23 invalid at LoD1.2 only) | 130 s |

- **NZ sites:** buildings are roofer LoD2.2 (95% in Christchurch, 93% in Auckland), with LoD1.2-only and extrusion fall-backs. Invalid shares are 1.8–4.0%, and most of those buildings keep a valid LoD1.2. All five sites pass QA, with 0 invalid water or terrain.
- **Luxembourg and Zurich:**
  - Buildings are almost all official: Luxembourg 5,235 official, 105 roofer, 115 extrusions; Zurich 4,985, 79, 57.
  - Zurich's 23 invalid LoD1.2 solids are val3dity 303 (non-manifold), from official footprints that touch themselves.
  - Peak memory: Kaiapoi 1.0 GB, Christchurch 1.6 GB, Auckland 3.5 GB, Luxembourg 2.2 GB, Zurich 3.6 GB.
  - Each had one invalid water body (val3dity 104) on the first build. Water is now made valid on the files' 1 mm vertex grid, and the rebuild has none.
  - The product budget now excludes the opt-in `citymodel/` folder (reported as `citymodel_bytes`): Zurich's CityGML alone is 3.3 GB.
- **ninja:** tiles from Kaiapoi, Luxembourg and Zurich, each reduced to 191 materials, render in colour (`docs/evidence/citymodel/`).
- cjval: every file valid. CityGML: every file schema-valid. val3dity: 0 invalid water bodies or terrain TINs.
- The numbers match the spike: Kaiapoi's 83 invalid LoD2.2 solids, 79 of them with a valid LoD1.2. The water polygons the spike found invalid are repaired.
- **3DCityDB round trip (Auckland):** all 63 files; 52,485 buildings, 768 TINs and 1,915 water bodies imported (78 s) and exported (25 s) with the same counts both ways.
- **3DCityDB round trip (Kaiapoi):** all 12 files imported in 9 s and exported in 6 s, with the same counts both ways: 4,642 buildings, 100 TINs, 24 water bodies. `lod22_valid` and the val3dity codes survive (as strings, as ADR 0053 noted).

## Consequences
- An opt-in product folder and a manifest block: a MINOR release (0.4.0) when approved.
- The spike script stays on its branch (PR 13); nothing in the pipeline imports it.
