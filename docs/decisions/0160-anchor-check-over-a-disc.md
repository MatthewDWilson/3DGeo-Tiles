# ADR 0160: the terrain anchor check reads the vertical chain over a disc

**Status:** accepted, 1 January 2027. **Owner:** Phase 2 agent (terrain).

## Context

The QA threshold `vertical.anchor` (plan §5.1, the vertical chain) compares the L3 terrain mesh with the DEM at one point, the AOI anchor, with a limit of 0.15 m. It exists to catch a datum error: a missing geoid, or a wrong vertical datum, moves the whole terrain by decimetres to tens of metres.

At one point it also measures the mesh's own simplification error, which at L3 may reach `martini_max_error_m` = 0.15 m at the mesh nodes, and more between them on sharp relief. A build of Auckland Domain (styles agent, 1 January 2027) failed the check at 0.2196 m and could not publish. Yet its terrain matched 3.36 million LiDAR ground points with RMSE 0.078 m, bias 0.002 m and p95 0.146 m. The anchor sits on sharp relief: within 5 m of it, the 95th percentile of |mesh − DEM| is 0.72 m.

## Decision

The check takes the **median of mesh minus DEM at the DEM's pixel centres within 20 m of the anchor** (`disc_median_m`, with `disc_radius_m` and `disc_points`), and `vertical.anchor` tests that median against the same 0.15 m. The limit is not relaxed: a datum error shifts every pixel of the disc, so it moves the median by its full size, while simplification errors on a slope or a wall average out.

The point values (`dem_H_m`, `mesh_H_m`, `h_minus_dem_m`) stay in `terrain_qa.json` for reference. Products built before this change, whose QA has no disc median, are still tested at the point.

## Evidence

Auckland Domain, the same build:

| Disc radius | Pixels | Median (m) | p95 of the absolute values (m) |
|---:|---:|---:|---:|
| point | 1 | 0.22 (bilinear) | |
| 5 m | 81 | 0.063 | 0.72 |
| 10 m | 317 | −0.015 | 0.615 |
| 20 m | 1,257 | −0.014 | 0.459 |
| 30 m | 2,821 | −0.015 | 0.355 |

The disc median is stable from 10 m, and 20 m leaves room against a local step. Unit tests show that a 3 m step under the anchor leaves the median under 0.01 m, and that a 0.3 m datum offset gives 0.3 m.

## Consequences

The terrain stage's `algorithm_version` goes to 12, so terrain rebuilds once. The next full rebuild does that anyway.
