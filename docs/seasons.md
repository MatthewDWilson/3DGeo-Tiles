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

The build needs the tree models, which are a separate download.

### Get the tree models

You need these only to *build* a product with the slider, not to view one.

1. **Download the library** from the [3DGeo-Flora releases](https://github.com/MatthewDWilson/3DGeo-Flora/releases), and check that it arrived whole. Use the newest release:

   ```bash
   V=1.42.0
   curl -LO https://github.com/MatthewDWilson/3DGeo-Flora/releases/download/v$V/3dgeo-flora-trees-$V.zip
   curl -LO https://github.com/MatthewDWilson/3DGeo-Flora/releases/download/v$V/3dgeo-flora-trees-$V.zip.sha256
   sha256sum -c 3dgeo-flora-trees-$V.zip.sha256
   unzip 3dgeo-flora-trees-$V.zip -d ~/3dgeo-data/trees
   ```

   It is 241 MB, and 381 MB unzipped.
2. **Check that it fits your version of 3DGeo-Tiles:**

   ```bash
   T=~/3dgeo-data/trees/3dgeo-flora-trees-$V
   pixi run python scripts/library_build.py --models-dir $T/models --textures-dir $T/textures
   ```

   The last line should end with `0 errors`. Warnings about triangles are normal. The download's version can be lower than the one shown there: it holds only the exported models and the photo textures, and many library changes don't touch those. If it reports errors, look for a newer release.
3. **Copy `config/pipeline.yml`** and set these two lines in the copy. Pass the whole file with `--config`: it replaces the standard settings, so a file with only these lines won't work.

   ```yaml
   vegetation:
     instancing:
       models_dir: ~/3dgeo-data/trees/3dgeo-flora-trees-1.42.0/models
       textures_dir: ~/3dgeo-data/trees/3dgeo-flora-trees-1.42.0/textures
   ```

**Checked** with the 1.42.0 download on the Kaiapoi sample from [GETTING-STARTED.md](GETTING-STARTED.md), on 0.260.0: the library check gave `trees 1.42.0: 853 files, 0 errors`, and the build with `--season time-slider` took 70 seconds and passed QA. (The 1.38.0 check also confirmed in the viewer that the trees change with the slider.)

**The product is large:** the build copies the whole library into it, about 390 MB, however small the area.

**Credit:** the models and textures are CC BY 4.0. The download's `ATTRIBUTION.md` lists every source.

### What the switch does

The switch does three things:

1. **Detailed trees:** it turns vegetation instancing on. The build makes some of the tree
   models itself, and reads the others from the folder named by
   `vegetation.instancing.models_dir` in the pipeline config (ADR 0082, 0086). Without that
   setting it stops at once and says so. It needs all the models, whatever the site.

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

### Species from open data

`species-priors` writes a species-area file for your site from the nearest open city tree
inventory, or from species records with `--layer gbif` (ADR 0113):

```bash
pixi run 3dgeo-tiles species-priors --aoi <aoi.geojson> --out species.geojson
```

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
block, or in your copy of `config/pipeline.yml`:

```yaml
vegetation:
  species_areas:
    path: ~/porirua-bush.geojson
    licence: CC-BY-4.0
    attribution: "Drawn by ... over the LINZ imagery"
```

- **Inside a polygon:** its species replace the style's, and its share decides any tree whose species doesn't. The first polygon in the file wins where polygons overlap.
- **Credits:** the file is credited in the product's ATTRIBUTION.md, and in each tree's `licence_refs`.
- **Licence:** use only open data for now, not a file with a non-commercial licence ([why, and the alternative](licences.md#adding-your-own-data)).
- **Errors:** a species name the table doesn't know stops the build, with the name shown.
- **Example:** `docs/examples/porirua-native-bush.geojson`.

## Using the slider

- Drag **Season** to a day of the year, or tick **follow clock** to follow the viewer's
  clock.
- The URL parameter `season=` sets the start: a date as `MM-DD`, `clock` to follow the
  clock, or `off` to leave the trees uncoloured.

## Spring blossom

Flowering trees show their flowers in season (hub #47). The owner judged (24 December 2026) that a colour tint on the leaves looks wrong up close. So the tint (level 1) is only a distant view of large trees, and near flowers come from flower cards with real flower textures (level 2).

- **Which trees:** a profile in `phenology_profiles.json` may carry `blossom`: a colour, a window (`start`, `end`, in days from the site's blossom base) and a `strength`, the share of the crown it covers.
  - **Deciduous profiles with blossom:** cherry (`prunus`, blush white; `prunus-serrulata`, pink; `prunus-cerasifera`, cherry plum), magnolia, Callery pear, apple, dogwood, horse chestnut, rowan, black locust and jacaranda.
  - **Hawthorn** (`crataegus`, creamy white), counted from the solstice (about 50 days before it; New Zealand early November, UK early May).
  - **Evergreens:** a profile with `habit: evergreen` carries blossom only, with no autumn and no winter: the pōhutukawa (`Metrosideros`, crimson at Christmas) and the kōwhai (`Sophora`, golden yellow, mid-August to mid-October, from the solstice). Kōwhai often flower on a part-bare crown; that thinning is not drawn. An evergreen tree of a deciduous genus, such as cherry laurel, gets no seasons.
- **The blossom base:** the spring base. Where the daily mean never falls below 10 °C (Auckland), it is the coldest day of the 31-day smoothed series plus 50 days. There is no blossom in the tropics yet.
- **Summer flowering:** a profile with `"anchor": "solstice"` counts from the summer solstice instead. The pōhutukawa uses it and flowers from late November to late January.
- **Sources:** the m12 agent checked the cherry (Yoshino, Kanzan type, cherry plum), magnolia, jacaranda, pōhutukawa, hawthorn and kōwhai values against published flowering dates (floras, NZPCN, Nature's Calendar, iNaturalist flowering records). Expect about ±10 days at any one site.
- **Which trees tint:** only `"tint": "distant"` profiles, large trees whose flowers read from afar: horse chestnut, black locust, jacaranda and pōhutukawa. Their tint fades in from 300 m to 600 m from the eye (`BLOOM_NEAR_M`, `BLOOM_FAR_M`), so it shows on far trees and the canopy surfaces, never on a tree close by. Every other flowering profile (`"tint": "none"`: the cherries, magnolia, Callery pear, apple, dogwood, rowan) never tints its leaves. Its flowers are cards only.
- **How it shows:** the colour ramps up over the first 30% of the window and fades over the last 30%. Where a large tree's crown is still bare (the jacaranda flowers almost leafless), the flowers show at that share of the crown.
- **The URL:** `bloom=<day>` moves the blossom base for one view, and `bloom=-1` turns blossom off. `bloomnear=<m>` and `bloomfar=<m>` move the distance fade, for example `bloomnear=0&bloomfar=1` to see the tint up close when checking colours.
- **Values:** the colours and dates are estimates, marked `[U]` in the table. Models with real flower textures have a `blossom_card` in the tree library's `models.json`.
- **Flower cards (level 2):** a model whose `models.json` entry names `blossom_card` gets a third node in the near detail tiles: flower photos (`leaf_<kind>_blossom.png`, cut out by the m12 agent) on the same geometry as its leaves.
  - **Where they show:** in the flowering window, cards replace leaves where a per-cell hash falls under the flowering weight, so a crown in full flower is mostly flowers and the rest stays leaf.
  - **Close and far:** cards are drawn at every distance in the near tiles; large species also tint from afar (above).
  - **Colour:** each card's flower pixels are scaled to the profile's sourced colour when the textures load; leaves, buds and twigs in the photo keep their colour. Photos carry their own shading, so without this they render far too dark.
  - **Lighting:** a crown seen against the sun (looking north in New Zealand) looks much darker than from the sunlit side. That is the viewer's lighting, for leaves and flowers alike.
  - **Which models:** the m12 agent assigns cards in a library batch.

![Flower cards: cherry, jacaranda and pōhutukawa through the year, Christchurch, seen from the sunlit side](evidence/vegetation-flower-cards.jpg)

## Fruit

Near trees can show their fruit in season, for example jackfruit and durian hanging from the trunk, or sycamore figs in clusters on it (plan §5.4 amendment, ADR 0092 amendment, 0.118.0).

- **Which trees:** only models whose `models.json` entry names `"fruit": {"part": "fruit_<kind>", "profile": "<id>"}`. Their library model has a part `fruit_<kind>` with every fruit of one tree, from the m12 agent's fruit exports (first kinds: jackfruit, durian, fig). At library 1.36.0 these are durian, jackfruit, breadfruit, sycamore fig and golden shower.
- **When:** the profile's `fruit` window, `{"start": <days>, "end": <days>, "anchor": "base" | "solstice"}`.
  - The window counts from the site's blossom base (`base`, the default) or from the summer solstice (`solstice`). It may run over the year's end, and each tree's jitter shifts it by a few days.
  - Fruit is on or off: there is no ramp.
  - In the tropics there is no blossom base, so use `solstice` there.
- **Where:** only in the near detail tiles of a product built with the time slider. The fruit is a node of its own, so it shows or hides without touching the leaves. Mid-range twins, the far form and products without the slider never show fruit.
- **The URL:** `bloom=-1` also turns off fruit whose window counts from the blossom base. `season=off` removes the seasonal shader, so fruit then shows all year, as flower cards do.

![Stand-in test fruit on a test tree, inside and outside its window, and a format check with the m12 agent's jackfruit test export: not species data](evidence/vegetation-fruit-node.jpg)

![Flowering profiles through the year, Christchurch and Auckland](evidence/vegetation-blossom-year.jpg)

## Flowers clear of the leaves

Some trees carry their flowers clear of the leaves, for example the long hanging yellow racemes of the golden shower tree (*Cassia fistula*). Flower cards on the leaves make such a crown read as yellow leaves, so these trees can show their flowers as geometry of their own: a flower node (plan §5.4 amendment, ADR 0092 amendment; approved by the owner on hub #47, 25 December 2026).

- **Which trees:** only models whose `models.json` entry names `"flower": {"part": "flower_<kind>", "profile": "<id>"}`. Their library model has a part `flower_<kind>` with the flowers of one tree, from the m12 agent's exports (first kind: `cassia`, 45 racemes of crossed cards). At library 1.36.0 these are golden shower and eight grasses and flaxes.
- **When:** the profile's `blossom` window, exactly as flower cards: the flowers fade in and out over the window's ramp, each tree shifted by its jitter, and a window from the solstice works in the tropics too.
- **Where:** only in the near detail tiles of a product built with the time slider, on trees in leaf. Mid-range twins, the far form, leaf-off trees and products without the slider never show the flower node.
- **The URL:** `bloom=-1` also turns off flowers whose window counts from the blossom base. `season=off` removes the seasonal shader, so the flowers then show all year, as fruit and flower cards do.

![Stand-in test flowers on a test tree before, inside and after the window, and a test render of the m12 agent's Cassia fistula export at 13.7° N: not species data](evidence/vegetation-flower-node.jpg)

## Dry-season leaf-off

Some trees of the seasonally dry tropics and subtropics lose their leaves in the dry season rather than in autumn. These trees change even at tropical sites, which have no autumn.

- **Which trees:** a profile in `phenology_profiles.json` may carry `dry`, a window in days from the site's summer solstice (`start`, `end`), the leaf `cover` inside it (0 bare) and a `ramp` in days at each end (default 21).
  - **Profiles:**
    - the baobabs: African (`adansonia-digitata`, also the default for the genus), Madagascan (`adansonia-grandidieri`, also *A. za*, *A. rubrostipa*, *A. madagascariensis* and *A. suarezensis*), *A. perrieri* and the Australian boab (`adansonia-gregorii`), all bare for 4 to 7 months;
    - kapok (`ceiba`): mostly bare, cover 0.15, for about 12 weeks;
    - *Dinizia*: light thinning, cover 0.7 (weak source);
    - big-leaf mahogany (`swietenia`, *S. macrophylla* only): near-leafless, cover 0.3, for about 6 weeks (judgement).
  - **Sources and marks:** ADR 0092, amendment "Dry-season leaf-off", gives the sources, with the inferred, weak and judgement marks.
  - **Evergreen draws:** a tree with a dry profile gets its seasons even when the build draws it evergreen. Kapok is evergreen in the species table.
- **How it shows:** the crown thins to its cover over the ramp, stays there, and fills again at the end. The leaf colour doesn't change. Where a site also has an autumn, the lower cover wins.
- **Timing:** the window counts from the summer solstice (21 June north, 21 December south), so it mirrors by hemisphere, as the dry seasons roughly do. The baobab is bare about May–October in southern Africa and about November–April in the Sahel.
- **Known limit:** near the equator the solstice flips with the sign of the latitude, but dry seasons don't follow the equator exactly. So one window per species can be wrong at some near-equatorial sites. A dry season from rainfall normals would be the proper fix (future work).
- **Africa:** marula (bare Jun–Sep), mopane (mostly bare Aug–Oct), leadwood and the fever tree (thinned Aug–Oct; the fever tree's window is unsourced) and the sausage tree (thinned Jul–Sep). The windows come from the m12 agent's report; the covers are judgement.
- **Card strength:** a blossom's `card_strength` sets how much of the crown flowers as cards: 0.8 for horse chestnut and black locust, whose distant-tint strength is lower.

## Driving the season from live weather

The tiles hold no weather. A seasonal product carries the site's **climate-normal** dates
(peak colour and the spring base, from ERA5 1991–2020) and each tree's phenology profile;
the viewer turns a day of the year into leaf colour and cover (ADR 0092). Anything that
knows the actual weather, such as EDDIE's `eddie_weather` module, can move those dates
without rebuilding the tiles. Weather stays in that module.

**The hook (in the viewer now):** `window.ThreeDGeoSeason.daySource`. When **follow clock**
is ticked (or the URL has `season=clock`), the viewer calls it once per frame with the
Cesium clock's time (a `JulianDate`), and uses what it returns:

- a number: the day of the year to draw (0-based, 0 = 1 January); or
- an object `{day, peak, spring}`: the day to draw, plus the site's peak-colour day and
  spring base (both 0-based days of the year; `spring: -1` for none). Either date may be
  left out to keep the normals.

```js
// Example: shift this year's peak colour by the observed anomaly (from eddie_weather).
window.ThreeDGeoSeason.daySource = (time) => {
  const d = Cesium.JulianDate.toDate(time);
  const day = Math.floor((Date.UTC(2001, d.getUTCMonth(), d.getUTCDate()) - Date.UTC(2001, 0, 1)) / 864e5);
  return { day, peak: observed.peakDay, spring: observed.springDay };
};
```

Unset (`null`), the viewer uses the clock's day and the normals.

**Computing the dates from observations.** Use the same rule as the build, so live and
normal dates agree (`three_dgeo_tiles.vegetation.phenology`):

- `peak_day(series, lat)`: `series` is a 365-value daily mean temperature (°C) for the
  site, 1 January first. Fill the days not yet observed this year with the normals. The
  peak is the first day after midsummer on which it falls to
  `10.5 + 0.2 × (45 − |lat|)` °C (southern sites are shifted half a year for you). It
  returns `None` where there is no autumn (the tropics).
- `spring_day(series, lat)`: the day the daily mean rises through 10 °C, plus 7 days.

**Other ways to set the dates:**

- **The URL, no code:** `peak=<day>` and `spring=<day>` override the normals for one view.
- **The build:** fixed `peak_day` and `spring_day` in the profile's `vegetation.phenology`
  block bake them into the product (for a specific year's tiles).
- **Another CesiumJS front end:** load `viewer/season.js` and call
  `ThreeDGeoSeason.attach(viewer, tileset, table, params)`, where `table` is
  `extras.phenology` from the vegetation layer's tileset JSON and `params` a
  `URLSearchParams`; then set `daySource` as above.

Only the detailed trees follow the hook; far trees and the canopy keep their built state.
