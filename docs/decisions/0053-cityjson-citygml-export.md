# ADR 0053: CityJSON and CityGML export (spike, issue 12)

- **Status:** proposed: decisions 1–5, 7 and 8 (and `lod12_valid`) are item P2-1 in Decisions batch 1 (#16); decision 6 was made by the human on issue 12. Phase 1 is implemented on the recommended options in PR 18 (ADR 0054), as an opt-in product that merges only after approval.

## Context
Issue 12 asks how to add a CityGML/CityJSON product ahead of M12:
- buildings, terrain and water first;
- the same feature IDs as the tiles;
- exported before tiling, from polygons rather than triangles.

The spike tried it on Kaiapoi, then on Christchurch and Auckland for scale, with the reference tools. A second round (the human on issue 12, 2026-12-16) added official buildings (Luxembourg, Zurich), roof and facade colours, the handling of invalid LoD2.2 solids, and the extension schema URL. The tools:
- **cjval:** CityJSON schema validation;
- **val3dity:** geometric validation (ISO 19107);
- **3DCityDB v5:** database import and export;
- **citygml-tools:** conversion to CityGML 3.0 XML and its schema validation;
- **ninja:** a web viewer, used for the screenshots.

## Trial

### What was exported
`scripts/spike_cityjson.py` (on the spike branch, draft PR 13) is a stand-alone script, not part of the pipeline. It reads the stage outputs named in a product's manifest, before tiling.

| Layer | CityJSON | Source |
|---|---|---|
| Buildings, roofer | `Building` with `Solid` LoD 1.2 and 2.2, semantic surfaces `GroundSurface`, `WallSurface`, `RoofSurface` | roofer's own CityJSONSeq (`_batches/*/roofer/out/*.city.jsonl`). The floor is moved to the stage's `base_elev_m` as the stage's `snap_ground` does. The LoD2.2 solid is left out where the stage rejected it. |
| Buildings, our LoD1 | `Building` with a closed `Solid` LoD 1 (ground, roof, one wall per edge) | the footprint from the companion, from `base_elev_m` to `roof_elev_max_m` |
| Buildings, official (round 2) | `Building` with the publisher's triangles as a `MultiSurface` LoD 2.2 (semantics by normal, as in the tiles), and the LoD1.2 block the tiles show far away as a `Solid` | the locked `buildings_3d` source, decoded again with the stage's own reader (`official.load_entry`); the block from the footprint, up to `ZMed` (else the roof top) |
| Water | `WaterBody` with a flat `MultiSurface` LoD 1, semantic `WaterSurface` | the companion polygons at `water_level_m` + the surface offset |
| Terrain | one `TINRelief` per level-3 tile, `terrain:<tile id>` (the tiles' terrain feature IDs) | the terrain stage's level-3 meshes (`_mesh/3/*.npz`), without skirts |

Details:
- **Attributes:** come from the companions (`feature_id`, `height_m`, `height_source`, `lod`, `reconstruction_method`, `source_*`, elevations, `licence_refs`, `synthetic_appearance`, `procedural`).
- **Root properties:**
  - `+sources`: the product's attribution (source, licence, credit);
  - `+verticalReferenceSystem`: needed where EPSG has no compound CRS (see mapping problem 1).
  - Both are declared in a small CityJSON Extension, `docs/schemas/cityjson/3dgeo-tiles/1.0/3dgeo-tiles.ext.json`.
- **Vertices:** integers at 1 mm (`transform`), de-duplicated, unused ones removed.
- **Colours (round 2):** an `appearance.materials` list with one material per distinct colour, in a theme `3dgeo-tiles` (also `default-theme-material`).
  - Roof surfaces take the building's roof colour, and walls (and roofer's other non-ground surfaces) take its facade colour. Ground surfaces get no material (`null`).
  - The colours are the tiles' own: the companion's `roof_colour`, and `facade_colour` from `style_choices`. For textured official buildings (Luxembourg) they are the stage's mean texture colours of the roof and wall triangles, which the companion does not store.
  - `diffuseColor` is the sRGB hex divided by 255: the same numbers the tiles write into glTF `COLOR_0`.
- **Validity (round 2, option (a)):** with `--validity <val3dity report>`, every building with a LoD2.2 geometry carries `lod22_valid` (boolean). An invalid one also carries `lod22_val3dity_errors`, its val3dity error codes (`"203,302"`). The LoD1.2 solid stays in the same object.

### Tools (spike only: none is a project dependency)
| Tool | Version | Licence | How it ran |
|---|---|---|---|
| cjval | 0.10.0 | MIT | `cargo install --locked --features build-binary`, in a separate pixi environment |
| val3dity | 2.7.0 (`fbe9e4d`) | GPL-3.0 | built from the tag with CGAL 5.6.1, Eigen 3.4, GCC 13 (conda-forge). GCC 14 fails on CGAL 5.6 headers, and CGAL 5.6 cannot read Eigen 5's version. |
| cjio | 0.10.1 | MIT | pip; subsets for the screenshots; its `validate` with cjvalpy (below) |
| cjvalpy | 0.4.1 (`develop`, `e1db43e`) | MIT | built from source (PyPI has no wheel for Python 3.12) |
| 3DCityDB | 5.1.4, PostgreSQL 17, PostGIS 3.4 | Apache-2.0 | docker `3dcitydb/3dcitydb-pg:17-3.4-5.1.4@sha256:fca2d00f…`, `SRID`/`HEIGHT_EPSG` from the product (2193/7839, 2169/5774, 2056/5728) |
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

### Results: official buildings (Luxembourg, Zurich)
The same trial on the two products with official 3D buildings. Each official building keeps the tiles' feature ID (`bldg:act:<Building_id>`, `bldg:swisstopo:<id>`), `height_source` `official`, and `reconstruction_method` naming the source.

| | Luxembourg `659a346a2a8f8258` | Zurich `17669dd83f88638b` |
|---|---|---|
| Buildings (official / roofer LoD2.2 / LoD1) | 5,455 (5,235 / 105 / 115) | 5,121 (4,985 / 79 / 57) |
| Official triangles (dropped as slivers) | 771,220 (23,196, 3.0%) | 4,370,756 (6,718, 0.15%) |
| Water bodies; terrain TINs (triangles) | 46; 1.91 M | 34; 1.51 M |
| CRS | EPSG 9897 (LUREF + NG95, compound); XML `urn:ogc:def:crs,crs:EPSG::2169,crs:EPSG::5774` | EPSG 2056 + `+verticalReferenceSystem` 5728 (no compound code); XML compound URN |
| CityJSON (gzip) | 122.6 MB (24.4 MB); buildings alone 47.5 MB | 237.9 MB (33.2 MB); buildings alone 176.4 MB |
| Tiles' buildings + terrain + water layers | 181 MB (buildings 122 MB, textured) | 134 MB (buildings 93 MB, Draco) |
| CityGML 3.0 XML (gzip) | 1.24 GB (85 MB) | 3.30 GB (297 MB) |
| cjval; XML schema | valid, no warnings; valid | valid, no warnings; valid |
| val3dity invalid | 5: 4 roofer buildings, 1 water body; **0 official** | 25: 23 official (LoD1.2 block only, 303), 1 roofer, 1 water body |
| 3DCityDB import / export | all 5,611 objects | all 5,247 objects |
| Time: export (of which decoding the source) / cjval / val3dity | 120 (2.6) / 8 / 32 s | 83 (9.5) / 17 / 34 s |
| Time: XML / XML validation / import / export | 16 / 17 / 13 / 8 s | 33 / 41 / 16 / 13 s |
| Peak memory of the export | 2.4 GB | 3.4 GB |

What the official data breaks, and what the export does about it:
- **The LoD1.2 block was invalid for most buildings** on the first run (Luxembourg 3,605 of 5,235 buildings invalid, Zurich 4,351 of 4,985). The block is extruded from the footprint the stage computes (the union of the triangles seen from above). That footprint has vertices less than 1 mm apart and slivers, which val3dity's 1 mm snapping turns into rings with too few points (101), repeated points (102) and self-intersections (104). The export now puts the footprint on a 1 cm grid, simplifies it by 2 cm, and keeps parts of at least 1 m². Every official building still has its block.
- **Sliver triangles in the publishers' meshes:** triangles less than 2 mm high over their longest edge collapse to a line at 1 mm (104, 102). The export drops them: 3.0% of Luxembourg's triangles and 0.15% of Zurich's. They have no visible area. After both fixes, Luxembourg has 0 invalid official buildings.
- **Footprint holes that touch the outer ring** (Zurich, 23 buildings, 0.5%): the extruded block is non-manifold (303). Their LoD2.2 surfaces are valid. Phase 1 should split such footprints at the touching vertex.
- **Feature IDs without a publisher ID:** 149 Zurich buildings (3%) have no ID in the source, so the stage names them by tile and batch (`bldg:swisstopo:11/1331/1605.b3dm#24`). These IDs are only as stable as swisstopo's tiling. Luxembourg has none.
- **The stage keeps no triangles.** Decoding the locked source again takes 2.6 s (Luxembourg) and 9.5 s (Zurich) with the stage's own reader, so the city-model stage can decode it itself rather than the buildings stage keeping the triangles. Keeping them would take a compressed npz of 9.5 MB (Luxembourg; 37 MB raw) or 32 MB (Zurich; 206 MB raw; swisstopo's triangles share no vertices). Either way the sliver and footprint cleaning must be the same code as the tiles' block.
- **Size:** Zurich's 4.4 M triangles, one surface each, make its CityJSON 1.8× the tiles' three layers, and its XML 3.3 GB. Merging coplanar neighbours into polygons would shrink both; it was not tried.
- **Textures:** Luxembourg's buildings are textured in the tiles. The city model carries only their mean roof and wall colours until phase 2.
- **3DCityDB round trip:** as for New Zealand, the export writes only the horizontal CRS (`EPSG/0/2169`, not the compound 9897).

### Results: colours
Every building carries its roof and facade colour as materials (theme `3dgeo-tiles`).

| | Kaiapoi | Christchurch | Auckland | Luxembourg | Zurich |
|---|---|---|---|---|---|
| Distinct colours (materials) | 7,466 | 27,509 | 46,390 | 6,782 | 7,226 |
| Buildings file, size cost | +7.0% (gzip +2.8%) | +7.1% (+2.6%) | +6.9% (+2.4%) | | |
| Whole file, size cost | +3.6% (gzip +1.4%) | | | +3.8% (+1.1%) | +10.3% (+4.4%) |

- **CityGML 3.0 XML:** citygml-tools writes one `app:X3DMaterial` per building and colour (Kaiapoi 9,284) in the `3dgeo-tiles` theme, with `diffuseColor`, and the file stays schema-valid. Kaiapoi's XML grows from 341 to 358 MB (+4.8%).
- **3DCityDB round trip:** every building comes back with the same colour on every surface (checked surface by surface at Kaiapoi: 4,642 buildings, 0 differences at 8 bits), and ground surfaces stay uncoloured. Materials are no longer shared: each CityJSONSeq feature carries its own copies (9,284 instead of 7,466).
- **ninja:** shows the colours (Kaiapoi, Luxembourg and Zurich below), but only with at most about 200 materials. ninja keeps material indices as 8-bit values and passes all materials to its shader as one uniform array; with 713 materials (a 500 m crop of Kaiapoi) the shader fails and the scene goes blank. The screenshots use crops whose colours were reduced to a 192-colour palette (median cut; median error 1–3 of 255 per channel, at most 58). ninja also treats `diffuseColor` as linear and brightens it, as CesiumJS does with the tiles' `COLOR_0`, so the colours look the same pale as in the tiles.

| | |
|---|---|
| ![Kaiapoi colours](../evidence/issue-12/ninja-kaiapoi-colours.png) | ![Zurich official buildings, colours](../evidence/issue-12/ninja-zurich-official-colours.png) |
| ![Luxembourg official buildings, mean texture colours](../evidence/issue-12/ninja-luxembourg-official-colours.png) | ![Kaiapoi crop with 713 materials: blank](../evidence/issue-12/ninja-kaiapoi-713-materials-blank.png) |

### Results: invalid LoD2.2 solids kept (option (a))
The human chose option (a) on issue 12: keep an invalid LoD2.2 solid, flag it, and keep the valid LoD1.2 in the same object. The export takes the val3dity report of a first pass and writes `lod22_valid` on every building with LoD2.2, and `lod22_val3dity_errors` on the invalid ones.

| | Kaiapoi | Christchurch | Auckland | Luxembourg | Zurich |
|---|---|---|---|---|---|
| Buildings with LoD2.2 (roofer + official) | 4,403 | 21,040 | 48,897 | 5,340 (105 + 5,235) | 5,064 (79 + 4,985) |
| LoD2.2 invalid | 83 | 640 | 2,063 | 3 (all roofer) | 1 (roofer) |
| … with a valid LoD1.2 | 79 (95%) | 603 (94%) | 1,890 (92%) | 3 | 1 |
| … with an invalid LoD1.2 too | 4 | 37 | 173 | 0 | 0 |
| … with no LoD1.2 | 0 | 0 | 0 | 0 | 0 |

(The scale table above counts buildings with any invalid solid, so it has one or two more at Christchurch and Auckland.)

- **CityGML 3.0 XML:** both attributes come through as generic attributes (`gen:StringAttribute` for the codes; the boolean as a string, as in mapping problem 5).
- **3DCityDB round trip:** both come back on every building (Kaiapoi 4,403 `lod22_valid`, 83 with codes; Luxembourg 5,340 and 3), with `lod22_valid` as the string `"true"`/`"false"`.
- In the pipeline the stage would run val3dity on its own output before writing these attributes, so val3dity becomes a required tool for the city model.

### Results: extension schema URL
The extension file now has a version (`1.0`) and lives at a versioned path, `docs/schemas/cityjson/3dgeo-tiles/1.0/3dgeo-tiles.ext.json`, so that a GitHub Pages site built from `docs/` would serve it at `https://matthewdwilson.github.io/3DGeo-Tiles/schemas/cityjson/3dgeo-tiles/1.0/3dgeo-tiles.ext.json`. That URL is in the file as a placeholder; no hosting was set up.

A one-building test file per URL form, checked with cjval 0.10.0 (no `-e`: it fetches the URL) and cjio 0.10.1 `validate`:

| URL form | HTTP | cjval | cjio |
|---|---|---|---|
| `raw.githubusercontent.com/…/<commit>/docs/schemas/…` | 200, `text/plain` | fetched; valid | fetched; then fails (below) |
| `raw.githubusercontent.com/…/refs/heads/spike-cityjson/…` | 200, `text/plain` | fetched; valid | fetched; then fails |
| `raw.githubusercontent.com/…/v0.1.0/…` (a tag, before the file existed) | 404 | invalid | `HTTP Error 404` |
| `github.com/…/raw/<commit>/…` (a 302 redirect to raw) | 200 after 1 redirect | fetched; valid | fetched; then fails |
| GitHub Pages path above | 404 (Pages not enabled) | invalid | `HTTP Error 404` |

- **cjval** fetches any URL that returns the file, follows redirects, and does not mind `text/plain`. It checks neither that the `url` inside the extension matches nor the version. When the fetch fails it does not say so: it reports `Extra root property '+sources' doesn't have a schema`.
- **cjio 0.10.1 `validate` cannot validate any file with an extension:** it calls cjvalpy's constructor twice with two different signatures, so it fails with every cjvalpy version (0.4.1 from the tag: `Can't extract str to Vec`; `develop`: `'list' object cannot be converted to 'PyString'`). It does fetch the URL first (Python `urllib`, which follows redirects), so a 404 shows as `HTTP Error 404`.
- A raw URL on a tag works the same way as on a commit (the tag tested is older than the file, hence the 404). No tag was made for the test.
- A w3id.org redirect would behave like the `github.com/…/raw` redirect: cjval and cjio both follow it.
- Until the Pages path is served, files carrying the placeholder fail cjval unless the schema is given with `-e` (as the trials do).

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
2. **Extension:** `+` root properties need a CityJSON Extension schema. cjval reads it from a local file (`-e`), but other readers fetch its `url`, so a release needs the schema at a stable public URL (see "Results: extension schema URL").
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
10. **Water channels:** water lines buffered into narrow channels can give invalid polygons (6 at Christchurch and Auckland; 1 each at Luxembourg and Zurich).
11. **Official footprints and slivers:** the official buildings' footprints (the union of their triangles) and some of the publishers' triangles are degenerate at 1 mm; uncleaned, 69% (Luxembourg) and 87% (Zurich) of the official buildings fail val3dity. See "Results: official buildings".
12. **Materials in viewers:** CityJSON allows any number of materials, but ninja shows at most about 200 (8-bit indices, one shader array). Per-building observed roof colours give thousands (7,466 at Kaiapoi).
13. **Materials are not shared after conversion:** citygml-tools and the 3DCityDB round trip write one material per building and colour rather than one per colour.
14. **Official IDs without a publisher ID** (3% of Zurich's) are named by tile and batch, and are only as stable as the publisher's tiling.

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
3. **Official 3D buildings (Luxembourg, Zurich): pass through as the tiles show them (recommended), as `MultiSurface` rather than `Solid`.** Tested in round 2.
   - Use the same IDs (`bldg:act:…`, `bldg:swisstopo:…`), `height_source` `official`, and semantics classified by normal, as in the tiles (METHODS §5.6); the LoD1.2 block beside them.
   - Clean as the spike does: drop triangles less than 2 mm high, and put the block's footprint on a 1 cm grid (split where a hole touches the outer ring). With that, 0 of Luxembourg's and 23 of Zurich's 4,985 official buildings are invalid (only their block).
   - The buildings stage keeps the triangles only as tiled GLBs. Recommended: the city-model stage decodes the locked source again with the stage's reader (2.6 s and 9.5 s); the alternative is that the buildings stage keeps them (a 9.5–32 MB npz). Both are stage-internal changes, with no contract change.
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
   - Content: buildings, terrain and water as CityJSON 2.0, with optional CityGML 3.0 XML; roof and facade colours as materials (round 2: moved from phase 2).
   - Validated in QA with cjval and val3dity, and with citygml-tools `validate` when XML is written.
   - The output contract grows additively (a new `citymodel/` folder in the product). That is a MINOR release and needs the human's approval, as for any contract change after M9.
   - 3DCityDB is not part of the pipeline: a documented import and an opt-in integration test (docker) only.
6. **Invalid LoD2.2 solids: kept and flagged (option (a), decided by the human on issue 12).** `lod22_valid` on every building with LoD2.2, `lod22_val3dity_errors` on the invalid ones, the LoD1.2 in the same object. 92–95% of the invalid ones have a valid LoD1.2 at the NZ sites. Suggested addition: `lod12_valid` too, since 4–173 buildings per site have both solids invalid.
7. **Colours: exact per-building colours (recommended), with an optional palette.** The materials hold the tiles' colours exactly (+7% on the buildings file, +2–3% gzipped). Viewers like ninja need at most about 200 materials, so `citymodel.material_palette` (for example 192 colours, median cut) could be offered as an option; it changes colours by a median 1–3 of 255 per channel. Textures (official buildings, orthophoto on the terrain) stay in phase 2.
8. **Extension schema URL (for the human to decide; no hosting set up):** our current view is a versioned path in this repository served by GitHub Pages, `https://matthewdwilson.github.io/3DGeo-Tiles/schemas/cityjson/3dgeo-tiles/<major.minor>/3dgeo-tiles.ext.json`, with a w3id.org redirect later if wanted. Zenodo is for archiving products, not for the schema URL.
   - The test shows that cjval and cjio fetch from any URL that returns the file, including through a redirect, so Pages and a later w3id.org redirect both work.
   - A raw.githubusercontent.com URL on a tag or commit also works today, with no setup, but it ties the URL to GitHub's raw host and the repository layout.
   - A new extension version gets a new directory; old directories stay, so files that name them stay valid.
   - Pages needs to be enabled with `docs/` (or a workflow) as its source; until then the placeholder URL returns 404.

## Stage design (phase 1)
- **Stage:** a new `citymodel` stage in `three_dgeo_tiles/citymodel/`.
  - Depends on `buildings`, `water` and `terrain`, not on `tiles`. It reads their stage outputs, as the spike does, and is a pure function of them plus config.
  - Fingerprint: algorithm version, the `citymodel` config, the upstream fingerprints, and the lock roles it credits (as the tiles stage does, ADR 0051).
  - The tiles stage copies its output into the product, as it does for the layers.
- **Buildings stage:** writes, besides the GLBs, the solids it chose per building as a CityJSONSeq fragment (`_cityjson/<cell>.city.jsonl`):
  - after `snap_ground`, with the zero-area surfaces dropped;
  - with each building's roof and facade colour;
  - for official buildings, only the cleaned LoD1.2 block: the city-model stage decodes their triangles from the locked source with the same reader and the same sliver filter (round 2).

  The export then repeats none of the stage's choices; the spike re-derives them from roofer's files and the companion.
- **Output:** in the product, one file per level-1 tile, so that large AOIs stay usable (Auckland is 593 MB of CityJSON and 5.5 GB of XML as one file) and the stage streams tile by tile instead of holding the model in memory:
  - `citymodel/<tile>.city.json` (objects by their representative point, as for the tiles);
  - `citymodel/<tile>.city.gml` when XML is requested;
  - `citymodel/3dgeo-tiles.ext.json` (a copy of the versioned schema; the files name its public URL);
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
  - An invalid LoD2.2 solid is kept and flagged (decision 6): the stage runs val3dity on its buildings before writing, and writes `lod22_valid` and `lod22_val3dity_errors`.
- **Tools:** val3dity and cjval as pinned binaries with checksums, like roofer, in `pixi run doctor`. citygml-tools as a pinned zip plus conda-forge OpenJDK. Builds without them skip the XML and the validation with a QA warning.
- **Config:** `citymodel.enabled` (default false), `citymodel.xml` (default false), `citymodel.layers`, `citymodel.include_procedural` (default true), `citymodel.materials` (default true), `citymodel.material_palette` (default none: exact colours).

## Effort
Agent working time, including tests, docs and the merge gate.

| Phase | Work | Estimate |
|---|---|---|
| 1 | `citymodel` stage, writer, IDs, CRS, extension, attribution, manifest, determinism; per-tile files, streamed | 2 days |
| 1 | buildings stage writes its chosen solids; official buildings as surfaces | 1 day |
| 1 | official buildings: decode in the stage, sliver filter, footprint cleaning (also for the tiles' block), hole-touching footprints | 0.5 day |
| 1 | colours as materials (exact; optional palette) | 0.5 day |
| 1 | val3dity in the stage, validity attributes (option (a)) | 0.5 day |
| 1 | terrain per tile (optional seam stitching +0.5 day); water polygon repair | 0.5 day |
| 1 | CityGML 3.0 by citygml-tools, pinned with OpenJDK | 0.5 day |
| 1 | QA: cjval, val3dity, XML validation, thresholds, doctor | 1 day |
| 1 | fixtures, unit and integration tests, METHODS, plan §5 contract text, ADR | 1 day |
| 1 | 3DCityDB how-to and opt-in docker test; six-site run | 0.5 day |
| 1 | extension schema: versioned path, docs; Pages once the human has decided | 0.25 day |
| **1** | **total** | **8.25–8.75 days** (round 1: 6.5–7) |
| 2 | transport as `Road`/`Railway` with `TrafficArea` surfaces from the transport polygons | 2 days |
| 2 | vegetation as `SolitaryVegetationObject` with template (implicit) geometry; canopy | 2 days |
| 2 | barriers as `CityFurniture` or generic objects; bridges | 1.5 days |
| 2 | appearances: official buildings' textures (Luxembourg); orthophoto texture on the terrain (colours moved to phase 1) | 2–2.5 days |
| **2** | **total** | **7.5–8 days** |

## Consequences
- No change to any default product. The spike script stays on the spike branch (PR 13); phase 1 is the `citymodel` stage (ADR 0054), opt-in, and the extension file in `docs/schemas/` is the one its files name.
- Phase 1 would be a MINOR release with an additive contract change.
