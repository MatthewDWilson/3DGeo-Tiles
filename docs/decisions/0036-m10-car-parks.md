# ADR 0036: Car parks as an asphalt ground material with bay lines

- **Status:** accepted (asked for by the human on dev issue 31, 2026-12-12: "Please go ahead with the car parks, as that is from existing data it is straightforward"). There is no §5.4–5.6 change: car parks are part of the terrain texture (§6.4 step 5, ADR 0033).
- **Date:** 2026-12-12
- **Context:** dev issue 31. Car parks are among the details lost when the aerial photo stopped being draped (ADR 0033). The human asked for them to be mapped instead, from data that transfers internationally.

## Source

- **Overture `base/infrastructure`:** OSM `amenity=parking` and `parking_space`, ODbL, keyless, worldwide. It is added as the optional source `overture.infrastructure` (role `infrastructure`) at the Overture release of the lock (`3dgeo-tiles sources add`).
- **Spike, 2026-11-18.0 release:**

  | AOI | `parking` areas | `parking_space` bays |
  |---|---|---|
  | Kaiapoi | 41 | 0 |
  | Christchurch | 1,058 | 488 |
  | Auckland | 1,197 | 5,676 |

- **Also in the theme:** barriers (fences, walls, hedges). These are for the boundaries work that follows.
- **Rejected: classifying car parks from the ortho alone.** The OSM coverage is good in the three AOIs, and image rules would mistake yards and roads for car parks.

## Decisions

1. **The features stage** (algorithm 5) keeps, in `land.parquet` (internal to the build):
   - infrastructure records of class `parking` and `parking_space` at level 0;
   - loose surfaces (gravel, unpaved, dirt, grass, ground, fine gravel, compacted, grass pavers) become `parking_unpaved`.
   - **Left out:** multi-storey, underground, rooftop, carport and garage-box car parks (OSM `parking=*`), and any with a height over 3 m. Those are buildings, not ground.
2. **Material:** a new `asphalt` ground material, dark grey with 0.5 evidence weight, and light noise. It paints above every land-use material except water. `parking` and `parking_space` map to it, and `parking_unpaved` maps to `gravel`.
3. **Bay lines** (`ground.parking` in the style; terrain algorithm 4), painted into textures of at most `max_px_m` = 0.25 m per pixel (the finest level), blended by 3× supersampled coverage at 0.85 opacity:
   - **Mapped bays:** the outline of each `parking_space`, 0.12 m wide.
   - **Procedural bays:** in a paved car park of at least 300 m² with no mapped bay inside, separators every 2.5 m, 5 m deep.
     - **Rows:** a single row along one edge, then double rows back to back with 6 m aisles, laid along the long axis of the minimum rotated rectangle.
     - **Kept only where** a line lies 0.5 m or more inside the car park and 1 m or more from a building. A row needs at least two lines.
4. **Determinism:** the car parks are sorted by feature ID, and no randomness is involved.

## Limitations

- **Layouts:** procedural bays are a plausible layout, not the real one. Angled bays, disabled bays, arrows and pedestrian crossings are not drawn.
- **Coarse levels:** lines appear only on the finest level, so a car park is plain asphalt from far away.
- **Mapping errors:** car parks that OSM maps as a single polygon over landscaping get asphalt over their planted islands. The tree layer still shows the trees.
