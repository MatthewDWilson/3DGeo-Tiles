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

## Results (first runs, 17 December 2026)

With WorldCover (ADR 0057) and the LCZ and forest-type sources (ADR 0058), at `algorithm_version` 6; the first run, without them, is in brackets. The agreement with the LCZ map is in ADR 0058.

| Site | Cells | Unknown cells (area) | Median confidence (cells) | Blocks | Median confidence (blocks) |
|---|---|---|---|---|---|
| Kaiapoi | 551 | 0.3% (6.4%) | 0.75 | 174 | 0.76 |
| Christchurch | 2,000 | 0.7% (0.9%) | 0.63 | 1,314 | 0.66 |
| Northland rural | 3,561 | **2.6% (42.9%)** | 1.00 (0.50) | 9 | 1.00 |
| Zurich | 518 | 0.8% | 0.46 | 615 | 0.46 |
| Luxembourg | 597 | 1.3% | 0.53 | 397 | 0.45 |

Contact sheets are in `docs/evidence/context/`.
- **Kaiapoi:** detached suburbs (`open_lowrise`) across most of the town, green and open land along the river in the east, sparser building in the north, and a few `large_lowrise` and `compact_lowrise` cells in the centre.
- **Christchurch:**
  - Hagley Park comes out as green and woodland, the CBD as compact mid- and low-rise, the suburbs as `open_lowrise`, and large low-rise along the rail corridor.
  - The big park block is labelled `sparse_built` (it has scattered buildings and covers many cells); the cells are right.
- **Zurich and Luxembourg:**
  - Dense centres are compact mid-rise, with open mid-rise around them.
  - Confidence is lower, because most cells sit between the compact and open classes. That is expected of a mixture, and the mixture is what workstream C uses.
- **High-rise threshold:** the first run labelled much of Zurich's old town `compact_highrise`, because high-rise started at 18 m. It now starts at 25–35 m (the LCZ definition: mid-rise is 3–9 storeys). `algorithm_version` is 2.
- **Northland rural:** 43% of the cells were unknown in the first run: pasture with no buildings, no trees and no land-use polygon in OSM, so nothing scored. WorldCover's grassland and cropland (B2, ADR 0057) brought this down to 2.6%.

## Consequences
- No change to any product, until workstream C conditions styles on the labels.
- **Later work:**
  - the global evidence (B2: WorldCover, CGLS forest type, LCZ; licences in #16) joins these cells as extra columns;
  - the CityStack spike (B3) is compared against these labels.
