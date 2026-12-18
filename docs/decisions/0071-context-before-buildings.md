# ADR 0071: The context layer runs before buildings, from footprints and nDSM heights

- **Status:** accepted (Phase 2 step 4, the first part of C1). The context layer is still analysis only, so no product changes. Conditioning styles on it comes next (C1, part 2).

## Context
- **Plan C1** conditions building styles on the context label of each building's place, and D1 does the same for vegetation.
- **The ordering problem:** the context stage (ADR 0055) read the outputs of the buildings and vegetation stages. Its upstream was prepare, features, terrain, buildings, transport, water and vegetation. So buildings and vegetation could not read the labels without a cycle.
- **What the labels actually use** (`labels.py`):
  - building coverage, median height and median footprint area;
  - land-use shares, road and water shares;
  - nDSM canopy cover;
  - WorldCover shares.
- **What they do not use:** tree counts, tree heights or the LoD2.2 share.
- **What it needs from buildings:** only heights. The features' footprints have an Overture height for 2,978 of 4,438 Tucson buildings, and those read low (median 3.9 m against 5.3 m built).

## Decisions
1. **Upstream:** the context stage now reads prepare, features, terrain, transport and water. Buildings and vegetation can therefore depend on it. Algorithm version 8.
2. **Footprints:** the building metrics come from the features' footprints (Polygon and MultiPolygon).
3. **Heights:** a footprint's height is the 95th percentile of the nDSM (prepared DSM − DEM) over its cells (`footprint_heights`, `FOOTPRINT_HEIGHT_PCT = 95`). It is NaN with fewer than three cells.
   - **Spike against the built heights** (same buildings):

     | | p50 | p90 | p95 | Overture `height_m` |
     |---|---|---|---|---|
     | Tucson (n = 3,974) | −1.15 m | −0.29 m | **−0.16 m (MAE 0.42)** | −1.46 m (n = 2,650) |
     | Christchurch (n = 22,197) | −1.03 m | −0.23 m | **−0.16 m (MAE 0.26)** | −0.04 m (MAE 3.0, n = 251) |
4. **Dropped metrics:** `tree_density_per_ha`, `tree_height_median_m` and `bldg_lod22_share`. No label uses them. Canopy cover and canopy height p90 still come from the nDSM.
5. **QA:** `context_qa.json` gains `footprint_heights`: the number of footprints, how many have a height, and the median.

## Results (19 December 2026; labels compared on the same units, the old metrics relabelled with today's rules)

| AOI | Cells unchanged | Blocks unchanged | Median height change | LCZ agreement, cells (label; label or runner-up) |
|---|---|---|---|---|
| Tucson | 97.7% | 96.5% | −0.13 m | 44.9 → 46.2%; 53.2 → 53.5% |
| Catalina Foothills | 97.5% | 95.9% | −0.40 m | 30.3 → 31.5%; 39.6 → 41.7% |
| Northland rural | 99.9% | 100% | −0.21 m | 72.9 → 72.9%; 76.8 → 76.9% |
| Christchurch | 95.8% | 95.3% | −0.12 m | 61.3 → 61.1%; 71.5 → 71.1% |
| Kaiapoi | 97.3% | 97.1% | −0.35 m | 73.4 → 72.0%; 84.9 → 84.5% |
| Zurich | 83.8% | 82.1% | −3.44 m | 58.0 → 62.4%; 70.8 → 72.9% |
| Luxembourg | 87.6% | 88.2% | −0.60 m | 53.5 → 55.6%; 64.7 → 66.8% |

- **Most changes** are between neighbouring labels at a threshold, for example `open_midrise` ↔ `open_lowrise` or `large_lowrise`.
- **Zurich:** the old heights were swissBUILDINGS3D's `height_m`, which is the roof top minus the building's lowest base point (median 20.3 m). On sloping streets that includes the exposed basement. The roof top above the local ground has a median of 17.4 m, and the nDSM p95 is 16.7 m.
  - The official footprints were also larger (roof outlines): median 233 against 204 m².
  - So 38 cells move from `compact_midrise` to `open_midrise`, and 13 from `compact_highrise` to `compact_midrise`. Agreement with the LCZ map improves (blocks: 45.4 → 52.8%).
- **Run time** (`analyze-context`, stages cached): 41 s (Northland) to 321 s (Christchurch, 24,593 footprints).

## Consequences
- **Next step:** the buildings stage (C1) and the vegetation stage (D1) can add `context` to their upstream and read each feature's label.
- **Heights are now measured the same way everywhere:** above the local ground, the same for official, roofer and fallback buildings.
- **Footprints:** the features' footprints include buildings that the buildings stage later drops (Tucson: 4,438 against 3,976 built). Coverage counts them all.
- **The stage needs the prepared DEM and DSM,** as it did before. A footprint over a gap in them has no height and does not count in its unit's median.
