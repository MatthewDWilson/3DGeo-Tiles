# Status

**Current milestone:** M2 (walking skeleton) complete; at the **R2** checkpoint, waiting for approval. M3 may proceed meanwhile (plan §7).
**Last updated:** 2026-12-09 (M2 session)

## Milestones

| Milestone | State | Review checkpoint |
|---|---|---|
| M0 Machine bootstrap | Done 2026-12-09 | R1 (with M1) |
| M1 Scaffold, environment, CI | Done 2026-12-09 (dev issue 2, tag `m1-done`) | R1: approved 2026-12-09 (dev issue 3) |
| M2 Walking skeleton (Cesium) | Done 2026-12-09 (dev issue 5, tag `m2-done`) | R2: waiting |
| M3 Sources, acquisition, lock, fixtures | Not started | |
| M4 Prepare + canonical features | Not started | |
| M5 Terrain | Not started | |
| M6 Buildings LOD1 + LOD2 | Not started | R3 |
| M7 Transport + water | Not started | |
| M8 Vegetation | Not started | |
| M9 Style, companion, QA, POC acceptance | Not started | R4 (sign-off) |
| M10 Quality and scale | Not started | |
| M11 Standalone API | Not started | |
| M12 EDDIE v5 plugin | Not started | R5 |

## Blocked
- Nothing.

## M1 results (2026-12-09)
- **PR:** dev issue 2, squash-merged as `912d25f`, tagged `m1-done`. CI on the PR head: https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48165214017 (green). CI on main (`ffcfd60`, the merge plus this STATUS update; the run for `912d25f` alone was cancelled by the concurrency group when this commit was pushed): https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48165819643 (green).
- **Tests:** 39 passed locally (37 unit, 2 integration) in about 6 s; the same in CI. Lint: ruff clean, mypy strict clean (8 source files).
- **`pixi run doctor` on the build machine:** exit 0. 11 OK, 0 failed, 1 pending:
  - python 3.12.16; GDAL 3.13.3 (GTiff/COG/Parquet/WEBP/GPKG/JPEG drivers; LERC/WEBP/JPEG codecs); PDAL 2.10.2 / python-pdal 3.5.5; PROJ 9.9.0 / pyproj 3.8.0, network off
  - geoid: `nz_linz_nzgeoid2016.tif` in `~/3dgeo-data/proj`, h − H at the AOI centre = 12.168 m
  - node v22.23.5; 3d-tiles-validator 0.6.1, @gltf-transform/cli 4.5.1; Docker Engine 29.10.1
  - **roofer: PENDING** (installed in M6; `doctor.ROOFER_REQUIRED` flips then)
  - licence (no triangle/py3dtiles/gltfpack); disk 1% used, 1020 GB free; optional LINZ keys both set (presence only)
- **Anchor** (AOI centroid, H = 0): NZTM x 1571859.47, y 5196641.98; lon 172.652590, lat −43.382565; h = 12.168 m.
- **Resolved versions:** shapely 2.2.0, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, trimesh 5.2.2, fast-simplification 0.2.0, pygltflib 1.16.5, rasterio 1.5.2, geopandas 1.2.1, pyarrow 25.0.1, duckdb 2.0.1, numpy 2.5.5, manifold3d 3.5.5 (pypi), cjio 0.10.1 (pypi). `.pixi` is 1.9 GB; `tools/node/node_modules` is 300 MB.
- **Milestone-exit routine:** validator smoke on the reference spike tileset and GLB gave 0 errors. Playwright and screenshots do not apply until M2.

## M2 results (2026-12-09)
- **PR:** dev issue 5 (branch `m02-walking-skeleton`).
- **Product:** `pixi run skeleton` builds `build/kaiapoi-poc/c6d65452e43d90a0/` in 1.2 s (peak RSS 174 MB). It holds 20 synthetic boxes on a 4×5 lattice inside the AOI, with bases at H = 5 m NZVD2016 and heights 6–30 m. There are 26 GLBs (6 at L1, 20 at L3), 5.9–8.9 kB each; 223 kB in total. Two builds are byte-identical in every file.
- **Validator** (`3dgeo-tiles validate`, reading `numErrors`): **0 errors, 0 warnings**, 1 info. The info is glTF-Validator not recognising the two metadata extensions and flagging property-table bufferViews as "may be unused"; the 3D Tiles validator checks the metadata itself.
- **Tests:** 64 unit + integration passed (5.4 s). **Viewer (Playwright): 4/4 passed** in 195 s: tiles load with no console errors; 5/5 picks by projection return the right `feature_id`; depth-picked roof heights are within 4 cm of the expected ellipsoidal heights (tolerance 0.5 m); 11 screenshots; the layer toggle hides and restores features. Lint (ruff + mypy strict) is clean.
- **Headless WebGL:** works at the first attempt with SwiftShader, so no plan §10 fallback is needed. About 1 launch in 3 stalls for 50–100 s on the first WebGL context (ADR 0012 §8); the tests allow for it.
- **Screenshots inspected** (`docs/evidence/m2/`, 0.36 MB):
  - `context-globe`: the AOI marker sits on the east coast of the South Island just north of Christchurch, which is correct for Kaiapoi. The right hemisphere.
  - `context-region`: the marker on the coastal plain; the base map is blurry Natural Earth II at this scale.
  - `overview`: all 20 boxes in a regular 4×5 lattice, upright, class colours (tan, blue, grey, mauve) distinguishable, no missing boxes.
  - The 8 candidate views: boxes upright with consistent flat shading (lit roofs, darker walls). No cracks, z-fighting, flipped faces or texture problems.
  - **Expected, not a defect:** with no terrain yet, the globe is the bare ellipsoid (h = 0). Box bases sit at h ≈ 17 m (H = 5 m + 12.17 m geoid), so they float about 17 m above the base map. Terrain arrives in M5.
  - Candidate views show at most one or two boxes, because the synthetic lattice does not follow real places.
- **Viewpoints:** 8 candidates (2 each residential, commercial, river, park) plus an overview, from Overture `2026-11-18.0` `places`/`base`. See `docs/evidence/m2/viewpoints.md`. To be confirmed at R2.
- **Viewer access:** `serve` was checked inside WSL (200s, MIME, CORS, 206 ranges). **The Windows-side routes could not be verified from this session:** WSL interop fails (`UtilAcceptVsock: accept4 failed 110`, probably because WSL was started by the S4U keep-alive task), and the agent has no Windows SSH credentials. Windows sshd is reachable from WSL on :22. The human is asked to confirm both routes at R2; `viewer/README.md` documents a fallback (`--host 0.0.0.0` plus the WSL IP).

## Facts recorded
- `aoi.geojson` sha256: `4044bccaaf63341336fece6c66781c6259a28299635f7e54a6f87d49271ac2ef`
- **Build machine survey (2026-12-08):**
  - Windows 11 Enterprise 26300; ASUS ROG STRIX B550-F GAMING WIFI II (BIOS 3405)
  - Ryzen 9 5950X 16C/32T, 47.9 GB RAM, RTX 5070, C: 1.6 TB free
  - The SSH session is elevated (local admin)
  - WSL and VirtualMachinePlatform features were disabled at survey time (enabled later the same day; see Log)
  - No Docker, Node, pixi or Claude Code installed
  - Network: direct, no proxy; all required hosts return HTTP 200 with clean TLS

## Verified external behaviour (spikes)
- **2026-12-09, conda-forge linux-64:** pdal 2.10.2, python-pdal 3.5.5, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, fast-simplification 0.2.0, pygltflib 1.16.5 and gdal 3.13.3 are all available. An unconstrained solve picks mapbox_earcut 1.0.0, so `pixi.toml` pins `2.1.*`.
- **2026-12-09, npm:** 3d-tiles-validator 0.6.1 is `latest`; @gltf-transform/cli 4.5.1 exists. Validator flags `--tilesetFile`, `--tileContentFile`, `--reportFile` confirmed from `--help`.
- **2026-12-09, validator exit code:** 0.6.1 **exits 0 even with errors** (a broken tileset gave `numErrors: 3`, exit 0). Always use `3dgeo-tiles validate` / `run_validator`, which read the report (ADR 0008).
- **2026-12-09, geoid:** without the grid PROJ 9.9.0 silently uses a ballpark vertical transform (h − H = 0). `projsync --file nz_linz_nzgeoid2016.tif --target-dir ~/3dgeo-data/proj` fetched it (5,232,082 bytes, sha256 `b986261d778e30b52b7d9ae24280c704c280c13bb02e51f3dca65fa862d1f027`); then `vgridshift` gives 12.168 m. PROJ 9.9.0 knows the compound CRS as EPSG:11460 (ADR 0009).
- **2026-12-09, `prefix-dev/setup-pixi` v0.11.3:** inputs `pixi-version`, `locked`, `cache`, `cache-write` confirmed from its `action.yml`. `actions/checkout@v7` and `actions/cache@v6` tags exist.
- **2026-12-09, gh 2.45 (Ubuntu package):** `gh pr edit` and `gh pr checks` failed (Projects-classic GraphQL deprecation; the PAT lacked the checks scope). Resolved: gh 2.106.1 from GitHub's apt repository, now acting as `MatthewDWilson-agent`.
- **2026-12-09, hosted runner:** ubuntu-latest's root disk is about 84% used by the image, so CI runs `doctor --skip disk`.
- **2026-12-09, schema id:** 3d-tiles-validator 0.6.1 rejects the plan's metadata schema id `3dgeo_tiles` (`STRING_PATTERN_MISMATCH`, ids must match `^[a-zA-Z_][a-zA-Z0-9_]*$`). Now `three_dgeo_tiles` (ADR 0011).
- **2026-12-09, Playwright:** playwright 1.65.3 / pytest-playwright 0.10.0 (pixi lock); Chromium headless shell 159.0.8154.6, downloaded to `~/.cache/ms-playwright`; system libraries via `playwright install-deps chromium` (apt, sudo). WebGL2 renderer: ANGLE / SwiftShader (Vulkan 1.3).
- **2026-12-09, CesiumJS:** 1.148.1 is the jsDelivr `latest`; `Build/Cesium/Cesium.js`, `Widgets/widgets.css` and `Assets/Textures/NaturalEarthII` all return 200.
- **2026-12-09, Overture water:** `base/water` covers the Kaiapoi River in the AOI (named polygons plus a 3.2 km centreline) and the Cam River / Ruataniwha (resolves plan §3 [verify]).
- **2026-12-09, Python `http.server`:** ignores `Range`; `serve` implements single-range 206 itself (plan §5.9 [verify]).

## Log
- 2026-12-08 — The plan was reviewed and written; external facts verified (plan Appendix B). Repository initialised from the planning laptop with the plan, the original design, the Nemotron review, the AOI and the research spikes.
- 2026-12-08 — Enabled the Windows features `Microsoft-Windows-Subsystem-Linux` and `VirtualMachinePlatform` on the build machine over SSH (DISM, no reboot). They take effect at the next reboot. Still waiting on the BIOS SVM setting (dev issue 1; human visit planned for 2026-12-09).
- 2026-12-09 — SVM was enabled in the BIOS (human). The hypervisor is present and the machine booted at 08:25.
- 2026-12-09 — The inbox `wsl.exe` stub won't install over SSH (it just prints "not installed"). Installed the WSL **3.0.5** MSI from github.com/microsoft/WSL instead (sha256 `2313EFC5…25EAA`, Authenticode Valid, Microsoft Corporation). Kernel 6.18.58.1-1.
- 2026-12-09 — Wrote `C:\Users\xxx\.wslconfig` (memory=36GB, processors=24, swap=16GB) and set the WSL default version to 2. Power plan: AC standby and hibernate set to 0 (never).
- 2026-12-09 — `wsl --install -d Ubuntu-24.04 --no-launch --web-download` re-ran DISM for VirtualMachinePlatform and reported "Changes will not be effective until the system is rebooted". No distribution was registered. Waiting for one reboot.
- 2026-12-09 — Rebooted remotely, with the user's agreement, and the machine was back in about 2 minutes. Ubuntu-24.04 installed (WSL 2). Root bootstrap:
  - user `xxx` with passwordless sudo
  - `/etc/wsl.conf` (`systemd=true`, `default=xxx`)
  - `apt upgrade` plus build-essential, git, curl, unzip, jq, tmux, ca-certificates and gh
  - Docker Engine 29.10.1 from Docker's apt repository, with `xxx` in the `docker` group

  User bootstrap: pixi 0.86.0, Claude Code 2.1.339 (native installer, `~/.local/bin` on PATH) and the global git identity (Matt Wilson / noreply). Scripts kept in `~/bootstrap/`.
- 2026-12-09 — Created the Windows scheduled task `3DGeo-WSL-KeepAlive`: at startup and at logon, S4U, it runs `wsl.exe -d Ubuntu-24.04 --exec /bin/sleep infinity`, so the VM stays up with no one logged in. A `tmux` session started over SSH survived the disconnect for over 100 s.
- 2026-12-09 — Agent-side M0 checks, in WSL over SSH:
  - `whoami` xxx; PID 1 systemd; `sudo -n` ok
  - `docker run --rm hello-world` ok, without sudo
  - `pixi --version` 0.86.0; `claude --version` 2.1.339; gh 2.45.0; git 2.43.0
  - `nproc` 24; `free -g` total 35; `df -h ~` 1007G with 953G free
  - Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2
  - `nvidia-smi`: RTX 5070, driver 610.88, 12 GB

  Still to do: `gh auth status`, `gh repo view`, the clone and the `.env` check. All are waiting on the human steps.
- 2026-12-09 — Human M0 steps done: a fine-grained PAT (the first one was revoked after exposure and reissued), the Claude Code login in WSL, and `.env`.
- 2026-12-09 — **M0 exit checks all pass**, using `~/bootstrap/access-check.sh` on the build machine. Keys are passed to curl via stdin and scrubbed from the output, and are never printed.
  - GitHub: `gh auth status` shows MatthewDWilson logged in; `gh repo view` shows the private repository, default `main`; `gh auth setup-git` is the credential helper. The clone at `~/src/3dgeo-tiles` is at 9fa6259 and clean, and a push dry-run succeeds. The AOI sha256 matches.
  - `.env`: mode 600, owner xxx. Git ignores it and doesn't track it. `LINZ_DATA_SERVICE_API_KEY` and `LINZ_BASEMAPS_API_KEY` are set; `THREEDGEO_DATA_DIR` is empty (default).
  - LINZ Data Service: WFS GetFeature on layer 101290 over the AOI returns HTTP 200 GeoJSON with features (`building_id`, `capture_method`, …). A bogus key gets HTTP 400.
  - LINZ Basemaps: the WMTSCapabilities request with the key returns HTTP 200. **Basemaps only checks the key's format:** a malformed key gets 400 "API Key Invalid: malformed", but a well-formed made-up `c01…` key gets 200, and tile requests return 200 even with no key. So "key accepted" is the strongest check possible. Code must not treat a Basemaps 200 as proof the key is valid.
  - Anonymous sources:
    - OpenTopography: the listing finds all 20 AOI LAZ tiles; a sample HEAD returns 200 at 8.1 MB.
    - LINZ: the DEM and DSM collections, DEM item `BW24_10000_0402`, and the imagery 0.04 m and 0.25 m collections all return 200.
    - Overture: the STAC `latest` is `2026-11-18.0`; the S3 buildings listing and the Azure mirror both return 200.
    - PROJ: the `cdn.proj.org` geoid grid returns 200 at 5.2 MB.
  - Claude Code 2.1.339: `claude auth status` shows loggedIn true (claude.ai).
- 2026-12-09 — **M1 done.** Branch `m01-scaffold`, dev issue 2 (squash-merged, `912d25f`, tag `m1-done`). Delivered: pixi environment and lock; core package `three_dgeo_tiles` with `crs` (geoid guard), `doctor`, `validator`, `secrets`, `logging` and a Typer CLI skeleton; pinned Node tools; GitHub Actions CI with a cached geoid grid; Dependabot for Actions; ADRs 0001–0010; CLAUDE.md reconciled with plan §8. M1 GitHub milestone closed; R1 review-checkpoint dev issue 3 opened. **Not starting M2 until R1 is approved.**
- 2026-12-09 — **R1 decisions (dev issue 3, MatthewDWilson):**
  1. CLI loading `.env`: accepted.
  2. CI fetching the geoid grid on a cold cache: accepted.
  3. Grid checksum: a **warning, not a failure**. `doctor` now reports `WARN` if the grid's sha256 differs from `crs.GEOID_GRID_SHA256`; the h − H check still gates.
  4. gh upgraded to 2.106.1 (setup session). The agent now acts as `MatthewDWilson-agent`.
  5. CI required before merging to `main`: **branch protection and rulesets are unavailable** (private repository on GitHub Free; GitHub refuses them), so this is **enforced by rule** (CLAUDE.md): never merge a PR unless its latest CI run is green. No protection is configured.

  **R1 approved** by MatthewDWilson.
- 2026-12-09 — **M2 done** (dev issue 5): GLB and tileset writers, synthetic skeleton product, `serve`, CesiumJS viewer, Playwright tests (also in CI), 8 viewpoint candidates. ADRs 0011–0012. R2 review-checkpoint issue opened; M3 may proceed while waiting, M4 waits for R2.
