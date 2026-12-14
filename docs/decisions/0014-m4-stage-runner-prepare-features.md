# ADR 0014: M4 details the plan leaves open (stage runner, prepare, features)

- **Status:** Accepted (2026-12-10, M4)
- **Plan:** §5.5, §5.6, §5.8, §6.2, §6.3, §7 M4

## Decisions

1. **Resumable stages: a deterministic partial directory, not `.tmp-<uuid>`.** §5.8 says stages
   write to `.tmp-<uuid>` and rename on success. That makes a whole stage atomic, but a kill
   mid-`prepare` would redo every finished step. The M4 restart test expects only the incomplete
   part to rerun. So each stage writes to `work/<aoi>/<stage>/.partial-<fp16>/`, and every
   finished step (DEM, DSM, ortho, footprints, each LiDAR tile) is recorded in `_steps/`. Each
   step's outputs are written to a temporary name and renamed. The rerun reuses the partial
   directory and skips recorded steps. Because the directory name is deterministic, an
   exclusive `flock` on `work/<aoi>/<stage>/.lock` stops two runs from sharing it. On success the
   directory is renamed to `<fp16>/` with `_stage.json`, so a finished stage stays atomic as
   §5.8 intends.
2. **Fingerprint inputs.** These are as §5.8 lists, plus the AOI sha256 and halo. Lock entries
   go in without `retrieved_at`, so re-resolving the same versions invalidates nothing. A
   `runtime` section in `pipeline.yml` (worker count) is not fingerprinted: it changes how a run
   executes, never what it produces.
3. **Stage dependencies.** `features` has no upstream stage: it needs only the Overture lock
   entries, so changes to `prepare` do not invalidate it. `prepare` reads the Overture footprints
   itself for the reclassification overlay (made valid, polygon parts, AOI plus halo, +0.5 m),
   rather than depending on `features`. This keeps the §5.8 stage order.
4. **Elevation sources are read from the raw cache.** `acquire` already downloaded and verified
   the DEM/DSM COGs, so `prepare` warps the cached files. It falls back to `/vsicurl/` (with the
   §5.7 GDAL options) only for assets that were not downloaded; the imagery is read that way.
5. **Extents.** DEM/DSM: AOI plus halo plus a 256 m pad, rounded outward to whole metres. Ortho:
   AOI plus halo, rounded outward to 4 m (a whole number of 0.16 m pixels). The imagery items
   were selected for the AOI plus halo only, so a larger ortho extent would be mostly empty.
6. **Ortho.** A 3-band `BuildVRT` mosaic drops the RGBA alpha (ADR 0013). `gdal.Warp` (cubic,
   `-ovr AUTO`) then writes a JPEG COG (quality 85, internal overviews). GDAL's network
   statistics give the bytes actually downloaded, which are logged and stored in `_stage.json`.
   A unit test serves a synthetic 0.04 m COG over local HTTP and checks that a 0.16 m mosaic
   reads under 25% of the file. It reads about 4%.
7. **LiDAR.** Each tile is cropped to the AOI plus halo. `HeightAboveGround` (float32, from the
   prepared DEM) is kept as an extra dimension for the building and vegetation stages. The
   header and VLRs are forwarded, so the output is deterministic. Before/after histograms are
   counted inside the AOI and over the whole crop. Workers use a `forkserver` pool: forking
   after GDAL has started threads can deadlock.
8. **Canonical features.**
   - **Kept features:** those whose geometry intersects the AOI plus halo. Rows are sorted by
     `feature_id` (§5.5).
   - **Geometry repair:** applied only to invalid geometries (`repaired` records it), keeping
     the parts that match the class.
   - **Small buildings:** dropped when under 4 m², measured after repair, and listed with their
     area in `drops.json`.
   - **Transport `feature_type`:** the Overture subtype (`road`, `rail`). Every segment keeps
     the §5.5 `road:overture:<id>` prefix.
   - **Water:** keeps both polygons and lines (streams, drains), with `geometry_kind`.
   - **GeoParquet metadata (1.1, EPSG:2193 PROJJSON):** written by our code, so the files hold
     no library version strings and are byte-identical between runs.
   - **Not yet filled:** the §5.6 companion-only columns (`tile_ids`, heights, style) are filled
     by later stages; the canonical files carry the source-side columns.

> **Note (2026-12-14):** two details differ in the code. (1) Item 7: the LiDAR workers (and every other `Workspace.parallel_steps` pool) use the `spawn` start method, not `forkserver`, for the same reason (no fork after GDAL threads), as direct children that die with the build (`pipeline/runner.py:parallel_steps`, `die_with_parent`). (2) Item 1: the DEM, DSM, ortho and footprints are written through `atomic_output` (temporary name, then rename), but PDAL writes each LiDAR tile directly to its final name (`prepare/lidar.py:pipeline_stages`). Only the step record in `_steps/` is atomic for those; a tile left half-written by a kill has no record, so the rerun runs that step again and overwrites it (see the code).
