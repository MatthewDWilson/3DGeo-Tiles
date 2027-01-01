# Street detail, seasons and vehicles

A default build draws what the sources observe, with a neutral look. Three switches of `3dgeo-tiles build` add more. They are off by default, and you can use any of them together.

| You want | Add to `build` | What it costs |
|---|---|---|
| **Detail:** kerbs, raised footpaths, zebra crossings, textured roads and ground, waves, street furniture, building styles by region, and trees with real branches and leaves up close | `--style detailed`, or `--detail` with a regional style | About 40% larger at Kaiapoi, and a download of about 260 MB, once |
| **Seasons:** a slider in the viewer that takes the trees through the year | `--season time-slider` | About 5% more on top of the detail. Without it, the slider brings the same trees and the same download |
| **Vehicles:** parked cars | `--vehicles`, with one of the street detail options | At most 2 MB at Kaiapoi |

**Seasons and vehicles are not part of the `detailed` preset.** Each has a switch of its own. Vehicles come and go, and you may want to add your own, for example in a game ([ADR 0155](decisions/0155-detailed-preset.md)).

**What the detail costs,** measured at Kaiapoi (5.3 km²) on 1 January 2027 ([ADR 0120](decisions/0120-opt-in-budget.md)):

| Build | Product | Against the default |
|---|---:|---:|
| Default | 144 MB | |
| `detailed`, before it had the library's trees | 156 MB | +8% |
| `detailed` | 200 MB | +39% |

The trees also take longer to draw. In five views, a frame took 72 ms with them and 53 ms without. The test setup adds time of its own to every frame, so compare the two with each other only.

## Everything at once

```bash
pixi run fetch-library     # once: the tree models

pixi run 3dgeo-tiles acquire --style detailed \
    --aoi <aoi.geojson> --profile <profile.yml>

pixi run 3dgeo-tiles build --style detailed --season time-slider --vehicles \
    --aoi <aoi.geojson> --profile <profile.yml> --output build/
```

Leave out `--season time-slider` or `--vehicles` if you don't want them.

## Detail

**Fetch the tree models first,** with `pixi run fetch-library`. Without them, the build stops at once and says so. [seasons.md](seasons.md#get-the-tree-models) says what the command downloads.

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

`--season time-slider` works with every style, with or without street detail. It finds the site's monthly temperatures and makes the viewer's **Season** panel active. It also turns on the library's trees; with `--style detailed` or `--detail` you already have them. [seasons.md](seasons.md) explains how it works and how to use the slider.

## Tree models in the product

The product holds only the tree models it uses. A small area can still grow a lot. This is the 200 m sample of [GETTING-STARTED.md](GETTING-STARTED.md), built with version 0.309.1:

| Build | Product | Tree models in it |
|---|---:|---:|
| Default | 1.6 MB | none |
| `--style detailed` | 9.8 MB | 7.4 MB |
| `--style detailed --season time-slider` | 9.9 MB | 7.4 MB |
| `--style styles/canterbury.json --detail` | 88.5 MB | 85.7 MB |

The Canterbury style names many more kinds of tree, so it needs many more models.

## Vehicles

`--vehicles` parks cars in mapped spaces, in car parks and at the kerb. It needs a style with street furniture, so use it with `--style detailed` or `--detail`. With any other style, the build stops and says so.

## Which options a product was built with

The style's name in `qa/qa-report.md` shows it: `detailed`, `sonoran-detailed` or `sonoran-detailed-vehicles`. The seasons don't change the name.

## Through the API

A build request can name the style `detailed`. `--detail`, `--vehicles` and the seasons need the command line for now.
