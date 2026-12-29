# ADR 0121: Give-way and stop signs and bicycle stands, as furniture options (H3)

- **Status:** accepted. The owner looked at the models and approved the merge (hub #41, 25 December 2026, 21:12 UTC), and asked for signals next, with room for different signal styles by country.
- **Date:** 2026-12-25
- **Related:** ADR 0112 (street furniture), ADR 0116 (parked cars), ADR 0119 (mapped crossings), ADR 0120 (opt-in budget)

## Context

The owner's backlog (hub #41, 23 December 2026) lists "signs, signals and bike stands" for workstream H. Crossings came first (ADR 0119). This ADR covers the signs and the stands. Signals are left for later (see Limits).

The map (Overture `base/infrastructure`, from OpenStreetMap) carries all three as points, and the furniture stage already reads that source. Inside the evidence areas, the build with the options on places:

| Site | Give-way signs | Stop signs | Bicycle racks | Single stands |
|---|---|---|---|---|
| Porirua | 87 | 2 | 9 | 0 |
| Christchurch, 500 m | 3 | 0 | 43 | 1 |
| Kaiapoi | 72 | 32 | 14 | 10 |

Two things make signs different from other furniture:

- **The point is on the road.** Mappers put a give-way or stop point on the road's centreline, where drivers stop. The furniture rule moves a point on a carriageway to its nearest edge, which could be either side.
- **A sign is for one direction.** Nearly every point carries `direction=forward` or `backward`, relative to the mapped line.

## Decision

### Signs: `furniture.signs`

```json
"furniture": {
  "signs": {
    "classes": {"give_way": "give_way_sign", "stop": "stop_sign"},
    "setback_m": 0.6
  }
}
```

- **Where:** beside the road at the mapped point, `setback_m` beyond the road's modelled edge, on the side drivers keep to. That is the region's `traffic_side` (`config/regions/*.yml`; `left` in New Zealand), which the give-way lines already use.
- **Which way it faces:** towards the drivers it is for. They are the ones travelling `forward` or `backward` along the mapped line, as the tag says. Without the tag, they are the ones heading for the nearer end of the street part, which is the junction.
- **Left out:** a point more than 2 m from every public at-grade street of the product, and a sign whose place is outside the AOI.
- **Not in `furniture.classes`:** the two sign classes are placed only by this rule. The side is not a style key, because styles are not tied to regions (review by the Phase 2 agent).

### Bicycle stands: through `furniture.classes`

```json
"classes": {"bicycle_parking": {"default": "bike_rack", "single": "bike_stand"}}
```

- **Placed as other mapped furniture is** (ADR 0112): at the mapped point, moved off a carriageway, facing the nearest street.
- **`single`:** a new variant. Bicycle parking tagged with a capacity of 1 or 2 takes the single stand. Everything else takes the rack of three.

### Models (furniture library 0.3.0)

| Model | What it is | Triangles |
|---|---|---|
| `give_way_sign` | a 0.9 m red triangle with a white centre, point down, on a 2.6 m post | 25 |
| `stop_sign` | a red octagon 0.75 m across with a white rim, on a 2.7 m post; no lettering | 40 |
| `bike_stand` | one steel hoop, 0.75 m wide and 0.8 m tall | 56 |
| `bike_rack` | three hoops in a row, 0.9 m apart | 168 |

All four are generated in `furniture/models.py`, like the rest of the library, and carry its licence (CC BY 4.0). The 38 earlier models are byte-identical.

### Off by default

- No shipped style sets `furniture.signs` or maps `bicycle_parking`. A test checks it.
- With `furniture.signs` set, the furniture stage's fingerprint gains the sign rule's version. The library version (0.3.0) changes the fingerprint of a product only where the style has a `furniture` section, which is itself opt-in.
- Plan §5.4 is unchanged: the new objects are furniture features like the others, with the same attributes.

## Results (2026-12-25)

Builds of the three evidence sites with every workstream H option on (ADR 0120), without and with the signs and the bicycle stands. All builds pass the validator with 0 errors and 0 warnings.

| Site | Furniture layer, MB | Share of the product | Mean frame, ms |
|---|---|---|---|
| Porirua | 3.97 → 4.13 | +0.13% | 754 → 771 |
| Christchurch, 500 m | 0.32 → 0.37 | +0.71% | 319 → 327 |
| Kaiapoi | 2.18 → 2.45 | +0.16% | 1,402 → 1,400 |

- **Cost (ADR 0120):** at most +0.7% of product size. The frame times differ by less than the spread between two runs (about 3%). Running total with every workstream H option but roof relief: size +8.8%, +15.0% and +6.4%.
- **The two builds are three versions apart** (0.132.0 and 0.135.0), so the comparison is of the furniture layer, which is the only layer the options touch.
- **What it looks like:** `docs/evidence/street-realism/signs/pairs.jpg`. Each sign stands on the left of its approach and faces the driver; a sign for the other direction shows its grey back. Racks and single stands sit at their mapped points.

## Limits

- **Signals are not drawn.** A mapped signal point is usually at the middle of the junction, and where the poles stand is not mapped. Placing them needs a junction rule (one pole per approach, at the stop line). The two-line crossings of ADR 0119 already show where signal crossings are.
- **No lettering on the stop sign.** Textures on furniture models would be the first in the library; the shape and colour carry the meaning at street-view distances.
- **Width is the road's modelled width,** so on a road drawn wider or narrower than it is, the sign is that much too far out or in.
- **The untagged case is a guess.** Where the direction tag is missing (rare in the three areas), the nearer end of the street part is taken as the junction.
- **A rack is always three hoops,** whatever the capacity above 2. Kinds of bicycle parking (wall loops, sheds, lockers) are not told apart.

## Alternatives considered

- **Signs through `furniture.classes`,** with the existing move-to-nearest-edge rule: rejected, because the side and the facing would be wrong for about half of them.
- **A `direction` taken from the road's traffic direction only:** not enough; most streets are two-way and the tag says which approach the sign controls.
- **Signs by rule at every minor-road junction:** not done. The map has the signs in all three areas, and a rule would put signs where there are none.

**Note, 29 December 2026:** the rule that keeps signs out of the wrong place (PR #307) is recorded in ADR 0112, amendment of 29 December 2026.
