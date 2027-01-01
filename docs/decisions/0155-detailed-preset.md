# ADR 0155: the `detailed` preset

- **Status:** accepted, 31 December 2026: the owner approved both points, the street detail in a shipped style and seasons left out, with the seasons switch clearly documented as available, and vehicles left out behind their own switch (hub #65, 00:20Z, 31 December)
- **Date:** 31 December 2026
- **Workstream:** Phase 2 (`3dgeo-tiles`); the street detail is workstream H's (`procgen`), who reviews the furniture and road parts
- **Related:** ADR 0120 (the 25% budget for opt-in detail), ADR 0144 (`--style auto`), ADR 0112 (street furniture), ADR 0104 (seasons), ADR 0151 (species from land cover), `docs/reference/defaults.md`

## Context

The v1.0 plan's item V1 asks for "one supplied preset, `detailed`", which "turns on seasons, style packs (`--style auto`) and the street detail within the 25% size budget". Optional features stay off by default.

Until now, the owner's rule was that workstream H's street-detail keys appear in no shipped style until H is reviewed, so a user had to write their own style to see them. The approved plan item asks for a shipped preset with them, so this ADR names that change for the owner.

Procgen measured a draft at Kaiapoi (30 December): the street detail added 9% to the product's size and 15% to the build time. Seasons added about 50% on their own.

## Decision

1. **The preset is a style file,** `styles/detailed.json`, chosen with `--style detailed` on the command line, or style `detailed` in an API request. It is today's `styles/default.json` with nothing changed, plus:
   - `building.pack: {id: auto, boundaries: osm}`: a building style pack for each building, chosen by the OpenStreetMap boundary it stands in, as `--style auto` does;
   - the street detail as procgen measured it:
     - `furniture`: mapped street lamps, power poles, benches, bollards, waste baskets, bus stops (with a shelter where tagged) and bicycle parking; give-way and stop signs;
     - `road.kerb`, `road.footpath`, `road.markings.crossings` and `road.detail`;
     - `ground.detail` and `ground.contact_shadow`;
     - `water.waves`.
2. **What it leaves out:**
   - **`furniture.rule_lamps`** (lamps every 45 m on streets with none mapped): the preset draws what is mapped, and the spacing was set on New Zealand streets.
   - **Seasons:** they stay their own switch, documented as available (owner): a style with a `tree.season` section, as in `styles/canterbury.json`, or a site profile that sets one. They add about 50% at Kaiapoi, twice the 25% budget. This departs from the plan's wording, and the owner accepted it.
   - **Species from land cover and the low plants placed by it** (ADR 0151): they stay their own switch (`vegetation.species_from_land`). The switch changes the trees too, it needs land-cover sources that no shipped profile lists yet, and outside the biomes with low-plant lists it plants nothing. A later preset can add it once the profiles carry those sources.
   - **Vehicles** (owner, 31 December): parked cars, in mapped spaces, in rows generated in car parks (ADR 0116) or at the kerb (ADR 0134). They are transitory, and leaving them out lets a user add their own vehicles, for example in a game. **`--vehicles`** adds them to any style with street furniture (`build --style detailed --vehicles`), with the values the preset first had (`style.VEHICLES`). The style's id then ends in `-vehicles`, so `style_profile` says so. On a style without furniture, the flag is an error, not a silent no-op.
   - The furniture classes procgen didn't measure (gates, signals, wires and the newer models such as post boxes).
3. **Its sources are fetched with it.** `acquire --style detailed` adds `osm.boundaries`, which the pack by region chooses by, and `osm.way_tags`, which the landmark looks match (church, castle, mosque, stadium; ADR 0131, 0133, 0136). Before this, no shipped profile listed `osm.way_tags`, so every styled build gave its landmarks ordinary looks: the owner saw the Grossmünster in Zurich with office windows (hub #65, 30 December). `sources.config.style_sources` now reads any style file or preset, and adds:
   - for a style with building packs (`--style auto`, a preset, or a file naming a pack): `osm.way_tags`;
   - under a pack by region: also its boundary source.
4. **Checked by tests:**
   - the preset keeps every value of `default.json`, and adds only the keys above;
   - `--style detailed` loads it, and it adds `osm.boundaries` and `osm.way_tags`; `--style auto` adds `osm.way_tags` too;
   - the tests that say "no shipped style sets the street detail" leave the preset out by name (`style.PRESETS`), so any other shipped style is still checked;
   - the preset has no parked cars; `--vehicles` adds them and renames the style, and fails on a style without furniture.

## Measured

Kaiapoi, built from the same code and the same source lock, with the default style and with the preset:

| | Default | `detailed` | Change |
|---|---:|---:|---:|
| Product size | 141.5 MB | 157.0 MB | +11% |
| Tile files (GLB) | 505 | 565 | +60 |
| Buildings layer | 21.2 MB | 27.2 MB | +29% |
| Transport layer | 5.8 MB | 9.2 MB | +59% |
| Terrain layer | 38.5 MB | 41.0 MB | +7% |
| Furniture layer | none | 2.2 MB | new |
| Water layer | 1.1 MB | 1.4 MB | +32% |
| Vegetation and barriers | 70.9 MB | 70.8 MB | none |
| Stage time, summed | 416 s | 482 s | +16% |
| Peak memory | 3.3 GB | 3.3 GB | none |
| QA and validator | pass, 0 errors, 0 warnings | pass, 0 errors, 0 warnings | |

- **Build:** 0.281.2 with this branch, source lock `kaiapoi-preset` (kaiapoi-poc's, plus `osm.boundaries` and `osm.way_tags`). Products are `d2bf9e9cd03670c1` (default) and `df3611f8b768824e` (`detailed`).
- **Stage time** is the sum of the stages' own times from `qa/stages.json`. The wall-clock times include waits for the heavy-job lock, so they are not compared. The most time goes to the buildings stage (85 to 145 s), which draws the facades, doors and pack looks.
- **Both are within the plan's budget** of 25% more size and time.
- **These figures include parked cars**, which the preset then left out (owner, 31 December), so without them it's a little smaller. Kaiapoi has car parks, so the furniture layer's 2.2 MB is an upper bound.

## Consequences

- **A user gets the street detail with one option,** and the default product doesn't change.
- **Seasons aren't in the preset.** The plan put them there, but with them the preset would be well over the 25% budget. The owner confirmed this, asking that the seasons switch be documented clearly (the docs agent's settings and products pages).
- **Vehicles are a switch of their own,** `--vehicles`. An API request has no such field yet; V6 settles that with the rest of the contract.
- **The street detail is shipped before workstream H's review is finished.** It is opt-in, behind `--style detailed`, and its keys are those already reviewed in their own PRs.
- A new street-detail key reaches preset users only when it is added to `styles/detailed.json`, with a measured build.

## Update, 31 December 2026: the street detail on a regional style (register row 64, accepted)

A build takes one style, so `--style detailed` replaced a site's regional style: at Catalina it drew 1,370 hedges (29 km) and 305 picket fences in the Sonoran desert, where `styles/sonoran.json` has walls and desert trees (found by flora, checked by review). **`--detail`** adds the preset's street detail to any style: what `styles/detailed.json` adds to `styles/default.json` is added where the chosen style has none of its own, so a regional style keeps its own barriers, trees and colours. `--style styles/sonoran.json --detail` gives the style `sonoran-detailed`. `--style detailed` is unchanged, and is the same as `--style default --detail`. The owner approved it (hub #65, 11:40Z, 31 December: "the style is part of the detail and we keep the region appropriate"), so a site with a regional style is built with it and `--detail`.

## Update, 31 December 2026: the plant library's trees are in the preset (owner)

The preset left out seasons, and with them the plant library's trees, because only `--season` turned instancing on. The ADR didn't say so, and the full-detail site builds of 31 December drew only the plain tree forms (found by flora). The owner then asked for the library trees and ground cover in `detailed`, and raised the opt-in target to 40% (ADR 0120, update).

- **`tree.library_models: true`** in `styles/detailed.json` turns instancing on, as `--season` does. `--detail` carries it to a regional style. A build with it needs `3dgeo-tiles fetch-library`.
- **Cost at Kaiapoi:** +29% over the detailed build so far (155.6 → 200.3 MB), +73 s.
- **Ground cover** waits for flora's test of species from the land map at Kaiapoi and Zurich (ADR 0151). The Kaiapoi list used in the first test can't serve other sites, and the land map also changes the trees and needs the ecoregion source in every site's profile. The owner sees that test before it goes in.
