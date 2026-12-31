# ADR 0159: structures and the other missing OpenStreetMap items (V2b)

- **Status:** proposed, 31 December 2026. It adds a value to `feature_type`, which is part of the output contract (plan §5.6), so it waits for the owner's approval.
- **Date:** 31 December 2026
- **Workstream:** Phase 2 (`3dgeo-tiles`, coordinator), with flora, procgen, review, m12 and styles for their items, and docs for the evidence
- **Related:** `docs/V1-PLAN.md` item V2b; ADR 0150 (evidence fields); ADR 0154 (building parts); ADR 0155 (the `detailed` preset); ADR 0112 (street furniture); ADR 0120 (the 25% budget for opt-in detail); V5d (`--osm-match`); `docs/reference/osm-tag-usage.md`

## Context

The owner asked for all or most of the common OpenStreetMap tags with a physical form that we don't draw, each with a test area (hub #65, 02:07Z and 02:24Z, 31 December). The V1 plan item V2b says this ADR comes first, and that docs' counts are its evidence.

The evidence, gathered on 31 December from Overture 2026-12-16.0, is in three parts:
- **Docs** counted the items in three boxes: Wellington, Zurich and the Tararua wind farm.
- **Docs** compared OpenStreetMap tags with OSM2World's list of supported tags.
- **Flora** measured towers, tanks, masts and pylons in seven boxes.

The figures below are theirs.
- **Heights are rarely mapped.** None of the 36 communication towers in Wellington has one, nor any of its 26 pylons. Only 25 of Tararua's 178 turbines and 465 of 1,037 free-standing masts have one.
- **Most tanks are already drawn.** Of 5,171 tanks, silos and water or cooling towers, 5,139 stand on a building outline covering at least 70% of them.
- **The Overture class is not always enough:** `generator` covers wind and solar, and `artwork` covers statues and murals. The source tags tell them apart.
- **Pitches are drawn as grass.** That's 2.9 million uses of `leisure=pitch`. Overture's land use already carries `sport` and often `surface`, and 109 of Wellington's 194 courts have one.
- **Not in Overture:** speed humps, doors, turn arrows, cycle lanes and golf pins.

## Decision

### 1. One new feature type, `structure`

- **What it covers:** built things that are neither a building nor street furniture.

  | Group | Classes |
  |---|---|
  | Decks | `pier`, `breakwater`, `platform` |
  | Containers | `storage_tank`, `silo`, `water_tower`, `cooling_tower` |
  | Towers | `communication_tower`, `mobile_phone_tower`, `observation`, `lighting`, `mast` |
  | Power | `power_tower`, `portal`, `wind_turbine` |

- **Its `class`** is the Overture class, with two exceptions:
  - `wind_turbine` is a `generator` whose source tags say `generator:source=wind`. Other generators are left out.
  - a mast mapped only in OpenStreetMap keeps the OpenStreetMap value.
- **Why one type and not several:** a program reading the products has one new value to handle, and later kinds add only a class.
- **Layer and stage:** structures get their own layer and stage, `structures`. It is optional, like furniture (ADR 0112): it runs only when the style has a `structure` section, so products without one keep their fingerprints.
- **The `detailed` preset** gets the section once the first structure PR is reviewed.
- **Budget:** structures count towards the 25% budget for opt-in detail (ADR 0120).

### 2. Where the other items go

| Items | Where | Why |
|---|---|---|
| Small things: statues and fountains, golf pins, and the pylon wires (`power_line`, already furniture) | **Furniture**, new classes | They are street-scale objects with a point or a short line. |
| Runways, taxiways, aprons, helipads and bus stations | **`road`**, new classes | They are paved surfaces with a width and markings, and can be clicked. |
| Sports pitches by `surface` and `sport` | **The ground**: new terrain classes, no feature | They are coloured areas. Court lines come later, as markings. |
| Markings (turn arrows, cycle lanes, court lines), speed humps, doors, roof shapes and building parts | **No new feature** | They change a road or a building that exists. A building keeps its ID when its parts are drawn (ADR 0154). |

Further rules:
- **Platforms:** Overture gives railway and bus or tram platforms the same class. Only a platform whose source tags include `railway` is a raised deck (`structure`, `platform`). One tagged only `highway=platform` or `public_transport=platform` is left as it is drawn today (325 and 247 of Zurich's 524 platforms).
- **Items mapped as lines** get a default width from `config/pipeline.yml` when no `width` is mapped: piers, breakwaters, platforms and taxiways (none of Wellington's 81 taxiways has a width). The item's PR sets the value from its test site.
- **Statues:** only an `artwork` whose `artwork_type` is `statue`, `sculpture` or `bust` becomes one, so murals don't become statues. Drinking fountains (`drinking_water`) are small posts, not basins.
- **Helipads:** one that lies on a building outline is left out (4 of 6 in Wellington, 4 of 5 in Zurich).

### 3. Never draw a thing twice

These are flora's rules, from its measurements. An item mapped as an area has two numbers:
- **overlap:** the part of the item that lies on a building outline;
- **share:** the part of the building that the item fills.

| Item | Rule |
|---|---|
| A tank, silo, water tower or cooling tower with overlap < 0.2 | Drawn as a structure, so a free-standing tank appears. |
| ... with overlap 0.2 to 0.5 | Nothing is added; QA counts it. |
| ... with overlap > 0.5 and share ≥ 0.5 | The building is the thing. No structure is added, and the building may get the matching look (styles). |
| ... with overlap > 0.5 and share < 0.5 | Nothing is added, and the building keeps its own look, so a small tank on a roof doesn't give the whole building the tank look. |
| A tank mapped as a point on a building | The building is the thing. |
| A point tower on a building under 150 m² that is round (4πA/P² > 0.88) or at least 20 m tall | The building is the tower (10 of 81 cases measured). |
| A mast or antenna on a building | Starts at the roof. Its height is measured from the ground if the mapped height is greater than the roof's, and is its own length otherwise; with no height mapped, 11 m above the roof. |

Two more cases:
- **Breakwaters and piers:** with LiDAR, the ground model may already hold them. Their stage first measures the share of the outline more than 0.5 m above the water, and draws only a deck that the ground doesn't already show.
- **Marinas:** they stay coloured as grass only on land, never over water. QA checks this at Wellington.

### 4. Heights and shapes

- **Height, in order:**
  1. a mapped tag (`height`, or `ele` plus the tag);
  2. LiDAR: a high percentile of the non-ground points within the item, where the site has LiDAR;
  3. a default per class, in `config/pipeline.yml`, from the measured quartiles where there are any (free-standing masts: 27 m; pylons: see below).
- **Pylon shape and height, in order:**
  1. `design` or `structure`, where mapped;
  2. the site's LiDAR, for the height;
  3. a table by region, voltage and `circuits` (rather than `cables` alone), which flora supplies from LiDAR. The same voltage differs by region: at 220 kV, Christchurch has lattice towers (median 34 m), and at 230 kV Tucson has H-frames (median 20 m). Tucson's 46 kV supports are single poles;
  4. a default.

  The pylon stage reads the power lines for the direction and the voltage. Each pylon model's record gives the wire attachment points, which procgen's wires use: each end of a span uses its own pylon model's points.
- **Turbines:** a mapped height or rotor diameter, or the LiDAR height. Otherwise a default for the hub height and the rotor.

### 5. Evidence (ADR 0150)

Every structure and every new furniture or road class fills the four evidence columns:

| Column | Value |
|---|---|
| Position | `observed` (it is mapped) |
| Shape | `invented`, unless a mapped `design`, `roof:shape` or outline gives it |
| Height | `observed` from a tag or LiDAR; `modelled` on a modelled surface; `invented` for a default |
| Appearance | `invented` |

All of these are mapped objects, so `--osm-match` (V5d) keeps them.

### 6. Sources

- **Overture** gives most items, in its `infrastructure` and `land_use` themes, which we already download. The source tags we keep tell wind from solar and statues from murals.
- **Our own OpenStreetMap request** gives the rest. It is a new optional source, `osm.features`, fetched over Overpass like `osm.way_tags`, with the same endpoint override, and pinned in the lock by a digest of its keys:
  - `traffic_calming`, `entrance`, `golf=pin`;
  - `turn:lanes`, `cycleway*`, `step_count`, `fence_type`.

  A build without it draws everything else.

### 7. Test sites

Each item's PR shows its pictures through the real viewer, on a site that has the item. The test sites are those in the V1 plan:

| Site | What it tests |
|---|---|
| Wellington, 8 × 9 km | Most items: the airport, piers, breakwaters, tanks, pylons, platforms, bus stations, marinas, golf courses and courts |
| Tararua | Turbines and pylons |
| Manhattan, small area | Building parts, without LiDAR |

### 8. The contract change

- **The change:** `feature_type` gains `structure`, and `class` gains the values above. This is the only contract change in this ADR.
- **Schema:** the metadata schema goes to 1.8.0 with the first PR that writes a structure, and the seasonal schema to 1.9.0. 1.7.0 is already the seasonal form of 1.6.0, the pattern since 1.3.0.
- **Products:** those without structures don't change.

## Consequences

- One ADR covers V2b, so each item's PR refers to it and doesn't repeat the rules. An item that needs a rule this ADR doesn't give adds it here, by a PR the coordinator reviews.
- The items are shared out in the V1 plan.
- Building the structure stage is the coordinator's job, with flora's tanks, masts, turbines and pylons as its first users. Review's piers and platforms follow on the same stage.
- QA gains counts per structure class:
  - how many were drawn, and how many were left out as already part of a building;
  - how many got their height from a tag, from LiDAR or from a default.
- **Not decided here:** roads through buildings (`tunnel=building_passage`), steps drawn as treads, tram rails set in the road, bridge pillars, flagpoles and billboards, and fence types. These are OSM2World's remaining gaps, in docs' order. They wait until after v1.0, unless the owner adds them.
