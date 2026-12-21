# Seasons: the time slider

The viewer's **Season** panel recolours the detailed trees through the year: leaf-out,
summer, autumn colour and leaf-off (ADR 0092). It needs seasonal data in the product. A
product without it shows the panel disabled, with a pointer to this page.

## Building a product with the slider

Three settings are needed for now. A single switch, and site temperatures derived
automatically, are planned (the owner on hub #32).

1. **Detailed trees.** Turn vegetation instancing on in the pipeline config passed with
   `--config` (ADR 0082, 0086):

   ```yaml
   vegetation:
     instancing:
       enabled: true
   ```

2. **A style with the slider.** Its `tree.season.mode` is `time_slider`. Use
   `styles/eastern-ontario.json`, or copy its `tree.season` section into your own style:

   ```json
   "season": {"mode": "time_slider", "transition_as": "leaf_on", ...}
   ```

3. **The site's monthly mean temperatures**, in the source profile (twelve values in
   °C, January first, with their source):

   ```yaml
   pipeline:
     vegetation:
       phenology:
         monthly_c: [-9.49, -8.08, -2.44, 5.38, 13.14, 18.37, 21.02, 20.13, 16.04, 9.01, 2.22, -4.53]
         source: "ERA5 1991-2020 monthly means at 45.45 N, 75.68 W (Open-Meteo archive API, CC BY 4.0; Copernicus C3S)"
   ```

   `config/sources/profiles/ca-ottawa-rockcliffe.yml` is a working example.

Then build as usual, for example:

```bash
pixi run 3dgeo-tiles build --aoi <aoi.geojson> --profile <profile.yml> \
  --style styles/eastern-ontario.json --config <pipeline-with-instancing.yml>
```

## Using the slider

- Drag **Season** to a day of the year, or tick **follow clock** to follow the viewer's
  clock.
- The URL parameter `season=` sets the start: a date as `MM-DD`, `clock` to follow the
  clock, or `off` to leave the trees uncoloured.
