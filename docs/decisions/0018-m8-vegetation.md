# ADR 0018: M8 vegetation: detection details, ownership, archetypes and seeds

- **Status:** Accepted (2026-12-10, M8)
- **Plan:** §5.2, §5.3, §5.5, §5.10, §6.8, §7 M8

## Decisions

1. **Classes 3–5 are used; the class-1 fallback is not needed.** The AOI has 2.79 M low, 2.07 M medium and 1.04 M high vegetation points (M4 histogram), so §6.8 step 1's first branch applies. The fallback is not implemented. A region without classes 3–5 would need it (backlog).
2. **Height above ground comes from the bilinear 1 m DEM** at each point. The CHM is the per-cell maximum at 0.5 m, then Gaussian-smoothed (σ = 1 cell), as §6.8 says.
3. **The height-dependent window is applied after `peak_local_max`.**
   - `peak_local_max` takes a single window. Candidates come from it with a 1.5 m minimum distance and a 3 m threshold.
   - They are then visited from the highest down (ties broken by row, then column). A top is kept only if it is the highest point, and the only kept top, within a circle of radius 1.5 m + 0.1 h.
   - This gives §6.8 step 3 exactly and is deterministic.
4. **Crowns and heights.**
   - Watershed on the inverted smoothed CHM, masked where it is above 2 m, with one marker per top.
   - A tree's height is the **raw** CHM maximum inside its crown, so the smoothing does not lower tree tops. Its crown radius is that of the circle with the crown's area, and its trunk sits at the top's cell centre.
   - Crowns under 4 m² are dropped as trees, and their cells count towards canopy patches.
5. **Batches and ownership (§5.2).**
   - The CHM is built per L2 cell with a 15 m margin, so crowns crossing cell edges are segmented whole.
   - A tree is kept only by the L2 cell whose core contains its trunk, and only if the trunk lies in the AOI. It goes in the L3 tile containing the trunk.
   - Canopy patches are clipped to the cell core and the AOI, then cut along L3 cells. They are numbered per L3 cell by centroid, giving `canopy:<lidar>:<tile id>:<n>` (§5.5).
6. **Placement on the rendered terrain.**
   - Trunks start 0.3 m below the lower of the DEM and the rendered L3 terrain at the trunk, so no tree floats.
   - Tree tops are at DEM + height.
   - Canopy patches start 0.3 m below the lowest terrain sample inside them and reach the median DEM + their P90 height.
7. **Archetypes are generated in code.**
   - There are three kinds, each a lathed, closed, outward-wound mesh at two detail levels: `round_broadleaf` (an ellipsoid crown), `conifer` (one cone at low detail, two stacked at high) and `columnar` (a narrow ellipsoid).
   - Detail is `high` for trees of 8 m and over.
   - Trunks have a radius of 8% of the crown radius, at least 0.12 m.
   - Canopy patches are walls to 85% of the height, under a cap that rises with a sine profile within 1.5 m of the edge, so they look rounded.
8. **Style inputs live in config until the M9 style profile.**
   - Archetype weights by height band (< 6 m, 6–15 m, ≥ 15 m), the crown palette (5 greens), and the trunk and canopy colours are in `config/pipeline.yml` → `vegetation`.
   - Choices use the §5.10 seed, `sha256("<feature_id>|default@0.0.0|0")`, with PCG64, and are recorded in `style_seed` and `style_choices`. M9 replaces `default@0.0.0` with the real profile, which changes the choices, as intended.
9. **Metadata.**
   - Trees: `feature_type` is `tree`, `class` is the archetype, `height_source` is `lidar_percentile` (the CHM maximum, i.e. P100), `height_confidence` is 0.8 and `synthetic_appearance` is 1.
   - Canopy patches: `feature_type` is `canopy`, with their P90 height.
   - Companion: trees have trunk points and patches polygons, with `ground_elev_m`, `base_elev_m`, `top_elev_m`, `crown_radius_m` and `crown_area_m2`. `surface_elev_at_point_m` is the tree top, aimed at by the viewer pick test.
10. **Picking without instancing (§6.8 step 5).** Trees are merged per L3 tile, and each tree's vertices carry its own `_FEATURE_ID_0`. `EXT_mesh_gpu_instancing` stays an M10 optimisation.

## Consequences

- **Viewer test time:** at 98 L3 vegetation tiles, the full-product viewer suite takes about 16 min (it was 9.5 min). This is acceptable for the milestone exit; CI runs the viewer suite on the skeleton product.
- **Tree positions follow the 2020–2025 LiDAR,** not the 2025 ortho, so trees felled or planted since then show up as mismatches against the ortho.
- **No ground truth exists in the POC** (§6.8 step 6). Detection is checked on synthetic data (recall ≥ 0.9, at most 10% extra tops) and by screenshot review.

> **Note (2026-12-14):** item 8 was superseded by the M9 style profile (ADR 0019). The archetype weights, crown palettes (also `crown_palette_by_archetype`) and trunk and canopy colours are now in the style's `tree` section (`styles/*.json`), not in `config/pipeline.yml`. Item 7 also no longer lists every kind: a fourth archetype, `mangrove`, overrides the drawn kind inside mangrove land polygons (ADR 0047). See the code (`vegetation/archetypes.py:KINDS`, `vegetation/stage.py`).
