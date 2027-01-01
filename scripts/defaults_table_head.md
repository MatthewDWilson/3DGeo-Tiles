# Settings and their defaults

Every setting in `config/pipeline.yml`, with its default and the reason the file gives
for it. ADR numbers and plan sections are the evidence. A changed default is recorded
in an ADR with a build before and after it (v1.0 plan, V1).

This page is written by `python scripts/defaults_table.py`, and a unit test fails when it
is out of date. Style values (colours, archetypes, seeds, building styles) are in the
style profile, `styles/default.json`. Source choices are in each site's profile.

## Optional features

Optional features are off by default, so a default product shows what the sources
observe and what the plan requires. Each is turned on by a setting, the style or a build
option.

| Feature | Default | Turned on by | Why it is off |
|---|---|---|---|
| Detailed trees up close (ADR 0082, 0086, 0101) | off | `vegetation.instancing.enabled: true`; the `detailed` preset, `--detail` and `--season` set it | Needs the tree library (about 260 MB to fetch), and products link to its models. |
| Seasons (ADR 0104) | off | a style with a season block; `build --season` | Turns on the detailed trees, so products are much larger. On top of the `detailed` preset it adds about 5% at Kaiapoi. |
| Building styles by region (ADR 0144) | off | `build --style auto` | Styles are opt-in, never a region's default (owner). |
| The `detailed` preset (ADR 0155) | off | `build --style detailed` | The default style plus street detail (pavements, kerbs, furniture, facade detail, water surface), building styles by region and the tree library's models. About 39% larger at Kaiapoi. Needs the tree library (`3dgeo-tiles fetch-library`). No seasons, no vehicles: each has its own switch ([how to combine them](../detail.md)). |
| Street detail on a regional style (ADR 0155) | off | `build --style styles/<region>.json --detail` | Adds the preset's street detail to a style that keeps its own look. |
| Vehicles (ADR 0155) | off | `build --vehicles` | Parked cars in mapped spaces, car parks and at the kerb, for a style with street furniture (for example `--style detailed`). Left out of the preset as transitory. |
| Street furniture (ADR 0112) | off | a style with a `furniture` section | Mostly modelled, not observed. |
| Ground cover tufts (ADR 0135) | off | a style with a ground cover section, or `vegetation.species_from_land: true` | Modelled detail. |
| Species from land cover (ADR 0151) | off | `vegetation.species_from_land: true` | Changes the trees drawn and adds low plants. It needs land cover sources, a list of named trees, or both. |
| City model files (ADR 0053, 0054) | off | `build --citymodel` | An extra product (CityJSON, and CityGML with `--citymodel-xml`). |
| Feature table as a GeoPackage | off | `build --gpkg` | An extra file; the Parquet table is always written. |
| Mid-level canopy surfaces (ADR 0049) | **on** | `vegetation.mid_canopy.enabled` | Standard since #52. |
| Hedge leaf cards (ADR 0102) | **on** | `barriers.hedge_cards.enabled` | Standard. |

`vegetation.species_from_land` is not written in `config/pipeline.yml`: the code reads
it as `false` when it is absent. Every other switch above is in the file or the style.

