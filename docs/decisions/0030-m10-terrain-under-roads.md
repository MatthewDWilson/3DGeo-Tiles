# ADR 0030: Coarse terrain is lowered under roads and water

- **Status:** accepted.
- **Date:** 2026-12-11
- **Context:** found with the Christchurch product (dev PR 27). Its viewer pick test failed: at 120 m straight down, the pick on a road returned the terrain instead.
  - **Cause:** roads and water are draped on the leaf (L3) terrain (ADR 0017). The viewer, however, shows coarser terrain until the leaf is needed by the SSE rule. With measured L2 errors of about 0.8–0.9 m and SSE 16 (ADR 0019), L2 terrain stays on screen until the camera is about 40 m away, and L2 can lie above a road draped on L3.
  - **Measured on the road vertices of both products:**

    | | Kaiapoi | Christchurch |
    |---|---|---|
    | L2 terrain above the road | 13.4% of vertices (P99 0.22 m, max 0.49 m) | 19.8% (P99 0.26 m, max 0.83 m) |
    | L1 terrain above the road | 27.7% (P99 0.80 m, max 1.57 m) | – |

  - **What it looks like:** at mid distance, terrain patches cut through the roads, and road edges are ragged (see the screenshots). Kaiapoi's pick test passed only because its sample points missed these spots.

## Decision

1. **Lower the coarse levels inside surface corridors.** For every non-leaf terrain tile (L0–L2), the DEM pixels inside the corridors are the ceiling. The tile's RTIN mesh is lowered until it is nowhere above the DEM at those pixels (`terrain.mesh.lower_to_ceiling`).
   - **How:** each of up to four passes interpolates the mesh at the pixels. Every triangle with a pixel above its ceiling has its three vertices lowered by the largest excess.
   - **Why the DEM is enough:** roads and water lie at least at max(DEM, L3) plus their drape offset, so a coarse mesh that is under the DEM there is under them.

2. **Corridors that do not depend on the style.** Every transport line is buffered by `road_buffer_m` (8 m, covering the widest class, a 14 m motorway, with a margin), and every water polygon or line by `water_buffer_m` (5 m). The config key is `terrain.under_surfaces`. Fixed widths keep the terrain fingerprint independent of the style, so a style change does not rebuild terrain; over-covering only lowers a little more terrain.

3. **§5.3 still holds.** Each tile's `geometricError` is still its *measured* maximum deviation from the DEM, measured after the lowering. The errors rise where terrain was lowered, so CesiumJS refines a little sooner. The SSE stays 16. The leaf level is not changed.

4. **QA:** `levels.<n>.lowered_max_m` and `lowered_tiles` in the terrain QA. Terrain now depends on `features`, and its algorithm version is 2.

## Evidence (Kaiapoi POC; same code with `enabled: false` as the baseline)

| | Baseline | Lowered |
|---|---|---|
| L2 terrain above road vertices | 13.4% (max +0.49 m) | 0% (max −0.14 m) |
| L1 terrain above road vertices | 27.7% (max +1.57 m) | 0% (max −0.15 m) |
| L2 measured error, median / max | 0.80 / 1.01 m | 1.24 / 1.80 m |
| L1 measured error, median / max | 2.10 / 2.63 m | 2.90 / 3.98 m |
| L0 measured error, median / max | 3.61 / 6.13 m | 5.48 / 9.09 m |
| Terrain GLBs | 94.7 MB (max 1.19 MB) | 94.7 MB (max 1.19 MB) |
| Validator / QA | 0 errors / pass | 0 errors / pass |
| Tiles lowered | – | L0 6/6, L1 12/12, L2 30/30 |
| Viewer suite | – | 13 passed |
| Determinism | – | all 384 GLBs byte-identical after rebuilding terrain |

**What the errors mean in the viewer.** With SSE 16 and a 60° field of view on an 800 px viewport, a tile refines when the camera is nearer than about 43 × its error. Leaf terrain now loads from about 53 m instead of 35 m (L2 median), and L2 from about 125 m instead of 90 m (L1 median).

**Screenshots:** `docs/evidence/m10/terrain/under-roads-before-after.jpg`, inspected. At the point where L2 had been highest above a road (+0.41 m), at 250 m:
- **Before:** terrain patches cut the carriageways near the overpass and the junction, and the road edges are ragged.
- **After:** the roads are continuous.

At 120 m the views are nearly the same; before, there is a small patch at the edge of the deck.

## Limitations

- Coarse terrain in road corridors sits up to the lowering amount below the true ground. The largest lowering per level is 4.33 m at L0, 2.63 m at L1 and 1.01 m at L2 (Kaiapoi). It happens at the lowest single DEM pixel inside a corridor, such as a drain beside a road. That is only seen from the distances at which those levels are shown, where it is within the measured error that the tile reports.
- Buildings at L1 stand on their own bases, so lowered L1 terrain can show a little more of a block's base from afar.
