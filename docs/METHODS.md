# 3DGeo-Tiles: methods

This document describes the methods used by the 3DGeo-Tiles pipeline and the code that implements them. It is for technical readers in GIS and 3D graphics who want to know what each stage computes, which parameters it uses, why those values were chosen, and where it falls short.

The pipeline builds **OGC 3D Tiles 1.1** products (glTF 2.0 binary content with per-feature metadata) from open geospatial data: airborne LiDAR, orthophotos, elevation models, and vector data from Overture Maps and OpenStreetMap. Where a region publishes them, it also uses official 3D buildings.

## How to read this document

- **Code is authoritative.** Each section describes the code as it ships. Architecture decision records (ADRs) in [`decisions/`](decisions/) give the reasons. The technical specification is in [`IMPLEMENTATION-PLAN.md`](IMPLEMENTATION-PLAN.md) §5–§6.
- **Parameter values** come from [`config/pipeline.yml`](../config/pipeline.yml), the style profiles in [`styles/`](../styles/), the region profiles in [`config/regions/`](../config/regions/) and constants in the code. A source profile may override parts of `pipeline.yml` through its `pipeline:` block. All values here are the shipped defaults.
- **Code references** use the form `three_dgeo_tiles/<module>.py:<function>`, relative to `packages/core/src/`.
- **Paths:** runtime data lives under `$THREEDGEO_DATA_DIR` (default `~/3dgeo-data`): `sources/` is the download cache, `work/<aoi_id>/<stage>/<fp16>/` holds each stage's results (`<fp16>` is the first 16 hex digits of the stage fingerprint), and `proj/` holds the geoid grids. In the sections below, `work/<stage>/<fp16>/` is short for `$THREEDGEO_DATA_DIR/work/<aoi_id>/<stage>/<fp16>/`. Products are written to `build/<aoi_id>/<fp16>/`. `<aoi_id>` is `--aoi-id` on `acquire` and `build` when given, otherwise the source profile's `aoi_id` (ADR 0079).

## Pipeline overview

The command `3dgeo-tiles acquire` resolves the sources for an AOI and a source profile, downloads them, and writes a **source lock**. The command `3dgeo-tiles build` then runs 14 stages in a fixed order (`three_dgeo_tiles/pipeline/build.py:default_pipeline`):

| # | Stage | Main output |
|---|---|---|
| 1 | `prepare` | Classified, clipped LiDAR; DEM and DSM rasters; orthophoto mosaic |
| 2 | `features` | Normalised building, transport, water and land-cover features |
| 3 | `terrain` | Terrain meshes per quadtree level with ground textures |
| 4 | `transport` | Draped road, path and rail surfaces, bridge decks and markings |
| 5 | `water` | Water surfaces, channels and dry beds |
| 6 | `context` | Labels for neighbourhoods and land, read by buildings and vegetation. Not a layer (section 14) |
| 7 | `landcover` | A map of the land for choosing plants, only with `vegetation.species_from_land`. Not a layer (section 17) |
| 8 | `buildings` | LoD2.2, LoD1 and official 3D buildings, with textures |
| 9 | `vegetation` | Individual trees and canopy patches |
| 10 | `barriers` | Fences, hedges and walls |
| 11 | `furniture` | Street furniture, only when the style has a `furniture` section (section 15) |
| 12 | `groundcover` | Grass tufts and other low plants, only when the style has a `groundcover` section or plants are chosen by the land map (section 16) |
| 13 | `citymodel` | CityJSON and CityGML, only on request (section 13) |
| 14 | `tiles` | `tileset.json` hierarchy, GLB content, metadata, companion layer |

QA and publishing then run on the result (section 11). Each stage is a pure function of its inputs and its configuration. A stage reruns only when its fingerprint changes (section 12). [ARCHITECTURE.md](ARCHITECTURE.md) gives a shorter account of the stages, caching and seeds.

**Not described here yet:** many of the options added since ADR 0100. Until they are, see the [decision index](decisions/README.md).

Each site has a source profile in `config/sources/profiles/`, and most have their area in `aois/`. [ADD-A-LOCATION.md](ADD-A-LOCATION.md) explains how to add one.

## Contents

1. [Sources, resolution and the source lock](#1-sources-resolution-and-the-source-lock)
2. [Prepare](#2-prepare)
3. [Features](#3-features)
4. [Terrain](#4-terrain)
5. [Buildings](#5-buildings)
6. [Transport, bridges and rail](#6-transport-bridges-and-rail)
7. [Water](#7-water)
8. [Vegetation](#8-vegetation)
9. [Barriers](#9-barriers)
10. [Tiles, tileset structure and LOD rules](#10-tiles-tileset-structure-and-lod-rules)
11. [QA and publishing](#11-qa-and-publishing)
12. [Cross-cutting: coordinates, stage runner, styles](#12-cross-cutting-coordinates-stage-runner-styles)
13. [City model (CityJSON, opt-in)](#13-city-model-cityjson-opt-in)
14. [Context](#14-context)
15. [Street furniture](#15-street-furniture)
16. [Ground cover](#16-ground-cover)
17. [Land cover, for choosing plants](#17-land-cover-for-choosing-plants)

## Third-party tools

| Tool | Version (as pinned) | Used for |
|---|---|---|
| Python | 3.12 | Runtime (`pixi.toml`, conda-forge) |
| PDAL / python-pdal | 2.10.* | LiDAR reading, filtering, rasterising |
| GDAL, PROJ, rasterio | GDAL >= 3.10; `libgdal-jp2openjpeg` 3.13.3 | Rasters, reprojection, JPEG 2000 orthophotos |
| roofer (3DBAG) | 1.1.0-beta.2, release binary pinned by sha256 | LoD2.2 building reconstruction |
| pymartini | conda-forge, locked in `pixi.lock` | Terrain mesh simplification (Martini RTIN) |
| mapbox_earcut | 2.1.* | Polygon triangulation |
| meshoptimizer | 1.3 (called through ctypes) | `EXT_meshopt_compression` encoding |
| DracoPy | 2.2.0 | Decoding Draco-compressed official 3D Tiles buildings |
| 3d-tiles-validator | 0.6.1 | Tileset validation (Node 22) |
| @gltf-transform/cli | 4.5.1 | Pinned and checked by `doctor` for inspecting output; the build writes GLB with its own writer |
| val3dity | 2.7.0, built from the tagged source (`scripts/install_citymodel_tools.sh`) | City model: geometric validation (opt-in, ADR 0054) |
| cjval | 0.10.0 (`cargo install --locked`) | City model: CityJSON schema validation (opt-in) |
| citygml-tools | 2.5.0, release zip pinned by sha256, on OpenJDK 21 | City model: CityGML 3.0 conversion and validation (opt-in) |
| CesiumJS | 1.148.1 (from jsDelivr) | The viewer in `viewer/` and the Playwright viewer tests |

## 1. Sources, resolution and the source lock

### Method

A build starts from three inputs: an AOI polygon, a **source profile** that lists the sources the build uses, and the **source descriptors** those names refer to. The `sources` step resolves each source to a concrete version and a list of assets and writes `source_lock.json`. The `acquire` step makes every locked asset present in a shared raw cache and checks its checksum. Every later stage reads source data only through the lock ([ADR 0010](decisions/0010-sources-and-orchestration.md), [ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md)).

#### AOI and halo

- The AOI is a GeoJSON file holding a single CRS84 `Polygon`, given directly, as a `Feature` or as a `FeatureCollection` with exactly one feature. A declared `crs` member must name CRS84 or EPSG:4326. The polygon must be valid, non-empty and in longitude/latitude range.
- The polygon is projected into the active region's horizontal CRS (see "Regions" below). The AOI's identity is the sha256 of the file's bytes. The lock records it, and `acquire` and `build` refuse a lock made for a different AOI.
- The **halo** is the projected polygon buffered by `halo_m` with mitred corners. All profiles set `halo_m: 50`. Source queries and stage clipping use the AOI plus halo. Coverage figures use the AOI alone.
- The attribute `Aoi.nztm` holds the polygon in the processing CRS of whatever region is active. The name predates regions ([ADR 0039](decisions/0039-region-profiles.md), decision 5).

#### Descriptors, profiles and overrides

- `config/sources/defaults.yml` holds one descriptor per source id. Each descriptor has an `adapter`, a `role`, a title, a licence, an attribution text, an optional horizontal and vertical CRS, `required` (default true), an optional `credential`, optional `licence_terms` (a licence that restricts use, ADR 0105), optional `native_res_m` (the source's own grid spacing, ADR 0128) and adapter-specific `params`. Descriptors are validated by pydantic models (`extra="forbid"`). `config/sources/schema.json` is the JSON Schema generated from these models.
- A profile (`config/sources/profiles/<name>.yml`) gives `id`, `aoi_id`, `halo_m`, `region` (required; ADR 0079), the list of `sources`, per-source `overrides` and an optional `pipeline:` block.
- The descriptor that applies is merged in three layers: `defaults.yml` ← profile `overrides` ← `config/sources/user.yml`. `user.yml` is git-ignored and optional. It is meant for machine-local changes, for example replacing a network source with a `local_file` for offline work. The merge is a recursive dictionary merge. If `user.yml` changes a source's adapter, the source's `params` are cleared before the user's are applied. An override for a source that is not in the profile is an error.
- A profile's `pipeline:` block is merged onto `config/pipeline.yml` when `build` is given `--profile`. The merged config is part of each stage fingerprint, so the profile changes the product id rather than changing the product silently ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)). For example, the Luxembourg profiles set `buildings.unobserved.dsm_conflict_m: 2.0`, and `ch-basel-tripoint` sets `buildings.unobserved.mode: procedural`.

#### Roles and how stages select sources

A role says what a source is used for. The roles defined are `lidar`, `dem`, `dsm`, `imagery`, `buildings`, `buildings_3d`, `transport`, `water`, `land_use`, `land_cover`, `infrastructure`, `geoid`, `building_outlines`, `building_register`, `parcels`, `land_cover_grid`, `lcz_grid`, `forest_type_grid`, `satellite_series`, `canopy_height_grid`, `osm_tags`, `osm_boundaries`, `admin_boundaries`, `ecoregion` and `tree_points`.

Stages look up sources by role (`BuildContext.entry_by_role`). **For most roles, a lock may hold only one source**: if it holds two, the lookup fails. For example, `linz.imagery.waimakariri_2025_0.25m` is described as a fallback, but no profile lists it next to the 0.04 m collection. To use an alternative, change the profile.

There are two exceptions. For `lidar`, `dem` and `dsm`, a lock may hold one observed and one modelled source (`BuildContext.entries_by_role`); prepare uses the observed one where it has data and blends the two (ADR 0145). For `buildings_3d`, a lock may hold several sources (official 3D buildings), and the buildings stage orders them by the `priority` value the `tiles3d` adapter writes into `query.priority` (default 1), then by source id ([ADR 0042](decisions/0042-luxembourg-official-buildings.md), [ADR 0044](decisions/0044-swissbuildings3d-source.md)).

| Role | Required by | Notes |
|---|---|---|
| `dem` | prepare (required) | 1 m DEM grid, HAG, terrain |
| `dsm` | prepare (optional) | QA and evidence; every descriptor has `required: false` |
| `imagery` | prepare (optional) | ortho mosaic |
| `lidar` | prepare (required) | reclassified point cloud |
| `buildings` | prepare, features (required) | Overture footprints |
| `transport`, `water` | features (required) | Overture segments and water |
| `land_use`, `land_cover`, `infrastructure` | features (optional) | land polygons for the procedural ground texture, car parks |
| `buildings_3d` | buildings (optional, several allowed) | official 3D Tiles buildings |
| `building_register` | buildings (optional) | building-register attributes as archetype evidence (Swiss GWR; ADR 0076) |
| `parcels` | barriers (optional) | fence lines ([ADR 0045](decisions/0045-review-fixes-from-50.md)) |
| `geoid` | none (recorded only) | the region's geoid grid |
| `building_outlines` | none | described (`linz.building_outlines`), in no profile, read by no stage |

#### Resolution and acquisition

Each adapter has two operations:

1. `resolve` makes small metadata requests and returns a lock entry: the concrete version, the query, the AOI coverage and the asset list.
2. `acquire` works from the lock entry alone, never re-resolves "latest", and fills in each asset's cache path, sha256 and size.

The registry (`resolve_sources`) runs `resolve` for each descriptor in profile order.

- If a **required** source fails to resolve, the run stops.
- If an **optional** source fails, it is skipped with a warning and listed in `coverage.md`, with the error text redacted. This covers `required: false` and the cases where a needed key is not set. An optional source whose credential variable is unset is skipped before any request is made.
- `acquire_sources` checks that the lock's AOI sha256 matches the AOI and that each entry's adapter matches the descriptor. It then calls `acquire` for every entry.
- `sources add` resolves and acquires extra sources into an existing lock and leaves the other entries untouched. An added Overture source is pinned to the Overture release already in the lock, so that all Overture extracts of a build come from one release. Before rewriting the lock, the command writes the previous lock to `source_lock.json.bak`.

**Coverage gate.** Most adapters compute the share of the AOI area that lies inside the source's footprint (tile index polygons, STAC capture area or item geometries, tileset regions, or the raster extent) and fail below `min_coverage`. The code default is 0.99, and nearly all descriptors that set it use the same value. A required source below the threshold stops the run ([ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md), decision 3).

#### Adapters

| Adapter | Used for | resolve | acquire | Checksum recorded |
|---|---|---|---|---|
| `http_bulk_tiles` | OpenTopography LAZ (NZ) | Downloads the tile-index zip (shapefile, read with pyogrio). Keeps tiles that intersect the AOI plus halo, sorted by `name_field`. If `expected_aoi_tiles` is set, the tiles meeting the AOI itself must include every expected name: missing names fail, extra names only warn. A tile's URL is `base_url` plus its name, or, with `url_field`, the index's URL column (for tiles in sub-folders, e.g. `Addendum3/`; the URL must lie under `base_url`, ADR 0080). Sends a HEAD request for every tile to get its size. | Downloads each tile, checking size and, once known, sha256. | sha256 of our own download (`download`): the S3 ETags are not usable checksums ([ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md)) |
| `stac_static` | LINZ elevation and imagery (static STAC on S3) | (1) Reads `collection.json` and fetches `capture-area.geojson`, which gives coverage. (2) Lists candidate items: when `sheet_scale` is set, from NZTopo50 sheet-tile arithmetic over the halo bounds; otherwise every item link. (3) Fetches each candidate and keeps it if its geometry intersects the halo. Records the `asset_key` asset (`visual`), its STAC `file:checksum`, and the capture start and end dates. | Downloads data assets only when `download: true`. Otherwise they stay record-only and are read remotely in `prepare`. | STAC `file:checksum` multihash (`1220` + sha256) |
| `stac_api` | swisstopo (dynamic STAC API) | Sends `GET /search?collections=…&bbox=…&limit=…` (bbox = CRS84 bounds of the halo) and follows `next` links, up to 200 pages. Groups items by tile using `tile_pattern` (default `_(?P<year>\d{4})_(?P<tile>[^_]+)$`) and keeps one per tile: the latest year not after `max_year` (ties: the larger id). Keeps items meeting the halo. Each kept item must have exactly one asset matching `asset_regex`. | As `stac_static`. | `checksum:multihash` or `file:checksum`, hex lower-cased |
| `udata` | ACT, Luxembourg (data.public.lu) | Reads `GET <api>/datasets/<slug>/`. **Tile-index mode** (`index_regex`): downloads the index (GeoPackage), keeps features meeting the halo, and locks the resources their `link_field` points to. Tile names (`member_field` + `member_suffix`) go into `query.members`. **Single-resource mode** (`resource_regex`): exactly one resource must match by title. Coverage comes from the raster header, read over HTTP. | Downloads data resources when `download: true` and verifies the publisher checksum. | publisher SHA-1/MD5/sha256 (`publisher_checksum`) plus the computed sha256 |
| `tiles3d` | official building tilesets (ACT BD-L-BATI3D 2023, swissBUILDINGS3D 3.0) | Walks `tileset.json` from the root. Follows external tilesets (content URIs ending `.json`) only where a tile's `region` meets the CRS84 halo, with a budget of 2,000 tilesets. Locks the leaf `.b3dm`/`.glb` contents that meet the halo; with 1.1's multiple `contents`, each one. Reads 3D Tiles 1.0 and 1.1 only: a 2.0 tileset, a glTF entry document, implicit tiling, or a leaf of another type (`.gltf`, `.pnts`, `.i3dm`, `.cmpt`) fails with a `CoverageError` naming the document, rather than leaving a gap ([ADR 0087](decisions/0087-3d-tiles-2-0-position.md)). Coverage uses the root regions of the external tilesets visited (leaf regions hug the buildings), or the leaf regions if none were visited. The version holds the tileset URL, `asset.tilesetVersion` and `asset.version`. The query holds `height_reference`, `id_property` and `priority`. | Downloads every leaf. | sha256 of the first download (`download`): the publisher gives none |
| `overture` | Overture Maps themes | Takes the release from `params.release`, or from the Overture STAC catalogue's `latest`. Records the release's `schema:version`, the theme and type, the S3 glob and the CRS84 bounds of the halo. | DuckDB (`httpfs`, `spatial`) reads the release's GeoParquet from the anonymous S3 bucket (`us-west-2`). It keeps rows whose `bbox` struct overlaps the query box, orders them by `id`, and writes one zstd GeoParquet file. | sha256 of the extract |
| `lds_wfs` | LINZ Data Service layers (parcels; building outlines described) | Records the query only: layer, SRS, and a CQL filter combining `BBOX(<geometry>, halo bounds rounded to 0.01)` with the descriptor's `where`. The LDS is live, so there is no release to pin. | Pages through WFS 2.0 `GetFeature` (`sortBy=id`, 1,000 features per page, at most 500 pages). Sorts features by id and writes compact, key-sorted GeoJSON. | sha256 of that file ([ADR 0045](decisions/0045-review-fixes-from-50.md)) |
| `local_file` | geoid grids, offline overrides | Expands `~`, `${THREEDGEO_DATA_DIR}` and `${PROJ_GRID_DIR}` in each path, which must exist. Records the **unexpanded** template, size and sha256. | Only verifies presence and sha256. Never copies or downloads. | `local_file` |
| `http_file` | the Swiss building register (GWR, canton extract; ADR 0076) | Downloads the file at `params.url` (the publisher replaces it in place) and locks its sha256 and size. With `params.points`, coverage is the convex hull of the points of a delimited table inside the zip, within the halo. | Reuses the cached file when its sha256 matches; otherwise downloads it again and checks it against the lock. | computed sha256 (`checksum_source: download`) |

These adapters are not in the table yet:

| Adapter | Reads |
|---|---|
| `stac_series` | A dated series of satellite scenes (ADR 0067) |
| `grid_tiles` | Global rasters on a longitude and latitude grid, such as WorldCover |
| `cog_window` | The part of a cloud-optimised GeoTIFF that covers the AOI, named by a STAC item |
| `zenodo_cog` | The same, from a file on Zenodo |
| `url_cog` | The same, from a fixed URL |
| `ept` | USGS point clouds in Entwine format |
| `tnm` | USGS 1 m ground-model tiles |
| `arcgis_image` | Orthophotos from an ArcGIS ImageServer |
| `modelled_terrain` | Ground, surface and points modelled from global rasters, for sites without LiDAR (ADR 0097). With `ground_url`, the ground is that model (GEDTM30, ADR 0153) and the rest is built on it |
| `overpass` | OpenStreetMap tags and boundaries at a fixed date (ADR 0131, ADR 0142) |

Notes on specific adapters:

- **NZTopo50 sheet arithmetic** (`sources/nztiles.py`). LINZ item ids and OpenTopography Canterbury tile names are NZTopo50 sheet tiles subdivided by map scale. A sheet is 24 × 36 km. Its column 00 left edge is at NZTM x = 988,000 and row `AS` top edge at y = 6,234,000, and row letters skip I and O. Each scale divides the sheet into an n × n grid: 1:10,000 into 5 × 5, 1:5,000 into 10 × 10, 1:1,000 into 50 × 50, 1:500 into 100 × 100. `tiles_in_bounds` samples the halo bounding box at half the tile size and returns the tile names it hits. Candidates are then confirmed against each item's own geometry. This replaces fetching every item of a collection, which is over a thousand requests for the Waimakariri imagery ([ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md), decision 2).
- **Overture replay.** Overture keeps only about two releases, so the cached extract and its sha256 are what make a build repeatable. The extract file is named `<type>-<first 12 hex of sha256(query box)>.parquet`, so extracts of different AOIs from one release do not overwrite each other ([ADR 0028](decisions/0028-m10-larger-aois.md)). An extract found under the older shared name with the right sha256 is moved to the new name. If the extract is missing, `acquire --lock` re-queries the pinned release. It fails clearly if the release has expired, and fails if the re-extract's sha256 differs from the lock.
- **Height reference of official 3D Tiles.** The ACT and swisstopo tilesets carry orthometric heights (NG95, LN02) where 3D Tiles expects ellipsoidal ones. `height_reference: orthometric` records this, and the buildings stage corrects for it ([ADR 0042](decisions/0042-luxembourg-official-buildings.md), [ADR 0044](decisions/0044-swissbuildings3d-source.md)).
- **CRS assignment.** `assign_crs: true` in the lock query tells `prepare` to assign `crs + vertical_crs` to LiDAR tiles whose headers lack them: swissSURFACE3D and ACT LiDAR 2024 have no vertical CRS in the header.

#### HTTP behaviour

`HttpClient` (`sources/http.py`) is a shared httpx client:

- **Redirects and User-Agent:** redirects are followed, and requests carry `User-Agent: 3dgeo-tiles/<version>`.
- **Timeout:** 60 s.
- **Retries:** at most 5 attempts (tenacity) with exponential backoff (maximum wait 30 s), on transport errors, HTTP 429 and HTTP 5xx.
- **Concurrency:** at most 4 requests at a time per host (a semaphore per host).
- **Resumable downloads:** a download appends to a `.part` file with a `Range` request when the server answers 206. It checks size and sha256 before renaming the file into place. An existing file whose sha256 matches the expected value is reused without a request.
- **Query parameters:** a credential passed as a query parameter is merged into the URL's existing query. Before this fix, httpx replaced the query and STAC search filters were dropped ([ADR 0040](decisions/0040-zurich-poc.md)).

#### Credentials

- A descriptor never holds a key. `credential` names an environment variable (`env`) and says where the value goes: a query parameter, or a header with an optional prefix. The only descriptors with a credential are the two `lds_wfs` sources. They use `LINZ_DATA_SERVICE_API_KEY` in an `Authorization: key <value>` header, so the key never appears in a URL.
- The CLI loads the repository's `.env` into the process environment at start-up. Variables already set win, and only variable names are returned.
- The value is read from the environment when the request is built and is never stored.
- Errors are built outside the `except` block, so the httpx exception, whose text contains the full URL, is not kept as the error's context. The message uses the URL with credentials removed and passes through `redact()`.
- `redact()` replaces the current value of every known secret variable, and of every variable whose name ends in `KEY`, `TOKEN`, `SECRET` or `PASSWORD`, wherever it appears. Values shorter than 6 characters are not redacted. The same redaction runs as a structlog processor ([ADR 0010](decisions/0010-sources-and-orchestration.md)).
- Every profile builds with no keys set. Sources that need a key are optional.

#### The source lock

`source_lock.json` is a pydantic model (`SourceLock`, `lock_version: 1`). Its JSON Schema is generated into `config/sources/lock.schema.json`.

- **Top level:**
  - AOI id and AOI sha256;
  - `halo_m`;
  - profile id;
  - `generator` (`3dgeo-tiles <version>`);
  - `region`. NZ locks from before 0.16.0 leave it out ([ADR 0039](decisions/0039-region-profiles.md));
  - the entries.
- **Per entry:**
  - `source_id`, `adapter` and `role`;
  - `version`, the concrete pin: OpenTopography collection and tile-index sha256; STAC collection id, item ids and capture dates; Overture release and schema version; tileset URL and `tilesetVersion`; udata dataset id and `last_modified`; LDS layer;
  - horizontal and vertical CRS, licence and attribution, with whitespace collapsed;
  - `query`, the parameters that reproduce the selection;
  - `coverage` (0–1, rounded to 6 decimals);
  - `retrieved_at`;
  - `assets`.
- **Per asset:**
  - `id`, `url`, `path`, `sha256` and `size`;
  - `checksum_source` (`download`, `stac_file_checksum`, `publisher`, `local_file` or `none`);
  - the original STAC or publisher checksum;
  - `role` (`data`, `index` or `metadata`).
- **Safety:** URLs are stored with userinfo and credential-like query parameters removed (`key`, `api_key`, `apikey`, `token`, `access_token`, `sig`). The model rejects a URL that still has them.
- **Portability:** paths are relative to `$THREEDGEO_DATA_DIR/sources`. `local_file` paths keep their `${PROJ_GRID_DIR}` template, so a lock moves between machines.
- **Determinism:** entries are written sorted by `source_id`, assets by `(role, id)`, keys sorted, with a 1-space indent. The file is written to a temporary name and renamed. `retrieved_at` is the lock's only wall-clock value. It is metadata, not a content file, and the stage fingerprints drop it, as they drop asset `path`: where a file is cached does not change what it holds, while its sha256 does.
- **Replay:** `acquire --lock` and `build --lock` use the lock only. Before a stage reads a cached file, `BuildContext.asset_file` checks the file's sha256 against the lock. This matters because the cache is shared between AOIs and the fingerprint uses the lock's checksum, not the file's.

#### Cache and work layout

| Path | Content |
|---|---|
| `$THREEDGEO_DATA_DIR` | data root; default `~/3dgeo-data` |
| `$THREEDGEO_DATA_DIR/sources/<provider>/<source_id>/<version>/` | raw cache, shared by all AOIs. `<provider>` is the part of the source id before the first dot, and `/` in the version is replaced with `_`. `<version>` is the OpenTopography collection (`index/` and `tiles/` below it), the STAC collection id, the udata dataset slug, the tileset version, the Overture release, or `layer-<n>` for the LDS |
| `$THREEDGEO_DATA_DIR/proj/` | geoid grids (`THREEDGEO_PROJ_DIR` overrides it); fetched by `3dgeo-tiles fetch-geoid --region <id>` (required) |
| `$THREEDGEO_DATA_DIR/work/<aoi_id>/resolve/` | `source_lock.json`, `coverage.md` (default output of `sources resolve` and `acquire`) |
| `$THREEDGEO_DATA_DIR/work/<aoi_id>/<stage>/<fp16>/` | stage outputs (section 2 onwards) |

Within a version folder, the Overture extracts are named by type and query-box hash. LDS extracts are named `<first 12 hex of sha256(cql_filter)>.geojson`. Other files keep the name at the end of their URL. The `tiles3d` adapter keeps the path of each leaf relative to the root tileset.

#### Regions

The source profile's `region` selects `config/regions/<id>.yml`. That file sets the horizontal CRS, the vertical CRS, the geoid grid with its sha256, the separation range, a check point and the tile grid. `crs.set_region` activates it in the process and, through `$THREEDGEO_REGION`, in spawned workers. This happens before the AOI is projected ([ADR 0039](decisions/0039-region-profiles.md)).

Nine regions ship. Section 12 lists them.

#### Sites and profiles

The table describes the first eight profiles. For the others, see the comments in each file of `config/sources/profiles/`.

| Profile | AOI | Region | LiDAR / DEM / DSM | Imagery | Other |
|---|---|---|---|---|---|
| `nz-poc` | `aoi.geojson` (Kaiapoi, 5.3 km²) | nz | OpenTopography NZ20_Cant2; LINZ Canterbury 1 m DEM/DSM | LINZ Waimakariri 0.04 m (2025) | Overture ×6, NZGeoid2016, `linz.parcels` (optional) |
| `nz-christchurch` | `aois/christchurch-central.geojson` (20 km²) | nz | NZ20_Canterbury; LINZ Christchurch 2020–21 1 m | LINZ Christchurch 0.075 m (2020–21) | as above |
| `nz-auckland` | `aois/auckland-central.geojson` (48 km²) | nz | NZ24_Auckland; LINZ Auckland Part 1 2024 1 m | LINZ Auckland 0.075 m (2024–25) | as above |
| `nz-northland-rural` | `aois/northland-rural.geojson` (35 km², rural) | nz | NZ18_North; LINZ Northland 2018–20 1 m | LINZ Northland 0.3 m (2023–25) | as above |
| `ch-zurich` | `aois/zurich-central.geojson` (5.0 km²) | ch | swissSURFACE3D; swissALTI3D 0.5 m; swissSURFACE3D Raster 0.5 m | SWISSIMAGE 10 cm | swissBUILDINGS3D 3.0 (`buildings_3d`), Overture ×6, CHGeo2004 |
| `ch-zurich-roofer` | as `ch-zurich` | ch | as `ch-zurich` | as `ch-zurich` | without swissBUILDINGS3D, for comparison ([ADR 0044](decisions/0044-swissbuildings3d-source.md)) |
| `lu-luxembourg` | `aois/luxembourg-central.geojson` (5.6 km²) | lu | ACT LiDAR 2024; ACT MNT/MNS 0.5 m national COGs | ACT orthophoto summer 2025, 10 cm (JPEG 2000) | ACT BD-L-BATI3D 2023 (`buildings_3d`), Overture ×6, EGM2008; `pipeline:` block |
| `lu-luxembourg-roofer` | as `lu-luxembourg` | lu | as `lu-luxembourg` | as `lu-luxembourg` | without the official buildings, for comparison |

"Overture ×6" means `overture.buildings`, `transportation`, `water`, `land_use`, `land_cover` and `infrastructure`, all `release: latest` unless a profile override pins one. Every descriptor in `defaults.yml` records its licence and attribution text. Licences include CC BY 4.0 (LINZ, OpenTopography), the swisstopo OGD terms, CC0 1.0 (ACT), ODbL 1.0 (Overture), US public domain (USGS, USDA) and the Copernicus terms.

### Inputs and outputs

- **Read:**
  - the AOI GeoJSON (`--aoi`, default `aoi.geojson`);
  - the profile (`--profile`, default `config/sources/profiles/nz-poc.yml`);
  - `config/sources/defaults.yml` and the optional `config/sources/user.yml`;
  - the environment variables named by descriptors (presence and value at request time only).
- **Written by `sources resolve`:** `work/<aoi_id>/resolve/source_lock.json` and `coverage.md`. `coverage.md` is a Markdown table of source, role, version, number of data assets and coverage, plus the skipped optional sources. Small index and metadata files go into the raw cache (tile-index zip, capture area, udata index).
- **Written by `acquire`:** without `--lock`, it resolves, downloads into `sources/…` and writes the lock and `coverage.md`. With `--lock`, it fetches only missing files, verifies every checksum, does not rewrite the lock, and reports the number of downloads. The M3 rerun on Kaiapoi made 0 downloads.
- **Written by `sources add`:** the extended lock in place, plus `source_lock.json.bak`.
- **Formats:** LAZ/LAS (zipped in some sources), COPC, GeoTIFF/COG, JPEG 2000, GeoParquet (Overture extracts), GeoJSON (LDS extracts, capture areas), b3dm/glb (official buildings), and GeoPackage or shapefile tile indexes.

### Limitations

- **One observed source per role.** Two imagery or DEM collections can't be joined, nor two LiDAR surveys. The exceptions are `buildings_3d`, and one modelled source behind an observed `lidar`, `dem` or `dsm` (ADR 0145).
- **Bounding-box queries.** Overture extracts use the `bbox` struct over the CRS84 bounds of the halo, and LDS queries use a CQL `BBOX`. Exact clipping to the halo polygon happens in the stages.
- **Live sources.** The LDS layers (updated weekly for parcels), udata datasets and `http_file` sources (the GWR, replaced daily) have no release to pin. The cached extract or file and its sha256 are the replay record. If the cache is lost and the data have changed, `acquire --lock` fails with a checksum error rather than rebuilding from different data.
- **Overture expiry.** Overture keeps about two releases. A lock is replayable after expiry only while the cached extract exists.
- **First-download checksums.** OpenTopography tiles and official 3D Tiles have no publisher checksum. Their sha256 comes from the first download, so the first download itself is not independently verified.
- **Release pinned by URL.** The swissBUILDINGS3D release (2026-11-16) is fixed by the dated URL path. A new swisstopo release needs a new descriptor ([ADR 0044](decisions/0044-swissbuildings3d-source.md)).
- **Geoid entries are not fingerprinted.** The geoid lock entries record the grid's sha256, but no stage includes the `geoid` role in its fingerprint. The grid is used through PROJ from `$THREEDGEO_DATA_DIR/proj`, and `doctor` checks it.
- **Building outlines unused.** `linz.building_outlines` is described but is in no profile and is read by no stage.
- **EGM2008 for NG95.** In Luxembourg, EGM2008 stands in for NG95. It is about +0.20 m (s.d. 0.06 m) off the official ACT realisation across the country ([ADR 0042](decisions/0042-luxembourg-official-buildings.md), NG95 check). In Zurich, PROJ's CHGeo2004 and swisstopo's REFRAME differ by 0.08–0.22 m ([ADR 0040](decisions/0040-zurich-poc.md)). Both are acceptable for visual use but not for survey use.
- **Index re-downloads.** Each `resolve` downloads the tile-index files of `http_bulk_tiles` and `udata` again, because no expected checksum is known at that point.

### Implementation

- `three_dgeo_tiles/aoi.py:load_aoi`: reads and validates the CRS84 AOI polygon, projects it to the region CRS, computes the file's sha256.
- `three_dgeo_tiles/aoi.py:Aoi.halo` / `Aoi.halo_crs84`: the mitred buffer in the processing CRS and its CRS84 form.
- `three_dgeo_tiles/sources/config.py:SourceDescriptor`, `Profile`, `CredentialSpec`: pydantic models for descriptors, profiles and credential placement.
- `three_dgeo_tiles/sources/config.py:resolve_profile`: merges defaults ← profile overrides ← `user.yml` into validated descriptors.
- `three_dgeo_tiles/sources/config.py:sources_json_schema`: generates `config/sources/schema.json`.
- `three_dgeo_tiles/sources/base.py:Context`: AOI, halo, cache root, HTTP client, download log. `source_dir` gives the cache layout.
- `three_dgeo_tiles/sources/base.py:base_entry`, `ensure_cached`: fields shared by all entries; reuses a cached file whose sha256 matches, otherwise downloads it.
- `three_dgeo_tiles/sources/registry.py:resolve_sources`: resolves every descriptor; skips optional failures; builds the `SourceLock`.
- `three_dgeo_tiles/sources/registry.py:acquire_sources`: acquires every locked entry after the AOI and adapter checks.
- `three_dgeo_tiles/sources/registry.py:add_sources`: adds sources to an existing lock, pinned to its Overture release.
- `three_dgeo_tiles/sources/registry.py:coverage_markdown`, `write_outputs`: write `coverage.md` and `source_lock.json`.
- `three_dgeo_tiles/sources/lock.py:SourceLock`, `LockEntry`, `LockedAsset`: the lock model; `dumps` writes it deterministically.
- `three_dgeo_tiles/sources/lock.py:strip_credentials`: removes userinfo and credential parameters from URLs.
- `three_dgeo_tiles/sources/lock.py:lock_json_schema`: generates `config/sources/lock.schema.json`.
- `three_dgeo_tiles/sources/http.py:HttpClient`: retries, per-host limit, credential injection, resumable verified `download`.
- `three_dgeo_tiles/sources/http.py:multihash_to_sha256`: converts a STAC multihash to a sha256 hex string.
- `three_dgeo_tiles/sources/http_bulk_tiles.py:HttpBulkTiles`: the OpenTopography tile-index adapter.
- `three_dgeo_tiles/sources/stac_static.py:StacStatic`: the static STAC adapter: capture-area coverage, sheet-based candidates, item geometry check.
- `three_dgeo_tiles/sources/stac_api.py:search`, `latest_per_tile`, `StacApi`: paged STAC search and one item per tile.
- `three_dgeo_tiles/sources/nztiles.py:tile_at`, `tiles_in_bounds`, `SheetTile`: NZTopo50 sheet-tile names and bounds.
- `three_dgeo_tiles/sources/udata.py:Udata`, `publisher_checksum`, `verify_publisher_checksum`, `raster_extent`: the udata adapter.
- `three_dgeo_tiles/sources/tiles3d.py:leaf_contents`, `Tiles3d`: the AOI-pruned tileset walk and leaf locking.
- `three_dgeo_tiles/sources/overture.py:Overture`, `query_extract`, `extract_name`, `cache_path`: Overture release resolution and the DuckDB extract.
- `three_dgeo_tiles/sources/lds_wfs.py:LdsWfs`, `cql`, `page_url`, `collection`: the paged WFS query and the deterministic GeoJSON extract.
- `three_dgeo_tiles/sources/local_file.py:LocalFile`, `expand`: verifies local files by path template.
- `three_dgeo_tiles/secrets.py:load_dotenv`, `is_set`, `redact`: loads `.env` names, checks whether a variable is set, and redacts secret values.
- `three_dgeo_tiles/pipeline/runner.py:BuildContext.entry_by_role`, `BuildContext.asset_file`: role lookup (one per role) and the sha256 check of cached files.
- `three_dgeo_tiles/cli.py:sources_check`, `sources_resolve`, `sources_add`, `acquire`: the CLI entry points.

## 2. Prepare

### Method

`prepare` turns the locked raw sources into five products on the processing grid:

- a DEM and a DSM. Without a DSM source, the DSM is made from the LiDAR (ADR 0065);
- an RGB ortho mosaic, if an imagery source is locked;
- a buffered building-footprint layer;
- a cropped and reclassified LiDAR point cloud with height above ground;
- a deck surface: the heights of the bridge decks that the LiDAR survey marks (section 6).

It has no upstream stage. Its fingerprint covers the lock entries of roles `dem`, `dsm`, `imagery`, `lidar` and `buildings`, the `prepare` section of `config/pipeline.yml`, the AOI and halo, the tile grid and the algorithm version, currently `"6"` ([ADR 0014](decisions/0014-m4-stage-runner-prepare-features.md)).

Each product is a named, resumable step of the stage workspace: `dem`, `dsm`, `ortho`, `footprints`, and one `lidar/<tile>` step per tile. If a build is killed, the rerun repeats only the unfinished steps.

| Parameter (`prepare.*`) | Value | Meaning / reason |
|---|---|---|
| `raster_pad_m` | 256 | DEM/DSM extent = AOI + halo + 256 m, rounded outward to whole metres ([ADR 0014](decisions/0014-m4-stage-runner-prepare-features.md), decision 5) |
| `dem_res_m` | 1.0 | DEM/DSM pixel size (m) |
| `nodata_max_share` | 0.005 | stage fails if more than 0.5% of the AOI's DEM or DSM pixels are nodata |
| `ortho.res_m` | 0.16 | ortho pixel size. Four times the 0.04 m Kaiapoi source, so GDAL reads only an overview |
| `ortho.resampling` | cubic | warp resampling |
| `ortho.jpeg_quality` | 85 | JPEG quality of the ortho COG |
| `ortho.align_m` | 4.0 | ortho extent = AOI + halo rounded outward to 4 m, a whole number of 0.16 m pixels |
| `ortho.window_m` | 500 | window size for single-codestream JPEG 2000 sources ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)) |
| `ortho.window_workers` | 2 | windows warped at a time (OpenJPEG holds about 6 GB per window) |
| `reclass.buffer_m` | 0.5 | footprint buffer for the reclassification overlay |
| `reclass.hag_min_m` | 2.0 | minimum height above ground for reclassification |
| `reclass.from_classes` | [1, 6] | ASPRS classes eligible for reclassification (unclassified, building) |
| `reclass.to_class` | 6 | target class (building) |
| `reclass.noise_tops` | classes 7 and 18, `cell_m` 1.5, `over_m` 3.0, `min_points` 50, `min_share` 0.15, `min_cover` 0.1 | takes back the tops of tall buildings that a survey marks as noise; `{}` turns it off ([ADR 0065](decisions/0065-us-region-and-tucson.md), amendment) |
| `runtime.workers` | 8 | LiDAR tiles processed in parallel, capped at the CPU count. Not fingerprinted |

#### Source paths

For each data asset of a lock entry, in asset-id order, `data_sources` returns the cached file under `$THREEDGEO_DATA_DIR/sources` if it exists. Otherwise it returns a GDAL `/vsicurl/` path to the asset URL. Remote reads run with these GDAL options:

- `AWS_NO_SIGN_REQUEST=YES`;
- `GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR`;
- `GDAL_HTTP_MAX_RETRY=5` and `GDAL_HTTP_RETRY_DELAY=2`;
- network statistics enabled, so the bytes actually downloaded can be reported.

Elevation sources set to `download: true` are read from the cache. Imagery COGs and the Luxembourg national DEM/DSM COGs (40–43 GB, `download: false`) are window-read over HTTP. A LiDAR tile that is not in the cache stops the stage.

#### Step 1: DEM and DSM

1. Compute the grid extent from the halo bounds grown by `raster_pad_m` and rounded outward to multiples of `dem_res_m`. The grid is therefore aligned to integer metres in the processing CRS.
2. Join the source rasters into one mosaic (`gdal.BuildVRT`, when there is more than one) and warp it onto this grid with `gdal.Warp`:
   - bilinear resampling, Float32, source and destination nodata −9999;
   - source SRS set to the region's horizontal CRS;
   - destination SRS set to the region's compound processing CRS: `EPSG:2193+7839` in NZ (PROJ reads it back as EPSG:11460), `EPSG:2056+5728` in Zurich, `EPSG:2169+5774` in Luxembourg.

   A source in another height system is converted with PROJ's geoid grids (`prepare/vertical.py`; ADR 0093, ADR 0145). Swiss and Luxembourg 0.5 m sources are resampled to 1 m by this warp.
3. Write the result as a COG: LZW with floating-point predictor (`PREDICTOR=3`), 512 px blocks, no overviews.
4. Compute the nodata share inside the AOI: of the pixels whose centres fall inside the AOI polygon, the share that are nodata or non-finite. A share above `nodata_max_share` raises `NodataError` and stops the build. The DEM is required.

   **Observed over modelled** (ADR 0145): where the lock has both, the two are blended over `prepare.seam_blend_m` (50 m) at the edge of the observed data. A median step there above `prepare.seam_max_step_m` (5.0 m) stops the build.

#### Step 2: Ortho mosaic

1. Compute the extent from the halo bounds rounded outward to `align_m` (4 m), with no pad. Imagery items were selected for the AOI plus halo only.
2. Build a VRT mosaic of all imagery sources using bands 1–3 only. This drops the alpha band of the RGBA LINZ COGs, which `gdalwarp` would otherwise carry into a JPEG output ([ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md), decision 1).
3. **COG sources.** A single `gdal.Warp` to the horizontal CRS at `res_m`, cubic resampling, with `-ovr AUTO` so GDAL reads the source overview closest to the target resolution and fetches only those bytes. The output is a JPEG COG at quality 85 with 512 px blocks and internal overviews (`OVERVIEWS=AUTO`).
4. **JPEG 2000 sources** (the ACT commune orthophoto, one codestream of 97,154 × 104,403 px). OpenJPEG needs about 6 GB for a full-resolution 500 m window and decodes the whole image for a reduced-resolution level. So the extent is cut into `window_m` windows (each a whole number of pixels). Each window is warped at `-ovr NONE` into a DEFLATE GeoTIFF in a separate process, `window_workers` at a time, with a 256 MB GDAL cache per process. The windows are then joined into one JPEG COG with the same options as for COG sources ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)).
5. GDAL's temporary files are kept in the stage workspace (`CPL_TMPDIR`). The output size, source count and GDAL network bytes are recorded. On Kaiapoi, 98 MB were downloaded for a 14,725 × 15,350 px mosaic from 77 items.

#### Step 3: Buffered footprints

1. Read the `buildings` lock entry (the Overture extract) and reproject it to the processing CRS.
2. Make each geometry valid and keep its polygon parts.
3. Keep geometries that meet the halo and buffer each by `reclass.buffer_m` (0.5 m).
4. Write them to a FlatGeobuf with one attribute, `cls = to_class` (6).

`prepare` reads Overture itself, rather than depending on `features`, so that the two stages stay independent ([ADR 0014](decisions/0014-m4-stage-runner-prepare-features.md), decision 3). On Kaiapoi there were 5,036 buffered footprints.

**Modelled ground under large buildings** (`prepare/ground.py`). A global ground model takes part of a very large building for ground, which leaves a mound under it. Where the ground is modelled, each outline of at least 2,000 m² is widened by 30 m, and a plane is fitted to the ground in a 20 m ring around it. The ground inside is lowered to that plane where it is more than 0.5 m above it, and never raised. An outline that lies mostly on observed ground is left alone. At Emmendingen, the median ground under a hall of 19,014 m² fell from 210.9 m to 204.8 m; it is 205.3 m around the hall. The counts are in the stage's output, under `dem.ground_under_buildings`.

#### Step 4: LiDAR reclassification and height above ground

**Inputs.** One job per tile. Each source file is one tile. The exception is a udata entry with `query.members` (Luxembourg): each zip there contributes only the listed members, which are several 500 m tiles per zip, and a listed member missing from the zips is an error. Zipped tiles (`.las.zip`, ACT zips) are extracted to a temporary file next to the output. Output tiles are named `<name>.laz`.

**Footprint subset.** Before running PDAL, the job reads the tile's header bounds with PDAL `quickinfo`. It then writes the footprints whose bounding boxes meet those bounds to a temporary FlatGeobuf. `filters.overlay` tests every polygon against the points, so this subset avoids testing all footprints of the AOI. The result is identical: a polygon outside the tile's bounds contains none of its points. With Christchurch's 24,661 footprints, the full set made the first 37 steps take about 8 h ([ADR 0028](decisions/0028-m10-larger-aois.md), decision 4). If no footprint is near the tile, the overlay stage is dropped.

**PDAL 2.10 pipeline:**

| # | Stage | Settings | Purpose |
|---|---|---|---|
| 1 | `readers.las` | `override_srs: <crs>+<vertical>` only when the lock query has `assign_crs` | swissSURFACE3D and ACT LiDAR have no vertical CRS in the header ([ADR 0040](decisions/0040-zurich-poc.md), [ADR 0042](decisions/0042-luxembourg-official-buildings.md)). NZ tiles carry theirs |
| 2 | `filters.crop` | `polygon` = halo WKT (processing CRS) | keep the AOI plus halo |
| 3 | `filters.ferry` | `Classification => OrigClassification` | keep the original class, for the before/after statistics |
| 4 | `filters.hag_dem` | `raster` = the prepared DEM from step 1 | add `HeightAboveGround` |
| 5 | `filters.overlay` | `dimension: Classification`, `datasource` = tile footprints, `column: cls`, `where: (Classification == 1 \|\| Classification == 6) && HeightAboveGround > 2.0` | set class 6 for points inside a buffered footprint that are class 1 or 6 and more than 2 m above the DEM |
| 6 | `writers.las` | `compression: laszip`, `forward: all`, `extra_dims: HeightAboveGround=float32` | LAZ with the header and VLRs forwarded (deterministic output) and HAG kept for the buildings and vegetation stages |

The reclassification rule comes from the M3 evidence report. In the Kaiapoi survey, many roof returns are class 1, not class 6. Half of the class-1 points above 2 m HAG lie inside 1 m-buffered footprints ([ADR 0013](decisions/0013-m3-sources-lock-and-fixtures.md), Consequences).

**Execution:**

- When the pipeline is streamable, it runs in PDAL streaming mode in chunks of 1,000,000 points, and statistics are accumulated chunk by chunk. A worker therefore holds one chunk instead of a whole tile: Christchurch's largest tile (23 M points) peaked at 417 MB instead of 3.6 GB. The points are identical but kept in source order ([ADR 0028](decisions/0028-m10-larger-aois.md), decision 6). A non-streamable pipeline falls back to a normal `execute`.
- Tiles run in a process pool of `min(runtime.workers, CPU count)` workers. Workers are spawned, not forked, and are killed if the parent dies.
- A tile with no points after cropping produces no file.

**Statistics.** For each tile, the job counts points, points inside the AOI (not the halo) and points whose class changed. It also builds class histograms before (`OrigClassification`) and after, both over the whole crop and inside the AOI. These are summed into `class_histogram.json` along with the rule parameters. On Kaiapoi (24 tiles, 36,962,597 points in the crop), 1,289,402 points were reclassified. Class 6 inside the AOI rose from 3,268,891 to 4,501,732 points.

### Inputs and outputs

- **Read:**
  - lock entries `dem` (required), `dsm` (optional), `imagery` (optional), `lidar` (required) and `buildings` (required);
  - their cached files or remote COG/JPEG 2000 assets;
  - the AOI and halo.
- **Written** to `work/prepare/<fp16>/`:
  - `dem_1m.tif`, `dsm_1m.tif`: Float32 COGs, LZW, nodata −9999, compound processing CRS, 1 m grid aligned to whole metres. The DSM is written only when a DSM source is locked;
  - `ortho.tif`: 3-band RGB JPEG COG at 0.16 m with internal overviews, horizontal CRS;
  - `footprints_buffered.fgb`: FlatGeobuf of buffered Overture footprints, attribute `cls`;
  - `lidar/<tile>.laz`: cropped, reclassified LAZ with the extra dimension `HeightAboveGround` (float32);
  - `class_histogram.json`: summed histograms (`before_aoi`, `after_aoi`, `before_all`, `after_all`), counts and the rule;
  - `_stage.json` (outputs: file names, bounds, nodata shares, ortho size and network bytes, tile list, point counts) and `_steps/` (per-step records for resume).
- Temporary files: `.mosaic.vrt`, `.windows/`, `*.footprints.fgb`, `*.src.la[sz]`. Each is removed when its step finishes.

### Limitations

- **A wrong CRS in a descriptor is not always caught.** Sources in another projection or height system are converted, using the CRS that the file or the descriptor states. If that is wrong, so are the heights.
- **Resampling to 1 m.** The 0.5 m Swiss and Luxembourg DEMs/DSMs are resampled to 1 m bilinearly, not averaged.
- **Fixed ortho resolution.** The ortho is always 0.16 m. Sources coarser than that are upsampled: Northland rural's imagery is 0.3 m. For the 0.075 m and 0.1 m sources, `-ovr AUTO` reads the nearest overview, not an exact 4× overview.
- **Ortho has no QA gate.** No nodata check is made on the ortho. Only the resolve-time coverage gate applies.
- **Imagery needs the network.** Window-read imagery and DEM/DSM COGs make `prepare` depend on the network unless a `local_file` override supplies them. Reading the ACT orthophoto takes about 25 of the 40 minutes of Luxembourg's prepare ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)).
- **Narrow reclassification.** Only points inside Overture footprints (+0.5 m) are moved to class 6. Building points outside footprints keep their survey class, and class 1 points inside footprints at 2 m HAG or less are not changed. HAG uses the 1 m DEM value at each point.
- **Overture footprints only.** The footprints come from the `buildings` role (Overture) even when official 3D buildings are locked.
- **Memory.** Peak memory is dominated by the parallel LiDAR workers and, in Luxembourg, by the JPEG 2000 windows: 5.9 GB for prepare there. The worker count is fixed by config, not derived from a memory budget ([ADR 0028](decisions/0028-m10-larger-aois.md)).

### Implementation

- `three_dgeo_tiles/prepare/stage.py:PrepareStage.run`: runs the four step groups, applies the nodata gate, sums the histograms and writes `class_histogram.json`.
- `three_dgeo_tiles/prepare/stage.py:NodataError`: raised when nodata in the AOI exceeds `nodata_max_share`.
- `three_dgeo_tiles/prepare/gdalenv.py:data_sources`: gives the cached path or `/vsicurl/` URL of each data asset.
- `three_dgeo_tiles/prepare/gdalenv.py:remote_reads`, `network_bytes`: GDAL HTTP options and download statistics.
- `three_dgeo_tiles/prepare/rasters.py:aligned_bounds`: pads a box and rounds it outward to a multiple of the pixel size.
- `three_dgeo_tiles/prepare/rasters.py:warp_elevation`: mosaics and warps elevation sources into a Float32 COG tagged with the compound CRS.
- `three_dgeo_tiles/prepare/rasters.py:nodata_share`: the nodata share of pixels centred inside a polygon.
- `three_dgeo_tiles/prepare/ortho.py:mosaic_ortho`: builds the 3-band VRT, then a single overview-aware warp or the windowed JPEG 2000 path.
- `three_dgeo_tiles/prepare/ortho.py:window_boxes`, `_windowed`, `_warp_window`: cut the extent into windows, warp them in parallel processes and join them into a COG.
- `three_dgeo_tiles/prepare/lidar.py:lidar_inputs`: lists (source, zip member) pairs, honouring `query.members`.
- `three_dgeo_tiles/prepare/lidar.py:assigned_srs`: builds the compound SRS for `assign_crs` sources.
- `three_dgeo_tiles/prepare/lidar.py:laz_name`: names the output tile.
- `three_dgeo_tiles/prepare/lidar.py:pipeline_stages`, `where_clause`: build the PDAL stage list and the overlay condition.
- `three_dgeo_tiles/prepare/lidar.py:tile_footprints`: writes the footprint subset for a tile's bounds.
- `three_dgeo_tiles/prepare/deck_surface.py:tile_surface`, `merge`, `write_surface`: the surface bridge decks are measured on.
- `three_dgeo_tiles/prepare/tall.py:TopFinder`, `restore_tops`: look for buildings whose top is in the noise classes while the tiles are prepared, then take those tops back, once per building over all its tiles (`building_top` decides).
- `three_dgeo_tiles/prepare/lidar.py:reclassify_tile`: the worker. Unzips if needed, runs the pipeline (streaming in 1 M-point chunks where possible) and returns counts and histograms.
- `three_dgeo_tiles/pipeline/runner.py:Workspace.step`, `Workspace.parallel_steps`, `atomic_output`: resumable steps, the spawned worker pool, and atomic file output.

## 3. Features

### Method

`features` converts the Overture extracts in the lock into canonical GeoParquet files, one per feature class, in the processing CRS. It has no upstream stage. Its fingerprint covers the lock entries of roles `buildings`, `transport`, `water`, `land_use`, `land_cover` and `infrastructure`, the `features` config section and the algorithm version, currently `"7"`. Changes to `prepare` therefore do not invalidate it ([ADR 0014](decisions/0014-m4-stage-runner-prepare-features.md), decision 3).

| Parameter | Value | Meaning |
|---|---|---|
| `features.min_building_area_m2` | 4.0 | buildings smaller than this after repair are dropped and listed in `drops.json` |
| `features.leave_out_route_flags` | `is_abandoned`, `is_indoor`, `is_under_construction` | stretches of roads, paths and railways with one of these Overture flags are left out (ADR 0152); an empty list draws everything |

#### Reading Overture

Each extract is read with DuckDB (`spatial` extension, `geometry_always_xy`). Every column except `bbox` is kept, the rows are ordered by `id`, and the geometry is taken as WKB and transformed from CRS84 to the region's horizontal CRS. Field names are those of the pinned release, whose Overture schema version is recorded in the lock.

#### Per-class processing (buildings, transport, water)

For each of the three required classes:

1. **Clip.** Keep records whose projected geometry intersects the AOI plus halo.
2. **Map** the record to the canonical columns (see the schemas below).
   - Every row gets `feature_id = <prefix>:overture:<Overture id>`. The prefix is `bldg` for buildings, `road` or `rail` for transport (`rail` when the subtype is `rail`, [ADR 0024](decisions/0024-m10-railway.md)), and `water` for water.
   - Every row also gets `source_provider: overture`, `source_dataset` (the dataset of the record's first `sources` entry), `source_record_id`, and `source_release` (the lock's Overture release).
   - `source_properties` holds the whole original record without geometry, as canonical JSON (sorted keys, compact).
   - `licence_refs` is the lock source ID of the theme (for example `["overture.buildings"]`, JSON). Later stages add the sources they use (§11, *Licence provenance*). The record's own upstream licences (the `license` of each `sources` entry, for example Esri's CC BY 4.0 building records) stay in `source_properties`.
3. **Repair.**
   - An invalid geometry is passed through `shapely.make_valid`. Only the parts of the class's geometry kind are kept: polygons for buildings, lines for transport, and for water the kind of the original geometry (polygon or line).
   - Several kept parts become a Multi geometry. If no part of the right kind is left, the feature is dropped with reason `empty after repair`.
   - `repaired` is true if the geometry was invalid or became a Multi geometry of kept parts.
4. **Measure.**
   - **Buildings** get `area_m2`. Those under 4 m² are dropped with reason `area below minimum` and their area.
   - **Transport** gets `length_m`.
   - **Water** gets `geometry_kind` (`polygon` or `line`) and the matching `area_m2` or `length_m`. Streams and drains are kept as lines.
5. **Write.**
   - Rows are sorted by `feature_id` and cast to the exact Arrow schema.
   - The files are written as zstd Parquet with statistics, plus minimal GeoParquet 1.1 metadata built by the stage itself: WKB encoding, geometry types, PROJJSON of the region CRS, bbox. Because the stage builds this metadata, no library version strings get in, and two runs are byte-identical.
   - Each file is then read back and checked against the schema: column names, order and types, non-null columns, `feature_id` sorted and unique, and GeoParquet metadata naming the region CRS.

#### Transport attributes

- `feature_type` is the Overture subtype (`road` or `rail`). `class` and `subclass` come from Overture.
- `road_surface` and `width_m` are the first `value` of `road_surface` and `width_rules`. `level` is the first value of `level_rules`.
- `is_bridge` and `is_tunnel` are true if the flag appears anywhere in the segment's `road_flags` or `rail_flags`. Overture keeps rail flags in `rail_flags`. Before this was read, rail tunnels such as Auckland's City Rail Link were draped on the surface ([ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 22).
- `linear_ranges` partitions the segment's length fraction [0, 1] into ranges with a constant `level` and set of flags:
  1. Cut [0, 1] at every `between` bound of the level rules and of the flag rules.
  2. Assign each piece the level rule and the flag rules that cover its midpoint. The level defaults to 0 and the flags to none.
  3. Merge equal neighbours.

  The result is stored as compact JSON `[{"from","to","level","flags"}]` and is used for bridges and tunnels on part of a segment ([ADR 0020](decisions/0020-m10-delivery-and-bridges.md)).

#### Land polygons and car parks

If the lock has any of the optional roles `land_use`, `land_cover` (Overture `base/land`) or `infrastructure`, their records are merged into `land.parquet`, with `feature_id = land:overture:<id>` and `theme_type` set to the Overture type ([ADR 0033](decisions/0033-m10-procedural-ground.md)).

- Records are clipped to the halo and repaired as polygons.
- Points and lines, such as single trees and tree rows, are skipped silently. They are not ground cover.
- An infrastructure record is kept only as a ground-level car park (`parking_class`). Its class must be `parking` or `parking_space`, and it is dropped in any of these cases:
  - `level` is set and not 0;
  - the OSM `parking` tag is `multi-storey`, `underground`, `rooftop`, `carports` or `garage_boxes`, or the `location` tag is `underground`;
  - `height` is over 3 m (a parking building).
- A car park on a loose surface (`gravel`, `unpaved`, `dirt`, `grass`, `ground`, `fine_gravel`, `compacted`, `grass_paver`) becomes `parking_unpaved`. A `parking_space` on such a surface is dropped.

`land.parquet` is internal input to the terrain texture and is not published.

#### Canonical schemas

All four files share these columns:

`feature_id`, `feature_type`, `name` (`names.primary`), `class`, `subtype`, `source_provider`, `source_dataset`, `source_record_id`, `source_release`, `source_properties`, `licence_refs`, `repaired`, `geometry` (WKB).

`feature_id`, `feature_type`, `source_provider`, `source_record_id` and `geometry` are non-null.

| File | Extra columns |
|---|---|
| `buildings.parquet` | `height_m`, `min_height_m`, `num_floors` (int32), `roof_shape`, `roof_height_m`, `has_parts`, `is_underground`, `area_m2` |
| `transport.parquet` | `subclass`, `road_surface`, `width_m`, `is_bridge`, `is_tunnel`, `level` (int32), `linear_ranges`, `length_m` |
| `water.parquet` | `is_intermittent`, `is_salt`, `geometry_kind`, `area_m2`, `length_m` |
| `land.parquet` | `theme_type`, `area_m2` |

Allowed geometry types:

- buildings and land: Polygon and MultiPolygon;
- transport: LineString and MultiLineString;
- water: both.

The companion-only columns of plan §5.6 (tile ids, derived heights, style choices) are added by later stages.

### Inputs and outputs

- **Read:**
  - lock entries `buildings`, `transport` and `water` (all required; each must be an Overture extract with the Overture field names);
  - `land_use`, `land_cover` and `infrastructure` (optional);
  - the AOI and halo.
- **Written** to `work/features/<fp16>/`:
  - `buildings.parquet`, `transport.parquet`, `water.parquet`: GeoParquet 1.1, zstd, WKB in the region CRS, sorted by `feature_id`;
  - `land.parquet`: only when a land role is locked;
  - `drops.json`: the dropped features as `{feature_id, reason[, area_m2]}`, sorted by `feature_id`;
  - `_stage.json`: per-class count and Overture release, and `route_flags`: the segments and metres left out for each feature type and flag, the segments kept whole because only their middle is flagged, and the disused railway drawn.

On Kaiapoi (M4): 5,034 buildings (2 dropped under 4 m²), 1,192 transport segments, 30 water features.

### Limitations

- **Overture only.** The stage reads the Overture schema. Replacing a source with a `local_file` works only if the file has the same columns, and `source_release` is then empty, because the lock version has no `release`.
- **Halo, not AOI.** Features are kept if they intersect the halo. They are not clipped, so long segments and large polygons extend beyond it.
- **Minimal repair.** Repair only runs on invalid geometries. Valid but degenerate shapes, such as slivers or self-touching rings that are valid, pass unchanged.
- **First value only.** Transport `width_m`, `road_surface` and `level` take the first rule value only. Parts of a segment with other values are reflected only in `linear_ranges` (level and flags).
- **Route flags (ADR 0152).** A stretch flagged as abandoned, under construction or indoor is left out: a wholly flagged segment is dropped (`drops.json`, reason `route flag`), and one flagged at an end is cut to the rest under the same `feature_id`. A segment flagged only in its middle is kept whole, and a disused railway is drawn. A street that has opened since the map was edited is left out until the map catches up.
- **Silent land drops.** Land features with no polygon part and skipped infrastructure records are not written to `drops.json`.
- **Building parts unused.** `has_parts` is carried over, but Overture `building_part` records are not read.

### Implementation

- `three_dgeo_tiles/features/stage.py:FeaturesStage.run`: per-class clip, map, repair, measure, sort, write and schema check; writes `drops.json`.
- `three_dgeo_tiles/features/stage.py:keep_parts`: `make_valid` and keeping the parts of the wanted kind.
- `three_dgeo_tiles/features/stage.py:map_building`, `map_segment`, `map_water`, `map_land`: Overture record to canonical row.
- `three_dgeo_tiles/features/stage.py:segment_flags`: combines `road_flags` and `rail_flags`.
- `three_dgeo_tiles/features/stage.py:parking_class`: the ground-level car-park filter and its class.
- `three_dgeo_tiles/features/stage.py:_land_rows`: merges the optional land roles into `land.parquet` rows.
- `three_dgeo_tiles/features/stage.py:_to_arrow`, `geo_metadata`, `_write`: exact Arrow schema, deterministic GeoParquet 1.1 metadata, and zstd Parquet output.
- `three_dgeo_tiles/features/overture.py:read_records`: DuckDB read of an extract into records with projected shapely geometry.
- `three_dgeo_tiles/features/overture.py:linear_ranges`: partitions a segment into ranges of constant level and flags.
- `three_dgeo_tiles/features/overture.py:first_value`, `flags`: helpers for Overture rule lists.
- `three_dgeo_tiles/features/overture.py:source_properties`, `licences`, `primary_dataset`, `primary_name`: provenance and name fields.
- `three_dgeo_tiles/features/schema.py:SCHEMAS`, `arrow_schema`: the canonical column schemas.
- `three_dgeo_tiles/features/schema.py:check_file`: validates a written file against its schema.

## 4. Terrain

The `terrain` stage turns the prepared 1 m DEM into a quadtree of textured, skirted triangle meshes at four levels (L0–L3). Each mesh is one GLB tile holding a single feature. The texture is generated per cell: a procedural ground texture built from OSM land classes, with the orthophoto used only as colour evidence. The stage also checks the leaf meshes against LiDAR ground points, independently of the DEM. Draped layers (transport, water, barriers) are placed against the L3 meshes this stage writes, so terrain is upstream of them.

Its fingerprint includes `config/pipeline.yml` key `terrain`, the `gltf` encoding (ADR 0026), and only the `ground` section of the style profile (`style_sections = ("ground",)`). `extra_fingerprint` adds the versions of contact shadows and ground detail where the style uses them (ADR 0110), and the settings for measured street widths from the `road` section where the ground model is fine enough to measure them (ADR 0128). Changes to other parts of a style do not rebuild the terrain mesh, which every draped layer depends on.

### Method

#### 4.1 Cells, node grid and levels

Every grid cell, at every level, that intersects the AOI becomes one tile. Each cell is a resumable step that runs in a spawned worker process (`Workspace.parallel_steps`). With the NZ grid (`config/tiling/nztm-quadtree.yml`), cells are 2048, 1024, 512 and 256 m at L0–L3. Grids for other regions come from their region profile ([ADR 0039](decisions/0039-region-profiles.md)).

For each cell `[x0, x1) × [y0, y1)`:

1. The stage reads a DEM window covering the cell plus two pixels on each side. Pixels that are nodata or not finite are filled with the nearest valid value (Euclidean distance transform). These filled heights only shape triangles that the AOI clip later removes.
2. The stage samples the DEM bilinearly at an `n × n` node grid, with `n = grid_nodes = 257`. The spacing is `(x1 − x0) / 256`: 8, 4, 2 and 1 m at L0–L3. Row 0 is the north edge and column 0 the west edge. Neighbouring cells sample identical positions along a shared edge, so their edge heights agree.

At L3 the nodes fall on whole metres, which are DEM pixel edges, so each node averages four DEM pixels. The DEM is deliberately not shifted, so that the other stages keep the unsmoothed DEM ([ADR 0015](decisions/0015-m5-terrain.md) item 1).

#### 4.2 RTIN mesh (Martini)

The node grid is meshed with pymartini 0.6.0 (`Martini(257).create_tile(z).get_mesh(max_error)`), a right-triangulated irregular network (RTIN). pymartini returns vertices in grid units `(col, row)`. Because row 0 is north, its triangles are counter-clockwise viewed from above ([ADR 0007](decisions/0007-terrain.md)).

| Parameter | Value | Meaning |
|---|---|---|
| `terrain.grid_nodes` | 257 | Nodes per cell side (a power of two plus one, as RTIN requires) |
| `terrain.martini_max_error_m` | L0 4.0, L1 1.5, L2 0.5, L3 0.15 | pymartini simplification tolerance against the nodes |

`max_error` controls simplification against the node grid only. The error published as `geometricError` is measured separately (4.4).

#### 4.3 Lowering coarse levels under road and water corridors (ADR 0030)

Roads and water are draped on the leaf (L3) terrain. A viewer shows coarser tiles until the screen-space error rule asks for the leaf, and a coarse mesh can lie above a road draped on L3. For every non-leaf tile (L0–L2), the stage therefore lowers the mesh inside surface corridors until it is not above the DEM there ([ADR 0030](decisions/0030-m10-terrain-under-roads.md)).

- **Corridors** (`corridors`): every line in the features stage's `transport.parquet`, buffered by `road_buffer_m`, and every polygon or line in `water.parquet`, buffered by `water_buffer_m`, all unioned. The buffers are fixed widths, not style widths, so the terrain fingerprint does not depend on the style. 8 m covers the widest road class (a 14 m motorway) with a margin. Only geometry within the AOI buffered by the larger width is used. Per cell, the union is clipped to the cell box buffered by 2 m.
- **Ceiling:** the valid DEM pixels whose cells touch the corridor (`geometry_mask(..., all_touched=True)`), at the pixel centres, with the DEM value as ceiling.
- **Lowering** (`lower_to_ceiling`): the mesh is interpolated linearly at the ceiling points, which are located in their triangles once with matplotlib's `TrapezoidMapTriFinder`. Each pass finds, for every triangle, the largest excess of the mesh over the ceiling among its points, and lowers each vertex by the largest such excess over all triangles that share it. Passes stop when the largest excess is at most 0.1 mm, or after 4 passes.
- **Why the DEM is enough:** roads and water lie at max(DEM, L3) plus their drape offset (ADR 0017), so a coarse mesh at or below the DEM in the corridor is below them.
- The leaf level is never lowered. The largest lowering per tile goes into the step result (`lowered_max_m`).

| Parameter | Value | Meaning |
|---|---|---|
| `terrain.under_surfaces.enabled` | true | Lowering on or off |
| `terrain.under_surfaces.road_buffer_m` | 8.0 | Buffer about every transport line |
| `terrain.under_surfaces.water_buffer_m` | 5.0 | Buffer about every water polygon or line |
| passes (code) | 4 | Maximum lowering passes |

#### 4.4 Measured geometric error

After any lowering, the stage measures each tile's error against the DEM: the maximum `|mesh − DEM|` at the centres of valid DEM pixels inside AOI ∩ cell (`all_touched=False`). The mesh is sampled with `MeshSampler`, linear interpolation on its triangles. Areas the clip will remove do not count ([ADR 0015](decisions/0015-m5-terrain.md) item 2). Where lowering happened, the measured error includes it, so lowered tiles refine sooner in the viewer (ADR 0030 item 3).

After all cells are built, `used_errors` sets each tile's `geometricError` to its measured value. Levels are processed deepest first, and a parent whose value is below one of its children is raised to the child's, because 3D Tiles requires parent ≥ child. Leaves keep their measured value; it is never set to 0. The terrain layer root has no content. Its `geometricError` is the product root value, 1000 (`ROOT_GEOMETRIC_ERROR`), so viewers always refine past it. The plan's value, 2 × the largest L0 error, is kept in the layer tileset's `extras.measured_root_error` ([ADR 0015](decisions/0015-m5-terrain.md) item 3). The layer refines with `REPLACE`.

#### 4.5 Exact AOI clip

`clip_to_polygon` clips the mesh to the AOI polygon exactly:

1. Triangles entirely inside the AOI are kept unchanged.
2. Each triangle that crosses the AOI boundary is intersected with the AOI polygon (shapely). The resulting polygons, holes included, are triangulated with mapbox_earcut 2.1.*. Z comes from the plane through the original triangle.
3. Every triangle is made counter-clockwise, triangles with area ≤ 1e-8 m² are dropped, and unused vertices are removed.

**Acceptance:** after all cells are built, the stage fails if any tile's 2D area differs from the area of AOI ∩ cell by more than 0.5% (`AREA_TOL = 0.005`).

#### 4.6 Skirts

`add_skirts` hides cracks between neighbouring tiles of different levels. It adds vertical walls below every triangle edge whose two vertices both lie on the cell boundary, within 1e-6 m. Edges on the AOI boundary get none. The edge direction is counter-clockwise around its triangle, so the walls face outward.

- **Depth:** `max(skirt_min_m, 2 × measured error)`, with `skirt_min_m = 1.0`. The measured error bounds the real crack size better than pymartini's `max_error` ([ADR 0015](decisions/0015-m5-terrain.md) item 4).

#### 4.7 Coordinates, UVs and encoding

- **Positions:** vertices go from projected metres plus orthometric height (NZTM + NZVD2016 in NZ) to the shared local ENU frame of the anchor, then to glTF axes (section 12). The anchor is the AOI centroid at H = 0 (`anchor_for`).
- **UVs:** an affine function of the projected x and y relative to the cell (`texcoords`): `u = (x − x0)/(x1 − x0)`, `v = (y1 − y)/(y1 − y0)`, origin top-left. Skirt vertices take the UVs of their top vertex's x and y.
- **Material:** unlit and textured. The sampler is LINEAR / LINEAR_MIPMAP_LINEAR and clamps to the edge. Without any texture source, an untextured unlit grey material (0.6, 0.6, 0.55) is used.
- **Encoding:** terrain positions stay FLOAT. Its texture coordinates must remain an exact affine function of the positions: the alignment check allows 0.01 texel, and quantization gave 0.0128 texel ([ADR 0026](decisions/0026-m10-glb-compression.md)). Meshopt compression follows the `gltf.meshopt` setting (true).
- **One feature per tile:** `feature_id = terrain:<tile id>`, `feature_type = terrain`. `source_provider` is the provider prefix of the locked DEM source id ([ADR 0040](decisions/0040-zurich-poc.md)) and `source_record_id` the source id. `lod = n/a`, `reconstruction_method = "pymartini RTIN"`, `synthetic_appearance = 0`.
- **Saved mesh:** the unclipped, unskirted RTIN mesh of each cell (after lowering) is saved for QA and for draped stages.

#### 4.8 Texture modes

`terrain.texture` selects the texture:

- `procedural` (default): the procedural ground texture of 4.9, used when the style profile has a `ground` section.
- `ortho`: the orthophoto mosaic cropped to the cell with `gdal.Warp` (cubic resampling, overviews `AUTO`). Pixels outside the AOI or without data become neutral grey (128, 128, 120). This mode is also used when the style has no `ground` section and an ortho is available.

Both modes give `texture_px` × `texture_px` images: 1024 px at L0–L2 and 2048 px at L3. That is 2, 1, 0.5 and 0.125 m per pixel. Images are encoded as baseline JPEG at quality 85 (Pillow, `optimize=True`, no metadata).

#### 4.9 Procedural ground texture (ADR 0033)

The orthophoto draped on terrain shows "flat cars", tree shadows and building layover. The procedural texture keeps the ortho's local colour but draws the ground from land classes ([ADR 0033](decisions/0033-m10-procedural-ground.md)). All parameters come from the style's `ground` section. The values below are from `styles/default.json`.

**Inputs prepared once per build** (`ground_inputs`, `car_park_bays`):

- **Land shapes:** each record of the features stage's `land.parquet` (Overture `base/land_use`, `base/land` and the car-park classes of `base/infrastructure`) is given a material by `ground.land`: `by_class` on the OSM class first, then `by_subtype`. Records with neither mapped are ignored. Water polygons from `water.parquet` get material `water`. Shapes are clipped to the AOI buffered by `mask_road_m` + 50 m.
- **Evidence mask:** building footprints buffered by `mask_footprint_m`, transport lines buffered by `mask_road_m`, water polygons, and water lines buffered by 3 m (a code constant), all unioned.

**Per cell** (`cell_ground`):

1. **Evidence grid.** The resolution is `max(evidence_res_m, cell pixel size)`: 0.5 m at L3 and L2, 1 m at L1, 2 m at L0. The grid covers the cell plus a margin of `3 × fill_sigma_m` (36 m), rounded up to whole grid pixels. The ortho is read onto it with average resampling. Pixels count as valid where the ortho has data and lies inside the AOI.
2. **Masks.** Valid pixels are removed:
   - under the evidence mask (buildings, roads, water);
   - where the nDSM (DSM − DEM, both resampled bilinearly to the grid) is above `ndsm_mask_m`, grown by `ndsm_grow_m`: roofs and trees;
   - in a layover band around structures taller than `layover_min_m`. Its width is `layover_ratio` × the 95th percentile of their heights in the window, at most `layover_max_m`;
   - in shadow: luminance below `shadow_ratio` × the luminance blurred with σ = `fill_sigma_m` over the valid pixels;
   - on strongly blue pixels, where blue exceeds max(red, green) by at least `blue_max` (pools, tarpaulins, blue roofs the masks missed).
3. **Evidence layers** (`evidence_layers`). Each blur is a normalised Gaussian over the remaining valid pixels: the blurred colour divided by the blurred valid share, at three scales.
   - **Coarse colour:** σ = `evidence_sigma_m`. Where under 25% of the local neighbourhood is valid, it blends linearly towards the wide blur (σ = `fill_sigma_m`).
   - **Fine colour:** σ = `green_sigma_m`, blended the same way towards the coarse colour.
   - **Trust:** `clip(max(w_coarse, w_wide) / 0.05, 0, 1)`, where `w` is the blurred valid share. With no evidence nearby, trust is 0 and the material colour is used.
   - **Greenness:** the excess-green index `(2G − R − B) / (R + G + B)` of the fine colour.

   The layers are then resampled bilinearly to the texture's pixel centres.
4. **Class raster** (`class_raster`). Land shapes are rasterised in `ground.priority` order, later entries painting over earlier ones. The default order is garden, pasture, paved, grass, bare, woodland, gravel, sand, wetland, asphalt, water. So a park inside a residential area is grass, car parks are above every land use, and water is on top. Pixels with no shape are `auto`.
5. **Split materials.** `auto` and `garden` pixels are split by greenness. The green share is `g = clip((exg − green_threshold) / (2 × green_soft) + 0.5, 0, 1)`. `auto` blends pasture (g) with bare (1 − g), and `garden` blends grass with paved, which separates lawns from driveways.
6. **Synthesis** (`synthesise`). For each material:
   - the observed colour is `fine × detail + coarse × (1 − detail)`;
   - the colour is `base × (1 − e) + observed × e`, with `e = evidence × trust` and `base` the material colour;
   - the colour is multiplied by `(1 + noise)`, where the noise is fractal value noise (`fbm_grid`). Its octaves are `[wavelength_m, amplitude]` pairs, evaluated at world coordinates of the pixel centres in float64. Lattice values come from a 64-bit multiply-xorshift hash seeded by `ground.seed` + the material index (octave seed `seed × 7919 + k`), interpolated with smoothstep. Octaves with a wavelength under two pixels are left out to avoid aliasing.

   Because the noise is defined in world space, textures are seamless across tiles and levels. No wall clock or global random state is used.
7. **Canopy hillshade** (`hillshade`, [ADR 0047](decisions/0047-northland-rural-appearance.md)). The nDSM masks all evidence under canopy, so woodland seen from far away (beyond where the vegetation tiles load) was flat. Materials with `canopy_shade` add `canopy_shade × shade` to their noise term. `shade` is the Lambertian shading of the DSM, resampled bilinearly to the texture pixels, minus that of flat ground: 0 on flat ground, positive on slopes facing the sun. The sun is fixed at azimuth 0° (north, for the southern hemisphere) and 40° altitude.
8. **Bay lines** (4.10) are painted on top. The image is rounded and clipped to 8 bits.

| Parameter (`ground.`) | Default | Meaning |
|---|---|---|
| `seed` | 0 | Noise seed. The terrain does not use `global_seed`, so other style changes leave it alone (ADR 0033 item 6) |
| `evidence_res_m` | 0.5 | Finest evidence grid |
| `evidence_sigma_m` | 4.0 | Coarse colour blur |
| `fill_sigma_m` | 12.0 | Wide blur for gaps; shadow reference; margin = 3σ |
| `green_sigma_m` | 1.5 | Fine colour and greenness blur |
| `green_threshold`, `green_soft` | 0.04, 0.03 | Excess-green split point and soft width |
| `shadow_ratio` | 0.7 | Shadow: darker than 0.7 × surroundings |
| `blue_max` | 18 | Blue excess (8-bit) that masks a pixel |
| `mask_footprint_m` | 1.5 | Footprint buffer in the evidence mask |
| `mask_road_m` | 4.0 | Road buffer in the evidence mask |
| `ndsm_mask_m`, `ndsm_grow_m` | 1.5, 1.0 | Above-ground threshold and growth |
| `layover_min_m`, `layover_ratio`, `layover_max_m` | 15.0, 0.2, 25.0 | Layover band around tall structures |

Materials in `styles/default.json` (colour, evidence weight, detail, noise octaves as wavelength m / amplitude):

| Material | Colour | `evidence` | `detail` | `noise` | `canopy_shade` |
|---|---|---|---|---|---|
| grass | `#6f8a4a` | 0.9 | 0.6 | 6/0.06, 1.5/0.05, 0.4/0.06, 0.12/0.05 | – |
| pasture | `#7f8c52` | 0.9 | 0.5 | 20/0.06, 4/0.05, 0.8/0.04, 0.2/0.04 | – |
| paved | `#8a8781` | 0.8 | 0.3 | 8/0.04, 1/0.03, 0.15/0.06 | – |
| asphalt | `#4a4b4d` | 0.5 | 0.1 | 6/0.04, 0.8/0.03, 0.12/0.05 | – |
| bare | `#8a7a62` | 0.9 | 0.5 | 5/0.08, 0.8/0.06, 0.15/0.06 | – |
| woodland | `#4a5a34` | 0.8 | 0.5 | 8/0.1, 3/0.1, 0.6/0.08, 0.15/0.05 | 0.8 |
| wetland | `#5f6b4a` | 0.8 | 0.5 | 10/0.08, 1/0.06 | 0.4 |
| sand | `#c9b88f` | 0.8 | 0.4 | 4/0.04, 0.3/0.04 | – |
| gravel | `#8f8b84` | 0.8 | 0.4 | 2/0.05, 0.25/0.08, 0.08/0.06 | – |
| water | `#3d4a4e` | 0.6 | 0.0 | 10/0.03 | – |

`garden` and `auto` have no entry of their own: they always resolve to their split pair. The `land` mapping sends, for example, park, pitch, cemetery and golf classes to grass; meadow, farmland and orchard to pasture; residential, school and hospital to garden; industrial, commercial and retail to paved; parking and parking_space to asphalt; parking_unpaved, railway and quarry to gravel; and forest, wood, scrub and heath to woodland. The full table is in `styles/default.json`.

**Other styles.** `canterbury.json` has the same `ground` section as the default. `switzerland.json` and `luxembourg.json` differ only in woodland and wetland: they have no `canopy_shade`, and woodland drops the 8 m noise octave ([ADR 0047](decisions/0047-northland-rural-appearance.md)). `amazon.json` (0.3.0) adds a thirteenth material, `wet_bank` (`#4f5a36`, evidence 0.35, detail 0.3; after wetland in the priority order), for the `wet_bank` land polygons that the features stage makes along water where a site turns on `features.worldcover_water` (ADR 0097 amendment): land within 30 m of water and WorldCover herbaceous wetland. A style without `wet_bank` in its priority list draws nothing with it.

#### 4.10 Car-park bay lines (ADR 0036)

Car parks are land classes `parking` and `parking_space` (from Overture `base/infrastructure`) and are painted with the `asphalt` material. White bay lines are added to the texture, with no geometry or features ([ADR 0036](decisions/0036-m10-car-parks.md)). The lines are computed once per build (`bay_lines`) for car parks within 50 m of the AOI, sorted by feature id.

- **Mapped bays** (`regular_spaces`): each `parking_space` polygon is replaced by its minimum rotated rectangle, long side `a`, short side `b`.
  - If `a ≤ 6.7 m` (`MAX_SPACE_M`), it is one bay.
  - If it is longer and `b ≤ 3.6 m` (`ROW_MIN_W_M`), it is split end to end into `ceil(a / 6.0)` pieces (`SPLIT_M`).
  - Otherwise it is a row, split into `round(a / bay_w_m)` bays.
  - If `b > 6.7 m`, it is also split across into `ceil(b / 6.0)`.

  The outline of each rectangle is buffered to `line_width_m` with mitred joins.
- **Procedural bays** (`procedural_bays`): for each `parking` polygon of at least `min_area_m2` with no mapped bay intersecting it.
  - The lot is rotated so the long side of its minimum rotated rectangle is horizontal.
  - Rows are laid out from one side: a single row first, then an aisle, then double rows back to back, each followed by an aisle.
  - Separator lines are placed every `bay_w_m`, `bay_d_m` long. A line is kept only if it lies wholly inside the lot shrunk by `edge_m` and outside buildings buffered by `obstacle_m`.
  - A row needs at least two lines. Lines are buffered to `line_width_m` with flat caps.
- **Painting** (`paint`): lines are drawn only in cells whose texture pixel is at most `max_px_m`. With the default sizes that is L3 only (0.125 m per pixel). Each texture pixel is blended towards `colour` by its coverage, rasterised at 3 × 3 supersampling, times `opacity`.

| Parameter (`ground.parking.`) | Default | Meaning |
|---|---|---|
| `colour`, `opacity` | `#e8e6df`, 0.85 | Line colour and blend weight |
| `line_width_m` | 0.12 | Line width |
| `bay_w_m`, `bay_d_m` | 2.5, 5.0 | Procedural bay width and depth; row split width |
| `aisle_m` | 6.0 | Aisle between rows |
| `edge_m` | 0.5 | Clearance from the lot edge |
| `obstacle_m` | 1.0 | Building buffer |
| `min_area_m2` | 300 | Smallest lot that gets procedural bays |
| `max_px_m` | 0.25 | Coarsest texture that shows lines |

#### 4.11 Terrain QA computed in the stage

After the tiles are built, the stage writes `terrain_qa.json`.

**LiDAR ground check** (`lidar_residuals`, `summarise_residuals`):
- Class-2 points are read with PDAL 2.10.* (`readers.las` + `filters.range` on `Classification[2:2]`) from the prepared LiDAR tiles. Only points inside the AOI are kept.
- For each point, the residual is mesh − point, using the saved unclipped L3 mesh of its cell. Points with no mesh are counted as `points_outside_mesh`.
- RMSE and bias are exact sums. P50/P95/P99 of |residual| come from a 1 mm histogram up to 5 m, each reported as the upper edge of its bin, so they are conservative.
- Following [ADR 0043](decisions/0043-terrain-qa-outliers.md), points more than `outlier_m` from the mesh are counted apart. `rmse_within_m` and `p95_within_m` cover the points within `outlier_m`, and `outlier_share` is the share beyond it.
- The five cells (with at least 100 points) with the largest RMSE and the five with the largest outlier share are listed.
- `pass` requires all three: `rmse_within_m ≤ rmse_m`, `p95_within_m ≤ p95_m` and `outlier_share ≤ outlier_share_max`.
- The reason for the outlier split: where the DEM leaves out built ground that the LiDAR classes as ground, such as raised plazas and terraces in Zurich, a few points far off the mesh dominated the RMSE. The mesh was good there.

| Parameter (`terrain.qa.`) | Value | Meaning |
|---|---|---|
| `rmse_m` | 0.15 | RMSE limit over points within `outlier_m` |
| `p95_m` | 0.35 | P95 limit over points within `outlier_m` |
| `outlier_m` | 1.0 | Distance that separates outliers |
| `outlier_share_max` | 0.01 | Largest allowed outlier share |

**Anchor check** (`anchor_check`): at the anchor, the stage records the L3 mesh height, the bilinear DEM height, the geoid separation N, and the mesh height converted to ellipsoidal height. `h − H_dem` should equal N. The QA report turns `|(h − H_dem) − N|` into the `vertical.anchor` row with a 0.15 m limit. It also turns the LiDAR figures into rows `terrain.rmse`, `terrain.p95` and `terrain.outliers`, which gate publishing (section 11).

**Per level** the stage records:
- tile count;
- maximum and median measured error;
- triangles;
- maximum and total GLB bytes;
- `lowered_max_m`, and `lowered_tiles` (ADR 0030).

**Texture** records the mode. In procedural mode it also records the medians over L3 tiles of:
- `evidence_share`: the share of in-AOI ortho pixels left as evidence after masking;
- `classified_share`: the share of texture pixels with a land class other than `auto`.

**Ortho-on-terrain alignment** (`terrain/align.py`) is not run by the stage. `scripts/evidence_terrain.py` and the integration test call it on a build made with `texture: ortho`. It reads the L3 GLBs back, converts positions to projected coordinates, and fits an affine projected → UV map (its residual must be under 0.01 texel). It then measures, at 20 road points (Overture primary to residential roads, excluding bridges and tunnels), the offset of the road surface in the texture from the Overture centreline:
- cross-road colour profiles at 0.125 m steps are combined by median over 12 m of road;
- the road surface ends where the colour leaves the centre colour by more than 28 RGB units for at least 0.5 m.

The criteria are in [ADR 0015](decisions/0015-m5-terrain.md) item 9.

### Inputs and outputs

Paths are relative to the stage directories under `work/<stage>/<fp16>/`.

**Inputs**
- `prepare`:
  - `dem_1m.tif`: the 1 m DEM, orthometric heights;
  - `dsm_1m.tif`: optional, for the nDSM mask and the canopy hillshade;
  - `ortho.tif`: the orthophoto mosaic, optional;
  - `lidar/*`: the prepared LiDAR tiles, for the QA check.
- `features`:
  - `transport.parquet`, `water.parquet`: corridors and the evidence mask;
  - `buildings.parquet`: evidence mask and bay obstacles;
  - `land.parquet`: land use, land cover and car parks.
- Config: `config/pipeline.yml` key `terrain`, `gltf`; the grid from the region profile; style section `ground`.

**Outputs** (`work/terrain/<fp16>/`)
- `tiles/<level>/<ix>_<iy>.glb`: one GLB per cell. It holds one primitive with FLOAT positions, TEXCOORD_0, the feature-id attribute, an embedded JPEG, and the property table with one row.
- `tileset.json`: the terrain layer tileset (REPLACE, measured geometric errors, root 1000).
- `_mesh/<level>/<ix>_<iy>.npz`: the unclipped RTIN mesh of each cell, after lowering. It holds grid vertex indices, triangles, float32 heights, and the grid origin and step. The QA check reads it, and so do the draped stages, through the L3 terrain sampler in `three_dgeo_tiles/surfaces.py`.
- `terrain_qa.json`: thresholds, `lidar_ground`, `pass`, `anchor_check`, `levels`, `texture`, `anchor`.
- `_steps/*.json`: one record per finished cell and QA step, for resuming.

### Limitations

- **Smoothing and leaf error.** L3 nodes average four DEM pixels, and the RTIN tolerance is 0.15 m. The measured L3 error against the DEM is therefore well above 0.15 m: median 0.34 m and maximum 0.75 m in Kaiapoi ([ADR 0015](decisions/0015-m5-terrain.md)). The independent LiDAR check still passes there with RMSE 0.060 m.
- **The mesh follows the DEM.** Built ground that the DEM omits but the LiDAR classes as ground (plazas, ramps, terraces) shows up as outliers, not as mesh error. The outlier share limit (1%) is the only guard on it ([ADR 0043](decisions/0043-terrain-qa-outliers.md)).
- **Lowered coarse terrain.**
  - L0–L2 sit below the true ground inside corridors, by up to the lowering amount: up to 4.33 m at L0 in Kaiapoi, at the lowest DEM pixel in a corridor, such as a drain.
  - Corridors include every transport line, tunnels and bridges included, so more terrain is lowered than strictly needed.
  - The lowering stops after 4 passes, so a residual excess above 0.1 mm is possible in principle.
- **Gap filling.** DEM gaps inside the AOI are filled from the nearest valid pixel, which gives flat patches. The prepare stage limits nodata to 0.5% (`prepare.nodata_max_share`).
- **Skirts** are vertical walls of fixed depth per tile. They hide cracks but can show from low angles at tile edges.
- **Procedural texture.**
  - The texture is deliberately smooth. Small features not in OSM (paths across lawns, flowerbeds, driveway edges, pitch markings) appear only as soft colour changes or disappear.
  - Evidence is scarce in dense areas: the median evidence share was 0.12–0.13 in central Christchurch and Auckland ([ADR 0033](decisions/0033-m10-procedural-ground.md)).
  - The terrain stage is 5–10× slower than with the ortho texture.
  - Its quality depends on OSM land-use coverage and on how each style maps classes to materials.
- **Noise octaves at the configured sizes.** Octaves with a wavelength under two texture pixels are dropped. At L3 (0.125 m per pixel) that removes every octave under 0.25 m, so the 0.08–0.2 m octaves in the default materials never contribute.
- **Car parks.**
  - Procedural bay layouts are plausible, not real.
  - Angled and disabled bays, arrows and crossings are not drawn.
  - Lines appear only at L3.
  - A car park mapped over planted islands is asphalt there.
- **Canopy hillshade** uses one fixed sun (north, 40°), suited to the southern hemisphere. The Swiss and Luxembourg styles do not use it.
- **Fixed parameters.** The corridor widths and the 3 m water-line mask buffer do not follow the style's road and water widths.

### Implementation

- `three_dgeo_tiles/terrain/stage.py:TerrainStage`: the stage. It reads `terrain` config and the `ground` style section, prepares corridors and ground inputs, builds one job per cell, checks clip areas, sets geometric errors, writes `tileset.json` and `terrain_qa.json`.
- `three_dgeo_tiles/terrain/stage.py:terrain_cell`: builds one tile in a worker: DEM window, node grid, RTIN, lowering, error measurement, clip, skirts, ENU positions, texture and GLB, and saves the mesh `.npz`.
- `three_dgeo_tiles/terrain/stage.py:corridors`: the road and water corridor union for the ADR 0030 lowering.
- `three_dgeo_tiles/terrain/stage.py:ground_inputs`: land shapes with materials, and the evidence mask.
- `three_dgeo_tiles/terrain/stage.py:car_park_bays`: collects car parks and building obstacles and calls `bay_lines`.
- `three_dgeo_tiles/terrain/stage.py:used_errors`: raises parent errors so that parent ≥ child.
- `three_dgeo_tiles/terrain/stage.py:lidar_residuals`: residuals of the class-2 points of one LiDAR tile against the L3 meshes (histogram and sums, per cell).
- `three_dgeo_tiles/terrain/stage.py:summarise_residuals`: merges tiles into all-points and within-`outlier_m` statistics, and the worst cells.
- `three_dgeo_tiles/terrain/stage.py:terrain_qa_pass`: the ADR 0043 pass rule.
- `three_dgeo_tiles/terrain/stage.py:anchor_check`: mesh, DEM and ellipsoidal heights at the anchor.
- `three_dgeo_tiles/terrain/mesh.py:fill_nodata`: fills DEM gaps with the nearest valid value.
- `three_dgeo_tiles/terrain/mesh.py:sample_nodes`: bilinear sampling of the 257 × 257 node grid.
- `three_dgeo_tiles/terrain/mesh.py:martini_mesh`: the pymartini RTIN mesh in projected coordinates.
- `three_dgeo_tiles/terrain/mesh.py:MeshSampler`: linear interpolation on mesh triangles (NaN outside).
- `three_dgeo_tiles/terrain/mesh.py:lower_to_ceiling`: iterative lowering of a mesh below a ceiling at points.
- `three_dgeo_tiles/terrain/mesh.py:clip_to_polygon`: exact AOI clip with earcut re-triangulation.
- `three_dgeo_tiles/terrain/mesh.py:add_skirts`: outward vertical skirts on cell-boundary edges.
- `three_dgeo_tiles/terrain/mesh.py:texcoords`: UVs from projected x and y relative to the cell.
- `three_dgeo_tiles/terrain/ground.py:material_of`: maps an Overture land record to a material (class, then subtype).
- `three_dgeo_tiles/terrain/ground.py:class_raster`: rasterises materials in priority order.
- `three_dgeo_tiles/terrain/ground.py:evidence_layers`: shadow and blue masks, then normalised-Gaussian coarse, wide and fine colour, trust and excess green.
- `three_dgeo_tiles/terrain/ground.py:above_ground`: the nDSM and layover mask.
- `three_dgeo_tiles/terrain/ground.py:upsample`: bilinear resampling of the evidence layers to the texture.
- `three_dgeo_tiles/terrain/ground.py:fbm_grid`: world-space fractal value noise on a pixel grid (`value_noise`, `_hash01`).
- `three_dgeo_tiles/terrain/ground.py:hillshade`: DSM hillshade relative to flat ground (canopy shading).
- `three_dgeo_tiles/terrain/ground.py:synthesise`: combines materials, evidence, noise and shade into the RGB texture.
- `three_dgeo_tiles/terrain/ground.py:cell_ground`: the per-cell driver of the procedural texture and its QA numbers.
- `three_dgeo_tiles/terrain/parking.py:regular_spaces`: straightens and splits mapped parking spaces.
- `three_dgeo_tiles/terrain/parking.py:procedural_bays`: bay separator lines for a car park with no mapped bays.
- `three_dgeo_tiles/terrain/parking.py:bay_lines`: all bay-line polygons.
- `three_dgeo_tiles/terrain/parking.py:paint`: supersampled coverage blending of the lines into a texture.
- `three_dgeo_tiles/terrain/texture.py:cell_rgb`, `three_dgeo_tiles/terrain/texture.py:cell_image`: ortho crop by `gdal.Warp` with an in-AOI validity mask, and the ortho-mode texture.
- `three_dgeo_tiles/terrain/texture.py:encode_jpeg`: deterministic JPEG encoding.
- `three_dgeo_tiles/terrain/align.py:alignment_report`: ortho-on-terrain road alignment check (`road_points`, `TileTexture`, `road_extent`, `measure_point`), used by `scripts/evidence_terrain.py` and the integration test.
- `three_dgeo_tiles/tiles/tileset.py:layer_tileset`: writes the measured-error layer tileset with root 1000 and `extras.measured_root_error`.

## 5. Buildings

The `buildings` stage turns building footprints and the prepared LiDAR, DEM, DSM and orthophoto into the buildings layer: LoD2.2 models reconstructed with roofer where the point cloud supports it, LoD1 blocks where it does not, and, where the build has a source with role `buildings_3d`, official 3D buildings taken as published. Every building gets a stable `feature_id`, a row in the property table and the companion layer, and a recorded `height_source`, `lod`, `reconstruction_method` and `fallback_reason`. The stage depends on `prepare`, `features`, `terrain` and `context`. Its algorithm version, the merged `buildings` config, the style profile, the glTF encoding and the metadata schema version are all part of the stage fingerprint.

### Method

#### 5.1 Selection and ownership of footprints

Footprints come from the `features` stage (`buildings` GeoParquet; Overture `buildings/building` in every shipped profile), sorted by `feature_id`. A footprint is skipped when:

1. Overture marks it `is_underground`;
2. its `representative_point()` is outside the AOI (ownership rule of plan §5.2; the building belongs to the L3 cell that contains this point);
3. at least `buildings.official.replace_min_share` of its area lies under official 3D buildings (section 5.6);
4. at least `buildings.street_conflict.min_share` of its area lies on public street carriageways and `street_conflict.mode` is `drop` (section 5.7);
5. it is an open roof that stands on a bridge (`buildings.bridge_roof`, section 5.7).

The remaining footprints are grouped into batches, one per L2 cell (the L2 ancestor of the owning L3 cell). A batch is a resumable step run in a worker process (`ws.parallel_steps`, `ctx.workers` processes). Each footprint is assigned a facade group from Overture `subtype`, then `class`:

| Overture value | Facade group |
|---|---|
| residential, house, terrace, detached, apartments | residential |
| commercial, retail, office | commercial |
| industrial, warehouse | industrial |
| stadium, grandstand | stadium |
| anything else or missing | other |

A style can opt in to `building.facade_group_from_archetype` ([ADR 0077](decisions/0077-archetype-facade-groups.md); §12): a building in group `other` then takes the group its archetype (§5.8a) maps to, when the archetype's confidence is at least `min_confidence`. The group recorded in `style_choices.facade_group` is the one used, for the palette, the facade texture and the roof pattern.

#### 5.2 LoD2.2 reconstruction with roofer

roofer 1.1.0-beta.2 (3DBAG, GPL-3.0) is a pinned release binary run as a separate program ([ADR 0005](decisions/0005-buildings-roofer.md), [ADR 0016](decisions/0016-m6-buildings-roofer.md)). `scripts/install_roofer.sh` downloads `roofer-linux-x86_64-v1.1.0-beta.2.tar.gz`, checks its sha256 `d9535d349c20ec87e2b7525e9bbe48b84a5913d67c65e77005a855eecb1b17a1` (GitHub's published asset digest) and links `tools/bin/roofer`. The binary is looked up in `$THREEDGEO_ROOFER`, then `tools/bin/roofer`, then `PATH`. The stage refuses to run unless `buildings.roofer_version` in the config is `1.1.0-beta.2` and `roofer --version` reports the same; the configured sha256 is copied into `buildings_qa.json`.

Inputs per batch:

- **Footprints:** `footprints.gpkg` (layer `footprints`, attribute `feature_id`), in the region's horizontal CRS (EPSG:2193, 2056 or 2169), the CRS of every other input, since roofer does not reproject.
- **Points:** the LAZ tiles written by `prepare` whose bounds overlap the batch's footprint extent grown by `LAZ_MARGIN_M` = 20 m. `prepare` has already reclassified points to class 6 where the original class is 1 or 6, the height above the DEM exceeds 2.0 m and the point lies inside a footprint buffered by 0.5 m (`prepare.reclass`). This is how the pipeline avoids trusting the source's class 6 on its own ([ADR 0005](decisions/0005-buildings-roofer.md)).

Command line (verified against `roofer --help-all` in the M6 spike, [ADR 0016](decisions/0016-m6-buildings-roofer.md) item 2):

```
roofer --lod12 --lod22 --no-lod13 --id-attribute feature_id \
       --bld-class 6 --grnd-class 2 -j 1 <laz>... footprints.gpkg out/
```

roofer runs with its working directory set to the batch directory, because it writes `roofer.log.json` there. Each batch runs single-threaded (`-j 1`) and batches run in parallel. roofer's other options keep their defaults (for example `--h-terrain-strategy buffer_tile`, `--cj-scale 0.001`).

Run control:

| Parameter | Value | Meaning / reason |
|---|---|---|
| `BATCH_TIMEOUT_BASE_S` | 300 s | Base time limit for one batch |
| `BATCH_TIMEOUT_PER_BUILDING_S` | 2 s | Added per footprint |
| `BATCH_TIMEOUT_PER_LARGEST_M2_S` | 0.03 s/m² | Added per m² of the largest footprint: roofer's time grows faster than linearly with area (a 33,738 m² building took 574 s) |
| `EXIT_GRACE_S` | 30 s | After roofer logs `Finished serialization: wrote N buildings`, it gets this long to exit; then it is killed. The output is accepted only if the CityJSONSeq holds exactly N features (roofer 1.0.0 occasionally deadlocks on exit, [ADR 0016](decisions/0016-m6-buildings-roofer.md) item 12) |

A non-zero exit (other than a kill after finishing), a timeout or more than one output file fails the batch.

#### 5.3 CityJSONSeq conversion

roofer writes one `.city.jsonl` file: a `CityJSON` header with `transform`, then one `CityJSONFeature` per building. The header's `metadata.referenceDate` is the run date, so the header is never copied into any output. Each feature is a `Building` (id = `feature_id`, attributes prefixed `rf_`) with a child `BuildingPart` holding `Solid` geometries at LoD 1.2 and 2.2 with semantic surfaces `GroundSurface`, `WallSurface` and `RoofSurface`.

Per surface (a planar polygon with holes):

1. Integer vertices are scaled and translated by the header `transform`.
2. The plane normal is computed by Newell's method from the exterior ring.
3. The rings are projected onto an orthonormal basis of the plane, triangulated with earcut (`mapbox_earcut` 2.1.*), and mapped back; every triangle is wound like the exterior ring.
4. Ground surfaces are dropped. Zero-area surfaces (zero Newell normal) are skipped, not fatal.
5. The triangles must reproduce the surface's Newell area within 1 % (`area_tol` = 0.01); otherwise the whole LoD is rejected (non-planar or self-intersecting rings). Both areas are taken near the surface itself, not from map coordinates: until algorithm version 31 the Newell area was summed about the map origin, where rounding is a few cm², and one roof sliver of that size could reject a whole model.

A surface without a semantic value is treated as a wall.

#### 5.4 LoD1 baseline (plan §6.5)

Every footprint also gets LoD1 heights, used as the fallback and to classify unobserved footprints:

- **Ground** (`ground_elev_m`): P10 of the DEM cells whose centres fall inside the footprint buffered by 1 m, minus 0.1 m.
- **Noise filter:** class-6 points more than `DSM_OUTLIER_M` = 3.0 m above the highest DSM cell within the footprint buffered by 1 m are dropped. Survey noise classified as building (birds, aircraft) once produced a 234 m tower in Christchurch; the DSM does not contain it.
- **Roof height**, first rule that applies:

| Rule | `height_source` | Confidence |
|---|---|---|
| P70 of the class-6 points inside the footprint, if at least `MIN_LIDAR_POINTS` = 10 | `lidar_percentile` | 0.8 |
| P70 of the DSM cells inside the footprint | `dsm` | 0.6 |
| Overture `height` above ground | `overture` | 0.4 |
| Overture `num_floors` × 3.0 m above ground | `overture` | 0.4 |
| 6.0 m above ground | `default` | 0.2 |

- **Check of the first rule** ([#335](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/335)): the building points can lie on a small tall part of the footprint, or on something taller beside it.
  - Each 1 m cell of the footprint gets one height: the median of its class-6 points, or the DSM where it has none.
  - If less than `MIN_REACH` = 0.3 of the cells come within 2 m of the points' P70 or above it, the roof is the P70 of the cell heights instead, with `height_source` `dsm`. That value then stands for the points and the DSM together, not for the DSM alone.
  - If that would be less than `MIN_COMBINED_M` = 2.0 m above ground, too low for a building, the points' P70 stays. The footprint is then empty, or its building is newer than the LiDAR.
  - `buildings_qa.json` counts both cases for plain blocks (`lod1_reach`: `replaced`, `kept`).
  - The DSM is not used alone, because it leaves out glass canopies and falls to the ground in dark roofs that return few points.

Plan §6.5 fixes only the `default` confidence; the others are the project's choice ([ADR 0016](decisions/0016-m6-buildings-roofer.md) item 10).

- **Extrusion** (`lod1.extrude`): a flat-roofed prism, roof cap triangulated with earcut (faces up), one quad of two triangles per ring edge for the walls (outward-facing by ring orientation), no floor. A roof at or below the base is raised to base + 0.5 m.

#### 5.5 Wall base, fallback chain and confidence

**Wall base** (`base_elev_m`). Snapping roofer's floor to the DEM ground alone left buildings on slopes floating above the terrain ([ADR 0016](decisions/0016-m6-buildings-roofer.md) item 8). The base is therefore `min(ground_elev_m, lowest L3 terrain-mesh height along the outline − 0.1 m)`, with the outline sampled every 1 m (at least 4 samples per ring). roofer's floor ring (its vertices within 1 cm of its lowest vertex) is moved to this base (`snap_ground`), and the LoD1 extrusion uses the same base.

A survey without tree classes gives trees the building class where they stand over an outline. There, only the building points on or within `solid_roofs.reach_m` = 0.6 m of a smooth surface of at least `min_area_m2` = 4 m² are used, by roofer and by our own block. A building keeps all its points where what stands over that surface has few points with several echoes (under `min_leaf_share` = 15%): a spire, not a tree. Under the points left out inside an outline, the ground points are left out as well, because roofer cuts a building where it finds ground and no roof; if faces that reach more than `max_beyond_m` = 2 m above or below the building's roof points then cover more than `max_beyond_share` = 2% of the outline, the building is made again with its ground, and the model with less of such faces is used. An outline without such a surface, mostly several-echo points and ground seen under at least half of it, has only trees and counts as unobserved ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amendment of 1 January 2027).

In a survey with tree classes, some branches are still unclassified and get the building class. A building whose model stands more than `solid_roofs.over_m` = 2 m above its solid roof is made again without what is over that roof, if at least 45% of those points have several echoes and at least 20% are within 2 m of a point the survey marks as vegetation ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amendment of 1 January 2027).

A small building under a tree often has no roof point, so the DSM would give it the height of the tree. Where at least `under_trees.min_tree_share` = half of an outline without a roof lies under trees, the last echoes, which come from under the leaves, are searched for a smooth surface of at least 2 m². The lowest one that covers 20% of the outline gives the height. Without one, the mapped height counts, else 3 m for an outline under 50 m² and 6 m for a larger one, and never more than the DSM shows. In a survey without tree classes the same is done for outlines in which no roof was seen ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amendment of 2 January 2027).

**Fallback chain** (plan §6.6 step 5), per building:

1. If the building is missing from roofer's output, `rf_success` is false, or `rf_extrusion_mode` is not `standard` (roofer's own `lod11_fallback` or `skip`): our LoD1 extrusion.
2. Otherwise roofer LoD2.2, if it converts and passes `validate_lod22`: at least one roof surface, all vertices finite, top at most `MAX_HEIGHT_M` = 150 m above the base, nothing more than `MIN_BELOW_GROUND_M` = 5 m below it. It must also pass the surface check: at most `surface_check.over_m` = 5 m above the highest DSM cell in or within 1 m of the footprint. A model above that is first made again without the LiDAR building points more than `margin_m` = 1 m above that cell, if they are at most `max_point_share` = half of its points (a crane). With a larger share the building is newer than the DSM, and the model is kept ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amended). The same limit applies to roofer's LoD1.2 block of a rejected model. Before this, the bridge check (`deck_check`) looks at buildings under a mapped bridge (at a lower mapped `level` than the bridge; a footprint without a level counts as ground level, 0). Where the building's points at the deck are separated from those below by `gap_m` = 6 m with almost no points, they are the bridge's: they are left out, and roofer makes the building again from the rest. For these buildings the DSM shows the deck, so it gives neither a block's height nor the roof comparison.
3. Otherwise roofer LoD1.2, if it converts.
4. Otherwise our LoD1 extrusion.

`fallback_reason` records the failure (for example `roofer success=false`, `LoD2.2 rejected: ...`); the QA counts reasons by their text before the first colon. The records are:

| Result | `lod` | `reconstruction_method` | `height_source` | `height_confidence` |
|---|---|---|---|---|
| roofer LoD2.2 | `LoD2.2` | `roofer 1.1.0-beta.2 LoD2.2` | `lidar_roofer` | 0.9 if the LoD's `rf_rmse_lod22` < 0.5 m, else 0.7 |
| roofer LoD1.2 | `LoD1.2` | `roofer 1.1.0-beta.2 LoD1.2` | `lidar_roofer` | 0.9 if `rf_rmse_lod12` < 0.5 m, else 0.7 |
| our LoD1 | `LoD1` | `lod1 extrusion (P70)` | from section 5.4 | from section 5.4 |

`height_m` is the highest roof vertex minus `ground_elev_m`. `roof_elev_at_point_m` is the roof height at the footprint's representative point. All `rf_*` attributes except `rf_t_run` (a timing that varies between runs) are stored as JSON in the companion column `reconstruction_params`. A building made again by the surface check or the bridge check also has `points_left_out` there: how many LiDAR building points were left out as a crane's or a bridge's.

#### 5.6 Official 3D buildings (role `buildings_3d`)

Where a source profile includes a source with role `buildings_3d` (adapter `tiles3d`), its buildings come first and are written as the publisher made them ([ADR 0042](decisions/0042-luxembourg-official-buildings.md), [ADR 0044](decisions/0044-swissbuildings3d-source.md)). Two such sources are configured:

| Source | Content | `id_property` | Heights | Profile |
|---|---|---|---|---|
| `act.bati3d_2023` (ACT BD-L-BATI3D 2023, CC0) | b3dm, textured (one JPEG atlas per source tile), LoD2.2 | `Building_id` | NG95 (`height_reference: orthometric`) | `lu-luxembourg` |
| `swisstopo.swissbuildings3d` (swissBUILDINGS3D 3.0, release path `20261116/sb3_0`, swisstopo OGD) | b3dm with `KHR_draco_mesh_compression`, untextured | `EGID` | LN02 (`height_reference: orthometric`) | `ch-zurich` |

The `-roofer` variants of both profiles leave the official source out, for comparison.

**Decoding** (`official.decode_tile`), per cached leaf content tile:

1. Parse the b3dm feature table (`BATCH_LENGTH`, `RTC_CENTER`), batch table and embedded GLB (a bare GLB is also accepted). Batch properties may be plain arrays or a list of `attributes` dictionaries.
2. Walk the default scene's node tree (matrix or TRS), apply the glTF y-up to 3D Tiles z-up rotation and add `RTC_CENTER`, giving ECEF positions. Draco primitives are decoded with DracoPy 2.2.0.
3. Convert ECEF to geodetic. With `height_reference: orthometric` the geodetic height is taken as H directly: both publishers store orthometric heights where 3D Tiles expects ellipsoidal ones (spikes in ADR 0042 and 0044). Otherwise the region's geoid converts ellipsoidal height to H. lon/lat go to the processing CRS with the same transform as every other input.
4. Split triangles by `_BATCHID` (or `_FEATURE_ID_0`). A building's id is its `id_property` value, or `<tile>#<batch index>` when that is null. A building split across tiles keeps all its parts under one id. Textured primitives keep their `TEXCOORD_0` and a reference to their tile's image.

**Selection.** Sources are processed in `priority` order (then by source id). A building's footprint is the union of its triangles projected to the plane. Buildings whose footprint does not meet the AOI plus the lock's halo are ignored; a building of a later source with at least half of its footprint under an earlier source's buildings is left out (constant 0.5 in `official_in_aoi`). A building is written if its footprint's representative point is inside the AOI. Overture footprints with at least `replace_min_share` = 0.5 of their area under the official footprints are dropped and listed in `buildings_qa.json` → `official.replaced_feature_ids`. The remaining footprints go through roofer as above, so buildings the official source lacks are still included.

**Records** (`official_record`): `feature_id` = `bldg:<provider>:<building id>` (provider = the source id's prefix, `act` or `swisstopo`), `lod` `LoD2.2`, `height_source` `official`, `height_confidence` 1.0, `reconstruction_method` `official 3D buildings (<source id>)`, the batch properties as JSON in `source_properties`, and the tileset version in `source_release`. `base_elev_m` and the roof top are the building's lowest and highest vertices, `height_m` is their difference, and `ground_elev_m` is the lowest L3 terrain height along the outline. Triangles are classified by their normal: `RoofSurface` where the normal's z component exceeds 0.3, `GroundSurface` below −0.3, else wall.

**Appearance:**

- Textured buildings (ACT) keep their UVs and source image; `synthetic_appearance` = 0. Their roof and facade colours (used for the L1 block and the companion `roof_colour`) are the mean texture colour sampled at the centroids of the roof and wall triangles.
- Untextured buildings (swissBUILDINGS3D) take their roof colour from the orthophoto with the same `roof_evidence` rule as roofer buildings (section 5.9, without the layover test) and their facade colour from the style's `other` palette; `synthetic_appearance` = 1. Roof and wall triangles are coloured separately.

**Texture atlas per output tile** (`official.pack_atlas`): for each source image used in an L3 tile, the window covered by its UVs (plus 2 px padding) is cropped. The crops are shelf-packed, tallest first, into one atlas of at most `ATLAS_MAX_PX` = 2048 px per side; if they do not fit, all crops are scaled by 0.9 repeatedly until they do (Lanczos resampling). The atlas is a JPEG at quality 85, the UVs are remapped into it, and the sampler clamps (no repeat). One atlas per tile replaced up to 92 embedded source atlases, and 4096 px atlases exhausted the viewer's tile memory ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)).

**L1 block:** the official footprint extruded from the base to the `ZMed` batch property where present (ACT), else to the top vertex, and at least 1 m.

#### 5.7 Footprints the LiDAR does not confirm, newer records and street conflicts

All three rules operate on the per-building records after the roofer batches.

**Unobserved footprints** (`buildings.unobserved`; [ADR 0016](decisions/0016-m6-buildings-roofer.md) item 14, [ADR 0042](decisions/0042-luxembourg-official-buildings.md)). Three reasons:

- `no_building`: the building ended as our LoD1, its height came from the DSM (so fewer than 10 class-6 points), and that height is below `max_height_m`. The building was demolished, not yet built at capture time, or never existed.
- `dsm_conflict`: a roofer LoD2.2 roof whose per-building median |roof − DSM| (section 5.10) exceeds `dsm_conflict_m` (tree canopy, a bridge, a building site). Off when `dsm_conflict_m` is null.
- `modelled_surface`: the building was measured only on a modelled surface (`height_source` `model`), and `mode` is `procedural`. A 30 m surface model can't show a building, so what it measures there is terrain noise or trees. In the other modes the measured value is kept.

The action is `conflict_mode` for `dsm_conflict`, and `mode` for the other two. Each is one of:

- `drop`: left out of the tiles and the companion;
- `flag`: kept with `height_source` `not_observed` and `reconstruction_method` prefixed `not_observed (<reason>): `;
- `procedural`: replaced by an LoD1 block of the footprint, from its base to the median `height_m` of all observed buildings (including official ones, but not those with `height_source` `not_observed` or `model`) whose centroid lies within `procedural_radius_m` of the footprint's centroid. If none is that close, all observed buildings are used; with none at all, 6 m. Recorded as `height_source` `procedural`, `synthetic_appearance` 1, with the count and radius in `reconstruction_method`. With a building style pack, the building is instead drawn as a typical one, often with a pitched roof (`buildings/templates.py`, ADR 0115).

Every affected `feature_id` is listed in `buildings_qa.json` → `unobserved`, with counts by reason. `heights` gives the median height of all buildings and the share under 2.5 m: a low median is a sign of heights taken from noise. Roofs left out or replaced are removed from the roofer roof-vs-DSM sample.

**Newer footprint record** (`buildings.newer_footprint`; [ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 39 "the latest source wins"). `capture_end` is the latest `capture_end` date published in the lock for the LiDAR, DEM and DSM sources (the LINZ STAC collections publish one); without it the rule is off. A footprint record wins when its latest `sources[].update_time` is after `capture_end` and its `height` is at least `min_ratio` times the measured `height_m` (measured floored at 0.1 m). The building becomes an LoD1 extrusion from its base to the record's height, with `height_source` `overture` and both dates in `reconstruction_method`. A lower record height never wins: tags that miss upper floors are common.

**Roofs on a bridge** (`buildings.bridge_roof`; [ADR 0016](decisions/0016-m6-buildings-roofer.md), amendment of 31 December 2026). Every footprint is drawn as walls down to the ground, so a shelter on a bridge became a wall as high as the bridge. A footprint is left out when its Overture class is `roof`, `shelter` or `carport`, at least `min_share` of it lies on bridges mapped at its own `level` or lower, and the deck there is at least `min_height_m` above the ground (heights from the transport stage's `deck_profile`). `buildings_qa.json` lists them under `bridge_roof`. Without a surface model the rule is off. **Known gap:** shelters and canopies on bridges are therefore missing from the model until a raised roof can be drawn ([issues register](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/361), row 42). Code: `three_dgeo_tiles/buildings/decks.py:roofs_on_bridges`.

**Street conflicts** (`buildings.street_conflict`; [ADR 0035](decisions/0035-m10-streets-guide-layout.md)). Street pieces are the at-grade parts of road segments (level 0, outside `is_bridge`, `is_tunnel` and `is_covered` ranges) excluding the minor classes service, unknown, footway, path, cycleway, steps, pedestrian, track, bridleway, living_street, sidewalk and crosswalk. Each piece is buffered with flat caps to half its width (the segment's `width_m`, else the measured width where there is one (ADR 0128), else the style's `road.width_by_class`, else `road.default_width_m`), within the AOI buffered by 100 m. A footprint with at least `min_share` of its area on their union is dropped before roofer runs (`mode: drop`) or kept and listed (`mode: keep`).

| Parameter (`config/pipeline.yml`) | Value | Meaning / reason |
|---|---|---|
| `unobserved.mode` | `drop` | Action for `no_building` and `modelled_surface` |
| `unobserved.max_height_m` | 1.0 m | DSM height below which a LoD1 footprint has no building |
| `unobserved.dsm_conflict_m` | null (off); 2.0 m in `lu-luxembourg` and `lu-luxembourg-roofer` | In NZ and Zurich most such roofs are tall or complex buildings roofer models poorly, not missing buildings ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)) |
| `unobserved.conflict_mode` | `flag` | Action for `dsm_conflict` |
| `unobserved.procedural_radius_m` | 150 m | Neighbourhood for procedural heights |
| `newer_footprint.mode` | `use` | `off` disables the rule |
| `newer_footprint.min_ratio` | 2.0 | Record height / measured height needed to win |
| `street_conflict.mode` | `drop` | `keep` lists without dropping |
| `street_conflict.min_share` | 0.25 | Smaller overlaps are usually loose road widths, not conflicts |
| `bridge_roof.mode` | `drop` | `keep` draws such a roof as any other footprint, with walls down to the ground |
| `bridge_roof.min_share` | 0.8 | Share of the roof that lies on the bridge |
| `bridge_roof.min_height_m` | 3.0 m | Deck height above the ground; a lower "bridge" is a platform or a quay at ground level |
| `bridge_roof.margin_m` | 2.0 m | Mapped widths are often narrower than the deck |
| `official.replace_min_share` | 0.5 | Overture footprint share under official buildings that drops it |

Profiles override these through their `pipeline:` block, which is deep-merged onto `config/pipeline.yml`.

#### 5.8 Facades: colour, groups, variants and doors

Appearance is drawn from the style profile (`styles/default.json`, unless `--style` names another; section 12 lists them) with a random generator seeded per building: `seed = int(sha256("<feature_id>|<style ref>|<global_seed>")[:16], 16)`, PCG64 ([ADR 0034](decisions/0034-m10-building-variety.md)). A building therefore keeps its appearance between builds. Every choice is stored in the companion column `style_choices` (JSON).

1. **Facade colour:** a weighted draw from `facade_palette.<group>` (falling back to `other`), then jittered in HLS by uniform offsets up to `facade_jitter` (default lightness 0.08, saturation 0.06, hue 10°). Recorded as `facade_palette_colour` and `facade_colour`.
2. **Facade texture** (L3 tiles only, when the style has `facade_texture`; [ADR 0022](decisions/0022-m10-building-and-roof-textures.md), [ADR 0029](decisions/0029-m10-facades-by-class.md)): a shared 256 px procedural JPEG of one bay by one storey (`textures.facade`), near white so that it multiplies `COLOR_0` (the facade colour). Patterns: `punched` (one window per bay; houses and the fallback), `glazed` (a continuous glazing band with mullions; commercial), `cladding` (ribbed metal with a high window strip; industrial) and `stands` (ribbed cladding with an open concourse band; stadiums, [ADR 0045](decisions/0045-review-fixes-from-50.md)).
3. **Variants** ([ADR 0034](decisions/0034-m10-building-variety.md)): each group has weighted variants overriding `window`, `window_h`, `bay_m`, `storey_m`, `contrast` or `pattern`; each variant `k` renders with seed + 101·k. One variant per building is drawn and recorded as `facade_variant`.

   | Group (default style) | Base texture | Variants (weights) |
   |---|---|---|
   | residential, other | punched, bay 3.0 m, storey 3.0 m, window 0.57, contrast 0.5 | 5 (0.35/0.2/0.2/0.15/0.1), bays 2.6–4.0 m, window 0.42–0.85 |
   | commercial | glazed, bay and storey 3.6 m, window 0.55, contrast 0.55 | 4 (0.4/0.25/0.2/0.15), one punched |
   | industrial | cladding, bay and storey 6.0 m, window 0.5 | 3 (0.5/0.3/0.2), one without windows |
   | stadium | stands, bay 8.0 m, storey 12.0 m, window 0.7, contrast 0.6 | 1 |

4. **Wall UVs, fitted to the walls** ([ADR 0078](decisions/0078-wall-fitting.md); `buildings/walls.py`, parameters in `buildings.walls`). Coordinates are taken relative to the building's minimum x, y, because float32 UVs lose precision at projected-CRS magnitudes; `v` is negated so the storey's floor is the bottom of the image; REPEAT wrap.
   - **Faces:** wall triangles (|normal z| ≤ 0.3) are grouped into faces by horizontal direction (within 2°), plane offset (within 0.25 m) and contact along the wall (a gap over 0.05 m starts a new face).
   - **Bays:** `u` runs from 0 to `round(length / bay_m)` (at least 1) along each face, so every face holds whole bays. Faces shorter than half a bay are plain.
   - **Storeys:** the eaves height (the lowest top, above the building's lowest vertex, of the faces that are at least one bay long and 0.6 of a storey high, `min_eaves_share`) holds `round(height / storey_m)` whole storeys (at least 1); `v` uses that scale everywhere, including above the eaves (gables).
   - **Party walls:** the parts of the footprint's outline within 0.5 m of another footprint; a wall face shares the stretch where it runs within 0.75 m of them. A window bay with at least a quarter of its width shared (`party_bay_share`) is plain over the whole height of the face, and the triangles are cut at the bay's edge. A shared stretch of 0.6 m or less is a neighbour's corner and changes nothing.
   - **Plain** triangles take one texture coordinate on plain wall (`walls.blank_uv`): beside the window (punched), below the glazing band (glazed), between ribs (cladding), between plinth and slab line (stands).
   - Non-vertical triangles (floors) and `fit: false` keep the metre-based coordinates of ADR 0029: `u` along the triangle's tangent in units of `bay_m`, `v` in units of `storey_m`.
5. **Doors** (style `building.door`; default width 1.0 m, height 2.1 m, 0.05 m proud of the wall, `street_reach_m` 40 m): a door colour is drawn from `door.palette`. A door whose colour is less than 15 (CIE76) from its wall as drawn takes the next colour of the palette that is at least 15 away, and the furthest when none is (ADR 0143 amendment); no random number is drawn for this. The door edge is chosen on the plan outline of the written mesh (roofer can leave out parts such as carports), simplified at 5 cm, among edges at least 1.6 m long. An edge faces a street if a probe along its outward normal meets a street piece within `street_reach_m`; each street faced picks its nearest edge, and the longest of those wins. Without one, the edge nearest a street within reach is used, else the longest edge. The door's bottom is the L3 terrain 0.3 m in front of the edge's midpoint (else `ground_elev_m`), its width is at most the edge length minus 0.4 m, and no door is drawn on a building lower than the door height plus 0.4 m. In textured tiles the door is drawn on the wall face found for that edge, in the middle of a window bay, and takes that window's place. On a commercial or office front it is a glass double door, 1.8 m by 2.2 m ([ADR 0143](decisions/0143-porches-at-the-door.md), amendment). Where no such place fits, it stays on the plan edge, and the QA (`doors`) counts both. Doors are drawn in L3 tiles only, for roofer and LoD1 buildings, not for official or procedural ones.

With a building style pack, a covered building's facade colour, door colour and unobserved roof colour come from a look in the pack instead, and it can get balconies, a porch and other details (section 5.8b).

Facades of reconstructed buildings are always style-inferred, so these buildings carry `synthetic_appearance` = 1.

#### 5.8a Archetypes (ADR 0075)

Each building gets an archetype, a confidence and the evidence behind it, recorded in `style_choices` as `archetype`, `archetype_confidence` and `archetype_evidence` ([ADR 0075](decisions/0075-building-archetypes.md)). Building `context_rules` can match on it (`when.archetype`, §12). Parameters are in `config/pipeline.yml` → `buildings.archetypes`.

1. **Use.** The first of these gives the building's use (residential, commercial, industrial, farm, civic or outbuilding):

   | Evidence | Source | Confidence |
   |---|---|---|
   | `register` | the building register's class (Swiss GWR `GKLAS`, below) | 0.95 |
   | `class` | the footprint's mapped class or subtype (Overture, OSM `building=*`) | 0.9 |
   | `form` | a small building, under 40 m² and 4.5 m: an outbuilding | 0.5 |
   | `land` | the smallest Overture land-use polygon under the footprint's representative point (residential, commercial, retail, industrial, farmyard, farmland, education, religious, medical) | 0.7 |
   | `label` | the context label (ADR 0072), for footprints up to 3,000 m² (a label describes the neighbourhood, not a station hall): `open_lowrise`, `compact_lowrise`, `sparse_built` and `open_midrise` give residential; `compact_midrise` and `compact_highrise` commercial; `large_lowrise` industrial; `agricultural` farm | 0.5 |
   | `none` | none of these: `unknown` | 0.2 |

2. **Form** then splits the use. The height is the LiDAR height (roof top above ground). Floors are the mapped `num_floors`, else height / 3 m.
   - **Towers:** buildings of at least 40 m, except industrial buildings of 2,000 m² or more.
   - **Residential:** `apartment_block` from 3.5 floors or 450 m² of footprint; `attached_house` where at least 10% of the outline is within 0.5 m of another footprint; otherwise `detached_house`.
   - **Commercial:** `commercial_midrise` from 4 floors, otherwise `shop_office_lowrise`.
   - **The other uses** map to one archetype each: `industrial_shed`, `farm_building`, `civic` and `outbuilding`.
3. **Official buildings** (swissBUILDINGS3D) take their height from the mesh and have no mapped class.
4. **The building register** (ADR 0076; optional, role `building_register`): in Switzerland the public extract of the Federal Register of Buildings and Dwellings (GWR, source `bfs.gwr_zh` for the canton of Zurich). Each existing building (`GSTAT` 1004) is a point; a footprint takes the record with the largest register footprint area (`GAREA`) among the points inside it.
   - **Use:** `GKLAS` 1110–1130 and 1275 residential; 1211–1231 commercial; 1251–1252 industrial; 1271 and 1276–1278 farm; 1241, 1261–1265, 1272 and 1273 civic; 1242 (garages) outbuilding. 1274 ("other") gives no use, and the evidence below it decides.
   - **Dwellings decide house or flats:** 1110 and 1121 (one or two dwellings) are houses (attached by the shared-wall rule) whatever their size; 1122, 1130 and 1275 (three or more dwellings, communal) are `apartment_block`.
   - **Storeys:** the register's `GASTW` replaces the height-derived floor count.
   - **Recorded** in `style_choices`: `register_egid`, `register_class`, `register_storeys`, `built_period` (from `GBAUP`, e.g. "1919-1945") and `built_year` (`GBAUJ`, where given).

Spike (19 December 2026, cached stage outputs):

| AOI | Buildings | Detached | Attached | Apartments | Shop/office | Midrise | Tower | Industrial | Civic | Outbuilding | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Kaiapoi | 4,642 | 73.8% | 1.9% | 0.8% | 1.0% | 0.0% | – | 2.4% | 1.3% | 18.3% | land 76%, label 23% |
| Christchurch | 22,209 | 58.3% | 6.8% | 4.8% | 6.1% | 0.6% | 0.0% | 4.9% | 1.9% | 16.3% | land 63%, class 19%, label 18% |
| Tucson | 3,976 | 58.3% | 3.7% | 6.9% | 8.3% | 1.9% | 0.4% | 1.1% | 1.8% | 17.0% | class 73%, label 13%, land 13% |
| Zurich | 5,121 | 3.7% | 7.8% | 76.5% | 0.9% | 2.8% | 0.6% | 0.3% | 4.1% | 2.6% | land 92%, label 6% |

#### 5.8b Building style packs (ADR 0115)

A building style pack describes the usual buildings of one region: a weighted list of **looks** for each class of building, with their materials, colours, door colours and details. No shipped style names a pack, so a default product uses none. [ADD-A-STYLE-PACK.md](ADD-A-STYLE-PACK.md) explains how to use and write one, and section 12 gives the style setting.

**1. Which pack.** A style names one pack for the whole site, or `--style auto` chooses one for each building ([ADR 0144](decisions/0144-style-auto.md)). Under `auto`, the building's representative point is looked up in the boundaries in the lock: OpenStreetMap's ([ADR 0142](decisions/0142-osm-boundaries-for-style-choice.md)), or Natural Earth's with `--style auto-naturalearth`. The codes found there are matched to `library/geography.json` in this order, and `style_choices.pack_by` records which one matched:

   | `pack_by` | Matched on |
   |---|---|
   | `gss` | The GSS code of an English county, unitary authority or district |
   | `subdivision` | The ISO 3166-2 code, such as a Swiss canton or a German state |
   | `local` | A more local ISO 3166-2 code, such as a French department |
   | `country` | The country's own pack |
   | `generic` | Nothing: the building keeps the default style's colours, with no look |
   | `none` | The point is in no boundary piece. As for `generic` |

**2. Which look.** The first of these that applies:
   1. **A landmark look** ([ADR 0133](decisions/0133-landmark-looks.md), [ADR 0136](decisions/0136-generic-landmark-looks.md)). If the building's OpenStreetMap tags match an entry, such as a church or a castle, it takes that entry's look, with no random draw. The pack's own entries are tried first, then the library's generic ones (`library/landmarks.json`). This needs the `osm_areas` table, so the OpenStreetMap source must be in the lock. A footprint takes the tags of the OpenStreetMap object its sources name, or else of the smallest area that contains it. A plain `building=yes` inside a castle's enclosure also takes the enclosure's `historic`, `castle_type` and `ruins` tags.
   2. **A look for its class.** The list for the building's archetype (section 5.8a) is used when the archetype is confident enough, and otherwise the list for its facade group. One look is drawn by weight.

**3. What a look changes.** Wall, door and balcony colours, and the roof colour where none was observed. An observed roof colour always stays. The look's wall material is recorded, but **not drawn yet**: the window texture is still the style's.

**4. Details drawn on the building.** All of these are drawing only. They appear in the nearest textured tiles, and the building's mesh, its heights and the city model don't change. Buildings from an official 3D model get none of them.

   | Detail | Drawn where | Main limits |
   |---|---|---|
   | **Balconies** ([ADR 0139](decisions/0139-balconies-on-the-street-front.md)) | On the wall with the door, on the upper storeys, centred on the window bays. A share of the look's buildings has them. A house (at most 3 bays and 2 upper storeys) gets one, over the door | 2,000 triangles; above that, one long balcony per storey |
   | **Porches** ([ADR 0143](decisions/0143-porches-at-the-door.md)) | At the door: `canopy`, `porch`, `veranda` or `arcade`. All but the arcade are centred on it, and a porch or veranda has an even number of posts, so that none is in front of the door. If a neighbour is in the way, it is made narrower, then shallower | At most 4.5 m wide for a canopy or porch, and 12 m for a veranda. An arcade may run the whole wall. The underside of a canopy or porch is at most 0.9 m above the door |
   | **Plinth** ([ADR 0148](decisions/0148-plinth-band.md)) | A band of another colour at the foot of the walls, 3 cm proud. It stops 8 cm from the door as drawn, and leaves out party walls | A quarter of a storey high; 480 triangles |
   | **Parapet** ([ADR 0133](decisions/0133-landmark-looks.md), [0137](decisions/0137-crenellated-parapets.md), [0138](decisions/0138-plain-parapets-on-class-looks.md)) | On the outer edges of flat roof parts. A landmark's parapet is always drawn, also on a measured roof. A class look's parapet is drawn only on a building with no measured height, because a measured roof already includes any real one | 4,000 triangles |
   | **Soffit and fascia** ([ADR 0147](decisions/0147-eaves-soffit-and-fascia.md)) | Under the roof overhang of a template building (below), 0.18 m deep | Templates only |
   | **Plain gable ends** ([ADR 0146](decisions/0146-gable-ends-without-window-rows.md)) | No windows above the eaves of a gable end | A steep gable that is more than half the wall's height keeps the windows that fit whole |
   | **Whole windows at the wall top** (ADR 0146, amendment) | Where the top of a wall would cut a window, the whole window is fitted into the height that is there if that is at least 0.65 of a storey (`top_fit_share`) and nearly level; otherwise it is left out | One bay wide and one storey high each; a window cut only at the ground stays |

   A porch keeps clear of other buildings and of the carriageway, and the barriers stage leaves out the piece of any fence, hedge or wall inside a drawn porch's footprint (`_porches.parquet`, written only when a porch is drawn; QA `porch_gaps`).

   Balconies and porches need a door, so a building without one gets neither. Buildings that the LiDAR doesn't show (part 5) have no door. `style_choices` records what the look asked for. The stage's own QA (`qa/stages/buildings_qa.json` in the product) counts what was drawn, and why nothing was. The difference can be large: in a Basel test build with `--style auto` (version 0.237.0), 129 buildings asked for a balcony and 29 got one, and 490 asked for a porch and 70 got one. The commonest reason was that the building had no door.

**5. Buildings the LiDAR doesn't show.** With `buildings.unobserved.mode: procedural` (section 5.7), a footprint that the LiDAR does not confirm is built as the pack's typical building, a **template**, in place of a flat block:
   1. **Class:** its entry in the pack's `no_lidar`, by confident archetype, or by facade group when the archetype isn't confident. Without an entry, it stays the flat block of section 5.7. So a confident archetype that the pack doesn't list stays a block, even if its facade group has an entry.
   2. **Draws:** the number of storeys, then the roof form (flat, shed, gable or hip) and its pitch.
   3. **Height:** the median of the observed buildings within `procedural_radius_m`. The eaves sit half the roof's rise below it, and at least 2.4 m up. With no neighbour that close, storeys × storey height gives the eaves.
   4. **Shape:** the drawn roof on the footprint's smallest enclosing rectangle, scaled to the footprint's area. `lod` is `LoD2`. It becomes a flat block (`LoD1`) when the form is flat, the footprint has a hole or several parts, it fills less than 0.85 of its rectangle, or more than 0.08 of the rectangle would stand outside it.
   5. **Deep buildings:** the roof rises at most 6 m above the eaves, or the `max_ridge_rise_m` of the class's `no_lidar` entry. The pitch is lowered to fit. If that gives less than 5°, the roof is flat, except on farm buildings, which keep 5°.
   6. **Overhang:** the roof is carried past the walls by the look's `roof.eaves_m`, at most a third of the building's depth, and not along a party wall. The city model leaves the overhang out.

   `height_source` is `procedural`, and `reconstruction_method` says which entry was used and where the height came from.

**6. Seeds and caching.** Each choice has a random stream of its own (`<feature_id>/pack-look`, `/pack-wall`, `/pack-door`, `/pack-roof`, `/pack-balcony`, `/pack-base`, `/pack-parapet`, `/pack-storeys` and `/pack-roof-form`), so adding one doesn't change the others. The buildings stage's fingerprint includes the pack's content, or the whole library under `auto`, and the versions of the drawing code above. Without a pack it includes none of these.

#### 5.9 Roofs: colour evidence and procedural textures

The orthophoto is evidence for the roof colour only, never its texture ([ADR 0031](decisions/0031-m10-procedural-roofs.md), which removed the per-tile ortho roof atlas of [ADR 0022](decisions/0022-m10-building-and-roof-textures.md)).

**Roof colour** (`colour.roof_evidence`): the footprint is shrunk by 1 m; ortho pixels whose centres fall inside it are read, pixels with Rec. 709 luminance below 0.12 (shadow; computed on sRGB values) are dropped, and the per-channel median of the rest is the roof colour. The luminance interquartile range is also returned. The colour is *observed* when at least 30 pixels remain and, for buildings at least `TALL_M` = 20 m tall (LoD1 roof height above ground), the interquartile range is at most `TALL_MAX_SPREAD` = 0.12. Above that spread the pixels mix roof, facade and street through layover, and the colour is rejected (`style_choices.roof_colour_rejected`). Observed colours are toned in HLS by `roof_tone` (default lightness × 0.6, saturation × 1.2: measured roofs read pale). Unobserved roofs take a weighted draw from `roof_fallback_palette` (`style_choices.roof_fallback_colour`).

**Roof pattern** (`roofs.roof_pattern`): the area-weighted mean slope of the roof triangles decides flat (< `FLAT_DEG` = 8°) or pitched. The weights come from `building.roof_texture` (`by_group` overrides first). On a reddish pitched roof (R > 1.15 G, R > 1.25 B and R > 70) the `tile` weight is multiplied by 3, since red roofs are often tiles but red-painted steel is common. The draw uses a PCG64 generator seeded with `[building seed, 31]` and is recorded as `style_choices.roof_pattern`. With a style pack, a building whose look has a glass roof (ADR 0161) takes the pattern `glass` in place of the drawn one; the draw is still made.

| Weights (default style) | Flat | Pitched |
|---|---|---|
| default | membrane 0.7, gravel 0.3 | corrugated 0.65, tile 0.35 |
| commercial | membrane 0.6, gravel 0.4 | corrugated 0.9, tile 0.1 |
| industrial | membrane 0.5, corrugated 0.5 | corrugated 1.0 |
| stadium | membrane 1.0 | membrane 0.6, corrugated 0.4 |

**Textures** (`textures.roof`, seed `roof_texture.seed` = 0): 256 px, near-white, seamlessly tiling JPEGs. `corrugated`: 6 ribs per tile running down the slope; `tile`: 4 staggered courses of 5 tiles with a shadow under each course; `membrane`: seams every half tile and mottling; `gravel`: speckle. Repeat lengths (`tile_m`): corrugated 1.2 m, tile 1.2 m, membrane 4.0 m, gravel 2.0 m. `COLOR_0` is the roof colour divided by the texture's mean brightness (capped at 255), so the rendered average equals the roof colour.

**Roof UVs** (`roofs.roof_uv`), in building-local coordinates: on sloped faces `v` runs down the slope, measured along the face (the horizontal distance divided by the cosine of the slope, at most 5×), and `u` along the eave; on flat faces `u` follows the footprint's main axis (the long side of its minimum rotated rectangle) and `v` runs across it.

#### 5.10 Tiles and QA measurements

**Tiles.** L3 (leaf) tiles carry each building's chosen geometry; L1 tiles carry a block per building owned by their L3 descendants: roofer's LoD1.2 where it exists, else the LoD1 extrusion (REPLACE refinement). Geometric errors: root 60, L1 4.0, L3 0.0 (section 10). Each GLB is flat-shaded: every triangle has its own three vertices, with `COLOR_0` and face normals, and one feature id per vertex into a property table sorted by `feature_id` (schema `three_dgeo_tiles`). Untextured tiles (all L1 tiles, and L3 tiles when the style has no `facade_texture`) have one vertex-coloured primitive (`buildings`, roughness `facade_roughness`, default 0.9), plus the official buildings' primitives. Textured L3 tiles have one primitive per wall texture used (`walls`, `walls-<group>`, `walls-<group>-v<k>`), per roof pattern used (`roofs-<pattern>`, roughness `roof_roughness`, default 0.8), one for doors (roughness 0.6), one for untextured official buildings and one for the official atlas. Encoding follows `gltf` in the pipeline config (KHR_mesh_quantization and EXT_meshopt_compression).

**Property table columns** written per building: `feature_id`, `feature_type`, `name`, `class`, `source_provider`, `source_record_id`, `height_m`, `height_confidence`, `height_source`, `lod`, `reconstruction_method`, `synthetic_appearance`, `style_profile`. `height_source` is one of `lidar_roofer`, `lidar_percentile`, `dsm`, `overture`, `osm`, `default`, `not_observed`, `official`, `procedural`, `model` ([ADR 0046](decisions/0046-metadata-schema-1-2.md), ADR 0108); this stage writes all except `osm`.

**QA measurements** (`buildings_qa.json`):

- **LoD2.2 share:** buildings with `lod` `LoD2.2` among all written buildings with `area_m2` > `min_area_m2`; `pass` at or above `lod22_share_min`, `warn` at or above `lod22_share_warn`, else `blocker`.
- **Roof vs DSM, reconstructed:** for each roofer LoD2.2 building kept as reconstructed, the DSM cells whose centres fall inside the footprint shrunk by 0.5 m are compared with the highest roof triangle above each cell centre; the median of |Δ| over all pooled samples is checked against `roof_dsm_median_abs_m`. The per-building median is in the companion (`roof_dsm_median_abs_m`).
- **Roof vs DSM, official:** the same measurement on official buildings, pooled separately and checked against `roof_dsm_official_median_abs_m`. The project owner chose to keep official buildings as published and report the difference (option A on dev PR 54); the 1.0 m limit catches a source in the wrong height system (a geoid error is 40–50 m) or a shifted tile, not survey differences ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)).
- **Base gap:** the lowest vertex of the written geometry minus the L3 terrain along the outline (1 m spacing); the maximum per building is in the companion (`base_gap_max_m`), and the QA reports the count over 0.3 m, P95 and maximum (reported, not thresholded).
- Counts by `lod`, `height_source` and fallback reason; roof patterns and layover rejections; tile count and GLB bytes; roofer time, batch count and `hung_at_exit`; and the lists for `official`, `street_conflict`, `newer_footprint` and `unobserved`.

| Threshold (`buildings.qa`) | Value | QA report row |
|---|---|---|
| `lod22_share_min` | 0.80 | `buildings.lod22_share` (pass) |
| `lod22_share_warn` | 0.70 | warning between 0.70 and 0.80, blocker below |
| `roof_dsm_median_abs_m` | 0.5 m | `buildings.roof_dsm` (plan §6.6) |
| `roof_dsm_official_median_abs_m` | 1.0 m | `buildings.roof_dsm_official` (only when official buildings exist) |
| `min_area_m2` | 30 m² | footprint area above which the LoD2.2 share is counted |

### Inputs and outputs

Read:

- `work/features/<fp16>/` buildings GeoParquet (footprints, Overture `height`, `num_floors`, `subtype`, `class`, `is_underground`, `source_properties`) and transport GeoParquet (street pieces, door placement).
- `work/prepare/<fp16>/`: reclassified LAZ tiles, DEM and DSM GeoTIFFs, orthophoto mosaic (each optional except the DEM and LiDAR).
- `work/terrain/<fp16>/_mesh/<leaf level>/<ix>_<iy>.npz`: L3 terrain meshes for wall bases, base-gap QA and door bottoms.
- Cached content tiles (b3dm or GLB) of `buildings_3d` lock entries, and the lock (`capture_end` dates, `halo_m`).
- `config/pipeline.yml` `buildings` and `gltf`, merged with the profile's `pipeline:` block; the style profile's `building` and `road` sections.

Written to `work/buildings/<fp16>/`:

- `tileset.json`: the buildings layer tileset (content-less nodes below the root collapsed, [ADR 0016](decisions/0016-m6-buildings-roofer.md) item 13).
- `tiles/<cell path>.glb`: L1 and L3 GLBs.
- `_companion.parquet`: one row per building (GeoParquet, WKB, zstd), with the property table columns and `tile_ids` (L1 and L3), `ground_elev_m`, `base_elev_m`, `roof_elev_max_m`, `roof_elev_at_point_m`, `vertical_datum`, `source_release`, `source_properties`, `licence_refs`, `reconstruction_params`, `algorithm_version`, `fallback_reason`, `roof_colour`, `roof_colour_observed`, `style_seed`, `style_choices`, `roof_dsm_median_abs_m`, `base_gap_max_m`, `area_m2`. The `tiles` stage merges it into `metadata/features.parquet`.
- `buildings_qa.json`: the QA described in section 5.10.
- `_batches/<ix>_<iy>/`: per-batch working files: `roofer/footprints.gpkg`, `roofer/out/*.city.jsonl`, `roofer/roofer.log`, `l3.npz` and `l1.npz` (packed meshes and roof colours), `roof_dsm_abs.npy` and `roof_dsm_idx.npy` (QA samples).

### Limitations

- **roofer 1.1.0-beta.2 repeats itself:** the same input gives the same output, so building GLBs are byte-identical between builds. Until algorithm version 31, roofer 1.0.0 did not, and buildings were compared within a tolerance ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amendment of 30 December 2026).
- **roofer is required for every build.** The stage checks for it even when an official source covers almost all buildings. Only the version string is checked at run time; the sha256 is checked by the installer.
- **Footprints drive everything.** A building missing from the footprint source is missing from the output, and roofer's walls follow the footprint (minus parts it clips) rather than the point cloud.
- **Facades and doors are synthetic.** Facade colours, window patterns and doors come from the style, not from observation; window patterns are generic and ignore real openings. Since ADR 0078 they fit whole bays to each wall and leave party walls plain, and since 0.253.0 a door takes the place of a window. Overture classifies few buildings in some areas (8 of 4,647 in Kaiapoi), so most get the `other` group ([ADR 0029](decisions/0029-m10-facades-by-class.md)).
- **Roof textures are generic.** The four patterns stand for materials; roof plant, skylights and solar panels are not modelled ([ADR 0031](decisions/0031-m10-procedural-roofs.md)). The orthophoto is not a true ortho, so roof colours of tall buildings can still be wrong when the spread test passes.
- **Unobserved rules use simple tests.** `no_building` needs a DSM; `dsm_conflict` uses the per-building median and is off outside Luxembourg. Edit times in footprint records are edit dates, not survey dates, so `newer_footprint` only lets much taller records win; demolished buildings still in the LiDAR are only caught by the street-conflict rule, and only on public streets of the non-minor classes ([ADR 0035](decisions/0035-m10-streets-guide-layout.md)).
- **Official buildings are kept as published.** They can disagree with the LiDAR (ACT roofs a median 0.36 m below the 2024 LiDAR roof points; ADR 0042) and the official source wins where they disagree, regardless of date. swissBUILDINGS3D bases lie 3–6 m below the terrain, so walls run into the ground, and official `height_m` is measured from that lowest vertex, not from `ground_elev_m`. Official ground surfaces are written with the rest of the mesh. swissBUILDINGS3D walls get plain style colours without facade textures ([ADR 0044](decisions/0044-swissbuildings3d-source.md)). The 0.5 share that removes a later official source's buildings under an earlier one is a constant, not configuration.
- **Archetypes are rules over sparse evidence** ([ADR 0075](decisions/0075-building-archetypes.md)). Without a mapped class they rest on land use and the context label, so a shop in a residential zone is a house, and mixed use (shops under flats) is one or the other. Measured against the Swiss building register in Zurich (ADR 0076), the rules without the register agree on the use of 56.6% of 4,578 buildings: 1,382 of 1,533 commercial buildings were called residential, because Overture's land use in the old town is residential. Where a register is available it now decides.
- **Procedural and flagged buildings** keep the `height_confidence` of the record they replace.
- **The LoD2.2 share counts official buildings**, so with an official source it mostly measures the official coverage rather than roofer's success.
- **L1 blocks are not checked against the terrain**: base-gap QA covers L3 geometry only.

### Implementation

- `three_dgeo_tiles/buildings/stage.py:BuildingsStage.run`: selection, ownership, batches, official buildings, unobserved / newer / street rules, tiles, tileset, companion and QA.
- `three_dgeo_tiles/buildings/stage.py:process_batch`: one L2 batch in a worker: roofer, LoD1 heights, roof colour, appearance, fallback chain, base, QA samples.
- `three_dgeo_tiles/buildings/stage.py:facade_group`: Overture `subtype`/`class` to facade group.
- `three_dgeo_tiles/buildings/stage.py:appearance`: facade colour (palette, jitter), variant, door colour, roof tone or fallback colour.
- `three_dgeo_tiles/buildings/stage.py:snap_ground`: moves roofer's floor ring to the base.
- `three_dgeo_tiles/buildings/stage.py:validate_lod22`: plausibility checks for a LoD2.2 mesh.
- `three_dgeo_tiles/buildings/stage.py:roof_height_at`: highest roof triangle above points (QA, roof height at the representative point).
- `three_dgeo_tiles/buildings/stage.py:outline_samples`: outline points every 1 m.
- `three_dgeo_tiles/buildings/stage.py:TerrainAt`: L3 terrain heights at points, with an LRU cache of cell meshes.
- `three_dgeo_tiles/buildings/stage.py:unobserved_reason`, `is_unobserved`, `modelled_unobserved`, `procedural_height`: unobserved footprint rules.
- `three_dgeo_tiles/buildings/stage.py:lidar_capture_end`, `newer_footprint_height`: the newer-record rule.
- `three_dgeo_tiles/buildings/stage.py:official_in_aoi`, `official_record`, `_official_specs`: official buildings near the AOI by priority, their records, and their GLB primitives with the per-tile atlas.
- `three_dgeo_tiles/buildings/stage.py:facade_variants`, `wall_textures`, `roof_textures`, `_wall_uv`: facade and roof textures and wall UVs.
- `three_dgeo_tiles/buildings/stage.py:mesh_outline`, `door_ground`, `door_quad`: door placement.
- `three_dgeo_tiles/buildings/stage.py:_tile_glb`, `_textured_tile_glb`: untextured and textured GLBs.
- `three_dgeo_tiles/buildings/stage.py:BuildingsStage._qa`, `BuildingsStage._write_companion`: QA summary and companion GeoParquet.
- `three_dgeo_tiles/buildings/roofer.py:run_batch`, `_run_roofer`: roofer invocation, streaming, timeout and exit-hang handling.
- `three_dgeo_tiles/buildings/roofer.py:batch_timeout`, `laz_for`, `roofer_path`, `roofer_version`: time limit, LAZ selection, binary lookup, version check.
- `three_dgeo_tiles/buildings/cityjson.py:read_cityjsonseq`, `parse_feature`: CityJSONSeq reader.
- `three_dgeo_tiles/buildings/cityjson.py:triangulate_surface`, `newell_normal`, `mesh_lod`: per-surface triangulation and the 1 % area check.
- `three_dgeo_tiles/buildings/lod1.py:lod1_heights`: LoD1 ground and roof heights with the noise filter.
- `three_dgeo_tiles/buildings/lod1.py:extrude`: flat-roofed prism.
- `three_dgeo_tiles/buildings/lod1.py:raster_cells`: raster cells inside a geometry.
- `three_dgeo_tiles/buildings/official.py:decode_tile`, `load_entry`: b3dm/GLB decoding (Draco, node transforms, `RTC_CENTER`, ECEF to processing CRS) and splitting by batch id.
- `three_dgeo_tiles/buildings/official.py:covered_share`, `triangle_kinds`, `texture_colour`, `roof_top_at`, `pack_atlas`: footprint overlap, triangle classes, mean texture colour, roof height for QA, atlas packing.
- `three_dgeo_tiles/buildings/colour.py:roof_evidence`: ortho roof colour, pixel count and luminance spread.
- `three_dgeo_tiles/buildings/packs.py:load_pack`, `pack_sha256`, `check_library`: style packs, their content hash and the library checks.
- `three_dgeo_tiles/buildings/geography.py:choose`, `assign`: the pack of each building under `--style auto`.
- `three_dgeo_tiles/buildings/landmarks.py:tags_for`, `match`: OpenStreetMap tags of a footprint, and its landmark look.
- `three_dgeo_tiles/buildings/stage.py:pack_template`; `three_dgeo_tiles/buildings/templates.py:draw_no_lidar`, `fitted_pitch`, `placed_solid`, `overhang`: template buildings.
- `three_dgeo_tiles/buildings/balcony.py`, `porch.py`, `plinth.py`, `parapet.py`, `eaves.py`: the details drawn on a building.
- `three_dgeo_tiles/buildings/roofs.py:roof_slope_deg`, `roof_pattern`, `is_reddish`, `main_axis`, `roof_uv`: roof pattern choice and roof UVs.
- `three_dgeo_tiles/textures.py:facade`, `roof`, `roof_mean`: procedural facade and roof textures and the roof textures' mean brightness.
- `three_dgeo_tiles/layout.py:street_pieces`, `street_share`, `door_edge`: street carriageways, footprint share on streets, door edge.
- `three_dgeo_tiles/style.py:Style.seed`, `pick_colour`, `jitter_colour`, `tone_rgba`, `pick_variant`: per-feature seeds and colour operations.
- `three_dgeo_tiles/prepare/lidar.py:reclassify_tile`: the class-6 overlay that gives roofer its building points (in `prepare`).

## 6. Transport, bridges and rail

The `transport` stage turns Overture transportation segments (centrelines) into draped road, path and rail surfaces in the `transport` layer, with one GLB per L2 cell. It also builds bridge decks with skirts, railway beds with sleepers and rails, and road markings. Upstream stages: `prepare` (DEM, DSM), `features` (transport GeoParquet) and `terrain` (the leaf terrain meshes the surfaces are draped against).

### Method

#### Overview

1. Read every transport segment, sorted by `feature_id`. Segments whose `subtype` is in `transport.skip_subtypes` (`[water]`) are skipped and listed in QA.
2. Split each segment along its Overture level and flag ranges into ground, bridge-deck and tunnel parts. Tunnel parts are dropped.
3. For rail segments, compute a grade-limited rail profile. For other segments with decks, move deck ends that stop short of the abutment.
4. Buffer each part by half its width (flat caps, round joins) after clipping it to the AOI plus halo.
5. Make the surfaces non-overlapping, separately for ground parts and for deck parts, in priority order. Cut ground surfaces where a deck end lies close to the ground.
6. Cut the surfaces along L2 cells (clipped to the AOI). Each cell is one resumable worker step: triangulate, drape, add skirts, sleepers, rails and markings, and sample the terrain clearance.
7. Write one GLB per cell, the layer tileset, a companion GeoParquet and `transport_qa.json`.

#### Widths, colours and priority

Width and colour come from the style's `road` section (`styles/default.json`), merged into the stage config.

- **Width:** the segment's `width_m` if it is set and positive, else the width measured from the ground model where there is one (ADR 0128), else `road.width_by_class[class]`, else `road.default_width_m` (4.0 m).
- **Colour:** `road.unpaved.colour` (`#8a7b62`) when `road_surface` is one of `unpaved, gravel, dirt, ground, compacted, sand, grass`. Otherwise `road.surface_by_class[class].colour`, else `road.default.colour`.
- **Materials:** one material, and one primitive, per distinct roughness ([ADR 0052](decisions/0052-transport-roughness.md)). A road surface takes `road.unpaved.roughness` if unpaved, else its class's `road.surface_by_class.<class>.roughness`, else `road.default.roughness`; bridge structures, rail tracks and sleepers take `road.bridge_structure`, `road.rail_track` and `road.rail_sleeper`, and markings the default. The default material is `transport`; others are `transport-r<hundredths>` (default style: `transport` 0.95, `transport-r90` for structures and sleepers, `transport-r60` for rails). Every primitive indexes the tile's one property table. Colours are per-vertex.

| Class | Width (m) | Colour |
|---|---|---|
| motorway | 14 | `#4f5052` |
| trunk, primary | 12 | `#4f5052`, `#545557` |
| secondary | 10 | `#56575a` |
| tertiary | 8 | `#5a5b5d` |
| residential | 7 | `#5e5f61` |
| living_street, unclassified | 6 | `#6a6a6a`, `#5e5f61` |
| service | 4 | `#666769` |
| track | 3 | `#8a7b62` |
| cycleway | 2 | `#6f6a68` |
| footway, path, pedestrian | 1.8 | `#9a958c`, `#8f8676`, `#9a958c` |
| steps | 1.5 | `#9a958c` |
| standard_gauge, narrow_gauge (rail bed) | 3.6, 3.2 | `#a39684` |

**Priority** (`transport.priority`): `motorway, trunk, primary, secondary, tertiary, residential, living_street, unclassified, unknown, service, track, cycleway, pedestrian, footway, path, steps`. Classes not in the list (including the rail classes) come after all listed classes. Ties are broken by `feature_id`, so the order, and therefore the result, is deterministic.

#### Splitting segments into parts (ADR 0020)

Overture puts `level` and flags such as `is_bridge` on a range of a segment. The features stage writes these as `linear_ranges`: a JSON partition of [0, 1] into ranges of constant level and flags. It reads both `road_flags` and `rail_flags` ([ADR 0045](decisions/0045-review-fixes-from-50.md)). Without `linear_ranges`, the scalar `level`, `is_bridge` and `is_tunnel` apply to the whole segment.

Each range gets a kind:

| Kind | Rule | Treatment |
|---|---|---|
| tunnel | `is_tunnel` in the flags | skipped; length recorded as `tunnel_skipped_m` |
| deck | level ≥ 1, or `is_bridge` | bridge deck (below) |
| ground | everything else, including level < 0 without `is_tunnel` | draped |

Adjacent ranges of the same kind are merged. Each run is cut out of the centreline with `shapely.ops.substring`. Pieces shorter than 0.5 m are dropped. A non-LineString geometry cannot be linearly referenced, so it takes the kind of its longest range. A segment with one ground part keeps its original geometry. A segment with no ground or deck part left is skipped as `tunnel`.

#### Overlap removal

`road_surfaces` clips each part to the AOI plus halo, buffers it by half its width with flat caps, and passes the list to the shared `surfaces.non_overlapping`. That function takes the polygons in priority order, and each polygon loses the union of every polygon placed before it (found with a bounding-box test). Pieces under 0.01 m² are dropped as slivers. At a junction, the lower-priority road therefore stops at the edge of the higher-priority one.

- **Two sets:** ground parts and deck parts are made non-overlapping separately. A deck over a road it crosses is intended.
- **Deck ends:** for each deck, `low_zone` finds the stretches where the deck profile is less than `ground_cut_below_m` (2.0 m) above the DEM. The zone runs to the midpoints between stations. It is buffered by half the deck width, and ground surfaces lose that area, so a ground road does not z-fight with a deck end resting on the ground.
- **Consequence:** adding or reclassifying one road can change the shape of its neighbours at junctions ([ADR 0017](decisions/0017-m7-transport-water.md)).

#### Cutting into tiles

Every surface is clipped to the AOI and cut exactly along the L2 cell boundaries (`surfaces.split_by_cells`). A feature cut into several pieces repeats its `feature_id` in every tile it reaches. For each piece, the cell job carries the deck profile and outline, the rail profile, and the sleeper, rail and marking polygons of its feature, as WKB.

#### Triangulation and draping (ADR 0017, ADR 0028)

Each piece is triangulated by the shared `surfaces.triangulate`:

- `shapely.constrained_delaunay_triangles` accepts no Steiner points, so each polygon is first cut along a fixed `steiner_m` (3.0 m) grid aligned to the CRS origin. Every grid node inside the polygon becomes a vertex, and no triangle spans more than one grid square.
- Each piece's boundary is densified to `segment_m` (2.0 m).
- Vertices closer than 1 mm are merged and re-indexed, and all triangles are made counter-clockwise. If GEOS fails on the vectorised call, pieces are triangulated one by one.

`drape` then sets the heights against the terrain that the viewer actually draws:

1. Each vertex starts at max(bilinear DEM, leaf terrain mesh) + `drape_offset_m` (0.15 m). The DEM sampler fills nodata gaps. Where there is no terrain mesh, the DEM alone is used.
2. **Probes:** each triangle's centroid and three edge midpoints, plus the points of the 0.5 m clearance grid inside the piece, each assigned to its triangle.
3. **Lift passes:** up to three times, the draped surface is interpolated at every probe and compared with the terrain. A triangle less than 0.15 m above the terrain at any of its probes has all three vertices raised by the largest shortfall.

**Why:** the leaf terrain is an RTIN mesh. It rises up to 0.44 m above the 1 m DEM in places. With the plan's original rule (Z = bilinear DEM + 0.15 m), 2.5% of the clearance samples were within 0.05 m of the rendered terrain, and some were below it ([ADR 0017](decisions/0017-m7-transport-water.md)). The clearance grid was added to the probes because, on motorways in cuttings, the terrain rose steeply between the centroid and midpoint probes ([ADR 0028](decisions/0028-m10-larger-aois.md)). Coarser terrain levels are lowered under road corridors in the terrain stage, so they do not cover the draped roads at a distance ([ADR 0030](decisions/0030-m10-terrain-under-roads.md)).

The same `drape` function is used for deck tops, rail beds and water surfaces. Each passes in a different base-height function in place of the DEM.

#### Steps on stairs (ADR 0020, amendment of 2 January 2027)
Paths of class `steps` get level treads on top of their draped ramp, each with a face down to the ramp on every side (`transport/stairs.py`, settings `transport.stairs`). The ramp's height is read every 0.1 m along the centreline, as the highest of five points across the path. The path is cut into flights where it turns from up to down or back. A flight's climb divided by `riser_m` (0.17 m) gives its number of steps, and a new step starts where the ramp has risen by one. Steep flights get steps up to `max_riser_m` (0.25 m) high before their treads become shorter than `min_going_m` (0.25 m). A flight stays a ramp when it climbs less than `min_climb_m`, when its surface tilts sideways by more than `max_tilt_m`, or when it has no room for treads of 5 cm. Tiles that share a stairway take their steps from the whole ramp, so they meet. The mapped number of steps isn't used. The QA counts the stairways, those with steps and the triangles (`stairs`). `transport.stairs: null` turns it off.

#### Bridge decks (ADR 0020)

Deck height comes from the 1 m LiDAR DSM, or from the prepared **deck surface** (`prepare/deck_surface.py`, [ADR 0020](decisions/0020-m10-delivery-and-bridges.md), amendment of 1 January 2027) where the survey marks at least half of the deck's stations as a bridge (`prepare.deck_classes`: 17 in the ASPRS list, 13 in Luxembourg's survey). That surface is the median of the bridge points; nothing in the cells beside them; elsewhere the highest point that is no vegetation, wire, pylon or noise, and never more than the DSM. "DSM" in the steps below means the one that the deck uses. `deck_profile` measures one profile per deck part:

1. **Stations** every `station_m` (2.0 m) along the centreline.
2. **Samples:** at each station, 5 DSM samples across the deck, evenly spaced over ± min(width/4, `sample_half_width_m` = 1.5 m). The DSM is read by nearest pixel, with no gap filling. The station value is their median.
3. **Gaps:** stations without DSM values are interpolated. A rolling centred median over `median_window` (5) stations removes lamp posts and vehicles. Stairs that the survey marks as a bridge are not smoothed, because over 10 m the median takes off the top and bottom of a climb. A station without marks counts there only if it lies no steeper than `max_grade_stairs` from every marked station (`reachable`); the others are interpolated. The profile is held at or above the DEM.
4. **End pinning:** an end within `end_pin_m` (1.0 m) of the DEM is set to the DEM, so the deck meets the draped road. A higher end keeps its measured height, and the step is recorded as `end_step_m`. Pinning every end would flatten decks whose Overture range starts or stops mid-span.
5. **Grade limit:** the profile is replaced by its lower envelope with slope `max_grade` (0.08), min_j(z_j + grade·|s − s_j|). This removes what the DSM sees above the deck, such as an overpass or trees, and keeps real ramps. Decks measured on the deck surface may be as steep as `max_grade_marked` (0.12), and stairs mapped as a bridge (class `steps` with the bridge flag) as steep as `max_grade_stairs` (0.8). Stations more than 0.5 m above the envelope (`OCCLUDED_M`), except pinned ends, are treated as occluded. They are re-interpolated from the other stations, and the envelope is taken again. The share of clipped stations is recorded as `grade_clipped_share`.
6. **No DSM:** a deck with no DSM sample at all is flat between its ground heights at the two ends, and recorded as `fallback`.

**Short bridges from ground to ground** (`mark_crossings`, `crossing_limit`; [ADR 0020](decisions/0020-m10-delivery-and-bridges.md), amendment of 1 January 2027; settings `transport.bridges.crossing`): under trees the DSM is the treetops over the whole deck. A bridge part of at most `max_length_m` (20 m), no stairway and no railway, whose two ends each lie within 0.5 m of a ground road and at least 1 m from any other bridge part, must start and end on the ground. One that ends within `building_clear_m` (2 m) of a building is left out, unless at least half of it lies inside a building. After step 6, unless the survey marks the deck:

1. **Ground at an end:** g = the highest DEM value from 0 to `end_reach_m` (8 m) past the end, every 2 m along the direction of the deck.
2. **Limit:** z(s) ≤ min over both ends of g + `end_clearance_m` (0.5 m) + `max_grade` · distance to that end, and never below the DEM.
3. **Ends** within `end_pin_m` of the DEM are set to it.

The limit only lowers. QA lists the decks and how much each came down (`bridges.crossings`). At 13 sites, 171 unmarked decks meet the conditions and 84 come down by more than 0.3 m (median 5.0 m). On 99 marked decks with their marks hidden, the mean error falls from 0.81 to 0.40 m.

**Decks under an open roof** (`DeckHeights`): where a shelter covers a footpath on a bridge, the DSM shows the roof, not the deck. The roofs are the open roofs on mapped bridges of section 5.7 (`open_roofs_on_decks`: class, mapped level and share over the deck; the settings are `buildings.bridge_roof`), widened by 0.5 m. A DSM sample under one is replaced:

1. **A deck beside it:** by the height of the nearest deck at the same level that touches this one along at least half its length (within the two half widths plus 2 m) and has no roof over its centreline.
2. **No such deck:** by nothing, so the stations are filled in from the others, as in step 3 above.
3. **Nothing left to measure:** the profile stays as the DSM gives it.

A deck that no roof reaches is measured as before. QA lists the decks by case (`bridges.under_roof`: `beside`, `filled`, `roofed`). Of 1,788 decks at 18 sites, 24 lie under such a roof and four move by more than 0.3 m, all at Auckland: the two footpaths of Grafton Bridge, by up to 3.1 m, and two pavements under bus shelters, by up to 4.4 m.

**Moving ends to the abutment** (`extend_decks`): Overture's bridge range often stops a few metres before the bank.

- **First test:** an end more than `end_pin_m` above the DEM moves outward along the segment in 1 m steps, up to `max_extend_m` (15 m), to the first point where the DEM is within `end_pin_m` of the deck-end height.
- **Second test:** where the DEM dips under the abutment and never meets the deck, the DSM decides. The end may move up to 2 × `max_extend_m` to the first point where the DSM is within `end_pin_m` of the DEM and the ramp from the deck end down to the DEM there is no steeper than `max_grade` ([ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 18).
- **Limits:** an end never runs into another deck or tunnel part. The ground parts are rebuilt from what is left of the segment, and the moved distances are recorded as `extended_m`.

**Deck geometry:**

- **Top:** the usual triangulation and drape, with `profile_sampler` (each point projected onto the deck centreline, profile height minus the offset) in place of the DEM. The deck top therefore lies on the profile, and the lift passes still keep it at least 0.15 m above the rendered terrain.
- **Skirt and underside** (`skirt`): walls hang `thickness_m` (1.0 m) below the boundary edges of the top that lie on the whole deck's outline, so pieces cut at tile edges get no inner walls. Each wall quad has its own four vertices, for flat shading. The underside is the top shifted down by the same depth, with the winding reversed. The skirt is coloured `road.bridge_structure` (`#9c9a93`).

#### Railway (ADR 0024)

Rail segments (`subtype` `rail`, `feature_id` `rail:overture:<GERS id>`, `feature_type` `rail`) go through the same parts, overlap and tiling steps as roads. Their classes are not in the priority list, so roads win at level crossings. A railway cannot change level quickly, so the bed follows one rail profile per connected part of the segment (`rail_profile`, `transport.rail.profile`), not the terrain drape:

1. **Stations** every `station_m` (2.0 m) along the centreline within the halo. At each station, the highest of 5 ground samples across ± width/4. The ground is max(DEM, leaf terrain mesh): a profile on the DEM alone would be pushed up between stations by the terrain clamp.
2. **Dips** (rivers, underpasses, drains) are spanned. A grey-scale closing over `span_m` (120 m, rounded to an odd number of stations) finds stations more than `dip_m` (0.25 m) below the closed line. Those runs are dilated by one station and replaced by linear interpolation between the stations on either side.
3. **Spikes:** a centred running median over `median_window` (11 stations, 22 m) removes isolated spikes. The ends are extended by point reflection, so a steady grade carries through to the ends.
4. **Envelope:** the profile becomes the upper envelope with slope `max_grade` (0.01), max_j(z_j − grade·|s − s_j|). It never lies below the ground and never exceeds a 1% grade.

**Bed, decks and skirts:**

- **Bed:** max(rail profile, leaf terrain) + 0.15 m, with the usual lift passes. The rail sampler projects each point onto the nearest part of the profile's centreline.
- **Rail decks:** deck parts of a rail segment take their profile from the rail profile (`deck_profile_from_rail`, source `rail_profile`). Their ends are not extended.
- **Skirts:** every rail piece, on the ground or on a deck, gets the 1.0 m skirt, so a spanned dip reads as an embankment or a deck.

**Sleepers and rails** are polygons built from the rail centreline in the halo, clipped to each bed piece and set on the draped bed (`on_surface`: triangulated with a 10 m Steiner grid, heights interpolated from the bed mesh plus a fixed lift; triangles off the bed are dropped).

| Parameter | Value | Meaning |
|---|---|---|
| `rail.gauge_m` | standard_gauge 1.435, narrow_gauge 1.067, default 1.435 | distance between the rail centrelines |
| `rail.rail_width_m` | 0.15 | width of each rail strip (offset curves, flat ends) |
| `rail.rail_height_m` | 0.14 | rail top above the bed (over the sleepers) |
| `rail.sleeper.spacing_m` | 0.7 | sleeper spacing; the pattern is centred on each line |
| `rail.sleeper.width_m` | 0.25 | sleeper size along the track |
| `rail.sleeper.length_m` | standard_gauge 2.6, narrow_gauge 2.1, default 2.6 | sleeper size across the track |
| `rail.sleeper.height_m` | 0.07 | sleeper top above the bed |

Colours: `road.rail_track` (`#4a4643`) for the rails, `road.rail_sleeper` (`#8b877f`) for the sleepers. Sleepers, rails and skirts carry the rail's `feature_id`.

#### Road markings (ADR 0032)

Markings are thin polygons built from a road's centreline (offset curves) and its width. They are clipped to the road's own surface pieces, and set `markings.lift_m` (0.04 m) above the draped surface with `on_surface`. They are extra triangles of the road's own feature, so picking and the property table are unchanged. Because they are clipped to the road's surface, they stop where the surface stops: at a junction the lower-priority road has no surface, so its lines end at the crossing road's edge. Rail segments and unpaved roads get none.

**Schemes** by class (`road.markings.by_class`), for roads at least `min_width_m` (5.5 m) wide:

| Scheme | Default classes | Lines |
|---|---|---|
| `divided` | motorway | solid edge lines; n = max(1, round((width − 2·inset)/lane)) lanes, with dashed lane lines between them |
| `arterial` | trunk, primary, secondary | dashed centre line, solid edge lines; dashed lane lines when floor((width/2 − inset)/lane) > 1 per side |
| `collector` | tertiary | dashed centre line; edge lines from `collector_edges_min_m` (9.0 m) |
| `local` | residential, unclassified | dashed centre line; edge lines from `local_edges_min_m` (5.5 m) |

Links (`subclass` `link`) get edge lines only. With the default widths, a motorway (14 m) gets two edges and three lane lines. Trunk and primary roads (12 m) get a centre line and edges but no lane lines, which need 14.7 m. Tertiary roads (8 m) get a centre line only. Residential and unclassified roads get a centre line and edges.

| Parameter (`road.markings`) | Value |
|---|---|
| `line_width_m` | 0.15 |
| `edge_inset_m` | 0.35 (edge lines this far in from the road edge) |
| `lane_width_m` | 3.5 |
| `dash_m`, `gap_m` | 3.0, 7.0 (centre lines) |
| `lane_dash_m`, `lane_gap_m` | 3.0, 9.0 (lane lines) |
| `colour` | `#e6e4dc` |
| `lift_m` | 0.04 |

Dash patterns are centred on each segment, so both ends look alike. A line shorter than one dash gets none.

**Junctions** (`junction_marks`), from the full centrelines of marked LineString roads:

- **Nodes:** a node is a road end within 0.5 m (`NODE_TOL_M`) of another marked road. A node where exactly one other road ends, with no road passing through, is a continuation, not a junction.
- **Mouths:** at a junction, each pair of roads cuts the other's edge lines. The cut is the other road's corridor (half width + `mouth_clearance_m`, 1.0 m), limited to a disc around the node. Only solid edge lines are cut; centre and lane lines are not.
- **Minor road:** the road ending at the node gives way when any other road there has a higher priority, or when an equal-priority road passes through. At a T split into three segments, it gives way when the other two continue each other (their directions differ by at least 150°) and it does not continue either of them.
- **Give-way line:** a broken limit line across the approach half of the road: the left half where traffic keeps left (region `traffic_side: left`, NZ), the right half where it keeps right (`right`, CH and LU). It is placed half the widest road's width plus `give_way.setback_m` (0.6 m) back from the node, and runs from the centreline to the edge-line offset. Dashes are 0.6 m long with 0.6 m gaps, and the line is 0.3 m wide. It is omitted when the road is too short for the setback or too narrow.

#### Street surfaces for layout (ADR 0035)

`three_dgeo_tiles/layout.py` rebuilds the at-grade carriageways of public streets from the same transport features and style widths. The buildings, vegetation and barriers stages use them; the transport stage does not.

- **Construction:** level-0 ranges without `is_bridge`, `is_tunnel` or `is_covered`, buffered by half the class width with flat caps.
- **Left out:** rail, and the classes `service, unknown, footway, path, cycleway, steps, pedestrian, track, bridleway, living_street, sidewalk, crosswalk`, which OSM draws loosely.
- **Uses:** buildings drop footprints with at least 25% of their area on these streets. Tree trunks on a street move to the nearest street edge plus 0.3 m, or are dropped if that is more than 6 m away. Barriers use them to cut residential blocks.
- **Not the same polygons:** unlike the transport surfaces, these are not made non-overlapping, and they are not cut at deck ends.

#### QA and records

- **Clearance:** each piece is sampled on a 0.5 m grid offset by half a step. Clearance = draped road height − leaf terrain height. QA reports the minimum, the 1st percentile and the share below 0.05 m. The publish QA requires that share to be 0 ([ADR 0017](decisions/0017-m7-transport-water.md)).
- **Overlap:** `overlap_rel` (sum of piece areas minus union area, over the union area) is measured within ground pieces and within deck pieces, and must be 0 (plan §6.7 step 3). The intended deck-over-ground area is reported as `deck_over_ground_m2`.
- **Other QA blocks:**
  - `bridges`: decks, placed decks, deck length, fallback decks, maximum height, skipped tunnel length.
  - `rail`: segments, profile parameters, maximum grade, maximum height above the ground, and the largest lift of the bed off its profile by the terrain clamp.
  - `markings`: features, area, triangles.
  - Lists of skipped segments, segments absorbed by the overlap removal, and segments outside the AOI.
- **Property table** (per feature, in each GLB): `feature_id, feature_type, name, class, source_provider, source_record_id, lod` (`n/a`), `reconstruction_method, synthetic_appearance` (1), `style_profile`. `reconstruction_method` reads "draped on max(DEM, rendered terrain) + 0.15 m", with "; bridge deck on LiDAR DSM profile" for features with a deck, or "rail profile from LiDAR ground (grade-limited) + 0.15 m" for rail.
- **Companion** (one row per placed feature):
  - geometry: the merged surface polygon;
  - `tile_ids`;
  - `surface_elev_at_point_m`: the draped height at the representative point;
  - `width_m, area_m2, road_surface, subtype`;
  - `reconstruction_params` and `style_choices` as JSON;
  - bridge columns: `structure, deck_length_m, deck_height_max_m, deck_profile_source, deck_parts`, where `deck_parts` is JSON per deck with range, length, height, midpoint, bearing, source, `grade_clipped_share`, `end_step_m` and `extended_m`;
  - `tunnel_skipped_m`.

### Inputs and outputs

**Reads:**

- `work/features/<fp16>/transport.parquet`: segments with `class`, `subclass`, `subtype`, `road_surface`, `width_m`, `level`, `is_bridge`, `is_tunnel`, `linear_ranges`, source and licence columns.
- `work/prepare/<fp16>/dem_1m.tif` (bilinear, gaps filled) and `dsm_1m.tif` (nearest pixel, optional).
- The leaf terrain meshes in `work/terrain/<fp16>/_mesh/<leaf>/<ix>_<iy>.npz`.
- `config/pipeline.yml` (`transport`) and the style's `road` section.

**Writes** (in `work/transport/<fp16>/`):

- `tiles/2/<ix>_<iy>.glb`: one GLB per L2 cell. Per-vertex colours; surfaces, skirts, sleepers, rails and markings, with feature IDs, in one primitive for each roughness; encoding from the `gltf` config.
- `tileset.json`: the layer tileset.
- `_companion.parquet`: GeoParquet, zstd, in the region's horizontal CRS.
- `transport_qa.json`.
- `_cells/<ix>_<iy>.npz` and `_cells/<ix>_<iy>.clearance.f32`: per-cell worker results (the step's resumable outputs).

### Limitations

- **Widths and lanes:** widths are class defaults unless Overture gives `width_m`. By default, lane counts for markings come from the width, not from `lanes` tags (ADR 0131 adds an option).
- **Junction shapes:** junction surfaces are whatever the priority order leaves. There are no fillets or kerb radii, and a reclassified road changes its neighbours' shapes.
- **Tunnels:** tunnels are not modelled; their length is only recorded.
- **Bridges:**
  - There are no piers.
  - Decks rely on the DSM. A deck with no DSM is flat between its ends (`fallback`).
  - An end with no abutment within reach keeps a step (`end_step_m`).
  - The grade limit (8%) can lower genuinely steep ramps.
- **Rail:**
  - The bed is a flat strip of fixed width, with no ballast shoulders.
  - Multi-track lines appear as single tracks unless Overture maps each track.
  - Each segment has its own profile, so joins can show steps of the local ground noise.
  - The gauge follows Overture's class, even where it is wrong (the NZ network is 1.067 m, but the Main North Line is classified `standard_gauge`).
- **Markings:**
  - Not modelled by default: pedestrian crossings (an option, ADR 0119) and kerbside parking (an option, ADR 0129). Not modelled at all: arrows, cycle lanes and stop lines.
  - Junction analysis uses only LineString centrelines of marked classes.
- **Drape:** the lift passes raise whole triangles, so a road can sit locally more than 0.15 m above the terrain next to a steep rise. The clearance is guaranteed only at the probe points.

### Implementation

- `three_dgeo_tiles/transport/stage.py:TransportStage.run`: orchestrates the stage: parts, rail profiles, deck extension, overlap removal, cell jobs, GLBs, companion and QA.
- `three_dgeo_tiles/transport/stage.py:style_config`: merges the style's `road` section (widths, colours, structure, rail and marking settings) into the stage config.
- `three_dgeo_tiles/transport/stage.py:width_for`, `colour_for`, `priority_key`, `skip_reason`: width, colour, placement order and whole-segment skips.
- `three_dgeo_tiles/transport/stage.py:road_surfaces`: clips to the halo, flat-cap buffers, and removes overlaps in priority order.
- `three_dgeo_tiles/transport/stage.py:drape`: drapes a polygon on max(base height, leaf terrain) + offset, with three lift passes over centroid, midpoint and clearance-grid probes. Also used by the water stage.
- `three_dgeo_tiles/transport/stage.py:transport_cell`: worker for one L2 cell: drapes pieces, adds skirts, sleepers, rails and markings, samples the clearance.
- `three_dgeo_tiles/transport/stage.py:TransportStage._markings`: marking polygons per road, including junction mouths and give-way lines.
- `three_dgeo_tiles/transport/stage.py:TransportStage._deck_extender`, `_profiles`, `_rail_profiles`, `_bridges`, `_companion`, `_qa`: deck-end extension, deck and rail profiles, bridge records, companion rows, QA.
- `three_dgeo_tiles/transport/bridges.py:split_parts`, `range_kind`, `ranges_of`: split a segment into ground, deck and tunnel parts from `linear_ranges`.
- `three_dgeo_tiles/transport/bridges.py:deck_profile`, `grade_envelope`: measure a deck profile from the DSM; lower grade envelope.
- `three_dgeo_tiles/transport/bridges.py:extend_decks`: moves high deck ends to the abutment (DEM test, then DSM test).
- `three_dgeo_tiles/transport/bridges.py:low_zone`: deck footprint where the deck is less than `ground_cut_below_m` above the DEM.
- `three_dgeo_tiles/transport/bridges.py:surface_files`, `deck_source`: the rasters that deck heights are read from, and the one a deck uses, in the transport, buildings, barriers and furniture stages.
- `three_dgeo_tiles/transport/bridges.py:profile_sampler`, `skirt`, `RasterProbe`: deck-top height function, walls and underside, nearest-pixel DSM reader.
- `three_dgeo_tiles/transport/rail.py:rail_profile`, `span_dips`, `running_median`, `upper_envelope`: the grade-limited rail profile.
- `three_dgeo_tiles/transport/rail.py:profile_sampler`, `deck_profile_from_rail`, `profile_stats`: bed height function, rail deck profiles, QA statistics.
- `three_dgeo_tiles/transport/rail.py:rail_strips`, `sleepers`, `on_surface`: rail and sleeper polygons, and setting polygons on a draped surface (also used for markings).
- `three_dgeo_tiles/transport/markings.py:marking_lines`, `road_markings`: line plan per road (schemes) and marking polygons with centred dashes.
- `three_dgeo_tiles/transport/markings.py:junction_marks`: junction nodes, edge-line mouths and give-way lines.
- `three_dgeo_tiles/surfaces.py:non_overlapping`, `split_by_cells`, `triangulate`, `DemSampler`, `TerrainSampler`, `surface_height_at`, `surface_glb`: shared surface helpers (section 10).
- `three_dgeo_tiles/layout.py:street_surfaces`, `street_pieces`, `off_street`: at-grade public street carriageways for the buildings, vegetation and barriers stages (ADR 0035).

## 7. Water

The `water` stage builds alpha-blended water surfaces in the `water` layer, with one GLB per L2 cell:

- **Polygons:** Overture water polygons, made level at a water level measured from LiDAR class-9 points.
- **Channels:** Overture water lines, buffered to a class width and draped on the terrain.

Surfaces never go under the rendered terrain. Colour follows a shore-to-deep gradient, with an optional far colour, a river-mouth sediment tint and a ripple texture. Upstream stages: `prepare`, `features`, `terrain`.

### Method

#### Surfaces

1. **Polygons:** every Overture water feature with a Polygon or MultiPolygon geometry is clipped to the AOI.
2. **Channels** ([ADR 0023](decisions/0023-m10-water-channels.md)): every water line (LineString or MultiLineString) is clipped to the AOI and buffered to half its class width, with flat ends and round joins, then clipped to the AOI again. The widths are geometry, not appearance, so they live in `config/pipeline.yml`, not the style:

   | `water.channel_width_m` | Width (m) |
   |---|---|
   | stream | 3.0 |
   | river | 8.0 |
   | canal | 6.0 |
   | drain | 2.0 |
   | ditch | 1.5 |
   | default | 2.0 |

3. **Overlap:** polygons (in `feature_id` order) and then channels (in `feature_id` order) go through one `surfaces.non_overlapping` pass. A channel stops at the edge of the river or pond it flows into, and gives way at crossings to channels placed before it. A line wholly inside a polygon gives no channel. Channel pieces under 2 m² (`MIN_CHANNEL_AREA_M2`) are dropped as slivers.
4. **Tiles:** each surface is cut along the L2 cells. The feature ID repeats in every tile it reaches.

#### Water level of a polygon

- **Class-9 points:** class-9 (water) points are read from every prepared LAZ tile, one resumable PDAL step per tile (`filters.range` on Classification 9, `filters.crop` to the AOI bounds), and kept if they lie inside the AOI.
- **Median:** with at least `min_class9_points` (20) points inside the polygon, the level is their median Z. Source `lidar_class9_median`, confidence 0.8.
- **Few points:** a body with fewer than `connected_level.min_points_m2` (0.05) points per m² takes the level of the water it touches, if it touches at least two bodies with enough points and their levels agree with each other within `agree_m` (0.2 m). Otherwise it keeps its own, and QA lists it. `fallback_reason` gives its own level, and QA counts these bodies ([ADR 0017](decisions/0017-m7-transport-water.md), amended).
- **Fallback:** otherwise the level is the 5th percentile of the DEM cells inside the polygon. Source `dem_p5`, confidence 0.4, and `fallback_reason` records the point count.
- **Channels** have no single level. Source `dem_drape`, confidence 0.3. Their recorded `water_level_m` is the median of the draped surface minus the offset.

#### Wet or dry (ADR 0066)

Each water surface, polygon or channel, is first judged wet or dry from measured evidence (`water/dryness.py`, thresholds in `water.dry`).
- **Imagery:** the share of the feature's pixels with NDWI ((green − NIR) / (green + NIR)) above 0.1. It needs `prepare.ortho.green_band` and `nir_band` in the profile (NAIP: 2 and 4); prepare then writes `ndwi.tif` at 0.5 m.
- **LiDAR:** first returns per 1 m cell, one resumable PDAL step per LAZ tile (`point_counts`). From them come the density inside the feature against a 15 m ring around it, and the class-9 share.
- **Rule:**
  1. Wet on open-water imagery (share ≥ 0.3) or class-9 returns (share ≥ 0.2).
  2. Dry on dry imagery (share ≤ 0.1), even if the returns are sparse.
  3. Wet on sparse returns (inside/ring ≤ 0.5) when the imagery is missing or unclear.
  4. Without imagery, dry only if the LiDAR says dry and the source tags the feature intermittent.
  5. Otherwise wet.
- **A dry feature** keeps its ID and polygon but becomes an opaque `dry_bed`:
  - draped on the terrain at +0.05 m;
  - vertex colours from the 1 m ortho, blurred by 2 m and blended 80% from a sand colour (`water.dry_bed`);
  - `level_source = dry_bed`, no water level, and the evidence in `reconstruction_params`.
- **QA:** every decision is listed in `water_qa.json` under `wet_or_dry`.

#### Sentinel-2 water evidence (ADR 0067)

Where the profile locks a `satellite_series` source (`copernicus.sentinel2_l2a_2023`; at present `us-tucson` and `us-catalina-foothills`), the water stage adds a third kind of evidence (`water/satellite.py`).
- **Scenes:** one Sentinel-2 L2A scene per 2023 date with at most 30% cloud, whose granule contains the AOI. They come from Earth Search with no keys, and are read as AOI windows (one resumable step per scene).
- **Water frequency:** on a 10 m grid in the region CRS. A pixel is clear where the scene classification is 2, 4, 5, 6, 7 or 11, and water where it is clear and NDWI (B03, B08) > 0. The frequency is water scenes / clear scenes. A feature's evidence is the highest frequency among the pixels it touches that have at least 5 clear scenes.
- **Rule:** only where there is no imagery evidence.
  - Wet if the frequency is ≥ 0.15, unless the LiDAR says dry.
  - Dry only if the frequency is ≤ 0.05 **and** the feature is tagged intermittent (and the returns are not sparse).
  - "No water seen" alone is never dry: at Christchurch, Sentinel-2 saw no water on the Avon River or on 22 of 22 drains.
- **Comparison:** each decision also records `s2_only` and `s2_lidar`, what Sentinel-2 alone and with the LiDAR would decide. `water_qa.json` gains a `sentinel2_check` table of agreement with the build's decisions. Tucson: 84% (S2 only) and 89% (S2 + LiDAR). Catalina Foothills: 92% and 93%.

#### Mesh and heights (ADR 0017)

Water uses the transport `drape` function with its own settings:

| Parameter (`water`) | Value | Meaning |
|---|---|---|
| `surface_offset_m` | 0.05 | water surface above its level or the terrain |
| `segment_m` | 2.0 | boundary densification |
| `steiner_m` | 3.0 | interior Steiner grid |
| `min_class9_points` | 20 | class-9 points needed for a LiDAR level |
| `gap_line_buffer_m` | 3.0 | QA: a water line or class-9 point within this of a surface counts as covered |

- **Polygons:** Z = max(level, leaf terrain) + 0.05 m, followed by the lift passes (up to three, probing triangle centroids, edge midpoints and a 0.5 m grid). The surface is exactly flat at level + 0.05 m wherever the terrain is below the level. It follows the terrain only where the terrain would otherwise cover the water: bank strips inside the polygon, or a DEM interpolated over the water. Without this, a flat surface was hidden over 35% of the POC's water area.
- **Channels:** Z = max(bilinear DEM, leaf terrain) + 0.05 m, followed by the same lift passes.
- **Normals:** all water normals point straight up (local ENU +Z, `level_normals`), so water shades as a level surface even where its mesh follows the terrain.

#### Appearance

All appearance values come from the style's `water` section (`styles/default.json`):

| Key | Default | Use |
|---|---|---|
| `colour` | `#3d5f73` | deep colour |
| `alpha` | 0.85 | alpha of every vertex colour; the material is alpha-blended and single-sided |
| `roughness` | 0.35 | material roughness |
| `shore_colour` | `#6a8f8c` | colour at the bank (optional) |
| `gradient_m` | 30.0 | shore-to-deep distance |
| `far_colour` | `#2b4d66` | open-water colour (optional) |
| `far_gradient_m` | 400.0 | deep-to-far distance beyond `gradient_m` |
| `sediment` | colour `#9a8a62`, reach_m 400.0, strength 0.7 | river-mouth tint (optional) |
| `ripple` | seed 0, tile_m 24.0, contrast 0.25 | tiling texture (optional) |

The Canterbury style sets darker grey-green colours (`#41494c`, shore `#5e6d69`, far `#363f45`) and sediment `#8c7f60` at strength 0.65. The Switzerland and Luxembourg styles set no far colour and no sediment ([ADR 0047](decisions/0047-northland-rural-appearance.md): the Limmat flows out of the lake, and mouths have no direction).

**Shore gradient** ([ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 13):

- **Distance:** for each vertex of a polygon surface, the distance to the nearest edge of the whole feature's polygon (banks and islands, not tile cuts), found with an STRtree of its ring segments.
- **Colour:** RGBA = shore + (deep − shore)·t, with t = clip(d / `gradient_m`, 0, 1)^0.6. The exponent makes the change quick near the bank.
- **Far colour:** with `far_colour` set ([ADR 0047](decisions/0047-northland-rural-appearance.md), dev issue 52), the colour continues linearly from deep to far over the next `far_gradient_m`: t2 = clip((d − `gradient_m`) / `far_gradient_m`, 0, 1). Open water darkens away from the shore.
- **Channels** are too narrow for a gradient. They take the colour halfway between deep and shore.

**Sediment tint** ([ADR 0047](decisions/0047-northland-rural-appearance.md)):

- **Which bodies:** water polygons other than rivers. Polygons whose `subtype` is `river`, `stream` or `canal`, and channels, are not tinted.
- **Mouths:** the points where river or stream lines cross the body's boundary or end inside it, plus the shared boundary (within 1 m) of river or stream polygons touching it, sampled every 10 m. A feature counts as a river or stream by its `subtype` or its `class`.
- **Blend:** each vertex is blended toward the sediment colour with weight w = strength · (1 − clip(d / reach_m, 0, 1))^1.5, where d is the distance to the nearest mouth. The plume has a soft edge.

**Ripple texture:**

- **Image:** a procedural 256 × 256 JPEG. Two Gaussian-filtered noise fields with wrap-around (wave crests stretched along one axis, plus finer chop) are combined through tanh. Luminance is 1 − contrast·0.5·(1 − shade), slightly cooler in the troughs. The image tiles seamlessly and is seeded from `ripple.seed`.
- **UVs:** world x and y divided by `tile_m`, shifted by a whole number of tiles per piece, so the pattern is seamless across tiles and stays precise in float32.
- **Average colour:** the texture darkens on average, so vertex colours are divided by the texture's mean brightness (capped at 255), and the average colour stays the style's.

#### QA and records

- **Terrain coverage** (polygons only): samples on a 1 m grid inside each surface. `terrain_above_share` is the share where the leaf terrain is above level + 0.05 m. `terrain_within_offset_share` is the share where the terrain is within 0.05 m of it (a z-fighting risk). Both are area-weighted in the summary. `draped_vertex_share` is the share of vertices lifted off the level.
- **Class-9 coverage:** `class9_outside_share` is the share of class-9 points in the AOI more than `gap_line_buffer_m` (3 m) from any water surface.
- **Gap lines:** for every water line in the AOI, the length not within 3 m of any surface (polygons and channels).
- **Summary:** polygon and channel counts and areas, and level sources. A `sediment` block records whether the tint is on and how many bodies have mouths.
- **Property table:** `feature_id, feature_type` (`water`), `name, class, source_provider, source_record_id, height_m` (null), `height_confidence` (the level confidence), `lod` (`n/a`), `reconstruction_method, synthetic_appearance` (1), `style_profile`.
- **Companion** (one row per surface):
  - geometry and `tile_ids`;
  - `surface_elev_at_point_m` (null for channels);
  - `water_level_m, level_source, class9_points, confidence_level`;
  - `terrain_above_share, draped_vertex_share, is_intermittent, area_m2, subtype`;
  - `reconstruction_params` and `style_choices` as JSON (colours, gradients, sediment where mouths exist, ripple);
  - `fallback_reason`.

### Inputs and outputs

**Reads:**

- `work/features/<fp16>/water.parquet`: Overture water polygons and lines, with `class`, `subtype`, `is_intermittent` and source columns.
- `work/prepare/<fp16>/dem_1m.tif`, and the prepared LiDAR tiles in `work/prepare/<fp16>/lidar/`, read for class 9.
- The leaf terrain meshes from `work/terrain/<fp16>/_mesh/<leaf>/`.
- `config/pipeline.yml` (`water`) and the style's `water` section.

**Writes** (in `work/water/<fp16>/`):

- `tiles/2/<ix>_<iy>.glb`: per-vertex RGBA, up-pointing normals, the optional repeating ripple texture with UVs, and feature IDs.
- `tileset.json`: the layer tileset.
- `_companion.parquet`: GeoParquet, zstd.
- `water_qa.json`.
- `_class9/<tile>.npy`: class-9 points per LAZ tile (resumable steps).

### Limitations

- **One level per polygon:** a polygon has a single level. A long river polygon with a real gradient is flat at its median class-9 height, and follows the terrain only where the terrain rises above that level.
- **DEM P5 fallback:** the fallback level lies below most of an interpolated DEM. Such surfaces depend on the terrain clamp, and their confidence is low (0.4).
- **Channel widths:** widths are by class, not measured. A channel is not cut where a drain passes under a road in a culvert; the road (+0.15 m) is drawn over it.
- **Intermittent water:** an intermittent body gets a water surface unless the evidence shows that it is dry, in which case it is drawn as a dry bed (ADR 0066).
- **Colour from the imagery** (`water.observed_colour`): the median of the photo inside the body. It is read 30 m inside the outline, or closer to the bank where that leaves less than 10% of the body. Trees, boats and bridges over the water are left out by the measured surface model, where the site has one. Parts of one river that touch and have the same name share a colour. A body with too little to see keeps the style's colours ([ADR 0097](decisions/0097-br-region-and-no-lidar-sites.md), amended). Trees that the LiDAR survey does not show can still tint a small body.
- **Shading:** the shore gradient measures distance to the polygon edge, not water depth. The sediment tint has no flow direction, so it is also applied where a river flows out of a lake; the Swiss style turns it off for that reason.
- **No hull fallback:** water is built only where Overture has polygons or lines. A concave-hull fallback from class-9 points is not implemented.

### Implementation

- `three_dgeo_tiles/water/stage.py:WaterStage.run`: orchestrates polygons, channels, class-9 levels, the drape, shading, GLBs, companion and QA.
- `three_dgeo_tiles/water/stage.py:channels`, `channel_width`: buffer water lines to their class width (ADR 0023).
- `three_dgeo_tiles/water/stage.py:class9_points`: PDAL worker that extracts class-9 points of one LAZ tile.
- `three_dgeo_tiles/water/stage.py:water_level`: class-9 median level, else the DEM 5th percentile.
- `three_dgeo_tiles/water/stage.py:point_counts`, `WaterStage._states`: first-return counts per tile, and the wet-or-dry decision per surface (ADR 0066).
- `three_dgeo_tiles/water/satellite.py`; `three_dgeo_tiles/water/stage.py:WaterStage._water_frequency`, `sentinel2_check`; `three_dgeo_tiles/sources/stac_series.py`: Sentinel-2 water frequency and the comparison (ADR 0067).
- `three_dgeo_tiles/water/dryness.py:decide`, `imagery_evidence`, `PointCounts`, `bed_colours`: the rule, its evidence and the dry-bed colours.
- `three_dgeo_tiles/prepare/dsm.py:ndwi_raster`, `index_raster`: the NDWI raster from the imagery's green and NIR bands.
- `three_dgeo_tiles/water/observed.py:observed_colours`, `hidden_pixels`: each water body's colour in the imagery (ADR 0097).
- `three_dgeo_tiles/water/stage.py:shore_distance`, `graded_colours`: vertex distance to the banks; shore, deep and far colour ramp.
- `three_dgeo_tiles/water/stage.py:outlets`, `sediment_tint`: river-mouth points and the sediment blend (ADR 0047).
- `three_dgeo_tiles/water/stage.py:WaterStage._qa`: coverage, class-9 and gap-line QA.
- `three_dgeo_tiles/transport/stage.py:drape`: the shared drape with lift passes (ADR 0017).
- `three_dgeo_tiles/textures.py:water`, `water_mean`: procedural ripple texture and its mean brightness.
- `three_dgeo_tiles/surfaces.py:non_overlapping`, `split_by_cells`, `surface_glb` (with `level_normals=True`): shared surface helpers.

## 8. Vegetation

The `vegetation` stage turns the classified LiDAR into individual trees and canopy patches, places them on the rendered terrain, and writes the `vegetation` layer: coarse canopy surfaces at L1 and L2, replaced by the trees and patches at L3 (REPLACE refinement, §8.10). Trees are low-poly archetypes generated in code; nothing is taken from third-party model libraries. The decisions are in [ADR 0018](decisions/0018-m8-vegetation.md), with later changes in [ADR 0021](decisions/0021-m10-lit-layer-textures-and-foliage.md) (foliage texture), [ADR 0035](decisions/0035-m10-streets-guide-layout.md) (trunks off public streets), [ADR 0045](decisions/0045-review-fixes-from-50.md) (no trees in buildings) and [ADR 0047](decisions/0047-northland-rural-appearance.md) (mangroves, canopy relief) and [ADR 0049](decisions/0049-mid-canopy-option.md) (mid-level canopy).

### Method

#### Parameters

From `config/pipeline.yml` → `vegetation`, and constants in `three_dgeo_tiles/vegetation/chm.py` and `archetypes.py`:

| Parameter | Value | Meaning / reason |
|---|---|---|
| `classes` | `[3, 4, 5]` | ASPRS low, medium and high vegetation ([ADR 0018](decisions/0018-m8-vegetation.md)). Where none is in the AOI (3DEP Pima County), the class-1 fallback applies. |
| `fallback` | class 1, HAG > 2 m, 1.5 m off footprints, NDVI ≥ 0.1 | Plan §6.8 step 1 ([ADR 0065](decisions/0065-us-region-and-tucson.md)). |
| `fallback.suspended` | gap 3 m, 1 m cells, 40 neighbours | Wires and bridge decks dropped before the CHM ([ADR 0068](decisions/0068-arid-vegetation.md)). |
| `fallback.min_relative_fill` | 0.25 | Peaks with a hollow crown (poles, masts) dropped ([ADR 0068](decisions/0068-arid-vegetation.md)). |
| `chm_res_m` | 0.5 | CHM cell size (m). |
| `margin_m` | 15 | Context around each L2 cell (and around the AOI for point extraction), so crowns crossing cell edges are segmented whole. |
| `trunk_sink_m` | 0.3 | Trunks and patch walls start this far below the ground, so nothing floats on sloping or coarser terrain. |
| `off_street.max_move_m` | 6.0 | Largest move of a trunk off a public street ([ADR 0035](decisions/0035-m10-streets-guide-layout.md)). |
| `canopy_relief.res_m` | 3.0 | Grid of the canopy-patch relief surface ([ADR 0047](decisions/0047-northland-rural-appearance.md)); `{}` gives flat patch tops. |
| `context` | see §8.13 | Vegetation contexts ([ADR 0073](decisions/0073-vegetation-contexts.md)). |
| `MIN_TREE_HEIGHT_M` | 3.0 | Lowest tree top (m above ground). |
| `CROWN_MASK_M` | 2.0 | Smoothed CHM above this is vegetation (crown mask, patch mask). |
| `WINDOW_BASE_M`, `WINDOW_PER_M` | 1.5, 0.1 | Tree-top window radius 1.5 m + 0.1 × h. |
| `MIN_CROWN_AREA_M2` | 4.0 | Smallest crown kept as a tree. |
| `MIN_PATCH_AREA_M2` | 10.0 | Smallest canopy patch. |
| `HIGH_DETAIL_MIN_M` | 8.0 | Trees at least this tall get the high-detail archetype. |
| `TRUNK_REL`, `TRUNK_MIN_M` | 0.08, 0.12 m | Trunk radius = 8% of the crown radius, at least 0.12 m. |
| `EDGE_CLEARANCE_M` (`layout.py`) | 0.3 | A trunk moved off a street ends this far beyond the street edge. |

#### 8.1 Vegetation points

Each prepared LAZ tile is read with PDAL 2.10 (`readers.las`, `filters.range` on `Classification[3:5]`, `filters.crop` to the AOI bounds plus `margin_m`). The points of the configured classes are saved as an `(n, 3)` NumPy array per tile. Each tile is a resumable step, run in parallel.

**Class-1 fallback** ([ADR 0065](decisions/0065-us-region-and-tucson.md), [ADR 0068](decisions/0068-arid-vegetation.md)). Where the survey has no vegetation classes, the points are class 1 above 2 m HAG, outside the footprints, on NDVI ≥ 0.1. Then:
- **Suspended points are dropped:** in each 1 m column, the points above the highest vertical gap of more than 3 m, where the 3 × 3 cells around them hold fewer than 40 such points. These are wires and bridge decks. A wire over a tree no longer lifts the tree.
- **Hollow peaks are dropped after detection:** a crown whose points above half the height per m² are below 0.25 of the window's median is a pole or a mast. Tucson: 592; Catalina Foothills: 396.

#### 8.2 Canopy height model

The CHM is built per L2 cell (512 m in all three tiling grids), over the cell plus the 15 m margin:

1. Height above ground (HAG) for every point: its elevation minus the bilinear 1 m DEM at the point.
2. Raw CHM: the maximum HAG per 0.5 m cell, negative values clipped to 0, empty cells 0.
3. Smoothed CHM: a Gaussian filter with σ = 1 cell (0.5 m).

#### 8.3 Tree tops

`skimage.feature.peak_local_max` cannot take a window that varies with height, so the window is applied in a second pass ([ADR 0018](decisions/0018-m8-vegetation.md), item 3):

1. Candidates: `peak_local_max` on the smoothed CHM with a minimum distance of round(1.5 / 0.5) = 3 cells, an absolute threshold of 3 m, borders included.
2. The candidates are visited from the highest down (ties by row, then column).
3. A candidate of smoothed height h is kept only if, within a disc of radius (1.5 + 0.1 h) m around it, no CHM cell is higher and no top has already been kept.

The pass is deterministic.

#### 8.4 Crowns and trees

- Crowns: `skimage.segmentation.watershed` on the inverted smoothed CHM, with one marker per top, masked where the smoothed CHM is above 2 m.
- A crown of at least 4 m² (cell count × 0.25 m²) is a tree:
  - **position:** the centre of the top's cell (the crown peak);
  - **height:** the maximum of the **raw** CHM inside the crown, so smoothing does not lower tree tops;
  - **crown radius:** the radius of the circle with the crown's area.
- Crowns under 4 m² are not trees, and their cells can become canopy patches.

#### 8.5 Ownership, street and building checks

Per L2 cell, for each tree:

1. **Ownership** (plan §5.2): the tree is kept only if its crown peak lies in the cell's core (half-open, `[x0, x1) × [y0, y1)`) and inside the AOI. Every tree is therefore produced by exactly one cell.
2. **Off public streets** ([ADR 0035](decisions/0035-m10-streets-guide-layout.md)): street trees are placed at their crown peak, which often overhangs the carriageway. The public street surfaces are the union of at-grade carriageways from the transport features, at the style's class widths (`layout.street_surfaces`; minor classes such as service, footway, path, cycleway, track and living_street are left out). A peak on a street moves to the nearest street edge plus 0.3 m along the same direction. The tree is dropped when that edge is more than 6 m away, or when the new point is still on a street. The feature ID stays on the crown peak, so moving the trunk does not change it.
3. **Not in buildings** ([ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 39): a tree is dropped if either its trunk or its crown peak lies inside a footprint of the buildings product (the buildings stage companion). The footprints can be newer than the LiDAR.
4. **Placement:**
   - `ground`: DEM at the (possibly moved) trunk;
   - `base`: the lower of the DEM and the rendered leaf-level terrain mesh at the trunk, minus 0.3 m;
   - `top`: `ground` + tree height.

#### 8.6 Canopy patches

Vegetation that is not part of a kept tree crown becomes canopy patches:

1. Mask: smoothed CHM above 2 m, minus the cells of every crown kept as a tree in the window (including trees owned by a neighbouring cell or outside the AOI).
2. Regions: 8-connected components; those of at least 10 m² are kept.
3. Outline: the union of the region's cells, polygonised with `rasterio.features.shapes` (an exact raster outline, not a hull).
4. Height: the 90th percentile of the raw CHM over the region's non-zero cells.
5. Clipping: to the cell core and the AOI, minus the building footprints ([ADR 0045](decisions/0045-review-fixes-from-50.md)).
6. Levels, from samples on a 1 m interior grid and the boundary densified to 1 m:
   - `ground`: median DEM over the samples;
   - `base`: the lowest of the DEM and the rendered terrain over the samples, minus 0.3 m;
   - `top`: `ground` + P90 height.
7. Patches are cut along L3 cells (256 m) and numbered per L3 cell by centroid (x, then y, rounded to 1 mm).

#### 8.7 Canopy relief

With `canopy_relief.res_m` = 3 m ([ADR 0047](decisions/0047-northland-rural-appearance.md)), a patch's top follows the ground and the canopy rather than one flat level:

- The smoothed CHM is filtered again with σ = res_m / (2 × chm_res_m) = 3 cells (1.5 m).
- On a 3 m grid over the patch (one cell of padding), the canopy height is taken from the nearest CHM cell and floored at 2 m; the ground is the DEM at the cell centre. The two grids are stored as float16 and float32.
- When the mesh is built, both are interpolated bilinearly at every vertex.

#### 8.8 Archetypes and seeded choices

Each tree draws its appearance from the style's per-feature random generator (plan §5.10): PCG64 seeded with the first 16 hex digits of `sha256("<feature_id>|<style id>@<version>|<global_seed>")`. The draws are made in a fixed order:

0. **Section** ([ADR 0074](decisions/0074-tree-context-rules.md)): the first of the style's `tree.context_rules` whose `when` matches the tree's vegetation context (§8.13) and context label gives the archetype weights, crown palettes and shape rules used below. The rule ID is recorded as `context_rule` in `style_choices`, and `vegetation_qa.json` counts the trees per rule (`context_rules`). Without a matching rule, the base section applies. This is a lookup, not a draw.
1. **Archetype** from `tree.archetype_weights`, by height band. In the default style (regional styles have their own weights where they set them):

   | Height band | round_broadleaf | conifer | columnar |
   |---|---|---|---|
   | < 6 m | 0.7 | 0.1 | 0.2 |
   | 6–15 m | 0.6 | 0.25 | 0.15 |
   | ≥ 15 m | 0.5 | 0.4 | 0.1 |

2. **Mangrove override** ([ADR 0047](decisions/0047-northland-rural-appearance.md)): if the trunk lies in a land polygon tagged `wetland=mangrove` or `natural=mangrove` (from the feature's `source_properties`), the archetype becomes `mangrove`. The override comes after the draw, so the random sequence, and every other tree's choices, are unchanged.
3. **Crown colour**: a weighted pick from `tree.crown_palette_by_archetype[<archetype>]` where present, else `tree.crown_palette`. In `default`, conifers draw from darker greens (`#263d26`–`#3b5636`), round broadleaf trees from lighter greens (`#4f7a3c`–`#86a85c`), columnar trees from mid greens and mangroves from grey-greens (`#56603f`–`#77805a`).
4. **Detail**: `high` for trees of 8 m or more, otherwise `low` (not random).
5. **Season** ([ADR 0081](decisions/0081-seasonal-tree-palette.md)), only where the style has `tree.season`:
   - **The state drawn:** `leaf_on` or `leaf_off` by `mode`. With `mode: imagery` it is read from the calendar at the middle of the imagery's capture window, from the lock. The calendar is temperate deciduous, by hemisphere: leaf-off from June to September in the south and from December to March in the north; tropics always leaf-on. A transition month is drawn as `transition_as` (leaf-on by default). A missing window, or one over 92 days, means leaf-on.
   - **Deciduous, in every season** (0.30.0): each tree draws from its own generator, seeded with `<feature_id>/season`, whatever the state drawn. It is deciduous with its archetype's `deciduous_share`. Where a taxon is drawn from the style's species weights (§8.14), the taxon's leaf habit in `vegetation/library/taxa.json` (`D` or `E`) decides instead; the share is drawn either way, so the stream is the same. A tree is therefore deciduous, and its detail model the same, in a leaf-on and a leaf-off build: a deciduous tree never gets an evergreen model (`"evergreen": true` in `tree_models.json`), in either season.
   - **Leaf-off draw:** with a leaf-off state, a deciduous tree is bare and takes a colour from `leaf_off_palette` in place of step 3's, from the same generator.
   - **No other draw changes,** so merged-mesh leaf-on output is the same as without the option; with instancing on, only the choice among detail models differs.
   - **Deciduous conifers** (*Taxodium*, *Metasequoia*, *Larix*) have their own models in the library. Without instancing they are drawn as conifers.
   - **Recorded:** `leaf_off: true` in `style_choices`, and a `season` block in `vegetation_qa.json` (capture window, state, source, `leaf_off_trees`).
   - **Not measured phenology:** Sentinel-2 greenness was tested and rejected (the ADR gives the numbers).
   - **Time slider** (`mode: time_slider`, [ADR 0092](decisions/0092-autumn-phenology-time-slider.md); needs instancing): one tileset, and the viewer draws the season. Trees are drawn in leaf; deciduousness is drawn as above.
     - **Site dates (Model T):** from `vegetation.phenology.monthly_c`, twelve monthly mean temperatures (ERA5 1991–2020, cited in `source`), interpolated to days. The peak of autumn colour is the first day, from 20 July (north-equivalent; southern sites are shifted by 182 days), on which the mean falls to T* = 10.5 + 0.2 (45 − |lat|) °C. The spring base is the day it rises through 10 °C, plus 7 days. The coldest month sets the regime: tropical (≥ 18 °C; no autumn), mild (≥ 10 °C; colour at 0.3 strength, dates spread ×2, bare for 60 days where there is no spring crossing), maritime (≥ 6 °C; 0.7) or continental (1.0). Any of these can be set in the config (`threshold`, `spring_c`, `peak_day`, `spring_day`). Without normals, a latitude-only fit is used and flagged as low confidence.
     - **Tree profiles:** `phenology_profiles.json` (genus and species groups; built by `scripts/phenology/build_profiles.py`): up to four colours and day offsets from the site's peak (colour start, peak, end of leaf fall) and from the spring base (leaf-out). A tree's profile is its drawn taxon's species group, else its genus, else a generic one.
     - **Per tree:** a deciduous tree gets a code, (profile index + 1) × 64 + jitter + 32, with a jitter of ±6 days drawn from its own generator (`<feature_id>/phenology`); evergreens get 0. The code goes in a second instance feature-ID set (`_FEATURE_ID_1`, label `phenology`) on the leaf nodes; each model's leaves and bark are separate nodes, and the bark carries 0.
     - **Viewer:** the vegetation layer's `extras.phenology` carries the site's dates and the profiles. `viewer/season.js` runs the sum on the GPU for the chosen day: between colour start and the end of leaf fall the leaves blend through the profile's colours (mixed with summer green by the regime's strength), and after the peak they thin out to bare; they stay bare until leaf-out. Merged trees further away carry the season codes too (ADR 0095). The mid-level canopy stays as built.
     - **Recorded:** a `phenology` block in `vegetation_qa.json` (the site's dates, regime and source; trees per profile).

The archetypes are surfaces of revolution (lathed profiles), closed and wound outwards, built in a unit frame (trunk base at the origin, top at z = 1, crown radius 1):

| Archetype | Trunk top (fraction of height) | Crown profile | Crown radius used |
|---|---|---|---|
| `round_broadleaf` | 0.45 | ellipsoid, centre 0.63, half-height 0.37 | crown radius |
| `conifer` | 0.2 | low: one cone from 0.12 (radius 1 at 0.15) to the apex; high: two stacked cones | crown radius |
| `columnar` | 0.2 | ellipsoid, centre 0.56, half-height 0.44 | crown radius × 0.6 |
| `mangrove` | 0.25 | ellipsoid, centre 0.6, half-height 0.4 | crown radius × 1.15 (neighbouring crowns merge) |

- High detail uses 10 sides around the crown and 5 around the trunk, with 5 latitude rings on ellipsoids (4 for mangroves). Low detail uses 6 and 4 sides and 3 rings.
- Placing a tree scales the unit mesh horizontally by the crown radius (crown vertices) or the trunk radius (trunk vertices), and vertically by `max(top − base, 0.5)` m.
- Vertex colours (`COLOR_0`): the style's `trunk_colour` (`#5b4636` in `default`) on trunk vertices, the crown colour on crown vertices.

#### 8.9 Canopy patch meshes

Each patch polygon is simplified (0.25 m; holes, such as those cut for buildings, are kept) and becomes a closed shape ([ADR 0018](decisions/0018-m8-vegetation.md), item 7):

- **Cap:** a constrained triangulation (1 m boundary segments, 2 m Steiner spacing). Vertex height rises from the wall top to the cap top with a sine profile over the first 1.5 m from the edge, so the silhouette is rounded.
- **Walls:** from `base` to 85% of the height, along every ring densified to 1 m (`archetypes._patch_wall`). The exterior's walls face out and a hole's walls face into the hole.
- **Flat patches:** the wall top is `base + 0.85 (top − base)` and the cap top is `top`.
- **With relief:** the levels are local, `ground(x, y) + 0.85 h(x, y)` and `ground(x, y) + h(x, y)`, never below `base`.
- Colour: the style's `canopy_colour` (`#4f6f3d` in `default`).

#### 8.10 Mid-level canopy surfaces (L1, L2)

On by default (`vegetation.mid_canopy`, [ADR 0049](decisions/0049-mid-canopy-option.md), dev issue 52). Distant forest is otherwise only the ground texture until the L3 trees load.
- **Blocks:** each L2 cell job also returns 2 m block means of canopy share, canopy height and ground (`vegetation/midcanopy.py:cell_blocks`). These are put together into one mosaic (`Mosaic.build`). Blocks whose centre lies in a building footprint lose their canopy (`Mosaic.without`), and the mosaic is averaged to each level's grid (L1 8 m, L2 4 m, `Mosaic.level`).
- **Surface** (`midcanopy.surface`): a height field over the cells with canopy (share and height above the thresholds; `min_height_m` 2 m). Node tops sit at ground + the mean canopy height, with walls to 0.5 m below the ground at the edges. There is one feature per tile, `canopy:<lidar source>:<tile id>:0`, class `canopy_surface`.
- **Colour** (`stage.tree_mean_colour`): each vertex takes the crown-area-weighted mean colour of the L3 trees in its level-grid cell and the eight around it. Where there are no trees, the style's crown palette is used, keyed by a hash of the node. The colour is multiplied by `shade` (0.8), because the surface faces the sun while real crowns are partly self-shadowed.
- **Layer:** the vegetation tileset refines **REPLACE**, with errors {L1: 100, L2: 40, L3: 0} and a root of 400, so an L3 tile's trees and patches replace the surface over its extent. With `enabled: false`, the layer is L3-only ADD with root error 40.
- **Cost at Northland rural (35 km²):** +203 tiles, +2.5 M triangles, +10% vegetation layer and +5% product size (ADR 0049).

#### 8.11 Foliage texture

With the style's optional `tree.foliage_texture` ([ADR 0021](decisions/0021-m10-lit-layer-textures-and-foliage.md); `default`: seed 0, `repeat_m` 2.0, contrast 0.45), trees and patches share one tiling texture, multiplied by the vertex colour:

- **Image:** 256 × 256 JPEG (Pillow, quality 85). Built from wrapped Gaussian-filtered noise with PCG64 seed `seed`: clumps (σ = 8 px), single leaves (σ = 2 px), mixed 0.55 / 0.45 and contrast-stretched by 1.8, with luminance `1 − contrast × (1 − shade)`. A third field (σ ≈ 21 px) shifts red and blue by ±3% for a slight warm tint. Every filter wraps, so the tile is seamless. The image is near white (mean brightness about 0.8), so the style colour stays the colour.
- **Texture coordinates** in metres, divided by `repeat_m`:
  - Around a trunk or crown, u runs over the widest circumference rounded to a whole number of repeats. One count is used for every ring of the part, because different counts per ring shear the texture.
  - v is metres above the base.
  - Each ring repeats its seam vertex. Poles and cap centres get one vertex per segment, at the segment's middle angle, so a fan triangle never spans the whole texture.
  - Patch caps use plan x and y. Patch walls use arc length and height, keeping the closing vertex so u does not wrap.
- **Without the key** (for example `canterbury`), the meshes use the original topology without seam or pole vertices, and the trees are vertex-coloured only.

The trunk shares the material; on the brown trunk colour the same texture reads as bark.

#### 8.12 Tiles, IDs and metadata

- **Feature IDs** (plan §5.5):
  - trees: `tree:<lidar source id>:<E>_<N>`, from the crown peak rounded to 0.5 m;
  - patches: `canopy:<lidar source id>:<tile id>:<n>`.

  The stage fails if two features share an ID.
- **GLB tiles:** one per L3 cell, holding every tree whose trunk lies in the cell and every patch piece of the cell. All features are merged into one smooth-shaded primitive with one material (`vegetation`, roughness 0.9, with the foliage texture if set). Each feature's vertices carry its own `_FEATURE_ID_0` and property-table row, so trees can be picked without GPU instancing. Encoding as in `pipeline.yml` → `gltf` (KHR_mesh_quantization and EXT_meshopt_compression; [ADR 0026](decisions/0026-m10-glb-compression.md)).
- **Properties:**
  - trees: `feature_type` `tree` and `class` the archetype; patches: `feature_type` `canopy` and `class` `canopy_patch`;
  - both: `height_source` `lidar_percentile`, `height_confidence` 0.8, `lod` `n/a` and `synthetic_appearance` 1;
  - `reconstruction_method` names the method, and for trees the archetype and detail.

#### 8.13 Vegetation contexts

Each tree gets one context, recorded as `vegetation_context` in its `style_choices` and counted in `vegetation_qa.json` (`contexts`) ([ADR 0073](decisions/0073-vegetation-contexts.md)). The tree's position is its CHM peak (before any move off a street). The first rule that matches wins:

| Order | Context | Rule |
|---|---|---|
| 1 | `mangrove` | inside the mapped mangrove area (§8.8) |
| 2 | `wetland` | inside a land or land-use polygon of a wetland class (`wetland`, `marsh`, `swamp`, `bog`, `fen`, `reedbed`, `wet_meadow`, `saltmarsh`, or subtype `wetland`), or in a 100 m context cell with a WorldCover herbaceous-wetland share ≥ `wet_cell_share` (0.5) |
| 3 | `riparian` | within `riparian_m` (15 m) of a mapped water feature, line or polygon, except swimming pools, fountains and reflecting pools |
| 4 | `park` | inside a park, pitch, playground, recreation ground, golf course (fairway, green, tee, rough, bunker), cemetery, dog park, village green, common, zoo or botanical garden (Overture class), or subtype `park`, `golf` or `cemetery` |
| 5 | `woodland` | inside a `wood` or `forest` polygon (or subtype `forest`), or where the context label is `woodland` |
| 6 | `street_tree` | built context label, and within `street_m` (6 m) of a carriageway surface (motorway to living street and their links; not footways, cycleways or service lanes), or in a row (below) within `street_row_m` (12 m) of one |
| 7 | `shelterbelt` | rural context label (`agricultural`, `green_open`, `scrub_bare`, `sparse_built`) and in a row |
| 8 | `garden` | built context label |
| 9 | `other` | anything else: paddock trees, trees in scrub, unlabelled ground |

- **Context labels:** the street block's label at the tree, else the 100 m cell's (as for buildings, ADR 0072). Built labels are the seven urban LCZ-like labels plus `sparse_built`.
- **Rows** (shelterbelts and avenues):
  - **Linking:** crowns whose edges are at most `row_gap_m` (3 m) apart are linked into groups.
  - **Group test:** a group of at least `row_min_trees` (5) is a row candidate when the union of its crowns, of area A and perimeter P, has an effective width 2A/P ≤ `row_max_width_m` (12 m), an effective length P/2 ≥ `row_min_length_m` (50 m), and a median tree height ≥ `row_min_height_m` (6 m).
  - **Straightness:** within a candidate, a tree is in the row where the group is locally straight: at least three fellow members within `row_window_m` (25 m), whose minor/major principal variance ratio is ≤ `row_max_spread` (0.1).
  - **Why:** the width and length tests follow L-shaped belts and paddock networks; the straightness test rejects meandering chains of bush and scrub along gullies; the height test rejects low hedges and short desert trees along driveways.
- **Spike** (the same rules on cached stage outputs, 19 December 2026):

  | AOI | Trees | Street | Garden | Park | Riparian | Woodland | Shelterbelt | Other |
  |---|---|---|---|---|---|---|---|---|
  | Kaiapoi | 16,761 | 9.7% | 52.7% | 9.1% | 12.3% | 6.2% | 2.1% | 8.0% |
  | Christchurch | 68,001 | 17.8% | 59.8% | 13.9% | 6.8% | 1.2% | 0.1% | 0.6% |
  | Northland rural | 297,952 | – | – | 0.0% | 2.5% | 69.2% | 0.4% | 22.4% |
  | Tucson | 21,049 | 20.5% | 59.2% | 4.4% | 8.2% | 0.3% | 0.3% | 7.1% |
  | Catalina Foothills | 47,565 | 10.1% | 65.7% | 9.2% | 11.0% | 2.3% | 0.5% | 1.1% |
  | Zurich | 14,599 | 30.2% | 49.2% | 7.6% | 8.3% | 2.9% | 0.0% | 1.7% |

  Northland also has 5.2% mangrove and 0.3% wetland; Kaiapoi has 2 wetland trees.
- **Styles can use it** (opt-in, [ADR 0074](decisions/0074-tree-context-rules.md)): a style's `tree.context_rules` select the tree section by context (§8.8). Without rules, appearance is unchanged.

#### 8.14 Instanced detail trees (opt-in)
Off by default (`vegetation.instancing.enabled: false`). The `detailed` preset, `--detail` and `--season` turn it on. The spike is in [ADR 0082](decisions/0082-instanced-detail-trees-spike.md); phase 1 is in [ADR 0086](decisions/0086-instancing-phase1-library-tint.md) , [ADR 0088](decisions/0088-tree-library-a2-pine-and-photo-textures.md), [ADR 0089](decisions/0089-tree-library-a3-desert-plants-and-textures-from-anywhere.md) and [ADR 0090](decisions/0090-tree-library-model-batch.md). Every model, with its source, licence and an example render, is in the [vegetation catalogue](catalogue/vegetation.md).
- **Detail tiles:** below each L3 cell (or the listed `cells`), the L3 tile refines (REPLACE) to detail tiles. The distance at which they appear is `instancing.detail_distance_m`, 1000 m (ADR 0101). Each holds the cell's canopy patches and the trees of archetypes without a model, as merged meshes, plus one `EXT_mesh_gpu_instancing` GLB of every other tree.
- **Species mix from open data** (opt-in, [ADR 0113](decisions/0113-species-priors.md)): `species-priors` takes the genus and species counts of the nearest city with an open tree inventory (within 50 km, unless you set `--max-km` or name a city), and writes them as weights for the site (`vegetation/priors.py`). It uses 79 inventories from 74 cities, each credited by name; three samples of notable or arboretum trees are left out. GBIF records are a separate, weaker layer. The inventories were found partly through the source list of the Global Urban Tree Inventory ([Ossola et al. 2020](https://doi.org/10.1111/geb.13169)), and the city names in the GBIF layer come from the same list; none of its species records, counts or coordinates are used. The [tables' page](reference/species-priors/README.md) describes the method.
- **Models (data):** `vegetation/library/models.json` has one entry per model: its source (exported or generated), leaf and bark kinds, the crown shapes it stands in for, species, and an optional height range. The [vegetation catalogue](catalogue/) shows them all. The first ones were these: `round_broadleaf` has oak, ash, jacaranda and tī kōuka; `columnar` has aspen; `conifer` has a narrow pine and a mature Monterey pine; and the arid archetypes have desert plants (ADR 0089): `columnar_succulent` a saguaro, `desert_broadleaf` palo verde and mesquite, `desert_shrub` creosote, prickly pear and ocotillo. The saguaro, prickly pear and ocotillo are generated in code (`vegetation/desert_models.py`); entries with `"stretch": false` (the saguaro) are scaled to the tree's height only, since the CHM blurs a narrow column into a wide crown. The model batch (ADR 0090) adds a pōhutukawa spreading dome and a small multi-stem tree (to 8 m) to `round_broadleaf`, and fan and feather palms (`vegetation/rosette_models.py`) to `palm`. Weeping, rain tree, crownshaft palm and tree fern are in the library with `"by_shape": false`: never chosen by crown shape alone, only through a taxon. **Species weights** ([ADR 0091](decisions/0091-species-points-and-style-species-weights.md)): a style's `tree.species_weights` (genus or species → weight, from an inventory's counts) draws a taxon for each tree among those whose crown form (`vegetation/library/taxa.json`, `vegetation/taxa.py`) has the tree's archetype, from the tree's own `species` stream, so no other choice changes; the model is then chosen among that taxon's models. The draw is recorded as `style_choices.taxon_drawn`: a composition prior, not an identification. `canterbury` carries Christchurch City Council counts and `sonoran` City of Tempe counts. `choose_model` picks among a shape's models by crown-radius-to-height ratio: every model within 0.15 (log) of the closest is equally likely, drawn from the tree's seed. A model whose height range excludes the tree is used only when none fits. The model is scaled to the tree's height, and the crown is stretched toward its measured radius by at most 30%. `style_choices.detail_model` records the model.
- **Tint:** leaf textures are neutral (mean 0.85). Each crown colour gets one leaf material with `baseColorFactor = colour / 0.85`, so a detail tree has its merged tree's colour, seasonal palettes included. Leaf-off trees draw their bark only.
- **Budget:** at most `max_triangles` (2 M) per detail tile. A quarter over budget is split into its quarters, up to `max_depth` 2. Tiles still over budget are listed in the QA.
- **Textures:** generated, or photo textures from `textures_dir` (`scripts/spike_instancing/make_textures.py`, sources from anywhere, CC0, CC BY or public domain, no share-alike without the owner's approval): needle cards from a *Pinus radiata* herbarium scan; oak, aspen and ash leaves from herbarium sheets and a botanical plate; fine leaflets (desert plants and jacaranda) from a velvet mesquite leaf; saguaro skin and prickly pear pads (opaque, made neutral so the crown colour tints them); pine, tī kōuka, broadleaf and mesquite bark. Each is listed with its source, author and licence in `library.json`, and credited in the product's `ATTRIBUTION.md` and `attribution.json` (`assets`). Every material has a generated default.
- **Library:** the models and textures are a versioned library (`trees`, its version in `vegetation/library/VERSION`, ADR 0111) with a sha256 per file; a version is written once. With instancing on, the stage fingerprint includes the library version, every model file, `tree_models.json`, the texture records and the code that generates models and textures, so a library change rebuilds the detail tiles. `bundle` mode copies the files the tiles use into the layer (`assets/trees/<version>/`), with a `library.json` that lists only those (ADR 0149 section 4). The set is filled where each tile writes a link, so every link has its file, and the photo credits come from the same set. `shared` mode keeps one whole copy per data directory, which publish places at `<output>/libraries/trees/<version>/`; the manifest lists it under `libraries`.

### Inputs and outputs

Inputs:
- `work/prepare/<fp16>/lidar/*.laz`: the prepared LiDAR tiles. Also the prepared 1 m DEM GeoTIFF (`prepare` output `dem`).
- `work/features/<fp16>/`: `transport` (for the street surfaces) and `land` (for mangrove polygons), GeoParquet.
- `work/terrain/<fp16>/_mesh/<leaf>/*.npz`: the rendered leaf-level terrain meshes, sampled for trunk and patch bases.
- `work/buildings/<fp16>/_companion.parquet`: footprints of the buildings in the product.
- The style profile: section `tree`, and `road` (class widths for the street surfaces).
- The lock: the source with role `lidar` gives the source ID in feature IDs and attribution.

Outputs, in `work/vegetation/<fp16>/`:
- `_points/<tile>.npy`: vegetation points per LAZ tile (intermediate).
- `_steps/*.json`: resumable step results per LAZ tile and per L2 cell. They hold the trees and patches (WKB hex, relief grids base64), so a killed run resumes.
- `tiles/<level>/<ix>_<iy>.glb`: one GLB per L3 cell, plus one per L1 and L2 cell with a canopy surface.
- `tileset.json`: the layer tileset (explicit quadtree; REPLACE with the mid-level surfaces, ADD without).
- `_companion.parquet`: GeoParquet (zstd) with one row per feature. Trees are trunk points and patches polygons, with `ground_elev_m`, `base_elev_m`, `top_elev_m`, `area_m2` and `tile_ids`. Trees also have `crown_radius_m`, `crown_area_m2`, `surface_elev_at_point_m` (the tree top), `style_seed` and `style_choices` (archetype, detail, crown colour), and `species_source` (where the species came from: `user`, `recorded`, `city`, `local_land_cover`, `global_land_cover` or `generic`). A tree drawn with a library model in the detail tiles also has `model_name`, `model_version` and `model_sha256` (the pinned 3DGeo-Flora release's version and digest, ADR 0150 part 2); without one they are null. The tiles' property tables carry `species_source`, `model_name` and `model_version` but not the digest; the manifest's `models` lists each model used once, with its scientific name (from `catalogue.json`), digest, licence and credit. `reconstruction_params` records `chm_res_m` and `classes`. `licence_refs` lists the LiDAR and DEM sources, and for a tree the sources that decided its species or leaf habit (§11, *Licence provenance*).
- `vegetation_qa.json` records:
  - counts of points, detected tops, crowns under 4 m², trees by archetype and by height band (3–6, 6–15, ≥ 15 m);
  - trees dropped in buildings, and trees moved or dropped by the street rule;
  - patch count and area, tree height median, P95 and maximum;
  - tile count and GLB sizes;
  - `mid_canopy.levels`: tiles, triangles and canopy area per level.

### Limitations

- **No ground truth.** Detection is tested on synthetic data (recall ≥ 0.9, at most 10% extra tops) and by screenshot review ([ADR 0018](decisions/0018-m8-vegetation.md)). Plan §6.8 sets no accuracy threshold.
- **The class-1 fallback is coarser.** Without vegetation classes, the trees are unclassified points on green NDVI, minus wires and poles (ADR 0065, ADR 0068). Shade sails over planting, or a pole in a hedge, can still pass.
- **A single-scale detector.** Multi-stemmed trees and dense stands are split or merged according to the local-maximum window. Tall objects of classes 3–5 that are not trees (masts misclassified as vegetation) can become trees. In Kaiapoi only 6 objects over 20 m had crowns under 8 m² (`docs/history/status-log.md`, M8).
- **Generic shapes.** Trees are one of eight archetypes, scaled to the crown height and the radius of an equal-area circle: round broadleaf, conifer, columnar, mangrove, and the arid palm, desert broadleaf, desert shrub and columnar succulent ([ADR 0068](decisions/0068-arid-vegetation.md)). Crown shape, asymmetry and species are not measured. The archetype and colour are random draws by height band, not a classification (`synthetic_appearance = 1`). The exception is a style's `shape_rules`: the Sonoran profile makes a tree at least 8 m tall with crown/height under 0.15 a palm. Saguaros (0.4 m wide) are rarely detected; where they appear, they are drawn.
- **Crowns of at most the margin.** A crown that reaches more than 15 m beyond its L2 cell is cut at the window edge, so its area, and therefore its crown radius, is underestimated.
- **Time mismatch.** Positions follow the LiDAR epoch, not the aerial photo or newer footprints. The building check removes trees where newer buildings stand, but not trees felled for other reasons.
- **Street moves are geometric.** A trunk is pushed to the nearest edge of the street union. It can end up in a driveway, a neighbouring building's yard or across a median. Trees whose nearest edge is more than 6 m away are dropped.
- **Coarse surfaces are approximate.** On a 4–8 m grid, a surface cell can still overlap the edge of a building footprint; the integration test allows at most 2% of the building area. They show canopy relief, not individual crowns.
- **Patch levels.** Without relief, a patch has one flat top at median ground + P90 height, which is poor on slopes. With relief, the top follows the smoothed CHM on a 3 m grid and does not show individual crowns.
- **Contexts follow mapped data and rules, not ground truth** ([ADR 0073](decisions/0073-vegetation-contexts.md)).
  - **Mapping gaps:** parks, woods and wetlands are only as complete as OpenStreetMap.
  - **Street trees:** without road-reserve boundaries, a street tree is any tree near a carriageway in built ground, so front-garden trees within 6 m of the road count too.
  - **Shelterbelts:** within about 25 m of a sharp corner, a belt is not locally straight and is missed.
  - **Not used:** canopy patches get no context, and the NZ LCDB is not used. Leaf type is used only for leaf habit in seasonal products (ADR 0104).
- **Instancing is opt-in** (§8.14). By default every tree is a full mesh in a merged primitive. This keeps picking simple but makes vegetation GLBs among the larger layers (Kaiapoi: 98 tiles, 36 MB textured; [ADR 0021](decisions/0021-m10-lit-layer-textures-and-foliage.md)). Detail models exist for every archetype; the mangrove model is used only where species weights call for it. Within an archetype the model is chosen by crown shape only, so a regional form (tī kōuka, pōhutukawa) also appears where it does not grow, unless the style carries species weights (ADR 0091). Drawn taxa follow an inventory's composition, not the tree actually standing there; species points (planned) will place observed taxa.

### Implementation

- `three_dgeo_tiles/vegetation/stage.py:VegetationStage.run`: orchestrates the stage. Builds the point and cell jobs, the street surfaces and building footprints, then the archetypes and colours, the GLBs, tileset, companion and QA.
- `three_dgeo_tiles/vegetation/stage.py:vegetation_points`: worker; PDAL extraction of the vegetation classes from one LAZ tile to `.npy`.
- `three_dgeo_tiles/vegetation/stage.py:vegetation_cell`: worker for one L2 cell. Computes HAG, the CHM, tops and crowns, applies ownership, the street and building checks and placement, and builds the patches and relief grids.
- `three_dgeo_tiles/vegetation/stage.py:relief_grid`, `relief_sampler`: encode the 3 m ground and canopy grid for a patch, and interpolate it bilinearly.
- `three_dgeo_tiles/vegetation/stage.py:is_mangrove`, `mangrove_area`: find the mangrove land polygons and their union.
- `three_dgeo_tiles/vegetation/stage.py:tree_id`: the §5.5 tree ID.
- `three_dgeo_tiles/vegetation/chm.py:build_chm`: maximum HAG per cell.
- `three_dgeo_tiles/vegetation/chm.py:smooth`: Gaussian smoothing (σ = 1 cell).
- `three_dgeo_tiles/vegetation/chm.py:tree_tops`: candidates from `peak_local_max`, then the height-dependent window pass.
- `three_dgeo_tiles/vegetation/chm.py:crowns`: watershed crowns, and trees with crowns of at least 4 m².
- `three_dgeo_tiles/vegetation/chm.py:canopy_patches`: connected vegetation regions outside tree crowns, with P90 heights.
- `three_dgeo_tiles/vegetation/archetypes.py:unit_archetype`: the archetypes at two detail levels, with or without seam vertices (cached).
- `three_dgeo_tiles/vegetation/archetypes.py:place`: scales an archetype to a tree and adds metric UVs.
- `three_dgeo_tiles/vegetation/archetypes.py:canopy_mesh`: rounded patch mesh (cap and walls), flat or following the relief.
- `three_dgeo_tiles/vegetation/archetypes.py:choose`: archetype draw by height band.
- `three_dgeo_tiles/layout.py:street_surfaces`, `off_street`: public carriageway union, and the trunk move off streets.
- `three_dgeo_tiles/textures.py:foliage`: the procedural foliage texture.
- `three_dgeo_tiles/style.py:Style.seed`, `Style.rng`, `pick_colour`: the §5.10 seeded choices.
- `three_dgeo_tiles/surfaces.py:surface_glb`: merges the feature meshes of one tile into a GLB with the property table.

## 9. Barriers

The `barriers` stage draws fences, hedges and walls ([ADR 0038](decisions/0038-m10-fences-hedges-walls.md), dev issue 31). Lines come from two sources:

- **Mapped barriers:** OSM barriers from Overture `base/infrastructure`, which keep their type.
- **Rule lines:** where nothing is mapped, property boundaries are generated by rules from OSM residential land use, building footprints and streets. The aerial photo and the nDSM serve as evidence that turns a rule line into a hedge.

The rules use only inputs that exist worldwide, so the method transfers between regions. A national parcel layer can optionally replace the generated plots ([ADR 0045](decisions/0045-review-fixes-from-50.md), dev PR 46). The output is one optional L3 layer, `barriers` (ADD, root geometric error 20 m, L3 error 0).

### Method

#### Parameters

From `config/pipeline.yml` → `barriers`:

| Parameter | Value | Meaning / reason |
|---|---|---|
| `margin_m` | 30 | Plots and streets are computed over the AOI plus this, so plots at the AOI edge are whole; lines are clipped to the AOI at the end. |
| `mesh_step_m` | 3.0 | Longest span between ground samples along a line. |
| `evidence.step_m` | 1.0 | Spacing of evidence samples along a line. |
| `evidence.offset_m` | 0.75 | Samples are also taken this far either side, because the rule line is an estimate. |
| `evidence.ndsm_min_m`, `ndsm_max_m` | 0.6, 3.5 | nDSM (DSM − DEM) band of a hedge. |
| `evidence.exg_min` | 0.04 | Minimum excess green (2G − R − B) / (R + G + B). |
| `evidence.share_min` | 0.6 | Share of sample stations that must agree for a hedge. |
| `evidence.hedge_height_m` | [0.8, 3.0] | Clamp for the measured hedge height. |

From the style profile → `barrier.rules` (default style; `switzerland` and `luxembourg` differ in the weights, see below):

| Parameter | Value | Meaning / reason |
|---|---|---|
| `residential_classes` | `[residential]` | Land-use classes in which plots are generated. |
| `house_area_m2` | [60, 400] | Footprints in this area range are houses. |
| `front_setback_m` | 2.5 | Streets are widened by this (footpath and verge) before they cut the residential zone into blocks. |
| `front_max_m` | 8.0 | A plot-rim segment whose midpoint is within this distance of a street is a front. OSM residential polygons often stop several metres short of the road, so a fixed setback alone missed most fronts. |
| `reach_m` | 30 (`sonoran.json`: 15) | Lines are kept only within this distance of a house in the block. |
| `clearance_m` | 0.4 | Lines keep this clear of every building. |
| `mapped_clear_m` | 1.5 | Rule lines keep this clear of mapped barriers. |
| `driveway_gap_m` | 3.0 | Gap left in a front line. |
| `front_weights` | none 0.3, low_wall 0.25, hedge 0.2, picket_fence 0.25 | Front type per plot. |
| `side_weights` | paling_fence 0.85, hedge 0.15 | Type of side and edge lines. |

Rule lines also stop at water: at the mapped polygons, and at the channel that the `water` stage draws for each water line (`water.channel_width_m`, through the same function, `water.stage.channels`). A bare line has no width, so it would cut nothing out of a fence.

Code constants in `three_dgeo_tiles/barriers/rules.py`, `mesh.py` and `stage.py`:

| Constant | Value | Meaning |
|---|---|---|
| `MIN_LINE_M` | 1.5 m | Shorter line pieces are dropped. |
| `OUTLINE_STEP_M` | 2.0 m | Spacing of the house-outline points that seed the plot Voronoi diagram. |
| `PLOT_SIMPLIFY_M` | 0.5 m | Coverage simplification of the plots. |
| `STRAIGHTEN_MAX_DEV_M`, `PLOT_CLEAR_M` | 3.0 m, 0.3 m | Straightening of inner plot edges (dev PR 46). |
| `SNAP_GRID_M` | 0.01 m | Grid for retrying an overlay that GEOS rejects. |
| `SINK_M` | 0.15 m | The barrier box starts this far below the ground. |
| Minimum block area | 50 m² | Smaller block polygons are ignored. |
| `SERVICE_CLASSES` | service, driveway, unknown | Transport classes treated as driveways and yards (obstacles). |

#### 9.1 Mapped barriers

Records of the `infrastructure` source with subtype `barrier` and a class listed in the style's `barrier.mapped` are kept, clipped to the AOI plus the margin:

| OSM class | Type |
|---|---|
| fence | paling_fence |
| wall, city_wall | wall |
| retaining_wall | retaining_wall |
| hedge | hedge |
| guard_rail | guard_rail |

- Points (gates, bollards) and other classes (kerbs, cycle barriers) are skipped. Polygons (hedge areas) give their outer ring.
- An OSM `height` of 0.2–6 m is used. Otherwise the type's default height applies.
- ID: `barrier:overture:<GERS id>`.

**On a bridge** (`barriers/on_decks.py`; [ADR 0038](decisions/0038-m10-fences-hedges-walls.md), amendment of 31 December 2026). A mapped barrier stands on the deck, not on the terrain, when all three hold:

1. **The source puts it there:** Overture's `level`, or the OpenStreetMap `layer` or `level` tag, is 1 or more, or it has a `bridge` tag.
2. **It is not a retaining wall.**
3. **It lies on a deck:** at least `min_share` (0.5) of its length is over mapped decks, within `margin_m` (2 m) of their edges.

Its base follows the deck as the transport stage draws it: the same parts, moved ends and heights, also under an open roof (`measured_decks`, section 6). Over several decks it takes the highest one that is not above its own level, else the lowest. Past a deck's edge or end it returns to the terrain over `blend_m` (6 m), and it is never below the terrain.

A mapped barrier over a deck without such a level, or a retaining wall, stays on the terrain. Where the DSM there is more than 2 m above the DEM, QA lists it (`on_bridges.left_on_the_ground`), because it may stand on the bridge.

Measured on cached data: 76 barriers at Auckland (6.4 km), 5 at Luxembourg (0.6 km) and 3 at Zurich (73 m) stand on a bridge. The base of 79 of the 84 is within 1.5 m of the DSM (median per barrier), which also shows the barrier itself. QA lists 28, 6 and 6 more that stay on the terrain.

#### 9.2 Houses, blocks and plots

1. **Residential zone:** the union of land-use polygons whose class is in `residential_classes`, clipped to the AOI plus the margin.
2. **Houses:** building footprints of 60–400 m² whose representative point lies in the zone.
3. **Streets:** the public carriageway union from `layout.street_surfaces` (as in [ADR 0035](decisions/0035-m10-streets-guide-layout.md)). Here living streets are counted as residential streets, because houses front them.
4. **Blocks:** the zone minus the streets buffered by `front_setback_m` (2.5 m). Polygons of at least 50 m² that contain at least one house are processed.
5. **Plots** (no parcels source): each block is divided among its houses.
   - Points are placed every 2 m along each house's outline (at least 4 per house). Points closer than 10 cm are deduplicated, because touching footprints share outline points.
   - The Voronoi cells of the points are merged per house and clipped to the block. If the result has several parts, the largest is kept.
   - The plots are simplified together as a coverage (0.5 m), so neighbours keep identical shared edges.

   Seeding the diagram from the outlines, rather than from house centres, puts boundaries midway between neighbouring walls. Staggered houses therefore do not produce diagonal boundaries.
6. **Straightening** (dev PR 46): each inner plot edge (junction to junction, not on the block rim) is simplified with a Douglas–Peucker variant. A chord replaces a run of vertices only if it stays within 3 m of the original edge and 0.3 m clear of every house. The plots are rebuilt by polygonising the edges. If the rebuild changes the topology (two houses in one face, or a house in none), the unstraightened plots are kept.
7. **Parcel plots** (optional, a lock source with role `parcels`: LINZ NZ Primary Parcels via `lds_wfs`, or a user file):
   - A house's plot is the parcel holding at least half of its footprint, clipped to the block.
   - Houses sharing one parcel divide it with the plot rules (5–6).
   - Houses in no parcel divide what the parcels leave of the block in the same way.

   QA records how many plots came from parcels.

#### 9.3 Boundary lines

Per block, each plot's outer ring is split into line roles:

- **front:** segments on the block rim whose midpoint is within `front_max_m` (8 m) of a street;
- **edge:** the rest of the block rim (parks, rivers, other land);
- **side:** edges shared by two plots (sides and backs), each pair once, owned by the plot with the lower house feature ID.

Every line is then cleaned:

1. Intersected with the union of the block's houses buffered by `reach_m` (30 m).
2. Differenced with the obstacles:
   - every building buffered by `clearance_m` (0.4 m);
   - transport lines of the service classes buffered by half their style class width;
   - water polygons;
   - mapped barriers buffered by `mapped_clear_m` (1.5 m).

   For speed, the obstacles are clipped to the block's bounding box before they are unioned (harbour polygons of tens of thousands of vertices enclose whole blocks).
3. Pieces shorter than 1.5 m are dropped.

Rule-line IDs are `barrier:rule:<E>_<N>`, from the line's midpoint rounded to 0.5 m. After the lines are clipped to the AOI, an ID that occurs twice gets a suffix `:2`, `:3`, and so on.

#### 9.4 Front types and driveway gaps

- Each plot draws one front type from `front_weights`, with the generator seeded by `<house feature_id>:front` (plan §5.10 seeding). If the draw is `none`, the plot has no front line.
- A driveway gap of `driveway_gap_m` (3 m) is cut from each front line longer than 6 m (gap + 2 × 1.5 m). It is centred at 15% or 85% of the line's length, drawn once per plot.

#### 9.5 Hedge evidence

Each rule line is tested against the aerial photo and the nDSM. The lines are grouped by the L3 cell of their midpoint and run in parallel.

1. Stations every `step_m` (1 m) along the line. Each station is sampled on the line and `offset_m` (0.75 m) to either side, along the local normal.
2. At each sample:
   - nDSM = DSM − DEM, both bilinear;
   - excess green from the orthophoto pixel containing the sample.
3. A station agrees if any of its three samples has an nDSM of 0.6–3.5 m and an excess green of at least 0.04. Its height is that of the first agreeing sample (on the line, then +offset, then −offset).
4. The evidence share is the fraction of stations that agree. The line is a hedge if the share is at least 0.6 (`share_min`).
5. The hedge's height is the median height of the agreeing stations, clamped to 0.8–3.0 m.

Without imagery there is no evidence, and the rule lines keep the types the rules give them. Evidence only adds hedges. Fences are too thin for the 1 m DSM, and their colours too varied in the photo, to be detected reliably ([ADR 0038](decisions/0038-m10-fences-hedges-walls.md)).

#### 9.6 Types, heights and colours

For each line, in feature-ID order, the generator is seeded by its feature ID:

1. **Type:**
   - mapped lines keep their mapped type;
   - a rule line with hedge evidence becomes `hedge`, unless the style sets `barrier.hedge_evidence` to false (`sonoran.json` does: the green along a plot line there is desert scrub);
   - a front line keeps its plot's type;
   - side and edge lines draw from `side_weights`.

   A drawn `none` gives no barrier.
2. **Height, `height_source` and `height_confidence`:**
   - the OSM height: `overture`, 0.7;
   - else the evidence height for hedges from evidence: `dsm`, 0.5;
   - else the type's default: `default`, 0.3.
3. **Colour:** a weighted pick from the type's palette.

Types in the default style:

| Type | Kind (material) | Height (m) | Width (m) | Palette |
|---|---|---|---|---|
| paling_fence | fence | 1.8 | 0.06 | timber browns and greys |
| picket_fence | fence | 1.0 | 0.05 | white 60%, dark grey, brown |
| low_wall | wall | 0.9 | 0.2 | white, grey, brick, dark grey |
| wall | wall | 1.8 | 0.25 | light grey, grey, brick |
| retaining_wall | wall | 1.0 | 0.3 | greys |
| hedge | hedge | 1.5 | 0.8 | three dark greens |
| guard_rail | rail | 0.75 | 0.1 | `#a3a6a8` |

The Swiss and Luxembourg styles use front weights none 0.3, low_wall 0.35, hedge 0.3 and picket_fence 0.05, and side weights paling_fence 0.4 and hedge 0.6. Canterbury uses the default weights.

#### 9.7 Meshes

Each line is cut along the L3 cells. Each piece becomes a thin box draped on the ground:

- **Stations:** the line's vertices, densified so that no span exceeds `mesh_step_m` (3 m).
- **Ground:** the rendered leaf-level terrain mesh where it exists, the DEM elsewhere. A station with no height takes the median of the others.
- **Cross-section:**
  - the box is offset by half the width either side along mitred normals; the mitre is limited by flooring the cosine at 0.5, i.e. at most twice the half width;
  - it runs from ground − 0.15 m to ground + height.
- **Hedges** have leaf cards around a slightly smaller core (`barriers.hedge_cards`, on by default; ADR 0102).
- **Faces:** both sides, the top and the two end caps, each quad with its own vertices and a flat normal (flat shading).
- **Texture coordinates** in metres: along the line and up the face on the sides and caps, along and across on the top. They are divided by the texture's `repeat_m`.

#### 9.8 Materials and textures

Each GLB has up to four primitives, one per kind, in the order fence, wall, hedge, rail. All have roughness 0.9, REPEAT wrap and per-vertex `COLOR_0` from the line's colour. The textures are procedural, tiling, near-white JPEGs (256 × 256, quality 85) from `three_dgeo_tiles/textures.py`:

| Kind | Texture | Seed | `repeat_m` |
|---|---|---|---|
| fence | `paling`: 10 vertical boards with dark gaps, wood grain along each board and up to 12% shade per board | 31 | 1.5 |
| wall | `masonry`: 8 faint courses of blocks in stretcher bond with mottled render | 32 | 3.2 |
| hedge | `foliage`: the tree texture (section 8) | 33 | 2.0 |
| rail | none (plain) | – | – |

Every barrier has `synthetic_appearance = 1`, `feature_type` `barrier`, `class` its type and `lod` `n/a`.

### Inputs and outputs

Inputs:
- The lock source with role `infrastructure` (`overture.infrastructure`, GeoParquet), optional.
- The lock source with role `parcels` (GeoJSON from `lds_wfs`, or any GeoPandas-readable file), optional. It is reprojected to the region CRS, and only polygons that intersect the halo are used.
- `work/features/<fp16>/`: `transport`, `land`, `buildings` and `water`, GeoParquet.
- `work/prepare/<fp16>/`: the 1 m DEM and DSM GeoTIFFs and the orthophoto mosaic.
- `work/terrain/<fp16>/_mesh/<leaf>/*.npz`: the rendered terrain meshes, used as the ground.
- The style profile: sections `barrier` and `road`. Without a `barrier` section the stage writes nothing and the product has no barriers layer.

Outputs, in `work/barriers/<fp16>/`:
- `_steps/evidence__<ix>_<iy>.json`: the evidence share and height per rule line (resumable).
- `tiles/3/<ix>_<iy>.glb`: one GLB per L3 cell.
- `tileset.json`: the layer tileset.
- `_companion.parquet`: GeoParquet (zstd) with one row per barrier (line geometry). Columns:
  - the common properties, `tile_ids` and `ground_elev_m` (the median ground sampled every `mesh_step_m` along the line, `stage._ground_along`);
  - `length_m`, `barrier_role` (`mapped`, `front`, `side`, `edge`) and `hedge_evidence_share`;
  - `licence_refs`: the infrastructure source and the DEM for mapped lines; the land-use, buildings, transport, imagery, DSM and parcels sources present, and the DEM, for rule lines;
  - `reconstruction_params`: the evidence and rule parameters;
  - `style_seed` and `style_choices` (type, colour, owner plot).
- `barriers_qa.json`:
  - the summary: counts of mapped and rule lines, hedges from evidence, total length;
  - counts and lengths by role and type;
  - numbers of houses, blocks and plots;
  - the parcels source and the plots taken from it;
  - the mapped barriers on bridges, and those over a high deck that stay on the terrain;
  - tile count and GLB sizes.

For scale (`docs/history/status-log.md`, M10): Kaiapoi has 9,407 lines over 156 km (313 mapped; 1,885 front, 6,603 side, 606 edge), of which 1,268 are hedges from evidence. Auckland has 102,513 lines over 1,702 km, and its barriers stage takes 430 s.

### Limitations

- **Plots are a model, not a cadastre** ([ADR 0038](decisions/0038-m10-fences-hedges-walls.md)). Without parcels, the Voronoi plots approximate real boundaries well only on regular streets with one house per section. They do less well with rear sections (side lines only), units, corner sites with two street frontages, and a small house beside a large one (the boundary bends towards the small house).
- **Only residential land.** Rule lines are generated only inside OSM residential land use and only around footprints of 60–400 m². Elsewhere, including where land use is unmapped, barriers appear only where OSM maps them. Rural sites with no residential blocks have no rule lines (Northland rural, [ADR 0047](decisions/0047-northland-rural-appearance.md)).
- **Fences may be drawn where there are none.** Evidence can only turn a line into a hedge, never remove one. Fence and wall types are random draws by weight, not detections.
- **Evidence is approximate.** A tree crown over the line, or green vegetation of hedge height beside it, can make a false hedge. A trimmed or brown hedge, or one under a tree, can be missed. The photo and the LiDAR (DSM) may differ in date.
- **Mapped barriers are drawn as OSM maps them,** including approximate lines and lines through buildings (obstacles are applied to rule lines only).
- **On bridges, the source decides.** A wall on a bridge that has no level in OpenStreetMap is drawn on the terrain below it. A wall on a rail bridge gets the height the DSM gives, which can differ from the drawn track bed.
- **Simple geometry.** A barrier is a thin flat-shaded box with a constant height above the ground. There are no posts, rails or coping. Gaps for gates are an option (`barrier.gate_gap_m`, ADR 0126). Guard rails are untextured boxes.
- **Geometry robustness.** Real data sometimes trips GEOS (self-intersecting Voronoi cells, overlay dimension errors, duplicate sites). Invalid cells are repaired and overlays retried on a 1 cm grid. This can shift coordinates slightly.

### Implementation

- `three_dgeo_tiles/barriers/stage.py:BarriersStage.run`: orchestrates the stage. Reads mapped barriers and features, builds blocks, plots and rule lines, clips to the AOI and assigns unique IDs, runs the evidence jobs, decides types, heights and colours, and writes meshes, GLBs, tileset, companion and QA.
- `three_dgeo_tiles/barriers/stage.py:BarriersStage._parcels`: loads and reprojects the optional parcels source.
- `three_dgeo_tiles/barriers/stage.py:barrier_evidence`: worker; samples the photo and the nDSM along rule lines and returns the share and the median height.
- `three_dgeo_tiles/barriers/stage.py:_write_tile`: one GLB per L3 cell, with a primitive per material kind and a property table.
- `three_dgeo_tiles/barriers/rules.py:mapped_barriers`: OSM barriers to typed lines.
- `three_dgeo_tiles/barriers/on_decks.py:source_level`, `DeckIndex`, `DeckGround`: which mapped barriers stand on a bridge, and the heights below them.
- `three_dgeo_tiles/barriers/rules.py:residential_zone`: the union of residential land use.
- `three_dgeo_tiles/barriers/rules.py:houses`: house footprints by area and zone.
- `three_dgeo_tiles/barriers/rules.py:blocks`: residential blocks between streets.
- `three_dgeo_tiles/barriers/rules.py:plots`: outline-seeded Voronoi plots with coverage simplification.
- `three_dgeo_tiles/barriers/rules.py:straighten`: straightens inner plot edges and rebuilds the plots.
- `three_dgeo_tiles/barriers/rules.py:parcel_plots`: plots from parcels, falling back to `plots`.
- `three_dgeo_tiles/barriers/rules.py:rule_boundaries`: front, edge and side lines of one block, the front type per plot and driveway gaps.
- `three_dgeo_tiles/barriers/rules.py:choose_type`: final type of a line (mapped, evidence, front, side weights).
- `three_dgeo_tiles/barriers/rules.py:lines_of`, `inter`, `diff`: line extraction and robust overlays with repair and a 1 cm snap retry.
- `three_dgeo_tiles/barriers/mesh.py:wall_mesh`: the draped thin box with flat faces and metric UVs.
- `three_dgeo_tiles/textures.py:paling`, `masonry`, `foliage`: the procedural textures.
- `three_dgeo_tiles/layout.py:street_surfaces`: the public carriageway union.

## 10. Tiles, tileset structure and LOD rules

### Method

The pipeline writes every tile, every `tileset.json` and every GLB with its own code. No tiling library or mesh optimiser touches the output: gltfpack, trimesh GLB export and py3dtiles are not used ([ADR 0006](decisions/0006-output-format.md)). The mesh stages (terrain, buildings, transport, water, vegetation, barriers, furniture, groundcover) each write one *layer*: a layer tileset plus its GLBs. The `tiles` stage then puts the layers together into one product directory under a root tileset.

#### Tiling grid

The grid is a fixed quadtree in the region's projected CRS, read from a YAML file named by the region profile (section 12). There is one grid file for each region, in `config/tiling/`. All use the same levels and differ only in CRS and tile ID prefix. Three examples:

| Grid file | `id` | CRS | Tile ID format |
|---|---|---|---|
| `config/tiling/nztm-quadtree.yml` | `nztm-q` | EPSG:2193 | `nztm-q/{level}/{ix}/{iy}` |
| `config/tiling/ch-lv95-quadtree.yml` | `ch-lv95-q` | EPSG:2056 | `ch-lv95-q/{level}/{ix}/{iy}` |
| `config/tiling/lu-luref-quadtree.yml` | `lu-luref-q` | EPSG:2169 | `lu-luref-q/{level}/{ix}/{iy}` |

| Level | Cell size | Content in |
|---|---|---|
| L0 | 2048 m | terrain |
| L1 | 1024 m | terrain, buildings (LoD1.2 blocks), canopy surfaces |
| L2 | 512 m | terrain, transport, water, canopy surfaces |
| L3 | 256 m | terrain, buildings (LoD2.2), vegetation, barriers, furniture, groundcover |
| L4 and finer | 128 m and less | detailed trees (when instancing is on); groundcover at L5 |

- **Origin and cells:** the origin is (0, 0). Cell `(level, ix, iy)` covers `[ix·s, (ix+1)·s) × [iy·s, (iy+1)·s)`, where `s` is the cell size of that level. A point goes to the cell `floor((x − ox)/s), floor((y − oy)/s)`.
- **Validation:** when the grid file is loaded, the levels must be numbered 0…n−1 and each level's cell size must be exactly half that of the level above.
- **Which cells exist:** `cells_intersecting` returns the cells whose interior meets a geometry in more than zero area. For a geometry with no area, any intersection counts. Only cells that hold content, and their ancestors, appear in a tileset.
- **Paths:** content files are stored at `tiles/<level>/<ix>_<iy>.glb`. The tile ID string, written to each content node's `extras.tile_id` and to the companion's `tile_ids` column, follows the grid's `tile_id_format`.
- **Fingerprint:** the sha256 of the canonical JSON of the grid definition is part of every stage fingerprint (section 12). It is also recorded in `manifest.json` as `grid.sha256`.

How each layer assigns features to cells (owning L3 cell by representative point for buildings and trees; exact clipping along cell edges for terrain, roads and water) is described in the layer sections. Clipping along cell edges uses the shared helper `split_by_cells` (see "Shared surface helpers" below).

#### LOD rules and geometric error

The per-layer rules are the `LAYERS` table in `tiles/tileset.py`:

| Layer | refine | Layer root geometricError | Content levels and geometricError |
|---|---|---|---|
| terrain | REPLACE | 1000 (always refines) | L0–L3, the error measured for each tile |
| buildings | REPLACE | 60 | L1: 4.0 (LoD1.2 blocks), L3: 0.0 (LoD2.2) |
| transport | ADD | 30 | L2: 0.0 |
| water | ADD | 1000 (always refines) | L2: 0.0 |
| vegetation | REPLACE | 400 | L1: 100, L2: 40 (canopy surfaces), L3: 0.0. Without the mid-level canopy: ADD, 40, L3: 0.0 (§8.10) |
| barriers | ADD | 20 | L3: 0.0 ([ADR 0038](decisions/0038-m10-fences-hedges-walls.md)) |
| furniture | ADD | 15 | L3: 0.0 (ADR 0112) |
| groundcover | ADD | 8 | L3: 2.0, L5: 0.0 (ADR 0135) |
| product root | ADD | 1000 | (external layer tilesets only) |

Most are the plan §5.3 starting values. Water's root error was raised to 1000 because, at 60, distant water tiles went missing. M9 kept them after a screen-space-error sweep at SSE 8, 16, 24 and 32 ([ADR 0019](decisions/0019-m9-style-qa-publish.md) item 7). The viewer's `maximumScreenSpaceError` stayed at 16.

- **Terrain:** each tile gets its *measured* error, the largest vertical deviation of the tile mesh from the DEM (section 4). `used_errors` then raises a parent's error wherever a child's is larger, because 3D Tiles requires parent ≥ child. The terrain layer root has no content. If it carried 2× the L0 error, as the plan suggests, a viewer would stop refining at the empty root once its screen-space error fell below the threshold, and would draw no terrain beyond about 0.5 km. So the root takes 1000 and always refines. The 2× L0 value is kept in the layer tileset's `extras.measured_root_error` ([ADR 0015](decisions/0015-m5-terrain.md) item 3).
- **Error checks:** `_node_json` raises an error if a content node has no error defined for its level, or if its error is larger than its parent's.
- **Buildings:** L1 tiles hold the LoD1.2 block of every building owned by an L3 descendant. L3 tiles hold the LoD2.2 model, or the per-building fallback. Feature IDs are the same at both levels. Because refinement is REPLACE, the L3 children replace the L1 block tile.
- **Additive layers:** transport, water, barriers and furniture hold content at one level only. Their roots carry a non-zero error and their content an error of 0, so each layer appears once the camera is close enough for its root to refine.

#### Empty nodes are collapsed

The quadtree is *not* written strictly. A node without content is replaced by its children (`_node_json`), so no empty node appears below a layer root.

- **Why:** buildings have content at L1 and L3 only. An empty L2 node with the same error as its L1 parent, but a box farther from the camera, could fall below the screen-space-error threshold while its parent rose above it. CesiumJS then stopped at the empty node and drew nothing in that quadrant ([ADR 0016](decisions/0016-m6-buildings-roofer.md) item 13).
- **The Giro3D check:** Giro3D 3.0.0, through 3d-tiles-renderer 0.5.3, does draw a strict tree correctly, but only because of a library rule that never stops at a tile whose error equals its ancestor's. The collapse works in both viewers, so it was kept ([ADR 0025](decisions/0025-m10-giro3d-empty-nodes.md)).
- **Rule for future layers:** any empty intermediate node must carry its parent's error, and must not be shown in CesiumJS without the collapse.

#### Bounding volumes

- **Layer tilesets:** layer tilesets use `box` volumes, axis-aligned in the anchor's local ENU frame (z-up). Each box is computed from the actual vertices of everything below the node (`_Node.subtree_box`), not from the grid cells. Boxes are padded by `PAD_M = 0.01` m, rounded outward to whole millimetres, and written as a centre plus three half-axis vectors, rounded to 4 decimals ([ADR 0012](decisions/0012-m2-tiling-and-viewer-details.md) item 2).
- **Root tileset:** the product root uses `region` volumes, which ignore transforms. `region_from_box` converts the 8 corners of a layer's padded ENU box to geodetic coordinates. It then widens the angles by 1e-7 rad (about 0.6 m) and the heights by 1 m on each side. The height margin covers the curvature between a flat ENU face and the ellipsoid, at most d²/2R, which is under 1 m for d < 3.5 km.

#### tileset.json layout

Each layer tileset (`layer_tileset`) contains:

- `asset`: `{"version": "1.1", "extras": {"generator": "3dgeo-tiles <version>"}}`. The generator is not a 3D Tiles property, so it goes in `extras` (ADR 0012 item 5). The version is `tiles.version` in `config/pipeline.yml`; only `1.1` is accepted until the conditions in [ADR 0087](decisions/0087-3d-tiles-2-0-position.md) are met.
- `schema`: a copy of the metadata schema embedded in every GLB (`tileset_schema()`).
- `root`: no content. It carries the column-major ENU→ECEF `transform` at the shared anchor (section 12), the layer's box, its root error, its `refine` mode, and the collapsed children.
- every content node: `boundingVolume.box`, `geometricError`, `content.uri` (relative to the layer tileset) and `extras.tile_id`;
- `extras.layer` (and `extras.measured_root_error` for terrain).

The root tileset (`root_tileset`) has `geometricError` 1000 and `refine: ADD`. It has one child per layer, sorted by name. Each child has a `region`, the layer root's `geometricError`, `content.uri` pointing to `layers/<layer>/tileset.json` (an external tileset), and `extras.layer`. Every layer shares one anchor, so every layer root carries the same transform.

All JSON is written by `write_json`: `indent=1`, `allow_nan=False`, UTF-8, keys in insertion order, written atomically (temporary file plus `os.replace`).

#### GLB content

`gltf/writer.py:build_glb` writes glTF 2.0 binary directly through pygltflib data classes:

- **Structure:** one buffer (plus one data-less fallback buffer when meshopt is on) and one scene. Each primitive gets its own mesh and node, with one material.
- **Positions:** FLOAT VEC3 with exact `min`/`max`. Quantized positions are SHORT instead (below).
- **Indices:** UNSIGNED_SHORT below 65,536 vertices, otherwise UNSIGNED_INT.
- **Alignment:** every bufferView starts on an 8-byte boundary, and its `byteLength` is exactly the size of its data. Empty bufferViews are refused.
- **Attributes:** NORMAL (lit layers), COLOR_0 (UNSIGNED_BYTE normalized VEC4) and TEXCOORD_0 (FLOAT VEC2), when the stage supplies them.
- **Materials:** materials are de-duplicated by specification in first-seen order. Each is PBR metallic-roughness with `metallicFactor` 0 and a roughness from the style. Optional extras are `KHR_materials_unlit` (terrain), `doubleSided`, and `alphaMode: BLEND` (water).
- **Textures:** textures are embedded JPEG (or PNG) images in bufferViews. Per-tile images (the terrain texture) use a CLAMP_TO_EDGE sampler. Shared procedural textures addressed in metres (walls, roofs, foliage, barriers) use REPEAT. Both samplers are LINEAR / LINEAR_MIPMAP_LINEAR. On lit layers the texture multiplies COLOR_0, which stays on every vertex as the fallback colour ([ADR 0021](decisions/0021-m10-lit-layer-textures-and-foliage.md)).
- **Checks before writing:** array shapes, an index range within the vertex count, finite positions, feature IDs inside the property table, and texture coordinates wherever a textured material is used.
- **Determinism:** no timestamps; the generator is `3dgeo-tiles <version>`; output is written atomically.

**Feature IDs and metadata** (`gltf/metadata.py`, [ADR 0011](decisions/0011-metadata-schema-id.md), [ADR 0046](decisions/0046-metadata-schema-1-2.md)):

- **Per-vertex attribute:** each vertex carries `_FEATURE_ID_0`, the row index of its feature in the tile's property table.
  - It is UNSIGNED_SHORT, padded to a 4-byte stride, because the validator rejects tightly packed UINT16.
  - When a table has 65,535 rows or more, it is FLOAT instead.
- **Primitive extension:** the primitive declares `EXT_mesh_features.featureIds = [{featureCount, attribute: 0, propertyTable: 0, label: <layer>}]`.
- **Root extension:** the root `EXT_structural_metadata` embeds the schema and one property table of class `feature`.
- **Schema id:** `three_dgeo_tiles`. The plan's `3dgeo_tiles` breaks the metadata id pattern `^[a-zA-Z_][a-zA-Z0-9_]*$`.
- **Schema version:** `1.6.0`. Version 1.1.0 added `not_observed`; 1.2.0 added `official` and `procedural` as `height_source` values; 1.4.0 added `model` (ADR 0108); 1.6.0 added the evidence columns ([ADR 0150](decisions/0150-v1-output-fields.md)). Seasonal vegetation tiles use `1.7.0`, which is 1.6.0 plus the `phenology` class (ADR 0095). In the same way, 1.3.0 was 1.2.0 plus it, and 1.5.0 was 1.4.0 plus it.
- **Columns, in order:** `feature_id`, `feature_type`, `name`, `class`, `source_provider`, `source_record_id`, `product_version`, `height_m`, `height_confidence`, `height_source`, `lod`, `reconstruction_method`, `synthetic_appearance`, `style_profile`, `evidence_position`, `evidence_shape`, `evidence_height`, `evidence_appearance`, `species_source`, `model_name`, `model_version`. The last three are for trees.
- **Types:** STRING columns are UTF-8 bytes plus UINT32 `stringOffsets`. `height_m` and `height_confidence` are FLOAT32, with NaN for unknown. `synthetic_appearance` is UINT8.
- **Validation:** unknown keys in a row are an error. Integer values must fit their type.
- **Empty string columns:** a STRING column that is empty in every row is left out of that GLB's table, because a bufferView cannot be 0 bytes long. The schema still declares it, and the companion layer holds the full record (ADR 0012 item 3).
- **Feature order:** the stages order features by `feature_id`, and geometry follows the same order.

**Compression** ([ADR 0026](decisions/0026-m10-glb-compression.md)). `config/pipeline.yml` sets `gltf: {quantize: true, meshopt: true}`. Without this setting, `GltfEncoding()` writes plain FLOAT data, uncompressed.

| Option | Extension | What it does |
|---|---|---|
| `quantize` | `KHR_mesh_quantization` | POSITION becomes SHORT, padded to 8 bytes per element. A primitive is centred on its bounding-box centre and scaled uniformly, step = largest extent / 65,534, so about 4 mm on a 256 m tile and 16 mm on a 1 km tile. The node carries the translation and the scale. NORMAL becomes normalized BYTE (×127), padded to 4 bytes. Texture coordinates, colours and feature IDs are unchanged. |
| `meshopt` | `EXT_meshopt_compression` | Every vertex-attribute bufferView is encoded in `ATTRIBUTES` mode and every index bufferView in `TRIANGLES` mode, into buffer 0, with the original views pointing to a data-less fallback buffer. Images and property tables stay plain. The encoder is meshoptimizer 1.3 (MIT, conda-forge), called through `ctypes`, with vertex codec version 0 and index codec version 1 set explicitly. |

- **extensionsRequired:** both extensions are listed in `extensionsRequired` when used.
- **Fallback buffer:** GLBs with a fallback buffer are packed by `_pack_glb`, because pygltflib's serialiser merges buffers.
- **Terrain:** terrain uses meshopt but keeps FLOAT positions. Its texture coordinates must stay an exact affine function of its positions, and quantization broke the 0.01 px alignment check (0.0128 px).
- **Self-test:** `meshopt.available()` round-trips a small vertex buffer and a small index buffer once per process. If the library is missing or the round trip fails, `effective_config` turns meshopt off with one warning, and the build is "quantization only" (option A on dev PR 24). The stage fingerprints use this *effective* configuration, so a fallback build never reuses meshopt tiles.
- **Reader:** `gltf/reader.py` reads back the GLBs this package writes, for QA and tests. It decodes meshopt views and applies the node scale and translation.

#### Shared surface helpers (`surfaces.py`)

`surfaces.py` is the toolkit for the draped polygon layers. Transport and water use most of it. Vegetation uses the samplers, `triangulate` (canopy patches) and `surface_glb`. Rail uses `triangulate` and `surface_height_at`. Barriers use the samplers. Terrain does not use it: terrain meshes come from the terrain stage's own RTIN mesher, and `surfaces.py` imports from the terrain module, not the other way round.

1. **Deterministic non-overlap (`non_overlapping`).**
   - **Input:** `(key, polygon)` items already in priority order.
   - **Rule:** each polygon is made valid, then loses the union of every polygon placed before it whose bounding box meets its own.
   - **Result:** pieces under `MIN_PIECE_AREA_M2 = 0.01` m² are removed, and items left empty are dropped. The result depends only on the input order.
   - **Users:** transport (the class `priority` list in `pipeline.yml`) and water (polygons first, then channels).
2. **Exact split along cells (`split_by_cells`).**
   - The geometry is optionally clipped to a mask first (the AOI).
   - It is then cut along the cells of one level, keeping polygon parts of at least 0.01 m².
   - The pieces of one feature share one `feature_id` across tiles.
3. **Constrained Delaunay triangulation (`triangulate`).**
   - **Steiner grid:** with `steiner_m`, each polygon is first cut along a fixed grid of that spacing, aligned to the CRS origin, and each grid square piece is triangulated separately. So every grid node inside the polygon becomes a vertex, and no triangle spans more than one grid square.
   - **Boundary density:** with `segment_m`, piece boundaries are densified with `shapely.segmentize`.
   - **Triangulation:** GEOS `constrained_delaunay_triangles` through Shapely ≥ 2.1, in one vectorised call.
   - **Failure handling:** if GEOS fails on a nearly degenerate piece ("Unable to find a convex corner"), the pieces are triangulated one by one. A piece that still fails is snapped to a 1 mm grid, repaired and retried, or dropped with a warning ([ADR 0028](decisions/0028-m10-larger-aois.md)).
   - **Clean-up:** triangles with |cross product| ≤ 1e-9 are removed, every triangle is turned counter-clockwise, vertices within `MERGE_TOL_M = 0.001` m are merged, and triangles that collapse are dropped.
   - **Parameters:** transport and water use `segment_m = 2.0`, `steiner_m = 3.0` (`pipeline.yml`). Rail beds use `steiner_m = 10.0`. Canopy patches use `segment_m = 1.0`, `steiner_m = 2.0`.
4. **Height samplers.**
   - **`DemSampler`:** bilinear interpolation (`scipy.ndimage.map_coordinates`, order 1) on the prepared DEM, read once for a window with a 2-pixel margin. NoData gaps are filled with the terrain stage's `fill_nodata`.
   - **`TerrainSampler`:** heights on the *rendered* leaf-level (L3) terrain meshes, loaded per cell from the terrain stage's saved meshes. It returns NaN where no mesh exists.
5. **Interpolation on a draped mesh (`surface_height_at`).**
   - **Method:** linear interpolation over a triangulation with matplotlib's `LinearTriInterpolator`.
   - **Fallback:** if matplotlib rejects the triangulation (overlapping or degenerate triangles), an STRtree search is used. Each point takes the lowest-numbered non-degenerate triangle that contains it, with barycentric interpolation (ADR 0028).
6. **Sample grid (`interior_samples`).** Returns the points of a grid inside a geometry, offset by half a step. Transport uses it for road clearance checks (0.5 m), water for terrain-above-water checks, vegetation for its 1 m samples.
7. **Writing a layer GLB (`surface_glb`).**
   - **Grouping:** pieces are grouped by `feature_id`, sorted, and given one property-table row and one feature index per feature.
   - **Vertices:** vertices are transformed from the processing CRS to ENU (section 12) and then to glTF axes. Normals are area-weighted vertex normals. With `level_normals` (water), every normal points straight up, so a water surface that follows the terrain still shades as level.
   - **Colours:** COLOR_0 per vertex, either a feature colour or per-vertex RGBA.
   - **Output:** the result is one primitive per GLB, and the function returns the ENU box for the tileset.

The draping procedure itself, `drape` in `transport/stage.py`, is shared by transport and water. It starts each vertex at max(bilinear DEM, rendered L3 terrain) + offset, then lifts triangles that come too close to the terrain ([ADR 0017](decisions/0017-m7-transport-water.md)). It is described in section 6.

#### Other shared helpers

- **`geometry.py`:**
  - **Flat-shaded meshes:** `prism` builds the flat-shaded prism between a bottom ring and a top ring. Vertices are duplicated per face, each face gets its own normal, and triangles are counter-clockwise seen from outside.
  - **Ring triangulation:** `triangulate_ring` uses mapbox_earcut 2.1 and reorients the triangles counter-clockwise.
  - **Merging:** `merge` concatenates meshes and records which mesh each vertex came from.
  - **Winding:** the ENU→glTF axis swap is a proper rotation, so winding is preserved.
- **`layout.py`** ([ADR 0035](decisions/0035-m10-streets-guide-layout.md)): uses current public street surfaces to guide where buildings and trees go.
  - `street_pieces` and `street_surfaces` buffer the at-grade parts of public road segments with flat caps, using the style's class widths or a mapped width.
    - **Excluded classes:** bridges, tunnels, covered parts, non-zero levels, and the classes in `MINOR_CLASSES` (service, footway, path, cycleway, steps, pedestrian, track, bridleway, living_street, sidewalk, crosswalk, unknown).
  - `street_share` gives the share of each footprint that lies on those surfaces. The buildings stage drops a footprint when the share is at least 0.25 (`buildings.street_conflict`).
  - `off_street` moves a tree trunk standing on a street to the nearest street edge plus `EDGE_CLEARANCE_M = 0.3` m. The tree is dropped if that is more than `vegetation.off_street.max_move_m` = 6.0 m away, or if the new point is still on a street.
  - `door_edge` chooses the footprint edge that gets a door. Edges shorter than 1.6 m are skipped. The rule:
    - an edge "faces" a street when a probe along its outward normal reaches one within the style's reach;
    - each street faced picks its nearest edge, and the longest of those edges wins;
    - otherwise the edge nearest any street is used, else the longest edge.

#### Product assembly (`tiles` stage)

`TilesStage.run`:

1. For each layer in the fixed order terrain, buildings, transport, water, vegetation, barriers, furniture, groundcover, the layer directory is hard-linked (or copied) into `layers/<layer>/`. Paths starting with `_` or `.` (stage internals) are skipped. A layer whose stage produced no tileset (barriers in an AOI with none) is left out.
2. It writes the root `tileset.json`, using the anchor from the AOI centroid.
3. It merges the layers' `_companion.parquet` files into `metadata/features.parquet`.
   - The result has one row per `feature_id`, sorted, and is written with zstd compression.
   - A duplicate ID is an error.
   - When more than one layer contributes, the GeoParquet `bbox` is removed, because each layer's own bbox no longer covers every row.
   - It writes `metadata/FIELDS.md`, and `metadata/features.gpkg` when `tiles.gpkg` is true or the build is run with `build --gpkg`.
4. It copies `source_lock.json` and `style_profile.json` (the resolved profile), and writes `attribution.json` and `ATTRIBUTION.md` for every lock source whose role any layer uses, even an empty layer's.
5. It writes `manifest.json`, which records:
   - `kind`, `aoi_id`, `aoi_sha256`, `generator`, `software_version`, `software_commit` and `licence`;
   - `schema` (`three_dgeo_tiles@1.6.0`), `style_profile` (ref and sha256) and `grid` (id and sha256);
   - `anchor`, with region-neutral names ([ADR 0041](decisions/0041-neutral-anchor-names.md)): `projected`, `projected_crs`, `H`, `vertical_crs`, `lon`, `lat` and `h_ellipsoidal`;
   - the layer list, every stage fingerprint, and the sha256 of every product file.

### Inputs and outputs

- **Reads:**
  - the grid YAML (`config/tiling/*.yml`, chosen by the region);
  - each mesh stage's output directory `work/<stage>/<fp16>/`: `tileset.json`, `tiles/`, `_companion.parquet`, and the layer box and root error from the stage outputs;
  - the source lock and the style profile.
- **Each mesh stage writes:**
  - `work/<stage>/<fp16>/tileset.json`;
  - `tiles/<level>/<ix>_<iy>.glb`;
  - `_companion.parquet`;
  - `<stage>_qa.json`.
- **The tiles stage writes** `work/tiles/<fp16>/`. This directory becomes the product after publish (section 11):

```text
tileset.json                         root, region volumes, external layer tilesets
layers/<layer>/tileset.json          layer tileset, ENU boxes, root transform
layers/<layer>/tiles/<level>/<ix>_<iy>.glb
metadata/features.parquet            companion GeoParquet, one row per feature_id
metadata/FIELDS.md                   field dictionary
metadata/features.gpkg               optional
source_lock.json, style_profile.json, manifest.json
attribution.json, ATTRIBUTION.md
```

### Limitations

- **Geometric errors are hard-coded:** the per-layer values are constants in `tiles/tileset.py:LAYERS`. There is no setting for them.
- **Buildings have no intermediate LOD:** there is nothing between the L1 blocks (error 4.0) and the L3 models (error 0). The layer root (60 m, no content) means buildings disappear beyond roughly 3 km at SSE 16 (ADR 0025). The QA report lists this among its known limitations.
- **The quadtree is collapsed:** the explicit quadtree is not strict. A client that expects one node per grid level cannot rely on the node depth matching the grid level. Use `extras.tile_id`.
- **meshopt geometry is not checked by the validator:** 3d-tiles-validator 0.6.1 cannot decode `EXT_meshopt_compression`. Geometry inside compressed views is checked only by the package's own reader, the round-trip tests, product QA and the viewer suite (ADR 0026).
- **Quantization moves vertices:** a vertex can move by up to half a quantization step, about 2 mm on L3 tiles and 8 mm on L1 tiles.
- **No implicit tiling:** tile content is GLB only. Implicit tiling (subtrees) is not used.

### Implementation

- `three_dgeo_tiles/tiles/grid.py:GridConfig`: pydantic model of the grid file. It checks the level numbering and that each level halves the cell size.
- `three_dgeo_tiles/tiles/grid.py:Grid`: `cell_at`, `bounds`, `polygon`, `cells_intersecting`, `tile_id` and `fingerprint`.
- `three_dgeo_tiles/tiles/grid.py:Cell`: `(level, ix, iy)`, with `parent`, `ancestor`, `children` and `path`.
- `three_dgeo_tiles/tiles/bounds.py:Box`: ENU axis-aligned box, with `from_points`, `union`, `padded` and `to_3dtiles`.
- `three_dgeo_tiles/tiles/bounds.py:region_from_box`: ENU box to a 3D Tiles `region`, with curvature margins.
- `three_dgeo_tiles/tiles/tileset.py:LAYERS`: per-layer refine mode, root error and level errors.
- `three_dgeo_tiles/tiles/tileset.py:layer_tileset`: builds a layer tileset from content cells (tree build, collapse, error checks, root transform).
- `three_dgeo_tiles/tiles/tileset.py:root_tileset`: the product root with external layer references.
- `three_dgeo_tiles/tiles/tileset.py:write_json`: deterministic, atomic JSON writer.
- `three_dgeo_tiles/tiles/stage.py:TilesStage`: product assembly, companion merge, attribution and manifest.
- `three_dgeo_tiles/tiles/stage.py:write_companion`: concatenates and sorts the layer companions and checks that IDs are unique.
- `three_dgeo_tiles/terrain/stage.py:used_errors`: makes measured terrain errors monotone, so that no parent's error is below a child's.
- `three_dgeo_tiles/gltf/writer.py:build_glb`, `write_glb`: GLB writer (alignment, feature IDs, metadata, textures, encoding).
- `three_dgeo_tiles/gltf/writer.py:GltfEncoding`, `effective_config`: compression settings, with the meshopt fallback.
- `three_dgeo_tiles/gltf/metadata.py:feature_schema`, `build_property_table`, `tileset_schema`: the schema `three_dgeo_tiles` 1.6.0 (1.7.0 in seasonal vegetation tiles) and property-table encoding.
- `three_dgeo_tiles/gltf/meshopt.py:encode_vertices`, `encode_triangles`, `decode`, `available`: meshoptimizer through `ctypes`, plus the self-test.
- `three_dgeo_tiles/gltf/reader.py:read_glb`, `read_property_table`: reads back the package's own GLBs, for QA and tests.
- `three_dgeo_tiles/surfaces.py:non_overlapping`, `split_by_cells`, `triangulate`, `DemSampler`, `TerrainSampler`, `surface_height_at`, `interior_samples`, `surface_glb`: the shared surface toolkit.
- `three_dgeo_tiles/geometry.py:prism`, `triangulate_ring`, `merge`: flat-shaded prism meshes.
- `three_dgeo_tiles/layout.py:street_surfaces`, `street_share`, `off_street`, `door_edge`: the street layout guide.

## 11. QA and publishing

### Method

A build ends with three steps:

1. The 3D Tiles validator checks the assembled product.
2. A QA report is computed from the product directory alone.
3. The product is published atomically. The pointer `latest.json` moves to the new product only if the QA report has no blockers.

#### Validator

`validator.py:run_validator` runs the CesiumGS **3d-tiles-validator 0.6.1** (pinned in `tools/node/package.json`, Node 22) as `node tools/node/node_modules/3d-tiles-validator/build/main.js --tilesetFile <tileset.json> --reportFile <report.json>`, or with `--tileContentFile` for a single GLB.

- **Why the wrapper:** the validator CLI exits with status 0 even when it reports errors. A deliberately broken tileset gave `numErrors: 3` and exit 0 ([ADR 0008](decisions/0008-validation-and-viewer.md)). So the wrapper always writes the JSON report and parses it, and callers fail on `numErrors > 0`. `3dgeo-tiles validate` exits 1 unless `numErrors` is 0.
- **What it covers:** the validator follows the external layer tilesets and validates the tile contents with its built-in glTF validator. That validator fully checks `KHR_mesh_quantization`. It cannot decode `EXT_meshopt_compression`: it reports the extension as unsupported (INFO) and the compressed views as possibly unused ([ADR 0026](decisions/0026-m10-glb-compression.md)).
- **Path clean-up:** at publish time the report is written to `qa/validator-report.json`. Absolute product paths in it are replaced by `.` and the home directory by `~`.

#### Product integrity and companion join (`companion.py:check_product`)

The check starts at the root `tileset.json` and walks every tileset and external tileset:

- every content URI must resolve to a file;
- every GLB must parse, including every primitive and accessor, after meshopt decoding;
- every GLB property table must be readable.

The `feature_id`s found in the GLBs must equal the companion's IDs in both directions, with no duplicates in the companion. Terrain tiles, which carry one `terrain:<tile>` ID each, are excluded. Each feature's `tile_ids` list must also equal the set of tiles whose GLBs contain it. Tile IDs are rebuilt from `layers/<layer>/tiles/<level>/<ix>_<iy>.glb` using the grid ID in the manifest. The check also lists companion columns that `FIELDS` does not document.

#### QA report (`qa/report.py:build_report`)

The report is assembled from the product directory only, so `3dgeo-tiles qa <product>` can recreate it later. It reads:

- `manifest.json`, `source_lock.json`, `attribution.json` and `ATTRIBUTION.md`;
- the companion layer;
- the tilesets and GLBs;
- `qa/stages.json` and `qa/stages/<stage>_qa.json`, which publish copies in;
- `qa/validator-report.json`.

It holds durations but no wall-clock timestamps. Each check gets a status: `pass`, `warn`, `fail`, or `info` when the value is missing.

**Threshold rows:**

| id | Metric | Limit | Source of the value |
|---|---|---|---|
| `terrain.rmse` | RMSE of the L3 mesh against LiDAR ground points, over points within `outlier_m` = 1.0 m of the mesh | ≤ 0.15 m (`terrain.qa.rmse_m`) | terrain stage QA ([ADR 0043](decisions/0043-terrain-qa-outliers.md)) |
| `terrain.p95` | P95 of \|dz\| over the same points | ≤ 0.35 m (`terrain.qa.p95_m`) | terrain stage QA |
| `terrain.outliers` | share of LiDAR ground points more than 1.0 m from the mesh | ≤ 0.01 (`terrain.qa.outlier_share_max`) | terrain stage QA (ADR 0043) |
| `vertical.anchor` | \|(h − H_dem) − N\| at the anchor, where h is the ellipsoidal height of the L3 mesh, H_dem the bilinear DEM height and N the geoid separation at the anchor | ≤ 0.15 m (constant) | terrain stage `anchor_check` (§5.1 vertical chain) |
| `terrain.area.L<n>` | \|plan area of level n's terrain triangles − AOI area\| / AOI area | ≤ 0.005 (`TERRAIN_AREA_TOL`) | computed in the report from the GLBs (ENU) and the AOI (projected CRS) |
| `buildings.lod22_share` | share of buildings over 30 m² delivered as LoD2.2 | ≥ 0.80, warn ≥ 0.70 (`buildings.qa`) | buildings stage QA |
| `buildings.roof_dsm` | median \|LoD2.2 roof − DSM\| over reconstructed roofs | ≤ 0.5 m | buildings stage QA |
| `buildings.roof_dsm_official` | median \|roof − DSM\| over official 3D buildings (only when present) | ≤ 1.0 m | buildings stage QA ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)) |
| `roads.overlap` | relative overlap area of road surfaces (within ground parts and within decks) | ≤ 0.0 | transport stage QA (§6.7 step 3) |
| `roads.clearance_low` | share of road samples (0.5 m grid) less than 0.05 m above the rendered terrain | ≤ 0.0 | transport stage QA (ADR 0017) |

The terrain area check measures triangle areas in ENU (true metres on the ground) and compares them with the AOI area in the projected CRS. The relative error therefore includes the projection's area scale. At Kaiapoi that is 0.079%, matching k² ≈ 0.9992 for NZTM there ([ADR 0019](decisions/0019-m9-style-qa-publish.md)). Skirts are vertical and add no plan area.

**Budget rows (plan §5.8).** The limits are constants in `qa/report.py:BUDGETS`.

- **Area scaling:** wall time, working disk and product size were set for the 5.28 km² POC AOI. For a larger AOI they are multiplied by the area ratio, and never scaled down ([ADR 0028](decisions/0028-m10-larger-aois.md) item 10). The per-process and per-GLB limits are not scaled.

| id | Value | Limit (POC area) |
|---|---|---|
| `budget.wall_time` | build wall time (sum of stage times when re-run by `qa`) | 7,200 s × area scale |
| `budget.peak_rss` | largest per-stage peak RSS | 16,384 MB |
| `budget.working_disk` | disk used by this build's stage directories (hard links counted once) | 30 × 10⁹ bytes × area scale |
| `budget.product` | product directory size | 1.5 × 10⁹ bytes × area scale |
| `budget.glb` | largest GLB that is not a terrain leaf | 8 MiB |
| `budget.terrain_leaf_glb` | largest terrain GLB at the deepest terrain level | 12 MiB |

- **Peak RSS:** the figure comes from `getrusage`. It is the lifetime maximum of the process and its children, so each stage's figure means "peak so far".

**Descriptive sections:**

- **Sources:** each lock source (role, version, licence, asset count and bytes) and whether it is read remotely. Also listed: missing expected roles (dem, dsm, imagery, lidar, buildings, transport, water) and empty expected layers.
- **Runtime:** stage fingerprints, seconds and peak RSS.
- **Output:** product bytes, GLB count, tilesets, tiles per level per layer, GLB total/max/P95 per layer, the five largest GLBs, and an encoding census: how many GLBs use meshopt and how many quantization. A fallback build shows meshopt 0.
- **Features:**
  - counts by type;
  - buildings by `height_source` and `lod`, with observed, official and inferred height shares, and the roof-colour-observed share;
  - trees and canopy patches, with archetype counts, canopy area and median tree height;
  - roads by class and area;
  - water by `level_source` and area.
  - Also: null shares of key attributes per type, fallback counts and top reasons, and the number of invalid companion geometries.
- **Integrity:** the integrity and join summary, attribution completeness, the validator summary, and the stage QA summaries.
- **Known limitations:** a fixed list of known limitations.

**Blockers.** Any of these sets the status to `fail`:

- the integrity or join check fails;
- a lock source has no attribution text, or `ATTRIBUTION.md` is missing;
- a feature has no `licence_refs`, a malformed one, or names a source that is not in the lock (`_feature_licences`);
- the validator reports any error;
- any threshold row has status `fail`;
- a restricted licence was used and the product doesn't say so (ADR 0105);
- with a city model, one of its files fails its own checks (section 13);
- any budget is over 2× its limit.

Warnings, and budgets between 1× and 2× their limit, are reported but do not block. With a modelled point cloud, the checks against LiDAR and the roof checks have the status `info` and cannot fail (ADR 0097). The report is written as `qa/qa-report.json` (schema `3dgeo-tiles-qa@1`) and rendered as `qa/qa-report.md`.

#### Licence provenance (`provenance.py`, dev issue 62)

Licences are traced at two levels:

- **Product:** the source lock records each source's licence and attribution. `attribution.json` and `ATTRIBUTION.md` are generated from the lock, and QA blocks publication if a source has no attribution text. The viewer shows the list.
- **Feature:** every companion row's `licence_refs` is a JSON list, sorted, of the **lock source IDs** whose data determine the feature's geometry or attributes. A feature's licences are found by looking its IDs up in `ATTRIBUTION.md`.

| Features | `licence_refs` |
|---|---|
| Buildings (reconstructed) | the footprint source, DEM, LiDAR and DSM; the imagery when the roof colour was observed |
| Buildings (official 3D) | the 3D source and the DEM; the imagery when the roof colour was observed |
| Roads, paths, rail | the transport source and the DEM; the DSM for bridge decks |
| Water | the water source and the DEM; the LiDAR when the level came from class-9 points |
| Trees, canopy patches, canopy surfaces | the LiDAR and the DEM. A tree also lists the sources that decided its species or leaf habit: a tree list (`tree_points`), the land cover sources and the ecoregions that chose its mix, the forest type that gave its deciduous share, and a user's species areas ([ADR 0151](decisions/0151-plants-from-land-cover.md) §9, [ADR 0104](decisions/0104-leaf-habit-land-cover-and-species-areas.md)) |
| Barriers | mapped: the infrastructure source and the DEM; rule-based: the land-use, buildings, transport, imagery, DSM and parcels sources present, and the DEM |

Rules:

- Data used only to *exclude* or *move* a feature (trees in buildings, trunks off streets) are not listed.
- Product-wide inputs (the geoid grid, used by every height conversion) are credited once, in `ATTRIBUTION.md`.
- An Overture record's own upstream licence stays in its `source_properties`.

**Overall licence:** `licences.product_licence` works it out from the sources used, and the tiles stage writes it into the manifest, `attribution.json`, `ATTRIBUTION.md` and the root `tileset.json` (ADR 0150). It is ODbL-1.0 as soon as any source is ODbL. [licences.md](licences.md) has the full table.

#### Atomic publish (`publish.py:publish`)

1. The tiles stage directory is hard-linked into `<output>/<aoi_id>/.staging-<fp16>-<pid>/`, where `<fp16>` is the first 16 hex digits of the tiles stage fingerprint. The default output is `build/`.
2. `qa/stages.json` is written, with each stage's fingerprint, seconds, peak RSS and whether it was built in this run. Every stage's `*_qa.json` is copied to `qa/stages/`.
3. Shared model libraries, if any, are copied to `<output>/libraries/`. Then the validator runs, unless `--no-validate` is given. Then the QA report is built and written.
4. The staging directory is renamed to `<output>/<aoi_id>/<fp16>/`. If that directory already exists, it has the same fingerprint and therefore the same content, so it is swapped for the fresh copy and only `qa/` changes.
5. If there are no blockers, `latest.json` (`{"aoi_id", "product"}`) is replaced atomically with a temporary file plus `os.replace`. If there are blockers, the product directory stays for inspection, `latest.json` keeps pointing at the previous product, and `build` exits with status 1.

`3dgeo-tiles qa <product>` rewrites the report for an existing product. With `--validate` it reruns the validator, and it keeps the build-time wall time.

#### Local server (`serve.py`)

`3dgeo-tiles serve` is a small static HTTP server for local viewing, not production. It serves the CesiumJS viewer at `/` and a product at `/tiles/` (it follows `latest.json`).

- **Address:** it binds to 127.0.0.1 by default.
- **Headers:** it sets explicit MIME types (`.glb` → `model/gltf-binary`) and `Access-Control-Allow-Origin: *`.
- **No caching:** it sends `Cache-Control: no-store`, and ignores conditional requests so that it never answers 304.
- **Ranges:** it answers single `Range` requests with 206.

### Inputs and outputs

- **Reads:**
  - the tiles stage output `work/tiles/<fp16>/`;
  - every stage's `_stage.json` and `*_qa.json`;
  - the AOI polygon, for the area check and the budget scaling;
  - the work root, for the working-disk measure.
- **Writes, under `build/<aoi_id>/<fp16>/` (immutable):**
  - every product file listed in section 10;
  - `qa/stages.json`;
  - `qa/stages/<stage>_qa.json`;
  - `qa/validator-report.json`;
  - `qa/qa-report.json` and `qa/qa-report.md`.
- **Pointer:** `build/<aoi_id>/latest.json`.

### Limitations

- **meshopt views go unvalidated:** the validator cannot see the geometry inside meshopt-compressed views (see section 10).
- **Validator warnings never block:** only errors block publishing.
- **Some limits are hard-coded:** the QA limits for `vertical.anchor`, `roads.overlap`, `roads.clearance_low`, the terrain area tolerance and all budgets are constants in `qa/report.py`. There are no settings for them.
- **The anchor check is a single point:** `vertical.anchor` checks one point, the anchor, and compares the mesh with the DEM there through the same transform. It shows that the vertical chain was applied at all, but it is not an independent check of the geoid model. Independent checks are the geoid guard's separation range (section 12) and the LiDAR comparisons.
- **Wall time when re-run:** when `qa` is re-run without the original build, the wall-time budget falls back to the sum of stage times, which leaves out time spent in skipped stages.
- **Building geometry varies between older products:** until buildings algorithm version 31, roofer 1.0.0 gave slightly different roofs on every run ([ADR 0019](decisions/0019-m9-style-qa-publish.md) item 6). Compare the buildings of those products within a tolerance.

### Implementation

- `three_dgeo_tiles/validator.py:run_validator`: runs the pinned validator and returns the parsed JSON report.
- `three_dgeo_tiles/validator.py:validator_main`: finds the installed validator entry point.
- `three_dgeo_tiles/companion.py:check_product`: walks the tilesets, parses the GLBs, and runs the join and `tile_ids` checks.
- `three_dgeo_tiles/companion.py:ProductCheck`: holds the check results, with `ok` and `summary`.
- `three_dgeo_tiles/companion.py:FIELDS`, `fields_markdown`, `write_gpkg`: the companion field dictionary and the GeoPackage copy.
- `three_dgeo_tiles/qa/report.py:build_report`: assembles the QA report, thresholds, budgets and blockers.
- `three_dgeo_tiles/qa/report.py:budget_limits`: the §5.8 limits scaled by AOI area.
- `three_dgeo_tiles/qa/report.py:terrain_area`: per-level terrain plan area from the GLBs.
- `three_dgeo_tiles/qa/report.py:encoding_census`, `glb_extensions`: counts the meshopt and quantization GLBs.
- `three_dgeo_tiles/qa/report.py:report_markdown`, `write_report`: writes `qa-report.json` and `qa-report.md`.
- `three_dgeo_tiles/publish.py:publish`: staging, QA, the rename, and the gated update of `latest.json`.
- `three_dgeo_tiles/publish.py:run_validation`: the validator report with paths cleaned.
- `three_dgeo_tiles/serve.py:make_server`: the local viewer and product server.
- `three_dgeo_tiles/cli.py:build`, `qa`, `validate`, `serve`: the command-line entry points.

## 12. Cross-cutting: coordinates, stage runner, styles

### Method

#### Region profiles and the processing CRS

All processing happens in one projected horizontal CRS combined with a national height system. Both are set by a **region profile** `config/regions/<id>.yml` ([ADR 0039](decisions/0039-region-profiles.md)):

| Region | Horizontal CRS | Height system | Geoid grid | Expected h − H | Tile grid |
|---|---|---|---|---|---|
| `nz` | EPSG:2193 NZTM2000 | EPSG:7839 NZVD2016 | `nz_linz_nzgeoid2016.tif` | 11.9–12.5 m | `nztm-q` |
| `ch` | EPSG:2056 CH1903+/LV95 | EPSG:5728 LN02 | `ch_swisstopo_chgeo2004_ETRS89_LN02.tif` | 46.8–47.8 m | `ch-lv95-q` |
| `lu` | EPSG:2169 LUREF/Luxembourg TM | EPSG:5774 NG95 | `us_nga_egm08_25.tif` (EGM2008, composed) | 46.0–49.0 m | `lu-luref-q` |
| `ch-utm32` | EPSG:32632 WGS 84 / UTM zone 32N | EPSG:3855 EGM2008 | `us_nga_egm08_25.tif` (composed) | 48.5 to 50.5 m | `ch-utm32n-q` |
| `us-utm12` | EPSG:6341 NAD83(2011) / UTM zone 12N | EPSG:5703 NAVD88 | `us_noaa_g2018u0.tif` (composed) | −30.5 to −28.0 m | `us-utm12n-q` |
| `us-utm18` | EPSG:6347 NAD83(2011) / UTM zone 18N | EPSG:5703 NAVD88 | `us_noaa_g2018u0.tif` (composed) | −30.0 to −28.0 m | `us-utm18n-q` |
| `ca-utm18` | EPSG:2959 NAD83(CSRS) / UTM zone 18N | EPSG:6647 CGVD2013 | `ca_nrc_CGG2013n83.tif` | −33.5 to −31.5 m | `ca-utm18n-q` |
| `br-utm20` | EPSG:31980 SIRGAS 2000 / UTM zone 20S | EPSG:3855 EGM2008 | `us_nga_egm08_25.tif` (composed) | 0.5 to 4.0 m | `br-utm20s-q` |
| `br-utm21` | EPSG:31981 SIRGAS 2000 / UTM zone 21S | EPSG:3855 EGM2008 | `us_nga_egm08_25.tif` (composed) | −19.0 to −16.5 m | `br-utm21s-q` |

Each profile also gives:

- an ISO 3166-1 `country`;
- the sha256 of its grid;
- a `check_point` for the separation check;
- a `geoid_operation` (`proj` or `compose`);
- a `traffic_side` (`left` in NZ, `right` in CH and LU), which decides which half of a road the give-way lines cover.

**How the region is chosen:**

1. The source profile's `region` key is required (ADR 0079): a profile without one is refused, and nothing defaults to NZ. `resolve` copies it into the source lock. Locks written before 0.16.0 leave it out for NZ; `build_context` reads those as `nz` and logs a warning.
2. `build_context` activates the lock's region with `crs.set_region` before the AOI is projected.
3. The region also selects the tile grid file, and the `country` used for the advisory scope check of the style profile.
4. Stage workers are spawned processes, so `set_region` exports `$THREEDGEO_REGION` for them to inherit.

`crs.region()` raises `RegionNotSetError` when no region is active. `crs.NZ_REGION` is a built-in copy of `nz.yml`, used outside a checkout when `nz` is asked for by name; a test keeps the two equal. Names such as `nztm_to_enu` and `Aoi.nztm` predate regions and mean "the processing CRS".

#### Vertical transform and the geoid guard

`crs.vertical_transformer` returns the transformer from the processing CRS (`<horizontal>+<vertical>`) to EPSG:4979 (WGS 84 geographic 3D). How it is built depends on the region's `geoid_operation`.

**`geoid_operation: proj` (NZ, CH)** ([ADR 0009](decisions/0009-coordinates-and-geoid.md)):

- PROJ network access must be off. Builds never fetch grids at run time, and pixi activation sets `PROJ_NETWORK=OFF`.
- The grid directory `$THREEDGEO_DATA_DIR/proj` is appended to PROJ's search path.
- `TransformerGroup(processing CRS → EPSG:4979)` must report `best_available`.
- The chosen pipeline must contain `vgridshift` with the region's grid.
- **Why these checks:** without the grid, PROJ silently falls back to a "ballpark" vertical operation with h = H. That would sink the whole scene by the geoid separation, about 12 m in NZ and 47 m in Switzerland.

**`geoid_operation: compose` (LU)** ([ADR 0042](decisions/0042-luxembourg-official-buildings.md)):

- **Why it is needed:** PROJ has no grid-based operation to NG95, so the transform is assembled from two parts.
- **Horizontal part:** PROJ's best horizontal operation, EPSG:2169 → EPSG:4326, is taken as a pipeline string. Its structure is checked.
- **Vertical part:** an inverse `vgridshift` step on the EGM2008 grid is inserted before the final unit conversion, which adds the grid's separation to H.
- **Accuracy:** EGM2008 stands in for an NG95 geoid. A check on a 5 km grid over the country found EGM2008 0.20 m (s.d. 0.06 m) above the official separation implied by the ACT's LUREF 3D transformation. This offset was accepted.

`crs.assert_geoid_available` is the guard. It transforms the region's check point at H = 0 and fails hard unless h − H falls in the region's `separation_range`. A grid sha256 that differs from the recorded value is only a `doctor` warning, because PROJ-data may republish a grid. The separation range is the gate.

#### Anchor, ENU frame and glTF axes

All output vertices are local metres about one **anchor**, shared by every layer of a product:

- **Position:** the anchor is the AOI polygon's centroid in the processing CRS, at H = 0 m in the region's height system (`terrain.stage.anchor_for`, `crs.make_anchor`).
- **Geodetic coordinates:** the vertical transformer gives its longitude, latitude and ellipsoidal height h. At H = 0, h is the geoid separation N at the anchor.
- **ECEF:** PROJ converts EPSG:4979 to EPSG:4978 to give the ECEF position.

**Transforming a vertex** (x, y, H) (`crs.nztm_to_enu`): the vertex goes through the vertical transformer to (lon, lat, h), then to ECEF, then to ENU, with ENU = R·(X − X_anchor). R's rows are the east, north and up unit vectors at the anchor (`enu_rotation`). Every vertex goes through the full geodetic chain, so the Earth's curvature and the geoid are applied exactly at each vertex. There is no planar approximation.

**Axes and the root transform:**

- ENU is written to glTF as (E, U, −N) (`enu_to_gltf`), a proper rotation, so winding is preserved.
- Each layer root's `transform` is the column-major 4×4 ENU→ECEF matrix at the anchor (`enu_to_ecef_matrix`).
- A 3D Tiles client applies the standard y-up → z-up rotation and then this matrix, which places the content on the WGS 84 ellipsoid.
- Positions in the GLB are float32 metres relative to the anchor. With a quantized layer they are SHORT relative to each primitive's centre (section 10).

#### Stage runner, fingerprints and caching

The build is a fixed sequence of stages (`pipeline/build.py:default_pipeline`): prepare, features, terrain, transport, water, context, buildings, vegetation, barriers, furniture, groundcover, citymodel, tiles. Context runs before buildings because building styles read its labels ([ADR 0072](decisions/0072-context-rules.md)). Each stage declares:

- its upstream stages;
- the lock roles it reads;
- its `pipeline.yml` section;
- an `algorithm_version`;
- optionally, whether it consumes the style profile and whether it writes GLBs.

| Stage | Upstream | Algorithm version | Style in fingerprint |
|---|---|---|---|
| prepare | – | 4 | no |
| features | – | 7 | no |
| terrain | prepare, features | 10 | section `ground` only |
| transport | prepare, features, terrain | 11 | whole profile |
| water | prepare, features, terrain | 12 | whole profile |
| context | prepare, features, terrain, transport, water | 9 | no |
| buildings | prepare, features, terrain, context | 26 | whole profile |
| vegetation | prepare, features, terrain, transport, water, context, buildings | 20 | whole profile |
| barriers | prepare, features, terrain | 5 | sections `barrier`, `road` |
| furniture | prepare, features, terrain; parking bays from transport | 1 | sections `furniture`, `road` |
| groundcover | prepare, features, terrain; the landcover stage's site record when plants are chosen by the land map | 1 | sections `groundcover`, `road` |
| citymodel | terrain, buildings, water | 2 | no |
| tiles | terrain, buildings, transport, water, vegetation, barriers, citymodel; furniture and groundcover when they wrote a layer | 9 | whole profile (it is copied into the product) |

The versions are those of 0.246.0. The code is authoritative (`algorithm_version` in each `stage.py`).

A stage that lists sections also takes the style's `id`, `version` and `global_seed` into its fingerprint, because its random draws depend on them. Terrain doesn't: it is seeded by `ground.seed`, so a new style version keeps it.

**Fingerprint inputs** (`fingerprint_inputs`; the fingerprint is the sha256 of the canonical JSON, with sorted keys and compact separators):

- the stage name and its algorithm version;
- the upstream stage fingerprints. An `optional_upstream` stage counts only when it wrote a layer (ADR 0112);
- the content of side tables that the stage reads from another stage (ADR 0134);
- the lock entries for the stage's roles, sorted by `source_id`. `retrieved_at`, `native_res_m` and local asset paths are removed, so re-resolving the same versions or moving the cache invalidates nothing ([ADR 0014](decisions/0014-m4-stage-runner-prepare-features.md), ADR 0028);
- the stage's own `pipeline.yml` section, after the source profile's `pipeline:` overrides are merged in;
- the AOI sha256 and the halo;
- the grid fingerprint;
- the style hash: the whole profile's sha256 for `consumes_style` stages, or the sha256 of only the listed top-level sections for stages that declare `style_sections`;
- for stages that write GLBs: the *effective* `gltf` encoding (meshopt off if the library fails its self-test) and the metadata schema version, so a schema change rebuilds every GLB layer ([ADR 0046](decisions/0046-metadata-schema-1-2.md));
- for stages that write tilesets: the 3D Tiles version, when it is not the default (ADR 0087);
- whatever a stage returns from `extra_fingerprint`, such as the versions of opt-in features (ADR 0054);
- for the tiles stage: the software version (ADR 0051) and git commit (ADR 0150).

The `runtime` section (worker count, default 8, capped at the CPU count) is not fingerprinted: it changes how a run executes, never what it produces.

**Caching and resuming** (ADR 0014):

- **Where a stage writes:** a stage writes into `work/<aoi_id>/<stage>/.partial-<fp16>/`. On success it writes `_stage.json` and the directory is renamed to `<fp16>/`. `_stage.json` holds the fingerprint, the inputs, step timings, seconds, peak RSS, outputs, and the sha256 and size of every file.
- **Skipping:** a stage whose `<fp16>/_stage.json` holds the same fingerprint is skipped.
- **Resumable steps:** inside a stage, named steps (`Workspace.step`, `Workspace.parallel_steps`) record their results in `_steps/<name>.json`. After a crash or a kill, the rerun reuses the partial directory and redoes only unfinished steps.
- **Locking:** an exclusive `flock` on `work/<aoi_id>/<stage>/.lock` stops two runs from sharing a partial directory.
- **Parallel steps:** they run in a `spawn` process pool. Forking after GDAL has started threads can deadlock. Workers ask the kernel (`PR_SET_PDEATHSIG`) to kill them when the parent dies.
- **Cache check:** `BuildContext.asset_file` checks each cached source file's sha256 against the lock before a stage reads it. The cache is shared between AOIs, and the fingerprint uses the lock's checksum, not the file's.

**Determinism rules applied across stages:**

- rows and features are sorted (usually by `feature_id`) before writing;
- no wall-clock values in content files;
- JSON is written with fixed formatting;
- GeoParquet metadata is written by the package's own code;
- meshopt codec versions are fixed;
- all pseudo-random choices are seeded per feature (below).

Two clean builds from the same lock give the same stage fingerprints and byte-identical GLBs and tilesets for every layer. Until buildings algorithm version 31 the buildings layer was the exception, because roofer 1.0.0 did not repeat itself ([ADR 0016](decisions/0016-m6-buildings-roofer.md), amended; [ADR 0019](decisions/0019-m9-style-qa-publish.md) item 6).

#### Style profiles

A style profile is a data-only JSON document (`styles/*.json`). It holds the appearance parameters the sources cannot give, and `config/pipeline.yml` holds only algorithm parameters ([ADR 0019](decisions/0019-m9-style-qa-publish.md) item 1).

- **Validation:** `style.load_style` validates the profile against `styles/schema.json` (JSON Schema 2020-12, unknown keys rejected). It then checks the rules a schema cannot express:
  - every palette and weight group (facade palettes per group, the roof fallback palette, roof texture weights, the crown palette, tree archetype bands) must have a positive sum, and is normalised to 1;
  - `tree.archetype_weights` must have an `inf` band as the fallback.
- **Sections:** the top-level keys are `id`, `version`, `scope`, `provisional`, `description` and `global_seed`. The content sections are `building`, `road`, `ground`, `tree`, `water`, `barrier`, and an optional `evidence`. What each section controls is described in the layer sections.
- **Tree context rules** (optional, [ADR 0074](decisions/0074-tree-context-rules.md)): `tree.context_rules` work the same way for trees.
  - **Matching:** a rule's `when` lists vegetation contexts (§8.13) and/or context labels.
  - **What a rule may change:** archetype weights, the crown palette and shape rules are replaced whole (a rule defines its own height bands); crown palettes per archetype are replaced archetype by archetype. Trunk, canopy and foliage settings are shared.
  - **Validation:** each merged section is validated like the base.
- **Context rules** (optional, [ADR 0072](decisions/0072-context-rules.md)): `context_rules` is a list of rules.
  - **Matching:** each rule has `when` (lists of context labels, facade groups and/or archetypes, §5.8a) and a partial `building` section.
  - **Applying:** for each building, the first rule matching its context label and facade group is merged over the base section. The label is that of the street block holding its representative point, else its 100 m cell.
  - **What a rule may change:** facade palettes, jitter, door, roof fallback palette, roof tone and roof-pattern weights. Facade textures are shared per style and cannot change.
  - **Validation:** each merged section is validated like the base.
  - **Recording:** `style_choices` records `context` and, when a rule matched, `context_rule`. Without a matching rule the draws are those of the base section.
- **Facade group from the archetype** (optional, [ADR 0077](decisions/0077-archetype-facade-groups.md)): `building.facade_group_from_archetype` has a `map` (archetype → facade group) and an optional `min_confidence`.
  - It applies only to buildings whose mapped class gives no group (`other`); a mapped class keeps its group.
  - It is read from the base section only, since context rules match on the group.
  - The Swiss and Canterbury styles map houses and apartments to residential, shop/office, mid-rise and towers to commercial, and industrial sheds and farm buildings to industrial, from confidence 0.5. Civic buildings, outbuildings and `unknown` stay `other`. The default style does not use it.
- **Building style pack** (optional, [ADR 0115](decisions/0115-building-style-packs.md)): `building.pack` is `{"id": "<pack id>", "min_confidence": <0-1, optional>}` and names a pack in `buildings/library/packs/` (e.g. `nzl-canterbury`). Only a style chosen with `--style` can name one (ADR 0079); no shipped style does. `--style auto` sets the id to `auto`, with `boundaries` `osm` or `naturalearth`. Section 5.8b describes what a pack does to a building.
  - **Loading:** the pack is loaded and validated with the style. An unknown or invalid pack fails style loading. Base section only: context rules cannot set it.
  - **Look list:** the list under the building's archetype, when its confidence reaches the threshold and the pack has one (the threshold is `building.pack.min_confidence`; without it `facade_group_from_archetype.min_confidence`; without either 0.5); else the list under its facade group (`residential`, `commercial`, `industrial`, `other`); else none. A look's `when` (the context-rule matcher) filters the list and the weights are renormalised; if no look matches, the whole list is used.
  - **What a look sets:** the facade colour (from the look's wall palette, then `facade_jitter`), the door colour (from the look's door palette, where the style draws a door), and the unobserved roof colour: an observed orthophoto colour first, then a calibrated profile's measured `roof_fallback_palette` (ADR 0083), then the look's `fallback_palette`, then the style's palette. The window texture, the facade variant and the roof pattern stay the style's until the cell renderer (ADR 0115, order of work). `material_by_colour` is not applied yet, so the reddish tile boost still runs, and no `roof_material` is recorded (ADR 0115, amendment for step 2). **One exception, the glass roof (ADR 0161):** a look whose largest share of `roof.materials` is `glass` (the generic `glasshouse` look) records `roof_material: glass`, is drawn with the glass roof pattern (`textures.roof("glass")`: panes 0.6 m wide between glazing bars down the slope, a lap every 1.2 m, roughness 0.2) in place of the style's drawn pattern, and takes its roof colour from the look's `fallback_palette` even where the orthophoto gave a colour, because the photo sees what stands under the glass. The pattern's draw is still made, so no other draw moves.
  - **Seeds:** the look and its colours are drawn from their own streams of the building's seed (`Style.rng("<feature_id>/pack-look")`, `/pack-wall`, `/pack-door`, `/pack-roof`). The style's own draws are made first, as without a pack. So a building the pack does not cover keeps every draw, and a covered building keeps its facade variant.
  - **Recording:** `style_choices` gains `pack`, `pack_version`, `look` and `wall_material`, only for buildings that got a look, and the details the look asks for. [PRODUCTS.md](PRODUCTS.md#style_choices) lists the keys.
  - **Fingerprint:** the buildings stage's fingerprint gains `building_pack` (the pack id and the sha256 of the pack file, the materials and the shared and national looks it draws on). Without a pack, the fingerprint and the output are unchanged.
- **Scope is advisory:** a profile whose scope excludes the region's country logs a warning and does not block.
- **Default:** without `--style`, `styles/default.json` is used.
- **Seeds:** every generated choice for a feature comes from its own generator: `seed = int(sha256(f"{feature_id}|{id}@{version}|{global_seed}")[:16], 16)`, used with NumPy PCG64 (`Style.rng`). The draws are made in a fixed order. So the result depends only on the feature ID and the profile, not on processing order.
- **Helpers:** `pick_colour`, `pick_weighted` and `pick_variant` make weighted choices. `jitter_colour` applies uniform HLS offsets per building. `tone_rgba` scales lightness and saturation.
- **Provenance:** every generated feature carries `style_profile = <id>@<version>` in its tile properties and in the companion layer. The product contains a copy of the resolved profile (`style_profile.json`), and the manifest records its ref and sha256.

| Profile | Version | Scope | Provisional | Notes |
|---|---|---|---|---|
| `default.json` | 1.17.0 | global | no | generic, no regional claims |
| `canterbury.json` | 0.15.0 | NZ, NZ-CAN | yes | calibrated over Kaiapoi ([ADR 0027](decisions/0027-m10-canterbury-style.md)); rule `shelterbelt-conifers` ([ADR 0074](decisions/0074-tree-context-rules.md)); facade group from the archetype ([ADR 0077](decisions/0077-archetype-facade-groups.md)) |
| `switzerland.json` | 0.4.0 | CH, CH-ZH | yes | [ADR 0040](decisions/0040-zurich-poc.md); facade group from the archetype ([ADR 0077](decisions/0077-archetype-facade-groups.md)) |
| `luxembourg.json` | 0.1.1 | LU | yes | calibrated over Luxembourg City with the Swiss profile as the base ([ADR 0048](decisions/0048-luxembourg-style.md)) |
| `sonoran.json` | 0.3.0 | US, US-AZ | yes | roofs, roads and crowns measured over Tucson; arid trees ([ADR 0068](decisions/0068-arid-vegetation.md)), facades by hand ([ADR 0070](decisions/0070-sonoran-facades.md)), rule `compact-adobe` ([ADR 0072](decisions/0072-context-rules.md)) |
| `eastern-ontario.json` | 0.2.0 | CA, CA-ON | yes | Ottawa |
| `amazon.json` | 0.3.0 | BR | yes | the two Amazon sites, without LiDAR |

#### Style calibration from open data (`stylecal`)

`3dgeo-tiles style-calibrate` measures the colours that top-down open data can support and writes a provisional profile ([ADR 0027](decisions/0027-m10-canterbury-style.md)). First it runs the pipeline up to vegetation, reusing up-to-date stages. Then it opens the prepared orthophoto, DSM and DEM, and builds an nDSM as DSM − DEM.

**Measurement per feature:** the median colour of the brighter 75% of pixels by luminance, which drops shadowed pixels. At least 40 pixels are required.

| Layer | Sample area | Pixel filter | Strata | Fitted |
|---|---|---|---|---|
| Roofs | footprint shrunk by 0.75 m | – | footprint area: < 60, 60–250, 250–1000, ≥ 1000 m² | `building.roof_fallback_palette`, k = 5 |
| Roads (not bridges or tunnels) | centreline buffered to 30% of the class width, flat caps | nDSM ≤ 1.5 m; drop pixels with excess green 2G − R − B > 20 | Overture class | `road.surface_by_class[*].colour`: median of the calibration features, only for classes with ≥ 8 |
| Trees | 60% of the LiDAR crown radius (1.5 m if unknown) | excess green > 0 only (the ortho is not true-ortho) | height bands < 6, 6–15, ≥ 15 m | `tree.crown_palette`, k = 6 |
| Water polygons (not basins or swimming pools) | polygon shrunk by 2 m | nDSM ≤ 1.0 m | class | `water.colour`: median over all water bodies |

- **Sampling:** each stratum is thinned to at most 600 features, ordered by the sha256 of the feature ID.
  - **Bounded windows:** a road is sampled on the 100 m of centreline around its middle. Any feature whose bounds exceed 4 M orthophoto pixels (a river, a stadium roof) is sampled on a square of that size around a point inside it. Before this, one Christchurch river polygon needed over 6 GB.
- **Split by area (calibration v2, ADR 0083):** each feature takes the block key of a point inside it: its street block, else its 100 m context cell, else a 250 m grid cell. Blocks are split 50/50 into calibration and held-out halves by the first byte of the sha256 of the block key, so neighbouring features (often near-copies) never sit on both sides. Each feature also takes its context label (the block's, else the cell's, else `unknown`).
- **Palette fitting (`fit_palette`):** palettes are fitted by k-means in CIELAB (sRGB D65), with at most 50 iterations.
  - **Initial centres:** samples at evenly spaced lightness quantiles, so there is no random start.
  - **Colours:** each palette colour is the per-channel *median* RGB of its cluster.
  - **Weights:** cluster shares rounded to 0.01, sorted by weight.
  - A layer with fewer calibration features than k keeps the base palette.
- **Scoring:** both the base and the calibrated profile are scored on the held-out half, as the CIE76 ΔE from each feature to the nearest palette colour (median and P90). Water has too few bodies to hold out, so it is fitted and scored on all of them.
  - **Intervals:** each median comes with sample and block counts and a 95% interval from a block bootstrap: 400 resamples of whole held-out blocks, seeded per layer and context.
  - **Per context:** roofs, trees and each road class are also scored per context label. A context is reported on its own only with at least 30 held-out samples from at least 5 held-out blocks. Sparser contexts are pooled as `unknown` and listed in the report (`split.pooled_as_unknown`).
  - **Context-fitted palette:** where a context has at least max(5k, 30) calibration samples, a palette fitted to that context alone is scored too (`context_fitted`). This measures whether conditioning on context helps; it does not change the profile written.
- **What the output keeps:** the output is a deep copy of the base profile with only the measured keys replaced, `provisional: true`, and an `evidence` block. The block lists the method, the lock sources with licences, sample counts per stratum, what was measured, what was not observed (facades, tree archetypes, road widths), confidence `low`, and limits. The generators never read `evidence`.
- **Other outputs:** an optional contact sheet (`stylecal/sheet.py`) shows held-out orthophoto crops with the measured colour and the nearest palette colour. The written profile is validated again against the schema.
- **Determinism:** a rerun writes byte-identical outputs (ADR 0027).

#### Structural distributions by context (`stylecal.structure`, E2)

`3dgeo-tiles evaluate-structure <product> --report <json> [--context-dir <dir>]` checks, per context, whether a distribution learnt in that context describes held-out local evidence better than the generic one ([ADR 0084](decisions/0084-structural-distributions-by-context.md)).

- **Input:** the product's companion layer. Context labels come from each feature's `style_choices` (`context` for buildings, `vegetation_context` for trees).
- **Attributes (observed only):**
  - building footprint area (log10 m²);
  - building height, where the height source is LiDAR or the DSM;
  - tree height, crown radius, and the height to crown-width ratio.

  Road width (from the style's class table) and roof form (not in the companion) are listed as not observed and are not scored.
- **Split:** by block, as in calibration v2: street blocks or context cells with `--context-dir`, else 250 m grid cells. Labels with fewer than 30 held-out samples or 5 held-out blocks are pooled as `unknown` and scored against the generic model only.
- **Distances:** the context model (calibration blocks of the context) and the generic model (calibration blocks of all contexts) are each compared with the context's held-out blocks by the 1-Wasserstein distance and the Jensen-Shannon distance between histograms on 20 fixed bins. There is no overall score.
- **Intervals and verdict:** a block bootstrap (400 resamples, seeded) resamples held-out blocks and the context's calibration blocks. The verdict is "context closer" or "generic closer" when the 95% interval of the W1 difference excludes 0, and otherwise "no clear difference".
- **Code:** `three_dgeo_tiles/stylecal/structure.py:evaluate`; `cli.py:evaluate_structure`.

#### Render comparisons per context (`stylecal.review`, E3)

`scripts/evaluate/render_compare.py <before> <after> <out> --labels A B` renders two products of the same AOI from the same cameras, under the same light, for human review ([ADR 0085](decisions/0085-render-comparisons-per-context.md)).

- **Views:** `pick_views` chooses up to two places per building context and per vegetation context: 200 m cells with at least 8 features of the context, ranked by a hash of kind, context and cell. Buildings are seen from 260 m at −35°, trees from 160 m at −30°, heading north, aimed at the features' mean position at their median ground (or base) elevation.
- **Light:** the viewer's fixed sun (March equinox, 11:00 local solar time), no HDR, no shadows; headless Chromium at 1280×800. The sun time and HDR state are recorded per product.
- **Outputs:**
  - one contact sheet per context (rows are views, columns are products);
  - `report.json` and `report.md`, with per product the style, size and build time (`qa/stages.json`), and per context the features, the style variants drawn, and the fallbacks taken (archetype without evidence, roof colour not observed, geometry fallback, catch-all context).
- **Notes:** buildings with no style choices (official 3D models used as given) count as "style not applied", not as fallbacks. `--report-only` recomputes the summaries without rendering again.
- **Code:** `three_dgeo_tiles/stylecal/review.py:pick_views`, `summarise`; `scripts/evaluate/render_compare.py`.

#### Buildings against official 3D models (V5a of the v1.0 plan)

`scripts/evaluate/score_buildings.py <product> --reference-lock <lock> [--surface <dsm.tif>] [--json <out>] [--per-building <csv>] [--workers N]` scores a product's buildings against an official 3D building model that the product did not use. It refuses a product whose own lock holds that model, and two locks with different outlines.

- **Read:** our buildings come from the finished tiles (the finest level), so everything after the reconstruction is included. The official ones come from the reference lock's `buildings_3d` sources, checked against their sha256. Official buildings count when a point inside them lies in the outline.
- **Found:** at least half of the official footprint is covered by ours. A building of ours is extra when less than half of it is covered by official ones.
- **Height and roof:** both roofs are read on a 0.5 m grid, at least 0.5 m inside both footprints. A building's height difference is the median of ours minus official. The roof error is the RMSE of the difference, and the roof shape error is the same with the height difference removed.
- **Whose error it is:** with `--surface`, each roof is also compared with a LiDAR surface model. That surface is not independent of our roofs, which are built from the same survey.

Results from version 0.260.2, both sites built without their official buildings (30 December 2026):

| | Zurich | Luxembourg |
| --- | --- | --- |
| Reference | swissBUILDINGS3D | BATI3D 2023 |
| Official buildings found | 4,827 of 4,985 (96.8%) | 4,959 of 5,235 (94.7%) |
| Found, by size: under 30 m² | 157 of 228 | 94 of 194 |
| 30 to 100 m² | 605 of 657 | 1,584 of 1,700 |
| 100 to 500 m² | 3,449 of 3,479 | 2,853 of 2,896 |
| 500 m² and over | 616 of 621 | 428 of 445 |
| Extra buildings | 142 of 4,976 (2.9%) | 225 of 5,412 (4.2%) |
| Footprints, intersection over union | 0.89 | 0.82 |
| Height difference, median | +0.10 m | +0.34 m |
| Height difference, 5% to 95% | −0.22 to +0.59 m | +0.04 to +0.67 m |
| Height difference, RMSE | 1.32 m | 0.86 m |
| Roof error, median building | 0.50 m | 0.56 m |
| Roof shape error, median building | 0.44 m | 0.37 m |
| Ours minus LiDAR surface, median | −0.03 m | −0.13 m |
| Official minus LiDAR surface, median | −0.16 m | −0.46 m |

- **Large errors:** 194 buildings at Zurich and 55 at Luxembourg are more than 1 m off in height. Where only one of the two disagrees with the LiDAR surface by more than 1 m, it is ours 65 and 21 times, and the official model 70 and 15 times. One building of ours at each site among those is a full LiDAR roof (LoD2.2). The others are simpler fallback shapes.
- **Plain blocks (LoD1), since corrected:** the tables above are from products built before the check of section 5.4 (#335). A block then took its height from the building points even where they covered only a small, tall part of the footprint. With the check, over the plain blocks that match an official building:
  - Zurich: the mean height error goes from 3.94 to 2.96 m, and the blocks more than 3 m too tall from 40 to 25.
  - Luxembourg: 2.01 to 1.11 m, and 12 to 5.
  - Blocks more than 3 m too low stay at 6 and 2.
- **Code:** `scripts/evaluate/score_buildings.py`; tests in `packages/core/tests/unit/test_score_buildings.py`.

#### What each input adds: the input-removal experiment (V5e of the v1.0 plan)

`scripts/evaluate/input_removal.py` builds one site with everything, then once per input with that input taken away, then from building outlines and global data only. All builds use one source lock, so only the removed input differs. An input the pipeline can't do without is replaced by its global stand-in.

Zurich, eight builds, none of them using the official 3D buildings (31 December 2026, version 0.285.0; the build without imagery also has the fix released in 0.289.2, without which it stops):

![Six scores for the eight Zurich builds](evidence/input-removal/zurich.png)

| Build | Buildings found | Roof level, median / RMSE (m) | Height above ground, median / RMSE (m) | Ground, median / RMSE (m) | Trees on real canopy | Real canopy drawn | Roof colour from imagery | Same building type |
|---|---|---|---|---|---|---|---|---|
| Everything | 96.8% | +0.09 / 1.11 | +0.00 / 0.00 | −0.00 / 0.22 | 99.2% of 14,768 | 85.9% | 98.4% | 100.0% |
| No LiDAR | 96.8% | −3.33 / 7.19 | −5.14 / 8.92 | −0.00 / 0.22 | 94.6% of 3,108 | 47.5% | 98.3% | 97.9% |
| No national terrain | 96.4% | +0.10 / 1.41 | −5.91 / 7.25 | +4.20 / 5.71 | 98.5% of 9,987 | 71.2% | 98.5% | 98.7% |
| No imagery | 96.8% | +0.09 / 1.11 | +0.00 / 0.00 | −0.00 / 0.22 | 99.2% of 14,768 | 85.9% | 0.0% | 100.0% |
| No building register | 96.8% | +0.09 / 1.11 | +0.00 / 0.00 | −0.00 / 0.22 | 99.2% of 14,768 | 85.9% | 98.4% | 63.9% |
| No regional style | 96.8% | +0.09 / 1.11 | +0.00 / 0.00 | −0.00 / 0.22 | 99.2% of 14,768 | 85.9% | 98.4% | 100.0% |
| Outlines and global data, with the style | 96.8% | −1.06 / 5.80 | −8.76 / 10.93 | +4.20 / 5.71 | 95.9% of 2,608 | 45.2% | 47.4% | 35.9% |
| Outlines and global data only | 96.8% | −3.58 / 6.39 | −11.76 / 13.35 | +4.20 / 5.71 | 95.9% of 2,608 | 45.2% | 47.4% | 35.9% |

- **Reference:** roof levels are scored against swissBUILDINGS3D, and ground and trees against the swisstopo LiDAR. The build with everything uses that LiDAR, so its own tree and ground scores are not independent.
- **Compared with the full build, not with the truth:** height above ground and building type.
- **Roof level and height above ground differ:** roof level is in metres above sea level. Without the national terrain, the roofs stay at the right level because the LiDAR places them, but the ground under them is too high. The median building is then 5.9 m too short. The roof level alone doesn't show this.
- **Roof colour:** counted on the buildings where the full build doesn't reject the photo colour. It rejects the mixed colours of 983 tall buildings (ADR 0031).

What each input adds at this site:

- **LiDAR** adds the building heights and roofs, and most trees. Without it, 3,108 trees are drawn instead of 14,768, and the median building is 5.1 m too short.
- **The national terrain** adds the ground, and with it the height of buildings and trees above it. The global terrain (GEDTM30) is 4.2 m too high in this dense city.
- **Imagery** adds the roof colours. No other score changes.
- **The building register** adds the building type: without it, 36% of the buildings get another one.
- **The regional style** changes roof colours and construction choices, which none of these scores measure. It adds height only where nothing measures it: with global data only, the median error above ground is −8.8 m with the style and −11.8 m without.

Limits: one dense European city, one build per variant. A site with other buildings, slopes or forest can give another order.

Two changes these results point to, neither made yet:

- **Storeys from the register when there is no LiDAR.** The builds without LiDAR ignore the storeys the register records. Over 4,760 buildings, storeys × 3 m + 2.5 m gives a median error of +2.6 m and an RMSE of 4.9 m, for the 95% that have them. The fixed 6 m default gives −12.0 and 13.7 m.
- **Ground from the LiDAR when there is no national terrain.** The LiDAR has ground points, but such a build takes its ground from the global model.

**Code:** `scripts/evaluate/input_removal.py` (`build`, `score`, `table`, `figure`); tests in `packages/core/tests/unit/test_input_removal.py`.

#### Trees against a city's tree register (V5(d) of the v1.0 plan)

`scripts/evaluate/score_trees.py <product> --register <points> --aoi <outline> [--height COL] [--crown COL] [--reach 3]` compares the drawn trees with a tree register that the build did not use.

- **Found:** the registered tree has a drawn tree of its own within 3 m. One drawn tree answers for one registered tree at most.
- **By chance:** the same share after moving the register 15 to 40 m in eight directions. Dense trees match anything, so read each share against this.
- **No false trees counted:** a register lists a city's own trees, not private ones, so a drawn tree missing from it is not an error.

Christchurch central, against the City Council's Tree (OpenData) layer (CC BY 4.0, downloaded 31 December 2026). The trees are from the vegetation stage of version 0.289.4, run on the site's cached inputs (LiDAR of 2020–2021). Counted: standing trees with no planting date from June 2020 on.

| | All standing trees | Last inspected 2018 to 2023 |
|---|---|---|
| Registered trees | 17,750 | 4,666 |
| Under a drawn crown or canopy patch (by chance) | 85.8% (45%) | 79.7% (32%) |
| Found within 3 m (by chance) | 50.7% (12%) | 56.7% (11%) |
| Height, drawn minus registered: median / RMSE | +0.65 / 3.86 m | +0.58 / 2.49 m |
| Crown diameter, drawn minus registered: median / RMSE | +1.5 / 4.3 m | +1.5 / 3.5 m |

What became of all 17,750 registered trees, by their registered height:

| Height | Found | Drawn, but its middle is over 3 m away | In the crown of another registered tree | In a canopy patch only | Not drawn |
|---|---|---|---|---|---|
| All | 51% | 15% | 11% | 10% | 13% |
| Up to 5 m | 36% | 7% | 11% | 13% | 32% |
| 5 to 10 m | 58% | 10% | 14% | 12% | 6% |
| 10 to 20 m | 61% | 21% | 9% | 7% | 2% |
| Over 20 m | 47% | 41% | 6% | 5% | 1% |

- **Trees over 5 m are nearly all there.** Of the trees that are not drawn, 81% are up to 5 m tall: we draw no tree under 3 m, and a young street tree gives few LiDAR points.
- **Tall trees are often a few metres from the registered position.** A tree is put under the highest point of its crown. We tested five other points, such as the crown's middle with and without weighting by height, on 8,902 crowns that hold exactly one registered tree. The best was about 0.3 m nearer at the median. The same test with the register moved gives about the same gain, so it says nothing about the trunk. The highest point stays.
- **Neighbours merge.** Where crowns touch, two trees are often drawn as one, which also makes the drawn crowns wider.
- **Limits of the register:** 97% of its positions are marked approximate, so part of every distance is its own. 16% of the trees were last inspected before 2010, and heights agree better for the recently inspected ones.
- **Code:** `scripts/evaluate/score_trees.py`; tests in `packages/core/tests/unit/test_score_trees.py`.

#### Terrain scored against LiDAR ground

`scripts/evaluate/score_terrain.py` scores any terrain raster at any site ([ADR 0097](decisions/0097-br-region-and-no-lidar-sites.md), last amendment). Every candidate is warped to the reference's 1 m grid, and EGM2008 heights are converted to the region's height system through both geoid grids. A missing grid stops the run. The error is candidate minus LiDAR ground, on the cells that every candidate and the reference share, as 1 m cells and as means over 30 m blocks.

Under forest (LiDAR canopy of at least 10 m), 1 m cells, median / RMSE in metres:

| | Tapajós | Mamirauá |
|---|---|---|
| Copernicus GLO-30, uncorrected | +17.83 / 17.56 | +17.34 / 17.58 |
| GEDTM30 v1.2 | +3.16 / 4.36 | +6.37 / 7.53 |
| Corrected model as built (share 0.85) | +3.14 / 5.40 | +4.89 / 6.07 |
| Corrected model, share fitted at the other site (1.15; 1.05) | −1.95 / 5.15 | +2.15 / 4.39 |
| Cells | 2,014,724 | 1,254,041 |

- **Tuning:** the share of 0.85 was fitted on these two sites, so its row is not an independent score. The row below it is the fair comparison with GEDTM30.
- **GEDTM30 in the open** (canopy under 2 m): +0.26 / 3.43 m at Tapajós and +2.31 / 4.19 m at Mamirauá.
- **GEDTM30's version and scale:** its v1.3.1 record links to v1.2 for the 30 m files, so v1.2 is scored. The files carry a scale tag of 0.1, but their values are already metres; the scores use a scale of 1.
- **GEDTM30's uncertainty layer** does not predict its error at these sites: over 30 m blocks, the rank correlation with the absolute error is 0.19 at Tapajós and −0.20 at Mamirauá.
- **GEDTM30 as the ground of sites without LiDAR (ADR 0153 §2, 31 December 2026).** New builds of Tapajós, Mamirauá and Emmendingen take their terrain from GEDTM30 v1.2, and build the modelled surface (terrain plus canopy height) and point cloud on it. GLO-30 still finds the flattened water, whose bed is 1 m below its water height. A site whose profile names no ground source takes GEDTM30 too. Products built from older locks keep the corrected model. Each GEDTM30 product's QA report states the expected error by land class, from `terrain/expected_error.yml`:

  | GEDTM30, 30 m blocks | Median (m) | RMSE (m) | Sites |
  |---|---|---|---|
  | Open ground (canopy under 2 m) | −5.0 to +2.1 | 1.2 to 4.4 | 13 |
  | Closed forest (cover over 80%, canopy over 3 m) | −5.1 to +13.4 | 3.8 to 16.3 | 10 |
- **Check of the reference:** the report gives the spread of the LiDAR ground within 30 m blocks. At Mamirauá the file's own ground class holds canopy, so the ground is filtered from the last returns (`--filter-ground`).
- **Height datum at Mamirauá:** the LiDAR file states none. The scores assume that its heights are 2.26 m too high (ellipsoidal). Without that, every median error there is 2.26 m lower.
- **Code:** `scripts/evaluate/score_terrain.py`; tests in `packages/core/tests/unit/test_score_terrain.py`.

**Seven sites with LiDAR, none of them used to fit the corrected model.** The reference is each site's national LiDAR terrain and surface, without mapped buildings, and without mapped water and the 30 m around it. Median / RMSE in metres.

Under forest:

| | Cells | GLO-30 | GEDTM30 v1.2 | Corrected, share 0.85 | Corrected, share 1.05 |
|---|---|---|---|---|---|
| Franz Josef, NZ (2 m cells) | 9.6 M | +12.48 / 17.10 | +2.83 / 11.67 | +3.16 / 12.07 | +1.12 / 11.65 |
| Northland, NZ (2 m cells) | 1.1 M | +8.27 / 9.97 | +1.31 / 4.48 | +0.94 / 4.08 | −0.63 / 4.17 |
| Ottawa | 1.3 M | +4.98 / 8.03 | −1.25 / 3.42 | +0.19 / 2.20 | −0.95 / 2.87 |
| Burlington, US | 0.8 M | +10.22 / 12.33 | −0.16 / 3.64 | +0.80 / 3.60 | −1.14 / 4.22 |
| Luxembourg | 1.4 M | +6.60 / 10.46 | +1.50 / 4.65 | +1.43 / 5.18 | +0.24 / 5.53 |
| Zurich | 1.1 M | +6.32 / 7.14 | +4.39 / 5.45 | +4.95 / 5.95 | +4.67 / 5.79 |
| Christchurch | 1.2 M | +4.34 / 7.24 | +2.51 / 4.64 | +2.08 / 3.20 | +1.63 / 2.64 |

In the open, with the EGM2008 to region height conversion used:

| | Conversion (m) | GLO-30 | GEDTM30 v1.2 |
|---|---|---|---|
| Franz Josef, NZ (2 m cells) | −0.80 to −0.43 | −0.05 / 9.29 | −0.22 / 7.98 |
| Northland, NZ (2 m cells) | −0.41 to −0.35 | +0.42 / 2.23 | +0.18 / 2.32 |
| Ottawa | +0.01 to +0.02 | +0.26 / 2.81 | −2.12 / 3.35 |
| Burlington, US | +0.41 to +0.41 | +2.92 / 7.08 | −1.49 / 2.88 |
| Luxembourg | +0.00 to +0.00 | +2.28 / 5.18 | +0.64 / 3.54 |
| Zurich | +0.47 to +0.50 | +4.94 / 6.23 | +3.55 / 5.16 |
| Christchurch | −0.42 to −0.40 | +1.57 / 2.28 | +0.79 / 1.57 |

- **No model is best everywhere.** Under forest, GEDTM30 has a lower RMSE than the corrected model at Tapajós, Burlington, Luxembourg and Zurich, and a higher one at Mamirauá, Northland, Ottawa and Christchurch. Franz Josef is a tie. The corrected model is taken here with the share of 1.05 (1.15 at Tapajós).
- **Steep ground:** at Franz Josef every model's RMSE is over 14 m on 30 m blocks steeper than 30°, and about 2 m on flat ones for GEDTM30 and the corrected model.
- **Cities:** Christchurch, Ottawa, Burlington, Luxembourg and Zurich are urban. Their "forest" is street and park trees, and a 30 m cell there also holds roofs, which raise all the models.
- **North America:** its geoid grids are made for the NAD83 ellipsoid, whose heights are 1.13 m greater than the global one's at Burlington, 1.11 m at Ottawa and 0.40 m in Oregon. PROJ treats the two as equal, so the script takes that step itself (`ellipsoid_step`).
- **Check of the conversion:** at Christchurch, on 161 flat blocks clear of buildings, trees and water, the median of GLO-30 minus LiDAR is −0.04 m.

**Ten forests, and a rule that uses both models.** Products do not use this rule: the owner decided against mixing two sources ([ADR 0097](decisions/0097-br-region-and-no-lidar-sites.md), last section). The comparison is kept as evidence. `scripts/evaluate/forest_terrain_rules.py` compares the models over 30 m blocks where more than 80% of the LiDAR cells have something above 2 m and the mean canopy is over 3 m. The rule takes the lower of GEDTM30 and the corrected model where the canopy map, averaged over 30 m, is above 10 m, and GEDTM30 elsewhere. Median / RMSE in metres:

| | Blocks | Canopy, LiDAR / map (m) | GEDTM30 v1.2 | Corrected, share 0.85 | Corrected, share 1.05 | Lower of GEDTM30 and corrected 1.05 |
|---|---|---|---|---|---|---|
| Danum Valley, Malaysia | 18,341 | 33.9 / 19.5 | +13.37 / 16.32 | +12.61 / 16.20 | +8.88 / 13.70 | +6.94 / 11.89 |
| Sepilok, Malaysia | 30,855 | 31.2 / 21.7 | +11.18 / 15.02 | +7.93 / 13.09 | +3.86 / 10.82 | +3.01 / 9.99 |
| H.J. Andrews, US | 39,492 | 34.4 / 20.9 | +7.48 / 13.32 | +9.65 / 14.78 | +5.40 / 12.33 | +3.63 / 10.32 |
| Franz Josef, NZ | 75,169 | 12.0 / 9.4 | +1.98 / 11.14 | +2.74 / 11.56 | +0.87 / 11.18 | −0.26 / 10.82 |
| Sihlwald, Switzerland | 19,502 | 25.0 / 18.9 | +8.53 / 10.28 | +7.19 / 9.41 | +3.64 / 7.10 | +3.42 / 6.88 |
| Mamirauá, Brazil | 1,659 | 19.9 / 15.1 | +6.24 / 7.36 | +4.95 / 6.85 | +2.22 / 5.47 | +2.22 / 4.41 |
| Nordmarka, Norway | 14,948 | 9.3 / 14.0 | −5.12 / 6.34 | −4.53 / 5.53 | −7.11 / 7.83 | −7.64 / 8.26 |
| Waipoua, NZ | 17,203 | 15.1 / 8.6 | +4.24 / 5.57 | +5.06 / 6.21 | +3.39 / 5.19 | +2.65 / 4.72 |
| Northland, NZ | 12,481 | 8.1 / 8.5 | −0.51 / 4.00 | −0.86 / 3.63 | −2.41 / 4.36 | −2.17 / 4.38 |
| Tapajós, Brazil | 2,476 | 17.7 / 13.8 | +1.77 / 3.83 | +2.46 / 6.86 | −0.35 / 6.65 | −0.93 / 3.47 |
| **Mean RMSE** | | | **9.32** | **9.41** | **8.46** | **7.51** |

- **Result:** the rule has a lower RMSE than GEDTM30 at 8 of the 10 forests and a higher one at 2 (Nordmarka and Northland). The mean gain is 1.8 m; resampling the ten sites gives a 95% range of 0.5 to 3.1 m.
- **Why it works:** both global models still hold part of the canopy in tall forest, and the canopy map is too low there, so subtracting it removes too little.
- **Expected error in closed forest:** 3.8 to 16.3 m RMSE with GEDTM30 alone, and 3.5 to 11.9 m with the rule.
- **What is independent:** the rule was thought of after seeing these sites, so its form is not independently tested. The share was tested: chosen without the site being scored, it comes out at 1.10 to 1.20 and the mean RMSE is 7.61 m.
- **Block size and mask** differ from the 1 m tables above, so the figures are not the same.

Where there is little or no forest:

| RMSE (m) | Open ground, GEDTM30 | Open ground, lower | Whole site, GEDTM30 | Whole site, lower |
|---|---|---|---|---|
| Nordmarka | 3.31 | 4.11 | 6.14 | 7.21 |
| Burlington | 2.86 | 3.10 | 2.82 | 3.19 |
| Ottawa | 4.43 | 4.43 | 3.19 | 3.24 |
| Luxembourg | 3.11 | 3.11 | 4.06 | 4.18 |
| Zurich | 1.89 | 1.89 | 5.55 | 5.54 |
| Christchurch | 1.47 | 1.47 | 1.99 | 1.81 |
| Northland | 1.73 | 1.73 | 2.68 | 2.83 |
| Sihlwald | 1.47 | 1.46 | 7.02 | 4.92 |

GEDTM30 on open ground (30 m blocks with under 5% of cells more than 2 m above the ground), for the sites with at least 20 such blocks:

| | Blocks | Median / RMSE (m) |
|---|---|---|
| Ottawa | 1,290 | −5.03 / 4.43 |
| Burlington | 3,797 | −2.88 / 2.86 |
| Nordmarka | 3,477 | −1.71 / 3.31 |
| Waipoua | 86 | −1.50 / 2.37 |
| Sepilok | 59 | −1.13 / 2.18 |
| Zurich | 883 | −1.02 / 1.89 |
| Luxembourg | 645 | −0.47 / 3.11 |
| Franz Josef | 30,034 | −0.29 / 2.82 |
| Sihlwald | 13,045 | +0.07 / 1.47 |
| Christchurch | 1,924 | +0.14 / 1.47 |
| Tapajós | 207 | +0.25 / 1.23 |
| Northland | 22,089 | +0.42 / 1.73 |
| Mamirauá | 584 | +2.14 / 2.09 |

- **References:** swissALTI3D (2019 and 2020) and swissSURFACE3D (2018); Kartverket's national terrain and surface models; USGS 1 m terrain and the same survey's first returns (2021), thinned to 8 m spacing at H.J. Andrews; LINZ Northland LiDAR (2018–2020); and the 2020 Sabah survey at the UK's CEDA archive.
- **Sabah heights:** the survey states no height reference. Its lowest surface is 53 m at Sepilok, which reaches the coast. That fits ellipsoid heights, so EGM2008 is subtracted, and the lowest surface becomes 1.3 m.
- **No independent check of the height conversion** was possible at H.J. Andrews, which has no open, flat land.
- **Tests:** `packages/core/tests/unit/test_forest_terrain_rules.py`.

#### Logging and secrets

- **Logging:** logs are structured with structlog, written to stderr, as console or JSON.
- **Redaction:** a processor runs on every event before rendering and redacts string values, exceptions and paths.
  - Values of known credential variables are replaced by `***REDACTED***`. These are `LINZ_DATA_SERVICE_API_KEY`, `LINZ_BASEMAPS_API_KEY`, `THREEDGEO_API_TOKEN`, and any variable whose name ends in KEY, TOKEN, SECRET or PASSWORD, for values of 6 characters or more.
  - The home directory is written as `~`.
- **Secrets:** code tests only whether a secret is set (`secrets.is_set`). Builds work with no keys set.

### Inputs and outputs

- **Reads:**
  - `config/regions/<id>.yml`;
  - the region's geoid grid under `$THREEDGEO_DATA_DIR/proj` (fetched once with `3dgeo-tiles fetch-geoid --region <id>`);
  - `config/pipeline.yml`, merged with the source profile's `pipeline:` block;
  - the source lock (`work/<aoi_id>/resolve/source_lock.json` by default);
  - `styles/schema.json` and the chosen profile.
- **Stage runner writes:**
  - `work/<stage>/<fp16>/`, containing `_stage.json` and `_steps/`;
  - temporarily, `.partial-<fp16>/` and `.lock`.
- **style-calibrate writes:** a profile JSON, an optional scoring report JSON, and an optional contact-sheet JPEG.

### Limitations

- **Luxembourg heights:** they rest on EGM2008 as an approximation of NG95, about 0.20 m above the official separation (ADR 0042).
- **Swiss absolute heights:** PROJ's results differ from swisstopo's REFRAME `lv95towgs84` heights by 0.08–0.22 m at Zurich points. Which one is right was not settled ([ADR 0039](decisions/0039-region-profiles.md)). Within a product this does not matter, because all inputs and the anchor use the same transform.
- **Only some config is fingerprinted:** each stage's own `pipeline.yml` section, plus `gltf` for GLB writers. Other sections are not. The tiles stage fingerprints the lock entries of every credited role, the software version and the git commit, because it copies the lock and attribution into the product and records the version as the manifest's `generator` ([ADR 0051](decisions/0051-tiles-stage-fingerprint.md)).
- **Calibrated profiles are colour distributions only:** they cover one AOI and one survey date, under the survey's lighting, and are not materials. Facades, tree forms and road widths are not observed, and stay those of the base profile.
- **Roofer is a pre-release (1.1.0-beta.2):** the stable 1.1.0 can change some roofs when we move to it.

### Implementation

- `three_dgeo_tiles/crs.py:Region`, `load_region`, `region`, `set_region`: region profiles and the active region (via `$THREEDGEO_REGION`).
- `three_dgeo_tiles/crs.py:vertical_transformer`, `_composed_transformer`: the grid-checked processing CRS → EPSG:4979 transformer, in its `proj` and `compose` forms.
- `three_dgeo_tiles/crs.py:assert_geoid_available`: the geoid guard, checking the separation range at the check point.
- `three_dgeo_tiles/crs.py:Anchor`, `make_anchor`, `enu_rotation`: the shared anchor and the ENU frame.
- `three_dgeo_tiles/crs.py:nztm_to_enu`, `ecef_to_enu`, `enu_to_ecef`, `enu_to_ecef_matrix`, `enu_to_gltf`, `gltf_to_enu`: the coordinate chain and the axis conventions.
- `three_dgeo_tiles/terrain/stage.py:anchor_for`: the anchor from the AOI centroid at H = 0.
- `three_dgeo_tiles/pipeline/build.py:default_pipeline`, `build_context`: the stage list, config merge, region activation, grid and style.
- `three_dgeo_tiles/pipeline/runner.py:fingerprint_inputs`, `fingerprint`: stage fingerprints.
- `three_dgeo_tiles/pipeline/runner.py:run_stage`, `Pipeline`: cached, atomic, locked stage execution.
- `three_dgeo_tiles/pipeline/runner.py:Workspace`: resumable steps and the spawned worker pool (`parallel_steps`, `die_with_parent`).
- `three_dgeo_tiles/pipeline/runner.py:BuildContext.asset_file`: checks cached files against the lock.
- `three_dgeo_tiles/style.py:load_style`, `validate_style`, `Style`: profile validation, hashes, section hashes, and per-feature seeds and generators.
- `three_dgeo_tiles/style.py:pick_colour`, `pick_weighted`, `pick_variant`, `jitter_colour`, `tone_rgba`: deterministic style choices.
- `three_dgeo_tiles/stylecal/__init__.py:collect`, `calibrate`, `fit_palette`, `nearest_delta_e`, `split_of`, `block_keys`, `by_context`, `context_groups`: calibration from the orthophoto.
- `three_dgeo_tiles/stylecal/sheet.py:contact_sheet`: the evidence contact sheet.
- `three_dgeo_tiles/cli.py:style_calibrate`: the `style-calibrate` command.
- `three_dgeo_tiles/logging.py:configure_logging`, `three_dgeo_tiles/secrets.py:redact`, `is_set`: structured logging with redaction, and secret presence checks.

## 13. City model (CityJSON, opt-in)

### Method
The `citymodel` stage (ADR 0053, ADR 0054) writes the buildings, water and terrain the tiles show as CityJSON 2.0, one file per level-1 tile, from the stage outputs rather than from the tiles:
- **roofer buildings:** roofer's own solids (LoD1.2, and LoD2.2 where the buildings stage kept it), with the floor moved to the stage's `base_elev_m` as `snap_ground` does;
- **other buildings:** the LoD1 extrusion as a closed solid;
- **official 3D buildings:** decoded again from the locked source with the buildings stage's reader, as a `MultiSurface` LoD2.2. Triangles less than 2 mm high are dropped. A LoD1.2 block sits beside them, on the footprint cleaned to a 1 cm grid.
- **Water:** a flat `WaterSurface` at the water stage's level plus its offset; invalid polygons (narrow channels) are repaired with `make_valid`.
- **Terrain:** one `TINRelief` per level-3 mesh, before skirts.

Every file is checked with val3dity. Each building gets `lod22_valid` and `lod12_valid`, and the error codes of an invalid solid; nothing is dropped. cjval checks the schema, and citygml-tools converts to and validates CityGML 3.0 when asked.

### Inputs and outputs
- **In:** the buildings, water and terrain stage outputs; the `buildings_3d` lock entries (official buildings).
- **Out:**
  - `citymodel/1/<ix>_<iy>.city.json` (`.city.gml`);
  - `citymodel/3dgeo-tiles.ext.json`;
  - `citymodel_qa.json`.

  `docs/CITYMODEL.md` describes the files.

### Limitations
- The per-tile terrain TINs are not stitched: neighbouring tiles' seam vertices do not match.
- Official buildings are surfaces, not closed solids: triangles from 3D Tiles are not guaranteed to close.
- Up to about 4% of roofer LoD2.2 solids are invalid (Auckland in the spike). They are flagged, not repaired.
- Transport, vegetation, barriers, bridges and textures are phase 2 (ADR 0053).

### Implementation
`three_dgeo_tiles/citymodel/`:
- `stage.py`: the stage, per-tile validation, QA;
- `objects.py`: city objects from the stage outputs;
- `cityjson.py`: vertices, materials, palette, CRS, document;
- `tools.py`: val3dity, cjval, citygml-tools.

Scripts:
- `scripts/install_citymodel_tools.sh` installs the QA tools;
- `scripts/citydb_roundtrip.sh` does the 3DCityDB round trip.

## 14. Context

### Method
The `context` stage labels the kind of place that each part of the AOI is ([ADR 0055](decisions/0055-context-layer.md)). Buildings and vegetation use the labels to choose looks and tree types. It draws nothing itself.

1. **Units.** The AOI is divided twice: into 100 m cells aligned with the tiling grid, and into street blocks. The blocks are what remains when the AOI is cut along the street centrelines, without paths and tracks. Blocks under 500 m² are left out.
2. **Metrics.** Each unit is measured from the footprints, the prepared DEM and DSM, roads, water and mapped land use: for example building coverage, median height, median footprint area and canopy cover. Building heights come from the DEM and DSM, because the buildings aren't built yet at this point ([ADR 0071](decisions/0071-context-before-buildings.md)).
3. **Optional grids.** Where the profile has them, the stage also reads WorldCover land cover (ADR 0057), Local Climate Zones and forest type. The Local Climate Zones serve as a comparison, reported as `lcz_agreement`.
4. **Labels.** Each label has a score from 0 to 1, made from sloping limits, so that a unit near a limit is a mixture and doesn't jump from one label to another. The scores are divided by their sum. If they are all very small, the unit is `unknown`.

The labels are `compact_highrise`, `compact_midrise`, `compact_lowrise`, `open_midrise`, `open_lowrise`, `large_lowrise`, `sparse_built`, `green_open`, `woodland`, `agricultural`, `scrub_bare`, `water` and `paved_open`.

A building or tree takes the label of the block that it stands in, or else of its cell (`context/lookup.py:labels_at`).

### Parameters
`config/pipeline.yml` → `context`:

| Key | Default | Meaning |
|---|---|---|
| `cell_m` | 100.0 | Size of the cells |
| `block_min_area_m2` | 500.0 | Smallest street block |

The limits behind the scores are constants in `context/labels.py`.

### Outputs
All are in the stage's work folder, not in the product: `context_cells` and `context_blocks` (GeoParquet and GeoPackage) with the metrics, the mixture (`p_<label>`), `label`, `label_2` and `confidence`; `context_report.md`; `context_sheet.png` with maps; and `context_qa.json`. `3dgeo-tiles analyze-context` runs the stages up to this one and copies the results out.

### Limitations
- The labels are this project's own. They resemble Local Climate Zones, but they are not the same.
- They are only as good as the footprints and land use of the map data.

## 15. Street furniture

### Method
The `furniture` stage runs only when the style has a `furniture` section ([ADR 0112](decisions/0112-street-furniture-and-kerbs.md)). Of the shipped styles, only `detailed` has one. Each part below is also a separate choice in that section.

| Part | Placed | ADR |
|---|---|---|
| Mapped objects: lamps, poles, benches, bollards, bins, bus stops and more | Where OpenStreetMap has them, through Overture | 0112 |
| `signs`: give-way and stop signs | Beside the road at the mapped point, facing the drivers | 0121 |
| `signals`: traffic signals | One pole for each approach, with the model used in that country | 0122 |
| `gates` | At mapped gates, across the path or road | 0125 |
| `rule_lamps` | **By rule**, along streets with no mapped lamp nearby | 0112 |
| `parked_cars` | **By rule**, in a share of the car-park bays and, as an option, in kerbside strips | 0116, 0134 |
| `wires` | Between mapped poles that are joined by a mapped line | 0123 |

- **Position.** An object mapped on the carriageway is moved to its edge. If that is further than `max_move_m`, it is dropped. Objects stand on the drawn terrain. On a bridge they stand on its deck ([ADR 0112](decisions/0112-street-furniture-and-kerbs.md), amendment of 31 December 2026): an object that belongs to a street (a lamp placed by rule, a sign, a signal, a gate, a car in a kerbside bay) follows that street's own deck, and a mapped object takes the deck's height when the source gives it a level of 1 or more, or a bridge tag, and its point lies over a mapped deck. The deck heights are the transport stage's, and the margin and the blend back to the terrain past the deck's end are those of the barriers (`barriers.bridges`). A mapped object without a level over a high deck stays on the terrain and is listed in `furniture_qa.json` under `on_bridges.left_on_the_ground`.
- **Direction.** The mapped direction, if there is one. Otherwise an object faces the nearest street.
- **Side of the road** comes from the region's `traffic_side`.
- **Out of the way (ADR 0112, amendment of 29 December 2026).** A sign or signal never stands in a carriageway: it moves back along its own road, else outwards, and is left out when no place is clear. A lamp placed by rule keeps to the road side of a footpath. A bus shelter across the edge of a raised footpath moves off it when a clear place is within 3 m. Kerbside cars and parking strips keep `corner_clear_m` (6 m) clear of joining streets and `stop_clear_m` (6 m) of bus stops.
- **Models** are plain shapes with flat colours, made in code (`furniture/models.py`) and stored once in the layer. The tiles place them with `EXT_mesh_gpu_instancing`. Some objects have a national version, chosen by the region's country (ADR 0124).
- **Repeatable.** Each random choice depends only on the object's or the bay's id.

[`styles/README.md`](../styles/README.md) explains every key.

### Outputs
One GLB for each L3 cell, the models in `assets/furniture/<version>/`, rows in the companion table, and `furniture_qa.json`. `reconstruction_method` begins with `mapped` or `rule` for each object.

### Limitations
- Mapped objects are only as complete as OpenStreetMap, which varies widely.
- Objects placed by rule are plausible, not real. No parked car is an observation.
- A bus shelter with no clear place within 3 m still stands across the edge of a raised footpath, and a sign or signal with no clear place is not drawn.
- Wires are drawn only between two poles that are both mapped and placed. Lines on towers are left out.

## 16. Ground cover

### Method
The `groundcover` stage places grass, tussock and similar tufts for close views ([ADR 0135](decisions/0135-grass-tufts-on-open-ground.md)). It runs in two cases: when the style has a `groundcover` section (no shipped style has one), or when `vegetation.species_from_land` is on (see "Plants chosen by the land map" below).

1. **Where.** The style lists plant models for each class of land, and for `water_edge`, a strip beside water. The tufts are placed in the mapped land of those classes, clear of buildings, streets, paths and water.
2. **Placing.** Each plant has its own lattice with the spacing that the style gives, starting at the origin of the map projection. A hash of the lattice cell decides whether a tuft stands there, where in the cell, how it is turned and how big it is. So a tuft's place doesn't depend on the tile or the AOI. `clump` sets the pattern: `single`, `grid`, `drift` or `group`.
3. **Tall plants** such as toetoe and harakeke are kept away from carriageways and junctions.
4. **Limits.** The numbers of tufts and triangles in a tile, and of tufts in the product, are capped. Where there are too many, the tufts are thinned.
5. **Levels.** An L3 tile holds the tall plants and a small share of the others. The rest are in L5 tiles, 64 m wide, which load only near the viewer.

### Parameters
In the style, under `groundcover.tufts`:

| Key | Default | Meaning |
|---|---|---|
| `by_land` | required | For each class of land: `model`, `spacing_m`, `weight` and `clump` |
| `flowering_share` | none | Share of a plant's tufts that are drawn in flower |
| `max_per_tile`, `max_per_site`, `max_triangles_per_tile` | 400, 60,000, 12,000 | Limits |
| `clear_m`, `tall_clear_m`, `junction_clear_m` | 0.4, 1.5, 12 | Clear distances in metres |
| `water_edge_m` | 3 | Width of the strip beside water |
| `far_share` | 0.1 | Share of low tufts in the L3 tile |
| `scale` | 0.8 to 1.2 | Smallest and largest size against the model |

### Plants chosen by the land map

With `vegetation.species_from_land` on, and a style that names no plants of its own (`groundcover.tufts.by_land`), the stage chooses its plants from the land map ([ADR 0151](decisions/0151-plants-from-land-cover.md) section 5). A style that names its plants wins, with the switch on or off.

1. **Which plants.** The plant mix is picked by ecoregion, then country, then biome. A site in one ecoregion picks it once (the ecoregion at the AOI's centre). A site that touches several is planted part by part (`land.site_parts`): each ecoregion with at least 2% of the AOI is a part with its own mixes, and ground in a smaller one, or in none, goes to the largest part. Each land class takes the mix's `low` list, a list of model names with weights; the water edge takes the wetland list. Every list then goes through the plant library's range filter (`vegetation.ranges.filter_entries`, kind `low`, origin unknown): entries whose natural range does not take in the site are dropped, and in-range models of that land's habitat are added. On grassland the additions may be introduced pasture grasses up to 0.6 m; on forest, scrub and wetland they are native. Names that are not tuft models (shrubs) are listed in the QA and not placed. At a site of several parts a zone's key is `<land>@<eco_id>`; feature ids keep the plain land class, and a feature's `mix` names each mix where a tile holds the same plant from two parts.
2. **Where.** The cells of the land map are joined into zones by land class. These rules then apply:
   - Scrub and wetland are planted. Forest is planted as an understorey (ferns and other forest-floor plants, by the mix), and only under or beside trees: where the surface model is at least 3 m above the ground, or within 2 m of such a place. The land map's forest cells are coarse and take in clearings and paddock edges. Where there is no surface model, or it has a hole, the forest plants stay.
   - Grassland is planted where the map says its origin is native. In the grassland biomes (7, 8 and 10) grassland of unknown origin is planted too, as pasture: on 30% of its lattice (`PASTURE_COVER`, an estimate), and it gives way to every other plant at the site's limit, so pasture never thins a forest floor or a wetland (QA `thinned.pasture`). Elsewhere grassland of unknown origin stays plain: with global data alone it is mostly grazed or mown.
   - Bare land is planted only within 500 m of mapped sea, because the mixes' bare plants are dune plants.
   - Mapped lawns and fields (park, grass, garden, pitch, golf course, residential, farmland and similar) are not planted.
   - Built land, cropland, orchard, mangrove, water and unknown cells are not planted.
3. **Water.** The water edge is a 3 m strip beside water and comes before the land classes. Raupō and kuawa grow in shallow water, so they stand only in a 2 m margin of water at least 5 m wide. Nothing is planted beside drains, ditches, swimming pools, reflecting pools, fountains and wastewater ponds, nor along the sea.
4. **How densely.** Each land class has a share of lattice cells that are planted: grassland 0.7, wetland 0.7, scrub 0.6, forest 0.45, bare 0.15. A tall model stands in loose groups 2.5 m apart, any other in drifts 0.8 m apart. Twelve plants have their own spacing (`FORM_OF` in `groundcover/land.py`): pūrei in drifts 1.5 m apart, bracken in drifts 2.0 m apart, crown fern in loose groups 1.0 m apart, and the nine other forest-floor plants, from bilberry and cottongrass in drifts 0.6 m apart to bramble in drifts 2.4 m apart. These values are estimates. A denser share does not make a large forest denser: the site and tile limits are unchanged, and a forest that already reached them keeps about the same number of plants.
5. **Everything else is as for a style:** the clearances, the placing by lattice and hash, the two tile levels and the limits.

The landcover stage's site record, the version of these rules and a digest of the mixes join the stage's fingerprint only when plants are chosen this way. QA gains `from_land`: the mix of each class, models the library does not have, and the area of each zone.

### Outputs
GLBs at L3 and L5, the models used in `assets/groundcover/<version>/`, and `groundcover_qa.json`. The companion table has one row for each combination of tile, land class and model, with its tufts as a multipoint.

### Limitations
Every tuft is placed by rule. None is an observation, and the mapped land class may be coarse or out of date.

## 17. Land cover, for choosing plants

### Method
With `vegetation.species_from_land: true`, tree species follow the land they stand on ([ADR 0151](decisions/0151-plants-from-land-cover.md)). It is off by default, and products are then unchanged.

1. **The land map.** The `landcover` stage makes a 10 m grid over the AOI and halo with four properties for each cell: `land`, `origin`, `leaf_type` and `leaf_habit`. A mapping file for each source turns its class codes into these properties.
2. **Sources,** most preferred first: the Copernicus forest type, which gives the leaf type and habit in forest cells only, then ESA WorldCover, which gives the land. A later source fills only what is still unknown. National sources are planned.
3. **Ecoregions.** The stage cuts the RESOLVE 2017 ecoregions to the same area.
4. **Species.** For a tree without species from a user's file, a named point comes next: a tree matched to a point with a species or genus (OpenStreetMap's `natural=tree` through `osm.trees`, or an inventory file), within max(crown radius, 1.5 m), one to one and nearest first, takes that species, and the record sets the tree's shape. Otherwise the `vegetation` stage takes a species mix for its land: the ecoregion's, then the country's, then the biome's. The draw is seeded and limited to species whose form matches the tree's shape.
5. **Trees that keep today's choice:** street, garden and park trees, and trees on built, bare, orchard or unknown land. So do trees for which no mix has a matching shape.
6. **Adjustments:** a tree in a water cell takes the wetland mix, and one in cropland the grassland mix.
7. **Natural range** ([ADR 0151](decisions/0151-plants-from-land-cover.md), amendment of 1 January 2027). The mix's row is filtered by where each plant grows, from the World Checklist of Vascular Plants (Kew; CC BY 4.0), before the draw:
   - **Kept:** an entry native in a botanical country within 50 km of the AOI; one introduced there, unless the land map says the cell is native; and a species whose genus is native there, standing in for its relative.
   - **Dropped:** every other entry.
   - **Added:** library models native in a botanical country the AOI itself meets, whose climate suits the cell's biome and whose habitats include the cell's land. On grassland and cropland an introduced grass counts too. They share a quarter of the row's weight, or all of it when nothing was kept.
   - **Nothing left:** the row is used as it was.
   A stand-in's `reconstruction_method` says so. Products whose trees were chosen this way credit WCVP.
8. **The generic choice** (a tree with no species) keeps the archetype's models that grow in the region (the species or its genus, native or introduced within 50 km). If there are none, it keeps those whose climate suits the biome. So a Kaiapoi street tree is no longer drawn as a jacaranda. This rule also runs without the land map, wherever library trees are on (`--style detailed`, `--detail`, `--season`). The biome isn't known then, so it uses the region alone.
9. **Gaps:** inside an area of `library/gaps.geojson` where a genus is naturally missing, such as the beech gap of central Westland, a natural-land tree's row loses that genus.

### Parameters

| Key | Default | Meaning |
|---|---|---|
| `vegetation.species_from_land` | `false` | Turns this on |
| `landcover.res_m` | 10 | Cell size of the map in metres |
| `landcover.drafts` | `false` | Also uses mappings and mixes marked `draft` |

### Outputs
- **In the work folder:** `landcover_map.tif` (the four properties, and in bands 5 to 8 which source gave each), `landcover_preview.png`, `landcover_ecoregions.geojson` and `landcover_qa.json`, which lists the sources used, the share of each value and any class codes without a mapping.
- **In `vegetation_qa.json`:** `species_from_land`, with the number of trees from each kind of source (`recorded` among them), the named points read, matched and not resolved to a taxon, the mixes used, and the trees for which a mix had no matching shape. Its `natural_range` part gives the site's botanical countries (`near`, `home`), the trees by route (`in_range`, `introduced`, `stand_in`, `no_range`, `added`, `unfiltered`), the share kept as introduced, the entries dropped and the library species left out for want of a climate.

### Code
`three_dgeo_tiles/landcover/`: `stage.py`, `mapping.py` (mapping files), `landmap.py` (merging sources), `ecoregion.py` and `reader.py`. The mixes are in `three_dgeo_tiles/vegetation/mixes/`, and the natural-range filter, shared with the ground cover stage, in `three_dgeo_tiles/vegetation/ranges.py`. [EXTENDING.md](EXTENDING.md#plants-from-land-cover) explains how to add to them.

### Limitations
- **Origin is unknown** with global sources, which can't tell native forest from plantations. Such land takes the mix for native vegetation.
- **The shipped mixes are estimates,** one for each of the 14 biomes, by realm.
- **Low plants stand for their genus or kind outside New Zealand.** The models carry New Zealand names: `raupo` is drawn for any *Typha* (cattail), `kuawa` for any *Schoenoplectus* (bulrush), `wiwi` for other rushes and sawgrass, and `tussock_silver` for the bunchgrasses of the puna and the African mountains (*Festuca*, *Stipa*, *Calamagrostis*). Both wetland genera grow on every continent.
- **The forest type** has 100 m cells and WorldCover 10 m cells, so a tree near an edge can get the wrong land.
