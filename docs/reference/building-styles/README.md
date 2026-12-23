# Regional building styles: survey

What ordinary buildings look like, by country and region: houses, terraces, apartment blocks, shops, offices, industrial sheds and farm buildings. 3DGeo-Tiles reconstructs building shapes from footprints and LiDAR; the *look* (roof and wall materials and colours, windows, proportions) comes from a style. This survey is the evidence for regional styles and style packs (ADR 0114).

**Status:** desk research by software agents, December 2026. A person has not yet checked it. Shares are estimates unless a row says `measured` or `statistics`. Corrections from people who know a place are welcome: open an issue titled `Building styles: <ISO3>` with a source.

## Files

| File | Contents |
|---|---|
| `<ISO3>.md` | One page per country: its regions, each building class per region, the evidence and the gaps. |
| `tables/regions.csv` | One row per region. |
| `tables/classes.csv` | One row per region and building class. |
| `tables/sources.csv` | Every source used: literature, statistics, datasets and reference photographs, with licences. |
| `measured.md` | Counts, heights, footprints, roof forms and roof colours measured from our own built sites, per archetype. |
| `tables/<ISO3>-regions.csv`, `-classes.csv`, `-sources.csv` | The per-country files the three tables above are joined from. |

## Method

### Regions

A region is the largest area inside one country where ordinary buildings look alike. Split a country only where the look differs enough to see from the street: roof form or material, wall material, colour. Typical causes are climate, the local building material, history and planning rules. Most countries need 2–8 regions; small uniform countries need one.

- **Id:** `<iso3>-<kebab-name>`, lower case, for example `usa-southwest` or `nzl-canterbury`.
- **Extent:** ISO 3166-2 codes of the first-level units it covers. Where a boundary cuts a unit, list the unit in the region holding most of its buildings and say so in the note.
- **Every part of the country belongs to exactly one region.**

### Building classes

| Class | Meaning | Archetypes in the style schema |
|---|---|---|
| `detached_house` | A house standing alone, including semi-detached pairs | `detached_house` |
| `terrace_row` | Houses sharing side walls: terraces, row houses, townhouses | `attached_house` |
| `apartment` | Multi-dwelling blocks of three storeys or more | `apartment_block` |
| `shop_commercial` | Shops, high-street buildings, retail sheds, shopping centres | `shop_office_lowrise` |
| `office` | Office buildings from mid-rise to towers | `commercial_midrise`, `tower` |
| `industrial` | Factories, warehouses, workshops | `industrial_shed` |
| `rural_farm` | Farmhouses, barns and other farm buildings | `farm_building` |

Describe the **existing stock**, weighted by how many buildings there are, not what is built today and not the famous or picturesque. Where two eras look different and both are common, give both in the page and the mix in the table.

### What is recorded per region and class

Columns of `classes.csv`. Lists use `;` between items and `:` before a share, for example `gable:0.55;hip:0.35;flat:0.10`. Shares in one cell sum to 1. Leave a cell empty when there is no evidence; do not guess to fill the table.

| Column | Content |
|---|---|
| `region_id`, `class` | As above. |
| `stock_share` | Rough share of the region's buildings in this class (0–1); empty if unknown. |
| `roof_forms` | Shares of: `flat`, `shed`, `gable`, `hip`, `half_hip`, `gambrel`, `mansard`, `pyramid`, `sawtooth`, `barrel`, `complex`. |
| `roof_pitch_deg` | Typical pitch of the pitched roofs, `min-max`. |
| `roof_materials` | Shares of: `corrugated_metal`, `standing_seam_metal`, `pressed_metal_tile`, `concrete_tile`, `clay_tile`, `slate`, `stone_slab`, `asphalt_shingle`, `wood_shingle`, `fibre_cement`, `membrane`, `gravel`, `thatch`, `green`, `concrete_slab`. |
| `roof_colours` | Up to 6 typical colours as `#rrggbb:share`. |
| `wall_materials` | Shares of: `timber_weatherboard`, `vinyl_siding`, `fibre_cement_sheet`, `brick`, `render` (plaster, stucco), `stone`, `concrete`, `concrete_block`, `precast_panel`, `metal_cladding`, `glass_curtain`, `timber_frame_infill`, `timber_log`, `adobe`, `tile_hung`, `shingle`. |
| `wall_colours` | Up to 8 typical colours as `#rrggbb:share`. |
| `window_wall_ratio` | Glazed share of the street facade, `min-max`. |
| `window_shape` | `portrait`, `square`, `landscape`, `ribbon` or `curtain`. |
| `window_rhythm` | Windows per bay and bay width, in words: for example `1 per 3.0 m bay, regular`. |
| `shutters` | Share of buildings with external shutters or roller blinds (0–1). |
| `balconies` | Share of buildings with balconies or verandas on the street side (0–1), and the kind in the page. |
| `eaves_m` | Typical eaves overhang, `min-max` in metres. |
| `storeys` | `min-max` and the commonest, as `1-2 (1)`. |
| `storey_height_m` | Typical floor-to-floor height. |
| `footprint_m2` | Typical footprint, `min-max`. |
| `eras` | Main building periods with shares, for example `pre-1945:0.2;1945-1980:0.4;post-1980:0.4`. |
| `evidence` | Strongest kind of evidence behind the row: `measured` (our products), `statistics` (census or official building statistics), `literature`, `photos` or `judgement`. |
| `confidence` | `low`, `medium` or `high`. `high` needs statistics or measurement for the shares. |
| `source_ids` | Ids from `sources.csv`, separated by `;`. |
| `note` | Anything that qualifies the row. |

Columns of `regions.csv`: `region_id`, `iso3`, `name`, `units` (ISO 3166-2 codes separated by `;`), `climate` (Köppen–Geiger classes), `distinct_because` (one sentence), `example_places`, `built_sites` (3DGeo-Tiles sites inside it, if any), `confidence`, `source_ids`, `note`.

Columns of `sources.csv`: `source_id` (`<iso3>-<n>`), `iso3`, `kind` (`statistics`, `literature`, `dataset`, `photo`, `product`), `title`, `author_or_publisher`, `year`, `url`, `licence`, `accessed` (date), `used_for`.

### Evidence, in order of weight

1. **Our own products** where a site is built: roof-form shares from roofer's plane counts and roof colours measured in the orthophoto (`scripts/catalogue/building_stats.py`, [buildings catalogue](../../catalogue/buildings.md)). These are `measured`, but for one site, not the region.
2. **Official statistics:** censuses and building registers that record wall or roof material, dwelling type, storeys or construction year.
3. **Literature:** building-typology studies (for example TABULA/EPISCOPE for Europe), national housing surveys, architectural histories, design guides and building codes.
4. **Photographs, as reference only:** Wikimedia Commons categories and similar. They show what a type looks like; they do not give shares. Record each photograph's page URL, author and licence in `sources.csv`. **No photograph is copied into the repository or shipped**, whatever its licence; the survey links to it.
5. **Judgement** of the compiler, marked as such.

Colours are given as hex values so that styles can use them. Unless measured from a product they are the compiler's reading of photographs and descriptions, and the row's evidence says so.

### Rules for compilers

- Cite only pages you opened. No URL from memory.
- Never copy text or images from a source; summarise in your own words.
- Say what is not known. An empty cell is better than an invented number.
- Record the licence of every photograph and dataset. Share-alike and non-commercial material may be cited as reference, never shipped.

## Country pages

Each `<ISO3>.md` has: a one-paragraph summary; the regions table with why each is distinct; one section per region with a short description of each class (form, materials, colours, windows, proportions, eras); the measured evidence from our own sites where there is any; sources; and a list of gaps.

## The first pass (23 December 2026)

Ten pilot countries, 71 regions, 497 region-and-class rows and 521 sources. Each page was compiled by desk research in one sitting and has **not been checked by a person**. Read every share as a starting value.

| Country | Regions | Rows | Medium confidence | Low confidence | Rows resting on statistics or measurement | Sources |
|---|---|---|---|---|---|---|
| [Australia](AUS.md) | 8 | 56 | 12 | 44 | 21 | 54 |
| [Brazil](BRA.md) | 6 | 42 | 6 | 36 | 6 | 43 |
| [Canada](CAN.md) | 6 | 42 | 4 | 38 | 0 | 45 |
| [Switzerland](CHE.md) | 7 | 49 | 6 | 43 | 14 | 55 |
| [Germany](DEU.md) | 7 | 49 | 3 | 46 | 3 | 44 |
| [Spain](ESP.md) | 8 | 56 | 8 | 48 | 24 | 45 |
| [United Kingdom](GBR.md) | 8 | 56 | 17 | 39 | 24 | 69 |
| [Luxembourg](LUX.md) | 3 | 21 | 5 | 16 | 10 | 42 |
| [New Zealand](NZL.md) | 6 | 42 | 9 | 33 | 11 | 53 |
| [United States](USA.md) | 12 | 84 | 41 | 43 | 60 | 71 |

- **No row has high confidence.** 111 rows are medium and 386 are low.
- **What is well founded:** dwelling type, storeys and building age, where a census or a national survey gives them by region. Wall and roof material of houses is well founded in the United States, Brazil, Christchurch and (nationally) England, New Zealand and Australia.
- **What is judgement almost everywhere:** roof-form shares, the split between roof materials, every colour, windows, eaves, and the shop, office, industrial and farm classes. No country publishes statistics on them.
- **Photographs** were of little use: Wikimedia Commons rate-limited the searches, so most pages cite ten or so photographs at most, and some compilers could read only a photograph's page, not the image. Such rows say so.
- **Our own sites** contribute roof colours (Christchurch, Zurich, Luxembourg) and roof-plane counts. Plane counts cannot tell a hip from a gable, so they guide the roof-form shares and do not set them.

### Method questions the first pass raised

These are open; the answers go into the next version of this page, and the tables are then revised.

1. **`stock_share`:** censuses count dwellings or residential buildings, not all buildings. Compilers used different denominators, each stated in the row's note. The column needs one rule, or a second column naming the denominator.
2. **`evidence` is one value per row,** yet most rows mix statistics (storeys, eras) with judgement (roof forms, colours). A value per group of columns would be more honest. Until then, read the note.
3. **Low blocks of flats:** two-storey multi-dwelling buildings (plexes, two-flats, four-in-a-block, garden apartments) fall between `detached_house` and `apartment` (three storeys or more). Mobile homes and informal housing have no class.
4. **Shops under flats** fit both `shop_commercial` and `apartment`; compilers chose differently.
5. **Missing vocabulary:** a paved flat terrace roof, a low roof behind a parapet, slate-hung and ceramic-tile-faced walls, earth walls other than adobe, metal lap siding, brick veneer against solid brick, and roller blinds against hinged shutters.
6. **Era bins** follow each country's statistics and differ between countries.
7. **Regions are bound to ISO 3166-2 units.** Belts that cut several units (the Alps and Pyrenees, the English limestone belt, the Australian arid interior, which has no unit at all) are described in words only.
8. **Wall material or wall look:** rendered concrete block is `render` to the eye and block in the statistics. Styles need the look.

### Joining and checking

`scripts/catalogue/building_styles_join.py` writes `tables/regions.csv`, `tables/classes.csv` and `tables/sources.csv` from the per-country files and checks the rules above (headers, seven classes per region, share lists that sum to 1, colours, source ids). A unit test runs the same check.
