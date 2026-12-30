# ADR 0086: Instanced detail trees, phase 1 (part A1): shared library, tint, crown-shape variants, budget

- **Status:** accepted (Phase 2 next step A, approved on #59; the owner's decisions are recorded in ADR 0082).
- **Builds on:** ADR 0082 (the spike) and ADR 0081 (seasonal palettes).
- **Scope:** still opt-in (`vegetation.instancing.enabled: false` by default). No default product changes.

## Context
The spike (ADR 0082) showed that instanced detail trees load and draw well. On an RTX 5070 the median was 70.6 fps. The owner then decided four things (hub #9):
1. **Library:** one shared, versioned library that other repositories can cache across sites, plus a `bundle` option that copies it into a product.
2. **Models:** EZ-Tree with the pine retuned, and NZ leaf and bark textures from open images. This is part A2.
3. **Tint:** per tree, from the style palette, so the seasonal palettes apply.
4. **Crown mass:** fixed by choosing model variants by crown shape.

The spike also covered only two L3 cells, and had no limit on triangles per tile.

## Decision
1. **Versioned library** (`instancing.LIBRARY_ID = "trees"`, `LIBRARY_VERSION = "1.0.0"`):
   - `library.json` records the id, the version, each model's licence and source, and every file's sha256. The library's digest is the sha256 of `library.json`.
   - **A version is written once.** Writing the same version with different content raises `LibraryMismatchError`, so any change to a model or texture must bump the version.
2. **Two modes** (`vegetation.instancing.library.mode`):
   - **`bundle` (default):** the library is copied into the product at `layers/vegetation/assets/trees/<version>/`. The product is self-contained. (Amended by ADR 0149 section 4, 31 December 2026: only the files its tiles use.)
   - **`shared`:**
     - The library is written once to `$THREEDGEO_DATA_DIR/libraries/trees/<version>/`.
     - Publish copies it to `<output>/libraries/trees/<version>/`, beside the products. It is copied once and checked by digest.
     - Tiles reference it relatively (`../../../../libraries/trees/<version>/` from the vegetation layer). So every product on one host shares one copy, and a client caches it once across sites.
     - The manifest gains `libraries: [{id, version, sha256}]`, only in this mode.
     - `serve` serves `/libraries/`.
     - Because publish places the library before running the validator and QA, both read the real files.
3. **Tint:**
   - Leaf textures are now neutral: near-white luminance whose opaque texels average `LEAF_TEXTURE_MEAN = 0.85`.
   - Each tile gets one leaf material per crown colour, with `baseColorFactor = colour / 0.85`. The colour is the one the merged tree gets (`crown_palette_by_archetype`, the context section, the seasonal draw), so a detail tree and its L3 tree match.
   - Leaf-off trees (ADR 0081) draw their bark parts only.
   - The factor uses the same colour convention as `COLOR_0` on the merged trees. Whether palette bytes should be converted from sRGB to linear is part of item C (measured colours), and will change both together.
4. **Crown-shape variants:**
   - `choose_model` compares each model's crown-radius-to-height ratio with the tree's, on a log scale.
   - Every model within `SHAPE_TOLERANCE = 0.15` of the closest is equally likely, drawn from the tree's own seed.
   - The spike drew uniformly from all of the archetype's models.
5. **Triangle budget:**
   - `max_triangles` (default 2 M) applies per detail tile.
   - A quarter over budget is replaced by its own quarters, up to `max_depth = 2` levels below the L3 quarters. All detail tiles hang flat under the L3 tile, so there are no empty intermediate tiles.
   - Any tile still over budget is listed in the QA (`over_budget`).
6. **Coverage:** `cells: []` (empty) now means every L3 cell.

## Evidence
Christchurch central, whole AOI, Canterbury style, instancing on in every L3 cell.

| | shared | bundle |
|---|---|---|
| Build time, peak RSS | 7:47, 2.31 GB | 7:48, 2.28 GB |
| Product size | 540.3 MB, plus the library (5.0 MB) once beside the products | 545.3 MB |
| Validator, QA | 0 errors, 0 warnings; pass | 0 errors, 0 warnings; pass |

- **Detail tiles:** 1,372 (1,288 at L4 and 84 at L5, split for the budget). They hold 68,001 trees. The largest has 1,991,953 triangles and is 80 KB; none is over budget. The non-instanced Canterbury product is 426 MB.
- **Manifest (shared mode):** `libraries: [{id: trees, version: 1.0.0, sha256: ea448221e4d4…}]`.
- **GPU, shared mode:** Windows Edge on the RTX 5070, uncapped, 16 views over the four densest cells (`scripts/spike_instancing/measure_windows.py`). Median 69.5 fps, minimum 62.7 fps. The spike had a median of 70.6 fps over two cells, and 77.3 fps with instancing off. **Each of the library's 10 files was fetched once** from `/libraries/trees/1.0.0/` across all views.
- **Catalogue:** `docs/catalogue/vegetation.md` lists every archetype and detail model, with its source, licence, triangles, where it is used, and an example render (generated by `scripts/evaluate/vegetation_catalogue.py` from renders by `scripts/evaluate/catalogue_renders.py`).

## Consequences
- **Traceability:** each instanced tree's `style_choices` records the model drawn (`detail_model`), so the catalogue and any client can query it.
- **Product IDs:** the vegetation stage's algorithm version goes to 15, so every product gets a new ID. With instancing off, tile content is unchanged. On the `kaiapoi_small` fixture, every terrain, transport, water and vegetation file is byte-identical to `main`. Only the buildings files differ, and two runs of this branch differ in the same files (roofer is not run-to-run reproducible, ADR 0016).
- The same opt-in switch now covers a whole AOI, in either mode.
- Clients that load one product see no difference between the modes. Hosts that serve several products save the library's bytes per product, and clients fetch it once.
- **Still open:**
  - A2: the retuned pine, and NZ leaf and bark textures from open images, each with a licence record.
  - KTX2 and meshopt compression.
  - Lighter models for the far end of a detail tile.
  - Clients other than CesiumJS.
