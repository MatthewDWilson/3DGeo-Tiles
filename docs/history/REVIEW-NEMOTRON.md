# Plan Review: 3DGeo-Tiles Technical Design

> **History.** A review of the first design, from before any code was written.

**Subject:** `3dgeo_tiles_technical_design.md` (1,178 lines, "Draft for technical review", dated 8 December 2026)  
**Reviewer:** Nemotron-2.5-Super-Vi plan review  
**Working directory:** `f:\OneDrive - University of Canterbury\Open3D-geo`  
**Constraint:** The original design document was read only; it was not edited. This review is produced as a separate file.

---

## 1. Document Overview

The document specifies **3DGeo-Tiles**, an open, reproducible pipeline for generating geographically located 3D environments (OGC 3D Tiles 1.1 tilesets with glTF 2.0 / GLB content) from open and licensed geospatial data. It targets a New Zealand proof of concept (Christchurch-area AOI, ~5.3 km²) using LINZ LiDAR via OpenTopography, Overture buildings/transportation, LINZ imagery/elevation STAC/COG assets, and optional OSM snapshots.

Key structural facts:
- **Deployment modes:** Standalone core pipeline (Python package/CLI `3dgeo-tiles`) and optional EDDIE v5 plugin (`eddie-3dgeo-tiles`).
- **Core independence:** Core must remain independent of EDDIE, Flask, Celery, Redis, PyWPS.
- **Target standard:** OGC 3D Tiles 1.1 + glTF 2.0 / GLB, with per-feature metadata via `EXT_mesh_features` + `EXT_structural_metadata` and a companion GeoParquet layer.
- **Staged plan:** Stages 0–5 (source registry → POC pipeline → feature metadata/OSM → larger-area tiling → EDDIE plugin → general service).
- **Non-goals:** No photogrammetric facades, no guaranteed interiors, no real-time reconstruction, no full CityGML compliance, no Cesium ion dependency.
---

## 2. Overall Assessment

### Strengths

| # | Strength | Evidence in document |
|---|----------|----------------------|
| S1 | **End-to-end, stage-gated pipeline** | Covers acquisition → harmonisation → canonical model → reconstruction → tiling → validation → publication with a durable state machine and restartable stages (§5.2, §12). |
| S2 | **Strong provenance and quality track** | Stable `feature_id`s, source provenance, quality metrics, fallback confidence, and a complete companion GeoParquet queryable layer (§8.6, FR-10/FR-16/FR-17, §16.4). |
| S3 | **Sensible, explicit tech choices** | PDAL first for LiDAR, GDAL/Rasterio for rasters, Open3D only as optional benchmarked dependency, EPSG:2193 / NZVD2016 (EPSG:7893) handled explicitly, no Cesium ion dependency (§4.3, §6.1, §11.5). |
| S4 | **Concrete, scoped POC** | Named AOI (`aoi.geojson`), named sources (OpenTopography OT.122022.2193.1, pinned Overture release, LINZ STAC/COG), offline/local-file override support (§7.2, §16.1–16.3). |
| S5 | **Good EDDIE discipline** | Thin v5 entry-point adapter, namespaced tasks, no duplicate Redis/PostGIS/WPS routes, credentials never persisted (§14, §15). |
| S6 | **Honest non-goals** | Explicitly rejects photogrammetric facades, guaranteed interiors, real-time reconstruction, universal provider access, full CityGML compliance (§2.2). |
| S7 | **Security-aware acquisition** | Provider API keys in env vars only, redacted from logs/manifests/URLs, fail-open on missing credentials (§7.2, FR-18). |

### General impression

This is a solid, production-minded design. The largest risk is **not architectural scope but algorithmic scope**: Sections 9–10 plan to build custom building height estimation, roof-plane segmentation, road buffering, terrain meshing, and vegetation clustering from scratch, while the candidate-library table (§11.5) lists no tool that actually performs city-model reconstruction. That is the principal gap, and it is where 3difier becomes relevant (see Section 4).
---

## 3. Gaps Identified

| # | Area | Gap | Why it matters | Doc section |
|---|------|-----|----------------|-------------|
| G1 | **Reconstruction tooling** | No evaluation of existing open-source city-model reconstruction tools (e.g. 3difier, osm2city). The §11.5 candidate table lists PDAL, GDAL, trimesh, CGAL, Blender, glTF Transform, py3dtiles — but nothing that turns 2D footprints + LiDAR into buildings/roads/terrain. | Sections 9.1–9.4 plan custom implementations of height estimation, roof inference, road buffering, and tree clustering. These are non-trivial; adopting or adapting a proven tool could shortcut Stage 1, but the document never makes a "build vs adopt" decision. | §9, §11.5 |
| G2 | **Output pipeline mismatch** | City-model tools (and the doc's own intermediate products) emit CityGML/CityJSON/OBJ, but the target is 3D Tiles 1.1 + glTF. No conversion stage or tool is selected; open question dev issue 5 only asks *which* writer/validator, without answering it. | py3dtiles is explicitly described as "reference/tool, not the complete mesh tiler." Without a chosen glTF / 3D Tiles writer, FR-08/FR-09 cannot be scheduled. | §11.5, Q#5 |
| G3 | **Licence compatibility** | Section 20 discusses licence selection vs EDDIE's AGPL-3.0-or-later, but does not vet candidate dependencies' licences. | If a GPL-3.0 tool (e.g. 3difier) were adopted, the project licence choice would be constrained. Needs to be decided before dependencies are locked. | §20, §21 Q#7 |
| G4 | **Terrain meshing undefined** | Section 9.1 says "TIN vs grid, benchmark both" but names no library (CGAL bindings "where needed" is vague). | Triangulation/meshing of millions of ground points is the first compute-intensive step; tool choice affects runtime, memory, and the developer-workstation NFR. | §9.1 |
| G5 | **Vegetation asset source** | Section 10.5 wants a "licence-cleared library of tree archetypes" but says nothing about where assets come from, their format, or how they reach glTF/instancing. | Individual tree instances are in initial scope (initial scope list). Without an asset pipeline this is a runtime dependency hole. | §10.5 |
| G6 | **API security** | Section 13 lists endpoints but no authentication, authorization, or rate limiting for job submission. Only provider API-key secrecy is covered (FR-18). | An on-demand build API is a compute amplifier; unauthenticated job submission is a DoS and cost risk. | §13 |
| G7 | **Undefined operational knobs** | Processing "halo" width, tile-boundary duplication rules in practice, disk/RAM budget, and vertical-QA tolerances are deferred ("adequate disk space and RAM" is qualitative). | The POC is ~5.3 km² of Christchurch at 11.9 pts/m² LiDAR — easily tens of GB. Without budgets, the "developer workstation practical" NFR is unverifiable. | §7.2.1, §16.3, §3.2 |
| G8 | **Single-region concreteness** | Only the NZ POC profile is concrete. No profile-authoring template or second-region path exists yet (Stage 5 defers this). | "Global by design" is asserted but only evidenced by one region; the style profile scope machinery (§10.3) is untested outside Canterbury. | §10.3, §17 Stage 5 |

Most of these are normal for a "Draft for technical review" — several are explicitly captured as open questions (§22) or deferred to later stages. **G1–G3** are the ones that would most benefit from a decision now, because they affect the Section 9 algorithm plan and the Section 11.5 library table.
---

## 4. 3difier Evaluation

### 4.1 Verified facts (checked against official docs and GitHub)

I verified these from `tudelft3d.github.io/3dfier` (what_does_it_do, supported_file_formats, output_flow) and `github.com/tudelft3d/3dfier` (README, LICENSE):

| Attribute | Verified value |
|-----------|----------------|
| **What it does** | Reconstructs 3D city models from 2D polygons + a classified point cloud. Lifts every polygon to 3D using point heights (configurable percentile per class), triangulates (constrained Delaunay), and "stitches" lifted polygons into a watertight DSM with vertical walls. |
| **Object classes** | Terrain, Forest, Water, Road, Separation, Building, Bridge/Overpass. |
| **Building output** | LOD1 blocks/solids — configurable MultiSurface or Solid. Roof height via percentile of LiDAR returns, not true plane segmentation. |
| **Roads** | Polygon centre-lines draped to terrain as smooth surfaces. |
| **Water** | Forced flat. |
| **Inputs** | Vector polygons via GDAL/OGR (GeoPackage, Shapefile, GML…); point clouds via PDAL (LAS/LAZ; expects ASPRS classes: 2 = ground, 3–5 = vegetation). Minimum viable input: polygons + point cloud. |
| **Outputs** | CityJSON, CityGML (LoD1 solids or MultiSurface), IMGeo (Dutch CityGML ADE), OBJ (MultiSurface only), STL (text), CSV statistics, Shapefile, PostGIS. **No 3D Tiles, no glTF, no glTF conversion.** |
| **License** | **GPL-3.0** (strong copyleft). |
| **Implementation language** | C++ (CMake, yaml-cpp, CGAL-based triangulation). |
| **Distribution** | Source, Docker (Alpine) image, pre-built Windows/macOS binaries. Version 1.5.0. Actively maintained (~1,500 commits, docs regenerated Sep 2026, 649 stars). |
| **Regional default** | Netherlands-centric tutorials/defaults (BGT/IMGeo, AHN LiDAR), but reads generic OGR/GDAL vectors and PDAL point clouds, so CRS-agnostic use is possible. |

### 4.2 Where 3difier fits this design

3difier directly implements the hardest parts of Sections 9.1–9.3 that the document currently plans to build custom:

- **Terrain/ground surface** from classified LiDAR (ground percentile → stitching → watertight DSM) — overlaps Section 9.1.
- **Building LOD1 blocks** from footprints + LiDAR roof heights — overlaps Section 9.2 steps 1–7 (it does height-percentile roof inference rather than true plane segmentation; output matches the doc's "simple extrusion / basic roofs" LOD1 target).
- **Roads** from polygon centre-lines draped to terrain — overlaps Section 9.3.
- **Water polygons** forced flat — overlaps Section 9.5.

Its CityJSON/CityGML output carries `measuredHeight` (roof − floor) and per-object IDs, which maps neatly onto the doc's feature metadata and companion-layer plan (§8.6, §16.4).

### 4.3 Where it does NOT fit / risks

| Concern | Detail |
|---------|--------|
| **No 3D Tiles / glTF output** | Outputs CityJSON / CityGML / OBJ. An added conversion stage (CityGML/OBJ → glTF → 3D Tiles 1.1) would be required, with attribute/geometry fidelity risk. The doc has no selected tool for this step (gap G2). |
| **GPL-3.0 license** | Strong copyleft. If bundled or linked into the core, the whole project would likely need to be GPL/AGPL. Section 20 is still deciding the software licence; adopting 3difier constrains that decision. EDDIE itself is AGPL-3.0-or-later (compatible family), but a permissive-licensed core would be incompatible (gap G3). |
| **C++ / CGAL installation weight** | Docker or conda-based distribution; heavier than the pure-Python core the doc envisions. Conflicts with "fast proof of concept on a developer workstation" if made mandatory. Best kept as an optional subprocess/service behind an interface. |
| **Netherlands defaults** | Tutorials assume BGT/IMGeo/AHN; NZ (EPSG:2193, NZVD2016, Overture/OSM footprints) would need configuration and validation — doable but untested in the doc. |
| **Vegetation mismatch** | 3difier's "Forest" class produces canopy patches, not individual tree instances with procedural assets — the doc wants individual trees where possible (initial scope), so Section 9.4 clustering remains custom regardless. |
| **Roof inference level** | Height-percentile LOD1 blocks, not the roof-plane/ridge segmentation the doc describes for LOD2. Fine for LOD1, not a substitute for the planned LOD2 path. |

### 4.4 Recommendation

**Yes — as an *optional* reconstruction backend, not as a core dependency.**

- **Do not make 3difier a core dependency.** Keep the core Python pipeline with the planned simple flat-roof extrusion as the baseline (already the plan in §9.2).
- **Evaluate 3difier as an optional Stage-1 reconstruction adaptor** for buildings/roads/terrain/water (LoD1), invoked via subprocess/Docker, with its own CityGML/CityJSON → glTF conversion step feeding the existing tiler. Benchmark it against the flat-roof baseline on the Canterbury AOI: geometric accuracy vs OpenTopography LiDAR, runtime, attribute preservation (`measuredHeight`, IDs → feature metadata), and ease of NZ configuration.
- **If adopted, document:** input preparation (Overture/OSM → GeoPackage, OpenTopography LAZ via PDAL), conversion pipeline, GPL-3.0 licence review vs the project licence (Section 20), covered feature classes, and the fallback to custom reconstruction when 3difier is unavailable.
- **Add it to the Section 11.5 candidate-library table**, add a licence-compatibility check to Stage 0 exit criteria, and record the "build vs adopt" decision as an ADR.

---

## 5. Suggested Next Steps (when ready to edit)

1. **Section 9 / 11.5:** Add a "Reconstruction engine selection" decision note: baseline = custom flat-roof extrusion; optional = 3difier (GPL-3.0, CityGML/CityJSON/OBJ output, requires glTF conversion). List inputs it would consume (Overture/OSM footprints, OpenTopography LAZ) and which feature classes it covers.
2. **Section 11.5 candidate table:** Add rows for 3difier (building/road/terrain reconstruction), a CityGML→glTF converter (to be selected), and a 3D Tiles 1.1 glTF writer (still open — Q#5).
3. **Section 20 / Q#7:** Add licence-compatibility review for GPL-3.0 dependencies given EDDIE's AGPL-3.0-or-later and the yet-to-be-chosen project licence.
4. **Stage 0 exit criteria:** Add "resolved which reconstruction engine (custom vs 3difier) and which 3D Tiles writer; licence review recorded."
5. **Gap backlog (lower priority):** API authN/authZ (§13), tile halo width & disk/RAM budgets (§7/§3.2), tree asset library source (§10.5), vertical-QA tolerances (§22 Q#4), second-region profile path (Stage 5).

---

## 6. Verification Sources

| Source | URL | Purpose |
|--------|-----|---------|
| 3difier — What does it do? | https://tudelft3d.github.io/3dfier/what_does_it_do.html | Algorithm, object classes, lifting/stitching, output options |
| 3difier — Supported file formats | https://tudelft3d.github.io/3dfier/supported_file_formats.html | Input (GDAL/OGR, PDAL LAS/LAZ) and output formats (CityJSON, CityGML, OBJ, STL, CSV, Shapefile, PostGIS); confirmed no 3D Tiles/glTF |
| 3difier — Model output flow | https://tudelft3d.github.io/3dfier/output_flow.html | Output format decision flow, attribute handling (`measuredHeight`, `floor: true`) |
| 3difier — GitHub repository | https://github.com/tudelft3d/3dfier | GPL-3.0 license, C++ implementation, v1.5.0, Docker/binaries, README description |

---

**End of review.** No changes were made to `3dgeo_tiles_technical_design.md`. This review file is the sole artifact produced.