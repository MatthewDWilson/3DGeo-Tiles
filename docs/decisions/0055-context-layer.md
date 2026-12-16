# ADR 0055: the context layer (analysis only)

- **Status:** accepted for development (Phase 2 plan, workstream B1; the plan's §7 decisions are in Decisions batch 1, #16). It changes no product, style or geometry, so this is the agent's own design choice (CLAUDE.md).
- **Context:** the external review of v0.1.0 found that styles follow a building's class (almost always `other`) and a tree's height band, with no idea of the surroundings. Phase 2 first adds a context layer that describes each place, then conditions styles on it (workstream C). This ADR covers the first step: computing and reviewing the context.

## Decisions
1. **A stage outside the product.**
   - `three_dgeo_tiles/context/` is run by `3dgeo-tiles analyze-context --aoi … [--profile …]`.
   - That command runs only the stages the layer reads (prepare to vegetation; those already built are skipped), then the `context` stage, and copies the outputs to `$THREEDGEO_DATA_DIR/context/<aoi>/<fp16>/`.
   - It is not in `default_pipeline()`, so no product or fingerprint changes until workstream C uses it.
2. **Two kinds of analysis unit.**
   - **Cells:** 100 m, aligned to the tiling grid's origin and clipped to the AOI. Cells under a quarter of their full area are left out.
   - **Street blocks:** the AOI cut by the street network. These are centrelines, with footways, paths, cycleways, steps, tracks and pedestrian ways left out; blocks under 500 m² are dropped.
   - Cells compare across sites; blocks follow how places are actually divided.
3. **Raw metrics (per unit):**
   - **Buildings:** coverage, count and density, median and 90th-percentile height, median footprint, volume per m², share attached to a neighbour within 0.5 m, LoD2.2 share.
   - **Trees:** density, median height.
   - **Canopy:** cover, and 90th-percentile height from the nDSM above 2 m outside footprints.
   - **Surface:** median slope; share of each OSM/Overture land group (residential, commercial, industrial, civic, green, agricultural, natural); road and water share; impervious share.
   - **Missing data:** the share of missing LiDAR.
   - Normalised metrics: each metric's percentile rank within the AOI (`*_pct`), so units can be compared within a site. The raw values stay for comparison across sites.
4. **Labels as a probability mixture.**
   - **The labels:** 12 generic contexts, close to the Local Climate Zone families but our own:
     - compact high-, mid- and low-rise;
     - open mid- and low-rise;
     - large low-rise;
     - sparse built;
     - green open;
     - woodland;
     - agricultural;
     - water;
     - paved open.
   - **Membership:** each label's score is a product of soft linear ramps over the raw metrics; there are no hard thresholds. The mixture is the scores normalised to 1.
   - **Unknown:** a unit whose scores sum to under 0.05.
   - **Confidence:** the top probability's margin over the second, times one minus the missing-LiDAR share.
   - Regional differences (what open low-rise looks like in Kaiapoi or Zurich) belong to the style profiles (workstream C), not to the labels.
5. **Outputs for GIS review (P2-R2):**
   - `context_cells` and `context_blocks`, as GeoParquet and GeoPackage in the region's CRS;
   - a Markdown report (labels by area, confidence, median metrics per label);
   - a contact sheet PNG (label maps, confidence, four metric maps);
   - `context_qa.json`.

## Results (first run)
- **Kaiapoi:** 551 cells and 174 blocks in 15 s; median confidence 0.76; unknown 6.4% of the cell area.
- **What the map shows:** detached suburbs (`open_lowrise`) across most of the town, green and open land along the river in the east, sparser building in the north, and a few `large_lowrise` (supermarkets, schools) and `compact_lowrise` cells in the centre.

## Consequences
- No change to any product, until workstream C conditions styles on the labels.
- **Later work:**
  - the global evidence (B2: WorldCover, CGLS forest type, LCZ; licences in #16) joins these cells as extra columns;
  - the CityStack spike (B3) is compared against these labels.
