# ADR 0045: Review fixes from dev issue 50 (vegetation, latest source, car parks, fences and parcels, bridges, rail, stadiums, water)

- **Status:** accepted. The fixes follow the human's review on dev issue 50 (2026-12-12) and the answers on each issue; the plan order was approved on dev issue 50.
- **Date:** 2026-12-13
- **Changes:** buildings (algorithm 18), vegetation 6, terrain 8, barriers 3, transport 9, features 6, water 6; styles default 1.15.0, canterbury 0.10.0, switzerland 0.2.0; a new source adapter `lds_wfs` and role `parcels`. The output contract (§5.4–5.6) is unchanged: every new value is in `style_choices`, `reconstruction_method` or QA.

## Decisions

### dev PR 39: no vegetation in building polygons; latest source wins
- Vegetation now depends on the buildings stage. A tree whose trunk or crown peak lies inside a product footprint is dropped (`in_building_dropped` in QA), and canopy patches are clipped to leave buildings out.
- A footprint record edited after the LiDAR capture (the latest `capture_end` of the lidar, DEM and DSM sources) wins when its height is at least `buildings.newer_footprint.min_ratio` (2.0) times the measured one. It becomes an LoD1 block at the record's height (`height_source` `overture`; the method text names both dates). A lower record never wins: a tall roof the LiDAR saw is not lowered by an edit.
- Footprints the LiDAR shows empty stay dropped. Edit time does not show a building is newer: 702 of the 710 dropped in Christchurch, and 614 of 865 in Auckland, have edit times after the LiDAR.

### dev PR 43: car parks
Mapped spaces become straight rectangles (the minimum rotated rectangle):
- a space over 6.7 m along its length is split, so 12 m becomes two 6 m spaces;
- a row (short side over 3.6 m) is split into bays of the style's width.

### dev PR 46: fences
- **Straight lines:** inner plot edges are straightened with Douglas–Peucker. A chord is accepted only if it stays 0.3 m clear of the houses and within 3 m of the Voronoi midline. Plots are rebuilt from the edges, so neighbours still share boundaries.
- **Parcels (optional):**
  - A source with role `parcels` replaces the Voronoi plots. A house's plot is the parcel holding most of its footprint (at least half), clipped to the block. Houses on one title split it with the plot rules; houses in no parcel keep the plot rules.
  - `linz.parcels` is NZ Primary Parcels (LDS layer 50772, CC BY 4.0), with road, hydro and railway parcels left out. It is optional: without `LINZ_DATA_SERVICE_API_KEY` it is skipped, and QA records `parcels.source: none`.
  - A user's own file is a `local_file` entry with role `parcels` in `config/sources/user.yml`. It can be any format GeoPandas reads, and it is reprojected to the region CRS.
- **Adapter `lds_wfs`:**
  - WFS 2.0 `GetFeature` with `cql_filter` (a BBOX of the AOI halo plus the source's `where`), paged by id. The result is written as deterministic GeoJSON whose sha256 is locked.
  - The LDS is live, so a re-resolve may bring new data. A rebuild from the lock uses the cached file, or fails on a checksum mismatch.
  - Spike (2026-12-13): the WFS accepts the key as an `Authorization: key <value>` header (`CredentialSpec.header_prefix`), so it never appears in a URL. Christchurch central: 24,557 parcels, 21 MB, 25 requests.

### dev PR 18: bridge ends where the DEM dips
On Hopetoun Street (Auckland) the DEM dips under the abutment, so the end-extension test (DEM within `end_pin_m` of the deck end, ADR 0020) never passed, and the deck stopped 4.5 m above the road. A second test, given the DSM, moves the end up to twice `max_extend_m`, to the first point where the DSM is back on the DEM with a ramp no steeper than `max_grade`.

### dev PR 22: rail tunnels and bridges
Overture keeps rail flags in `rail_flags`, not `road_flags`, so every rail tunnel was draped on the surface. The City Rail Link (levels −2 and −3) showed this as a disjointed, floating track. Features now reads both. Rail segments with `is_tunnel`:

| AOI | Count |
|---|---:|
| Christchurch | 19 |
| Auckland | 38 |
| Zurich | 68 |
| Luxembourg | 29 |

### dev PR 28: stadiums
Facade group `stadium` (Overture class `stadium` or `grandstand`) with a new facade pattern `stands`, the outside of a stand:
- light ribbed cladding;
- one open concourse band with a column at each bay edge;
- a darker plinth and a bright fascia.

A first version with dark seat rows filling the storey still read as an office from outside, so it was replaced.

It has light concrete colours and membrane roofs. A style without a stadium palette uses `other`.

### dev PR 13: water
- Vertices take the style's `shore_colour` at the bank and blend to the deep colour over `gradient_m` (30 m from the nearest bank or island edge). Narrow channels sit halfway between the two.
- A tiling ripple texture (`ripple`: 24 m, contrast 0.25) breaks up the flat surface. COLOR_0 is divided by the texture's mean, so the average colour stays the style's.
- All three keys are optional in the style schema.
