# ADR 0017: M7 transport and water: drape against the rendered terrain, skips and gaps

- **Status:** Accepted (2026-12-10, M7)
- **Plan:** §5.2, §5.3, §5.5, §5.10, §6.7, §7 M7

## Decisions

1. **Roads are draped against the terrain that is actually drawn, not the DEM alone (deviation from §6.7 step 6).**
   - **Problem:** §6.7 sets Z = bilinear DEM + 0.15 m. The rendered L3 terrain is an RTIN mesh with up to 0.15 m measured error, sampled from 257 nodes per 256 m cell, so it rises above the 1 m DEM in places: by up to 0.44 m, with a P99 of 0.13 m, on the road surfaces of the AOI.
   - **Measured:** with the plan's drape, 2.5% of the 0.5 m clearance samples were less than 0.05 m above the rendered terrain, and the road went below it by up to 0.16 m. Even a pointwise DEM + 0.15 m left 0.4% of the road underground. At street level that would be z-fighting, failing the M7 exit.
   - **Rule:**
     - Each road vertex starts at max(bilinear DEM, L3 terrain) + 0.15 m.
     - Up to three lift passes then probe the terrain at every triangle's centroid and edge midpoints. A triangle less than 0.15 m above it at a probe has its three vertices raised by the shortfall.
     - Where there is no terrain mesh, the DEM alone is used.
   - **Result (full AOI):** over 2.31 M samples on a 0.5 m grid, the clearance is at least 0.048 m with P01 0.15 m, and no sample is below 0.05 m. Every road vertex is at least DEM + 0.15 m, which the fixture test checks.
   - **Consequence:** roads follow the rendered surface, so a terrain change (for example its `max_error`) changes the transport fingerprint. Transport already lists `terrain` upstream.
2. **Interior Steiner points come from cutting the polygon along a fixed 3 m grid.** `shapely.constrained_delaunay_triangles` accepts no extra points. Each surface is therefore cut along a 3 m grid aligned to the CRS origin, and every piece is densified (2 m) and triangulated. Vertices are merged at 1 mm and re-indexed. Every grid node inside the polygon becomes a vertex, and no triangle spans more than one grid square. This is §6.7 steps 4–5 in a form the library supports.
3. **Water is level, but never under the rendered terrain (deviation from "flat" in §6.7).**
   - **Problem:** a flat surface at the §6.7 level was hidden by the rendered terrain over **35%** of the water area.
     - The three Kaiapoi River polygons have class-9 levels and were 11–26% hidden, mostly by bank strips inside the polygons.
     - The seven polygons on the DEM P5 fallback were 52–95% hidden: the Cam River, an unnamed river, four dry basins and a pool. Over water the LiDAR DEM is interpolated, so its 5th percentile lies below almost all of it.
   - **Rule:**
     - The water surface is max(level, L3 terrain) + 0.05 m, on the same 3 m grid with the same lift pass as roads. It is exactly flat at level + 0.05 m wherever the terrain is below the level, and follows the terrain only where the terrain would otherwise cover the water.
     - All water normals point straight up, so the water shades as a level surface even where its mesh follows the terrain. Without this, the draped parts showed facets and a bright patch in `river-cam`.
   - **Recorded:** the level and its source (`lidar_class9_median` or `dem_p5`) stay as §6.7 defines them. The companion adds `water_level_m`, `level_source`, `class9_points`, `confidence_level` (0.8 and 0.4), `terrain_above_share` and `draped_vertex_share`. The GLB `height_confidence` carries the level confidence.
4. **Skipped segments (§6.7 step 7).**
   - Segments with a non-zero `level` are skipped: 30 at level 1 and 3 at level −1. So are segments flagged `is_bridge` or `is_tunnel` (none outside those levels) and subtypes `rail` (1) and `water`.
   - Each skip is listed in `transport_qa.json` → `skipped_ids`.
   - Roads therefore have gaps where they cross the rivers on bridges. The ortho shows the deck there. Bridges and tunnels are backlog.
5. **Road widths and colours come from `config/pipeline.yml` until the style profile exists (M9).**
   - Overture has no `width_m` in the AOI, so widths come from class, using the §5.10 defaults; `unknown` gets 4 m. Placement priority follows the road hierarchy.
   - Colours are per class, with an unpaved colour for `road_surface` in {unpaved, gravel, dirt, ground, compacted, sand, grass}.
   - Water colour `#3d5f73` at alpha 0.85, with roughness 0.2.
   - All of these move to `styles/default.json` in M9 (`road.width_by_class`, `road.surface_by_class`, `water.colour`, `water.alpha`), and `synthetic_appearance` is 1 for both layers.
6. **Water lines are not meshed; uncovered ones are recorded as gaps.**
   - Overture maps streams, ditches and drains as centrelines, and §6.7 meshes polygons only. Every line in the AOI is listed in `water_qa.json` → `gaps`, with the length not within 3 m of a water polygon.
   - **AOI:** 18 lines, 14 of them partly or wholly uncovered (1,057 m), all unnamed drains, ditches and streams.
   - **LiDAR check:** 332 of 23,510 class-9 points in the AOI (1.4%) lie more than 3 m from any water polygon, so Overture's polygons cover the water the LiDAR sees.
   - The Kaiapoi River and the Cam River / Ruataniwha are both present as polygons. The concave-hull fallback from class-9 points stays in M10, as the plan says.
7. **Intermittent water is kept.**
   - Four stormwater basins are `is_intermittent` and dry in the 2025 ortho. They still get a water surface, because the exit criterion asks for water wherever Overture provides it.
   - `is_intermittent` is in the companion, and the style can treat these basins differently in M9.
8. **Companion columns.**
   - **Transport:** one row per road with the merged surface polygon (EPSG:2193), the `tile_ids` of every L2 tile holding a piece, `surface_elev_at_point_m` (the draped height at the representative point, used by the viewer pick test), `width_m`, `road_surface`, `subtype` and `area_m2`.
   - **Water:** the same, plus the level columns above.

## Consequences

- **Determinism:** two clean fixture builds produce byte-identical transport and water GLBs and tilesets (tested). A full-AOI rebuild reproduced the same stage fingerprints.
- **Ordering:** the road non-overlap order is (class priority, feature_id), so adding or reclassifying one road can change its neighbours' shapes at junctions.
- **Overlap:** the non-overlap invariant holds exactly on the AOI (`overlap_rel` 0.0) and is tested on a synthetic street grid.

## Amendment: the level of a body with few water points (register row 63, 31 December 2026)

**The fault.** A water body's level is the median of the LiDAR water points in it, from 20 points on. The basin at the mouth of Basel's harbour has 208 points on 18,891 m². They gave 245.04 m, while the Rhine and the two harbour basins it touches lie at 244.09 to 244.14 m. The basin stood 0.9 m above the water around it, with a dark line along the edge.

**The decision** (`water/levels.py`, `water.connected_level`): a body with fewer than 0.05 points per m² takes the level of the water it touches, if it touches at least two bodies that have at least 0.05 and whose levels agree with each other within 0.2 m. Otherwise it keeps its own level, and QA lists it (`connected_level.kept_own`). How far its own level is from theirs doesn't matter.

**The evidence**, points per m² of the bodies with a LiDAR level that touch other water:

| | Points per m² |
|---|---|
| Basel, the faulty basin | 0.011 |
| Zurich, a river between two weirs | 0.011 |
| All others (Basel, Christchurch, Kaiapoi, Luxembourg, Northland rural, Zurich; Auckland's Lighter Basin) | 0.137 to 12.2 |

- **Why the bodies must agree:** at Zurich the water on one side is 1.3 m higher and on the other 1.0 m lower. Its own 144 points put it between them, which is right.
- **Why two bodies:** one alone confirms nothing. It may lie above a weir or a rapid, and white water returns few points. No body with few points touches exactly one other at the cached sites, so this costs nothing there. Those sites include the weirs at Zurich and the steep river at Franz Josef.
- **Why not where the ground model gives the level:** at Basel a canal lies 7 m above the river that it touches. It has no water points, and taking the river's level would be wrong.
- **What the surface looks like at Basel:** the ground model is flat over the whole harbour at 244.26 m, a little above the LiDAR level. The Rhine and both basins are draped on it, and now so is this one, at the same height.
- **Not helped:** a body with too few points for any LiDAR level, and one that touches only bodies with few points.
- **The limit:** each body still has one level. Where a long river is mapped in parts, they can meet with a step: 2.95 m between two parts of the Avon at Christchurch.
