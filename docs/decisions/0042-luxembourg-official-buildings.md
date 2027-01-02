# ADR 0042: Luxembourg with the official 3D buildings; building sources

- **Status:** accepted for the PoC. The human asked for it on dev issue 51 (priority) and for the building-sources option on dev PR 48 (review dev issue 50, 2026-12-12): "Where a user provides a 3D-buildings source, those buildings are pulled in and take priority; buildings that are in the OSM data but missing from that source should still be included. Allow multiple building sources."
- **Date:** 2026-12-13
- **Builds on:** ADR 0039 (region profiles), ADR 0040 (Zurich), ADR 0041 (anchor names).

## Spikes (2026-12-13)

| Item | Finding |
|---|---|
| Licence | Every ACT dataset used is CC0 1.0 on data.public.lu; the 3D Tiles buildings layer's metadata record (`9fc6ea3d-81ab-4ac7-b2bc-5429d18b657b`, BD-L-BATI3D 2023) says CC0 1.0 too. |
| Portal | data.public.lu runs udata: `GET /api/1/datasets/<slug>/` lists resources with URL, size and SHA-1 or MD5. No keys. |
| LiDAR 2024 | 10,905 LAZ tiles of 500 m in 1,293 zips of up to 3 × 3 tiles (1.5–1.9 GB each in the city); index `lidar2024-ta.gpkg` (EPSG:2169; `Fichier` = tile name, `DownloadLink` = resource). LAS 1.4, point format 7, LUREF horizontal CRS, **no vertical CRS** (assigned: NG95); about 19 pts/m² in a rural test tile; ASPRS classes. The zip's SHA-1 matched the API's. |
| DEM, DSM 2024 | National 0.5 m COGs (40 and 43 GB, Float64, LZW, EPSG:2169, no vertical CRS); window reads over HTTP work. |
| Orthophoto | Summer 2025 (flown 10 May 2025, leaf-on), 10 cm, national (69 GB) and per-commune JPEG 2000. Window reads over HTTP returned nothing in 5 minutes, so the commune file (1.4 GB) is downloaded. GDAL needs the `libgdal-jp2openjpeg` plugin. |
| 3D buildings, GML | INSPIRE `bu-core3d` LoD2 per commune, but in EPSG:3034 with northing-first axes, and the coordinates of the Bous-Waldbredimus file fall about 20 km from Bous with bases about 157 m under the DEM. Not used. |
| 3D buildings, 3D Tiles | The national 3D viewer (map.geoportail.lu themes) serves `https://acts3.geoportail.lu/3d-data/3d-tiles/ACT2023_v2_buildings/tileset.json`: 3D Tiles 1.0, REPLACE refinement, external sub-tilesets, b3dm made by VCS from RhinoCity models, **textured** (one JPEG atlas per tile), batch table with `Building_id`, `ZMin`, `ZMax`, `ZMed`, `measuredHeight`, `TexturationType` and more. 389 leaf tiles (349 MB) cover the AOI. |
| Heights of the 3D Tiles | Each building's top vertex, read as WGS84 ellipsoidal height, equals its `ZMax` attribute exactly, and its base matches the 2024 DEM to within about 1.5 m on sloping ground. So the tiles carry **NG95 heights where 3D Tiles expects ellipsoidal ones**, about 48 m too low on a WGS84 globe (the geoportal's own terrain uses the same convention). |
| Geoid | No NG95 grid in PROJ-data, and PROJ has no grid-based operation to NG95. ACT's LUREF2025 note (in force from 31 October 2026) gives the 7-parameter transformation and a worked example but no heights in NG95. PROJ's default LUREF operation reproduces the worked example to about 1.5 cm. |

## Decisions

1. **Region `lu`** (`config/regions/lu.yml`): EPSG:2169 with NG95 (EPSG:5774). The geoid is **EGM2008** (`us_nga_egm08_25.tif`, public domain, 80 MB) as an approximation of NG95: `geoid_operation: compose` builds the transform from PROJ's best horizontal operation plus an inverse `vgridshift`, so meshes use the same horizontal path as every other input. N = 48.0 m in Luxembourg City (47.8–48.2 m over the country). **[verify]**: the offset between EGM2008 and NG95 is unknown; it is fine for visual use and a limitation for survey use, like the Swiss PROJ/REFRAME difference (ADR 0040).
2. **Grid `lu-luref-q`**: the NZ levels in LUREF metres (prefix rule approved on dev PR 48).
3. **`udata` adapter**: a tile index (LiDAR) or one resource by title (COGs, the commune JPEG 2000); publisher checksums verified, sha256 recorded. LiDAR tiles needed are listed in `query.members`; `prepare` extracts just those from each zip.
4. **`tiles3d` adapter**: follows external tilesets only where they meet the AOI plus halo and locks the leaf content tiles, pinning `asset.tilesetVersion`. Coverage uses the external tilesets' root regions (leaf regions hug the buildings).
5. **Building sources** (role `buildings_3d`; pipeline `buildings.official`):
   - every `buildings_3d` source is decoded into buildings (split by `_BATCHID`, keyed by `id_property`), in `priority` order; a later source's building mostly under an earlier source's is left out;
   - an official building is written if its footprint's representative point is in the AOI, as the publisher made it: same triangles, its UVs and its tile's image as the material texture, with our metadata (`bldg:act:<Building_id>`, `height_source: official`, `lod: LoD2.2`, the batch properties in `source_properties`);
   - an Overture footprint with at least `replace_min_share` (0.5) of its area under official footprints is dropped (listed in `buildings_qa.json`); the rest go through roofer as before;
   - L1 tiles get a LoD1.2 block from the official footprint up to `ZMed`, coloured with the mean roof texture colour.
6. **Heights of official tiles**: `height_reference: orthometric` makes the decoder read the content height as H; the region geoid then places the building correctly on the ellipsoid.
7. **Dependency**: `libgdal-jp2openjpeg` pinned to GDAL 3.13.3 (MIT; OpenJPEG BSD-2); no other package changed.

## Results

Product `a4033548bfd01b70` (luxembourg-central, 5.63 km², default style), built 2026-12-13:

| Item | Value |
|---|---|
| Buildings | 5,455: 5,235 official (LoD2.2, textured), 160 roofer LoD2.2, 60 LoD1 (40 LiDAR percentile, 20 DSM) |
| Overture footprints left out under official buildings | 5,774 |
| LoD2.2 share (over 30 m²) | 99.3% |
| Terrain vs LiDAR ground (ADR 0043) | RMSE 0.114 m and P95 0.204 m within 1 m; 0.40% beyond 1 m (all points: RMSE 0.158 m) |
| Vertical anchor | 3.5 mm |
| Roof vs DSM, median (option A, product `66637fa4208594ad`) | reconstructed 0.183 m (limit 0.5 m, §6.6); official 0.552 m (own row, limit 1.0 m); both pass. Before option A: combined 0.553 m failed 0.5 m |
| Footprints the LiDAR does not confirm | 79: 24 with no building (dropped, as before), 55 with a roofer roof more than 2 m from the DSM (kept, `height_source=not_observed`) |
| Official roofs vs 2024 LiDAR roof points (207 buildings, 2.2 M points) | median −0.36 m, |median| 0.40 m; bases vs DEM −0.05 m; no horizontal shift helps |
| Largest GLB | 2.6 MB (one packed atlas of at most 2048 px per tile; was 19.9 MB with 92 source atlases) |
| Peak RSS | 10.1 GB with 8 workers (prepare alone: 5.9 GB) |
| Prepare | 2,410 s (36 LiDAR tiles, 0.5 GB each at most; the orthophoto in 500 m windows) |
| Product | 242 MB |
| Viewer suite | 14 passed (38 min). With 4096 px atlases 8 failed: tileset memory passed Cesium's cache and wide views drew nothing, so atlases are capped at 2048 px |

The ACT orthophoto is one lossless JPEG 2000 codestream of 97,154 × 104,403 pixels. A 500 m window at full resolution costs about 6 GB and 140 s in OpenJPEG; the reduced-resolution level decodes the whole image (36 GB), which is what stopped the first build. The windowed read keeps prepare under 6 GB.

## Limitations

- EGM2008 for NG95 (decision 1): checked on 2026-12-14, see below.
- The official buildings date from the summer 2023 flight; the LiDAR is 2024 and the orthophoto 2025. Where they disagree the official buildings still win, as the human asked on dev PR 48; "the latest source wins" (dev PR 39) is handled with that feedback.
- The INSPIRE GML is not used (its coordinates are inconsistent; spike above).
- The official roofs are 0.36 m below the 2024 LiDAR roof points on average (results above): a difference between the 2023 photogrammetric models and the 2024 LiDAR.
- Footprints with no official building that the 2024 data cannot confirm (sheds under canopy, a building site, a footprint across a railway viaduct) are flagged `not_observed (dsm_conflict)`; `buildings.unobserved.conflict_mode: procedural` replaces them with blocks as tall as the median observed building within 150 m.

## Roof check decision (the human, dev PR 54, 2026-12-13)
"Go with option A as recommended; the additional QA on the official buildings might be useful feedback. We keep the buildings as they are and accept the difference between sources. The unobserved fix can be as before: a flag for missing data, and on user-request a procedurally generated building based on others generated for the area."
- `buildings.roof_dsm` (§6.6, 0.5 m) covers the roofs we reconstruct and keep as observed.
- `buildings.roof_dsm_official` (1.0 m) reports official 3D buildings, which are kept as published. The 1.0 m limit is about twice the measured 0.55 m, so it catches a source in the wrong height system (a geoid error is 40–50 m) or a shifted tile, not survey differences.
- `buildings.unobserved`: `mode` (no building, default `drop`, unchanged) and the new `conflict_mode` (a roofer roof more than `dsm_conflict_m` 2.0 m from the DSM, median; default `flag`), each `drop`, `flag` or `procedural`.
- **The conflict rule is off by default and on in Luxembourg's profile.** Measured on the current products, roofer roofs more than 2 m from the DSM: Kaiapoi 8 of 4,403 LoD2.2, Christchurch 256 of 21,051, Auckland 377 of 48,901, Zurich 253 of 5,064. There they are mostly tall or complex buildings roofer models poorly, not missing buildings, so flagging them would be wrong. In Luxembourg the official buildings cover the real buildings, and the leftovers are sheds under canopy, a building site and a footprint across a viaduct.
- **Mechanism:** a source profile's optional `pipeline:` block is deep-merged onto `config/pipeline.yml` when the build is given `--profile`. `lu-luxembourg` sets `buildings.unobserved.dsm_conflict_m: 2.0`. The merged config is part of each stage's fingerprint, so a build without `--profile` gives a different product id rather than a silent change.
- Reading the orthophoto takes about 25 minutes of the 40-minute prepare.

## NG95 check (2026-12-14)
The ACT publishes no NG95 geoid. Its official ETRS89 → LUREF transformation is a 7-parameter Helmert onto the International 1924 ellipsoid, and the resulting LUREF ellipsoidal height approximates NG95 to 5–15 cm (EPSG:9895, LUREF / Luxembourg TM (3D); [ACT, SPSLux geodetic datum](https://act.public.lu/fr/gps-reseaux/spslux1/spsluxgeodeticdatum.html)).
- **Method:** on a 5 km grid (192 points over the country and its edges), NG95 0 m was taken to WGS84 ellipsoidal height with our EGM2008 transform, then back through PROJ's ETRS89 → LUREF 3D operation; the LUREF height gives the official separation.
- **Result:** EGM2008 minus official = **+0.20 m mean, 0.06 m s.d.** (−0.06 to +0.32 m). Luxembourg City: EGM2008 47.98 m, official 47.77 m.
- **Decision:** keep EGM2008. The offset is systematic, a fraction of the LiDAR and roof checks (0.5 m, 1 m), and invisible at viewing scale. Using the official Helmert instead would remove it, but needs a non-grid vertical operation in `crs.py`; that is backlog, not done. `[verify]` closed.
