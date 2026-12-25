# ADR 0015: M5 terrain details and deviations

- **Status:** Accepted (2026-12-10, M5)
- **Plan:** §5.3, §5.6, §6.4, §7 M5

## Decisions

1. **The DEM grid stays as LINZ delivers it; L3 nodes average four pixels.**
   - **The mismatch:** the source and prepared DEMs have pixel edges on whole metres. The §6.4 node grid puts L3 nodes on whole metres too, which is where cells start. So a bilinear sample at an L3 node averages the four pixels around it.
   - **Why not shift the DEM:** moving the DEM's pixel centres onto whole metres would make the same mesh. It would also blur the DEM that the later stages use (HAG, building ground), so `prepare` is unchanged.
   - **Consequence:** the L3 geometric error, measured against the 1 m DEM, includes this half-pixel smoothing. It comes out at median 0.34 m and max 0.75 m, not the "≤ 0.15 m" the plan expected.
   - **Not a QA threshold:** that 0.15 m is an expectation in §5.3, not a QA threshold. The QA test is the independent LiDAR check, which passes well: RMSE 0.060 m against 0.15 m, P95 0.123 m against 0.35 m.

2. **How the geometric error is measured.**
   - **Points:** the maximum |mesh − DEM| at the DEM pixel centres inside AOI ∩ cell. Areas clipped away do not count.
   - **Parent and child:** where a child's measured error exceeds its parent's, the parent is raised to match, because 3D Tiles needs parent ≥ child. No tile needed raising in the Kaiapoi build.
   - **Leaves:** a leaf keeps its measured value, never 0.

3. **The terrain layer root's geometric error is 1000, not 2× L0 (deviation from §5.3).**
   - **The problem:** the layer root has no content. A viewer stops refining at a tile once its screen-space error drops below the threshold (16 px). With 2× L0 = 12.3 m, CesiumJS stopped at the empty root beyond about 0.5 km and drew no terrain at all. The overview viewpoint was blank, yet it still reported "all tiles loaded".
   - **The fix:** the root now always refines. It takes the product root's error, 1000. The 2× L0 value is kept in the layer tileset's `extras.measured_root_error`.
   - **Regression guard:** the viewer test now asserts that each viewpoint selects at least one tile. M9 tunes all geometric errors from screenshots.

4. **Skirts.**
   - **Depth:** `max(1 m, 2 × measured error)`. The measured error bounds the real crack size better than pymartini's `max_error`.
   - **Placement:** skirts go only below triangle edges that lie on the cell boundary (tolerance 1 µm), never along the AOI boundary.
   - **Orientation:** walls face outward.

5. **Exact clip.**
   - **Method:** triangles inside the AOI are kept as they are. Boundary triangles are intersected with the AOI polygon, and the pieces are triangulated with earcut, with Z on the original triangle's plane.
   - **Clean-up:** unused vertices and degenerate triangles are dropped, and every triangle is made CCW.
   - **Check:** the stage fails if a tile's 2D area differs from AOI ∩ cell by more than 0.5%. The worst Kaiapoi tile differs by less than 0.001%.

6. **Texture.**
   - **Source and sizes:** `gdal.Warp` (cubic, overviews AUTO) from the prepared ortho mosaic, 1024 px for L0–L2 and 2048 px for L3.
   - **Masking:** neutral grey (128, 128, 120) outside the AOI and wherever the mosaic has no data.
   - **Encoding:** JPEG quality 85 (4:2:0), with a trilinear sampler, clamped to the edge.
   - **Size:** the largest GLB is 1.33 MB, well inside the 12 MB budget for L3.

7. **One feature per tile.** Each tile is one feature, `terrain:<tile id>`, with `source_provider=linz`, `source_record_id` set to the DEM source id, `lod=n/a` and `reconstruction_method="pymartini RTIN"`.

8. **QA computations.**
   - **LiDAR check:** class-2 points inside the AOI, against the L3 RTIN meshes (unclipped meshes are saved in `_mesh/`, and the clip does not change the surface). Residuals are mesh − point. RMSE and bias are computed exactly. P50/P95/P99 come from a 1 mm |residual| histogram and are reported as the upper bin edge.
   - **Anchor check:** the L3 mesh height at the anchor, converted to ellipsoidal height. The fixture test repeats it from the GLB vertices, and the viewer test from a CesiumJS depth pick.

9. **Ortho-on-terrain check: 20 road points (§7 M5), with a criterion the plan leaves open.**
   - **Selection:** Overture roads of class primary, secondary, tertiary or residential, excluding bridges and tunnels. Each road is clipped to the AOI shrunk by 30 m, and its longest piece must be at least 60 m. Twenty are sampled evenly by `feature_id`.
   - **Reading the texture:** the texture is read back from the GLBs. GLB positions go back to NZTM, and a fitted NZTM → UV map has a residual of 0.0005 texels.
   - **Estimator:** at each point, cross-road colour profiles are combined (median over 12 m of road). The road surface is the run of samples around the centreline whose colour stays near the centreline colour; it ends at a departure lasting at least 0.5 m, so painted lines do not end it. Its midpoint is compared with the Overture centreline.
   - **A first estimator that failed:** the profile's axis of symmetry failed on asymmetric streets, and its results are not used.
   - **Criterion:**
     - at least 18 of 20 points measurable;
     - median |offset| ≤ 1.0 m;
     - at least 18 within 2 m;
     - UV fit residual under 0.01 texel.

     OSM/Overture centrelines are themselves accurate to about 1–2 m. A point with no detectable edge (deep tree shadow) is n/a, and remains visible in the contact sheet for review.
   - **Kaiapoi result:**
     - 19 of 20 points measured;
     - median 0.44 m;
     - all 19 within 2 m;
     - maximum 1.81 m.

10. **The `tiles` stage is the product directory until M9.** It holds the root tileset, the layer tilesets and tiles (hard-linked from the mesh stages), a copy of the lock, attribution from the lock and a manifest. M9 adds the companion layer, the QA report, and the atomic publish to `build/<aoi>/<fp16>` with `latest.json`.

11. **Workers are spawned and die with their parent (supersedes ADR 0014 item 7).**
   - **The problem:** a build killed by SIGKILL mid-stage left `forkserver` workers orphaned and holding its output pipes. The new SIGKILL-resume test for `terrain` hung for 10 minutes because of it.
   - **The fix:** `Workspace.parallel_steps` now starts workers with `spawn`. That avoids forking after GDAL threads exist, and the workers are direct children. An initializer sets `PR_SET_PDEATHSIG = SIGKILL`.

12. **Dependency.** `matplotlib-base` is now declared. It was already in the lock as a transitive dependency; the lock change is a build-number bump. Its `TrapezoidMapTriFinder` samples the RTIN meshes at DEM pixels and LiDAR points. Its licence (PSF-based) is AGPL-compatible.

## Amendment (24 December 2026): the water layer root always refines too

- **The problem (hub #24):** with the §5.3 start value (60), the water layer root stopped refining beyond about 2 km. Far water tiles were not drawn, so the river showed the terrain's dark water bed in tile-shaped steps. From directly above, no water drew at all.
- **The change:** water lies on the terrain and must load wherever the terrain does, so its root now uses `ROOT_GEOMETRIC_ERROR`, as the terrain's does. Its tiles keep error 0.
- **Version:** water `algorithm_version` is 11, so cached water stages rebuild.
- **Evidence:** `docs/evidence/amazon/mamiraua-water-lod.jpg` (Mamirauá, before and after).
