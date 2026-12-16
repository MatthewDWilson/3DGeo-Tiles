# ADR 0053: CityJSON and CityGML export (spike, issue 12)

- **Status:** proposed: a design note for review (issue 12). Nothing here changes the default products or the output contract (plan §5.4–5.6). Every decision below waits for the human.

## Context
Issue 12 asks how to add a CityGML/CityJSON product ahead of M12:
- buildings, terrain and water first;
- the same feature IDs as the tiles;
- exported before tiling, from polygons rather than triangles.

The spike tried it on Kaiapoi, then on Christchurch and Auckland for scale, with the reference tools:
- **cjval:** CityJSON schema validation;
- **val3dity:** geometric validation (ISO 19107);
- **3DCityDB v5:** database import and export;
- **citygml-tools:** conversion to CityGML 3.0 XML and its schema validation;
- **ninja:** a web viewer, used for the screenshots.

## Trial

### What was exported
`scripts/spike_cityjson.py` is a stand-alone script, not part of the pipeline. It reads the stage outputs named in a product's manifest, before tiling.

| Layer | CityJSON | Source |
|---|---|---|
| Buildings, roofer | `Building` with `Solid` LoD 1.2 and 2.2, semantic surfaces `GroundSurface`, `WallSurface`, `RoofSurface` | roofer's own CityJSONSeq (`_batches/*/roofer/out/*.city.jsonl`). The floor is moved to the stage's `base_elev_m` as the stage's `snap_ground` does. The LoD2.2 solid is left out where the stage rejected it. |
| Buildings, our LoD1 | `Building` with a closed `Solid` LoD 1 (ground, roof, one wall per edge) | the footprint from the companion, from `base_elev_m` to `roof_elev_max_m` |
| Water | `WaterBody` with a flat `MultiSurface` LoD 1, semantic `WaterSurface` | the companion polygons at `water_level_m` + the surface offset |
| Terrain | one `TINRelief` per level-3 tile, `terrain:<tile id>` (the tiles' terrain feature IDs) | the terrain stage's level-3 meshes (`_mesh/3/*.npz`), without skirts |

Details:
- **Attributes:** come from the companions (`feature_id`, `height_m`, `height_source`, `lod`, `reconstruction_method`, `source_*`, elevations, `licence_refs`, `synthetic_appearance`, `procedural`).
- **Root properties:**
  - `+sources`: the product's attribution (source, licence, credit);
  - `+verticalReferenceSystem`: needed where EPSG has no compound CRS (see mapping problem 1).
  - Both are declared in a small CityJSON Extension, `docs/schemas/cityjson/3dgeo-tiles/1.0/3dgeo-tiles.ext.json`.
- **Vertices:** integers at 1 mm (`transform`), de-duplicated, unused ones removed.

### Tools (spike only: none is a project dependency)
| Tool | Version | Licence | How it ran |
|---|---|---|---|
| cjval | 0.10.0 | MIT | `cargo install --locked --features build-binary`, in a separate pixi environment |
| val3dity | 2.7.0 (`fbe9e4d`) | GPL-3.0 | built from the tag with CGAL 5.6.1, Eigen 3.4, GCC 13 (conda-forge). GCC 14 fails on CGAL 5.6 headers, and CGAL 5.6 cannot read Eigen 5's version. |
| cjio | 0.10.1 | MIT | pip; subsets for the screenshots |
| 3DCityDB | 5.1.4, PostgreSQL 17, PostGIS 3.4 | Apache-2.0 | docker `3dcitydb/3dcitydb-pg:17-3.4-5.1.4@sha256:fca2d00f…`, `SRID=2193`, `HEIGHT_EPSG=7839` |
| citydb-tool | 1.4.1 | Apache-2.0 | docker `3dcitydb/citydb-tool:1.4.1@sha256:93e05623…` |
| citygml-tools | 2.5.0 | Apache-2.0 | docker `citygml4j/citygml-tools:2.5.0@sha256:04072c59…` |
| ninja | v0.9.4 (`fd6a49e`) | Apache-2.0 | built locally with the pinned Node and served locally; screenshots with Playwright |

### Results: Kaiapoi (product `b8bca13b1aa5af0c`)
Content:
- 4,642 buildings:
  - 4,403 roofer LoD2.2 (with their LoD1.2);
  - 1 roofer LoD1.2;
  - 238 LoD1 extrusions.
- 24 water bodies.
- 100 terrain TINs: 436,012 triangles.
- 4,766 city objects in all; 443,679 vertices.

| Step | Result | Time |
|---|---|---|
| Export, CityJSON 2.0 | 34.0 MB (6.7 MB gzip). By layer: buildings 17.5 MB, terrain 15.7 MB, water 0.04 MB. The tiles' layers are 21.0 MB, 38.5 MB and 1.1 MB. | 11 s |
| cjval | valid, no warnings (with the extension file) | 2.4 s |
| val3dity (defaults: snap 1 mm, planarity 1 cm) | 4,683 of 4,766 valid (98.3%). All 83 invalid are roofer LoD2.2 buildings; see "Geometric validity". Every LoD1 extrusion, water body and terrain TIN is valid. | 7 s |
| 3DCityDB import | all 4,766 objects; 0 errors | 8 s |
| 3DCityDB export, CityJSON | all 4,766 objects; losses: see mapping problems 4–6 | 5 s |
| CityGML 3.0 XML (citygml-tools `from-cityjson`) | 341 MB (19.4 MB gzip), 10× the CityJSON | 7 s |
| CityGML 3.0 schema validation (citygml-tools `validate`) | valid | 6 s |

Screenshots (ninja, from the exported CityJSON). For viewing only, the LoD1.2 solid was left out where a building also has LoD2.2, because ninja's "All" draws both on top of each other.

| | |
|---|---|
| ![whole AOI](../evidence/issue-12/ninja-kaiapoi-full.png) | ![LoD2.2 close-up](../evidence/issue-12/ninja-centre-lod22.png) |
| ![building attributes](../evidence/issue-12/ninja-building-attributes.png) | ![terrain tile](../evidence/issue-12/ninja-terrain-tile.png) |

### Results: scale
The same trial on the two largest NZ products:

| | Kaiapoi | Christchurch `3b94836da7a1a855` | Auckland `75ca34d073dd1a27` |
|---|---|---|---|
| Buildings (roofer LoD2.2 / LoD1.2 / LoD1) | 4,642 (4,403 / 1 / 238) | 22,209 (21,040 / 43 / 1,126) | 52,485 (48,897 / 656 / 2,932) |
| Water bodies | 24 | 280 | 1,915 |
| Terrain TINs (triangles) | 100 (0.44 M) | 340 (1.04 M) | 768 (8.13 M) |
| CityJSON | 34 MB | 138 MB | 593 MB (115 MB gzip; terrain 323 MB) |
| Tiles' buildings + terrain + water layers | 61 MB | 256 MB | 656 MB |
| CityGML 3.0 XML | 341 MB | 1.25 GB | 5.50 GB |
| cjval | valid | valid | valid |
| val3dity invalid | 83 (1.7%) | 648 (2.8%) | 2,080 (3.8%) |
| … roofer LoD2.2 buildings invalid | 83 of 4,403 (1.9%) | 641 of 21,040 (3.0%) | 2,064 of 48,897 (4.2%) |
| … roofer LoD1.2 buildings invalid | 0 of 1 | 2 of 43 | 15 of 656 |
| … water invalid | 0 | 5 (3 m channels) | 1 (3 m channel) |
| … LoD1 extrusions, terrain invalid | 0 | 0 | 0 |
| CityGML schema | valid | valid | valid |
| 3DCityDB import | all objects | all objects | all objects; database 2.3 GB |
| Time: export / cjval / val3dity | 11 / 2 / 7 s | 47 / 10 / 28 s | 159 / 42 / 151 s |
| Time: XML / XML validation | 7 / 6 s | 17 / 18 s | 65 / 71 s |
| Time: 3DCityDB import / export | 8 / 5 s | 26 / 10 s | 74 / 32 s |
| Peak memory of any step | 0.8 GB | 2.6 GB | 10.9 GB |

What scale shows:
- **Size:** the CityJSON is about the size of the tiles' three layers. Auckland's XML (5.5 GB in one file) is too large for most tools to open, and the export held the whole model in memory (10.9 GB peak).
- **Water:** narrow channels (water lines buffered to a few metres, ADR 0023) give 6 invalid polygons. Phase 1 must repair them (`make_valid`) before writing.
- **Buildings:** roofer's invalid LoD2.2 share grows with the site, from 1.9% to 4.2%.

### Geometric validity (val3dity)
On Kaiapoi, 83 of 4,404 roofer buildings (1.9%) are invalid. The errors come from roofer, not from the export:
- **roofer as written:** exported without moving the floor, 80 of the same buildings are invalid.
- **Moving the floor to our base** adds 3: two self-intersecting rings and one non-planar face.
- **Which solid:** 79 of the 83 fail only in their LoD2.2 solid; their LoD1.2 solid is valid.
- **Errors (primitives):**

  | Code | Error | Primitives |
  |---|---|---|
  | 203 | non-planar polygon | 40 |
  | 102 | consecutive points the same | 15 |
  | 302 | shell not closed | 12 |
  | 303 | non-manifold | 11 |
  | 104 | ring self-intersection | 6 |
  | 204 | non-planar (normals) | 6 |
  | 307 | wrong orientation | 1 |

- **Sliver walls:** moving the floor also collapses 30 sliver walls (between floor vertices less than 1 cm apart in height) to zero area. The export drops those surfaces. Dropping the whole solid would have lost 30 LoD2.2 buildings.

### Mapping problems found
1. **Compound CRS:**
   - CityJSON 2.0's schema takes one `https://www.opengis.net/def/crs/…` URL. The OGC `crs-compound?1=…&2=…` form fails cjval.
   - EPSG has a compound code for Luxembourg (9897, LUREF + NG95). It has none for NZTM + NZVD2016 or for LV95 + LN02.
   - The export therefore uses the compound code where one exists. Otherwise it uses the horizontal CRS plus a `+verticalReferenceSystem` property, declared in the extension.
   - CityGML XML takes the compound URN (`urn:ogc:def:crs,crs:EPSG::2193,crs:EPSG::7839`) without trouble.
2. **Extension:** `+` root properties need a CityJSON Extension schema. cjval reads it from a local file (`-e`), but other readers fetch its `url`, so a release needs the schema at a stable public URL.
3. **`gml:id` must be an XML NCName.** Feature IDs contain `:`, `/` and `#` (`bldg:overture:<uuid>`, `terrain:nztm-q/3/…`, `tree:…#…`). The first conversion failed schema validation for every object (4,668 errors), and so did the dataset identifier (`<aoi>/<product>`).
   - Fix: `gml:id` uses a reversible escape (`_xHHHH_`, the XML name-escaping convention), for example `bldg_x003A_overture_x003A_<uuid>`.
   - The exact feature ID stays in a `feature_id` attribute on every object; that attribute is authoritative.
   - CityJSON keys keep the exact feature IDs.
4. **LoD refinement is lost in CityGML 3.0 and 3DCityDB:** LoD1.2 becomes `lod1Solid` and LoD2.2 becomes `lod2Solid`. The `lod` attribute keeps the refinement.
5. **Types:** booleans become strings (`"false"`) in CityGML generic attributes and in the 3DCityDB round trip. Arrays (`licence_refs`) become a `GenericAttributeSet`, and come back from 3DCityDB as arrays.
6. **3DCityDB round trip (CityJSON export):**
   - The terrain lost its IDs and attributes. The import keeps them on `dem:ReliefFeature` (checked in the database), but CityJSON has no ReliefFeature, so the export writes only the TIN components, with generated IDs.
   - The vertical CRS and `+sources` are dropped.
   - `creationDate` is added.
   - The output is CityJSONSeq.
   - Buildings and water keep their keys and attributes.
7. **Attribution is not carried into CityGML XML** (`+sources` has no XML equivalent). A product must ship `ATTRIBUTION.md` and `attribution.json` beside the files, as the tiles product does.
8. **Terrain must be one TIN per tile, or stitched.**
   - As one TIN, Kaiapoi's terrain fails val3dity with 478 non-manifold vertices. Neighbouring tiles are meshed on their own and their seam vertices do not match (4,510 edges are used only once); in the tiles, skirts hide this.
   - As 100 TINs, all are valid, and val3dity takes 7 s instead of 113 s.
   - The per-tile TINs still do not form one watertight surface.
9. **Size:** CityGML XML is 9–10× the CityJSON (3× gzipped). Auckland is 593 MB of CityJSON and 5.5 GB of XML as single files.
10. **Water channels:** water lines buffered into narrow channels can give invalid polygons (6 at Christchurch and Auckland).

## Decisions (recommendations; for the human to decide)
1. **Main format: CityJSON 2.0, with CityGML 3.0 XML by conversion (recommended), rather than a native XML writer.**
   - The conversion is quick (7 s for Kaiapoi), schema-valid, and loses nothing we export except the root `+sources` (mapping problem 7).
   - citygml-tools is the citygml4j project's converter (Apache-2.0, Java). It would be pinned like roofer: a release zip with a checksum, plus OpenJDK from conda-forge (the Java version it needs is **[verify]**).
   - CityJSON is a tenth of the size, and cjio, ninja and 3DCityDB read it directly (tested here).
   - A native XML writer would be weeks of work for the same output.
2. **Procedural content: included and flagged (recommended), with an option to leave it out.**
   - Every object carries `height_source`, `synthetic_appearance` and a boolean `procedural`; footprints the stage marks `not_observed` would be flagged the same way.
   - None of the six sites has procedural buildings with the default settings (`buildings.unobserved` `procedural` mode is off). Luxembourg has 56 `not_observed` footprints.
   - Leaving them out by default would make the city model disagree with the tiles, which include them.
3. **Official 3D buildings (Luxembourg, Zurich): pass through as the tiles show them (recommended), as `MultiSurface` rather than `Solid`.**
   - Use the same IDs (`bldg:act:…`, `bldg:swisstopo:…`), `height_source` `official`, and semantics classified by normal, as in the tiles (METHODS §5.6).
   - Today the buildings stage keeps them only as tiled GLBs, so phase 1 must also keep the decoded triangles before tiling (a stage-internal change; no contract change).
   - Triangles from 3D Tiles are not guaranteed to be closed solids, so they go in as surfaces.
   - Alternatives:
     - (b) point users to the publisher's own CityGML. Whether ACT and swisstopo publish LoD2 CityGML for these areas, and under which licence, is **[verify]**.
     - (c) our roofer version for their footprints: possible, since the `-roofer` profiles already build it, but it is not what the tiles show.
4. **Terrain: a full TIN, one `TINRelief` per level-3 tile (recommended).**
   - It is what the tiles show, every tile is valid, and the IDs are the tiles' terrain feature IDs.
   - Kaiapoi: 436,012 triangles, 15.7 MB.
   - The alternative, a reference to the DEM raster, exists only in CityGML (`RasterRelief`); CityJSON has no raster relief.
   - Optional in phase 1: stitch the tile seams into one conforming TIN (about half a day).
5. **First-release scope: phase 1 as an opt-in product, not the default.**
   - Content: buildings, terrain and water as CityJSON 2.0, with optional CityGML 3.0 XML.
   - Validated in QA with cjval and val3dity, and with citygml-tools `validate` when XML is written.
   - The output contract grows additively (a new `citymodel/` folder in the product). That is a MINOR release and needs the human's approval, as for any contract change after M9.
   - 3DCityDB is not part of the pipeline: a documented import and an opt-in integration test (docker) only.

## Stage design (phase 1)
- **Stage:** a new `citymodel` stage in `three_dgeo_tiles/citymodel/`.
  - Depends on `buildings`, `water` and `terrain`, not on `tiles`. It reads their stage outputs, as the spike does, and is a pure function of them plus config.
  - Fingerprint: algorithm version, the `citymodel` config, the upstream fingerprints, and the lock roles it credits (as the tiles stage does, ADR 0051).
  - The tiles stage copies its output into the product, as it does for the layers.
- **Buildings stage:** writes, besides the GLBs, the solids it chose per building as a CityJSONSeq fragment (`_cityjson/<cell>.city.jsonl`):
  - after `snap_ground`, with the zero-area surfaces dropped;
  - official buildings as decoded triangles.

  The export then repeats none of the stage's choices; the spike re-derives them from roofer's files and the companion.
- **Output:** in the product, one file per level-1 tile, so that large AOIs stay usable (Auckland is 593 MB of CityJSON and 5.5 GB of XML as one file) and the stage streams tile by tile instead of holding the model in memory:
  - `citymodel/<tile>.city.json` (objects by their representative point, as for the tiles);
  - `citymodel/<tile>.city.gml` when XML is requested;
  - `citymodel/3dgeo-tiles.ext.json`;
  - optionally one CityJSONSeq file of the whole AOI (`citymodel/<aoi>.city.jsonl`), which 3DCityDB and cjio read as a stream.

  The manifest lists them with sizes and checksums, and the attribution files cover them. Determinism: sorted objects, integer vertices, no timestamps.
- **IDs:**
  - CityJSON keys are the feature IDs;
  - XML `gml:id` uses the `_xHHHH_` escape;
  - `feature_id` is an attribute everywhere;
  - the dataset identifier is `<aoi>.<product id>`.
- **CRS:** the EPSG compound code where one exists, else the horizontal CRS plus `+verticalReferenceSystem`. XML gets the compound URN.
- **QA:**
  - cjval must find 0 errors;
  - citygml-tools must report XML valid;
  - val3dity counts are recorded by layer and error code. For buildings, a recorded share and the list of invalid feature IDs; a hard threshold would have to allow at least 5% (Auckland: 4.2% of roofer LoD2.2). For water and terrain, 0 invalid.
  - Whether an invalid LoD2.2 solid should instead be left out of the city model (keeping LoD1.2) is a question for the human; the spike keeps it, so the city model matches the tiles.
- **Tools:** val3dity and cjval as pinned binaries with checksums, like roofer, in `pixi run doctor`. citygml-tools as a pinned zip plus conda-forge OpenJDK. Builds without them skip the XML and the validation with a QA warning.
- **Config:** `citymodel.enabled` (default false), `citymodel.xml` (default false), `citymodel.layers`, `citymodel.include_procedural` (default true).

## Effort
Agent working time, including tests, docs and the merge gate.

| Phase | Work | Estimate |
|---|---|---|
| 1 | `citymodel` stage, writer, IDs, CRS, extension, attribution, manifest, determinism; per-tile files, streamed | 2 days |
| 1 | buildings stage writes its chosen solids; official buildings as surfaces | 1 day |
| 1 | terrain per tile (optional seam stitching +0.5 day); water polygon repair | 0.5 day |
| 1 | CityGML 3.0 by citygml-tools, pinned with OpenJDK | 0.5 day |
| 1 | QA: cjval, val3dity, XML validation, thresholds, doctor | 1 day |
| 1 | fixtures, unit and integration tests, METHODS, plan §5 contract text, ADR | 1 day |
| 1 | 3DCityDB how-to and opt-in docker test; six-site run | 0.5 day |
| **1** | **total** | **6.5–7 days** |
| 2 | transport as `Road`/`Railway` with `TrafficArea` surfaces from the transport polygons | 2 days |
| 2 | vegetation as `SolitaryVegetationObject` with template (implicit) geometry; canopy | 2 days |
| 2 | barriers as `CityFurniture` or generic objects; bridges | 1.5 days |
| 2 | appearances: roof and facade colours as materials; orthophoto texture on the terrain | 2–3 days |
| **2** | **total** | **7.5–8.5 days** |

## Consequences
- No change to any product until the human has decided. The spike script and the extension file live under `scripts/` and are not used by the pipeline.
- Phase 1 would be a MINOR release with an additive contract change.
