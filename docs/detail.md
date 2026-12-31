# Street detail, seasons and vehicles

A default build draws what the sources observe, with a neutral look. Three switches of `3dgeo-tiles build` add more. They are off by default, and you can use any of them together.

| You want | Add to `build` | What it costs |
|---|---|---|
| **Street detail:** kerbs, raised footpaths, zebra crossings, textured roads and ground, waves, street furniture, and building styles by region | `--style detailed`, or `--detail` with a regional style | About 11% larger and 16% slower at Kaiapoi |
| **Seasons:** a slider in the viewer that takes the trees through the year | `--season time-slider` | About 50% larger at Kaiapoi, and a download of about 240 MB, once |
| **Vehicles:** parked cars | `--vehicles`, with one of the street detail options | Not measured alone; the 11% above includes them |

**Seasons and vehicles are not part of the `detailed` preset.** Seasons alone cost twice what the project allows for optional detail. Vehicles come and go, and you may want to add your own, for example in a game ([ADR 0155](decisions/0155-detailed-preset.md)).

## Everything at once

```bash
pixi run fetch-library     # once: the tree models that the seasons need

pixi run 3dgeo-tiles acquire --style detailed \
    --aoi <aoi.geojson> --profile <profile.yml>

pixi run 3dgeo-tiles build --style detailed --season time-slider --vehicles \
    --aoi <aoi.geojson> --profile <profile.yml> --output build/
```

Leave out `--season time-slider` or `--vehicles` if you don't want them.

## Street detail

**Give `--style detailed` to `acquire` too.** The building styles need two sources from OpenStreetMap that no profile lists: boundaries and landmark tags. Without the boundaries, the build stops at once and says that the lock has no `osm.boundaries` source. This can also happen after a full `acquire`, if OpenStreetMap's server was too busy to answer. To add only those two to a source lock that you have:

```bash
pixi run 3dgeo-tiles acquire --only osm.boundaries --only osm.way_tags --style detailed \
    --aoi <aoi.geojson> --profile <profile.yml>
```

**The furniture is what OpenStreetMap has mapped,** read through Overture's `infrastructure` data: lamps, power poles, benches, bollards, bins, bus stops, bicycle stands, and give-way and stop signs. A street with none mapped gets none. Every shipped profile has this source, but the small sample of [GETTING-STARTED.md](GETTING-STARTED.md) doesn't, so the sample shows no furniture.

### With a regional style

`--style detailed` starts from the default style. In a place with a style of its own, use that style with `--detail`, in both commands:

```bash
pixi run 3dgeo-tiles acquire --style styles/sonoran.json --detail --aoi ... --profile ...
pixi run 3dgeo-tiles build --style styles/sonoran.json --detail --aoi ... --profile ... --output build/
```

The style keeps its own walls, hedges, trees and colours, and gains only the detail that it lacks. At Catalina, in the Sonoran desert, `--style detailed` alone drew 29 km of hedges.

[Choose a style](ADD-A-LOCATION.md#choose-a-style) lists the regional styles.

## Seasons

`--season time-slider` works with every style, with or without street detail. It turns on the detailed trees, finds the site's monthly temperatures and makes the viewer's **Season** panel active. [seasons.md](seasons.md) explains how it works and how to use the slider.

The product holds only the tree models it uses. A small area can still grow a lot: the 200 m sample is 1.8 MB with street detail, 12.5 MB with seasons as well, and 88 MB with `styles/canterbury.json`, which names many more kinds of tree.

## Vehicles

`--vehicles` parks cars in mapped spaces, in car parks and at the kerb. It needs a style with street furniture, so use it with `--style detailed` or `--detail`. With any other style, the build stops and says so.

## Which options a product was built with

The style's name in `qa/qa-report.md` shows it: `detailed`, `sonoran-detailed` or `sonoran-detailed-vehicles`. The seasons don't change the name.

## Through the API

A build request can name the style `detailed`. `--detail`, `--vehicles` and the seasons need the command line for now.
