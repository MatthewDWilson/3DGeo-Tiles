# ADR 0078: Facades fitted to the walls, with plain party walls

- **Status:** accepted (Phase 2 step 4, plan C3: "templates must fit the actual walls; no openings on party walls; near LOD only").

## Context
- **The facade texture** is one bay by one storey (ADR 0029, issue #31): a window, a glazing band, cladding or stand lines. It repeats over the walls of the near-LOD (L3) tiles.
- **Before this ADR,** `u` ran in metres along each wall from the region's origin, and `v` in metres up from the building's base. So:
  - windows were cut at building corners, and walls ended in part-bays;
  - the top storey was cut by the eaves at any height;
  - terraces and semis showed windows on the walls they share, which are hidden or blind in reality, and visible wherever the neighbour is lower.

## Decisions
1. **Fit per building, in `buildings/walls.py`** (pure functions; tested on synthetic walls):
   - **Faces:** wall triangles (|normal z| ≤ 0.3) group into faces by horizontal direction (within 2°), plane offset (within 0.25 m) and contact along the wall (gaps over 0.05 m split a face).
   - **Bays:** each face spans `round(length / bay_m)` whole bays, at least one. Faces shorter than half a bay are plain.
   - **Storeys:** the eaves height is the lowest top of the faces at least one bay long. It holds `round(height / storey_m)` whole storeys, at least one; the same scale continues above the eaves, up the gables.
2. **Party walls:** the parts of each footprint's outline within 0.5 m of another footprint (the archetypes' adjacency tolerance, ADR 0075) are its party walls. Wall triangles whose centre lies within 0.75 m of them are plain.
3. **Plain means a fixed texture coordinate on plain wall:** each facade pattern has one (`walls.blank_uv`): the margin beside a window (punched), the spandrel below the glazing band (glazed), between two ribs (cladding), between the plinth and the slab line (stands). A unit test checks each one samples wall colour.
4. **Near LOD only:** only the textured L3 tiles change. Far-LOD tiles are untextured, and official buildings (swissBUILDINGS3D, BD-L-BATI3D) keep their own geometry and colours.
5. **Parameters** are in `config/pipeline.yml` → `buildings.walls` (`fit: false` restores metre-based coordinates).
6. **Versions:** the buildings stage is algorithm version 26. Geometry, colours and `style_choices` do not change; only the wall texture coordinates of the textured tiles do.

## Results
Full builds on 19 December 2026, Canterbury style. Both pass QA, with validator 0 errors and 0 warnings. Screenshots are in `docs/evidence/wall-fitting/` (left before, right after).

| AOI | Product | Buildings | With a party wall | Shared outline |
|---|---|---|---|---|
| Kaiapoi | `586ab0eaa4219850` | 4,642 | 392 (8.4%) | 1.0% of all outline |
| Christchurch | `8531ae6d3598a744` | 22,209 | 4,531 (20.4%) | 6.2% of all outline |

- **Kaiapoi** (before: 0.14.0, `a6f330f07dcc2ae8`, same style): a house wall that showed irregular windows, one cut at the corner, now shows five evenly spaced whole windows; windows sit centred between corners.
- **Christchurch** (before: the same build with `fit: false`, `82a5fdbee18c89bb`): a mid-rise block's wall that is shared with a lower neighbour is now plain over its whole height, as a blind party wall would be; the towers' storeys align with their tops.
- **Build time:** the Christchurch buildings stage took 959 s, in line with earlier builds; finding the party walls of 22,209 footprints takes a few seconds.

## Consequences
- **Every textured product changes** (buildings tiles), though only in texture coordinates.
- **Limitations:**
  - Doors (issue #31) are placed independently and can overlap a window.
  - Faces follow the roofer mesh: a wall split by a roof step is several faces, each fitted on its own.
  - A party wall is judged from footprints alone; where the neighbour is much lower, the plain upper part of the shared wall is visible (as in reality, where such walls are usually blind).
