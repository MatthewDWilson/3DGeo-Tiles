# 3DGeo-Tiles

An open, reproducible pipeline that generates geolocated 3D environments as **OGC 3D Tiles 1.1** (glTF 2.0 / GLB with per-feature metadata). It builds them from open geospatial data: LiDAR, aerial imagery, elevation models and vector footprints and roads. It is intended for digital-twin work, including an optional plugin for EDDIE v5.

**Status:** pre-implementation. The repository holds the roadmap and planning material. Implementation follows `docs/IMPLEMENTATION-PLAN.md`, milestone by milestone, and progress is tracked in `docs/STATUS.md`.

## Proof of concept
- **Area:** Kaiapoi, Waimakariri District, New Zealand (`aoi.geojson`, about 5.3 km²).
- **Sources:**
  - OpenTopography / LINZ Canterbury 2020–2025 LiDAR
  - LINZ 1 m DEM/DSM and Waimakariri 2025 aerial imagery (AWS open data)
  - Overture Maps buildings, transportation and water
- **Output layers:**
  - Orthophoto-textured terrain
  - LOD2 buildings (via 3DBAG roofer)
  - Roads and paths
  - Water
  - Trees
  - A companion GeoParquet feature layer
  - A CesiumJS viewer with feature picking

## Repository layout (target)
See `docs/IMPLEMENTATION-PLAN.md` §9.

| Path | Purpose |
|---|---|
| `docs/IMPLEMENTATION-PLAN.md` | Roadmap and technical contract |
| `docs/STATUS.md` | Live progress log |
| `docs/DESIGN-ORIGINAL.md` | Original technical design (background) |
| `docs/REVIEW-NEMOTRON.md` | Earlier review of the design |
| `reference/spikes/` | Research spike scripts (not production code) |
| `aoi.geojson` | Authoritative POC boundary; do not modify |

## Licence
Software: **AGPL-3.0-or-later** (see `LICENSE`). Source data and generated products carry their own licences and attribution requirements, which every build records in `ATTRIBUTION.md`:
- CC BY 4.0: OpenTopography/LINZ and Environment Canterbury
- CC BY 4.0: LINZ imagery and elevation
- ODbL-1.0: Overture and OpenStreetMap contributors
