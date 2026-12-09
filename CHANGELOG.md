# Changelog

## Unreleased

### M2: walking skeleton (2026-12-09, tag `m2-done`)
- `gltf`: GLB writer on pygltflib with `EXT_mesh_features` and `EXT_structural_metadata` (STRING/FLOAT32/UINT32/UINT8 columns, 8-byte aligned exact-length views, UINT16 feature ids with stride 4, optional unlit JPEG texture, deterministic).
- `tiles`: NZTM quadtree grid, ENU boxes and root regions, layer tilesets with an explicit quadtree, root tileset with external layer tilesets.
- `3dgeo-tiles skeleton`: 20 synthetic boxes in the AOI as a full §5.6 product (companion GeoParquet, manifest, attribution, `latest.json`). Validator: 0 errors, 0 warnings.
- `3dgeo-tiles serve`: viewer plus product, explicit MIME types, CORS, single-range 206.
- CesiumJS 1.148.1 viewer (no ion token): layer toggles, pick panel, attribution, viewpoints, `?test=1` hook.
- Playwright viewer tests (load, pick-by-projection, screenshots, layer toggle), also run in CI.
- 8 candidate viewpoints from Overture 2026-11-18.0 (`viewer/viewpoints.json`, `docs/evidence/m2/`).
- ADR 0011 (schema id `three_dgeo_tiles`), ADR 0012 (M2 details, headless WebGL start-up stall).

### M1: scaffold, environment, CI (2026-12-09, tag `m1-done`)
- pixi environment (`pixi.toml`, `pixi.lock`): Python 3.12, GDAL 3.13.3, PDAL 2.10.2, PROJ 9.9.0, Node 22 and the plan's dependencies; no `triangle`.
- Core package `three_dgeo_tiles` (AGPL-3.0-or-later) with the `3dgeo-tiles` CLI: `sources check|resolve`, `acquire`, `build`, `serve`, `qa` (stubs naming their milestone), `validate`, `doctor`, `fetch-geoid`.
- `crs`: NZTM + NZVD2016 (EPSG:7839) → ENU pipeline, column-major ENU→ECEF root transform, `(E, U, −N)` glTF axes and the mandatory NZGeoid2016 guard.
- `validate`: wraps 3d-tiles-validator 0.6.1 and fails on `numErrors > 0` (the validator itself exits 0).
- Secret presence checks and log redaction.
- Pinned Node tools: 3d-tiles-validator 0.6.1, @gltf-transform/cli 4.5.1.
- GitHub Actions CI (setup-pixi, cached geoid grid, lint, unit and integration tests, doctor) and Dependabot for Actions.
- ADRs 0001–0010; config for the tiling grid and pipeline parameters; CLAUDE.md now carries every plan §8 rule.

- Repository initialised: implementation plan, original design and review, AOI, research spikes, licence (AGPL-3.0-or-later), agent instructions.
