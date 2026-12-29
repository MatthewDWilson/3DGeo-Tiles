# 3DGeo-Tiles: Open 3D Geospatial Environment Pipeline

> **History.** The first design, from before any code was written. Where it differs from [IMPLEMENTATION-PLAN.md](IMPLEMENTATION-PLAN.md) or a [decision record](decisions/README.md), those win. For how the software works now, see [ARCHITECTURE.md](ARCHITECTURE.md).
## Technical design document

**Status:** Draft for technical review  
**Date:** 8 December 2026  
**Working name:** `3DGeo-Tiles`  
**Primary output:** OGC 3D Tiles 1.1 tilesets with glTF 2.0 / GLB content  
**Deployment modes:** Standalone core pipeline and optional EDDIE v5 plugin

---

## 1. Executive summary

3DGeo-Tiles will provide an open, reproducible pipeline for generating geographically located 3D environments from open and licensed geospatial data. It is an alternative production path to proprietary photorealistic 3D basemaps, including Google Photorealistic 3D Tiles, for places where users can obtain suitable source data. Its goal is high visual quality and regional plausibility, accepting that procedurally inferred appearance may not exactly match each real building or street. It is not a drop-in replacement and does not promise photogrammetric facade detail or equivalent global coverage. It combines semantic vector data, aerial imagery, LiDAR and elevation data, with procedurally generated geometry and materials for features the inputs do not describe.

The system should work globally through pluggable data providers and quality-aware fallbacks, while initially being developed and evaluated in areas with high-quality source data (for example, parts of New Zealand with suitable LINZ LiDAR and orthophotography).

The pipeline will:
1. Acquire and catalogue source data for a requested area of interest (AOI).
2. Harmonise data into a common coordinate, vertical datum and feature model.
3. Extract and classify terrain, buildings, roads, vegetation, water and other features.
4. Reconstruct 3D geometry and assign materials using procedural rules and reusable assets.
5. Generate spatially organised, multiresolution 3D Tiles.
6. Publish the result through ordinary HTTP object storage or a tile-serving endpoint.
7. Support incremental regeneration, provenance, reproducibility and quality reporting.

The core reconstruction and tiling packages must remain independent of EDDIE. An optional EDDIE v5 plugin will use EDDIE's documented plugin contributions and existing runtime. 3DGeo-Tiles is the project name; [Open3D](https://github.com/isl-org/Open3D) is a separate general-purpose 3D data processing library that may be used as one optional algorithm dependency. The names do not imply affiliation.

### 1.1 Design principles

- **Open standards first:** OGC 3D Tiles 1.1, glTF 2.0, GeoPackage/GeoParquet, COG, LAS/LAZ/COPC, STAC where appropriate.
- **Data-driven, not photogrammetry-dependent:** geometry is inferred from available GIS data; visual appearance can be procedural.
- **Global by design, local in quality:** no single region-specific source or schema is mandatory.
- **Quality-aware reconstruction:** every feature records evidence, confidence and fallback method.
- **Independent components:** acquisition, reconstruction, tiling, orchestration and delivery have separate interfaces.
- **Fast proof of concept:** first prove one small end-to-end AOI before implementing global-scale infrastructure.
- **Progressive improvement:** start with simple geometry, then improve algorithms without changing the output contract.
- **Reproducible and cacheable:** processing recipes and source versions form part of output identity.
- **Client-neutral:** keep client assumptions out of the data model; CesiumJS is the first required viewer, with Giro3D compatibility added after its target profile is verified.
- **No unnecessary EDDIE core changes:** integration should initially be delivered as a separate Python package/module and deployment overlay.

---

## 2. Scope and non-goals

### 2.1 Initial scope

The initial system will generate a 3D environment containing:

- Terrain surface.
- Building footprints, heights and simplified roof geometry.
- Road and path surfaces.
- Individual tree instances where possible, otherwise canopy patches.
- Water surfaces.
- Optional land-cover surfaces and selected infrastructure.
- Feature metadata and source provenance.
- Multiple levels of detail suitable for globe, city, neighbourhood and street viewing.

### 2.2 Explicit non-goals for the first release

- Exact photogrammetric reconstruction of every facade.
- Guaranteed building-interior geometry.
- Real-time reconstruction during camera movement.
- Universal automatic access to every data provider.
- Detailed simulation-ready structural geometry.
- A proprietary global source-data archive.
- Full semantic city-model compliance (e.g. comprehensive CityGML conversion).
- A dependency on Cesium ion for hosting or tiling.

The design should not preclude these capabilities later.

---

## 3. Requirements

### 3.1 Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Accept an AOI as polygon, bounding box or supported tile identifiers | Must |
| FR-02 | Resolve repository source defaults and user overrides for online, STAC/S3, API, and local-file sources; acquire on demand | Must |
| FR-03 | Support Overture buildings/transportation by default and dated OSM snapshots for enrichment/fallback | Must |
| FR-04 | Support LiDAR in LAS/LAZ and preferably COPC | Must |
| FR-05 | Support orthophoto and elevation raster inputs | Must |
| FR-06 | Normalise data into a documented intermediate feature model | Must |
| FR-07 | Generate terrain, buildings, roads and vegetation | Must |
| FR-08 | Generate a valid 3D Tiles 1.1 tileset with GLB content | Must |
| FR-09 | Load generated output in CesiumJS | Must |
| FR-09a | Verify output in Giro3D when its supported 3D Tiles profile is confirmed | Should |
| FR-10 | Record source provenance, licences and processing configuration | Must |
| FR-11 | Support cache lookup and deterministic regeneration | Must |
| FR-12 | Expose job status and output locations through an API | Should |
| FR-13 | Allow feature-class and visual-style configuration | Should |
| FR-14 | Support incremental regeneration of changed feature classes | Should |
| FR-15 | Support multiple data quality tiers and fallback strategies | Should |
| FR-16 | Provide quality metrics and validation reports | Should |
| FR-17 | Preserve a queryable companion 2D feature/metadata layer and stable IDs linking it to 3D Tiles feature metadata | Must |
| FR-18 | Keep API keys in secret configuration; never serialize them into source manifests/logs | Must |
| FR-19 | Accept a versioned, self-describing style profile controlling procedural appearance, with a generic default | Must |
| FR-20 | Keep measured source geometry separate from style-inferred geometry and record style provenance for generated details | Must |

### 3.2 Non-functional requirements

- Linux-first containerised deployment; Windows may be supported through Docker.
- CPU-only processing must be possible; GPU acceleration is optional.
- Worker processes must be restartable and jobs idempotent.
- Large source files and generated content should be stored as files/objects, not database blobs.
- The standalone core does not require PostGIS. EDDIE integration may store compact job/product metadata and spatial references in EDDIE's existing PostGIS service.
- The output should be streamable using HTTP range requests and cache headers.
- Processing should be observable through structured logs, job progress and resource metrics.
- All external source licences and attribution obligations must be retained.
- The first proof of concept should be practical on a developer workstation with adequate disk space and RAM.

---

## 4. Repository and EDDIE integration assessment

### 4.1 Evidence and version baseline

EDDIE was inspected on 8 December 2026 from the public [v5-integration branch](https://github.com/GeospatialResearch/Digital-Twins/tree/v5-integration), commit a684546d12110b4892983875f6dbf770165a580b (commit message references GeospatialResearch/Digital-Twins#513). The repository exposes v5.0.0-rc1 and v4.0.0 tags. Remote heads included master, v5-integration, and issue/work-package branches; no v6 branch was present in the refs checked. This design targets the v5 branch contract, not the earlier README snapshot on master. EDDIE uses setuptools-scm dynamic versioning and declares Python >=3.11; do not hard-code the obsolete 3.0.0 package version.

Code inspected: [README](https://github.com/GeospatialResearch/Digital-Twins/blob/v5-integration/README.md), [plugin discovery](https://github.com/GeospatialResearch/Digital-Twins/blob/v5-integration/src/eddie/discover_plugins.py), [Celery tasks](https://github.com/GeospatialResearch/Digital-Twins/blob/v5-integration/src/eddie/tasks.py), [Flask app](https://github.com/GeospatialResearch/Digital-Twins/blob/v5-integration/src/eddie/app.py), and [Compose deployment](https://github.com/GeospatialResearch/Digital-Twins/blob/v5-integration/docker-compose.yml).

EDDIE v5 discovers pip-installed plugins through the eddie.plugins entry-point group, detects duplicate plugin names, and imports optional contributions. The code contract includes blueprint, tasks, processes, instructions_path, styles_dir, catalog(), on_worker_ready(), and Config. EDDIE core owns one Flask app, one Celery app, and one PyWPS service at /wps. Plugin tasks are imported after the core Celery app is created. Plugins contribute processes to the shared WPS registry; they must not create their own /wps service or route. Process identifiers are namespaced. Do not target the deprecated eddie_ package-prefix discovery fallback.

### 4.2 v5 issues and v6 forward compatibility

EDDIE issues support these findings: GeospatialResearch/Digital-Twins#405 moves NZ providers behind a generic provider registry; GeospatialResearch/Digital-Twins#411 defines entry-point discovery and contributions; GeospatialResearch/Digital-Twins#412 consolidates WPS into one core-owned service; GeospatialResearch/Digital-Twins#414 updates the template; GeospatialResearch/Digital-Twins#415/GeospatialResearch/Digital-Twins#416 cover core/co-hosting tests. See the [issue tracker](https://github.com/GeospatialResearch/Digital-Twins/issues).

Closed [issue GeospatialResearch/Digital-Twins#394, “EDDIE v6”](https://github.com/GeospatialResearch/Digital-Twins/issues/394) has an empty body and is not a technical specification. The concrete v6 item found is open [issue GeospatialResearch/Digital-Twins#498](https://github.com/GeospatialResearch/Digital-Twins/issues/498), which asks that route registration remain extensible for future `/.well-known/eddie-twin.json` and OGC API paths. The post-v5 backlog is [issue GeospatialResearch/Digital-Twins#509](https://github.com/GeospatialResearch/Digital-Twins/issues/509). Per project direction supplied for this design, v6 is not expected to change the v5 plugin/runtime structure. Implement to v5, keep plugin routes composable, and avoid speculative v6 abstractions.

### 4.3 Open3D library assessment

[Open3D](https://github.com/isl-org/Open3D) is a useful optional point-cloud/mesh library: its C++ and Python APIs cover filtering, normals, clustering, registration, mesh operations, surface reconstruction, visualization, and accelerated computation. It is not a geospatial ingestion, CRS/datum, LiDAR catalogue, raster, or 3D Tiles framework. Project identity remains 3DGeo-Tiles; the names do not imply affiliation.

Use PDAL first for LAS/LAZ/COPC I/O, streaming, classification, and large point-cloud filtering. Convert bounded local-coordinate subsets to Open3D only for algorithms that show measurable quality/runtime gains. Use GDAL/Rasterio for rasters and PROJ/GeoPandas/Shapely for geospatial operations. Do not use whole-AOI Poisson reconstruction as the default outdoor surface builder; it can invent closed surfaces from sparse returns. Prefer measured terrain surfaces and feature-aware meshes. Benchmark optional Open3D stages against simpler baselines.

### 4.4 Integration decision

Project name: **3DGeo-Tiles**. Suggested core distribution/package: 3dgeo-tiles / three_dgeo_tiles. Suggested EDDIE distribution: eddie-3dgeo-tiles, with a unique entry point:

~~~toml
[project.entry-points."eddie.plugins"]
three_dgeo_tiles = "eddie_3dgeo_tiles"
~~~

Keep core build services and CLI independent of EDDIE, Flask, Celery, Redis, and PyWPS. Make the EDDIE plugin a thin adapter that uses the existing v5 Celery app, Flask app, WPS registry, configured public URL/prefix, and persistent storage. Do not add duplicate Redis, PostGIS, GeoServer, or TerriaJS services. Keep large sources, intermediates, textures, and tiles in files/object storage; use a database only for compact job/product metadata if needed. Pin the EDDIE tag/commit used by deployment and recheck its source contract during implementation.

---

## 5. High-level architecture

```mermaid
flowchart TB
    CLIENT[Cesium / Giro3D / EDDIE application]
    API[Environment API]
    JOBS[Job and cache manager]
    QUEUE[Celery / Redis]
    WORKERS[Processing workers]
    SOURCES[Source adapters]
    RAW[(Raw source cache)]
    FEATURES[(GeoParquet feature metadata; optional EDDIE PostGIS refs)]
    ARTIFACTS[(Intermediate artefacts)]
    TILES[(3D Tiles object storage)]
    VALIDATE[Validation and QA]

    CLIENT --> API
    API --> JOBS
    JOBS --> FEATURES
    JOBS --> QUEUE
    QUEUE --> WORKERS
    WORKERS --> SOURCES
    SOURCES --> RAW
    WORKERS --> FEATURES
    WORKERS --> ARTIFACTS
    WORKERS --> VALIDATE
    VALIDATE --> TILES
    API --> TILES
    CLIENT --> TILES
```

### 5.1 Logical components

1. **API and job manager:** validates requests, checks cache, creates jobs and exposes status.
2. **Source adapters:** discover and retrieve OSM, LiDAR, imagery and elevation data.
3. **Harmonisation:** reprojects, clips, aligns, normalises and records source provenance.
4. **Feature extraction:** derives canonical features from input data.
5. **Reconstruction:** creates terrain, meshes, instanced assets and materials.
6. **Tiling:** spatially partitions geometry, generates LODs and writes 3D Tiles.
7. **Validation:** checks geometry, references, metadata, coordinate placement and client compatibility.
8. **Publisher:** atomically publishes a completed tileset and updates its manifest.
9. **EDDIE adapter:** connects the above to EDDIE's API, task queue, database and storage.

### 5.2 Processing state machine

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Discovering
    Discovering --> Acquiring
    Acquiring --> Harmonising
    Harmonising --> Extracting
    Extracting --> Reconstructing
    Reconstructing --> Tiling
    Tiling --> Validating
    Validating --> Publishing
    Publishing --> Complete
    Discovering --> Failed
    Acquiring --> Failed
    Harmonising --> Failed
    Extracting --> Failed
    Reconstructing --> Failed
    Tiling --> Failed
    Validating --> Failed
    Failed --> Requested: retry with same recipe
```

Each stage should write a durable stage result and be restartable. A retry should reuse valid intermediate artefacts where their input fingerprints match.

---

## 6. Spatial reference, indexing and tile strategy

### 6.1 Coordinate reference systems

The pipeline must distinguish:
- Source horizontal CRS.
- Source vertical datum and units.
- Processing CRS.
- Output 3D Tiles coordinate system.

Use a local projected CRS for metric operations such as buffering roads, estimating building heights and mesh generation. Use an Earth-centred Earth-fixed (ECEF) output transform for global 3D Tiles placement.

Do not assume that all elevation sources share a vertical datum. Record vertical CRS and geoid conversion explicitly. If vertical reference is unknown, flag it and do not silently claim absolute vertical accuracy.

For a New Zealand proof of concept, select a local projected CRS appropriate to the AOI and document the vertical datum of the chosen LiDAR/DTM products. Transform the finished geometry into the required global 3D Tiles coordinates.

### 6.2 Spatial indexing

Use a stable global tile address for caching and request routing. The initial implementation should use a fixed geographic tiling scheme (for example, a documented Web Mercator/TMS-derived grid or another suitable global quadtree). The 3D Tiles hierarchy may subdivide adaptively within each requested region.

Do not bind the internal feature database to Web Mercator. Store canonical geometries in an appropriate projected or geographic CRS with SRID metadata; use the global tile address only as an indexing and cache mechanism.

### 6.3 Tile size and subdivision

Use configurable tile extents rather than hard-coding a single resolution. Initial experiments should compare approximately 250 m, 500 m and 1 km urban tile footprints, with smaller child tiles in dense areas.

Target bounded content sizes, not fixed feature counts. A reasonable initial target is to keep most GLB contents in the low single-digit megabyte range after compression, but measure actual loading behaviour before adopting a hard limit.

### 6.4 Boundary rules

- Assign every canonical feature a stable global identifier.
- Give each feature one authoritative owner tile.
- Buildings should not be independently reconstructed in adjacent tiles.
- Long roads and linear features should be split at tile boundaries with consistent shared vertices.
- Terrain edges should share samples or use skirts where appropriate.
- Geometry simplification must be boundary-aware.
- Large features may require references or controlled duplication with stable feature IDs and metadata.

---

## 7. Data acquisition and source adapters

### 7.1 Provider abstraction

Define a provider interface that can:
- Test whether a source covers an AOI.
- Return metadata, resolution, acquisition date, CRS, vertical datum and licence.
- Retrieve the source or a clipped subset.
- Return a stable source identifier/version.
- Report attribution and redistribution constraints.

Example conceptual interface:

```python
class DataProvider(Protocol):
    def search(self, aoi, requirements) -> list[SourceAsset]: ...
    def fetch(self, asset, destination) -> LocalAsset: ...
    def describe(self, asset) -> SourceMetadata: ...
```

Provider adapters should be independently configurable. The pipeline must not depend on a single global data catalogue.

### 7.2 Repository source registry and New Zealand POC inputs

Source selection is configuration, not hard-coded adapter logic. Ship curated public defaults and an NZ POC profile in the repository; users can add sources or override defaults without editing code.

Recommended configuration layout:

~~~text
config/sources/
  defaults.yml             # public endpoints, format, license links; no secrets
  profiles/nz-poc.yml       # default source IDs and per-stage preferences
  user.example.yml          # documented override template
  schema.json              # validation schema
config/sources/user.yml     # local override, git-ignored
.env.example                # names of required secret variables only
.env                        # local secrets, git-ignored
~~~

Every source descriptor must declare a stable source ID, provider/adapter, data class, access mode (HTTP/API, STAC/COG, public S3, or local file), endpoint or path template, supported AOI query, format, CRS/vertical reference when known, license/attribution link, refresh/version policy, and optional credential variable name. A profile selects source IDs, priorities, filters, and fallbacks. Paths may be absolute or relative to the config file; local-file inputs and online sources use the same manifest/provenance path. Validate configuration before download. Resolve aliases/latest releases once per job, then record the concrete version in the source lock/manifest so the same job can be replayed.

Never commit API keys or put them in default source URLs. Use environment variables; .env is ignored and .env.example contains placeholders only. For query-key services such as LINZ Basemaps, inject the key only at request time. Redact query strings, headers, and environment values in logs/errors; do not include credentials in manifests, cache keys, provenance URLs, or job responses. If credentials are absent, fail with the required variable name and source ID. Public AWS buckets and local files need no API key.

The initial repository defaults and POC profile are:

| Source ID | Provider and access | Role in this POC | Selection/provenance |
|---|---|---|---|
| opentopography.canterbury_2020_2025 | OpenTopography collection OT.122022.2193.1; point-cloud product/bulk access | Primary classified LiDAR for building and vegetation geometry | [Dataset metadata](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.122022.2193.1): Canterbury, survey 2020–2025, about 11.9 points/m², ground/building/vegetation classes, horizontal EPSG:2193, vertical NZVD2016 (EPSG:7893), metres. License is CC BY 4.0; include the exact Environment Canterbury Regional Council copyright attribution specified by the metadata. Intersect its downloadable tile index with aoi.geojson before transfer and fetch only intersecting tiles. |
| overture.buildings | [Overture monthly release/schema](https://docs.overturemaps.org/schema/reference/buildings/building/), cloud-hosted GeoParquet queried by AOI | Default building footprint/type/name/height attributes | Select buildings/building and, where useful, building_part. Resolve latest release when the job starts, record its exact release, filter to AOI, and preserve Overture IDs and sources[]. Check [per-theme/source licensing](https://docs.overturemaps.org/attribution/); buildings theme is ODbL and includes OpenStreetMap-derived data. |
| overture.transportation | [Overture transportation segment schema](https://docs.overturemaps.org/schema/reference/transportation/segment/), same pinned release | Default road/path geometry, names, classes, width/access attributes where present | Select transportation/segment, preserve names, subtype/class, width rules, connectors, IDs and sources[]. Transportation theme is ODbL. Do not assume every street has a name or width. |
| osm.snapshot | Optional [OpenStreetMap](https://www.openstreetmap.org/copyright) PBF, regional extract, or bounded API snapshot | Enrichment/fallback where original OSM tags or recent local edits are needed | Preserve primitive type/ID/version/timestamp and original tags; record snapshot date, extract/query, ODbL attribution, and all source lineage. Do not scrape public raster tiles. |
| linz.imagery.aws | [LINZ New Zealand Imagery public S3 bucket](https://registry.opendata.aws/nz-imagery/) with STAC and COG assets | Preferred reproducible aerial image input and terrain texture | [Registry](https://registry.opendata.aws/nz-imagery/). Discover survey/item intersecting the AOI and select resolution/capture date by profile. S3 access is anonymous. Inspect each STAC Collection for licensor and attribution; do not assume all imagery licensors are identical. Pin item IDs and checksums. |
| linz.basemaps.aerial | [LINZ Basemaps aerial tile API](https://basemaps.linz.govt.nz/docs/), WebP | Optional quick preview/context and imagery comparison | Use the configured tile template with LINZ_BASEMAPS_API_KEY injected at request time. Keep this service key out of every saved URL. The mosaicked basemap is convenient, but use pinned AWS COGs for reproducible texture baking. |
| linz.elevation.aws | [LINZ New Zealand Elevation public S3 bucket](https://registry.opendata.aws/nz-elevation/) with STAC/COG | Optional 1 m DEM/DSM terrain input, fallback, or QA comparison | [Registry](https://registry.opendata.aws/nz-elevation/). These are derived 1 m elevation rasters; this bucket does not contain point clouds. Discover and pin the correct Canterbury survey and vertical datum. Do not replace the required OpenTopography point-cloud input with these rasters. |

### 7.2.1 AOI and first acquisition

The repository-root [aoi.geojson](../aoi.geojson) is the authoritative POC boundary. It is a CRS84 lon/lat Polygon near Christchurch, with an extent of roughly 2.3 by 2.4 km (about 5.3 km²); preserve the polygon exactly. The OpenTopography collection bounds include this location. Stage 0 must verify intersecting LiDAR tiles from its tile index, Overture feature coverage, LINZ imagery STAC items, and optional elevation tiles. Use the full supplied AOI as the initial product; a processing halo may be added and must be clipped from publication.

The POC includes on-demand source acquisition. A normal POC build resolves the checked-in nz-poc profile, acquires the required sources for aoi.geojson using configured credentials, writes a source lock/manifest, then processes them. A local-file source override must also support reproducing the build without network. Provider acquisition failures are explicit and must never silently substitute a different provider.

OpenTopography's collection metadata reports CC BY 4.0 and the horizontal/vertical CRS above. Retain the stated source acknowledgement and attribution for both copied and derivative data. The AWS LINZ imagery/elevation registries expose public COGs with STAC metadata and no AWS account requirement; each specific survey's STAC licensor and attribution remain authoritative. LINZ Basemaps tile access is a separate keyed service. Store the API key in LINZ_BASEMAPS_API_KEY and inject it only during HTTP requests.

OpenTopography collection/API access may require an OpenTopography key or be rate limited depending on the access path. Configure OPENTOPOGRAPHY_API_KEY as a secret reference if required, throttle/retry according to the provider response, and do not hard-code an unverified limit. Public S3 access and local file sources must work without credentials.

---

### 7.3 Source quality scoring

Each source should be described by:
- Spatial resolution or point density.
- Positional accuracy where known.
- Acquisition date.
- Classification quality.
- Coverage completeness.
- Horizontal CRS and vertical datum.
- Licence and attribution.
- Confidence in the source metadata.

Source selection should be configurable and should produce a quality report, not silently choose the first available dataset.

### 7.4 Acquisition caching

Cache raw source assets by provider, stable source ID/version and retrieval parameters. Keep original files immutable. Derived clipped/reprojected files should be separately cached and linked to their source asset records.

---

## 8. Canonical intermediate data model

The canonical model is a critical boundary between data processing and 3D reconstruction. It allows new sources and algorithms to be added without rewriting the tiler.

### 8.1 Feature record

Every feature should have, at minimum:

```json
{
  "feature_id": "stable-namespace:source-id",
  "feature_type": "building",
  "geometry": "2D or 3D geometry in declared CRS",
  "attributes": {},
  "source_refs": [],
  "derived_from": [],
  "quality": {
    "geometry_confidence": 0.0,
    "height_confidence": 0.0,
    "classification_confidence": 0.0
  },
  "reconstruction": {
    "method": "extrusion",
    "algorithm_version": "0.1.0",
    "parameters": {}
  },
  "licence_refs": [],
  "valid_time": {
    "observed_at": null,
    "generated_at": "ISO-8601 timestamp"
  }
}
```

The example is illustrative. Production storage should use typed columns and geometry fields rather than one unstructured JSON blob for all properties.

### 8.2 Feature classes

Initial canonical classes:
- `terrain_patch`
- `building`
- `road_segment`
- `path_segment`
- `tree`
- `vegetation_patch`
- `water_surface`
- `railway_segment`
- `bridge`
- `retaining_wall`
- `street_asset`
- `landcover_patch`

### 8.3 Building attributes

Include:
- Stable ID and source ID.
- Footprint.
- Ground elevation.
- Estimated eaves/roof elevation and total height.
- Number of levels, if known.
- Roof type, pitch and orientation, if inferred.
- Building use/type.
- Material/colour hints, if available.
- Geometry and height confidence.
- Reconstruction method and fallback reason.

### 8.4 Vegetation attributes

Include:
- Tree/canopy location or polygon.
- Height.
- Crown width/diameter and shape descriptors.
- Trunk position where detectable.
- Species/class if reliably available.
- Density and confidence.
- Chosen procedural asset ID, scale and orientation.

### 8.5 Storage strategy

Use GeoParquet as the canonical portable feature and attribute store for batch processing; use GeoPackage when a single-file GIS handoff is more convenient. The standalone core does not require PostGIS. In EDDIE, PostGIS may hold compact job/product records and spatial indexes, while the canonical dataset and large point clouds, rasters, textures, meshes, and GLBs remain files/objects.

### 8.6 Feature metadata, query, and provenance contract

Every reconstructed feature receives a stable feature_id independent of tile placement and algorithm version. Retain normalized fields needed for rendering/query plus the original source IDs, source release/version, source provider, source record IDs, original tags/properties, license references, and reconstruction provenance in GeoParquet. Keep large or variable source-property maps in the companion metadata layer rather than duplicating them into each GLB.

Where the chosen 3D Tiles writer and viewer support it, embed a compact, documented property set in 3D Tiles 1.1/glTF metadata, associated with per-feature IDs. At minimum include feature_id, feature_type, display name (when present), source feature ID/provider, feature class/type, observed or inferred height and confidence, and product/source version. A viewer's feature-picking API can then return these values when the user clicks a rendered feature. Test the exact writer/viewer support before committing extensions.

Always publish a companion spatial metadata layer for this POC, even when embedded tile metadata works. Provide it as GeoParquet and optionally GeoPackage, in EPSG:2193, with the same feature_id, geometry, queryable normalized fields, original attributes/tags, source_refs, licenses/attribution, and provenance. This is the complete searchable record and supports 2D GIS queries and joins from a picked 3D tile feature. Include a field/metadata dictionary and a manifest link to the companion layer. If embedded metadata is unavailable in a target viewer, feature IDs still resolve through that layer.

---

## 9. Feature extraction and reconstruction algorithms

The first implementation should favour robust, explainable methods over complex machine learning. ML can be added as an optional extractor after the end-to-end pipeline is established.

### 9.1 Terrain

**Inputs:** classified LiDAR ground returns; DTM/DEM fallback; optional hydro-enforcement data.

**Initial method:**
1. Clip ground points to AOI plus a boundary buffer.
2. Filter invalid/noisy points.
3. Rasterise or triangulate ground points.
4. Produce a terrain mesh with controlled sampling.
5. Simplify by LOD while preserving terrain breaks where possible.
6. Apply orthophoto texture or procedural material.
7. Add skirts or shared edge samples to avoid tile cracks.

Use a TIN where preserving irregular terrain detail matters; use a regular grid/mesh for simpler streaming and texture mapping. Benchmark both.

### 9.2 Buildings

**Inputs:** OSM/local building footprints, LiDAR, orthophoto and optional height attributes.

**Initial algorithm:**
1. Validate and repair footprint geometry.
2. Determine local ground elevation from a buffer around the footprint or DTM.
3. Select LiDAR returns within and near the footprint.
4. Estimate roof elevation robustly (e.g. percentile/cluster statistics rather than a single maximum).
5. Estimate building height above local ground.
6. If roof points are sufficient, segment roof planes and infer ridge/edge geometry.
7. Otherwise generate a simple extrusion.
8. If roof type is known from OSM, use it as a procedural constraint.
9. Generate material and optional facade details from a regional style profile.
10. Store height/roof confidence and fallback reason.

**Initial roof types:** flat, gable, hip and generic/unknown. Complex roof reconstruction is a later enhancement.

Do not infer facade windows from aerial imagery. Use procedural facade templates or simple material patterns, and label them as synthetic visual detail rather than observed geometry.

The style profile controls only properties not reliably measured in the source data. Prefer LiDAR-observed roof planes, heights and ridges; use vector tags as constraints where present; use the profile's regional distributions for unresolved roof forms, surface materials, colours and facade patterns. Do not present generated features as observations.

### 9.3 Roads and paths

**Inputs:** OSM centre-lines, road attributes, terrain and optional imagery.

**Initial algorithm:**
1. Clean and classify linework.
2. Infer width from tags, local data or configurable class defaults.
3. Buffer/offset lines to create road surfaces.
4. Resolve intersections and merge compatible segments.
5. Conform surfaces to terrain with controlled vertical offsets.
6. Generate footpaths/kerbs where data and rules support them.
7. Add markings as textures or thin overlay geometry.
8. Handle bridges, tunnels and road layer tags as separate cases.

Use explicit road-surface polygons in the canonical model after width inference. Avoid independently extruding overlapping centre-lines through intersections.

### 9.4 Vegetation

**Inputs:** LiDAR vegetation returns, OSM land use, orthophoto and optional land-cover data.

**Initial algorithm:**
1. Separate ground and non-ground returns using classification or height-above-ground.
2. Identify vegetation clusters/canopy regions.
3. Detect individual crowns where point density and separation allow.
4. Estimate height, crown width and approximate shape.
5. Place procedural tree instances from a small open asset library.
6. Where individual trees cannot be separated, generate canopy patches or simplified canopy meshes.
7. Use land-cover context to add low vegetation/grass materials.

The first version should not attempt species-level identification. A small library of visually distinct tree archetypes with parameterised height, crown shape, rotation and seasonal colour will provide useful variation.

### 9.5 Water and other features

Water polygons should be generated from OSM or authoritative hydrography and assigned an explicit surface elevation or draped rule. Avoid assuming that a water polygon's terrain elevation is a valid water level.

Railways, bridges, retaining walls, poles and street furniture should be implemented as later feature modules. Keep the canonical schema extensible for these classes.

---

## 10. Procedural generation, style profiles and materials

### 10.1 Generation model

Procedural generation is a primary visual-quality mechanism. Treat its output as plausible regional synthesis, not a claim that every inferred detail matches the real building or street. Keep a strict evidence order:

1. Preserve measured geometry and classifications from LiDAR, elevation and authoritative vector data.
2. Use source tags and explicit feature attributes as constraints (for example a known roof type or road class).
3. Apply local morphology and a selected style profile to unresolved choices.
4. Mark all generated or inferred details in feature metadata and the QA report.

Use deterministic rule templates that transform footprints, road surfaces and vegetation clusters into renderable geometry. The style profile supplies parameter ranges, material palettes and weighted alternatives; the rules engine supplies the actual geometry operations. Make variation repeatable from a seed derived from the stable feature ID and profile version so rebuilds do not randomly change a scene. Provide a global seed override for deliberate variations. This borrows the incremental shape-grammar approach used by established procedural city tools without making their proprietary grammar/runtime a project dependency ([rule-based modeling overview](https://doc.arcgis.com/en/cityengine/latest/tutorials/essentials-rule-based-modeling.htm)).

### 10.2 Self-describing style profiles

The CLI accepts `--style styles/default.json`; a profile may be selected explicitly or generated as a region-specific draft. Ship a generic default and a Canterbury profile only after it has been calibrated. A profile's geographic scope describes its evidence and intended starting point; it is advisory, not a geographic lock. Users may apply it elsewhere, combine profiles, or override parameters, with an applicability warning when the target is outside its documented scope.

Profiles are data, not executable code. Use a versioned JSON Schema and stable named rules/material IDs. The profile records its name, author, schema and profile versions, description, scope (country/region/place and optional GeoJSON geometry or administrative IDs), evidence sources, source dates/licences, sample counts, calibration notes, confidence, generator compatibility, and known limits. Store probabilities/parameter ranges rather than a single deterministic regional recipe. The following is schema-shape illustration only; its source URL, zero weights and colour are intentionally invalid placeholders, not recommended Canterbury values:

```json
{
  "schema_version": "1.0",
  "id": "nz-canterbury-example",
  "name": "Canterbury residential — draft",
  "description": "Evidence-backed regional starting point; not a survey of every property.",
  "scope": {
    "country": "NZ",
    "places": ["Canterbury", "Christchurch"],
    "applies_elsewhere": true
  },
  "evidence": [
    {"source": "https://example.org/source-record", "captured": "2026-01", "licence": "CC-BY-4.0", "use": "roof-form calibration", "sample_count": 0}
  ],
  "generation": {
    "building": {
      "roof_form": {"gable": 0.0, "hip": 0.0, "flat": 0.0, "mono_pitch": 0.0},
      "roof_material": {"metal": 0.0, "tile": 0.0, "membrane": 0.0},
      "facade_material": {"weatherboard": 0.0, "brick": 0.0, "render": 0.0},
      "facade_pattern": {"plain": 0.0, "regular_windows": 0.0, "verandah": 0.0},
      "colour_palette": [{"hex": "#000000", "weight": 0.0}],
      "synthetic_detail_level": "low"
    },
    "road": {
      "surface_by_class": {"residential": {"asphalt": 0.0, "sealed_chip": 0.0, "concrete": 0.0, "metal_grating": 0.0, "gravel": 0.0, "dirt": 0.0}}
    }
  },
  "material_catalog": {
    "example_roof_metal": {"surface": "roof", "base_color": "#000000", "metallic": 0.0, "roughness": 0.8}
  }
}
```

The zero weights and example colours above are placeholders to show the structure; a profile validator must reject uncalibrated all-zero distributions for production. A real profile must include normalized weights, valid ranges, a fallback category, and evidence notes. Support context-specific variants by land-use/morphology class, building form or period when those attributes are actually available. Missing context falls back to a documented profile default rather than invented attributes. In v1 this JSON profile plus a versioned registry of deterministic generator rules is the descriptive control language; do not create a second executable style DSL. Add a richer grammar only if real profiles cannot be expressed clearly with these bounded parameters and named rule templates.

### 10.3 Regional calibration and runtime selection

Determine regional character at more than one scale: classify neighbourhood/block context from building coverage, footprint sizes and orientations, height distribution, street/block morphology, land use, and available age/heritage evidence; then select weighted building and street variants inside that context. A typology grid or equivalent spatial index is a suitable intermediate, rather than assigning one style to an entire country. Recent open research demonstrates this analysis-to-typology-to-generation pattern across multiple cities; use it as a design precedent, not a required algorithm ([CityStack paper](https://doi.org/10.5194/isprs-annals-XII-4-W1-2026-277-2026)).

Regional profiles should be calibrated from lawful, documented evidence: open orthophotos for roof footprint/colour cues, LiDAR for shape/height, Overture/OSM tags for recorded use and materials, council character-area/design guides for local architectural vocabulary, housing/building typology studies, and a small labelled image sample where street-facing details are important. Christchurch has mapped character areas with design guides; these can ground a local profile when the AOI overlaps them, but they describe particular areas and should not be generalized to all Canterbury ([Christchurch City Council character areas](https://www.ccc.govt.nz/consents-and-licences/resource-consents/resource-consent-activities/residential-and-housing/character-areas)). A New Zealand housing typology report records period-specific forms and materials, which can seed categories but is not evidence of their current frequency in this AOI ([NZ house typologies report](https://beaconpathway.co.nz/wp-content/uploads/2021/03/Final-Report-EN65709-NZ-House-Typologies-to-Inform-Energy-Retrofits.pdf)).

Treat top-down aerial pixels as weak evidence for facade materials and often ambiguous evidence for roof material. Prefer image-derived colour/texture distributions over asserting a material class unless ground/oblique evidence or source attributes support it. Record survey date because roof colours, vegetation and road surfaces can change.

For the POC, create a small stratified sample of residential/commercial/industrial buildings and road classes across the AOI, inspect the actual LINZ imagery and available LiDAR/vector attributes, label roof form/material and visible facade palette with confidence, and compare generated feature proportions and sample renders against held-out examples. Keep unknown/mixed labels and avoid false precision. Regional defaults stay provisional until this check is complete.

### 10.4 LLM-assisted style authoring

An optional vision/LLM assistant may summarize permitted reference material and produce a *draft JSON profile* or propose edits to one. It must choose only schema-defined categories and bounded values, attach a source record to every regional claim, include uncertainty/sample counts, and fail validation when evidence is absent. It must not emit executable rules, fabricate citations, or directly generate final geometry. A deterministic renderer consumes the reviewed profile. Version the model/provider, prompt/template, input asset identifiers and profile diff; require human review before publishing a reusable regional profile. Keep reference images out of model training or persistent caches unless their licence and service terms explicitly allow that use.

Do not use Google Street View screenshots, downloads, or extracted observations to create style data: Google states that Street View imagery may not be analyzed/extracted or used to create derived content, and Maps content may not be exported or used to build 3D/terrain models ([Google Maps Platform FAQ](https://developers.google.com/maps/faq?hl=en), [Google Geo Guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/)). Consider webcams or CCTV only when the operator explicitly authorizes this specific analysis and retention, privacy obligations are addressed, and the input license permits it. Prefer open LINZ imagery, council-published material, appropriately licensed user-contributed imagery, or direct field photography with consent and a documented release.

### 10.5 Assets and materials

Maintain a small licence-cleared library of tree archetypes, shrubs, roof details, facade modules and street furniture. Prefer original procedural assets; record asset licence and attribution. Generate roof/wall/road palettes from profile material definitions, use shared materials/texture atlases, and bake orthophoto textures only where source terms permit. Avoid assigning material from an uncertain classifier as if it were observed. Use KTX2/Basis Universal and instancing only after client support is tested.

### 10.6 Style provenance and controls

Record `style_profile_id`, profile version/hash, generator version, context class, selected variant/material IDs, deterministic seed, and per-property evidence/confidence in feature metadata. Expose controls for profile, global variation seed, detail level, palette/material overrides, and whether synthetic facade detail is enabled. Style changes must invalidate generated geometry/material caches but not source acquisition or measured canonical geometry. A style profile never changes the source provenance or the source-derived feature identity.

---

## 11. LOD, spatial tiling and 3D Tiles output

### 11.1 Output standard

Target OGC 3D Tiles 1.1:
- `tileset.json` as the entry point.
- glTF 2.0 / GLB as primary mesh content.
- Embed per-feature properties using glTF `EXT_mesh_features` + `EXT_structural_metadata`, with stable feature IDs, where the selected writer/viewer supports them. The [OGC 3D Tiles 1.1 specification](https://docs.ogc.org/cs/22-025r4/22-025r4.html) defines tileset/content metadata and glTF feature metadata. Use the companion GeoParquet layer as the complete queryable property record.
- Implicit tiling where it provides a clear benefit and client support is verified.
- Multiple contents per tile where supported by target clients.

Do not use legacy 3D Tiles 1.0 content formats as the default for new output.

### 11.2 Content separation

Initially separate content by feature class:
- `terrain`
- `buildings`
- `transport`
- `vegetation`
- `water`
- `other`

This supports independent regeneration and optional loading. The tileset may contain multiple contents per tile or separate child tilesets, depending on interoperability testing.

### 11.3 LOD strategy

Conceptual LODs:

| Level | Intended scale | Content |
|---|---|---|
| LOD 0 | Regional/city | Terrain, broad land cover, simplified building masses and road network |
| LOD 1 | Neighbourhood | Individual buildings, basic roofs, roads and tree instances |
| LOD 2 | Street | Improved roof geometry, facade material/detail, kerbs, paths and vegetation |
| LOD 3 | Close inspection | Optional higher-detail roof/facade and selected street assets |

These are project-level levels, not a claim of formal CityGML LOD conformance.

Use geometric error and bounding volumes to drive view-dependent refinement. Measure initial thresholds in the required CesiumJS viewer; test Giro3D once its supported profile is verified.

### 11.4 Mesh processing

The tiler should:
- Transform local geometry to the output coordinate frame.
- Split or assign features to spatial tiles.
- Generate LOD simplifications.
- Preserve feature IDs/metadata where required.
- Deduplicate vertices and materials.
- Quantise attributes where appropriate.
- Generate GLB.
- Apply mesh/texture compression supported by target clients.
- Write tileset hierarchy and bounding volumes.

Investigate meshoptimizer and Draco, but choose a conservative initial profile based on real CesiumJS tests; verify Giro3D separately before claiming compatibility. Investigate KTX2/Basis Universal for textures.

### 11.5 Candidate libraries and tools

| Task | Candidate | Notes |
|---|---|---|
| Point-cloud IO and processing | PDAL | Primary LiDAR pipeline |
| Raster processing | GDAL, Rasterio | COG/GeoTIFF, reprojection and raster operations |
| OSM | PyOsmium/osmium, OSMnx where suitable | PBF and network extraction |
| Vector processing | Shapely, GeoPandas, PostGIS | Geometry cleaning and spatial operations |
| Point-cloud analysis | PDAL first; optional Open3D | Large-file filtering/classification in PDAL; benchmark Open3D on bounded subsets for clustering, normals, or mesh operations |
| Mesh construction | trimesh, NumPy; CGAL bindings where needed | Keep core geometry API independent |
| Procedural assets | Blender (asset authoring) | Do not make Blender mandatory for every batch job |
| glTF optimisation | glTF Transform, meshoptimizer, gltfpack | Validate extension/client support |
| Point-cloud tiling | py3dtiles | Useful reference/tool, not the complete mesh tiler |
| Tileset validation | OGC 3D Tiles validator/tooling | Include in CI and publishing |

Avoid selecting a library solely because it can write some form of 3D Tiles. Confirm support for the specific 3D Tiles 1.1 content and metadata profile required.

---

## 12. On-demand processing, caching and publication

### 12.1 Request model

A request should include:
- AOI geometry or spatial tile IDs.
- Desired quality/resolution tier.
- Feature classes to include.
- Style profile and version.
- Source selection policy.
- Output profile/client compatibility profile.
- Optional maximum processing budget.

### 12.2 Cache identity

Use a deterministic processing fingerprint:

```text
fingerprint = hash(
    AOI_ID,
    source_asset_versions,
    canonical_schema_version,
    reconstruction_algorithm_versions,
    processing_parameters,
    style_profile_version,
    tiling_profile_version
)
```

The cache key should be calculated for each output tile and feature class where possible, so a vegetation change does not force building geometry to be regenerated.

### 12.3 Job lifecycle

- API validates request.
- Job manager resolves AOI to tile addresses.
- Source discovery identifies available data.
- Cache is checked for matching fingerprints.
- Missing/stale products are queued.
- Workers execute idempotent stages.
- QA runs before publication.
- Output is written to a temporary/versioned path.
- A manifest/pointer is atomically updated only after validation.
- API returns tileset URL and provenance/quality summary.

### 12.4 Progressive delivery

A later enhancement can publish coarse terrain/building content first and refine it as higher-detail content is generated. The first implementation should favour a simple, complete tileset per AOI to reduce publication complexity.

### 12.5 Storage layout

Example object/file layout:

```text
data/
  sources/
    provider/source-id/version/
  derived/
    aoi-id/source-fingerprint/
      terrain/
      imagery/
      pointcloud/
  features/
    aoi-id/feature-schema-version/
  products/
    aoi-id/recipe-fingerprint/
      tileset.json
      tiles/
      metadata/
      qa/
  manifests/
    aoi-id/latest.json
```

For object storage, use immutable versioned product prefixes and a small mutable manifest identifying the latest published version.

---

## 13. API design

The API should be small and independent of the implementation framework. The standalone deployment can use FastAPI; the EDDIE adapter should expose equivalent operations through the existing Flask backend conventions.

### 13.1 Suggested endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/environments` | Submit an AOI generation request |
| GET | `/api/v1/jobs/{job_id}` | Get job status and progress |
| POST | `/api/v1/jobs/{job_id}/cancel` | Request cancellation |
| GET | `/api/v1/environments/{environment_id}` | Get environment metadata |
| GET | `/api/v1/environments/{environment_id}/tileset.json` | Redirect/serve tileset entry point |
| GET | `/api/v1/sources?bbox=...` | Discover source coverage |
| GET | `/api/v1/features/{feature_id}` | Resolve a picked 3D feature ID to companion attributes and provenance (optional service; static GeoParquet remains available) |
| GET | `/api/v1/styles` | List style profiles, scope, evidence summary and versions |
| GET | `/api/v1/health` | Health check |

Static GLB/subtree assets should normally be served from object storage or a static HTTP server/CDN rather than through API application workers.

### 13.2 Example request

```json
{
  "aoi": {
    "path": "aoi.geojson"
  },
  "quality_profile": "urban-standard",
  "feature_classes": [
    "terrain",
    "building",
    "road",
    "vegetation",
    "water"
  ],
  "style": "styles/default.json",
  "sources": { "profile": "config/sources/profiles/nz-poc.yml" },
  "output": {
    "format": "3dtiles-1.1",
    "clients": ["cesium"]
  }
}
```

### 13.3 Example response

```json
{
  "job_id": "job-...",
  "status": "queued",
  "environment_id": "env-...",
  "request_fingerprint": "...",
  "status_url": "/api/v1/jobs/job-..."
}
```

On completion, the job response should include:
- Tileset URL.
- Product version/fingerprint.
- Source manifest.
- Feature counts by class.
- Quality/fallback summary.
- Validation report.
- Warnings and licence/attribution references.

---

## 14. Proposed repository structure

Use a small monorepo with independently installable core and EDDIE packages. Source defaults belong in the repository; secrets and local overrides do not.

~~~text
3dgeo-tiles/
├── README.md
├── LICENSE
├── .gitignore                    # excludes .env, config/sources/user.yml, local data
├── .env.example                  # variable names with empty placeholders
├── docs/
│   ├── DESIGN.md
│   ├── DATA_MODEL.md
│   ├── SOURCE_PROVIDERS.md
│   ├── RECONSTRUCTION.md
│   ├── TILING.md
│   ├── EDDIE_INTEGRATION.md
│   └── decisions/
├── config/
│   ├── defaults.yaml              # pipeline defaults, not source endpoints
│   └── sources/
│       ├── defaults.yml
│       ├── profiles/nz-poc.yml
│       ├── user.example.yml
│       └── schema.json
├── aoi.geojson
├── styles/
│   ├── schema.json
│   ├── default.json
│   └── regions/
│       └── nz-canterbury.json     # calibrated profile; omit until evidence is recorded
├── examples/
│   ├── source_manifest.example.json
│   └── sample_tileset/
├── docker/compose.poc.yml
├── packages/
│   ├── core/
│   │   ├── pyproject.toml        # distribution 3dgeo-tiles; CLI 3dgeo-tiles
│   │   ├── src/three_dgeo_tiles/
│   │   └── tests/
│   └── eddie-plugin/
│       ├── pyproject.toml         # distribution eddie-3dgeo-tiles
│       └── src/eddie_3dgeo_tiles/
└── data/                         # runtime only; do not commit licensed source files
~~~

The core pyproject owns the CLI and has no EDDIE dependency. The plugin depends on a compatible core version and EDDIE v5. Default source descriptors contain no credentials. User overrides and .env are ignored by Git; source manifest templates and synthetic fixtures are safe to check in.

---

## 15. EDDIE v5 plugin design

### 15.1 Boundary and package contract

Keep the core pipeline/CLI usable without EDDIE. Create a pip-installable plugin distribution, provisionally eddie-3dgeo-tiles, with a unique name in the eddie.plugins entry-point group. Declare dependency constraints against the v5 API actually used and pin deployment to an exact EDDIE tag/commit. Do not rely on deprecated prefix discovery.

The plugin translates a validated submission into a serialisable build request, registers namespaced Celery tasks against EDDIE's existing app, returns a job ID, and exposes product metadata through supported contributions. Task arguments contain IDs/config references, never GeoDataFrames, point arrays, or mesh payloads.

### 15.2 Choose only needed contributions

- tasks: register build/publish work against the Celery app imported from eddie.tasks.
- blueprint: expose only operations not supplied by WPS, such as product metadata or a tileset landing response; honor configured URL prefixes/public URL.
- processes: optionally add a plugin-prefixed process such as three_dgeo_tiles.build to the shared /wps. Never create another PyWPS Service or /wps route.
- catalog(): optionally publish products to TerriaJS after its 3D Tiles support is verified.
- Config/on_worker_ready(): use only for validated plugin settings or required worker initialization.

Keep routes composable for future OGC API and well-known routes. Do not implement every possible contribution.

### 15.3 Persistence and serving

Use configured EDDIE persistent storage for raw caches, temporary work, intermediates, and final tiles, with retention rules. v5 Compose mounts /stored_data; verify the deployment's path-to-public-URL mapping. Store only compact job/product metadata and references in PostGIS if needed. Never store point clouds, rasters, textures, or GLBs as database blobs.

Build into a versioned staging directory. Validate the tileset and referenced files, then atomically publish the product manifest/current pointer. Failed/cancelled jobs must not replace the last valid product. Serve tileset.json/GLBs through static/object storage or configured ingress with correct MIME types, cache policy, and byte-range support. Celery status is transient; the product manifest is authoritative for completed outputs.

### 15.4 Integration acceptance

- EDDIE v5 works with the plugin absent.
- Installing the plugin adds one unique entry point and co-hosts with a mock plugin without route/task conflicts or /wps conflicts.
- A fixture request queues on the existing worker and returns a job ID.
- Published products survive worker restart; failed builds do not overwrite a valid product.
- URL-prefix/public-URL settings are honored; credentials do not appear in responses or logs.
- Tileset and content URLs load in the target viewer.
- No duplicate Redis or PostGIS is required.

---

## 16. Proof of concept: supplied Canterbury AOI

The proof of concept uses the repository-root aoi.geojson as its exact output boundary. Its coordinates are CRS84 longitude/latitude near Christchurch (approximately 172.6386–172.6665 E, 43.3719–43.3932 S), a roughly 2.3 km by 2.4 km area. Preserve this polygon as supplied. A small internal fixture may be used for fast tests, while acceptance runs use the full AOI.

### 16.1 POC source profile and acquisition

The checked-in config/sources/profiles/nz-poc.yml selects:

1. OpenTopography collection OT.122022.2193.1 point-cloud product as the mandatory LiDAR source. Intersect its downloadable tile index with aoi.geojson and fetch only overlapping tiles. The metadata reports 11.9 points/m², ground, building, low/medium/high vegetation and water classes, EPSG:2193 horizontal, NZVD2016/EPSG:7893 vertical, and CC BY 4.0. Retain its exact source acknowledgement and attribution.
2. Overture buildings/building and transportation/segment from one release pinned at job start. Preserve source IDs, names, classes, building subtype, height/floor fields, road width/access attributes and sources[] where available. Overture's buildings and transportation themes are ODbL; include Overture/OpenStreetMap attribution and the required ODbL notices. Use a dated OSM snapshot only as an explicit enrichment/fallback when original tags or a more suitable local snapshot are needed.
3. LINZ New Zealand Imagery AWS STAC/COG assets intersecting the AOI as the preferred downloadable orthophoto texture. Pin the survey/item and inspect its STAC Collection for the exact licensor and attribution. Use LINZ Basemaps keyed aerial tile API as an optional preview/source override, not the reproducibility default.
4. LINZ New Zealand Elevation AWS STAC/COG DEM/DSM where a suitable survey intersects the AOI. These 1 m products do not contain point clouds; retain the OpenTopography LiDAR. Use the DEM for terrain when compatible, and the DSM for comparison/QA where available. Preserve the vertical datum in either case.

The POC must acquire its selected online sources on demand. Run acquisition before reconstruction; do not require users to download and hand-place datasets manually. Also support offline operation by allowing the same profile entries to be overridden with local file paths. Write the resolved source IDs, Overture release, STAC collection/item IDs, LiDAR tile IDs, retrieval times, CRS/vertical datum, licenses/attributions, checksums, and sanitized request parameters to data/<aoi-id>/source_manifest.json. A repeat run with the lock manifest reuses exactly those versions. If a required service/key/source is unavailable, stop with a provider-specific diagnostic; do not silently substitute a different data family.

### 16.2 Credentials and request configuration

The source registry references environment variable names, never literal credentials. .env.example documents OPENTOPOGRAPHY_API_KEY (only where required by the selected OpenTopography access path) and LINZ_BASEMAPS_API_KEY; the user creates ignored .env locally. Public Overture and AWS S3 access needs no key. Never log or persist the LINZ query parameter after injecting it into a request. Acquisition tests use mock HTTP or cached fixtures and do not require real credentials.

Example profile shape:

~~~yaml
aoi: ../../aoi.geojson
sources:
  lidar: opentopography.canterbury_2020_2025
  buildings: overture.buildings
  transportation: overture.transportation
  imagery: linz.imagery.aws
  elevation: linz.elevation.aws
credentials:
  opentopography: OPENTOPOGRAPHY_API_KEY
  linz_basemaps: LINZ_BASEMAPS_API_KEY
~~~

### 16.3 Processing specification

1. Validate AOI and source manifests, AOI/tile intersections, license/attribution, bounds, checksums, units, CRS, and vertical references before processing.
2. Clip classified LiDAR to the AOI plus a documented processing halo. Use PDAL for LAZ/COPC access; keep declared classes and fail clearly if no usable ground returns are present.
3. Build terrain from the pinned LINZ DEM when its resolution/datum suit the area; compare against an independently interpolated ground-return surface and report residuals. If no compatible DEM is available, generate a DTM from classified ground returns. Use DSM only as a surface/QA comparison, never mistake it for bare-earth terrain.
4. Query Overture for the AOI from the profile's pinned release. Keep Overture source properties and IDs; optionally join an OSM snapshot by explicit source linkage, retaining both IDs and avoiding duplicate geometry.
5. Estimate building base/roof elevations from terrain and LiDAR returns. Prefer observed LiDAR height; fall back to Overture/OSM height and floors, then a configured generic height marked low-confidence. Build simple flat-roof extrusions initially.
6. Buffer/drape named transportation segments using available classes/widths and preserve street names/IDs for picking and spatial queries.
7. Derive canopy patches/clusters from non-ground LiDAR returns; retain cluster confidence and source references.
8. Discover LINZ imagery COGs by AOI from STAC and create a georeferenced terrain texture. Record survey date, licensor, attribution, pixel size, and nodata policy.
9. Transform geometry to Earth-fixed coordinates and emit explicit OGC 3D Tiles 1.1 with GLB. Use stable feature IDs for embedded metadata and companion-layer joins.
10. Apply the selected style profile after source-derived geometry decisions. Tag generated details with profile/rule/material IDs and deterministic seeds; compare stratified style distributions and renders with the calibration sample.

### 16.4 Feature attributes, query, and deliverables

Publish both:

- Queryable 3D feature metadata in 3D Tiles 1.1/glTF metadata where the writer and client support feature IDs. A user can pick a building/road in the viewer and inspect its stable ID, display name, class/type, source, observed/inferred height, and confidence.
- A companion EPSG:2193 GeoParquet layer as the complete 2D spatial metadata record, with optional GeoPackage export. Retain original Overture properties or OSM tags, source identifiers/releases, attribution/license references, and processing provenance. Link it from the product manifest and use feature_id as the join key to tile metadata.

Deliver the resolved source manifest/lock, source configuration, canonical feature layer, terrain and imagery intermediates, 3D Tiles tileset/GLBs, validation and QA report, CesiumJS feature-picking demo, and viewer attribution. Do not commit API keys or source files unless their specific terms permit redistribution.

### 16.5 CLI and acceptance criteria

Provide equivalent commands:

~~~text
3dgeo-tiles acquire --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml
3dgeo-tiles build --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml --style styles/default.json --output build/poc
3dgeo-tiles validate --tileset build/poc/tileset.json --report build/poc/qa-report.json
~~~

Acceptance:

- The exact aoi.geojson boundary is honored; every required online source has recorded coverage over it and is acquired on demand.
- LiDAR uses the named OpenTopography collection; source CRS and NZVD2016 vertical datum are preserved or transformed explicitly.
- Overture feature names/types and source IDs survive canonicalization. A dated OSM fallback/enrichment is reproducible and keeps original tags.
- LINZ imagery is spatially aligned with terrain and attribution is visible. DEM/DSM provenance and their distinct surface meanings are reported.
- A valid self-describing style profile controls generated materials/variants; the profile scope is advisory and can be overridden for another region.
- The generic default renders without regional data. A Canterbury profile is labelled provisional until its evidence sample and held-out visual comparison are recorded; style seeds reproduce the same choices.
- Measured source geometry remains distinguishable from synthetic details; style/profile/generator provenance is queryable for generated features.
- Picking a building/road in CesiumJS exposes embedded metadata when supported; the companion GeoParquet joins by feature_id and retains the full properties/provenance.
- Every 3D Tiles URI resolves, every GLB parses, the chosen 3D Tiles 1.1 validator passes, and feature identities are consistent across tiles and companion data.
- A fixture build and mocked acquisition run without network/API keys. The real POC build can download sources and is repeatable from its source lock.
- Report runtime, peak memory, source/output bytes, tile sizes/counts, feature counts, vertical/horizontal QA, missing attributes, and fallback counts.

---

## 17. Staged implementation plan

### Stage 0 — Confirm AOI and source registry

Use the checked-in aoi.geojson without redrawing it. Add and validate config/sources/defaults.yml, the nz-poc profile, JSON Schema, user override template, .env.example, and Git ignore rules. Query the exact OpenTopography tile index, Overture release/catalog, LINZ imagery STAC, and LINZ elevation STAC for coverage; confirm API-key needs and the actual license/attribution for the selected items. Record source IDs and any AOI coverage gaps. Define the style JSON schema and generic default; list lawful Canterbury evidence sources and design a small stratified calibration sample before assigning regional weights.

**Exit:** a valid profile resolves all required sources and auth references; AOI/query coverage and source rights are evidenced; no secrets are in Git.

### Stage 1 — On-demand NZ POC pipeline

Implement acquisition for the selected OpenTopography LAZ tiles, Overture GeoParquet features, and LINZ imagery COG/STAC; add the optional elevation COG and keyed basemap preview. Support local-path overrides from the same source descriptors. Write a durable source lock/manifest, then process the AOI, build features/tiles, and emit the GeoParquet metadata companion. Apply deterministic template rules and the default style; produce a provisional Canterbury style only after recording its labelled sample and validate it against held-out examples. Keep core independent of EDDIE.

**Exit:** a clean build acquires data from the profile, outputs valid tiles and metadata, and replays from its lock without re-resolving latest sources.

### Stage 2 — Feature metadata and optional OSM source

Complete 3D Tiles feature ID/metadata support and viewer picking; retain full source attributes in the companion layer. Add dated OSM PBF/snapshot provider and source-aware conflict resolution. Improve roof/tree reconstruction based on QA.

**Exit:** viewer picks join to full metadata; OSM/Overture lineage and licensing are preserved.

### Stage 3 — Larger-area tiling

Add measured LOD, boundary-aware simplification, compression, incremental rebuilds, publication and client performance measures. Benchmark optional Open3D steps against PDAL/NumPy.

**Exit:** adjacent tiles render without seams or duplicate identities.

### Stage 4 — EDDIE v5 plugin

Create the entry-point package; register only the necessary tasks and a narrow product/status interface; test with the EDDIE v5 template and mock co-hosted plugin.

**Exit:** a fixture build runs on the existing worker and remains published after restart.

### Stage 5 — General service and more providers

Add generic catalog coverage policies, source defaults for further regions, retention/access controls and object storage as required.

**Exit:** monitored regional builds remain reproducible without EDDIE coupling in core.

---

## 18. Testing and quality assurance

### 18.1 Unit tests

- Source profile/schema validation, local-path resolution, source precedence, and stable profile hashing.
- Style JSON Schema validation: normalized weighted alternatives, valid material/PBR ranges, fallback variants, scope metadata, and resolvable evidence records.
- Style applicability outside the declared region warns without blocking; explicit user overrides win over profile defaults.
- Stable feature/profile seeds reproduce the same choices; changing the profile changes style outputs without changing source-derived feature IDs or measured geometry.
- Style provenance and synthetic-detail flags survive canonicalization, tiling and metadata joins.
- Credential injection and redaction: assert that sentinel API keys never appear in logs, exceptions, cache keys, manifests, or generated URLs.
- AOI parsing, CRS84 validation, tile/source intersection, and exact clipping to the supplied boundary after any processing halo.
- CRS transformations and vertical datum handling.
- Geometry validity and repair.
- Building height estimation.
- Road buffering and intersection handling.
- Tree clustering and parameter estimation.
- Tile addressing and bounding volumes.
- Cache fingerprint stability.
- Provenance and licence propagation.
- Source lock serialization/replay and checksum mismatch handling.

### 18.2 Integration tests

- Small fixed source fixtures.
- Mocked OpenTopography, Overture, and STAC/S3 acquisition, including missing coverage, unavailable credentials, retries, and provider errors.
- Offline build using local-file overrides and no network access.
- End-to-end AOI processing.
- Restart/retry after a failed stage.
- Reuse of unchanged intermediate artefacts.
- Rebuild from a source lock produces identical canonical feature IDs and equivalent geometry/metadata.
- Atomic product publication.
- Static HTTP serving of tileset and GLB content.

### 18.3 3D Tiles tests

- JSON schema/specification validation.
- All referenced content exists.
- Bounding volumes enclose content.
- Coordinate transforms are correct.
- GLB files parse and render.
- Metadata references are valid.
- No unexpected NaN/Inf coordinates.
- No degenerate/invalid mesh faces beyond documented tolerances.
- Tile boundaries checked for cracks/overlaps.

### 18.4 Client tests

Maintain small automated or repeatable smoke scenes in:
- CesiumJS (required).
- Giro3D (after its supported profile is confirmed).

Test loading, camera traversal, feature picking, metadata, texture/compression and instancing. Record the exact client/library versions used for acceptance.

### 18.5 Quality reporting

For each generated environment report:
- Source coverage and resolution.
- Feature counts.
- Percentage of buildings with observed versus inferred height.
- Percentage of roofs reconstructed from LiDAR versus procedural fallback.
- Vegetation representation method distribution.
- Missing source classes.
- Geometry validation results.
- Output size and processing time.
- Known limitations.

---

## 19. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Inconsistent source coverage | Variable output quality | Provider abstraction, quality profiles and explicit fallbacks |
| Vertical datum mismatch | Whole scene vertically displaced | Record/transform vertical CRS and validate control points |
| OSM geometry incomplete | Missing or incorrect features | Compare with imagery/point cloud; optional local footprints |
| Sparse LiDAR | Poor roofs/trees | Procedural fallback and confidence flags |
| Tree segmentation unreliable | Visually poor vegetation | Canopy patch fallback |
| Tile-boundary artefacts | Visible cracks/duplicates | Global feature IDs, ownership and boundary-aware tiling |
| Large processing memory demand | Worker failure | AOI chunking, streaming point-cloud IO and separate worker queues |
| GLB/client extension differences | Rendering failures | Conservative profile and dual-client tests |
| Source licence restrictions | Redistribution risk | Licence registry and per-product attribution manifest |
| EDDIE integration drift | Adapter breakage | Keep adapter thin; integration tests against supported EDDIE versions |
| Dependency complexity | Difficult deployment | Optional extras, pinned environments and container builds |

---

## 20. Licensing and provenance

The software licence should be selected in line with the intended relationship to EDDIE and UC software policy. EDDIE's inspected repository is published under AGPL-3.0-or-later; verify the chosen v5 revision and institutional policy before selecting the new project's licence. The new project should not assume that every input dataset can be redistributed under the same licence.

Keep separate:
- Software licence.
- Procedural asset licence.
- Source-data licence.
- Generated-product redistribution conditions.

Each output product should include a machine-readable provenance/attribution manifest with source identifiers, licence references, attribution text, acquisition dates, transformations and algorithm versions.

Do not treat a generated mesh as automatically free of source-data obligations. The legal status of transformed/derived datasets must be assessed per source licence and intended distribution.

---

## 21. Initial architecture decisions

| Decision | Choice | Rationale |
|---|---|---|
| Project name | 3DGeo-Tiles | User-selected name aligned with sibling project 3DGeo |
| Core | Standalone Python package/CLI, distribution 3dgeo-tiles | Reproducible builds and optional integrations |
| EDDIE baseline | v5 plugin contract on pinned tag/commit | Entry points/contributions; no v3 assumptions |
| Source configuration | Checked-in public defaults + NZ POC profile + user override | Users can specify online, API, STAC/S3, and local-file sources without editing code |
| Credentials | Secret environment variables referenced by source IDs | Keys never enter Git, manifests, logs, or public URLs |
| POC AOI | Exact root aoi.geojson polygon | Start from the supplied Christchurch boundary |
| LiDAR | [OpenTopography collection OT.122022.2193.1](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.122022.2193.1) | Classified Canterbury point cloud, EPSG:2193 / NZVD2016 metadata |
| Vector | Overture pinned release by default; OSM snapshot optional | Preserve feature names/classes and source lineage; retain full source properties |
| Imagery | LINZ AWS STAC/COG by default; keyed basemap API as preview/override | Reproducible orthophoto tiles plus convenient authenticated preview |
| Elevation | LINZ NZ Elevation STAC/COG optional DEM/DSM | 1 m elevation rasters; distinct from point-cloud source |
| Feature metadata | Stable feature IDs, embedded 3D Tiles metadata + GeoParquet companion | Viewer picking plus complete 2D GIS query/provenance |
| Procedural control | Versioned JSON style profile + deterministic named rule templates | Regional distributions steer synthetic detail; measured geometry remains authoritative |
| Style authoring | Human-reviewed, optional LLM-generated JSON draft | Evidence linked and validated; generated meshes remain deterministic and auditable |
| Horizontal CRS | EPSG:2193 for NZ metric operations | Matches specified LiDAR horizontal CRS |
| Vertical CRS | EPSG:7893/NZVD2016 for specified LiDAR; verify each other source | Explicit vertical transformations |
| Point cloud | PDAL first; benchmark optional Open3D | Large-file geospatial ingest versus bounded geometry algorithms |
| Output | OGC 3D Tiles 1.1 + GLB; explicit hierarchy first | Streamable open standard |

---

## 22. Open questions for technical review

Resolve these in Stage 0/1 and record the answers in the source lock and ADRs:

1. Which intersecting OpenTopography LAZ tiles and LINZ STAC items exactly cover aoi.geojson, and what are their asset-level checksums and terms?
2. Which Overture release is pinned for the first build, and does its coverage/attribute completeness suffice? If OSM enrichment is needed, record the specific snapshot and conflict rules.
3. What imagery survey/resolution and elevation DEM/DSM item should the NZ profile select when several overlap?
4. What horizontal/vertical QA tolerances follow from these exact source metadata?
5. Which 3D Tiles writer, validator, and CesiumJS version support the selected feature metadata extensions?
6. Which OpenTopography API/download path is used, and does it require OPENTOPOGRAPHY_API_KEY for this collection?
7. Which software licence and product redistribution rules apply? Preserve source-specific obligations separately.
8. What minimum sample size and review protocol are sufficient to publish a regional style as calibrated rather than provisional, especially for facade materials that top-down LINZ imagery cannot show?
9. Which vision/LLM provider, if any, has terms suitable for processing the chosen reference images without retaining or reusing them beyond the authorized profile-authoring task?

---

## 23. Immediate next actions

1. Implement the repository source registry, JSON Schema, nz-poc profile, ignored user override, and secret-safe .env pattern.
2. Resolve the supplied aoi.geojson against OpenTopography tile index, Overture release, LINZ imagery STAC, and LINZ elevation STAC.
3. Add styles/schema.json and styles/default.json; design the Canterbury evidence sample and record imagery/legal provenance before estimating regional distributions.
4. Implement on-demand acquisition and source locking for the POC; support local-file overrides through the same descriptors.
5. Build the feature pipeline with deterministic style rules, embedded queryable tile metadata, and the companion GeoParquet layer.
6. Validate regional profile distributions against held-out evidence, then validate tile picking, metadata joins, provenance/attribution, and reproducible replay from both source and style locks.

Success is a repeatable build from the user's AOI and selected online or offline sources, producing streamable 3D Tiles and a complete, queryable metadata product with source attribution.

