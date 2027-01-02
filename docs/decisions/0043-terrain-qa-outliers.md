# ADR 0043: Terrain QA counts points more than 1 m off the mesh apart (option B, dev issue 49)

- **Status:** accepted. The human chose option B on dev issue 49 (review dev issue 50, 2026-12-12): "proceed with option B (RMSE without points more than 1 m off, plus a separate limit on their share), after re-measuring the NZ products".
- **Date:** 2026-12-13
- **Changes:** the §6.4 terrain check (`terrain.qa`); ADR 0040 recorded the Zurich failure that led here.

## Problem

The L3 terrain mesh follows the DEM. Where the DEM leaves out built ground the LiDAR classifies as ground (Zurich: plazas, ramps and terraces over basements), a few points sit metres from the mesh. Squared, they dominate the RMSE: Zurich's mesh fits 99.5% of the ground points to about 0.1 m, yet its all-points RMSE was 0.195 m against the 0.15 m limit.

## Decision

- The RMSE and P95 limits (0.15 m, 0.35 m; unchanged) apply to the ground points within `terrain.qa.outlier_m` (1.0 m) of the mesh.
- The share of points beyond it has its own limit, `terrain.qa.outlier_share_max` = **0.01** (1%), and a new QA row `terrain.outliers`.
- The all-points RMSE and P95 stay in `terrain_qa.json`, and the five cells with the largest outlier share are listed, so a local failure is still visible.

## Evidence (re-measured 2026-12-13 from the published terrain meshes, same LiDAR points)

| AOI | Ground points | RMSE all (m) | RMSE ≤ 1 m (m) | P95 ≤ 1 m (m) | Share > 1 m | Worst cell share |
|---|---:|---:|---:|---:|---:|---:|
| Kaiapoi | 15.2 M | 0.060 | 0.060 | 0.123 | 0.0001% | 0.0% |
| Christchurch central | 245 M | 0.056 | 0.055 | 0.114 | 0.003% | 0.2% |
| Auckland central | 321 M | 0.082 | 0.080 | 0.160 | 0.015% | 1.1% |
| Zurich central | 47 M | 0.195 | 0.106 | 0.191 | 0.52% | 6.9% |

The NZ products are unchanged in effect: the RMSE drops by at most 2.4 mm. The 1% limit is about twice Zurich's share and 65 times Auckland's. A mesh that is wrong over a real area (a missing DEM tile, a misplaced geoid) moves far more than 1% of the points by more than 1 m, and still fails.

## Not chosen

- **A: a per-region RMSE limit.** It would hide the same failure in other cities.
- **C: keep Zurich unpublished.** The mesh is good; the metric was not.
