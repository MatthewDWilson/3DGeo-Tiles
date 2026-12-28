# ADR 0145: partial LiDAR, a national source where it covers and the global fallback elsewhere

- **Status:** proposed (Phase 2; the owner, hub #65, 28 December 2026: "implement it as an interim before we test the catalogue")
- **Date:** 28 December 2026

## Context

A build takes one source per height role (`dem`, `dsm`, `lidar`), and that source must
cover the AOI (`entry_by_role` raises on two; the coverage gate drops a source that
covers too little). A site where national LiDAR covers only part of the area, such as
the Basel test site of ADR 0144 (swissSURFACE3D in Basel-Stadt, nothing national in
Huningue or Weil), must today use global sources everywhere. The owner asked (hub #65,
01:12Z):

> the fallback should be Swiss lidar plus fallback to global elsewhere, with a defined
> vertical datum as the sources are likely different. This would also handle cases where
> the catalogue is missing sources.

Heights are also never converted today: every source is read as if it were in the
region's vertical datum, which holds for every site so far because each used one
country's data.

## Decision

1. **Several sources per height role, in order.** A profile may list an observed
   source and a modelled one (ADR 0097) for `dem`, `dsm` and `lidar`. The observed one
   is used wherever it has data, and the modelled one is the fallback, which must cover
   the AOI.
2. **Each source's real footprint,** taken from its data in the prepare stage (see the
   spikes). The profile lowers a partial source's `min_coverage` (Basel's swisstopo
   entries), and the fallback must cover the AOI.
3. **One vertical datum per build.** The region names it (`vertical_crs`). A source
   whose `vertical_crs` differs is converted with PROJ (the compound CRS of the source
   to that of the region, with the grids in `$THREEDGEO_DATA_DIR/proj`):
   - rasters through `gdal.Warp` with compound source and target CRS;
   - points through PDAL's `filters.reprojection` with the same pair.

   A conversion that PROJ can only do without its grid (a "ballpark" operation) stops
   the build. The manifest records, per source, the datum and the operation used.
   Checked for Basel: LN02 (EPSG:5728) to EGM2008 (EPSG:3855) via CHGeo2004 gives
   −0.50 m near the Rhine.
4. **The mosaic.**
   - **DEM and DSM:** each source is warped onto the build's grid in its priority
     order. A cell takes the first source with data, and across a seam strip
     (`prepare.seam_blend_m`, 50 m) the two are blended linearly by distance from
     the footprint edge, so the ground does not step.
   - **Points:** the national tiles are used where they have points, reprojected
     into the build's CRS and datum (`filters.reprojection`, probed in each worker).
     The modelled points are kept only outside the observed footprint, which is the
     observed DEM's data, so no surface is counted twice.
5. **Per feature, by where it stands.** A building or tree is "observed" when its
   footprint lies inside an observed source's footprint, and "modelled" otherwise:
   - observed buildings go through roofer as now;
   - modelled buildings take the `unobserved` path (with a pack, its template;
     ADR 0115);
   - `height_source` (`lidar…` or `model`) and the provenance (ADR 0108) follow the
     same split, replacing today's lock-wide `is_modelled`.

   A building across the seam goes by the larger share of its footprint.
6. **QA at the seam.** The prepare stage samples both DEMs along the footprint edge
   inside the AOI and reports the median and the 95th-percentile difference. A median
   step over 5 m fails the build as a probable datum error, unless the profile raises
   `prepare.seam_max_step_m` with a stated reason.

   **Why 5 m, not the 1 m first proposed.** Two checks share the job:
   - **The probe catches small datum errors.** Each conversion is probed against
     PROJ's grid in every process (tolerance 2 cm), so a dropped or wrong shift of any
     size stops the build before the seam is measured.
   - **The seam check catches gross ones.** It is there for a source in the wrong
     height system altogether, such as ellipsoidal heights read as geoid heights, where
     the error is the geoid height: tens of metres (49 m at Basel).
   - **Evidence from Basel.** The first build stopped at 47.97 m because GLO-30 lost
     its geoid height (fixed: same-datum sources are warped horizontally only). With
     the fix, the remaining median step between swissALTI3D (0.5 m LiDAR) and the
     GLO-30-based model terrain was 1.42 m, the real bias of a 30 m surface model. That
     is within what the 50 m blend smooths, and a 1 m limit would stop every such site.
7. **The catalogue later.** `--official-sources` (ADR 0141) will write such multi-source
   profiles by itself. Until then they are written by hand, and Basel is the first.

## Spikes (28 December 2026)

- **GDAL drops the vertical step without the grid on its path.** A 250 m raster in
  LV95 + LN02, warped to UTM 32N + EGM2008, came out at 250.000 m with only pyproj's
  search path set, and at 249.495 m after `osr.SetPROJSearchPaths` named our grid
  directory. PDAL's `filters.reprojection` behaves the same (249.497 m with the path).
  So each converting process sets the path (`prepare.vertical.use_grids`), and the
  result is compared with pyproj's grid shift at a point (`check_shift`, 2 cm
  tolerance).
- **The prepare stage never reprojected points.** Every LiDAR source so far was in its
  region's CRS. The Swiss tiles are in LV95, so the pipeline gains
  `filters.reprojection` before the crop.
- **Source order without a lock change:** observed sources come before modelled ones
  (`version.modelled`, ADR 0097). Each footprint is taken from the data itself: the
  valid cells of a warped raster, and the bounds of the point tiles. The lock stays as
  it is.

## Basel, the test

The `ch-basel-tripoint` profile adds `swisstopo.swisssurface3d` (points), with
`swisstopo.swissalti3d` and `swisstopo.swisssurface3d_raster`, ahead of the modelled
sources. Region `ch-utm32` stays (EGM2008), so the Swiss heights are converted. The
expected results:
- Basel-Stadt's buildings become roofer LoD2;
- Huningue and Weil keep their pack templates;
- the seam step is under 1 m after the conversion.

## Consequences

- `entry_by_role` gains a form that returns the ordered list. The stages that read one
  height source (prepare, terrain, buildings, vegetation) read the mosaic instead,
  which is still one raster and one set of tiles.
- Sites with one source are unchanged: one source, its own datum, no seam. Their
  fingerprints stay the same unless a conversion now applies, and none does, since each
  existing region uses its sources' datum.
- The swisstopo adapters must resolve in a UTM region as well as in LV95: they search
  by CRS84 box already, and the conversion handles the rest.
