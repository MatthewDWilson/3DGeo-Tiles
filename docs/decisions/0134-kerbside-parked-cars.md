# ADR 0134: parked cars in kerbside parking strips

- **Status:** proposed (step 4 of the four parking steps the owner approved on hub #41, 26 December 2026; the merge waits for his look, because it adds cars to products that switch it on).
- **Date:** 27 December 2026
- **Workstream:** H, street-level realism
- **Follows:** ADR 0129 (kerbside parking strips), ADR 0116 (parked cars in car parks), ADR 0112 (the furniture stage)

## Context

A street with parking strips (ADR 0129) has marked room for parked cars and no cars. Car parks already get cars in their bays (ADR 0116). The owner approved putting cars in the strips as the last of the four parking steps.

The strips are worked out in the transport stage, from the roads, the junction mouths, the marked crossings and the measured gutters. The cars are street furniture. The furniture stage did not read the transport stage.

## Decision

### The style key

`furniture.parked_cars.kerbside`: the share of the bays in kerbside parking strips that get a car, from 0 to 1.

```json
"parked_cars": {"occupancy": 0.55, "kerbside": 0.6}
```

- **Opt-in.** No shipped style has the key. Without it no car stands in a strip.
- It needs `road.markings.parking`, which draws the strips. Without strips there are no bays and no cars.
- The cars' shapes and colours are the ones `parked_cars` already sets.

### The bays

Each strip is divided into bays `bay_m` long (6 m), as many as fit along each run of the strip between junctions, crossings and the mouths of joining roads, centred on the run.

- These are the bays whose ends are marked on tertiary and busier streets. On a residential street the same bays exist but carry no marks.
- A bay spans the strip from its line to the road edge: 6 m by 2.2 m with the default settings.

### The cars

- A bay gets a car when a number that depends only on the bay's key falls under the share. A rebuild gives the same cars.
- **A car points the way the traffic beside it goes:** by the region's `traffic_side`, along the street's direction on one side and against it on the other.
- It stands a little off the centre of its bay and a degree or two off line, as in car parks.
- **Every car is placed by rule.** Its metadata says its bay is `kerbside`. No parked car is an observation.

### How the furniture stage learns the bays

The transport stage writes a side table, `_parking_bays.parquet`, whenever strips are on. It is not part of the product.

| Column | Type | Meaning |
|---|---|---|
| `bay` | string | The key: the road's feature id, the side (`L` or `R` of the road's direction) and the bay's number on that side |
| `road` | string | The road's feature id |
| `facing_x`, `facing_y` | float64 | The unit vector a parked car points along |
| `geometry` | WKB | The bay's rectangle, in the processing CRS |

Rows are sorted by `bay`.

The furniture stage declares the table as an optional input (`optional_upstream_outputs = {"transport": "parking_bays"}`).

- **The runner counts the table's content, not the transport stage's fingerprint.** Where the transport stage wrote the table, its sha256 joins the furniture stage's fingerprint. So the furniture layer is rebuilt when the bays change, and not on every other change to the roads.
- **Without the table nothing is added.** A product without strips keeps the furniture fingerprint it had.
- **Without the kerbside key nothing is added either.** The furniture stage says whether this build reads the table (`side_tables_wanted`), so a product with strips and no kerbside cars is not rebuilt when the bays change.
- The transport stage's own fingerprint gains a parking version where strips are on, so that a transport layer cached before this change is rebuilt and writes the table.

## Why this shape

- **One place works out the strips.** A car always stands in a bay that is drawn. The other choice, working the strips out a second time in the furniture stage, could drift from the first.
- **The furniture stage stays independent of the roads' other details.** It reads one small table.

## Consequences

- **Cars ignore driveways,** as the bays do. A car can stand across one.
- **The share is one number for the site.** A busy shopping street and a quiet cul-de-sac get the same share.
- **Cars are instanced models** like those in car parks, so the cost is in instances, not new geometry.

## Results

Three sites, each built with strips only and with `"kerbside": 0.6` (car parks at 0.55 in both). All builds pass QA and the validator (0 errors, 0 warnings).

| | Roads with strips | Cars in car parks | Cars at the kerb | Furniture layer |
|---|---|---|---|---|
| Christchurch 500 m | 4 | 28 | 72 | 462 KB to 608 KB |
| Kaiapoi | 34 | 905 | 894 | 2.5 MB to 3.6 MB |
| Porirua | 15 | 3,346 | 311 | 4.1 MB to 4.3 MB |

**What the close views show** (`docs/evidence/street-realism/kerbside-cars/pairs.jpg`):

- Cars stand in the strips on both sides, parallel to the kerb and between the strip line and the road edge. The traffic lanes stay clear.
- About six bays in ten have a car, in irregular runs with gaps, which reads as a parked street and not as a queue.
- No car stands within the cleared lengths at the junctions or at the zebra crossing.
- The street too narrow for strips has no cars.
- **Not judged from these views:** which way each car faces. The car models are simple boxes from 14 m. The direction is covered by a unit test.
- **Still visible:** cars are the plain box models of ADR 0116. From eye height the nearest ones look large and blocky.

**Note, 29 December 2026:** the rule that keeps kerbside cars out of the wrong place (PR #307) is recorded in ADR 0112, amendment of 29 December 2026.
