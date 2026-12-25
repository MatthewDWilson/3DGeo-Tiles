# Rwanda (RWA): ordinary building styles

Rwanda's ordinary building is a one-storey house of earth. In the 2022 census two households in three live behind sun-dried mud brick (*rukarakara*) and one in four behind mud packed on a frame of poles; fired brick is 4% and cement block under 1%. Nearly half of these earth walls are finished with cement plaster. Roofs are corrugated iron sheets for 74% of households and local clay tiles for 26%; thatch has gone, after a campaign that ended about 2011. Nine households in ten have a house to themselves, two in three live in a planned village (*umudugudu*), and only 0.2% live in a storeyed building. Material shares below are census counts; forms, colours and windows are the compiler's judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/RWA-regions.csv`](tables/RWA-regions.csv), [`tables/RWA-classes.csv`](tables/RWA-classes.csv), [`tables/RWA-sources.csv`](tables/RWA-sources.csv). Source ids such as `rwa-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `rwa-country`: Rwanda | whole country | The same earth house occurs in every province; the roof (sheet or tile) and the share of plaster change. | none | medium |

The survey is at country level. The parts that differ most:

- **Southern and Western Provinces:** clay tiles roof 61% and 41% of homes; bare mud brick is commonest in the west (rwa-1, rwa-3). **Eastern Province and Kigali:** iron sheets on 99% of homes (rwa-1).
- **Kigali:** 34% of households share a house and 49% of urban households rent; planned estates, unplanned compounds and the only tall buildings (rwa-1, rwa-4, rwa-10).
- **Climate:** Kigali is tropical savanna, `Aw` (rwa-14). The highland classes in the table are the compiler's reading.

## National statistics

Private households by main material of the walls, census of August 2022 (rwa-1, table 7.1), with the 2023/24 survey beside it (rwa-3, table 4.6).

| Wall material | Households | Share | Urban | Rural | Survey 2023/24 |
|---|---:|---:|---:|---:|---:|
| Sun-dried bricks with cement | 1,202,151 | 36.3% | 57.0% | 27.8% | 42.4% |
| Sun-dried bricks without cement | 1,017,810 | 30.7% | 14.8% | 37.2% | 28.0% |
| Wood with mud, without cement | 598,808 | 18.1% | 5.3% | 23.3% | 15.9% |
| Wood with mud and cement | 248,162 | 7.5% | 7.1% | 7.6% | 7.9% |
| Burnt bricks, with or without cement | 133,065 | 4.0% | 9.4% | 1.8% | 4.5% |
| Cement blocks | 18,682 | 0.6% | 1.8% | 0.1% | 0.7% |
| Stone, timber, concrete, other, not stated | 94,065 | 2.8% | 4.6% | 2.1% | 0.7% |
| **All** | **3,312,743** | **100%** | | | |

Main material of the roof, share of households (rwa-1, table 7.5; survey rwa-3, table 4.5):

| Area | Iron sheets | Local clay tiles | Survey 2023/24, tiles |
|---|---:|---:|---:|
| Rwanda | 74.1% | 25.6% | 24.1% |
| City of Kigali; Eastern Province | 99%; 99% | 0.4%; 0.9% | 1.2%; 0.8% |
| Southern Province | 39% | 61% | 58.5% |
| Western Province | 59% | 41% | 38.9% |
| Northern Province | 79% | 20% | 16.6% |
| Urban / rural | 94% / 66% | 5.5% / 34% | 5.4% / 31.8% |

Type of building and of habitat, share of households (rwa-1, tables 6.1 and 6.4):

| | Rwanda | Urban | Rural |
|---|---:|---:|---:|
| House occupied by one household | 88.7% | 72% | 95% |
| House occupied by several households | 9.9% | 24% | 4% |
| Storeyed building | 0.16% | 0.5% | 0.0% |
| Planned village (umudugudu) | 65% | 42% | 75% |
| Dispersed or isolated housing | 15% | 5% | 19% |
| Spontaneous or squatter housing | 8.9% | 24.6% | 2.4% |
| Modern planned urban housing | 6.9% | 23% | 0.1% |

- **Trend:** from 2016/17 to 2023/24 iron sheets rose from 67% to 76%, clay tiles fell from 33% to 24%, and cement-covered mud brick rose from 30% to 42% (rwa-3).

## `detached_house`

- **Mud-brick house:** unfired brick of clay and laterite soil, 20-30 cm by 20-25 cm by 10-15 cm, on a stone foundation 40 cm deep that rises 20 cm above the ground (rwa-8). Legal since 2019, and since 2022 limited to houses on plots up to 200 m² (rwa-7, rwa-8).
- **Plastered or bare:** 44% of all households have earth walls "with cement" and 49% without (rwa-1). The census does not say whether the bare ones are mud-plastered.
- **Mud on poles:** a quarter of households, mostly rural and poorer: without cement it is the wall of 28% of the poorest fifth and 4% of the richest (rwa-3). The draft pack gave it 6% of houses.
- **Fired brick:** 4% of households, 9% in towns, 28% in modern planned urban areas (rwa-1, rwa-3). One paper states that about 75% of buildings are of baked brick (rwa-9); the census contradicts it.
- **Roofs:** sheet or local tile, by province as in the table. A 2011 report describes the rural house as brick with clay tiles or mud brick with iron sheets (rwa-12). Industrial tiles are 0.2% (rwa-1).
- **Planned estates in Kigali:** brick or block, tile or sheet roofs, mostly one storey even at the high end (rwa-10). They hold 6.9% of households (rwa-1). **Thatch:** 262 households in 2022 (rwa-1); about 120,000 families in 2009 (rwa-12).

## `terrace_row`

- **Shared houses and compounds:** 9.9% of households share a house, 34% in Kigali (rwa-1). In Kigali's unplanned settlements 68% of dwellings stand in compounds of 2 to 8 units, of one or two bedrooms each; 84% of tenants live in compounds (rwa-4). **Materials there:** mud brick 69%, burnt brick or block 11%, the rest "rammed earth"; iron sheets about 99%; cement floors 79% (rwa-4).
- **Model-village houses** for two or four families exist but are few: 0.8% of households live in an integrated model village, and 3.7% of those in a storeyed building (rwa-1, rwa-3).

## `apartment`

- 5,317 households in storeyed buildings, 3,993 of them in Kigali (rwa-1). Luxury apartments are named in private estates (rwa-10). Nothing describes the blocks.

## `shop_commercial`

- Adobe is not allowed for commercial buildings (rwa-8). Kigali City Tower includes a four-storey commercial block (rwa-15). No counts or descriptions.

## `office`

- Offices and banks are on Nyarugenge hill; the 20-storey Kigali City Tower (2011) was the tallest building in the country in 2013 (rwa-14, rwa-15). The 2020 plan reduces commercial zones to three and wants housing in the centre (rwa-17).

## `industrial`

- A 1970s industrial zone and the special economic zone at Masoro, opened in 2014 (rwa-14). Under 0.05 million industrial buildings in 3.7 million (rwa-5). No descriptions.

## `rural_farm`

- Rural households: tiles 34%, iron sheets 66%; bare mud brick 37%, plastered mud brick 28%, mud on poles 31% (rwa-1). In dispersed housing tiles reach 43% and bare mud brick 47% (rwa-3). Sun-dried bricks are made on the plot (rwa-18). Sheds and stores are not described by any source opened.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/RWA-sources.csv`](tables/RWA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| rwa-1 | S | NISR, census 2022, housing thematic report, tables workbook | Walls, roofs, building type, habitat, tenure |
| rwa-2 | S | NISR, publication page of the report | Where the report is |
| rwa-3 | S | NISR, EICV7 2023/24, utilities and amenities | The same by province, wealth and habitat; trend |
| rwa-4 | L | Hitayezu and others, unplanned settlements in Kigali, 2018 | Compounds, materials, rooms |
| rwa-5, rwa-6 | D | GEM global exposure model, Rwanda and Africa | Building counts by use |
| rwa-7, rwa-8 | L | MASS Design Group, adobe standards; Rwanda Housing Authority, adobe guidelines 2022 | Rukarakara, where it is allowed, block sizes |
| rwa-9 to rwa-11 | L | Egenti and Khatib 2021; Baffoe and others 2020; Uwamahoro and Asano 2021 (abstract) | Walling and a contradicted claim; Kigali neighbourhood types |
| rwa-12 | L | Terreblanche, Inter Press Service, 2011 | The end of thatch |
| rwa-13 to rwa-16 | L | Wikipedia: Imidugudu, Kigali, Kigali City Tower, Architecture of Rwanda | Villages, city, tower, history |
| rwa-17, rwa-18 | L | City of Kigali, master plan 2050 launch; UNESCO and Aalto University, indigenous building materials | Zoning; traditional materials |
| rwa-19 to rwa-23 | Ph | Wikimedia Commons: two categories and three file pages | Titles and descriptions only |

- **Photographs:** none was viewed. The page-fetch tool returns a file page's text, so only titles, descriptions, authors and licences were read. None is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **"With cement" is read as plastered.** The census wording is "sun dried bricks with cement"; the 2016/17 survey said "covered with cement". If it means cement mortar, the render share is too high. **Roof form, pitch, colours, windows, eaves, house size:** judgement throughout. No statistics exist and no photograph was viewed.
- **Storeys and building age:** not counted. `eras` is empty in every row. **Non-residential buildings:** no counts by type and no descriptions. Those rows are nearly empty.
- **Mud on poles** and sun-dried brick are both entered as `adobe`.
- **Refused or failed:** The New Times (403; not retried, so the 2019 adobe rules and the thatch campaign rest on other sources); a paper on cattle sheds under the Girinka programme (403); the census report PDF (over the size limit; its workbook was read instead); Wikipedia lists of tall buildings in Rwanda and Kigali (404, guessed titles).
