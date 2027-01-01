# 3DGeo-Tiles

An open, reproducible pipeline that generates geolocated 3D environments as **OGC 3D Tiles 1.1** (glTF 2.0 / GLB with per-feature metadata). It builds them from open geospatial data: LiDAR, aerial imagery, elevation models and vector footprints and roads. It is intended for digital-twin work, including an optional plugin for EDDIE v5.

![version](https://img.shields.io/badge/version-0.318.0-blue) ![licence](https://img.shields.io/badge/licence-AGPL--3.0--or--later-green)

**Status:** version 0.318.0 (`VERSIONING.md`, `CHANGELOG.md`; 0.1.0 was the first public release). The full pipeline, the CLI, the standalone service API and the viewer work, and the EDDIE v5 plugin (M12, `packages/eddie-plugin/`) builds and serves products from an EDDIE instance. How every stage works, and where in the code, is in **`docs/METHODS.md`**.

## Quick start (WSL2 Ubuntu 24.04 or Linux x86-64)
**New here? Follow [`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md).** It builds a small real sample in under a minute, with no source data to download, and opens it in the viewer.

```bash
pixi install              # Python 3.12, GDAL, PDAL, PROJ, Node 22 from conda-forge (pixi.lock)
pixi run node-install     # pinned 3d-tiles-validator and glTF Transform
pixi run install-roofer   # pinned roofer binary: roof reconstruction from LiDAR
pixi run fetch-geoid --region nz   # one-off per region (config/regions/): geoid grid -> $THREEDGEO_DATA_DIR/proj
pixi run doctor           # environment check
pixi run 3dgeo-tiles --help
```
To check a change to the code: `pixi run lint && pixi run test && pixi run test-integration`.

No API keys are needed. Optional keys go in `.env` (see `.env.example`).

**Building somewhere else?** See **[`docs/ADD-A-LOCATION.md`](docs/ADD-A-LOCATION.md)**. It covers four cases: an AOI inside an existing site's data, a new area in a supported region, a new country, and places with no LiDAR or only some. It also explains styles and how to check the result. Nothing assumes a country: every source profile names its region (`config/regions/`: CRS, height system, geoid).

## Example: the proof-of-concept site
The first site, and the one the tests use, is in New Zealand. The same commands work for every site.

- **Area:** Kaiapoi, Waimakariri District, New Zealand (`aoi.geojson`, about 5.3 km²).
- **Sources:**
  - OpenTopography / LINZ Canterbury 2020–2025 LiDAR
  - LINZ 1 m DEM/DSM and Waimakariri 2025 aerial imagery (AWS open data)
  - Overture Maps buildings, transportation and water
- **Output layers:**
  - Terrain with a procedural ground texture (the ortho is colour evidence only)
  - LoD2.2 buildings (via 3DBAG roofer, LoD1 fallbacks) or official 3D buildings where a region has them
  - Roads, paths, bridges, rail, road markings and car parks
  - Water
  - Trees, canopy and barriers (fences, hedges, walls)
  - A companion GeoParquet feature layer
  - A CesiumJS viewer with feature picking

Build it (after the quick start's installation):
```bash
pixi run 3dgeo-tiles acquire --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml
pixi run 3dgeo-tiles build --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml \
    --style styles/default.json --output build/
pixi run 3dgeo-tiles serve build/kaiapoi-poc     # follows latest.json; open http://127.0.0.1:8080/
```
- `build` writes the immutable product to `build/<aoi_id>/<fp16>/` with its QA report in `qa/qa-report.md`.
- It moves `build/<aoi_id>/latest.json` to the new product only when QA has no blockers.
- `--aoi-id <name>` on `acquire` and `build` names the work and product folders, so several AOIs can share one profile (default: the profile's `aoi_id`).
- To repeat a build exactly, pass `--lock <source_lock.json>` to both `acquire` and `build`. `3dgeo-tiles qa <product>` re-creates the QA report.

## Other sites and options
- **More detail:** `build --style detailed` adds street detail and detailed trees, `--season time-slider` adds seasons, and `--vehicles` adds parked cars. All three are off by default. See [`docs/detail.md`](docs/detail.md).
- **Sites:** each AOI in `aois/` has a source profile in `config/sources/profiles/` (Christchurch, Auckland, Northland rural, Franz Josef, Porirua, Zurich, Basel, Luxembourg, Tucson, Catalina Foothills, Ottawa, Burlington, and Tapajós and Mamirauá in Brazil). The profile names a region (`config/regions/<id>.yml`: CRS, height system, geoid grid, tile grid), so the same commands work in every region:
  ```bash
  pixi run fetch-geoid --region lu
  pixi run 3dgeo-tiles acquire --aoi aois/luxembourg-central.geojson --profile config/sources/profiles/lu-luxembourg.yml
  pixi run 3dgeo-tiles build --aoi aois/luxembourg-central.geojson --profile config/sources/profiles/lu-luxembourg.yml \
      --style styles/default.json --output build/
  ```
- **Building sources:** a profile may list sources with role `buildings_3d` (ready-made 3D buildings, such as the ACT's 3D Tiles in `lu-luxembourg`). They come first, in their `priority` order. An Overture footprint is left out when at least `buildings.official.replace_min_share` (default 0.5, `config/pipeline.yml`) of it lies under them, and every other footprint is still reconstructed from the LiDAR. To add a source, define it in `config/sources/defaults.yml` (adapter `tiles3d`, with `height_reference` and `id_property`) and list it in the profile; `3dgeo-tiles sources add <id> --lock <lock> --aoi <aoi> --profile <profile>` adds it to an existing lock (ADR 0042).
- **Adding sources to a lock:** `3dgeo-tiles sources add` resolves and downloads new sources without touching the others (ADR 0033).
- **City model (opt-in):** `build --citymodel` also writes the buildings, water and terrain as CityJSON 2.0, one file per level-1 tile, and `--citymodel-xml` adds CityGML 3.0. It needs `pixi run install-citymodel-tools` (`docs/CITYMODEL.md`, ADR 0054).
- **Service API:** `pixi run 3dgeo-tiles api` serves build jobs, products and source discovery over HTTP on 127.0.0.1 (bearer token, `docs/API.md`, ADR 0050).
- **Workers:** `build --workers N` sets the parallel processes (not part of the fingerprint). Dense LiDAR needs about 0.5 GB per worker in `prepare`.

## Repository layout
See `docs/IMPLEMENTATION-PLAN.md` §9.

| Path | Purpose |
|---|---|
| `docs/GETTING-STARTED.md` | From a fresh clone to a scene in the browser, with sample data |
| [`docs/PRODUCTS.md`](docs/PRODUCTS.md) | What is in a product: every file, column and value |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | How the pipeline works: stages, caching, seeds, and where the code is |
| `docs/METHODS.md` | Methods, parameters and the code that implements them |
| `docs/ADD-A-LOCATION.md` | How to build for your own area |
| [`docs/detail.md`](docs/detail.md) | How to turn on street detail, seasons and vehicles |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to report a problem or send in a change |
| [`docs/EXTENDING.md`](docs/EXTENDING.md) | How to add a data source, tree, small plant or street furniture |
| [`docs/ADD-A-STYLE-PACK.md`](docs/ADD-A-STYLE-PACK.md) | How to add a building style pack |
| `docs/catalogue/` | What a product contains, layer by layer, with example renders (buildings, vegetation) |
| `docs/reference/` | Data availability reference: open LiDAR, imagery and 3D buildings by country, and existing 3D building datasets and landmark models, with licences (corrections welcome) |
| `docs/API.md` | Standalone service API |
| [`docs/V1-PLAN.md`](docs/V1-PLAN.md) | The plan to version 1.0 |
| `docs/IMPLEMENTATION-PLAN.md` | Technical contract (sections 3 and 5). Its milestones up to M12 are finished |
| [`docs/STATUS.md`](docs/STATUS.md) | Where the project stands: work in progress, questions waiting for an answer, known problems |
| `docs/STREET-REALISM-FINDINGS.md` | Street-level realism (workstream H): findings, what was not adopted, limitations and open questions |
| [`docs/RELEASING.md`](docs/RELEASING.md) | Release checklist, for maintainers |
| `docs/decisions/` | Architecture decision records (ADRs), with an [index by topic](docs/decisions/README.md) |
| `packages/core/` | Core package `three_dgeo_tiles` and the `3dgeo-tiles` CLI |
| `config/` | Tiling grid, pipeline parameters, source descriptors |
| `tools/node/` | Pinned Node tools (validator, glTF Transform) |
| `docs/DESIGN-ORIGINAL.md` | Original technical design (background) |
| [`docs/history/`](docs/history/) | Earlier plans, reports and the status log to 30 December 2026 |
| `reference/spikes/` | Research spike scripts (not production code) |
| `aois/`, `config/regions/` | Other sites and the region profiles (CRS, height system, geoid, tile grid) |
| `styles/` | Style profiles (colours, textures, archetypes) |
| [`viewer/`](viewer/README.md) | CesiumJS viewer: how to use it, its options, viewpoints for your own site, and how to measure its speed |
| `aoi.geojson` | Authoritative POC boundary; do not modify |

## Licence
Software: **AGPL-3.0-or-later** (see `LICENSE`). Every product states its own overall licence, which is ODbL-1.0 whenever it holds OpenStreetMap or Overture data ([licences.md](docs/licences.md)). The source data has its own licences and credits, which every build records in `ATTRIBUTION.md`:
- CC BY 4.0: OpenTopography/LINZ and Environment Canterbury
- CC BY 4.0: LINZ imagery and elevation
- ODbL-1.0: Overture and OpenStreetMap contributors
- Swiss and Luxembourg sources: see their entries in `config/sources/defaults.yml`

Every feature in the companion layer lists the sources whose licences apply in `licence_refs`.
