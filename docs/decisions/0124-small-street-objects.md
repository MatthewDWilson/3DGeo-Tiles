# ADR 0124: Small street objects, with country models (H3)

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-43: "all look good and are approved").
- **Date:** 2026-12-26
- **Related:** ADR 0112 (street furniture), ADR 0122 (traffic signals, whose country idea this generalises), ADR 0120 (opt-in budget)

## Context

The OpenStreetMap coverage list (`docs/reference/osm-coverage.md`, in review) shows many mapped street objects that reach the project and are not drawn. The owner agreed the order of work (hub #41, 26 December 2026, 03:56 UTC): "do the small objects like fire hydrants then power lines".

Counts of mapped points in the areas cached on the workstation set the choice: fire hydrants 1,752, vending machines 636, information boards 468, drinking water 407, post boxes 327, recycling 138, charging stations 103, waste disposal 54, street cabinets 49, utility poles 27.

Two of these look different from country to country. A hydrant is a pillar in North America and most of Europe, but underground in New Zealand, Britain, Ireland and Australia, where only a yellow cover plate shows. A post box is red on a post here, a blue box on legs in the United States, yellow in France and Germany, and a red pillar in Britain.

## Decision

### Thirteen models (furniture library 0.5.0)

| Model | Mapped class | What it is | Triangles |
|---|---|---|---|
| `fire_hydrant` | `fire_hydrant` | a red pillar hydrant, 0.72 m | 96 |
| `fire_hydrant_plate` | `fire_hydrant` | the yellow cover plate of an underground hydrant, 0.4 m square | 12 |
| `post_box` | `post_box` | a red box on a post, 1.45 m | 46 |
| `post_box_us` | `post_box` | a blue collection box on four legs, 1.18 m | 96 |
| `post_box_yellow` | `post_box` | a yellow box on a pedestal, 1.35 m | 36 |
| `post_box_pillar` | `post_box` | a red pillar box, 1.6 m | 84 |
| `drinking_fountain` | `drinking_water` | a steel pedestal with a bowl, 0.95 m | 50 |
| `vending_machine` | `vending_machine` | a white cabinet with a dark window, 1.83 m | 24 |
| `information_board` | `information` | a white panel between two timber posts, 1.9 m | 36 |
| `recycling_bin` | `recycling` | a green bin with a yellow lid, 1.05 m | 24 |
| `waste_container` | `waste_disposal` | a large green container on wheels, 1.8 m long | 72 |
| `charging_station` | `charging_station` | a slim white charging post, 1.45 m | 24 |
| `street_cabinet` | `street_cabinet` | a grey cabinet on a plinth, 1.15 m | 24 |

All are generated, untextured, and carry the library's licence (CC BY 4.0). The 46 earlier models are byte-identical.

### Placement: nothing new

These are mapped points like benches and bins, so they go through `furniture.classes` and the rules of ADR 0112: a point on a carriageway moves to its edge, and an object faces the nearest street.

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

`utility_pole` needs no new model: it is the power pole.

### A general model gives way to its country's model

- **`furniture/library/countries.json`** lists, for a general model, the model that stands for it in a country (ISO 3166-1 alpha-2 code).
- **The country is the region's** (`config/regions/*.yml`), as for the signals (ADR 0122) and the sign side (ADR 0121): a style may be used in any region.
- **Only general names have entries.** A style that names `post_box_us` gets it everywhere. A style that names `post_box` gets the local one.
- **First entries:** `fire_hydrant` becomes `fire_hydrant_plate` in NZ, GB, IE and AU. `post_box` becomes `post_box_us` in US, `post_box_pillar` in GB, and `post_box_yellow` in FR, DE, CH, AT, ES, SE, GR, BR, LU, TR, UA and CY.
- **Adding a country** is one line, plus a model if the look is new.
- **Which objects are swapped:** the mapped objects named in `furniture.classes` only. Rule lamps, signs, signals and parked cars are left out on purpose: none has a country entry yet, signals have their own table, and a sign's look by country is a later step.
- **Guarded like the models:** `library.lock` holds the sha256 of `countries.json` and `signals.json`, and a test compares them. A change to either table is a new library VERSION, which is in the furniture fingerprint, so site builds rebuild.

The signals keep their own table (`signals.json`) for now, because a signal's model is not named in the style's `classes`. The two can be joined later without changing a style key.

### Off by default

- No shipped style names the new classes. A test checks it.
- The swap changes nothing for the models that existed: none has an entry.
- Plan §5.4 is unchanged: these are furniture features like the others.

## Results (2026-12-26)

Three sites built without and with the ten classes above, the other H options on in both (validator: 0 errors, 0 warnings on all six products).

| | Porirua | Christchurch 500 m | Kaiapoi |
|---|---|---|---|
| Objects placed | 145 | 25 | 7 |
| of which hydrant plates | 128 | 18 | 3 |
| others | 13 information boards, 2 drinking fountains, 1 post box, 1 waste container | 3 drinking fountains, 2 vending machines, 1 information board, 1 street cabinet | 4 post boxes |
| Furniture layer | 3.875 → 4.018 MB | 0.242 → 0.268 MB | 2.207 → 2.221 MB |
| Product | 126.38 → 126.54 MB (+0.12%) | 7.441 → 7.483 MB (+0.6%) | 169.36 → 169.39 MB (+0.02%) |
| Mean frame time, 8 fixed views | 769 → 808 ms | 327 → 329 ms | 1,425 → 1,421 ms |

- **Frame times** are software rendering on the workstation; the differences are within the run-to-run spread.
- **Seen** (`docs/evidence/street-realism/objects/pairs.jpg`, camera 5 m from the object): the yellow plates lie flat on the berm beside the kerb; the drinking fountain, information board, waste container and post box stand upright on the ground at a believable size. The Christchurch vending machine is seen side on, because it faces another street.
- **Not seen in every view:** of 17 views picked at new objects, 5 show nothing new: the camera stood inside a building or behind a tree (3), and a Kaiapoi plate and post box were outside the frame after the move off the carriageway (2).
- **Models** (`objects/models.jpg`): the 13 side by side, including the four country models that no New Zealand build places.
- **No utility poles, recycling bins or charging stations** are mapped in the three areas, so those models are checked by the unit tests and the model sheet only.

## Limits

- **Gates, lift gates and blocks are not in this step.** They are mapped on the way they close, and the furniture rule would move them to its edge. They need their own rule (across the way), which comes next.
- **Colours are a first guess per country.** Post boxes are not yellow everywhere in the countries listed, and hydrant colours vary inside the United States. The table can take finer entries.
- **A hydrant plate is drawn where the map has the point,** moved off the carriageway like other furniture. Real covers are often in the road.
- **Vending machines, charging posts and information boards have no content:** no brand, screen or map.
- **Not drawn:** bicycle rental docks, ATMs, artwork, fountains, toilets and catenary masts.

## Alternatives considered

- **A style key per class for the country choice:** every style would need copying per country, the reason given in ADR 0122.
- **One hydrant everywhere:** a pillar hydrant on a New Zealand street is wrong in every view.
- **Leaving underground hydrants out:** the plate is 12 triangles and is what a person sees.
