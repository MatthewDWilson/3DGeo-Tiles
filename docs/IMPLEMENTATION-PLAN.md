# 3DGeo-Tiles — Claude implementation plan

> **Partly current.** Section 3 (source facts) and section 5 (technical specification) are still binding. The milestones up to M12 are finished. For what comes next, read [V1-PLAN.md](V1-PLAN.md).

**Status:** Roadmap for autonomous implementation. Supersedes `3dgeo_tiles_technical_design.md` wherever they conflict.
**Date:** 8 December 2026. External facts were verified online on this date (see Appendix B).
**Audience:** a Claude Code agent implementing the system on a dedicated Windows + WSL2 Ubuntu machine, and the project team reviewing its progress.
**Inputs reviewed:**
- `3dgeo_tiles_technical_design.md` (ChatGPT; "the design").
- `planreview-nemotron-2.5-super-vi.md` (Nemotron; "the Nemotron review").
- `aoi.geojson`.
- Live checks of the EDDIE repository, OpenTopography, LINZ AWS buckets, Overture, and the 3D Tiles and reconstruction tool ecosystems.

---

## 0. How to use this document (agent instructions)

1. Read §1 (decisions) and §2 (corrections) once, in full. Treat §3 (verified source facts) and §5 (technical specification) as the contract.
2. Work milestone by milestone (§7). Do not start a milestone until the previous one meets its **Exit** criteria. The exception is milestones explicitly marked parallelisable.
3. The design document remains useful background (motivation, requirements FR-01..FR-20, provenance philosophy, style-profile philosophy). Where it disagrees with this plan, this plan wins. Where this plan is silent, follow the design and record the choice in an ADR.
4. Facts in this plan were true on 2026-12-08. Before relying on an external tool's CLI flags, file layout or release, **re-verify it with a short spike** and record the result in `docs/STATUS.md`. Items marked **[verify]** are known to be uncertain.
5. Maintain these files at all times:
   - `docs/STATUS.md`: current milestone, done/next, blockers, measured numbers.
   - `docs/decisions/NNNN-*.md`: ADRs.
   - `CHANGELOG.md`.
6. Stop and ask the human (§8.4) rather than guessing on credentials, licences, scope changes, or anything outside the repository and WSL environment.

---

## 1. Decision summary

| # | Decision | Choice | Why |
|---|---|---|---|
| D1 | Project/repo | `3dgeo-tiles` monorepo; core distribution `3dgeo-tiles`, import package `three_dgeo_tiles`, CLI `3dgeo-tiles`; EDDIE plugin distribution `eddie-3dgeo-tiles`, import package `eddie_3dgeo_tiles` | As in the design. A Python identifier cannot start with a digit. |
| D2 | Licence | **AGPL-3.0-or-later** (SPDX `AGPL-3.0-or-later` in every `pyproject.toml`) | User decision. It is compatible with EDDIE, and AGPLv3 §13 lets the project use GPL-3.0 tools (roofer) directly. |
| D3 | Platform | Windows host reached by SSH; all work inside **WSL2 Ubuntu 24.04**, repo on the WSL ext4 filesystem; **Docker Engine inside WSL** (not Docker Desktop) | User decision. Docker Desktop needs a paid subscription for organisations over 250 staff. |
| D4 | Environment | **pixi** (conda-forge) for Python 3.12, GDAL, PDAL, PROJ and Node 22. pip (via pixi `pypi-dependencies`) only for packages that are not on conda-forge. One lock file, `pixi.lock`. | GDAL/PDAL/PROJ must come from one consistent binary stack, and python-pdal is sdist-only on PyPI. |
| D5 | First milestone scope | **POC = terrain + LOD2 buildings + roads + water + trees**, with metadata picking, a companion layer and QA. This covers M1–M9. | User decision: LOD2 is required in the first milestone. |
| D6 | LOD2 buildings | **3DBAG `roofer`** (GPL-3.0, C++, v1.0.0 2026-04-20), run as a **pinned Linux binary** (Docker image as fallback) via subprocess. Output is CityJSONSeq, converted to meshes by our own Python converter. | It is the only maintained open tool that produces LoD1.2/1.3/2.2 from footprints plus LiDAR. A subprocess keeps it swappable and EDDIE-worker friendly. |
| D7 | LOD1 baseline | Our own Python extrusion (percentile roof height) | This is the fallback whenever roofer fails a building, and it gives the parent-tile LOD. |
| D8 | Rejected: 3dfier | Not used | It only lifts polygons to LOD0/1 (no roofs) and needs a land-cover partition. The Nemotron review misnamed it "3difier" and overstated its maintenance. |
| D9 | GLB writer | **Our own module on pygltflib** (MIT) that writes geometry, `_FEATURE_ID_0`, `EXT_mesh_features` and `EXT_structural_metadata` property tables | Tested by hand: it passes the validator with 0 errors. There is no maintained Python library for EXT_structural_metadata. trimesh corrupts the extensions on export. |
| D10 | tileset.json | Our own Python writer: an explicit quadtree, with **external tilesets per layer** referenced from a root tileset | Simple and widely supported. It allows independent regeneration per layer. Implicit tiling and `3DTILES_multiple_contents` are deferred. |
| D11 | Terrain delivery | **Terrain as 3D Tiles GLB content** (textured with the orthophoto, unlit), plus skirts | It keeps one output format. Every layer carries absolute ellipsoidal heights, so no clamping is needed. Quantized-mesh export is backlog. |
| D12 | Terrain meshing | 1 m LINZ DEM, then **pymartini** RTIN on 257×257 node grids per tile at every level. `geometricError` is the *measured* maximum deviation. | MIT licence, wheels for Python 3.11–3.14, and fast. |
| D13 | Optimisation | **None in the POC** (uncompressed GLB). M10 adds glTF Transform 4.5.1 (`weld`, `draco`) plus our 8-byte realign step, gated by the validator. **gltfpack is forbidden** on metadata tiles. Meshopt waits until realign supports it. | gltfpack strips the metadata extensions. glTF Transform output fails the alignment check unless repacked. |
| D14 | Validation | **CesiumGS 3d-tiles-validator 0.6.1** (Node 22), required to report 0 errors. Warnings are allowed only from an allow-list. | The validator also checks metadata and runs glTF-Validator. |
| D15 | Viewer | Static **CesiumJS 1.148.x** page with no Cesium ion token, plus **Playwright headless Chromium** for automated load, pick and screenshot tests | The agent can then check visual results and picking without a human. |
| D16 | Coordinates | Processing in EPSG:2193 + EPSG:**7839** (NZVD2016). Output: per-layer root `transform` = ENU→ECEF at the AOI anchor. Vertices in local ENU metres written as glTF `(E, U, −N)`. Ellipsoidal heights come from the **NZGeoid2016 grid** (N ≈ +12.1 to +12.2 m in the AOI). | Verified. The design's EPSG:7893 is wrong. |
| D17 | Buildings source | Overture `buildings/building` (pinned release, cached locally). LINZ NZ Building Outlines is an optional override (needs a free LDS key). | It matches the design default. In the AOI, Overture buildings are almost entirely OSM, which in NZ largely comes from the LINZ import **[verify]**. |
| D18 | LiDAR classes | **Do not trust class 6 (building).** Derive building points by overlaying footprints on non-ground points with HAG > 2 m. Verify the vegetation classes in M2. | Only 0.02% of the dataset's points are class 6, while 46% are class 1. |
| D19 | Queue/orchestration | **No Celery in core.** A minimal in-process stage runner with fingerprinted, restartable stage directories. A standalone API (FastAPI, M11) and the EDDIE plugin (M12) wrap the same `run_build()` | This keeps the core small and testable. |
| D20 | Deferred | LLM style authoring; calibrated Canterbury style profile (human-led); Giro3D; implicit tiling; quantized-mesh; procedural facade windows; roof textures from ortho; KTX2; tree GPU instancing; other regions | Each is a later milestone or backlog item (§7, M13). |

---

## 2. Review findings: corrections to the design and the Nemotron review

### 2.1 Factual errors corrected

| # | Item | The documents said | Verified fact (2026-12-08) | Impact |
|---|---|---|---|---|
| C1 | NZVD2016 EPSG code | EPSG:7893 (design §7.2, §16.1, §21; OpenTopography's page has the same error) | **EPSG:7839** is NZVD2016 height. 7893 is a St Helena transformation. The compound CRS is `EPSG:2193+7839`. EPSG:11460 is unknown to PROJ 9.7.1. | Hard-code 7839 and add a test. |
| C2 | Geoid handling | "record vertical CRS" | 3D Tiles need **ellipsoidal** heights. The NZVD2016 → ellipsoid shift is about **+12.2 m** in the AOI and needs `nz_linz_nzgeoid2016.tif`. Without the grid, PROJ **silently** uses a ballpark transform. | Mandatory grid check (§5.1). |
| C3 | AOI location | "near Christchurch" | The AOI is **Kaiapoi, Waimakariri District**: NZTM x 1570721–1572991, y 5195456–5197831. | It changes which imagery collections apply. |
| C4 | LiDAR density | 11.9 pts/m² | That is the dataset average. **In the AOI it is about 5.6 pts/m²** (header counts; the survey spec is ≥4 pulses/m²). | roofer quality is lower than its about 10 pts/m² sweet spot. Set expectations and use QA thresholds. |
| C5 | LiDAR classes | "ground/building/vegetation classes" | Dataset-wide, class 6 is 95.9M of 407B points and class 1 is 186B. Assume **buildings are unclassified**. Vegetation classes in the AOI are unverified. | A reclassification step (§6.6) is required before roofer. |
| C6 | LiDAR format/access | "preferably COPC"; may need `OPENTOPOGRAPHY_API_KEY` | The tiles are **LAZ** (LAS 1.4, PDRF 6), not COPC. Download is **anonymous** from the OpenTopography S3 endpoint. The OT point-cloud API needs a key, but we do not use it. | Remove the OT key from the required configuration. |
| C7 | LiDAR tile naming | — | `CL2_BW24_2020_1000_<rrcc>.laz`, 1:1000 sheet tiles of 480×720 m. **20 tiles, 147 MB** cover the AOI. | The source adapter uses the tile index. |
| C8 | Overture attributes | Height/width "where present" | In the AOI there are 4,854 buildings, **4 with `height` and 10 with `num_floors`**. There are 1,143 road segments, **0 with `width_rules`**. | Heights must come from LiDAR, and widths from class defaults. |
| C9 | Overture retention | "pin release" | Overture keeps **only about 2 releases (≤60 days)**. Schema v2.0.0. The 2026-12-16.0 release is a **breaking-change** quarterly release. | Cache the extract and its checksum locally. Replay uses the cache. Test field names against the pinned release. |
| C10 | EDDIE plugin contract | 8 contributions, including `instructions_path`, `styles_dir`, `on_worker_ready()`, `Config` | **Only `blueprint`, `tasks`, `processes`, `catalog()` exist.** The other four were never implemented. Blueprints are registered **without a url_prefix**. The WPS namespace comes from the **module name with `eddie_` stripped**, not the entry-point name. | M12 is specified against the real contract. |
| C11 | EDDIE serving | "serve via static/object storage" | Core has **no static server and no 3D Tiles support**. `/stored_data` is shared by the backend and worker. `.glb` MIME is missing on Python ≤3.13. | The plugin serves files itself with explicit MIME types. |
| C12 | EDDIE version | Target v5 tag | `v5.0.0-rc1` is **not on** `v5-integration` (squash-merged). There is no v5 GitHub Release and no v6 branch. Branch HEAD is `a684546` (2026-12-07). | Pin the commit and recheck at M12. |
| C13 | 3D Tiles writer | Open question Q5; py3dtiles listed | **py3dtiles has no EXT_mesh_features/structural metadata** and defaults to 1.0/b3dm. | Resolved by D9 and D10. |
| C14 | Mesh optimisation | "investigate meshoptimizer/Draco" | **gltfpack strips both metadata extensions** (tested). glTF Transform keeps them but breaks the 8-byte alignment (tested). | D13. |
| C15 | 3dfier (Nemotron) | "3difier", "actively maintained", LOD1 | The name is **3dfier**. v1.5.0 (2026-09-08) has had no commits since. LoD0/1 only. Not suitable for LOD2. | D8. |
| C16 | Triangulation licence | — | trimesh may fall back to `triangle`, whose Shewchuk core **forbids commercial distribution**. | Never install `triangle`. Use mapbox-earcut or manifold3d. |
| C17 | LINZ Basemaps | Optional preview | Needs an API key. Standard keys expire after 90 days. | Optional. Never required for builds. |

### 2.2 Gaps in the design, now filled

| Gap | Where it is resolved |
|---|---|
| No concrete coordinate pipeline (y-up/z-up, float32 precision, transforms) | §5.1 |
| No tiling grid, LOD levels or geometric-error rules | §5.2, §5.3 |
| No concrete GLB/metadata profile | §5.4 |
| Feature identity across tiles, splits and LODs | §5.5 |
| Exact source endpoints, auth, sizes and attribution text | §3 |
| Build vs adopt for reconstruction (Nemotron G1) | D6–D8, §6.6 |
| Conversion to glTF (Nemotron G2) | §6.6 (CityJSON → mesh converter) |
| Licence compatibility (Nemotron G3) | D2 |
| Terrain meshing library (Nemotron G4) | D12, §6.4 |
| Tree assets (Nemotron G5) | Procedural archetypes generated in code (§6.8). No third-party assets in the POC. |
| API security (Nemotron G6) | M11: localhost bind, bearer token, AOI area limit, one concurrent job |
| Budgets and halo (Nemotron G7) | §5.8 |
| Autonomous verification of visual output | Playwright plus screenshots (§5.9) |
| Machine and environment setup | §4, M0 |

### 2.3 Design content kept as-is

These parts of the design are kept:
- The evidence order (measured, then tagged, then style-inferred) and the labelling of synthetic detail.
- Stable feature IDs and the companion GeoParquet layer.
- The source lock and its provenance.
- Secrets in environment variables with redaction.
- Atomic publication.
- Per-stage fingerprints.
- The style profile as a data-only JSON Schema with deterministic seeds.
- Licence separation (§20).
- The non-goals (§2.2).

### 2.4 Design content deferred

These parts move out of the POC:
- **LLM-assisted style authoring (§10.4):** backlog.
- **Regional calibration sampling (§10.3):** a human-led task. Until it is done, the POC ships only the generic default profile.
- **Giro3D (FR-09a):** M10 or later.
- **Multiple contents per tile and implicit tiling:** backlog.
- **OSM snapshot provider (FR-03 enrichment):** M10.
- **Progressive delivery:** backlog.

---

## 3. Verified source facts for the POC AOI

AOI file: repository root `aoi.geojson`, a CRS84 polygon. Preserve it byte-for-byte. AOI id: `kaiapoi-poc`.
- Extent: lon 172.6386–172.6665, lat −43.3932 to −43.3719.
- NZTM (EPSG:2193) bounding box: x 1570721–1572991, y 5195456–5197831.
- Area about 5.3 km².

| Source ID | Access (anonymous unless stated) | Format | CRS / vertical | Licence and attribution | Size for AOI |
|---|---|---|---|---|---|
| `opentopography.nz20_cant2` | Files: `https://opentopography.s3.sdsc.edu/pc-bulk/NZ20_Cant2/<name>.laz` (a `.lax` sits beside each). Listing: `https://opentopography.s3.sdsc.edu/pc-bulk?list-type=2&prefix=NZ20_Cant2/CL2_BW24`. Tile index: `.../pc-bulk/NZ20_Cant2/NZ20_Cant2_TileIndex.zip` (7.2 MB shapefile). AOI tiles: `CL2_BW24_2020_1000_{40..43}{15..19}.laz`, 20 tiles. | LAZ, LAS 1.4, PDRF 6 | EPSG:2193 + 7839 (WKT in the files is correct; the file declares Northing,Easting axis order) | CC BY 4.0. Citation: *"Environment Canterbury Regional Council, Waimakariri District Council, Hurunui District Council, and Toitū Te Whenua LINZ (2025). Canterbury, New Zealand 2020-2025. Collected by Aerial Surveys, distributed by OpenTopography and LINZ. https://doi.org/10.5069/G9Q23XF8"*. Derived works: *"Copyright in the underlying dataset from which this work has been derived is owned by Environment Canterbury Regional Council"* | 147 MB, about 38M points |
| `linz.elevation.dem_1m` | `https://nz-elevation.s3.ap-southeast-2.amazonaws.com/canterbury/canterbury_2020-2023/dem_1m/2193/collection.json`. AOI items: `BW24_10000_0402`, `BW24_10000_0502` | COG float32, LERC, nodata −9999 | EPSG:2193. **Vertical not in GeoTIFF keys: assign EPSG:7839** | CC BY 4.0. Licensor: Environment Canterbury (read `providers` from STAC) | Window read, a few MB |
| `linz.elevation.dsm_1m` | Same collection path with `dsm_1m` | as above | as above | as above | QA only |
| `linz.imagery.waimakariri_2025_0.04m` (default) | `https://nz-imagery.s3.ap-southeast-2.amazonaws.com/canterbury/waimakariri_2025_0.04m/rgb/2193/collection.json`, 70 items `BW24_500_{079..085}{029..038}`. Captured 8–16 Feb 2025. | COG RGBA, WebP, 6000×9000 px | EPSG:2193 | CC BY 4.0. Licensor: Waimakariri District Council (read from STAC) | Overview reads at 0.16 m: about 350 MB read, mosaic far smaller |
| `linz.imagery.waimakariri_2025_0.25m` (fallback) | `.../canterbury/waimakariri_2025_0.25m/rgb/2193/collection.json`, items `BW24_10000_0402/0502` | COG | EPSG:2193 | CC BY 4.0 | about 1 GB whole; window read |
| `overture.buildings` | STAC `https://stac.overturemaps.org/catalog.json` for the latest release. Data: `s3://overturemaps-us-west-2/release/<release>/theme=buildings/type=building/*.parquet` (Azure mirror: `https://overturemapswestus2.blob.core.windows.net/release/...`). Filter on `bbox` struct columns (DuckDB). Release on 2026-12-08: `2026-11-18.0` | GeoParquet | EPSG:4326 | ODbL-1.0: "© OpenStreetMap contributors, Overture Maps Foundation". Plus "Esri Community Maps contributors, CC BY 4.0" for Esri-sourced records (216 in the AOI) | under 2 MB |
| `overture.transportation` | Same pattern, `theme=transportation/type=segment` | GeoParquet | EPSG:4326 | ODbL. Include the source attributions listed in each record's `sources[]` (OSM, TomTom) | under 1 MB |
| `overture.water` | `theme=base/type=water` **[verify coverage of the Kaiapoi River in M2]** | GeoParquet | EPSG:4326 | ODbL | small |
| `overture.land_use`, `overture.land_cover` (added in M10, ADR 0033) | `theme=base/type=land_use` and `theme=base/type=land` (OSM landuse, leisure and natural areas; verified on release 2026-11-18.0 over Kaiapoi) | GeoParquet | EPSG:4326 | ODbL | small |
| `linz.building_outlines` (optional) | LDS layer 101290 via WFS. **Needs `LINZ_DATA_SERVICE_API_KEY`** (free) | WFS / GeoPackage | EPSG:2193 | CC BY 4.0, "Land Information New Zealand via LINZ Data Service" | small |
| `proj.nzgeoid2016` | `https://cdn.proj.org/nz_linz_nzgeoid2016.tif`, or `projsync --file nz_linz_nzgeoid2016.tif` | GeoTIFF grid | EPSG:9326 transformation | open | 5.2 MB |

Notes:
- **Other LiDAR:**
  - Rangiora 2014 (OT `OTLAS.122016.2193.6`) also covers 100% of the AOI, but it is older. It is a possible fallback only.
  - Waimakariri 2023 and Kaikōura–Waimakariri 2022 cover about 2% each.
  - LINZ has no public point-cloud bucket; `nz-elevation` holds rasters only.
- **Imagery alternatives:** `waimakariri_2021_0.05m`, `waimakariri_2024_0.25m`. Christchurch collections cover the AOI only partially.
- **Imagery coverage check:** always confirm coverage against each collection's `capture-area.geojson`, not just tile names.
- **Datum epoch:** NZGD2000 is ITRF96 at epoch 2000. Against current WGS84 realisations, expect an offset of up to about 1 m. Accept and document this for the POC.
- **Temporal mismatch:** LiDAR 2020 (AOI tiles processed 2021) vs imagery 2025. Buildings may have changed. QA must report footprints with no LiDAR support.

---

## 4. Target machine and environment

### 4.1 Minimum and recommended machine

| Resource | Minimum | Recommended |
|---|---|---|
| CPU | 4 cores, virtualisation enabled | 8+ cores |
| RAM | 16 GB (WSL limited to 12 GB) | 32 GB+ (WSL 24 GB) |
| Disk (WSL VHDX) | 60 GB free | 150 GB free SSD |
| GPU | none required | — |
| Network | Unfiltered HTTPS to `*.amazonaws.com`, `opentopography.s3.sdsc.edu`, `stac.overturemaps.org`, `cdn.proj.org`, `github.com`, `registry.npmjs.org`, `conda.anaconda.org`, `prefix.dev`, `cdn.jsdelivr.net` | Also `overturemapswestus2.blob.core.windows.net` |

### 4.2 The actual build machine (surveyed 2026-12-08)

| Item | Value |
|---|---|
| Host | The development workstation (host name kept off GitHub), reached by `ssh xxx@<development-workstation>` with key authentication. `xxx` stands for the human's university user ID. |
| OS | Windows 11 Enterprise, build 26300. The OpenSSH default shell is `cmd`. The SSH session is **elevated (local admin)**. |
| Hardware | Custom PC: ASUS ROG STRIX B550-F GAMING WIFI II (AMI BIOS 3405, 2023-12-13), **AMD Ryzen 9 5950X (16C/32T)**, **48 GB RAM**, **NVIDIA RTX 5070**, C: has 1.6 TB free |
| Virtualisation | **Disabled in firmware** (`systeminfo`: "Virtualization Enabled In Firmware: No"). AMD **SVM Mode** must be enabled in the BIOS. This is a **blocker for WSL2**, it needs physical access, and the board has no remote BIOS management. |
| WSL | Not installed. The features `Microsoft-Windows-Subsystem-Linux` and `VirtualMachinePlatform` are **Disabled**. |
| Tools on Windows | git (MinGit), gh, Python launcher. No Docker, Node, pixi or Claude Code. |
| Network | Direct, no proxy. Every host listed in §4.1 returns HTTP 200 with clean TLS verification. |
| Power plan | Balanced. Set it to never sleep (see below). |

Over SSH, run PowerShell as `powershell -NoProfile -EncodedCommand <base64 UTF-16LE>` to avoid `cmd` quoting problems. On the planning laptop, Git Bash's `HOME` is `P:\`. Use `C:\Windows\System32\OpenSSH\ssh.exe`, which reads `C:\Users\xxx\.ssh`, to reach the build machine.

### 4.3 Bootstrap (M0)

> **As run on 2026-12-09.**
> - Over SSH, the inbox `wsl.exe` stub only prints "not installed". Install the signed MSI from `github.com/microsoft/WSL/releases` (3.0.5) with `msiexec /qn` instead.
> - Even after the BIOS reboot, a second reboot was needed before `wsl --install -d Ubuntu-24.04 --no-launch --web-download` would register the distribution.
> - The keep-alive in step 7 is the scheduled task `3DGeo-WSL-KeepAlive` (S4U, triggered at startup and at logon, running `wsl.exe --exec /bin/sleep infinity`). It does not depend on anyone logging on.
>
> - **GitHub identity (2026-12-09):** the agent acts as the machine account `MatthewDWilson-agent`.
>   - Access: collaborator with write access, no admin.
>   - Token: classic, scopes `repo`, `workflow` and `read:org`. A fine-grained token cannot contribute to a personal repository where the account is only a collaborator.
>   - gh 2.106 is installed from GitHub's apt repository.
>   - Branch protection is unavailable (private repository on GitHub Free), so "CI green before merge" is enforced by rule (`CLAUDE.md`).
> - **Watcher (2026-12-09):** systemd `3dgeo-watch.timer`, every 2 minutes, runs `~/bootstrap/watch-human.py`.
>   - It polls for new comments, PR review comments and issues by `MatthewDWilson`.
>   - It wakes the tmux `impl` Claude session with a one-line `[watcher]` pointer. It never copies comment text into the prompt.
>   - If Claude isn't running, it starts `claude --permission-mode auto --continue`.
>   - State and log: `~/.local/state/3dgeo-watch/`.
>
> See `docs/STATUS.md`.

Steps marked **[human]** need physical presence or a personal login. Every other step is done by the agent over SSH, using the elevated session.

1. **[human, physical]** Reboot into the BIOS (press Del at POST). Go to Advanced Mode → Advanced → CPU Configuration → **SVM Mode = Enabled**. Save and exit (F10).
2. **[agent]** Run `dism /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart` and `dism /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart`. Then run `wsl --install --no-distribution` and `wsl --update`, and reboot remotely with `shutdown /r /t 5`. Steps 1 and 2 can share a single reboot if the human is present.
3. **[agent]** Verify that `systeminfo` shows virtualisation enabled and that `wsl --status` shows default version 2.
4. **[agent]** Run `wsl --install -d Ubuntu-24.04 --no-launch`. Create the Linux user `xxx` (the human's university user ID) non-interactively (`wsl -d Ubuntu-24.04 -u root -- useradd -m -s /bin/bash -G sudo xxx`) with passwordless sudo, and set it as the default user in `/etc/wsl.conf`.
5. **[agent]** Write `C:\Users\xxx\.wslconfig`, then run `wsl --shutdown`:
   ```ini
   [wsl2]
   memory=36GB
   processors=24
   swap=16GB
   ```
6. **[agent]** In Ubuntu, write `/etc/wsl.conf`:
   ```ini
   [boot]
   systemd=true

   [user]
   default=xxx
   ```
   Then run `wsl --shutdown`.
7. **[agent]** WSL shuts down idle distributions. Keep the distribution alive for long builds by running them under `tmux` inside a session started by a Windows scheduled task at logon (`wsl -d Ubuntu-24.04 -- tmux new -d -s keep`), or by keeping an SSH session open. Set the power plan with `powercfg /change standby-timeout-ac 0` and `powercfg /change hibernate-timeout-ac 0`.
8. **[agent]** Install base packages: `sudo apt update && sudo apt install -y build-essential git curl unzip jq tmux ca-certificates gh`.
9. **[agent]** Install **Docker Engine** from Docker's apt repository, then `sudo usermod -aG docker xxx`. Docker is needed for the roofer fallback, the EDDIE compose tests and optional tools. Do not install Docker Desktop.
10. **[agent]** Install pixi with `curl -fsSL https://pixi.sh/install.sh | bash` (v0.86.0 on 2026-12-03).
11. **[agent]** Optional: check the GPU in WSL with `nvidia-smi`. The Windows driver provides it; do **not** install a Linux NVIDIA driver. The GPU is not needed for the POC.
12. **[human]** GitHub access for the build machine: create a **fine-grained personal access token** scoped to `MatthewDWilson/3DGeo-Tiles` only.
    - Permissions: Contents RW, Pull requests RW, Issues RW, Actions read, Workflows RW, Metadata read.
    - Expiry: 90 days.

    Then run `gh auth login --with-token` inside WSL. The agent runs `gh auth setup-git`. Git identity on the build machine: `git config --global user.name "Matt Wilson"` and `git config --global user.email "22532947+MatthewDWilson@users.noreply.github.com"`.
13. **[human]** Install Claude Code inside WSL with `curl -fsSL https://claude.ai/install.sh | bash`. The agent can run the installer; the human completes the login. Then run `claude` once over SSH and complete the login: open the printed URL on the laptop and paste the code back.
14. **[agent]** Clone the repository to `~/src/3dgeo-tiles`. Never place the repo under `/mnt/c`, `/mnt/d` or OneDrive: that is slow and breaks file locking.
15. **[human]** Create the secrets file. The agent must never read it, print it or copy its values anywhere:
    ```bash
    cd ~/src/3dgeo-tiles && cp .env.example .env && chmod 600 .env && nano .env
    ```
    It holds:
    - `LINZ_DATA_SERVICE_API_KEY=...`, for the optional LINZ building outlines in M10;
    - `LINZ_BASEMAPS_API_KEY=...`, optional, for preview only.

    Builds must succeed without either key. `.env` is git-ignored. Code checks only *whether* a key is set.
16. **[agent]** Run the implementation sessions on the build machine, inside WSL, in `tmux` (`tmux new -s impl`, then `claude --permission-mode auto`). They then survive SSH disconnects and do not depend on the planning laptop.
    - **Permissions (decided by the human 2026-12-09):** use Claude Code **auto mode**, together with the project allowlist and deny rules in `.claude/settings.json`. The deny rules cover `.env`, the AOI, force-push and `gh auth`.
    - Do not use `--dangerously-skip-permissions`.
    - If auto mode blocks an action, do not work around it: record it under **Blocked** in `docs/STATUS.md` and open a `needs-human` issue.

**M0 exit.** In a WSL shell reached over SSH, all of these must pass:
- `docker run --rm hello-world`
- `pixi --version`
- `gh auth status`
- `gh repo view MatthewDWilson/3DGeo-Tiles`
- `claude --version`
- `nproc` (expect 24 with the `.wslconfig` above), `free -g` (expect about 36 GB) and `df -h ~`
- A check that `.env` exists and is mode 600, without printing its contents

Record the output in `docs/STATUS.md`.

---

## 5. Technical specification

### 5.1 Coordinate pipeline

- **Processing CRS:** `EPSG:2193` horizontally and `EPSG:7839` (NZVD2016 height) vertically. All metric operations happen here: buffering, rasters, meshing.
- **Regions (ADR 0039):** the CRS, height system, geoid grid, separation range, check point and tile grid come from a region profile, `config/regions/<id>.yml`, chosen by the source profile's `region` (default `nz`) and recorded in the lock. The NZ values in this section are the `nz` region; other regions substitute theirs (for example `ch`: EPSG:2056 + LN02 EPSG:5728 with `ch_swisstopo_chgeo2004_ETRS89_LN02.tif`).
- **Output frame, per layer tileset:**
  - **Anchor** A = the AOI polygon centroid at H = 0 m NZVD2016, converted to ellipsoidal height. One anchor is shared by all layers.
  - `root.transform` = the 4×4 ENU→ECEF matrix at A, **column-major**: `[Ex,Ey,Ez,0, Nx,Ny,Nz,0, Ux,Uy,Uz,0, X,Y,Z,1]`. Child tiles have no transform.
- **Vertex path:**
  1. Start from (x, y, H) in EPSG:2193+7839.
  2. Convert with pyproj `Transformer.from_crs("EPSG:2193+7839", "EPSG:4979", always_xy=True)` to (lon, lat, h ellipsoidal).
  3. Convert to ECEF (EPSG:4978).
  4. Convert to local ENU about A (subtract A, rotate).
  5. Write glTF position `(E, U, −N)` as float32. 3D Tiles clients rotate glTF y-up to z-up.

  Never assume NZTM x/y equals E/N: grid convergence and scale factor differ.
- **Geoid guard (mandatory):** at startup, `crs.assert_geoid_available()` must do both of these and fail hard otherwise:
  1. Check that the transformer for `2193+7839 → 4979` uses `nz_linz_nzgeoid2016.tif`, by inspecting `TransformerGroup` or the operation description. The transformer must not be ballpark (`transformer.is_network_enabled` / `TransformerGroup.unavailable_operations` empty for the chosen path).
  2. Transform the anchor and check that h − H is between 11.9 and 12.5 m.

  Provision the grid with `projsync --file nz_linz_nzgeoid2016.tif`, or store it in `PROJ_DATA`/`PROJ_USER_WRITABLE_DIRECTORY`. Never rely on `PROJ_NETWORK` at build time.
- **Precision:** ENU magnitudes are ≤ 3 km, so float32 is better than 1 mm. Keep this true. For areas wider than about 10 km, M10 introduces per-tile anchors.
- **Winding:** triangles are counter-clockwise viewed from outside, in glTF space after the axis swap. Unit-test the normals of an extruded box.
- **Bounding volumes:** `box` in the anchor ENU frame, in tileset (z-up ENU) axes, not glTF axes. They are computed from the actual vertices plus skirts. Do not use `region` inside transformed tilesets. The root tileset may use `region` (radians, ellipsoidal heights), which ignores transforms.
- **Do not use** `CESIUM_RTC` or legacy b3dm/i3dm/pnts output.

### 5.2 Tiling grid and identifiers

- **Grid:** a quadtree in EPSG:2193 anchored at (0, 0).

  | Level | Cell size |
  |---|---|
  | L0 | 2048 m |
  | L1 | 1024 m |
  | L2 | 512 m |
  | L3 | 256 m |

  Cell `(level, ix, iy)` covers `[ix·s, (ix+1)·s) × [iy·s, (iy+1)·s)`. Tile ID string: `nztm-q/<level>/<ix>/<iy>`. The grid definition is config (`config/tiling/nztm-quadtree.yml`). **Other regions** (ADR 0040; approved by the human on dev PR 48, 2026-12-12) have their own grid file, named in the region profile (ADR 0039), with the same levels in the region's CRS and a tile ID prefix of the lower-case ISO 3166-1 alpha-2 code, the CRS name and `q`: Switzerland is `ch-lv95-q/<level>/<ix>/<iy>` in EPSG:2056 (`config/tiling/ch-lv95-quadtree.yml`). NZ keeps `nztm-q`.
- **Tile set:** only cells that intersect the AOI plus halo are created. Each layer tileset's root is a content-less node bounding all of the layer's L0 cells.
- **Ownership:**
  - **Buildings** go in the L3 cell containing the footprint's `representative_point()`. A building is included only if that point is inside the AOI polygon. Buildings are never cut.
  - **Trees** use the same rule with the trunk point.
  - **Terrain, roads and water** are clipped exactly to the AOI polygon, then split along cell boundaries (roads/water) or meshed per cell (terrain).
- **Halo:** process data over the AOI buffered by **50 m** in NZTM, so that DEM edges, roofer neighbourhoods and roads crossing the edge all have context. Clip outputs as above.

### 5.3 Layers, LOD and geometric error

The root `tileset.json` has `asset.version: "1.1"` and `geometricError: 1000`. Its children reference each layer's external tileset `layers/<layer>/tileset.json`, each with an appropriate `boundingVolume` and `geometricError`. Starting values below are tuned in M9 from screenshots.

| Layer | Levels with content | refine | Content per level | geometricError rule |
|---|---|---|---|---|
| `terrain` | L0–L3 | REPLACE | Each cell: DEM resampled so the cell has 257×257 nodes (8, 4, 2, 1 m spacing). pymartini `max_error` per level: 4.0, 1.5, 0.5, 0.15 m. Skirts. Ortho texture (§6.4). | The **measured** maximum absolute vertical deviation between the tile mesh and the 1 m DEM over the cell. A leaf gets its measured value (≤ 0.15 m), not 0. Root node: 2× the L0 value. |
| `buildings` | L1 (LoD1.2 blocks), L3 (LoD2.2) | REPLACE | L1: LoD1.2 of every building owned by its L3 descendants. L3: LoD2.2, falling back to LoD1.2/LoD1 per building. | L1: 4.0 m. L3: 0.0. Root: 60 m. |
| `transport` | L2 | ADD | Road and path surface polygons, draped | L2: 0.0. Root: 30 m (roads appear at close range only). |
| `water` | L2 | ADD | Flat water surfaces | 0.0. Root: 60 m. |
| `vegetation` | L3 | ADD | Tree meshes (merged per tile) plus canopy patches | 0.0. Root: 40 m. |
| `barriers` (added in M10, ADR 0038; optional) | L3 | ADD | Fences, hedges and walls: thin draped boxes, one primitive per material (fence, wall, hedge, rail). Mapped OSM barriers, and rule lines around residential plots. | 0.0. Root: 20 m. |
| `furniture` (added in workstream H, ADR 0112, approved by the human as P2-32; optional) | L3 | ADD | Street furniture: lamps, power poles, benches, bollards, bins and bus stops, and parked cars in car-park bays when the style has `furniture.parked_cars` (ADR 0116). Each is an instance (`EXT_mesh_gpu_instancing`, required) of a model of the furniture library, which is stored once in the layer under `assets/furniture/<version>/` and referenced by relative `uri`. Flat colours, no textures. Written only when the style profile has a `furniture` section; otherwise the product has no such layer, and its fingerprints and manifest are as without this row. | 0.0. Root: 15 m. |
| `groundcover` (added in workstream H, ADR 0135; optional; approved by the human, 27 December 2026) | L3 and L5 | ADD | Grass, tussock and flax tufts on open ground, when the style has a `groundcover` section: instances of the tree library's tuft models. An L3 tile holds the tall clumps and a tenth of the rest (error 2 m); tiles two levels finer (L5, 64 m, error 0) hold the others. The only layer with content below L3. | L3: 2.0; L5: 0.0. Root: 8 m. |

Notes:
- **Empty cells:** if a cell has no content for a layer, omit its content (keep the node only if it has children with content).
- **Viewer setting:** Cesium's `maximumScreenSpaceError` stays at the default 16, and M9 tunes it.

### 5.4 GLB content profile (`three_dgeo_tiles.gltf` module)

Use the tested spike `reference/spikes/make_glb_with_metadata.py` as the starting point.

- **Structure:** glTF 2.0 GLB, one buffer, one scene. One mesh per material group, one primitive per material. Positions are FLOAT VEC3 with accurate `min`/`max`. Indices are UNSIGNED_INT, or UNSIGNED_SHORT when there are fewer than 65,536 vertices.
- **Normals:** NORMAL (FLOAT VEC3) for lit layers; flat-shaded buildings duplicate vertices per face. Terrain is unlit (`KHR_materials_unlit`) with TEXCOORD_0, and its texture is JPEG (quality 85, embedded via bufferView, `mimeType: image/jpeg`). Buildings, trees and roads use COLOR_0 (UNSIGNED_BYTE normalized VEC4, or FLOAT VEC3) with a shared PBR material per layer: `metallicFactor 0`, `roughnessFactor` from the style. (As built: buildings have one material per texture group; transport has one per distinct style roughness, ADR 0052.)
- **Ground and road detail (amended in workstream H, approved by the human as P2-30, ADR 0110):** written only where the style sets `ground.detail` or `road.detail`. No style file sets them, so default products are as described above.
  - **Lit terrain (`ground.detail`):** the terrain is written lit, without `KHR_materials_unlit`. It gains NORMAL (straight up, so slopes are not shaded) and TANGENT, and a tiling `normalTexture` on TEXCOORD_0, repeated with `KHR_texture_transform` (listed in `extensionsUsed` only). `emissiveFactor`, with the base-colour texture as `emissiveTexture`, shows a share of the texture unshaded, which keeps the tone of unlit terrain.
  - **Roads (`road.detail`):** paved road surfaces gain TEXCOORD_0 (in metres, continuous across tiles), TANGENT, a tiling `normalTexture` and a tiling grey `baseColorTexture` that multiplies COLOR_0. Their material is named with the suffix `-detail`. Markings, structures and unpaved roads are unchanged.
  - **Format:** the maps are generated PNGs, 64 px by default, embedded via bufferView once per tile.
- **Water waves (amended in workstream H, ADR 0117):** written only where the style sets `water.waves`. No style file sets it, so default products are as described above. The water material gains a tiling `normalTexture` of the ripple pattern (a generated PNG, 128 px, embedded once per tile, on the ripple's TEXCOORD_0), its primitives gain TANGENT (constant), and its `roughnessFactor` may be lower. It adds no feature, tile, field or extension.
- **Kerbs (amended in workstream H, ADR 0112):** written only where the style sets `road.kerb`. No style file sets it, so default products are as described above. The transport layer gains a raised strip just inside the edge of paved carriageways of the listed classes. The strip is geometry of the road it stands on: same feature ID, same metadata, plain COLOR_0 with the layer's default material. It adds no feature, tile, field or extension.
- **Raised footpaths (amended in workstream H, ADR 0112):** written only where the style sets `road.footpath`. No style file sets it. Mapped, paved footpath surfaces of the listed classes are lifted by `raise_m` and gain side faces, as geometry of the same feature with plain COLOR_0. It adds no feature, tile, field or extension.
- **Base-colour textures on lit layers (amended in M10, approved by the human on dev issue 16, ADR 0021):** buildings, roofs and trees may also carry TEXCOORD_0 and a `baseColorTexture`, which multiplies COLOR_0. COLOR_0 stays on every vertex as the fallback colour.
  - **Format:** JPEG (quality 85), embedded via bufferView like the terrain texture.
  - **Roofs (amended for dev issue 31, ADR 0031):** shared procedural tiling textures by roof pattern, with REPEAT wrap and metric texture coordinates. The ortho is colour evidence only: COLOR_0 is the roof colour measured from it where reliable. No roof pixels are cut from the ortho, because layover on tall buildings makes them wrong.
  - **Roof relief (amended in workstream H, ADR 0118):** written only where the style sets `building.roof_texture.relief`. No style file sets it, so default products are as described above. The material of each listed roof pattern gains a tiling `normalTexture` of the pattern's relief (a generated PNG of 64 to 512 px a side, 128 px unless the style sets `relief_px`, embedded once per tile that uses the pattern, on the roof texture's TEXCOORD_0), and the primitives of those materials gain TANGENT (a vec4 per vertex, w = ±1). Geometry, colours, feature IDs and metadata are unchanged.
  - **Walls and tree foliage:** shared procedural tiling textures with REPEAT wrap and metric texture coordinates. Features that carry them are `synthetic_appearance = 1`.
  - **Still required:** validator 0 errors, determinism and the §5.8 budgets.
- **Feature IDs:** a `_FEATURE_ID_0` vertex attribute. Use FLOAT SCALAR, or UNSIGNED_SHORT with **byteStride 4** / padding so each element is 4-byte aligned (the validator rejects tightly packed UINT16). Value = row index into the tile's property table. The primitive extension is `EXT_mesh_features.featureIds = [{featureCount, attribute: 0, propertyTable: 0, label: "<layer>"}]`.
- **Metadata:** root `EXT_structural_metadata` with an embedded `schema` (id `3dgeo_tiles`, `version` = schema semver) and one `propertyTables` entry per primitive group.
  - **Allowed property types:** `STRING`, `SCALAR` FLOAT32/UINT32/UINT8 only. Booleans are UINT8 0/1. No enums or arrays in v1.
  - **String columns:** UTF-8 bytes plus UINT32 `stringOffsets` (count + 1).
  - **Alignment:** every bufferView starts on an **8-byte boundary**. bufferView `byteLength` must exactly equal `count × elementSize`; CesiumJS 1.148 warns on oversize views.
- **Property table columns** (class `feature`, shared by all layers; empty string or NaN when unknown):
  - `feature_id`, `feature_type`, `name`, `class`, `source_provider`, `source_record_id`, `product_version` (STRING)
  - `height_m`, `height_confidence` (FLOAT32)
  - `height_source` (STRING: `lidar_roofer|lidar_percentile|dsm|overture|osm|default|not_observed|official|procedural|model`; `not_observed` from schema 1.1.0, ADR 0016; `official` and `procedural` from 1.2.0, ADR 0046; `model` from 1.4.0, ADR 0108)
  - `lod` (STRING: `LoD2.2|LoD1.2|LoD1|n/a`)
  - `reconstruction_method` (STRING)
  - `synthetic_appearance` (UINT8)
  - `style_profile` (STRING, `<id>@<version>`)
- **Extension declarations:** declare `extensionsUsed` in each GLB, and declare the schema at tileset level too (`tileset.schema`, identical to the GLB schema). Add `extensionsRequired` only for compression (M10).
- **Determinism:** no timestamps or random generator names inside GLBs. The generator string is `3dgeo-tiles <version>`. Ordering is stable (features sorted by `feature_id`). Two builds from the same lock must produce byte-identical GLBs for all non-roofer stages.
- **Writer API:** `write_glb(path, primitives: list[PrimitiveSpec], property_table: pa.Table | None, schema: dict, texture: bytes | None)`. Validate every output in unit tests with the Node validator (`--tileContentFile`).
- **Never** pass final GLBs through trimesh export or gltfpack.

(Amendment, 0.24.0, approved in Decisions batch 2, P2-17 (the owner on hub #9, 2026-12-20 01:31 UTC): when vegetation instancing is enabled (opt-in, ADR 0082 and 0086), the instanced detail tiles (`*.trees.glb`) use `EXT_mesh_gpu_instancing` and reference the tree library's buffers and textures as external files (`layers/vegetation/assets/trees/<version>/`, or `<output>/libraries/trees/<version>/` in shared mode) instead of one embedded buffer. All other GLBs are unchanged.)

(Amendment, 0.31.0, approved in Decisions batch 2, P2-19 (the owner on #23, 2026-12-20 21:32 UTC, option A): when a style sets `tree.season.mode: time_slider` (opt-in, ADR 0092), each instanced tree model in the detail tiles is written as two nodes, leaves and bark, sharing the instance transforms. Both carry a second instance feature-ID set, `_FEATURE_ID_1`, labelled `phenology`, with no property table: the tree's phenology code (profile and jitter) on leaves, 0 on bark and evergreens. All other products are unchanged.)

(Amendment, 0.160.0, approved in Decisions batch 2, P2-46 (the owner on hub #41, 2026-12-26 13:49 UTC): when the style names a building style pack (`building.pack`, [ADR 0115](decisions/0115-building-style-packs.md), step 2), a building that gets a look from it records `pack` (the pack id), `look` (the look id) and `wall_material` in its `style_choices`; the look also gives its facade, door and unobserved roof fallback colours under the existing keys. Packs are opt-in: no shipped style names one, and output built with a style that has no `building.pack` is byte-identical to before. `roof_material` follows with the step that chooses roof materials from the look.)

(Amendment, 0.114.0, approved by the owner on hub #47, 2026-12-24 13:36 UTC ("Yes, please make the change to the contract."): in a seasonal product, a tree model whose `models.json` entry names a `blossom_card` is written in the near detail tiles with a third node, the flower cards, sharing the instance transforms. The card node's `phenology` codes are the tree's code plus `blossom_flag` (2^20); that model's leaf node codes are the code plus `card_flag` (2^21). Both flags are in `extras.phenology.code`. The card material is `leaves_<kind>_blossom` (alpha mask, not tinted) with the texture `leaf_<kind>_blossom.png`. Mid-level twins and all other products are unchanged.)

(Amendment, 0.118.0, approved by the owner on the agent hub, #47, 23:16 UTC 24 December 2026, "Yes to fruit - these are a key feature of those species": seasonal fruit.) A `models.json` entry may carry `"fruit": {"part": "fruit_<kind>", "profile": "<phenology profile id>"}`; its library model then has a part (material) `fruit_<kind>` holding every fruit of the tree in model coordinates (an exported model's `parts.fruit_<kind>`, scaled with the tree but never setting its base or height), and the profile must have a `fruit` window. The fruit part is never drawn with the tree. In a seasonal product, such a model is written in the near detail tiles with one more node holding only the fruit part, sharing the instance transforms; its `phenology` codes are the code of the fruit profile with the tree's jitter plus `fruit_flag` (2^22), or the flag alone for a tree with no seasons (never shown). The fruit flag is never added to another flag. `extras.phenology.code.fruit_flag` and a profile row's `fruit` (`start`, `end`, `anchor`) are written only where a profile has a fruit window. The fruit material is `fruit_<kind>` (opaque, not tinted) with the texture `fruit_<kind>.png`. Static products, mid-level twins and all other products draw no fruit and are unchanged.)

(Amendment, flower nodes, approved by the owner on the agent hub, #47, 19:04 UTC 25 December 2026, "Yes go ahead and merge #170 and build the flower nodes as suggested": seasonal flowers clear of the leaves.) A `models.json` entry may carry `"flower": {"part": "flower_<kind>", "profile": "<phenology profile id>"}`, alone or with `fruit`; its library model then has a part (material) `flower_<kind>` holding every flower (for example raceme cards) of the tree in model coordinates (an exported model's `parts.flower_<kind>` with `flower: true`, scaled with the tree but never setting its base or height), and the profile must have a `blossom` window. The flower part is never drawn with the tree. In a seasonal product, such a model's trees in leaf are written in the near detail tiles with one more node, `<label>_flower`, holding only the flower part and sharing the instance transforms; its `phenology` codes are the code of the flower profile with the tree's jitter plus `flower_flag` (2^23), or the flag alone for a tree with no seasons (never shown). The flower flag is never added to another flag, and is stripped first. The flower node shows through the profile's blossom window exactly as a flower card does (the blossom weight with its ramp, from the solstice or the blossom base, against the shader's hash). `extras.phenology.code.flower_flag` is written only where some near tree of the product has a flower node. The flower material is `flower_<kind>` (alpha mask, double-sided, not tinted) with the texture `flower_<kind>.png`, which is also its emissive texture at `emissiveFactor` 0.6 (the owner's pick, hub #47, 23:04 UTC 25 Dec) so that bright flowers read bright under the scene light. Static products, mid-level twins, leaf-off trees and all other products draw no flowers and are unchanged.)

(Amendment, 0.257.0, approved by the owner on the agent hub, #65, 00:19 UTC 29 December 2026, "That is a good addition. Approved; please go ahead.": leaf pieces.) A profile in `extras.phenology.profiles` may carry `leaf_piece_m`, the size in metres of the pieces its leaves fall in. It is written only where the profile sets it (five garden shrubs, 0.0625). Without it, the viewer uses 0.25 m, as before.

### 5.5 Feature identity

| Feature | `feature_id` | Notes |
|---|---|---|
| Building | `bldg:overture:<GERS id>`, or `bldg:linz:<building_outline_id>` | Stable across algorithm versions. The same ID is used at L1 and L3. |
| Road/path segment | `road:overture:<GERS id>` | If a segment crosses cell boundaries, each piece repeats the same `feature_id`. The companion layer has one row per feature, with a `tile_ids` list. |
| Rail segment | `rail:overture:<GERS id>` | Transport layer; same rules as roads. Added in M10 (ADR 0024). |
| Water | `water:overture:<GERS id>` | |
| Tree | `tree:<lidar source id>:<E rounded to 0.5 m>_<N rounded to 0.5 m>` | Deterministic given the lock and algorithm. Record `algorithm_version` in the companion layer. |
| Canopy patch | `canopy:<lidar source id>:<cell id>:<n>` | `n` = index after sorting by centroid. |
| Terrain | `terrain:<tile id>` | |
| Barrier (fence, hedge, wall; added in M10, ADR 0038) | `barrier:overture:<GERS id>` for a mapped OSM barrier; `barrier:rule:<E>_<N>` for a rule line, from its midpoint rounded to 0.5 m (`:<k>` added when two lines share one) | Mapped IDs are stable. Rule IDs are deterministic given the lock, the style profile and the algorithm. A line crossing cells repeats its ID in each tile; the companion layer has one row with `tile_ids`. |
| Furniture (added in workstream H, ADR 0112) | `furniture:overture:<GERS id>` for a mapped OSM point; `furniture:rule:lamp:<road feature_id>#<part>:<k>` for a lamp placed by rule, the k-th along that street part; `furniture:rule:car:<car park or parking space feature_id>:<n>` for a parked car, in the n-th bay of that car park or space (ADR 0116) | Mapped IDs are stable. Rule IDs are deterministic given the lock, the style profile and the algorithm. `feature_type` is `furniture` and `class` is the mapped class (`street_lamp`, `bench`, ...), or `parked_car`. `reconstruction_method` starts with `mapped` or `rule`, and `source_provider` is `overture` only for mapped objects. |
| Groundcover (added in workstream H, ADR 0135; approved by the human, 27 December 2026) | `groundcover:<land class>:<model>:<tile id>`: the tufts of one model in one land class in one tile. One feature for many tufts; its geometry is their multipoint. | Deterministic given the lock, the style profile and the algorithm. `feature_type` is `groundcover` and `class` is the model. `reconstruction_method` starts with `rule`. |

(Amendment, 0.31.0, approved in Decisions batch 2, P2-19 (the owner on #23, 2026-12-20 21:32 UTC, option A): the `phenology` feature-ID set of §5.4 is not a feature identity. Instances keep their tree `feature_id` in `_FEATURE_ID_0`.)

### 5.6 Companion layer and product layout

```text
build/<aoi_id>/<product_fp16>/            # immutable product directory
  tileset.json                            # root; references layers/*/tileset.json
  layers/<layer>/tileset.json
  layers/<layer>/tiles/<level>/<ix>_<iy>.glb
  metadata/features.parquet               # GeoParquet, EPSG:2193, one row per feature_id
  metadata/features.gpkg                  # optional (--gpkg)
  metadata/FIELDS.md                      # field dictionary
  source_lock.json                        # copy of the lock used
  style_profile.json                      # copy of the resolved profile
  manifest.json                           # product manifest
  ATTRIBUTION.md / attribution.json       # every source's licence and attribution text
  qa/qa-report.json, qa/qa-report.md, qa/validator-report.json, qa/screenshots/*.png
  citymodel/1/<ix>_<iy>.city.json         # opt-in (build --citymodel; ADR 0053, ADR 0054): CityJSON 2.0
  citymodel/1/<ix>_<iy>.city.gml          # opt-in (--citymodel-xml): CityGML 3.0
  citymodel/3dgeo-tiles.ext.json          # opt-in: copy of the CityJSON Extension schema
build/<aoi_id>/latest.json                # mutable pointer, written atomically (tmp + os.replace)
```

(Amendment, 0.4.0, design approved in Decisions batch 1, P2-1; merge pending in batch 2: the `citymodel/` folder and the manifest's `citymodel` block exist only when the city model is enabled; see `docs/CITYMODEL.md`.)

(Amendment, 0.24.0, approved in Decisions batch 2, P2-17 (the owner on hub #9, 2026-12-20 01:31 UTC): with vegetation instancing in `shared` library mode, publish places the tree library once at `<output>/libraries/trees/<version>/`, beside the products, and the manifest gains `libraries: [{id, version, sha256}]`. Instanced trees' `style_choices` gain `detail_model`. Nothing changes when instancing is off; see ADR 0086.)

(Amendment, 0.25.0, approved in Decisions batch 2, P2-18 (the owner on hub #9, 2026-12-20 13:40 UTC): when instancing uses photo textures (`vegetation.instancing.textures_dir`), `attribution.json` gains `assets: [{file, description, author, licence, licence_url, source}]` and `ATTRIBUTION.md` a "Tree library textures" section, the credits CC BY requires. Nothing changes otherwise; see ADR 0088.)

(Amendment, 0.48.0, approved in Decisions batch 2, P2-26 (the owner on hub #32, 2026-12-21 14:57 UTC: "#83: approve"): a user species-area file (`vegetation.species_areas`, ADR 0104) is a source of the product. `attribution.json` lists it in `sources` with `kind: "user_file"`, its licence and attribution, `ATTRIBUTION.md` gets its section, and every tree drawn inside it has its id (`user.species_areas.<name>`) in `licence_refs`. Lock sources are unchanged.)

(Amendment, 0.52.0, approved in Decisions batch 2, P2-27 (the owner on #23, 2026-12-21 21:59 UTC: "Approved - go ahead and merge"): when the user accepts a restricted licence (non-commercial, share-alike other than ODbL, or no-derivatives; ADR 0105), `attribution.json` and `manifest.json` gain `output_licence: {restricted, licences, reasons, sources, notice}` and `ATTRIBUTION.md` an "Output licence" section first. Products with no restricted source are unchanged.)

(Amendment, approved in Decisions batch 2, P2-23 (the owner on hub #24, 2026-12-22 03:55 UTC: "option A with the addition of the model source. Please go ahead."): `height_source` gains `model`, for heights measured on a modelled source (ADR 0097: no LiDAR; terrain and canopy from global rasters) where they would otherwise say `lidar_roofer`, `lidar_percentile` or `dsm`. The metadata schema goes from 1.2.0 to 1.4.0, and the seasonal variant from 1.3.0 to 1.5.0 (1.4.0 plus `phenology`). Products from observed sources have the same values; see ADR 0108. Merged in 0.56.0 with the owner's approval (hub #41, 2026-12-22 15:44 UTC: "Merge #75: yes, approved").)

(As built: publish writes `qa/qa-report.{json,md}`, `qa/validator-report.json`, `qa/stages.json` and `qa/stages/<stage>_qa.json`, but no `qa/screenshots/`. Screenshots come from the Playwright viewer suite (§5.9) and are kept outside the product.)

Companion columns:
- Every property-table column.
- `geometry`: 2D footprint/polygon/line/point in EPSG:2193.
- `tile_ids` (list), `ground_elev_m`, `roof_elev_max_m`, `vertical_datum` (`EPSG:7839`).
- `source_release`, `source_properties` (a JSON string of the original record), `licence_refs`.
- `reconstruction_params`, `algorithm_version`.
- `style_seed`, `style_choices` (JSON).
- `confidence_*`.
- `fallback_reason`.

(Amendment, 0.31.0, approved in Decisions batch 2, P2-19 (the owner on #23, 2026-12-20 21:32 UTC, option A): in a seasonal product, the vegetation layer's `tileset.json` gains `extras.phenology` (the site's dates and regime, the climate citation, the code layout and the genus colour profiles), and `vegetation_qa.json` a `phenology` block. Other products are unchanged.)

### 5.7 Source registry, lock and secrets

- **Config files:** `config/sources/defaults.yml` (descriptors from §3), `config/sources/profiles/nz-poc.yml`, `config/sources/schema.json`, `config/sources/user.example.yml`. `user.yml` and `.env` are git-ignored.
- **Adapter types:**
  - `http_bulk_tiles` (OpenTopography S3 plus tile index);
  - `stac_static` (LINZ; static catalogue, no STAC API);
  - `overture` (DuckDB against a pinned release, discovered via the Overture STAC catalogue);
  - `lds_wfs` (optional; key);
  - `local_file` (any type, offline override).
- **Lock (`source_lock.json`, JSON Schema in `config/sources/lock.schema.json`):** for each source, record:
  - `source_id`, adapter, concrete version (OT collection id; STAC collection id and item ids; Overture release and schema version);
  - asset URLs **with credentials stripped**, sha256 of every downloaded or derived file, STAC `file:checksum` where present;
  - retrieval time, CRS/vertical CRS, licence, attribution text, and query parameters.

  `build --lock <file>` uses the lock only and never re-resolves "latest". If a locked file is missing from cache and the remote is gone (Overture expiry), fail with a clear message.
- **Secrets:**
  - Read from environment variables only. Inject them into requests at call time.
  - A `redact()` filter on all logging and exceptions.
  - A test asserts that a sentinel key never appears in logs, manifests, the lock, cache paths or GLBs.
- **HTTP behaviour:** httpx with retries (tenacity, exponential backoff, at most 5 attempts), concurrency ≤ 4 per host, resumable downloads (Range) and sha256 verification. For GDAL `/vsicurl/` reads of LINZ COGs, set `AWS_NO_SIGN_REQUEST=YES`, `GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR` and `GDAL_HTTP_MAX_RETRY=5`.
- **Raw cache:** `data/sources/<provider>/<source_id>/<version>/...` (immutable). Derived clips go in `data/derived/<aoi_id>/...`. The data root is configurable (`THREEDGEO_DATA_DIR`, default `~/3dgeo-data`), outside the repo. (As built: the raw cache is `$THREEDGEO_DATA_DIR/sources/<provider>/<source_id>/<version>/...`; there is no `derived/` directory. Each stage writes its outputs to `$THREEDGEO_DATA_DIR/work/<aoi_id>/<stage>/<fp16>/` (§5.8, ADR 0014), and the resolved lock goes to `$THREEDGEO_DATA_DIR/work/<aoi_id>/resolve/source_lock.json`.)

### 5.8 Stage runner, fingerprints and budgets

- **Stages, in order:**
  1. `resolve`
  2. `acquire`
  3. `prepare` (clip and reproject rasters; build the ortho mosaic; reclassify LiDAR; HAG)
  4. `features` (canonical GeoParquet per class)
  5. `terrain`
  6. `buildings`
  7. `transport`
  8. `water`
  9. `vegetation`
  10. `style` (applied inside the mesh stages via a shared resolver; listed for fingerprinting)
  11. `tiles` (tileset JSON and the root)
  12. `companion`
  13. `qa`
  14. `publish`
- **Stage output:** each stage writes to `work/<aoi_id>/<stage>/<fp16>/`, with `_stage.json` holding inputs, fingerprints, timings, peak RSS and outputs.
- **Fingerprint:** `fp` = sha256 of the canonical JSON (sorted keys) of:
  - the upstream stage fingerprints;
  - the relevant lock entries;
  - the stage config section;
  - the stage `ALGORITHM_VERSION` constant;
  - the style profile hash (only for stages that consume style);
  - the tiling grid hash.
  - (As built, ADR 0051: the tiles stage also fingerprints the software version, which it records as the manifest's `generator`.)
- **Cache behaviour:** a stage is skipped if `_stage.json` exists and its fingerprint matches. Stages write to `.tmp-<uuid>` and rename on success. This makes the pipeline restartable and idempotent.
- **Style changes:** changing the style invalidates only the style-consuming mesh stages and later stages, not acquire/prepare/features (FR-20).
- **Budgets for the full AOI on the recommended machine.** Measure them, report them in QA, and treat exceeding one by more than 2× as a blocker to investigate.

  | Budget | Limit |
  |---|---|
  | Wall time | ≤ 2 h |
  | Peak RSS | ≤ 16 GB |
  | Working disk | ≤ 30 GB |
  | Product size | ≤ 1.5 GB |
  | Single GLB | ≤ 8 MB, except terrain L3 with texture ≤ 12 MB |

- **Opt-in detail (ADR 0120):** options that a style turns on (street-level detail, detailed vegetation, building styles) share one allowance. With every option on, a product may be up to 25% larger, and its mean frame time at the fixed views up to 25% longer, than the same product with none. A product with no option on is unchanged, and the limits in the table still apply.

### 5.9 Viewer and automated visual checks

- **Viewer page:** `viewer/index.html`, a static page loading CesiumJS 1.148.x from jsDelivr (pinned version; vendoring is optional):
  - No ion token: `baseLayer` = bundled NaturalEarthII TMS, `terrain` = none, `globe.depthTestAgainstTerrain = false`.
  - Loads `?tileset=<url>`.
  - Shows an attribution panel from `attribution.json`.
  - Click-to-pick panel showing every property via `getPropertyIds()`.
  - A layer toggle per external tileset.
- **Test hook:** with `?test=1` the page exposes `window.__test = {ready, errors[], tilesLoaded, pick(lon,lat,h) → properties}`.
- **Server:** `3dgeo-tiles serve <product_dir> --port 8080`, a small static server:
  - correct MIME types (`.glb` → `model/gltf-binary`, `.json` → `application/json`);
  - `Access-Control-Allow-Origin: *`;
  - Range support **[verify]**: implement simple single-range 206 handling if the framework lacks it.
- **Playwright test:** `tests/viewer/test_viewer.py` (pytest-playwright, Chromium with `--use-angle=swiftshader --enable-unsafe-swiftshader`):
  - Load the product.
  - Wait for `allTilesLoaded` (timeout 300 s).
  - Assert no console errors.
  - For **5 sampled buildings and 3 roads** taken from the companion layer, project their centroid at roof/road height to window coordinates, then `scene.pick` and assert `feature_id` matches.
  - Capture screenshots from `viewer/viewpoints.json`: overview, oblique town centre, street level, river edge.
- **Agent review:** the agent **must open and inspect the screenshots** (the Read tool renders PNGs) at each milestone exit, and describe visible defects in `docs/STATUS.md`: floating or sunken buildings, cracks, z-fighting, misaligned texture, wrong hemisphere.

### 5.10 Style profile v1 (data only)

- **Files:** `styles/schema.json` (JSON Schema 2020-12) and `styles/default.json` (generic, scope `global`, `provisional: false`, no regional claims).
- **Keys:**
  - `building.facade_palette`: weighted hex colours by `class` group (residential, commercial, industrial, other).
  - `building.roof_fallback_palette`: used when ortho sampling fails.
  - `building.roof_roughness`.
  - `road.surface_by_class`: colour and roughness per Overture class/subtype, plus a default.
  - `road.width_by_class`: metres. Defaults: motorway 14, trunk/primary 12, secondary 10, tertiary 8, residential 7, living_street 6, unclassified 6, service 4, cycleway 2, footway/path/pedestrian 1.8, steps 1.5, track 3.
  - `tree.archetype_weights` by height band.
  - `tree.crown_palette`, `tree.trunk_colour`.
  - `water.colour`, `water.alpha`.
- **Validation:** weights normalised (sum 1 ± 1e-6) and not all zero; hex valid; ranges in [0,1]; a fallback present.
- **Deterministic choice:** `seed = int(sha256(f"{feature_id}|{profile_id}@{profile_version}|{global_seed}")[:16], 16)`, then `numpy.random.Generator(PCG64(seed))`.
- **Measured-first rule:** a roof colour sampled from the orthophoto is *observed*. Facade colour from the palette is *synthetic* (`synthetic_appearance=1`). Record each choice in `style_choices`.
- **Applicability:** a profile whose scope excludes the AOI logs a warning but never blocks.

---

## 6. Algorithms (POC)

### 6.1 Resolve and acquire

1. Validate `aoi.geojson`: a single Polygon, CRS84, valid geometry. Compute `aoi_id` from the config (`kaiapoi-poc`) and record the AOI sha256 in the lock.
2. **OpenTopography:** download and cache the tile index zip. Intersect it with the AOI plus 50 m halo, reading the index with GeoPandas/pyogrio. Cross-check against the expected 20 names. Download the tiles and verify each one's size with a HEAD request first.
3. **LINZ STAC:** read `collection.json`. Reject collections whose `capture-area.geojson` covers less than 99% of the AOI. Iterate the item links, keep items whose bbox or geometry intersects the AOI plus halo, and record the item ids and asset `file:checksum`.
4. **Overture:**
   - Discover the newest release from `https://stac.overturemaps.org/catalog.json`, unless the profile pins one.
   - With DuckDB (`httpfs`, `spatial`), query `buildings/building`, `transportation/segment`, `base/water`, `base/land_use` and `base/land` using `bbox.xmin/xmax/ymin/ymax` predicates over the AOI plus halo.
   - Write GeoParquet to the raw cache, sha256 it, and record the release and schema version.
5. Write `source_lock.json`, and a coverage report `work/<aoi>/resolve/coverage.md` giving the percentage of AOI area each source covers.

### 6.2 Prepare

1. **DEM/DSM:** run `gdal.Warp` from `/vsicurl/` sources onto a 1 m grid **aligned to integer NZTM metres**, over the AOI plus 50 m halo plus a 256 m pad. Write LZW float32 COGs and tag the vertical CRS as EPSG:7839. Build a nodata mask, and fail if nodata covers more than 0.5% of the AOI.
2. **Ortho mosaic:** run `gdal.Warp` to **0.16 m** (configurable; this matches the 4× overview of the 0.04 m source, so only overview bytes are fetched). Use RGB only, JPEG-compressed COG, cubic resampling.
3. **LiDAR, per tile, as a PDAL pipeline:**
   1. `readers.las`
   2. `filters.crop` (AOI plus halo)
   3. `filters.hag_dem` (prepared DEM)
   4. `filters.overlay` with the footprints buffered by +0.5 m, assigning Classification = 6 where `Classification ∈ {1, 6} && HeightAboveGround > 2.0` **[verify the `where` option syntax]**
   5. `writers.las` (LAZ, keeping extra dims as needed)

   Record class histograms before and after. **M2 must report the AOI class histogram.** If vegetation classes 3–5 are absent, vegetation uses the fallback rule in §6.8.

### 6.3 Canonical features (`features` stage)

- Reproject to EPSG:2193. Repair geometry with `shapely.make_valid` and keep polygon parts. Drop features smaller than 4 m² (buildings) and record the drops.
- Normalise into typed GeoParquet per class (`buildings.parquet`, `transport.parquet`, `water.parquet`) with the §5.6 columns. Keep the original record as `source_properties`.
- **Overture schema fields must be read from the pinned release.** Write an adapter test against the cached fixture. If a field has been renamed by the breaking release, adapt the mapping and record it in an ADR.

### 6.4 Terrain

For each terrain cell at each level:
1. Bilinearly sample the prepared DEM at the 257×257 node grid `x0 + i·s/256`. Neighbouring cells share identical edge nodes.
2. Run pymartini `create_tile` / `get_mesh(max_error)`. Measure the true maximum deviation against the 1 m DEM over the cell, and store it as the tile's `geometricError`.
3. **Exact AOI clip:** keep triangles fully inside the AOI. Clip boundary triangles with shapely and re-triangulate the pieces with earcut, interpolating Z on the triangle plane. Acceptance: the mesh's 2D area equals the AOI ∩ cell area within 0.5%.
4. Add **skirts** along cell edges (not along the AOI boundary), extending down by `max(1 m, 2 × max_error)`.
5. UVs come from NZTM x/y relative to the cell extent. Texture (amended for dev issue 31, ADR 0033): a procedural ground texture per cell, classified from OSM land use and land cover and coloured from the ortho mosaic as evidence, with buildings, roads, water, everything above the ground, layover bands and shadows masked and the rest blurred. `terrain.texture: ortho` restores the ortho crop. Size by level: L3 2048 px, others 1024 px. Mask outside the AOI to a neutral colour.
6. Use one feature per tile (`terrain:<tile id>`).
7. **QA:** RMSE and P95 of the L3 meshes against LiDAR class-2 points (an independent check). Thresholds: RMSE ≤ 0.15 m, P95 ≤ 0.35 m.

### 6.5 Buildings — LOD1 baseline

For each footprint:
- Ground = P10 of DEM cells within the footprint buffered by 1 m, minus 0.1 m.
- Roof height = P70 of class-6 points inside the footprint (roofer's LoD1.2 convention). If there are fewer than 10 points, use DSM P70. Otherwise use Overture `height` or `num_floors` × 3 m. Otherwise use the default 6 m with confidence 0.2.
- Extrude with mapbox-earcut for the caps and generated walls.
- Record `height_source` and confidence.

### 6.6 Buildings — LOD2 with roofer

1. **Spike at the start of M6:**
   - Install roofer as a **pinned release binary**: download it, verify its sha256, and put it in `tools/bin/` via `scripts/install_roofer.sh`. The fallback is Docker image `3dgi/roofer:<tag>` **[verify the image name and tags]**.
   - Run `roofer --help` and record the exact options for LoD selection, ground/building class, footprint ID attribute and threading. In the plan: `roofer --lod12 --lod22 pc.laz fp.gpkg out/` **[verify]**.
   - Run it on 50 buildings from the fixture and record the time per building.
2. **Inputs:**
   - The reclassified LAZ tiles (ground 2, building 6).
   - A footprints GeoPackage in EPSG:2193 carrying `feature_id`.
   - All CRSs identical, because roofer does not reproject.
   - Process in batches by L2 cell, so failures stay local and progress is visible.
3. **Output:** CityJSONSeq (LoD1.2, LoD1.3, LoD2.2). Use `cjseq collect` only for debugging.
4. **Converter (`three_dgeo_tiles.buildings.cityjson`):**
   1. Parse the header `transform` (scale/translate) and each feature's integer vertices.
   2. For each surface (a polygon with holes), compute the plane normal (Newell), project to 2D, triangulate with earcut and map back.
   3. Keep the semantic surface type, which drives colour: RoofSurface = ortho roof colour, WallSurface = style facade colour, GroundSurface dropped.
   4. Snap the ground ring to the DEM-based ground so there are no gaps.
   5. Map roofer attributes (success flags, roof type, heights) into the companion layer **[verify the attribute names from real output]**.
5. **Fallback chain per building:** roofer LoD2.2 valid; else roofer LoD1.2; else our LOD1 baseline (§6.5). Record `reconstruction_method` and `fallback_reason`.
6. **Roof colour:** median RGB of ortho pixels inside the footprint shrunk by 1 m, excluding pixels with luminance below 0.12 (shadow). If fewer than 30 valid pixels remain, use the style fallback.
7. **Expected outcomes, as QA thresholds for the POC:**
   - ≥ 80% of buildings over 30 m² get roofer LoD2.2. Reaching 70–80% raises a warning; below 70% is a blocker to investigate.
   - The median absolute difference between the LoD2.2 roof surface and DSM samples inside the footprint is ≤ 0.5 m.
   - The density is about 5.6 pts/m², so these thresholds may need adjusting: record the evidence, do not silently relax them.

### 6.7 Transport and water

- **Roads:**
  1. Clip the segments to the AOI plus halo.
  2. Buffer each segment by `width_by_class/2` with flat caps.
  3. Make the pieces non-overlapping deterministically: process in order of (class priority desc, feature_id) and subtract the union of already-placed polygons.
  4. Densify with `shapely.segmentize(2 m)`.
  5. Triangulate with `shapely.constrained_delaunay_triangles` (Shapely ≥ 2.1), adding interior Steiner points on a 3 m grid. Re-index the vertices.
  6. Drape: Z = bilinear DEM + 0.15 m.
  7. Skip segments with a non-zero level (bridges and tunnels: log them and defer to backlog). Clip to the AOI and split on L2 cells.
- **Water:**
  - Overture water polygons clipped to the AOI.
  - Level = median Z of LiDAR class-9 points inside the polygon. If there are fewer than 20, use the DEM P5 inside the polygon. Flag confidence.
  - Mesh as a flat surface at level + 0.05 m. Colour from the style, with alpha blending (`alphaMode: BLEND`).
  - If Overture lacks the river, record the gap. The optional fallback is a polygon from class-9 points (concave hull) in M10.

### 6.8 Vegetation

1. Vegetation points:
   - classes 3–5 if present in the AOI;
   - else the fallback: class 1, outside footprints buffered by 1.5 m, HAG > 2 m. Optionally also require the multi-return ratio over 0.3 per 1 m cell.
2. Build a CHM at 0.5 m (max HAG per cell) and apply a Gaussian (σ = 1 cell).
3. Find tree tops with `skimage.feature.peak_local_max` using a height-dependent window (radius = 1.5 m + 0.1 × h), with h ≥ 3 m. Delineate crowns with `skimage.segmentation.watershed`, masked where CHM > 2 m.
4. Crowns ≥ 4 m² become trees (height, crown radius, trunk = peak position). Remaining vegetation pixel regions ≥ 10 m² become canopy patches: a 2D hull extruded to the P90 height and rounded. (As built: the patch outline is the exact raster outline, the union of the region's CHM cells, simplified by 0.25 m when meshed, not a hull; with `canopy_relief` the top follows ground plus the smoothed CHM, ADR 0047.)
5. Archetypes are generated in code: 3 types (round broadleaf, conifer, columnar) × 2 detail levels, low-poly. (As built: 4 types; `mangrove` (ADR 0047) is not drawn from the height-band weights but overrides them for trees whose trunk is in a mangrove land polygon.) They are merged per L3 tile, carry vertex colours from the style, and get a per-instance `_FEATURE_ID_0`. GPU instancing (`EXT_mesh_gpu_instancing`) is an M10 optimisation, because instanced picking has known CesiumJS issues.
6. **QA:** the number of trees, the patch area, and visual review on screenshots. There is no ground-truth threshold in the POC.

---

## 7. Milestones

Every milestone ends with:
- All tests green in CI.
- `docs/STATUS.md` updated: what was done, numbers, screenshots reviewed, open issues.
- A merged pull request (§8.2).
- A tag `m<N>-done`.

### M0 — Machine bootstrap (human-assisted)

See §4.2 for the machine and §4.3 for the steps. The repository already exists with an initial commit made from the planning laptop. **Exit:** the M0 checks pass and the agent can push a branch from the build machine.

### M1 — Repository scaffold, environment, CI

Tasks:
- Lay out the repository as in §9.
- Add `LICENSE` (AGPL-3.0-or-later full text), `README.md`, a `CLAUDE.md` copying §8 rules, `.gitignore` (data/, build/, work/, .env, config/sources/user.yml, .pixi/, node_modules/) and `.env.example` (key names only).
- Create `pixi.toml` with:
  - **conda-forge dependencies:** python 3.12, gdal ≥ 3.10, pdal 2.10.x, python-pdal, pyproj, proj, rasterio, geopandas, pyogrio, shapely ≥ 2.1, pyarrow, duckdb, numpy, scipy, scikit-image, pymartini, pydelatin, mapbox_earcut, trimesh, fast-simplification, pygltflib, pydantic ≥ 2, typer, jsonschema, httpx, tenacity, pyyaml, pillow, structlog, psutil, pytest, pytest-xdist, ruff, mypy, nodejs 22;
  - **pypi-dependencies:** manifold3d (optional), pytest-playwright, cjio (debug only).
- Pin everything with `pixi.lock`. **Never add the `triangle` package.**
- Create `tools/node/package.json` with exact versions: `3d-tiles-validator@0.6.1`, `@gltf-transform/cli@4.5.1`. Add pixi tasks `validate-tiles` and `node-install`.
- Add pixi tasks `lint`, `test`, `test-integration`, `test-network`, `test-viewer`, `build-poc`.
- Add `crs.py` with the geoid guard (§5.1) and tests:
  - an anchor h − H in [11.9, 12.5];
  - an ENU round trip under 1 mm;
  - an axis-swap and winding test on a box.
- CLI skeleton (Typer):
  - `3dgeo-tiles sources check|resolve`
  - `3dgeo-tiles acquire`
  - `3dgeo-tiles build`
  - `3dgeo-tiles validate`
  - `3dgeo-tiles serve`
  - `3dgeo-tiles qa`
  - `3dgeo-tiles doctor`, which checks the environment: GDAL drivers (LERC, WebP, Parquet), the PDAL version, the geoid grid, Node, roofer, Docker.
- GitHub Actions: `prefix-dev/setup-pixi`, lint and unit tests on ubuntu-latest, plus a cached PROJ grid. Add Dependabot (or Renovate) for Actions only.
- ADRs 0001–0010: record D1–D20 briefly, with links back to this plan.

**Exit:** `pixi run doctor` is all green on the machine; CI is green; the geoid guard test passes.

### M2 — Walking skeleton: valid tiles in Cesium (parallelisable with M3)

Goal: prove the hardest integration path first, using synthetic geometry at the real AOI location.

Tasks:
1. Build the `gltf` writer module (§5.4) from the spike. Unit-test a GLB with every column type, padding and alignment, and validate it with the Node validator.
2. Build the `tileset` writer (§5.2–5.3): quadtree, boxes, external layer tilesets, the root tileset.
3. Build the synthetic product: 20 boxes placed at real NZTM positions inside the AOI, at H = 5 m NZVD2016, with properties.
4. Add `serve`, the viewer and the Playwright test (§5.9), including pick-by-projection.
5. Add a mini-README on running the viewer through an SSH tunnel: `ssh -L 8080:localhost:8080`.

**Exit:**
- The validator reports 0 errors.
- The Playwright test passes: tiles load and picks return the right `feature_id`.
- The screenshot shows boxes in Kaiapoi on the globe, upright, at plausible height.
- The agent has inspected the screenshot.

### M3 — Source registry, acquisition, lock, fixtures (Stage 0 of the design)

Tasks:
- Write the config schemas and files (§5.7) and the adapters `http_bulk_tiles`, `stac_static`, `overture` and `local_file` (§6.1).
- Add credential injection and redaction with sentinel tests.
- `acquire` for the full AOI. Write `coverage.md`.
- **Evidence report `docs/evidence/kaiapoi-sources.md`:**
  - the actual tile/item lists, sizes and checksums;
  - the LiDAR class histogram and point density for the AOI;
  - the Overture release, schema version, feature counts and attribute completeness (height, floors, names, classes, width);
  - water coverage;
  - imagery capture dates;
  - a footprint–LiDAR alignment check: the share of class-1 points with HAG > 2 m inside versus outside buffered footprints, and a visual overlay PNG.
- **Fixture:** cut `tests/fixtures/kaiapoi_small/`, a real data clip about 200 × 200 m around a mixed residential block containing trees, a road junction and, ideally, a river edge:
  - LAZ (≤ 2 MB);
  - DEM/DSM clips;
  - ortho at 0.16 m;
  - Overture extracts;
  - `ATTRIBUTION.md`, holding the CC BY 4.0 and ODbL notices from §3. Both licences allow this redistribution with attribution.

  Also add tiny synthetic fixtures for unit tests.
- Mocked-HTTP tests (respx) covering coverage gaps, missing credentials, retries and checksum mismatch.
- An offline test: `local_file` overrides plus a blocked network give a successful `resolve` and `acquire`.

**Exit:**
- `3dgeo-tiles acquire --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml` succeeds from clean.
- A rerun with `--lock` downloads nothing.
- The evidence report is complete.
- No secrets appear in the repo, logs or lock.

### M4 — Prepare + canonical features

Tasks:
- Implement the §6.2 and §6.3 stages and the stage runner/fingerprints (§5.8).
- Tests:
  - DEM grid alignment and the vertical tag;
  - the nodata check;
  - the mosaic reads overviews only (log the bytes read);
  - the reclassification histogram;
  - Overture field mapping against the fixture;
  - geometry repair;
  - feature IDs are stable across two runs.
- Restart test: kill during `prepare`, rerun, and check that only the incomplete stage reruns.

**Exit:** the full-AOI `prepare` and `features` stages complete within budget; canonical GeoParquet passes schema tests; the class histogram after reclassification is recorded.

### M5 — Terrain

Tasks:
- Implement §6.4 in full: all four levels, textured, skirts, exact clip, measured geometricError, QA residuals.
- Add the terrain layer to the product.

**Exit:**
- The validator reports 0 errors.
- Terrain RMSE thresholds are met against LiDAR ground points.
- In screenshots, the ortho aligns with the terrain: roads in the texture line up with Overture centrelines, checked by an overlay test sampling 20 road points.
- No visible cracks at oblique views.
- The ellipsoidal height of the terrain at the anchor is about 12 m plus the DEM value.

### M6 — Buildings LOD1 + LOD2 (roofer)

Tasks:
- Run the roofer spike (§6.6 step 1) and record an ADR with the pinned version, checksum and verified CLI.
- Implement the LOD1 baseline (§6.5), the roofer batch runner, the CityJSON converter, the fallback chain and roof colour sampling.
- Tests:
  - converter unit tests (planar polygon with a hole, non-convex roof, semantic mapping);
  - a fixture integration test with roofer in CI. Docker is available on GitHub runners; if the binary download is not CI-friendly, use the Docker fallback.
- Building layer: L1 LoD1.2 blocks and L3 LoD2.2, REPLACE refinement.

**Exit:**
- The §6.6 QA thresholds are met, or a documented blocker exists.
- Buildings sit on the terrain, with no gaps over 0.3 m at the base in screenshots and a QA metric for base gap.
- Picking a building returns `height_source=lidar_roofer` and `lod=LoD2.2` for most buildings.
- The validator reports 0 errors.

### M7 — Transport and water

Tasks:
- Implement §6.7 with tests:
  - the non-overlap invariant (the union area equals the sum of the areas within 0.1%);
  - drape offset;
  - IDs repeated across tile splits;
  - water level fallback.

**Exit:**
- Roads are visible and pickable, with names where Overture has them.
- There is no z-fighting against L3 terrain at street-level viewpoints.
- Water is present where Overture provides it, and gaps are recorded.

### M8 — Vegetation

Tasks:
- Implement §6.8: the CHM, tree detection, canopy patches, archetypes and merged meshes.
- Tests: synthetic CHM with known peaks, so detection recall is at least 0.9 on the synthetic data; deterministic IDs.

**Exit:** trees render at plausible positions and heights (screenshots reviewed), are pickable, and their count and patch area are reported.

### M9 — Style, companion layer, QA report, POC acceptance

Tasks:
- `styles/schema.json` and `default.json`, with validation and deterministic seeds (§5.10). Wire style choices and provenance through every layer. Changing the style must re-run only the style-consuming stages; test this via fingerprints.
- Companion layer (§5.6) with the field dictionary and optional GPKG. Join test: every `feature_id` in every GLB exists in the companion layer, and vice versa (except terrain).
- QA report (`qa`): every metric in design §16.5/§18.5 plus §6 thresholds, runtime, peak RSS, bytes, tile counts and sizes, fallback counts, missing attributes and validator summary. Write it as JSON and Markdown.
- `ATTRIBUTION.md` generated from the lock, and shown in the viewer.
- Atomic publish plus the `latest.json` pointer. A failed build never replaces the pointer; test this.
- Determinism: two clean builds from the same lock produce identical GLB sha256s for terrain/transport/water/vegetation. Buildings produce identical feature sets and geometry hashes within 1 mm, or a documented roofer non-determinism.
- Tune the geometric errors and SSE from screenshots. Record the final values.

**POC acceptance (exit for M9).** Each item maps to the design's §16.5:
1. `3dgeo-tiles acquire …` and `3dgeo-tiles build --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml --style styles/default.json --output build/` succeed from a clean machine state, and are repeatable from `--lock`.
2. The validator reports 0 errors over the whole product. Every URI resolves and every GLB parses.
3. The Playwright suite passes: load, no console errors, picks on buildings, roads, trees and water return the correct `feature_id`, and screenshots are captured and reviewed.
4. The exact AOI boundary is honoured (terrain area test). The vertical chain is verified: the geoid guard passes, and the terrain and building QA thresholds are met.
5. The companion GeoParquet joins 1:1 with tile metadata, and retains source properties and provenance.
6. Attribution is complete for every source in the lock.
7. Budgets (§5.8) are met, or exceptions are documented.
8. `docs/POC-REPORT.md` summarises the results, with screenshots, numbers, known limitations and recommended next steps. **The human performs the visual sign-off.**

### M10 — Quality and scale improvements (after POC sign-off; prioritise with the human)

Pick items in an agreed order. Each item needs before/after metrics and screenshots.
- **Compression:** glTF Transform `weld` + `draco` plus our realign step (extend realign to meshopt if needed). Validate 0 errors and check CesiumJS performance (load time, frames).
- **Trees:** GPU instancing (`EXT_mesh_gpu_instancing` + `EXT_instance_features`), with a picking test.
- **Roofs:** textures projected from the ortho (per-tile atlas). Note the misalignment risk because the imagery is not true-ortho. *Done in M10.3 (ADR 0022), then replaced by procedural roof textures with the ortho as colour evidence (M10.11, ADR 0031), because of that misalignment on tall buildings.*
- **Facades:** procedural facade detail (window patterns by storey height, labelled synthetic).
- **Data sources:**
  - OSM snapshot provider (dated PBF via pyosmium) for enrichment, with source-aware conflict rules (FR-03).
  - LINZ building outlines as an alternative footprint source, comparing roofer success rates.
- **Larger areas:** per-tile anchors, streaming per L1 cell, incremental rebuild of changed layers (FR-14), parallel stage execution (process pool).
- **Other viewers:** 3DTilesRendererJS and Giro3D compatibility check (FR-09a).
- **Bridges and tunnels:** handling Overture `level`.

### M11 — Standalone service API (Should)

- Add `three_dgeo_tiles.jobs.run_build(request) -> ProductManifest`, which both the API and EDDIE use.
- FastAPI app, implementing the endpoints from design §13.1 except `/features/{id}`, which is optional and reads the companion layer:
  - jobs run in a `ProcessPoolExecutor` with `max_workers=1`;
  - job state is kept on disk;
  - cancellation via a flag file checked between stages.
- **Security:**
  - Bind to 127.0.0.1 by default.
  - Bearer token from `THREEDGEO_API_TOKEN`.
  - AOI area limit (25 km² default), request size limit.
  - No arbitrary file paths in requests: AOI as inline GeoJSON, and profiles and styles by registered ID only.
- Serve products statically with Range support, or document an nginx sidecar.

**Exit:** API tests (httpx TestClient) cover submit, status, cancel and auth failure; the fixture build runs through the API.

### Release 0.1.0 — public-release preparation (between M11 and M12)

Asked for by the human on dev issue 62, while M12 waits for an EDDIE instance:

- A full check of the repository and its history for anything that should not be public. The findings go to the human before any decision on rewriting history.
- `docs/METHODS.md`: every method, its parameters and limitations, and the code that implements it.
- Versioning after FloodA5 (`VERSIONING.md`): semantic versions from 0.1.0, a `VERSION` file, and a version bump with every merged PR.
- Licence provenance for every feature: `licence_refs` lists lock source IDs, and QA checks them.
- Licence: AGPL-3.0-or-later. The repository includes only the small Kaiapoi fixture; other sites' products go to Zenodo later.

**Exit:** PR "Release 0.1.0" merged through the merge gate, tag `v0.1.0`, and a GitHub release.

### M12 — EDDIE v5 plugin

Specified against the verified contract (C10–C12). **Re-verify the contract at the start**, because the branch may have moved since `a684546`.

- **Package:** `packages/eddie-plugin/`, distribution `eddie-3dgeo-tiles`, module `eddie_3dgeo_tiles`.
  - Entry point: `[project.entry-points."eddie.plugins"] three_dgeo_tiles = "eddie_3dgeo_tiles"`. The *value* must be the top-level module, not `module:attr`.
  - WPS namespace = `3dgeo_tiles` (the module name minus `eddie_`).
- **Contributions:**
  - `tasks.py`: `from eddie.tasks import app, OnFailureStateTask`. Define `@app.task(base=OnFailureStateTask, name="eddie_3dgeo_tiles.build")`. It runs `three_dgeo_tiles.jobs.run_build` **in a subprocess** (`3dgeo-tiles build --request <json>`), because the worker uses `-P threads` and the build is CPU- and memory-heavy. Task arguments are IDs, paths and JSON only.
  - `blueprint.py`: `Blueprint("eddie_3dgeo_tiles", __name__, url_prefix="/3dgeo-tiles")`. Core registers blueprints without a prefix, so the plugin must set one. Routes:
    - `GET /3dgeo-tiles/products/<id>` (manifest);
    - `GET /3dgeo-tiles/products/<id>/<path:path>` (`send_from_directory` with **explicit `mimetype`** for `.glb`/`.json`/`.parquet`, conditional and Range responses);
    - `GET /3dgeo-tiles/jobs/<task_id>`.
  - `processes.py`: a PyWPS `Process` with identifier `build`, which core rewrites to `3dgeo_tiles.build`. Input: AOI (ComplexInput GeoJSON) and a style ID. Output: a job ID plus the tileset URL **by reference** to the blueprint route, because nothing serves PyWPS `/outputs`. Do not set `supports_spatial_containment` until cache semantics are designed.
  - `catalog.py`: `catalog() -> list[dict]` returning a Terria group with one `{"type": "3d-tiles", "url": f"{EDDIE_PUBLIC_URL}/api/3dgeo-tiles/products/<id>/tileset.json"}` item per published product. **Cache the result.** It is called on every `/terria-catalog.json` request, and an exception breaks the whole catalog.
  - `config.py`: `class EnvVariable(eddie.config.EnvVariable)` adding `THREEDGEO_DATA_DIR` (default `/stored_data/3dgeo-tiles`). This replaces the non-existent `Config` contribution.
- **Do not** add Redis, PostGIS, a second `/wps`, Celery `app.conf` mutations, or `worker_ready` side effects.
- **Environment:**
  - Importing `eddie.*` needs `DATA_DIR_GEOSERVER` set; tests must set it.
  - Do not hard-code the broker URL (branch 425 adds a password).
  - The core's GDAL/PDAL stack must be installable in EDDIE's environment. Check EDDIE's packed environment and Dockerfile, and if they conflict, run the core as a separate pixi environment invoked by the subprocess. Decide this in an ADR.
- **Tests:**
  1. EDDIE pinned at the verified commit (pip install from git), with `DATA_DIR_GEOSERVER` set. Discovery finds the plugin, `3dgeo_tiles.build` is registered, routes exist under the prefix, and the task is registered.
  2. A co-hosting test with a second mock plugin: no route, task or WPS conflicts.
  3. A Celery eager-mode run of the fixture build.
  4. A compose overlay (`docker/compose.eddie.yml`) that installs the plugin into the backend and worker images. Run the fixture build, fetch the tileset via `/api/3dgeo-tiles/...`, restart the worker, and confirm the product persists.

  Do not base anything on `eddie_template`'s Docker files, which are broken. Use `eddie_antarctica` as the working reference.

**Exit:** the integration acceptance in design §15.4, against the real contract.

### M13 — Backlog (not scheduled)

- Calibrated Canterbury style profile: a human-led sampling protocol per design §10.3.
- LLM style drafting (design §10.4).
- Quantized-mesh terrain export.
- Implicit tiling.
- `3DTILES_multiple_contents`.
- KTX2 textures.
- Further regions (UTM processing CRS, other providers).
- Object storage publishing.
- Progressive delivery.
- *For consideration* (the human, dev PR 54): procedural generation of building details the sources cannot give (balconies, window recesses, roof fittings), guided by what official 3D models show.
- Opt-in (the human, dev PR 48): procedural window textures on untextured official 3D walls (swissBUILDINGS3D), off by default so released datasets do not change. Low priority.
- A coastal NZ site using LINZ coastal bathymetric LiDAR (the human, issue 1), to test depth attributes for rendering: a water layer carrying depth (water surface minus seabed DEM) per feature or per vertex. Source facts from a spike (2026-12-15):
  - The public bucket `nz-coastal` (`s3://nz-coastal`, region `ap-southeast-2`, no key) holds about 30 surveys from 2024–2026, plus a national coastal `dem_1m` and `dsm_1m`. Each survey has `dem_1m`, `dem_2m`, `dem_10m` and `dsm_1m` as COGs with STAC items, EPSG 2193, CC BY 4.0, licensor LINZ. Northland surveys: Bay of Islands/Tokerau (2025–2026), Doubtless Bay and Mangōnui Harbour (2025), Whangārei to Bream Bay (2025).
  - The DEM includes the seabed: Bay of Islands `dem_10m` tile AV29 ranges from −27.8 m to 33.5 m (mean −5.24 m, 8.0% of the tile valid).
  - [verify] The vertical datum: the GeoTIFFs and STAC metadata carry only the horizontal CRS (EPSG 2193), so it must come from LINZ's published layer documentation (presumably NZVD2016, as for the other LINZ elevation data).
  - [verify] How far offshore the seabed coverage reaches, and whether the point clouds are published with bathymetric classes.

### M14 — International fallback pipeline (after M12)

Asked for by the human on dev issue 62: a pipeline for regions without national LiDAR, elevation models or official buildings, using only global open data.

- **Buildings, transport, water and land use:** OpenStreetMap and Overture. Heights come from tags (`height`, `building:levels`) or, failing those, a documented regional default, with `height_source` and the confidence saying so.
- **Terrain:** a global open DEM (for example Copernicus GLO-30). Whether it can be redistributed must be checked before it is relied on ([verify]).
- **Imagery and background styles:** Sentinel-2 and Landsat surface reflectance for colour evidence. Open land cover (for example ESA WorldCover; licence [verify]) drives the ground materials and the vegetation in place of LiDAR.
- **Vegetation without LiDAR:** canopy from land cover plus a global canopy-height product where one is openly licensed ([verify]); otherwise procedural trees in the land-cover polygons, flagged as `synthetic_appearance`.
- **Output:** the same output contract and QA. Fallback provenance is recorded per feature, and the QA report states clearly what was inferred rather than observed.
- **Exit:** to be agreed with the human when the milestone starts (a site outside NZ, CH and LU, QA pass, and a comparison against a LiDAR site built both ways).

### Mapping to the design's stages

| Design stage | This plan |
|---|---|
| Design Stage 0 | M1–M3 |
| Design Stage 1 | M4–M9 |
| Design Stage 2 | M9, plus the OSM work in M10 |
| Design Stage 3 | M10 |
| Design Stage 4 | M12 |
| Design Stage 5 | M11, M13 |

---

## 8. Agent operating rules (copy into the repository's `CLAUDE.md` in M1)

### 8.1 Engineering

- Write tests alongside the code. Unit tests use synthetic data; integration tests use `tests/fixtures/kaiapoi_small`. Network tests are marked `@pytest.mark.network`, are opt-in, and are never run in CI.
- Every stage is a pure function of its inputs plus config, implemented in `three_dgeo_tiles/<stage>/`. No module imports EDDIE, Flask, Celery or FastAPI except `api/` and the plugin package.
- Python style:
  - ruff (lint + format);
  - type hints on public functions;
  - pydantic v2 models for config, the lock, requests and manifests;
  - structured logging via structlog, with redaction on;
  - no `print`.
- Determinism: sort before writing, no wall-clock values inside content files, and seeds from §5.10.
- **Secrets:** never `cat`, `grep`, print, log or copy the contents of `.env` or any key file. Code and checks may test only whether a variable is set. Never write keys into commits, issues, PR text, `docs/STATUS.md` or chat.
- Never commit data, build outputs, keys or large binaries. The fixtures directory has a size budget (≤ 15 MB total), enforced by a test.
- Pin tool versions (pixi.lock, package-lock.json, the roofer checksum). Upgrades go in their own PR with a validator and determinism re-run.

### 8.2 Git and GitHub workflow

> **Replaced on 3 January 2027** by "Publishing to GitHub" and "Git and GitHub" in `CLAUDE.md`. Agents no longer push, open pull requests or merge unless the owner asks. The text below is kept as a record.

- One branch per milestone (`m05-terrain`). Make small commits with clear messages, and open a PR when the milestone's exit criteria are met. The PR description lists the exit criteria with evidence (numbers, screenshot paths) and the attribution lines required by the session.
- **Merge policy (confirmed by the human 2026-12-08):** the agent may create branches and merge its own PRs once CI is green and every exit criterion is evidenced.
- **Human review checkpoints.** At each one, the agent stops starting new milestones, opens a GitHub issue labelled `review-checkpoint` with a summary, screenshots and numbers, and waits for approval:
  - **R1** after M0+M1 (initial setup);
  - **R2** after M2 (walking skeleton in Cesium; also confirm the viewpoints);
  - **R3** after M6 (LOD2 buildings);
  - **R4** after M9 (POC sign-off by the human);
  - **R5** after M12 (EDDIE plugin).

  While waiting, only documentation or test hardening within the finished milestone is allowed.
- After M9, PRs touching the core output contract (§5.4–5.6) wait for human approval.
- Never force-push `main`, rewrite published history, or delete branches other than merged feature branches.

### 8.3 Verification discipline

- Before relying on any external tool behaviour, run a minimal spike and record the result.
- At every milestone exit:
  1. Run the full test suite.
  2. Run the validator on the product.
  3. Run the Playwright suite.
  4. **Open the screenshots and describe what you see.**
  5. Update `docs/STATUS.md` with measured numbers.

  Report failures honestly; do not relax thresholds without an ADR giving the evidence.

### 8.4 Stop and ask the human when

- An action needs Windows admin rights, a reboot, new credentials or paid services.
- A source in §3 is unavailable, has changed licence, or no longer covers the AOI.
- A licence question arises: a new dependency that is not AGPL-compatible, or redistribution of data beyond the fixtures.
- A QA threshold cannot be met after reasonable investigation (two documented attempts).
- A milestone needs a change to the output contract (§5.4–5.6) after M9, or to scope (§1).
- Disk use exceeds 80% of the WSL volume, or a single build exceeds 3× its budget.
- Any destructive operation outside `work/`, `build/` or the data cache.

When blocked, write the question in `docs/STATUS.md` under **Blocked**, open a GitHub issue labelled `needs-human`, and continue with any independent work in the current or next milestone.

---

## 9. Repository layout

```text
3dgeo-tiles/
├── CLAUDE.md  README.md  LICENSE  CHANGELOG.md  pixi.toml  pixi.lock  .env.example  .gitignore
├── aoi.geojson                         # exact copy of the supplied AOI
├── docs/
│   ├── STATUS.md  POC-REPORT.md  DESIGN-ORIGINAL.md (the ChatGPT design)  IMPLEMENTATION-PLAN.md (this file)
│   ├── evidence/kaiapoi-sources.md
│   └── decisions/0001-*.md ...
├── config/
│   ├── pipeline.yml                    # halo, budgets, stage params, LOD thresholds
│   ├── tiling/nztm-quadtree.yml
│   └── sources/{defaults.yml, schema.json, lock.schema.json, user.example.yml, profiles/nz-poc.yml}
├── styles/{schema.json, default.json}
├── packages/
│   ├── core/
│   │   ├── pyproject.toml              # 3dgeo-tiles, AGPL-3.0-or-later, CLI entry point
│   │   └── src/three_dgeo_tiles/
│   │       ├── cli.py  config.py  crs.py  aoi.py  runner.py  fingerprint.py  secrets.py  logging.py
│   │       ├── sources/{base.py, http_bulk_tiles.py, stac_static.py, overture.py, lds_wfs.py, local_file.py, lock.py}
│   │       ├── prepare/{rasters.py, ortho.py, lidar.py}
│   │       ├── features/{buildings.py, transport.py, water.py, schema.py}
│   │       ├── terrain/{grid.py, mesh.py, clip.py, skirts.py, texture.py}
│   │       ├── buildings/{lod1.py, roofer.py, cityjson.py, colour.py}
│   │       ├── transport/  water/  vegetation/{chm.py, detect.py, archetypes.py}
│   │       ├── style/{schema.py, resolver.py}
│   │       ├── gltf/{writer.py, metadata.py, realign.py}
│   │       ├── tiles/{grid.py, tileset.py, bounds.py}
│   │       ├── companion.py  qa/  publish.py  serve.py  jobs.py  api/ (M11)
│   │   └── tests/{unit/, integration/, viewer/, fixtures/}
│   └── eddie-plugin/                   # M12
│       ├── pyproject.toml              # eddie-3dgeo-tiles
│       └── src/eddie_3dgeo_tiles/{__init__.py, tasks.py, blueprint.py, processes.py, catalog.py, config.py}
├── viewer/{index.html, app.js, viewpoints.json}
├── tools/{node/package.json, bin/ (git-ignored), README.md}
├── scripts/{install_roofer.sh, make_fixture.py}
├── reference/spikes/                   # copied from the planning folder
└── docker/{compose.eddie.yml, roofer.Dockerfile (fallback)}
```

**First commit:** copy `aoi.geojson`, `3dgeo_tiles_technical_design.md` (as `docs/DESIGN-ORIGINAL.md`), the Nemotron review (as `docs/REVIEW-NEMOTRON.md`), this plan (as `docs/IMPLEMENTATION-PLAN.md`) and `reference/spikes/` from the planning folder into the repository.

---

## 10. Risk register

| Risk | Likelihood | Impact | Mitigation and early signal |
|---|---|---|---|
| Building points unclassified; footprints offset from LiDAR | High | Poor LOD2 | Reclassification step (§6.2). Alignment check in M3. LINZ outlines as an alternative (M10). |
| Low point density (5.6/m²) degrades roofer | Medium | More LoD1 fallbacks | Fallback chain, QA thresholds, a 50-building spike in M6 before scaling. |
| Missing geoid grid causes a silent 12 m error | Medium | Whole scene sunk | Hard guard plus test (§5.1). |
| Overture release expiry or schema break | High | Replay failure | Cache plus checksum in the lock. Field-mapping tests. |
| Metadata alignment issues after optimisation | Known | Validator failures | No optimisation in the POC. Realign step plus validator gate in M10. |
| Roofer CLI or attributes differ from the docs | Medium | Converter rework | Spike first. Pinned binary checksum. |
| Headless WebGL flaky in WSL | Medium | No automated visual check | SwiftShader flags. If it fails, fall back to the Windows-side Playwright over an SSH tunnel; ask the human. |
| Temporal mismatch (LiDAR 2020 vs footprints 2026 vs imagery 2025) | High | Missing or extra buildings | QA counts of footprints without LiDAR support. Report; do not hide. |
| DEM/DSM vertical CRS untagged | Known | Datum confusion | Explicit 7839 tagging plus a test. |
| Licence drift (Quaternius-style mixed licences) | Low | Redistribution risk | Procedural archetypes only in the POC. |

---

## 11. Answers from the human (2026-12-08) and remaining questions

Answered:
1. **Repository:** `https://github.com/MatthewDWilson/3DGeo-Tiles`, private for now. The planning laptop's working copy is `D:\3DGeo-Tiles`. Planning and specification files that are not in the repo live in `f:\OneDrive - University of Canterbury\Open3D-geo`.
2. **Merge policy:** the agent self-merges, with human review checkpoints R1–R5 (§8.2).
3. **Machine:** see §4.2. The network is clean. The **BIOS SVM setting must be enabled in person**.
4. **LINZ key:** available. The human places it in `~/src/3dgeo-tiles/.env` on the build machine (§4.3 step 15). It is never pasted into chat.
5. **Sign-off:** by the human. **Viewpoints:** a mix of **residential, commercial, river and park** views. In M2 the agent proposes about 8 candidates (2 of each type) by inspecting Overture places/land use, the Kaiapoi River line, and park/green space polygons from Overture `base/land_use` or `base/land`. It stores them in `viewer/viewpoints.json` with name, type, lon/lat, height, heading and pitch, and confirms them with the human at R2.

Still open (non-blocking):
- Should products be published to a static host for team viewing outside EDDIE? This is not in the current scope.

---

## Appendix A — Verified tool versions (2026-12-08)

| Tool | Version / date | Licence | Use |
|---|---|---|---|
| PDAL / python-pdal | 2.10.2 / 3.5.5 (conda-forge) | BSD | LiDAR I/O, HAG, overlay |
| pymartini / pydelatin | 0.6.0 / 0.4.0 | MIT | Terrain meshing |
| shapely | 2.2.0 (CDT since 2.1) | BSD-3 | Geometry, road triangulation |
| mapbox-earcut | 2.1.0 | ISC | Polygon triangulation |
| trimesh | 5.2.2 | MIT | Geometry helpers only (not GLB export) |
| manifold3d | 3.5.5 (pip only) | Apache-2.0 | Optional robust booleans |
| fast-simplification | 0.2.0 | MIT | Optional simplification |
| pygltflib | 1.16.5 | MIT | GLB writer base |
| Open3D | 0.20.0 | MIT | Optional QA/visualisation; not in the pipeline |
| roofer (3DBAG) | v1.0.0 (2026-04-20); v1.1.0-beta.2 | GPL-3.0 | LOD2 buildings |
| 3d-tiles-validator | 0.6.1 | Apache-2.0 | Validation (Node 22 LTS) |
| glTF Transform CLI | 4.5.1 | MIT | M10 optimisation (+ realign) |
| CesiumJS | 1.148.1 (1.149 due 2027-01-04) | Apache-2.0 | Viewer |
| 3DTilesRendererJS | 0.5.4 | Apache-2.0 | M10 compatibility check |
| pixi | 0.86.0 | BSD-3 | Environment |
| pg2b3dm / mago-3d-tiler / tyler | 2.28.0 / 1.17.0 / 1.0.0-alpha3 | MIT / MPL-2.0 / Apache-2.0 | **Not used.** These are alternatives if the custom writer stalls: pg2b3dm needs PostGIS; mago needs JDK 25; tyler is alpha. |
| py3dtiles, gltfpack, 3dfier, triangle | — | — | **Do not use** (C13, C14, C15, C16) |

## Appendix B — References

- **EDDIE** (inspected at `a684546d12110b4892983875f6dbf770165a580b`):
  - https://github.com/GeospatialResearch/Digital-Twins/tree/v5-integration, specifically `src/eddie/discover_plugins.py`, `tasks.py`, `app.py`, `wps.py`, `geoserver/terria_catalogs.py`, `docker-compose.yml`.
  - Wiki "Writing-a-plugin".
  - Reference plugin: https://github.com/GeospatialResearch/eddie_antarctica
- **OpenTopography:** https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.122022.2193.1 (note its wrong EPSG:7893) · LDS layer 111133.
- **LINZ AWS:**
  - https://registry.opendata.aws/nz-imagery/
  - https://registry.opendata.aws/nz-elevation/
  - Basemaps docs: https://basemaps.linz.govt.nz/docs/
- **Overture:**
  - https://docs.overturemaps.org/release-calendar/
  - https://docs.overturemaps.org/attribution/
  - https://stac.overturemaps.org/catalog.json
- **PROJ:** https://github.com/OSGeo/PROJ-data/tree/master/nz_linz · https://cdn.proj.org/nz_linz_nzgeoid2016.tif
- **3D Tiles 1.1:**
  - Spec: https://docs.ogc.org/cs/22-025r4/22-025r4.html
  - Validator: https://github.com/CesiumGS/3d-tiles-validator
  - Tools: https://github.com/CesiumGS/3d-tiles-tools
  - CesiumJS changelog: https://github.com/CesiumGS/cesium/blob/main/CHANGES.md
- **Reconstruction:**
  - https://github.com/3DBAG/roofer and https://3dbag.github.io/roofer/
  - https://github.com/tudelft3d/3dfier
  - https://github.com/kylebarron/pymartini
  - https://github.com/mikedh/trimesh
  - https://github.com/drufat/triangle-c (licence)
  - https://github.com/PDAL/PDAL/tree/master/doc/stages
- **Optimisation:**
  - https://github.com/donmccurdy/glTF-Transform (PR donmccurdy/glTF-Transform#1810, metadata extensions)
  - https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md (unknown extensions are discarded)
