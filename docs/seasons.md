# Seasons: the time slider

The viewer's **Season** panel recolours the detailed trees through the year: leaf-out,
summer, autumn colour and leaf-off (ADR 0092). It needs seasonal data in the product. A
product without it shows the panel disabled, with a pointer to this page.

## Building a product with the slider

Add `--season time-slider` to the build (ADR 0103):

```bash
pixi run 3dgeo-tiles build --aoi <aoi.geojson> --profile <profile.yml> \
  --config <pipeline.yml> --season time-slider
```

The switch does three things:

1. **Detailed trees:** it turns vegetation instancing on. The tree models must be in the
   folder named by `vegetation.instancing.models_dir` in the pipeline config passed with
   `--config` (ADR 0082, 0086); without it the build stops at once and says so:

   ```yaml
   vegetation:
     instancing:
       models_dir: ~/3dgeo-data/spikes/instancing/models
   ```

2. **The style:** it sets the style's season mode to the slider. Any `--style` works. A
   style without a season block gets Canterbury's deciduous shares and leaf-off colours;
   trees keep their positions and models.

3. **The site's monthly mean temperatures**, which set the dates of leaf-out and autumn
   colour. The build prints where they came from:
   - `config`: a `phenology` block in the source profile (below) always wins;
   - `cache`: fetched before, under `$THREEDGEO_DATA_DIR/climatology`;
   - `bundled`: the test sites (Porirua, Christchurch, Kaiapoi, Auckland, Northland
     rural, Franz Josef, Ottawa, Burlington, Tucson, Catalina Foothills, Luxembourg,
     Zurich), within 25 km;
   - `fetched`: one request for ERA5 1991-2020 values at the AOI centre (Open-Meteo, no
     key; CC BY 4.0, Copernicus C3S), cached for next time;
   - `latitude`: no network and nothing else: an estimate from latitude, marked low
     confidence.

To set the temperatures yourself, put twelve values in °C, January first, with their
source, in the source profile:

```yaml
pipeline:
  vegetation:
    phenology:
      monthly_c: [-9.49, -8.08, -2.44, 5.38, 13.14, 18.37, 21.02, 20.13, 16.04, 9.01, 2.22, -4.53]
      source: "ERA5 1991-2020 monthly means at 45.45 N, 75.68 W (Open-Meteo archive API, CC BY 4.0; Copernicus C3S)"
```

`config/sources/profiles/ca-ottawa-rockcliffe.yml` is a working example. Without
`--season`, a style whose `tree.season.mode` is `time_slider` (for example
`styles/eastern-ontario.json`) with instancing enabled still builds the slider, as before.

## Which trees lose their leaves

Each tree is evergreen or deciduous, decided by the first of these that knows (ADR 0104):

1. its species, where the build drew one and the species table knows its leaf habit;
2. a **species area** you supply (below);
3. the Copernicus forest map (evergreen or deciduous, broadleaf or needleleaf), for trees
   of the map's leaf type;
4. the style's share for the tree's shape (Canterbury's, if the style has none).

The build's `vegetation_qa.json` counts how many trees each source decided.

### Species areas

Land cover often misses local forest types, for example NZ native bush, which is mostly
evergreen. Draw polygons in any GIS and save them as GeoJSON (longitude, latitude). Each
polygon gives `species_weights` (names and weights, as in a style), `deciduous_share`
(0 to 1), or both:

```json
{"type": "FeatureCollection", "features": [{
  "type": "Feature",
  "properties": {"name": "hillside bush",
                 "species_weights": {"Kunzea robusta": 3, "Melicytus ramiflorus": 3, "Coprosma": 2},
                 "deciduous_share": 0.02},
  "geometry": {"type": "Polygon", "coordinates": [[[174.848, -41.135], ...]]}}]}
```

Then name the file, its licence and its attribution in the source profile's `pipeline:`
block or the `--config` file:

```yaml
vegetation:
  species_areas:
    path: ~/porirua-bush.geojson
    licence: CC-BY-4.0
    attribution: "Drawn by ... over the LINZ imagery"
```

- **Inside a polygon:** its species replace the style's, and its share decides any tree whose species doesn't. The first polygon in the file wins where polygons overlap.
- **Credits:** the file is credited in the product's ATTRIBUTION.md, and in each tree's `licence_refs`.
- **Errors:** a species name the table doesn't know stops the build, with the name shown.
- **Example:** `docs/examples/porirua-native-bush.geojson`.

## Using the slider

- Drag **Season** to a day of the year, or tick **follow clock** to follow the viewer's
  clock.
- The URL parameter `season=` sets the start: a date as `MM-DD`, `clock` to follow the
  clock, or `off` to leave the trees uncoloured.
