# Cambodia (KHM): ordinary building styles

Cambodia's ordinary house is the timber house on stilts. In 2021 nearly half of occupied dwellings (47.5%) had walls of wood, 30.5% of concrete, brick or stone and 17.0% of metal sheets; bamboo and leaf walls had fallen to 4.1%. Roofs were galvanized iron (51.0%), tiles (33.4%) or fibre-cement sheet (10.2%); thatch was under 1%. In towns the usual building is the row shophouse, about 4 m by 16 m and two to four storeys, and round Phnom Penh the gated borey estates of row houses and villas. Shares of roof forms, storeys and all colours below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. This page is at country level only: one region, `khm-country`. See the [method](README.md).

Data: [`tables/KHM-regions.csv`](tables/KHM-regions.csv), [`tables/KHM-classes.csv`](tables/KHM-classes.csv), [`tables/KHM-sources.csv`](tables/KHM-sources.csv). Source ids such as `khm-3` refer to the last file and to the [sources](#sources) table.

## Which parts of the country differ most

The country is not split into regions in this pass. A later split would follow these lines (occupied dwellings, 2021, khm-1):

| Area | Wood walls | Concrete, brick, stone walls | Metal-sheet walls | Tile roofs | Concrete roofs |
|---|---:|---:|---:|---:|---:|
| Cambodia | 47.5% | 30.5% | 17.0% | 33.4% | 3.3% |
| Phnom Penh | 15.5% | 79.7% | 3.2% | 17.4% | 19.6% |
| Other urban | 41.7% | 39.7% | 15.4% | 31.1% | 1.6% |
| Rural | 57.1% | 15.7% | 20.8% | 38.0% | 0.2% |

- **Not in the table:** the Tonle Sap stilt and floating villages and the north-east highlands (Ratanakiri, Mondulkiri) differ again, but no figures were read (khm-16).

## National statistics

- **Roofs (khm-1):** galvanized iron or aluminium 51.0% (plus 0.9% mixed), tiles 33.4%, fibre cement 10.2%, concrete 3.3%, thatch 0.8%, salvaged 0.5%.
- **Walls (khm-1):** wood or logs 47.5%, concrete, brick or stone 30.5%, metal sheets 17.0%, bamboo, thatch or leaves 4.1%, plywood 0.6%.
- **Change since 2012:** in the 2012 sample (unweighted counts) bamboo and leaf walls were 21%, metal-sheet walls 7.8% and thatch roofs 7.5% (khm-2, khm-3). Hard roofs rose from 71% of dwellings in 2004 to 99% in 2021 (khm-1).
- **Floor area (khm-1):** 55 m² per dwelling on average (Phnom Penh 66, rural 52). 62% of dwellings have 20-59 m².
- **Not available:** dwelling type, storeys and construction year. The 2019 census housing report could not be read (see gaps).

## `detached_house`

- **Timber house on stilts:** a wooden frame on posts up to 3 m high, boarded walls, a clay tile or corrugated sheet roof; 4 x 6 m to 6 x 10 m. Roof forms: gable, hip and the Khmer bonnet roof (khm-4, khm-5).
- **Walled ground floor:** the open ground floor is now often walled in rendered brick and divided into rooms. Posts stand on concrete footings (khm-4).
- **Metal-sheet walls:** 17% of dwellings, 21% in rural areas (khm-1). No source read describes these houses; they are taken to be timber frames clad in sheet.
- **Villas and brick houses:** freestanding villas, many in borey estates (khm-10). No figures.
- **In the table:** roof and wall shares are all dwellings. Tiles are entered as clay, bamboo and leaf walls as timber. Colours are judgement.

## `terrace_row`

- **Shophouse or flat house:** about 4 m by 16 m, two to four floors, often with a mezzanine (khm-10).
- **History:** introduced by Chinese merchants in the 19th century; a Sino-Khmer-French hybrid in the colonial period; it grew taller after independence (khm-6, khm-8).
- **Borey estates:** row houses of two or three storeys with shops on the main roads (khm-7), mixed with villas, link houses and flat houses (khm-10). Phnom Penh had 310 borey and apartment projects by 2022 (khm-11).

## `apartment`

- **Apartment shophouses:** concrete blocks of flats over shops, built after independence as two-storey rows. Now rows of five or six storeys (khm-9).
- **High-rises:** 1,603 high-rise buildings in Phnom Penh at the start of 2022, 225 of more than 20 floors (khm-11).
- **Condominiums:** strata title only since 2010. Older apartments are lower (khm-10).
- **Shares:** no statistic on flats was read.

## `shop_commercial`

- The shop is mostly the ground floor of a shophouse (khm-7, khm-10). Old rows survive in Kampot and Kratie (khm-14).
- Markets and roadside shops: no source found.

## `office`

- **Phnom Penh:** about 126 buildings of 100 m or more, with 22-63 floors, finished 2009-2027 (khm-12).
- **Sihanoukville:** 11 such buildings with 25-43 floors (khm-12).
- **Mid-rise offices:** no source found.

## `industrial`

- 1,326 factories with over 840,000 workers in 2023, most of them garment, footwear and travel-goods factories (khm-13). No source read describes the buildings. The row is judgement.

## `rural_farm`

- **Farmhouses:** the rural dwellings of the detached-house section. In rural areas wood walls are 57.1%, metal sheet 20.8%, masonry 15.7%; roofs are iron 51.1% and tile 38.0% (khm-1).
- **Use of the stilt house:** livestock is kept under the house and the kitchen is a separate building behind it (khm-5).
- **Other farm buildings:** barns, rice stores and animal sheds were not found in any source.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/KHM-sources.csv`](tables/KHM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| khm-1 | S | National Institute of Statistics, CSES 2021 report, housing section | Roof, wall, floor, floor area by area |
| khm-2, khm-3 | S | CSES 2012 wall and roof variables (FAO catalogue) | Change since 2012 |
| khm-4, khm-5 | L | Wikipedia: Rural Khmer house; Architecture of Cambodia | Stilt house form and size |
| khm-6 to khm-8 | L | Santoro, Khmer shophouses, 2025 (abstract and two reader pages) | Shophouse history, boreys |
| khm-9 | L | Pengly and Tirapas, 2022 | Apartment shophouses |
| khm-10 | L | Realestate.com.kh, property types | Shophouse size, villas, boreys |
| khm-11 | L | Construction & Property News, 2022 | Boreys and high-rises |
| khm-12, khm-14 | L | Wikipedia: tallest buildings in Cambodia; Shophouse | Towers; old shop rows |
| khm-13 | L | Khmer Times via Open Development Cambodia, 2023 | Factories |
| khm-15, khm-16 | Ph | Commons categories: houses; stilt houses in Cambodia | Where photographs were found |
| khm-17 | Ph | Rural Khmer house2.jpg; Cam42; CC BY-SA 3.0 | Rural house |

- **Photographs:** only the file and category pages were read, not the images. None is copied. Texts are summarised in the compiler's words.

## Gaps

- **No statistic separates houses on stilts from houses on the ground,** or gives storeys, construction year or roof form.
- **Tiles are not split into clay and concrete tile.** Glazed coloured tiles on new villas are known to the compiler but no source read mentions them.
- **The metal-sheet-walled house** (17% of dwellings) is not described in any source read.
- **The 2019 census housing tables** were not read. The final report was over the fetch size limit, and the digits of the ethnic-minorities report could not be extracted.
- **Fetches that failed** (not cited): the Phnom Penh Post on Khmer houses and on economic zones (403); the census leaflet (certificate error on that host).
