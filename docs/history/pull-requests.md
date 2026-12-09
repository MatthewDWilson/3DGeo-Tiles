# Pull-request archive (original repository)

The repository was recreated on 2026-12-10 with a cleaned history: private identifiers and
personal email addresses were removed, so every commit hash changed. Pull requests cannot be
moved between repositories, so this file keeps their text. Issue numbers are unchanged; each
PR number below has a closed placeholder issue that links here.

Commit hashes in the text below are from the old history. The 'Merged as' line gives the
rewritten commit on `main`.

## dev issue 2: M1: repository scaffold, environment, CI

- Author: MatthewDWilson; branch `m01-scaffold` into `main`
- Opened 2026-12-08T21:24:14Z; merged 2026-12-08T21:28:51Z
- Milestone: M1 Scaffold, environment, CI
- Merged as: `7b8868a61296` (rewritten history)

### Description

Milestone **M1: repository scaffold, environment, CI** (plan §7). Closes the M1 milestone work; R1 review follows after merge.

##### Exit criteria and evidence

| Exit criterion (plan §7 M1) | Evidence |
|---|---|
| `pixi run doctor` is all green on the machine | Exit 0 on the build machine: 11 OK, 0 failed, **1 pending: roofer** (expected, installed in M6; see below). Output below. |
| CI is green | [CI run 48165214017](https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48165214017) (ubuntu-latest, no secrets, no network tests): lint, 37 unit + 2 integration tests, doctor all pass. |
| The geoid guard test passes | `test_geoid_guard_passes`, `test_anchor_separation_in_range` (h − H = **12.168 m**, inside [11.9, 12.5]), `test_guard_fails_without_grid`, `test_guard_fails_with_network_enabled`, `test_transformer_uses_grid`: all pass locally and in CI. |

###### Doctor output (build machine, 2026-12-09)
```
[OK     ] python      3.12.16; three_dgeo_tiles 0.1.0.dev0
[OK     ] gdal        GDAL 3.13.3; drivers GTiff/COG/Parquet/WEBP/GPKG/JPEG; codecs LERC/WEBP/JPEG
[OK     ] pdal        PDAL 2.10.2; python-pdal 3.5.5
[OK     ] proj        PROJ 9.9.0; pyproj 3.8.0; network off
[OK     ] geoid       nz_linz_nzgeoid2016.tif in ~/3dgeo-data/proj; h-H at AOI centre = 12.168 m
[OK     ] node        node v22.23.5
[OK     ] node-tools  3d-tiles-validator@0.6.1, @gltf-transform/cli@4.5.1
[OK     ] docker      Docker Engine 29.10.1
[PENDING] roofer      not installed (expected: installed in M6, plan §6.6)
[OK     ] licence     triangle, py3dtiles, gltfpack absent
[OK     ] disk        ~/3dgeo-data: 1% used, 1020 GB free
[OK     ] keys        optional; LINZ_DATA_SERVICE_API_KEY=set, LINZ_BASEMAPS_API_KEY=set

12 checks: 0 failed, 1 pending (later milestone).
```
**roofer** is reported as `PENDING`, which does not fail the run. It is installed in M6 (plan §6.6), where `doctor.ROOFER_REQUIRED` becomes `True` and a missing roofer becomes a failure (ADR 0005). In CI the `disk` check is skipped because hosted runner images are about 84% full; the 80% rule is about the WSL build volume.

##### M1 task checklist
- [x] Layout as plan §9 (`packages/core`, `config/`, `tools/`, `docs/decisions/`; later-milestone folders have a one-line README).
- [x] `LICENSE`, `README.md` (quick start added), `.gitignore`, `.env.example`: already present and checked; `.gitattributes` gains a `pixi.lock` rule.
- [x] `CLAUDE.md` reconciled with plan §8. It was missing: stage purity/import rule, Python style (ruff, pydantic, structlog, no `print`), pin/upgrade policy, `m<N>-done` tag, checkpoint-waiting rule, post-M9 contract approval, no history rewrite, 3× build budget stop. Plus a Commands section.
- [x] `pixi.toml` + `pixi.lock` with every listed conda-forge and pypi dependency. **No `triangle`** (lock-file test + doctor check).
- [x] `tools/node/package.json` + `package-lock.json`: `3d-tiles-validator@0.6.1`, `@gltf-transform/cli@4.5.1` (exact). Tasks `node-install`, `validate-tiles`.
- [x] Tasks `lint`, `test`, `test-integration`, `test-network`, `test-viewer`, `build-poc` (+ `doctor`, `fetch-geoid`, `test-all`, `fmt`).
- [x] `crs.py` with the geoid guard and tests: anchor h − H, ENU round trip < 1 mm (incl. float32 glTF encoding), axis swap + winding on a box, column-major root transform, grid convergence.
- [x] Typer CLI: `sources check|resolve`, `acquire`, `build`, `validate`, `serve`, `qa`, `doctor` (+ `fetch-geoid`). Stubs exit 2 and name their milestone; `validate` and `doctor` work now.
- [x] GitHub Actions with `prefix-dev/setup-pixi@v0.11.3` (pixi 0.86.0, locked), cached PROJ grid, lint + unit tests (+ validator smoke + doctor). Dependabot for Actions only.
- [x] ADRs 0001–0010 recording D1–D20.

##### Resolved versions (linux-64)
Python 3.12.16 · GDAL 3.13.3 · PDAL 2.10.2 / python-pdal 3.5.5 · PROJ 9.9.0 / pyproj 3.8.0 · shapely 2.2.0 · pymartini 0.6.0 · pydelatin 0.4.0 · mapbox_earcut 2.1.0 · trimesh 5.2.2 · fast-simplification 0.2.0 · pygltflib 1.16.5 · manifold3d 3.5.5 (pypi) · cjio 0.10.1 (pypi) · Node 22.23.5 · 3d-tiles-validator 0.6.1 · glTF Transform 4.5.1. Every version in plan Appendix A was available; none was substituted.

##### Spikes and findings (rule 5)
- **conda-forge availability:** `pixi search` confirmed pdal 2.10.2, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, fast-simplification 0.2.0 on linux-64. An unconstrained solve picked mapbox_earcut 1.0.0, so it is pinned `2.1.*`.
- **Geoid:** without the grid PROJ 9.9.0 silently uses a ballpark operation (h − H = 0.000 m). With it, `vgridshift` gives 12.168 m. Grid kept in `$THREEDGEO_DATA_DIR/proj` and added to PROJ's search path (ADR 0009). PROJ 9.9 now knows the compound CRS as EPSG:11460.
- **Validator 0.6.1 exits 0 even when it reports errors.** `3dgeo-tiles validate` reads `numErrors` from the JSON report instead; an integration test covers both cases (ADR 0008).
- **setup-pixi v0.11.3** inputs checked against its `action.yml` (`pixi-version`, `locked`, `cache`, `cache-write`).

##### Milestone-exit routine (CLAUDE.md verification rule 2)
1. Full test suite: 39 passed (37 unit + 2 integration).
2. Validator: there is no product yet. The validator smoke test runs on the reference spike tileset and GLB: **0 errors**.
3. and 4. Playwright and screenshots: not applicable until M2 (no viewer yet).
5. STATUS.md is updated on main after merge.

##### Not in this PR
- No pipeline stages (M2+). No secrets are used anywhere in CI.

🤖 Generated with [Claude Code](https://claude.com/claude-code)


## dev issue 4: R1 follow-up: geoid checksum warning; record R1 decisions

- Author: MatthewDWilson-agent; branch `m01-geoid-checksum-warning` into `main`
- Opened 2026-12-09T01:58:15Z; merged 2026-12-09T01:59:28Z
- Milestone: -
- Merged as: `585e306e172b` (rewritten history)

### Description

Follow-up to R1 (dev issue 3). This is test hardening and documentation within M1; it is not M2 work.

- **Item 3:** `doctor` checks the NZGeoid2016 grid's sha256 against `crs.GEOID_GRID_SHA256` and reports **WARN** on a mismatch. A mismatch never fails the run; the h − H ∈ [11.9, 12.5] m check remains the gate. Covered by a new unit test (40 tests pass locally).
- **Item 5:** branch protection is unavailable on GitHub Free for private repositories. STATUS.md records that "CI green before merge" is enforced by rule.
- **Docs:** STATUS.md records the R1 decisions and approval, and ADR 0009 gets a checksum note.

🤖 Generated with [Claude Code](https://claude.com/claude-code)


## dev issue 5: M2: walking skeleton (valid tiles in Cesium)

- Author: MatthewDWilson-agent; branch `m02-walking-skeleton` into `main`
- Opened 2026-12-09T08:08:32Z; merged 2026-12-09T09:05:17Z
- Milestone: M2 Walking skeleton
- Merged as: `cd432b27c8ec` (rewritten history)

### Description

M2 walking skeleton (plan §7 M2): 20 synthetic boxes at real NZTM positions in Kaiapoi, written as 3D Tiles 1.1 by our own GLB and tileset writers, served locally and checked headless in CesiumJS with Playwright.

##### Tasks
- [x] 1. `gltf` writer (§5.4) from the spike: unit tests for every column type, padding and alignment, determinism; validator 0 errors, 0 warnings
- [x] 2. `tiles` writer (§5.2–5.3): NZTM quadtree, ENU boxes, external layer tilesets, root tileset with regions
- [x] 3. Synthetic product (`3dgeo-tiles skeleton`): 20 boxes inside the AOI, base at H = 5 m NZVD2016; full §5.6 layout (companion GeoParquet, manifest, attribution, `latest.json`); byte-identical rebuilds
- [x] 4. `3dgeo-tiles serve` (MIME, CORS, single-range 206), CesiumJS 1.148.1 viewer (no ion token), Playwright tests including pick-by-projection; also a CI job
- [x] 5. Viewer mini-README (`viewer/README.md`): localhost on the build machine, SSH tunnel from the laptop, fallback
- [x] R2 prep: 8 candidate viewpoints (2 each residential, commercial, river, park) plus an overview, from Overture `2026-11-18.0` (`viewer/viewpoints.json`, [method](https://github.com/MatthewDWilson/3DGeo-Tiles/blob/m02-walking-skeleton/docs/evidence/m2/viewpoints.md))

##### Exit criteria (plan §7 M2)
- [x] **Validator: 0 errors**, 0 warnings, 1 info (glTF-Validator cannot validate the metadata extensions; the 3D Tiles validator checks the metadata itself). Via `3dgeo-tiles validate`, which reads `numErrors` (ADR 0008).
- [x] **Playwright passes, 4/4** (195 s locally): no console errors; **5/5 picks by projection return the right `feature_id`**; depth-picked roof heights within 4 cm of the expected ellipsoidal heights; layer toggle works.
- [x] **Screenshots show boxes in Kaiapoi on the globe, upright, at plausible height:** [globe](https://github.com/MatthewDWilson/3DGeo-Tiles/blob/m02-walking-skeleton/docs/evidence/m2/context-globe.png), [overview](https://github.com/MatthewDWilson/3DGeo-Tiles/blob/m02-walking-skeleton/docs/evidence/m2/overview.png), [river-cam](https://github.com/MatthewDWilson/3DGeo-Tiles/blob/m02-walking-skeleton/docs/evidence/m2/river-cam.png). They float about 17 m above the bare ellipsoid because there is no terrain until M5 (base H = 5 m is h ≈ 17 m).
- [x] **Screenshots inspected** and described in `docs/STATUS.md` (M2 results).
- [x] CI green on the final head: [run 48265171768](https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48265171768) (lint + tests 1m03s; viewer 11m08s)

##### Numbers
Build 1.2 s, 174 MB peak RSS; 26 GLBs (5.9–8.9 kB); product 223 kB; 64 unit + integration tests; lint and mypy strict clean.

##### Deviations and decisions
- ADR 0011: metadata schema id `three_dgeo_tiles` (the plan's `3dgeo_tiles` fails the validator's id pattern).
- ADR 0012: geometric-error inheritance for empty nodes, omitted all-empty string columns, style-based layer toggles, the `waitForTiles` stability rule, and an intermittent 50–100 s WebGL start-up stall in WSL (tests allow for it).
- Could not verify the Windows-side viewer routes from this session (no WSL interop, no Windows SSH credentials). The R2 issue asks the human to check them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)


## dev issue 7: M3: sources, acquisition, lock, fixtures

- Author: MatthewDWilson-agent; branch `m03-sources` into `main`
- Opened 2026-12-09T09:13:20Z; merged 2026-12-09T18:53:58Z
- Milestone: M3 Sources, acquisition, lock, fixtures
- Merged as: `c2c715d2648a` (rewritten history)

### Description

M3 (plan §7 M3): source registry, adapters, lock, acquisition, evidence report and fixtures. It runs while R2 (dev issue 6) is open; the plan treats M3 as independent of R2. M4 will not start until R2 is approved.

##### Tasks
- [x] Config schemas and files (§5.7): `defaults.yml` (plan §3 descriptors), `profiles/nz-poc.yml`, `user.example.yml`; `schema.json` and `lock.schema.json` generated from the pydantic models, kept in sync by tests
- [x] Adapters (§6.1): `http_bulk_tiles` (OpenTopography LAZ), `stac_static` (LINZ elevation and imagery, capture-area coverage gate), `overture` (DuckDB bbox extract of a pinned release), `local_file`
- [x] Credential injection and redaction with sentinel tests: the key reaches the mocked server only, never errors, `repr`, the exception chain or logs
- [x] Mocked-HTTP tests (respx): coverage gaps, missing credentials, retries and give-up, no retry on 4xx, Range resume, size and sha256 mismatch, expired Overture release (25 tests)
- [x] Offline test: `local_file` overrides with the network blocked → `resolve` + `acquire` succeed
- [x] `acquire` for the full AOI; `coverage.md` (every source covers 100% of the AOI)
- [x] Evidence report [`docs/evidence/kaiapoi-sources.md`](../blob/m03-sources/docs/evidence/kaiapoi-sources.md):
  - tile and item lists with sizes and sha256s
  - LiDAR class histogram and density: **6.46 pts/m²**, ground 2.88
  - Overture `2026-11-18.0` (schema 2.0.0) completeness: `height` 0.1%, `width_rules` 0%
  - water: Kaiapoi River as polygons, 3.6% of the AOI
  - imagery captured 2025-02-08 to 2025-02-16
  - footprint–LiDAR check (plan's HAG test plus a raster shift search) with an [overlay PNG](../blob/m03-sources/docs/evidence/m3/alignment-overlay.png)
- [x] Fixture `tests/fixtures/kaiapoi_small/`, 1.95 MB: 200 × 200 m with a residential block, trees, a road junction and the Kaiapoi River edge
  - LAZ: 300k points, 1.15 MB
  - 1 m DEM/DSM
  - 0.16 m ortho
  - Overture extracts
  - `ATTRIBUTION.md` (CC BY 4.0 + ODbL) and `fixture.json` with sha256s

  The fixture is byte-identical on rerun. Tiny `synthetic/` fixtures (15 KB) are added too.
- [x] Operator request: `doctor`, all CLI output and log lines show paths under `$HOME` as `~` (`display.tilde`, `tests/unit/test_display.py`)
- [x] Merged `main` (CLAUDE.md private-identifier and restart rules)

##### Exit criteria (plan §7 M3)
- [x] `3dgeo-tiles acquire --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml` succeeds from clean: exit 0, 32 downloads. Cache: LiDAR 185.6 MB (24 tiles), DEM 70.8 MB, DSM 86.9 MB, Overture 1.2 MB.
- [x] A rerun with `--lock` downloads nothing: `acquire --lock: 0 downloads`, 1.0 s, every sha256 re-verified.
- [x] The evidence report is complete (all six items above).
- [x] No secrets in the repo, logs or lock. Two LINZ keys are set and were loaded during `acquire`. None of their values appears in the lock, logs, cache metadata or any tracked file (146 files scanned; only counts printed).
- [x] CI green on the final head `512cac1`: https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48377789326 (lint + tests, viewer)

##### Milestone-exit routine (§8.3)
- `pixi run test-all`: **112 unit + integration passed; viewer 4/4 passed** (120 s)
- Validator on a fresh skeleton build: **0 errors, 0 warnings** (1 info, as in M2); same product hash as M2
- Screenshots inspected: unchanged from M2 (M3 does not touch the viewer or tiles)

##### Findings worth a look
- **M6 input:** many roof returns are class 1, not class 6. 50% of class-1 points above 2 m height-above-ground lie inside the 1 m-buffered footprints, which cover only 18% of the AOI. Roof extraction should use class 1 and 6 points (ADR 0013).
- Footprints and LiDAR agree: the best shift is within one 0.5 m cell of zero, and class 6 is 93% inside the footprints.

Decisions: ADR 0013.

🤖 Generated with [Claude Code](https://claude.com/claude-code)


## dev issue 8: M4: prepare + canonical features

- Author: MatthewDWilson-agent; branch `m04-prepare` into `main`
- Opened 2026-12-09T19:18:01Z; merged 2026-12-09T19:49:38Z
- Milestone: M4 Prepare and canonical features
- Merged as: `7c3647f32e51` (rewritten history)

### Description

M4 (plan §7 M4): prepare and canonical features (Stages 1–2, plan §6.2–6.3), and the stage runner with fingerprints (§5.8). Started on R2 approval (dev issue 6). Decisions are in ADR 0014. Full numbers are in `docs/STATUS.md` → M4 results.

##### Tasks
- [x] R2 bookkeeping: viewpoints confirmed, viewer routes recorded (localhost works; SSH tunnel accepted as not working)
- [x] Stage runner with input fingerprints and resumable stages (§5.8).
  - Output goes to `work/<aoi>/<stage>/<fp16>/` with `_stage.json`.
  - Interrupted runs resume per step from `.partial-<fp16>`.
  - `3dgeo-tiles build --aoi --lock [--until]`.
- [x] `prepare` (§6.2):
  - aligned 1 m DEM/DSM tagged NZTM + NZVD2016 (EPSG:11460), with a nodata check;
  - 0.16 m ortho mosaic from COG overviews, with network bytes logged;
  - LiDAR crop, height above ground and reclassification, with before/after histograms.
- [x] `features` (§6.3): canonical GeoParquet for buildings, transport and water from Overture: field mapping, `make_valid` repair, drops recorded, stable `feature_id`s.
- [x] Tests:
  - DEM grid alignment and vertical tag;
  - nodata check fails as it should;
  - overview-only mosaic over local HTTP (770 kB read from a COG of about 20 MB);
  - reclassification histogram invariants and the reclassified LAZ;
  - Overture field mapping against `kaiapoi_small`;
  - geometry repair and drops;
  - two runs byte-identical, with stable IDs.
- [x] Restart test: a real `SIGKILL` after the `dsm` step of `prepare`. The rerun reuses `dem` and `dsm` and runs only the unfinished steps. A third run reports both stages up to date.

##### Exit criteria (plan §7 M4)
- [x] **Full-AOI `prepare` and `features` complete within budget (§5.8):**
  - **3 min 52 s** wall time, **peak RSS 3.2 GB**, 343 MB working disk. The whole-pipeline budget is 2 h, 16 GB and 30 GB.
  - DEM/DSM nodata in the AOI is 0.0% for both.
  - Ortho: 14,725 × 15,350 px from 77 items, with only **98 MB downloaded**.
- [x] **Canonical GeoParquet passes the schema tests:** 5,034 buildings (2 dropped under 4 m²), 1,192 transport segments, 30 water features.
- [x] **Class histogram after reclassification recorded.** Inside the AOI, 34,098,656 points:
  - class 6 goes from 3,268,891 to **4,501,732**;
  - class 1 goes from 9,672,359 to 8,439,518;
  - all other classes are unchanged;
  - 1,289,402 points were reclassified over the whole crop.
- [x] **Milestone-exit routine (§8.3):**
  - `test-all`: 131 passed, plus viewer tests 4/4.
  - Validator: **0 errors**.
  - 11 screenshots inspected; they are the same as M2, because M4 adds no tile output.
- [x] CI green: run 48388372182 (lint + tests, viewer) https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48388372182

🤖 Generated with [Claude Code](https://claude.com/claude-code)
