# ADR 0103: The season time slider from one switch, with site temperatures found automatically

- **Status:** accepted
- **Date:** 2026-12-21
- **Context:** hub #32, the Porirua laptop test. The owner asked for the season time slider at any site. The slider (ADR 0092) needed three hand-set things:
  - detailed trees;
  - a style whose `tree.season.mode` is `time_slider` (only the Ottawa style);
  - twelve monthly site temperatures in the source profile (only Ottawa and Burlington).

## Decision

### 1. `build --season time-slider`

One switch supplies whatever the build lacks (`vegetation/slider.py`):

- **Detailed trees:** `vegetation.instancing.enabled` is set. The tree models still come from `models_dir`. Without it, the build stops at once with a message pointing to `docs/seasons.md`, instead of failing later in the vegetation stage.
- **The style:** `tree.season.mode` becomes `time_slider`.
  - A style with a season block keeps its deciduous shares and leaf-off palette.
  - A style without one gets Canterbury's (round broadleaf 0.6, columnar 0.8, the same palette). Where a tree's taxon is drawn (ADR 0091), its leaf habit decides instead.
  - The style keeps its id and version, so every tree keeps its seed, position and model; only the season changes. Styles stay opt-in (`--style`); the switch only changes the season.
- **The temperatures:** see §2. A `vegetation.phenology` block in the profile or config always wins.

The build prints one line saying where the temperatures came from. The block goes into the build config, so it is in the vegetation fingerprint, and its `source` is in `vegetation_qa.json` and the viewer's phenology table, as before.

### 2. Site temperatures, in order (`climatology.resolve`)

1. **The cache:** `$THREEDGEO_DATA_DIR/climatology/era5-1991-2020_<lat>_<lon>.json`, keyed by the AOI centroid rounded to 0.01° (about 1 km).
2. **The bundled table:** `vegetation/climatology_sites.json`, the twelve test sites, used within 25 km of a site's AOI centroid. It covers Porirua, Christchurch, Kaiapoi, Auckland, Northland rural and Franz Josef in NZ, so those build offline.
3. **One fetch:** ERA5 1991–2020 daily mean 2 m temperature at the centroid from the Open-Meteo archive API (no key), averaged per calendar month, then cached.
4. **Latitude only:** if the fetch fails, the stage's existing latitude model (ADR 0092), flagged as low confidence. A build never fails for want of site temperatures.

- **Source and licence:** as ADR 0092 (CC BY 4.0, checked 2026-12-21; the reanalysis is credited to the Copernicus Climate Change Service). Only twelve derived numbers per site are stored, with the citation.
- **Why not a bundled global grid:** a coarse global grid of ERA5 normals would need thousands of archive requests or a Copernicus account, and another gridded source would need its own licence check. One request per new site, cached, needs neither.
- **Rounding:** Ottawa's profile values (fetched at the centroid to 0.001°) and the table's (0.01°) differ by 0.1–0.3 °C. The two points fall in neighbouring ERA5-Land cells; the method is the same.

### 3. The values

ERA5 1991–2020, January to December (°C), and what the phenology model makes of them:

| Site | Monthly means | Regime | Colour peak | Leaf-out |
|---|---|---|---|---|
| Kaiapoi | 16.5 … 5.8 (Jul) … 15.2 | continental | 29 Apr | 8 Oct |
| Christchurch | 16.8 … 5.9 … 15.4 | continental | 1 May | 6 Oct |
| Porirua | 16.9 … 9.7 … 15.5 | maritime (colour 0.7) | 4 Jun | 26 Aug |
| Auckland | 18.9 … 11.1 … 17.4 | mild (colour 0.3, spread out) | 15 Jun | none (no cold spring) |
| Northland rural | 19.3 … 12.3 … 17.9 | mild | 15 Jul | none |
| Franz Josef | 14.6 … 5.7 … 13.2 | continental | 19 Apr | 5 Nov |

The full values are in the bundled table.

## Consequences

- Any site with tree models gets the slider from `--season time-slider`; the hand-entered block stays as an override.
- A first build at a new site needs network access for one request; later builds use the cache.
- Tests: `tests/unit/test_season_switch.py` (monthly means, the request and citation, the resolution order with a mocked API, the fallback, the style and config changes, the CLI switch).
