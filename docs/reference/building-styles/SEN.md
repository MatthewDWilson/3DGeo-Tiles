# Senegal (SEN): ordinary building styles

Senegal's ordinary building is a one-storey house of cement block. In the 2023 census 62.8% of households lived in a one-storey house, 21.9% in a house of two to four floors, 11.8% in a hut and 1.4% in a block of flats of five floors or more. Nine in ten main buildings have cement walls. The roof is what changes from place to place: a flat concrete slab in Dakar and the western towns (44.6% of households nationally, 83.2% in the Dakar region), sheet metal across the groundnut basin and Casamance (36.1% nationally), and thatch in the south-east and the interior (6.6%, down from 18.7% in 2013). Those shares are statistics. Roof forms, the share of plastered walls, every colour and every window are not: no photograph could be viewed for this page, and the cells for them are empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SEN-regions.csv`](tables/SEN-regions.csv), [`tables/SEN-classes.csv`](tables/SEN-classes.csv), [`tables/SEN-sources.csv`](tables/SEN-sources.csv). Source ids such as `sen-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `sen-country`: Senegal | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. The parts of the country that differ most, by the census (sen-1):

- **Dakar region:** 83.2% concrete roofs; 54.5% of households in houses of two to four floors and 4.6% in blocks of five floors or more; 24.3% of walls faced with tiles.
- **Thiès and Saint-Louis:** concrete is the commonest roof (47.0% and 34.8%), with much sheet metal. Saint-Louis has the old two-storey trading houses on its island (sen-10, sen-11).
- **The groundnut basin and Casamance** (Kaolack, Fatick, Diourbel, Ziguinchor, Sédhiou): one-storey houses under sheet metal, 56 to 79% of roofs. Ziguinchor and Sédhiou had 47% and 63% earth walls in 2013 and are over 90% cement in 2023.
- **The south-east and the interior** (Kédougou, Tambacounda, Kaffrine, Kolda): huts are 31 to 53% of dwellings and thatch 20 to 39% of roofs; earth walls 15 to 26%.

Climate classes (`BSh`, `BWh`, `Aw`) are the compiler's, not from a source.

## National statistics

Households by type of dwelling (sen-1, sen-3). In 2023 a "maison à étage" is a house of R+1 to R+3 and an "immeuble" a block of R+4 or more.

| Type | 2002 | 2013 | 2023 | Urban 2023 | Rural 2023 |
|---|---:|---:|---:|---:|---:|
| One-storey house (maison basse) | 56.2% | 57.2% | 62.8% | 59.2% | 68.9% |
| House with upper floors (maison à étage) | 8.5% | 15.9% | 21.9% | 33.8% | 1.4% |
| Block of flats (immeuble) | 0.8% | 2.0% | 1.4% | 2.3% | 0.0% |
| Hut (case) | 30.8% | 21.9% | 11.8% | 2.5% | 27.8% |
| Shack (baraque) | 2.5% | 2.3% | 1.5% | 1.4% | 1.6% |

Roof of the main building (sen-1, sen-3):

| Roof | 2013 | 2023 | Urban 2023 | Rural 2023 | Dakar region 2023 |
|---|---:|---:|---:|---:|---:|
| Concrete | 32.4% | 44.6% | 63.2% | 12.7% | 83.2% |
| Zinc or sheet metal | 36.3% | 36.1% | 24.7% | 55.8% | 3.2% |
| "Tuile/ardoise" | 11.4% | 8.0% | 10.1% | 4.5% | 12.8% |
| Thatch | 18.7% | 6.6% | 1.3% | 15.7% | 0.6% |
| Other | 1.2% | 4.6% | 0.8% | 11.2% | 0.2% |

Walls of the main building (sen-1, sen-3):

| Wall | 2013 | 2023 | Urban 2023 | Rural 2023 |
|---|---:|---:|---:|---:|
| Cement | 69.6% | 77.6% | 79.9% | 73.7% |
| Cement faced with tiles | 4.6% | 12.6% | 18.3% | 2.9% |
| Earth (banco), with or without cement render | 15.6% | 4.0% | 0.4% | 10.1% |
| Straw or stalks | 7.4% | 2.7% | 0.3% | 6.9% |
| Wood | 1.2% | 1.3% | 0.2% | 3.1% |

- **How the tables are used:** the `detached_house` row takes the national shares, `terrace_row` the urban ones and `rural_farm` the rural ones. The census counts households, not buildings, and does not say whether a house is detached. `stock_share` is therefore empty.
- **"Tuile/ardoise":** read here as mostly fibre-cement sheet with a little clay tile. That is the compiler's reading; the housing profile lists cement, fibre-cement and sheet metal as the roofs of the Dakar region (sen-4).
- **What the vocabulary lacks:** tile-faced walls (counted as `render`) and walls of straw or stalks (left out).

## `sen-country`: the classes

- **`detached_house`**
  - The cement-block house, one storey in most of the country, raised to two to four floors in Dakar. Self-building is the rule: 61.8% of households built their own dwelling (sen-2).
  - The profile divides housing in the Dakar region into regular (estates, villas and blocks, 62% of the housing area in 2006), spontaneous (22%) and village type (16%) (sen-4).
  - Public estates: SICAP, founded in 1950, built estates in Dakar from 1953 (Karack, Baobab, Amitié, Mermoz, Sacré-Cœur) (sen-8). The serviced-plot schemes gave out 22,861 plots between 1973 and 1996, nine in ten of 150 m² (sen-7).
  - Medium confidence: the roof and wall materials and the storeys are statistics. The roof forms, and how many cement walls are plastered, are judgement.
- **`terrace_row`**
  - Town houses built from plot wall to plot wall. The row uses the urban shares; that urban houses stand in rows is the compiler's assumption, so the row is low confidence.
  - The old town houses of Saint-Louis are a small, distinct stock: two storeys round a courtyard, shops behind large timber doors below, flats opening onto balconies with iron or timber balustrades above, tile roofs; and lower houses under two-pitch red tile (sen-10, sen-11, sen-12).
- **`apartment`**
  - Blocks of five floors or more hold 1.4% of households, nearly all in the Dakar region (sen-1). Houses of two to four floors hold fifteen times as many households and are counted with the houses.
  - Roofs are taken as flat concrete, as 83% of Dakar roofs are. Walls and heights are judgement.
- **`shop_commercial`**
  - No source describes ordinary shops. The row is empty. The exposure model counts about 0.1 million commercial buildings (sen-5).
- **`office`**
  - Offices are on the Dakar Plateau (sen-9). Dakar has no group of towers: the two tallest buildings listed are 88 m and 76 m (sen-15). Materials were not found.
- **`industrial`**
  - No evidence on form. The port of Dakar and a cement works are named (sen-9). The row is empty.
- **`rural_farm`**
  - The row describes rural dwellings, from the rural columns above. Farm outbuildings (stores, shelters, animal pens) are in no source.
  - Thatched huts fell from 41.5% of rural households in 2013 to 27.8% in 2023, and rural thatch roofs from 36.9% to 15.7%.
  - The impluvium houses and storeyed earth houses of Lower Casamance are now very few (sen-13).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/SEN-sources.csv`](tables/SEN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| sen-1 | S | ANSD, census 2023, housing report | Dwelling types, roofs, walls, by region |
| sen-2 | S | The report's page on vie-publique.sn | Summary figures |
| sen-3 | S | ANSD, census 2013, housing chapter | The same tables for 2013 and 2002 |
| sen-4 | L | UN-Habitat, housing sector profile, 2012 | Kinds of housing in Dakar |
| sen-5, sen-6 | D | GEM exposure model, Senegal and Africa | Building counts by use |
| sen-7 | L | HIC, Parcelles Assainies | Serviced plots, plot size |
| sen-8, sen-9 | L | Wikipedia (fr), SICAP and Dakar | Estates, districts |
| sen-10 to sen-12 | L | ArchDaily, saintlouisdusenegal.com, Wikipedia | Saint-Louis houses |
| sen-13 | L | Nasadil, archiweb.cz, 2012 | Casamance earth houses |
| sen-14 | L | Wikipedia (en), Touba | Second city; no housing detail |
| sen-15 | D | CTBUH Skyscraper Center, Dakar | Tallest buildings |
| sen-16, sen-17 | Ph | Commons categories Dakar, Streets in Dakar | Where photographs were looked for |
| sen-18 to sen-21 | Ph | Four Commons files (KaBa; Tbo47; John Atherton; Ji-Elle) | Reference only |

- **Photographs:** four file pages were opened for their author and licence. The images themselves could not be viewed, so nothing in the tables is read from them. None is copied.
- **Texts:** all summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints.** No photograph could be viewed and no source gives them. Those cells are empty in every row.
- **Roof forms are judgement.** The census gives the roof material, not whether a sheet roof has one pitch or two.
- **Detached against attached houses** cannot be told apart in the statistics; nor can plastered and bare block walls.
- **Shops, offices, industry and farm outbuildings:** no statistics and almost no description.
- **Building age:** no source gives construction periods. The `eras` cells are empty.
- **Touba,** the second city, has no description of its housing in any source opened (sen-14).
- **Fetches that failed** (not cited): the ANSD website (certificate error); the DHS Program reports for 2023 (403); the UNESCO World Heritage pages for Saint-Louis (403); a FES report on Pikine (redirect not followed); an EPFL paper on self-built houses in Dakar (scanned, no text); the CAHF 2024 profile of Senegal (text could not be decoded).
