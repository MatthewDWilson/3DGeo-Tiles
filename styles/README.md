# styles

Style profile schema and profiles (plan §5.10).

A style says how generated things look: colours, windows, road surfaces, tree forms and fences. Choose one with `build --style <file>`. [ADD-A-LOCATION.md](../docs/ADD-A-LOCATION.md#choose-a-style) explains the choices, including `--style auto`, which needs no file.

| File | For | Notes |
|---|---|---|
| `default.json` | Anywhere | Used when you give no `--style` |
| `canterbury.json` | Canterbury, New Zealand | Colours measured over Kaiapoi |
| `switzerland.json` | Switzerland | |
| `luxembourg.json` | Luxembourg | Colours measured over Luxembourg City |
| `sonoran.json` | Arizona | Desert trees; adobe areas by rule |
| `eastern-ontario.json` | Ottawa | Seasons for the time slider |
| `amazon.json` | The Brazilian Amazon | Tree forms and species of upland forest |

All but the default are provisional.

**To write your own,** copy one of these and change it. A style file is complete in itself: it isn't laid over the default, so every required section must be there. `schema.json` lists all the keys and what they accept.

More about some of the files:


- `default.json`: the generic default (M9). It makes no regional claims.
- `canterbury.json`: a **provisional** Canterbury profile (M10 item 8, ADR 0027).
  - **Measured:** roof fallback, road surface, tree crown and water colours, taken from the open LINZ ortho and LiDAR over the Kaiapoi AOI.
  - **Kept from the default:** everything that cannot be observed from above. Its `evidence` block lists the sources, sample counts and limits.
  - **To regenerate:** `pixi run 3dgeo-tiles style-calibrate --out styles/canterbury.json --report docs/evidence/m10/style/calibration-report.json --sheet docs/evidence/m10/style/sample-sheet.jpg`.
  - **To use it:** `3dgeo-tiles build --style styles/canterbury.json`.
  - **Set by hand (not from calibration):** `tree.context_rules` (ADR 0074) and `tree.season` (ADR 0081: deciduous shares and the leaf-off palette). `style-calibrate` starts from `--base`, so copy them back after a regeneration.
- `luxembourg.json`: a **provisional** Luxembourg profile (ADR 0048), based on `switzerland.json`.
  - **Measured:** roof fallback, road surface and tree crown colours, from the ACT 2025 orthophoto (leaf-on) and 2024 LiDAR over `aois/luxembourg-central.geojson`.
  - **Kept from the Swiss profile:** facades, tree forms, road widths and water (the water fit was near-black: narrow shaded streams).
  - **To regenerate:** `THREEDGEO_REGION=lu pixi run 3dgeo-tiles style-calibrate --aoi aois/luxembourg-central.geojson --lock <the Luxembourg lock> --base styles/switzerland.json --id luxembourg --scope LU --out styles/luxembourg.json --report docs/evidence/luxembourg/style/calibration-report.json --sheet docs/evidence/luxembourg/style/sample-sheet.jpg`, then restore the Swiss water section.

## Street-level options (workstream H, ADR 0110)

Three keys make the ground look better from eye height. **No profile in this folder sets them**, so products are unchanged unless your own style file does. To try them, copy a profile, add the keys and build with `--style`.

```json
"ground": {
  "contact_shadow": {"strength": 0.4},
  "detail": {"period_m": 2.0, "relief_m": 0.005, "self_lit": [0.39, 0.34, 0.27]}
},
"road": {
  "detail": {"period_m": 1.0, "relief_m": 0.002, "speckle": 0.06}
}
```

- **`ground.contact_shadow`:** darkens the ground texture at the foot of walls and under tree crowns.
  - `strength`: how dark, 0 to 1.
  - `radii_m` (default 0.5, 1.5 and 4) and `min_height_m` (default 2.5, so parked cars cast nothing) are optional.
- **`ground.detail`:** the terrain is written lit, with a small generated normal map that repeats every `period_m`.
  - `relief_m`: the height of the grain; larger shades more strongly.
  - `self_lit`: the share of the texture shown unshaded (red, green, blue). Lit terrain renders darker and cooler than unlit; these values bring it back to the unlit tone under the viewer's fixed sun.
  - `px` (default 64) and `seed` are optional.
- **`road.detail`:** paved roads get a normal map and a grey speckle that repeat every `period_m`.
  - `speckle`: the depth of the speckle; 0.06 darkens grains by up to 12%. The road keeps its average colour.
- **Cost, measured with all three on:** see `docs/evidence/street-realism/README.md`.

## Measured street widths (workstream H, ADR 0128)

A street without a mapped width is drawn at its class width (`road.width_by_class`). On a site whose ground model comes from LiDAR, the build first tries to measure each street's width from the ground model, kerb to kerb, and uses that where both gutters show. This is on by default and needs no key.

- **Switch it off:** `"measured_width": false` in the `road` section.
- **Tune it:** an object in its place overrides the measuring settings, for example `"measured_width": {"agree_m": 0.5}`. The settings and their defaults are in `street_width.py` and ADR 0128.
- **What stays:** a mapped width wins, a street is never drawn narrower than its class width, and service roads, footpaths and cycleways keep their class widths.
- **Where it does nothing:** sites on a coarse ground model, and streets whose gutters do not show (about 70% to 85% of street length at the three evidence sites).

## Kerbside parking strips (workstream H, ADR 0129)

A `parking` key inside `road.markings` marks parking strips on streets that were measured kerb to kerb (ADR 0128) and are wide enough. **No profile in this folder has it.**

```json
"parking": true
```

- **Where:** a measured street with at least 2.0 m to spare on each side beside two traffic lanes of 3.25 m (so 10.5 m or wider), whose two gutters lie within 1 m of evenly either side of the mapped centreline.
- **What is drawn:** a dashed line 2.2 m in from each road edge. On tertiary and busier streets, a mark across the strip every 6 m divides it into bays.
- **Junctions and crossings:** a strip stops 6 m before a junction and 6 m either side of a marked crossing, and is cut where another road joins.
- **It is a rule, not an observation.** The road's `reconstruction_method` says so. Mapped parking on the road record (`parking_left`, `parking_right`) wins where a source gives it. No source does yet.
- **Settings:** an object in place of `true` overrides the defaults: `lanes`, `lane_m`, `strip_m`, `min_strip_m`, `max_side_diff_m`, `end_clear_m`, `corner_clear_m` and `stop_clear_m` (the strip keeps this far, 6 m each, from the carriageway of a street that joins and either way from a mapped bus stop), `stop_reach_m`, `corner_skip_classes` (classes of way that are not streets, such as `service` and `footway`), `line` (`dashed` or `solid`), `dash_m`, `gap_m`, `bay_m`, `bay_classes` and `classes`.
- **QA:** `transport_qa.json` gains `parking_strips`: the roads with strips, the road length by outcome, and the share left out because the gutters are lopsided.

## Parked cars at the kerb (workstream H, ADR 0134)

A `kerbside` key inside `furniture.parked_cars` puts cars in the kerbside parking strips. **No profile in this folder has it.**

```json
"parked_cars": {"occupancy": 0.55, "kerbside": 0.6}
```

- **What it is:** the share of the strips' bays that get a car, from 0 to 1. `occupancy` stays the share for car parks.
- **It needs `road.markings.parking`,** which draws the strips. A street without strips gets no cars.
- **Each car** stands in a 6 m bay, parallel to the kerb, and points the way the traffic beside it goes. The same bays get the same cars on every build.
- **Every car is placed by rule.** Its metadata gives its bay as `kerbside`.

## Water waves (workstream H, ADR 0117)

A `waves` key in the `water` section gives the water a normal map of its ripple pattern, so that light glints on the crests and the shading moves with the view. **No profile in this folder sets it.** It needs `water.ripple`.

```json
"water": {
  "ripple": {"seed": 0, "tile_m": 24.0, "contrast": 0.25},
  "waves": {"relief_m": 0.12, "roughness": 0.1}
}
```

- **`relief_m`:** the height of the ripples from trough to crest. Larger gives stronger glints and shading; above about 0.2 calm water looks choppy.
- **`roughness`:** the water's roughness when it has waves (default: the section's `roughness`). Lower is glossier, with smaller and brighter glints.
- **Cost:** about 20 KB for each water tile. See `docs/evidence/street-realism/README.md`.

## Kerbs (workstream H, ADR 0112)

Kerbs are a style option too: without `road.kerb` there are none, and the transport layer is byte-for-byte what it was.

```json
"road": {
  "kerb": {
    "classes": ["residential", "unclassified", "tertiary", "secondary", "primary"],
    "height_m": 0.12,
    "width_m": 0.15,
    "gap_m": 0.5
  }
}
```

- **What you get:** a raised strip just inside the edge of every paved road of the listed classes.
  - There is no kerb between two kerbed roads at a junction.
  - The kerb stops `gap_m` either side of a driveway, footpath or other road surface that meets the edge, and where the area boundary cuts a road.
  - Bridges, unpaved roads and railways get none.
- **Keys:** `classes`, `height_m`, `width_m` and `gap_m` are required. `min_length_m` (default 1) drops shorter pieces. `colour` (default `#b9b6ae`) is the kerb's colour.
- **Features:** a kerb is part of its road. Clicking it selects the road.

## Raised footpaths (workstream H, ADR 0112)

Also a style option: without `road.footpath`, footpaths lie at road level as before.

```json
"road": {
  "footpath": {"classes": ["footway", "pedestrian"], "raise_m": 0.12}
}
```

- **What you get:** every mapped, paved footpath of the listed classes is lifted `raise_m` and gains a face around its outer edge. Use the kerb's `height_m` so the two tops meet.
- **Not raised:** unpaved paths, bridges, and anything that is not mapped as a footpath. The grass strip between a kerb and a footpath stays at ground level.

## Roof relief (workstream H, ADR 0118)

Roof relief is a style option: without `building.roof_texture.relief` roofs are what they were.

```json
"building": {
  "roof_texture": {
    "relief": {"corrugated": 0.03, "tile": 0.04, "membrane": 0.01, "gravel": 0.012}
  }
}
```

- **What you get:** each listed roof pattern is lit as if it had its shape: the ribs of corrugated iron, the courses of tiles, the seams of a membrane, the stones of gravel. The roof stays flat geometry; only the lighting changes.
- **Values:** the height of the pattern in metres, above 0 and at most 0.2. A pattern left out is unchanged.
- **Needs:** the style's `roof_texture` (the relief follows its patterns and `tile_m`).
- **Tuning:** raise the heights for a stronger effect. `relief_px` (64, 128, 256 or 512; default 128, gravel uses half) sets how sharp the relief is from very close, for example a view from just above a roof or standing on it. Larger maps make every tile with roofs larger.
- **Cost:** it counts against the opt-in budget (ADR 0120). At the defaults it is hardly visible from street level or from 10 m up (ADR 0118), which is why no shipped style sets it.

## Street furniture (workstream H, ADR 0112)

A `furniture` section adds a furniture layer to the product: lamps, power poles, benches, bollards, bins and bus stops. **No profile in this folder has the section**, so products have no such layer unless your own style file adds it.

```json
"furniture": {
  "roughness": 0.6,
  "classes": {
    "street_lamp": {"default": "street_lamp", "path": "path_lamp"},
    "power_pole": "power_pole",
    "bench": "bench",
    "bollard": "bollard",
    "waste_basket": "waste_basket",
    "bus_stop": {"default": "bus_stop", "shelter": "bus_shelter"}
  },
  "max_move_m": 6.0,
  "face_road_within_m": 15.0,
  "rule_lamps": {
    "classes": ["residential", "unclassified", "tertiary", "secondary", "primary"],
    "model": "street_lamp",
    "spacing_m": 45.0,
    "setback_m": 0.7,
    "mapped_clear_m": 60.0,
    "min_gap_m": 20.0
  }
}
```

- **`classes`:** which mapped point classes (OpenStreetMap, through Overture) are placed, and with which model of the furniture library. A class can have variants: `path` is used for a lamp with no street within `face_road_within_m`, and `shelter` for a bus stop tagged `shelter=yes`.
- **`max_move_m`:** a mapped point that sits on a carriageway moves to its edge; beyond this distance it is dropped.
- **`face_road_within_m`:** an object with no `direction` tag faces the nearest street within this distance, and otherwise a direction fixed by its ID.
- **`rule_lamps`:** lamps placed by rule along streets of the listed classes, one side, every `spacing_m`, `setback_m` behind the road edge. None is placed within `mapped_clear_m` of a mapped lamp, within `min_gap_m` of another, or on a building, water or road surface. Leave the key out to place mapped objects only.
- **Told apart in the data:** each object's `reconstruction_method` starts with `mapped` or `rule`.


## Road signs and bicycle stands (workstream H, ADR 0121)

Both are style options inside `furniture`; without them there are none.

```json
"furniture": {
  "classes": {"bicycle_parking": {"default": "bike_rack", "single": "bike_stand"}},
  "signs": {"classes": {"give_way": "give_way_sign", "stop": "stop_sign"}, "setback_m": 0.6}
}
```

- **Signs:** each mapped give-way or stop point becomes a sign beside the road, `setback_m` beyond its edge, facing the drivers it is for.
- **Which side:** the side drivers keep to in the build's region (its `traffic_side`), not a style key.
- **Bicycle stands:** placed like other mapped furniture. `single` is used where the map gives a capacity of 1 or 2; everything else gets `default`.
- **Traffic signals:** a separate option, below.

## Traffic signals (workstream H, ADR 0122)

A style option inside `furniture`; without it there are none.

```json
"furniture": {
  "signals": {"setback_m": 0.5}
}
```

- **Where:** one pole beside the road for each approach, `setback_m` beyond the road's edge, on the side drivers keep to, facing them.
  - A mapped signal with a direction gets its pole at that point.
  - A signal mapped as one point at a junction gets one pole on each street that ends there, `stop_back_m` (default 2 m) before the crossing street.
- **Which model:** it follows the country of the build's region, from `furniture/library/signals.json` (`default`, `US`, `FR`). It is not a style key, because a style can be used in any region.
- **Override:** `"model": "traffic_signal_fr"` forces one library model. An unknown name fails the build.
- **Keeping left:** a model whose shape depends on the side of the road (the US mast arm) is mirrored where the region keeps left.
- **Not drawn:** pedestrian signals, a second head on the far side, and a lit phase.

## Small street objects (workstream H, ADR 0124)

More mapped classes can be named in `furniture.classes`; no shipped style names them.

```json
"furniture": {
  "classes": {
    "fire_hydrant": "fire_hydrant",
    "post_box": "post_box",
    "drinking_water": "drinking_fountain",
    "vending_machine": "vending_machine",
    "information": "information_board",
    "recycling": "recycling_bin",
    "waste_disposal": "waste_container",
    "charging_station": "charging_station",
    "street_cabinet": "street_cabinet",
    "utility_pole": "power_pole"
  }
}
```

- **Placed like other mapped furniture:** moved off the carriageway, facing the nearest street.
- **Country models:** a general model gives way to the one for the country of the build's region, from `furniture/library/countries.json`. `fire_hydrant` becomes the yellow cover plate of an underground hydrant in NZ, GB, IE and AU. `post_box` becomes a blue box on legs in US, a red pillar in GB and a yellow box in 12 countries.
- **Forcing one look:** name the specific model (`post_box_us`, `fire_hydrant_plate`); only general names are swapped.
- **Not drawn yet:** gates, lift gates and blocks, which need a rule that puts them across the way.

## Gates across the way (workstream H, ADR 0125)

A style option inside `furniture`; without it there are none.

```json
"furniture": {
  "gates": {
    "classes": {
      "gate": {"default": "gate", "wide": "gate_wide"},
      "swing_gate": "gate_wide",
      "lift_gate": "lift_gate",
      "block": "barrier_block",
      "cycle_barrier": "cycle_barrier"
    }
  }
}
```

- **Where:** on the centreline of the way the point is mapped on (any class, service roads and footways included), lying across it. A point more than `snap_m` (default 1 m) from every way is left out.
- **Which model:** `wide` on a way for vehicles, `default` on a way for people on foot or on bicycles. A plain string gives one model everywhere.
- **Limits:** one width for each model, every gate closed, and a fence is not opened where a gate stands in it.

## Openings at mapped gates (ADR 0126)

A style option inside `barrier`; without it a mapped fence runs through its gates.

```json
"barrier": {
  "gate_gap_m": {"gate": 3.8, "swing_gate": 3.8, "lift_gate": 4.0, "foot": 1.2}
}
```

- **What:** a mapped barrier is cut for this width at each mapped gate within 1 m of it. One number serves every gate; a map gives a width by class, and `foot` is the width for a gate on a footway, path or cycleway.
- **Not opened:** generated (parcel-inferred) barriers, and anything at a block, bollard or cycle barrier.
- **With `furniture.gates`:** keep the widths in step with the gate models (3.8 m and 1.2 m).

## Hedges from the photo (ADR 0038)

An optional key in `barrier`, true when it is absent:

```json
"barrier": {
  "hedge_evidence": false
}
```

- **What:** a generated line around a plot becomes a hedge where the aerial photo is green and the surface model is as high as a hedge. With `false` it never does, and keeps the type the style's `rules` give it.
- **When:** for dry country, where the green along a plot line is wild scrub. `sonoran.json` sets it.
- **Mapped hedges** are drawn either way.

## Overhead wires (workstream H, ADR 0123)

A style option inside `furniture`; without it there are none.

```json
"furniture": {
  "wires": {}
}
```

- **Where:** between two consecutive points of a mapped line that both lie on a drawn, mapped power pole. No pole is invented.
- **What:** three wires a span, hanging with `sag` (default 0.025 of the span's length), `width_m` wide (default 0.04).
- **Which lines:** `classes` (default `["minor_line"]`; `power_line` is possible). A span longer than `max_span_m` (default 120) is left out.
- **Poles turn:** a pole that carries wires faces along its line.
- **In the data:** each span is a furniture feature whose `reconstruction_method` contains "generated wires".
- **Limit:** a wire is under a pixel beyond about 80 m and breaks into dashes.

## Grass tufts on open ground (workstream H, ADR 0135)

A `groundcover` section places grass, tussock and flax tufts for close views. **No profile in this folder has it:** without the section there is no groundcover layer.

```json
"groundcover": {
  "tufts": {
    "by_land": {
      "water_edge": [
        {"model": "harakeke", "weight": 0.5, "spacing_m": 2.5, "clump": "group"},
        {"model": "tussock_silver", "weight": 0.2, "spacing_m": 1.0, "clump": "grid"}
      ],
      "scrub": [{"model": "grass_rough", "weight": 0.6, "spacing_m": 0.8, "clump": "drift"}]
    },
    "flowering_share": {"harakeke": 0.35}
  }
}
```

- **`by_land`:** a land class to the tuft models that grow there. The key is the class of a land feature (`scrub`, `grassland`, `garden`, `wetland`, `dune`), or `water_edge` for the ground beside mapped water.
  - **`model`:** a tuft model of the tree library (ADR 0132). Name the base model, not its `_flowering` variant.
  - **`weight`:** the share of the entry's lattice cells that hold a tuft, from 0 to 1.
  - **`spacing_m`:** the usual distance between neighbouring tufts.
  - **`clump`:** `single` (scattered), `grid` (nearly regular, as planted), `drift` (patches with bare ground between) or `group` (loose groups of 3 to 7).
- **`flowering_share`:** for a model with a flowering variant, the share of its tufts that take it.
- **Budgets:** `max_per_tile` (400), `max_triangles_per_tile` (12,000) and `max_per_site` (60,000). Over a budget, tufts are thinned evenly.
- **Other keys:** `tall_clear_m` (1.5) and `junction_clear_m` (12) keep tall models back from carriageways and junctions; `clear_m` (0.4), `water_edge_m` (3), `scale` (0.8 to 1.2) and `far_share` (0.1).
- **Lawn is not planted.** Mown grass (`grass`) is better left to the ground texture: do not list it.
- **Every tuft is placed by rule.** The metadata has one feature for each tile, land class and model.

## Pedestrian crossings (workstream H, ADR 0119)

Mapped pedestrian crossings are a style option: without `road.markings.crossings` there are none, and the transport layer is what it was.

```json
"road": {
  "markings": {
    "crossings": {
      "kinds": ["zebra", "lines"],
      "depth_m": 3.0,
      "bar_m": 0.5,
      "gap_m": 0.6
    }
  }
}
```

- **What you get:** paint on the road at each crossing the map marks as a zebra (bars along the road) or as two lines (signalised crossings), on roads that have markings. The road's other lines stop at the crossing.
- **What is left out:** crossings the map calls unmarked, or marked without saying how. Nothing is drawn by rule.
- **Source:** OpenStreetMap crossing nodes, from the profile's `infrastructure` source (Overture `base/infrastructure`). A profile without one gets no crossings.
- **Keys:** `kinds`, `depth_m`, `bar_m` and `gap_m` are required. Optional: `line_m` (0.3), `edge_m` (0.3, the margin at each side), `snap_m` (2.5, how far a node may lie from the centreline) and `min_gap_m` (`depth_m`, the least spacing between two crossings on one road).
- **Features:** a crossing is part of its road's markings. Clicking it selects the road.

### Parked cars (ADR 0116)

A `parked_cars` key inside the `furniture` section puts generated cars in car-park bays. **No profile in this folder has it.**

```json
"parked_cars": {
  "occupancy": 0.55,
  "bays": "mapped_and_generated",
  "shapes": {"hatch": 0.30, "sedan": 0.15, "suv": 0.30, "ute": 0.17, "van": 0.08},
  "colours": {"white": 0.27, "silver": 0.17, "grey": 0.20, "black": 0.15, "blue": 0.12, "red": 0.09}
}
```

- **`occupancy`:** the share of bays with a car, from 0 to 1. Which bays are filled depends only on the bay, so a rebuild gives the same cars.
- **`bays`:** `mapped` (the default) uses only mapped parking spaces. `mapped_and_generated` also fills the rows that the ground texture draws in paved car parks with no mapped space.
- **`shapes` and `colours`:** weights. Leave either out for an even mix. A shape too long for its bay is swapped for the hatchback.
- **Not placed:** cars along streets, in unpaved car parks, or in bays for buses and lorries.
- **In the data:** `class` is `parked_car`, the ID is `furniture:rule:car:...`, and `synthetic_appearance` is true. A car is never evidence of a real vehicle.

