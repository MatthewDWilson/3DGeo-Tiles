# ADR 0058: Local Climate Zones and forest type for the context layer

- **Status:** accepted. The human approved both sources in Decisions batch 1 (#16: P2-5 for CGLS-LC100, P2-6 for LCZ). This ADR records the implementation choices (Phase 2 plan, workstream B2).
- **Amended by [ADR 0072](0072-context-rules.md):** the context labels now set building styles, so products credit these sources (and WorldCover) on the buildings layer.

## Context
- **The two sources** (both CC BY 4.0, checked at the source 2026-12-17):
  - the **Global LCZ map v3.0.0** (Demuzere et al., Zenodo record 8419340);
  - the **CGLS-LC100 Collection 3** forest-type layer for epoch 2019 (V3.0.1, Zenodo record 3939050).
- **Their form:** each is one global GeoTIFF of 1.0–1.8 GB, at about 100 m, internally tiled 256×256. A window read for a 5 km² AOI over HTTP ranges takes about 7 s, measured.

## Decisions
1. **A new adapter, `zenodo_cog`.**
   - **Resolve:** records the Zenodo record, DOI, version, file name, and Zenodo's own checksum and size. These identify the source version, and the CRS84 window of the AOI plus halo.
   - **Acquire:** reads that window, snapped to the source grid and padded by two pixels, and writes it as a deflate GeoTIFF extract under the raw cache. The lock records the extract's sha256.
   - **Reproducibility:** deleting an extract and re-acquiring with `--lock` gave the same sha256.
2. **The descriptors:**
   - `demuzere.lcz_v3`, role `lcz_grid`, file `lcz_filter_v3.tif` (the morphologically filtered map the authors recommend);
   - `copernicus.cgls_lc100_forest_type_2019`, role `forest_type_grid`.
   - Both are optional and in every profile, and no product credits them.
   - Adding them to an existing lock uses `acquire --only` (ADR 0057).
3. **Metrics:** per unit, the share of each LCZ class (`lcz_<1..10|A..G>_share`) and of each forest type (`forest_<type>_share`: unknown, evergreen and deciduous needle- and broadleaf, mixed). Each has a `*_nodata_share`.
   - They use the same code as WorldCover (`class_shares`): nearest resampling onto a 10 m grid in the region's CRS.
4. **LCZ is a check, not an input** (plan §4.2). The labels do not use it.
   - **The check:** `context_qa.json` and the report give how often each unit's label, or the label and runner-up, is consistent with its majority LCZ, plus the most common label/LCZ pairs.
   - **Consistent means:** `LCZ_LABELS` maps each LCZ class to the labels consistent with it. Some LCZ classes are broader than ours:
     - **B (scattered trees)** also fits pasture with shelter belts (`agricultural`) and parks (`green_open`);
     - **9 (sparsely built)** also fits the edges of `open_lowrise`.
5. **Forest type is recorded for workstream C** (tree species by region and forest type). Nothing uses it yet.
6. **Attribution:** `context_qa.json` and the report list every global source used, with its licence and attribution. The CGLS attribution states that the data was modified, as the Copernicus terms require.
7. `ContextStage.algorithm_version` is 6.

## Results (17 December 2026; cells, label / label or runner-up)
| Site | LCZ agreement, cells | Blocks | Most common disagreement |
|---|---|---|---|
| Kaiapoi | 74% / 85% | 59% / 69% | `sparse_built` where LCZ says 6 (34 cells) |
| Christchurch | 61% / 72% | 31% / 39% | `open_lowrise` where LCZ says 8, large low-rise (203 cells) |
| Northland rural | 73% / 79% | 78% / 89% | `water` where LCZ says D, low plants (113 cells; probably tidal flats in the harbour) |
| Zurich | 58% / 71% | 45% / 57% | `open_midrise` where LCZ says 2, compact mid-rise (58 cells) |
| Luxembourg | 53% / 65% | 39% / 49% | `woodland` where LCZ says 5, open mid-rise (51 cells) |

- **Where the two agree:** the labels match the LCZ map in about three cells out of four when the runner-up is counted.
- **Where they differ:**
  - The disagreements are mostly between neighbouring classes: compact versus open mid-rise in Zurich, and LCZ 8 over Christchurch's suburbs. There the 100 m LCZ map is coarser than our LiDAR building metrics.
  - In Luxembourg, the valleys are wooded where LCZ smooths them into open mid-rise.
- **Blocks:** they agree less, because a large block holds several LCZ cells.
- These are the numbers to compare against when the labels change.

## Consequences
- **Downloads:** two small window extracts per site (0.5–1.1 KB each for the five sites).
- **Köppen–Geiger:** if its licence is confirmed (P2-12), it can use the same adapter.
