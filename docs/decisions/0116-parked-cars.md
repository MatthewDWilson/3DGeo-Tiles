# ADR 0116: Parked cars in car-park bays, as a style option (H3)

- **Status:** proposed. The option is off in every shipped style. The PR adds models to the furniture library, so the owner looks before it merges (backlog rules, hub #41, 2026-12-23).
- **Date:** 2026-12-23
- **Related:** ADR 0112 (the furniture layer and its library), ADR 0109 (workstream H), ADR 0033 and issue #32 (car parks and painted bays on the ground)

## Context

Car parks are the emptiest places in a product at street level. The ground texture already paints the bays (issue #32): mapped parking spaces where OpenStreetMap has them, and generated rows in paved car parks with none. Nothing stands in them.

The owner's backlog (hub #41, 23 December 2026) puts "parked cars in mapped bays, as a style option" next after raised footpaths.

### What is mapped (survey, 2026-12-23)

| | Porirua | Christchurch, 500 m | Kaiapoi |
|---|---|---|---|
| Car-park polygons | 116 | 33 | 39 |
| Mapped parking spaces | 5,239 | 25 | 0 |
| Car parks with mapped spaces | 71 | 3 | 0 |

- **Source:** Overture `base/infrastructure` (OpenStreetMap), as read by the features stage into `land.parquet`.
- **Street parking:** the road segments carry no parking-lane tags, so cars along kerbs have no evidence to stand on. They are left out.

## Decision

### 1. A style key, `furniture.parked_cars`

Cars are part of the furniture layer (ADR 0112). They appear only when the style has a `furniture` section with a `parked_cars` key:

| Key | Meaning | Default |
|---|---|---|
| `occupancy` | The share of bays with a car (required). | none |
| `bays` | `mapped`: only mapped parking spaces. `mapped_and_generated`: also the rows the ground texture draws in paved car parks with no mapped space. | `mapped` |
| `shapes` | Weights of the body shapes. | equal |
| `colours` | Weights of the paint colours. | equal |
| `bay_w_m`, `bay_d_m`, `aisle_m`, `edge_m`, `obstacle_m`, `min_area_m2` | The layout of generated rows. Leave them out to match the ground texture. | as the ground texture |

- **Off by default:** no shipped style sets the key. Without it the furniture stage's fingerprint and output are unchanged (checked on the fixture, below).
- **Only cars placed are bundled:** a product carries the car models it uses, not all thirty.

### 2. Where a car goes

1. **Bays:** the same rectangles the ground texture paints, from the same code (`terrain/parking.py`), so a car stands between its painted lines.
   - A mapped parking space is one bay.
   - With `mapped_and_generated`, a paved car park with no mapped space gets the generated rows, and each gap between two separator lines is a bay.
   - Unpaved car parks and bays for buses or lorries stay empty.
2. **Fit:** a bay narrower than 2.1 m or shorter than 4.2 m takes no car. A car may stick out of its bay by 0.3 m in all; a longer shape is swapped for the hatchback.
3. **Occupancy:** each bay is filled or left empty by a hash of its key, so the same bays always give the same cars.
4. **The car:** shape, colour, nose in or out, up to 0.25 m along and 0.12 m across the bay, and up to 2° off line. All are hashed from the bay key.
5. **Height:** the terrain under the car's centre, as for the other furniture.

Feature ids are `furniture:rule:car:<car park or space feature_id>:<n>`. The class is `parked_car`, the `reconstruction_method` starts with `rule`, and `synthetic_appearance` is true: no car is evidence of a real vehicle.

### 3. The models (furniture library 0.2.0)

- **Shapes:** hatchback (3.9 m), sedan (4.6 m), SUV (4.6 m), ute (5.3 m) and van (5.0 m).
- **Colours:** white, silver, grey, black, blue and red.
- **Build:** each is generated in code: a body box, a cabin that narrows to a painted roof, and four wheel boxes. That is 70 triangles and two flat materials (the paint, and one dark material for glass and tyres), with no texture.
- **Thirty models**, one per shape and colour, because the instancing extension has no per-instance colour that CesiumJS draws.
- **The eight earlier models are byte-identical** (their hashes in `library.lock` are unchanged).
- **Licence:** as the rest of the library (generated here; CC BY 4.0 for the models is still the owner's to confirm, P2-33).

### 4. The instancing code is not changed

The stage passes cars to the same writer as lamps and benches. No shared code changes.

## Measured (branch at 0.87.0; "before" is the same code and style without the key)

Style: the H1 and H2 options with kerbs, plus `parked_cars` with `occupancy` 0.55, `mapped_and_generated`, and weights close to the New Zealand fleet (hatchbacks and SUVs 30% each; white 27%).

| Site | Cars | Car models used | Furniture tiles | Largest tile | Product | Frame time (software) | Validator |
|---|---|---|---|---|---|---|---|
| Porirua | 3,346 | 30 | 1.09 → 3.72 MB | 34 → 189 KB | 120.9 → 125.0 MB (+3.4%) | +4.8% | 0 errors, 0 warnings |
| Christchurch, 500 m | 28 | 15 | 0.13 → 0.18 MB | 31 → 51 KB | 6.97 → 7.15 MB (+2.5%) | +1.3% | 0 errors, 0 warnings |
| Kaiapoi | 905 | 30 | 0.96 → 1.94 MB | 21 → 123 KB | 166.1 → 167.8 MB (+1.0%) | +1.2% | 0 errors, 0 warnings |

- **Products:** Porirua `5a2122deb94f53fe`, Christchurch `9cefe4e2170f206d`, Kaiapoi `462ea587f4d77806`; before: `d575e36e071ef7c5`, `d2719d77f8a6c105`, `01a7c1d722a9a14e`.
- **Shape mix at Porirua:** hatchback 39%, SUV 30%, sedan 15%, ute 9%, van 7%. Hatchbacks are over their 30% weight because they replace shapes too long for short mapped bays.
- **Where the bytes go:** about 3 KB of glTF description for each distinct car model in a tile, and about 240 bytes of metadata per car. The model buffers are stored once per product (0.17 MB for all thirty).
- **One cut made:** glass and tyres share one material. That took Porirua from +4.0% to +3.4%.
- **Christchurch is the dear case:** 28 cars cost 0.18 MB, because each stands almost alone in its tile and the product is small.
- **Frame time** is from the software renderer of the evidence harness, the mean of eight views a site. Its run-to-run noise is a few percent.
- **Cars off changes nothing:** on the fixture, against the branch base, every stage fingerprint is equal; only roofer's building files differ, as between any two runs.
- **Seen (`docs/evidence/street-realism/cars/before-after.jpg`):** cars stand between the painted lines, nose in or out, in a believable mix. From 20 m a car park reads as in use. At 1.7 m from 60 m away they are low coloured shapes under the tree line.

## Limits

- **Simple shapes:** the cars read as cars from 10 m and more. At 1.7 m beside one they are plainly blocks. Wheels are boxes.
- **No street parking:** only car-park bays. Kerbside cars need parking-lane data or a rule, and are a later item.
- **No time of day:** occupancy is one number for the whole area. A supermarket and a commuter car park fill alike.
- **Slopes:** a car stands level at the terrain height under its centre. On a steep car park one end floats and the other sinks, by a few centimetres per degree.
- **Cost per tile:** each distinct model in a tile costs about 3 KB of glTF description. Where few cars stand in a tile, that is most of their cost.

## Consequences

- The furniture library gains a class, `parked_car`, and its version becomes 0.2.0.
- The style schema gains `furniture.parked_cars`. Plan §5.4 and §5.6 gain the class and the id pattern.
- Defaults for the key (whether any shipped style turns cars on) go to the H review with the other H options.
