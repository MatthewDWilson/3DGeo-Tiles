# Netherlands (NLD): ordinary building styles

The Netherlands is a brick country of row houses. Of 8.2 million dwellings in 2024, 42% are row houses, nearly 37% flats, 13% detached and 9% semi-detached (nld-2). Almost all of them are faced in brick, in red-brown, dark brown and buff shades, under steep pitched roofs of clay or concrete tiles, or under flat roofs on flats and on recent houses. More than half of the dwellings standing from 1965–1985 are row houses, and that is the period most of today's stock was built in (nld-1). Flats come in three forms the statistics tell apart: blocks with shared stairs, blocks with access galleries, and stacked upper and lower flats (nld-4). In the countryside brick farmhouses under tile or thatch follow old regional types. The dwelling types, their ages and the kinds of flat below are statistics; materials, roof forms and every colour are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/NLD-regions.csv`](tables/NLD-regions.csv), [`tables/NLD-classes.csv`](tables/NLD-classes.csv), [`tables/NLD-sources.csv`](tables/NLD-sources.csv). Source ids such as `nld-4` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `nld-country`: Netherlands | whole country | Brick row houses and flats under tiled or flat roofs; old farm types by region. | none | medium |

This survey is at country level: one region, not split. The parts that differ most:

- **The Randstad cities.** Flats are 88% of dwellings in Amsterdam, 79% in The Hague and 75% in Rotterdam (nld-1, nld-3); South and North Holland have just over half their dwellings in flats and only 5–7% detached (nld-1).
- **The north.** Detached houses are 29% of dwellings in Friesland and Drenthe, and semi-detached 16–18% (nld-1). The farm is the head-neck-body type (nld-14).
- **North Holland outside the cities:** the pyramid-roofed stolp farm (nld-12).
- **The sandy east, centre and south:** hall farms and, in Brabant and north Limburg, long farms (nld-11, nld-13).
- **New towns:** Almere is 63% row houses (nld-1).
- **Climate:** `Cfb` is the compiler's reading; nld-23 describes a temperate marine climate (855 mm of rain a year at De Bilt) without naming a class.

## National statistics

Dwellings standing on 1 January 2021 by construction period and type (nld-1):

| Period | Dwellings (thousands) | Row | Semi-detached | Detached | Flats |
|---|---:|---:|---:|---:|---:|
| before 1945 | 1,475 | 29.8% | 11.7% | 19.5% | 39.0% |
| 1945–1965 | 1,143 | 40.3% | 12.2% | 12.5% | 34.9% |
| 1965–1985 | 2,444 | 52.1% | 6.7% | 9.5% | 31.7% |
| 1985–2005 | 1,859 | 44.6% | 8.0% | 13.6% | 33.8% |
| 2005 and later | 1,042 | 34.2% | 7.1% | 11.4% | 47.2% |
| **All** | **7,963** | **42.2%** | **8.8%** | **13.0%** | **36.0%** |

Dwellings by type and period in the 2022 example-dwellings brochure, which counts the WoON 2018 housing survey and stops at 2018 (nld-4; thousands):

| Type | to 1964 | 1965–74 | 1975–91 | 1992–2005 | 2006–18 | All |
|---|---:|---:|---:|---:|---:|---:|
| Detached | 418 | 129 | 201 | 196 | 97 | 1,041 |
| Semi-detached | 330 | 102 | 217 | 152 | 83 | 883 |
| Row, mid and end (458 before 1946) | 831 | 658 | 935 | 381 | 250 | 3,054 |
| Flat off shared stairs (283 before 1946) | 529 | 136 | 198 | 69 | 46 | 977 |
| Flat off an access gallery | 83 | 209 | 117 | 139 | 134 | 682 |
| Maisonette, upper or lower flat | 233 | 5 | 96 | 49 | 21 | 403 |
| Other flat | 44 | 33 | 98 | 128 | 128 | 431 |

- **What it says:** gallery-access blocks belong to 1965–1974 and after; flats off shared stairs are mostly from before 1965; the 1975–1991 years built 935,000 row houses.
- **New building:** flats were 42% of new dwellings in 2021 and about 58% in 2025; 73% of dwellings with a permit are flats (nld-3).
- **Non-residential** units on 1 January 2025 (nld-5): 151,639 with a shop use (63.8 million m²), 101,601 ordinary offices (74.7 million m²), 220,092 industrial (190 million m²) and 40,315 industrial halls with office space. These are addressable units, not buildings. A further 4.6 million buildings have no address: sheds, stores and greenhouses.
- **Why `stock_share` is empty:** the counts are of dwellings and units; no source counts buildings by class.

## `nld-country` by class

- **`detached_house`** (detached and semi-detached, 22% of dwellings)
  - Two living floors and an attic; the brochure counts two to four levels (nld-4). Four in ten detached houses date from before 1965.
  - Until about 1930 walls had no cavity; from 1965 the load-bearing walls are sand-lime brick with concrete floors, behind a brick face (nld-4). Timber-frame and catalogue houses appear from 1992 but stay few (nld-4).
  - Brick is red where the river clay holds iron, yellow where it holds lime, and purple when fired hot (nld-20).
  - Roofs are clay or concrete tiles. Clay tiles are red, blue-grey when smoked (mostly in the south), or black glazed; concrete tiles are now very common on pitched roofs (nld-15).
  - Thatch is today a roof for expensive houses and farms, at 45° or steeper (nld-19). Its 5% share is judgement.
  - Semi-detached pairs were built in numbers from about 1910 (nld-21).
- **`terrace_row`** (42% of dwellings)
  - The through-lit house: a living room running front to back, on a front of 6–6.5 m, 7 m deep about 1910 and 9 m by the 1970s, bedrooms above (nld-18).
  - Rows by factories in the nineteenth century; post-war estates of rows mixed with flats from 1950; looser courts from 1970 to 1985; the large estates of 1995–2005, where rows keep one plan behind varied fronts (nld-8, nld-16, nld-17).
  - Roof forms, the tile split and flat-roofed rows are judgement.
- **`apartment`** (nearly 37% of dwellings)
  - Flats off shared stairs, without a lift: 39% of flats, mostly from before 1965 (nld-4, nld-9). The brick housing blocks of 1915–1935 in Amsterdam and other cities have steep roofs and windows with several horizontal bars (nld-22).
  - Gallery-access blocks with lifts: 27% of flats, the form of 1965–1974 and still built; a ten-storey block is the textbook example (nld-4, nld-10).
  - Upper and lower flats and maisonettes: 16%, mostly from before 1965 (nld-4).
  - Storeys, roof forms and materials of the blocks are judgement.
- **`shop_commercial`**
  - Two thirds of shop units are under 250 m² and one in ten is 1,000 m² or more (nld-5). The row is otherwise judgement: shop houses in old centres, shop rows under flats on post-war estates (nld-8), sheds at the edges.
- **`office`**
  - Sixty buildings reach 100 m, 48 of them since 2000: 25 in Rotterdam, 11 in The Hague, 9 in Amsterdam; most are 100–120 m with 25–35 floors (nld-24). Amsterdam's office district began in the 1970s with glass towers (nld-25).
- **`industrial`**
  - A third of all non-residential floor area (nld-5). The look is judgement.
- **`rural_farm`**
  - 49,900 farms in 2024, 97,000 in 2000; about half keep grazing animals (nld-7).
  - **Hall farm:** three aisles, house in front, barn behind; Drenthe, Overijssel, Gelderland, Utrecht, South Holland, North Brabant and Limburg; timber frame and thatch first, brick and tiles later (nld-11).
  - **Long farm:** house, byre and barn in line with the doors in the long wall; brick front house; thatch with red and blue pantiles on the lower courses (nld-13). One of 1750 measured 35 m by 10 m.
  - **Head-neck-body farm:** Friesland and north and west Groningen (nld-14).
  - **Stolp:** a square farm under a reed pyramid with a panel of black glazed tiles; a few thousand stand in North Holland (nld-12, nld-15).
  - Modern sheds were not surveyed. Greenhouses cover 10,000 ha (nld-7) and have no class.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Titles, URLs and licences are in [`tables/NLD-sources.csv`](tables/NLD-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| nld-1 to nld-3 | S | CBS: dwellings by type and period (2022), stock in 2024, new flats (2026) | Types, periods, provinces, cities |
| nld-4 | S | RVO, example dwellings 2022 (WoON 2018 counts) | Types by access and period; construction |
| nld-5 | S | RVO, overview of non-residential buildings, 2025 | Shops, offices, industry |
| nld-6 | L | TABULA/EPISCOPE country page | The typology's classes |
| nld-7 | S | CBS, facts and figures on farming | Farms, glass |
| nld-8 to nld-22 | L | Dutch Wikipedia: row house, walk-up flat, gallery, four farm types, roof tile, estates of 1970–85 and 1995–2005, through-lit house, thatch, brick, semi-detached, Amsterdam School | Forms, materials, regions |
| nld-23 to nld-25 | L | English Wikipedia: climate, tallest buildings, Zuidas | Climate, offices |
| nld-26, nld-27 | Ph | Commons categories: terraced houses, farmhouses | Where photographs are |
| nld-28 to nld-31 | Ph | Four Commons files (Delft, a thatched farm, Kaatsheuvel, Amsterdam) | Reference only |

- **Photographs:** only the file pages could be read (author, date, licence), not the images. They are cited as reference and support no colour or share. None is copied.
- **Texts** are summarised in the compiler's words. CBS and RVO pages state no licence; Wikipedia is CC BY-SA 4.0.

## Gaps

- **No statistics on wall or roof material, roof form or storeys.** The building register does not hold them. Brick at nine houses in ten, the tile split and flat roofs are judgement.
- **Every colour is judgement**; no photograph could be viewed, and no site is built here.
- **Counts are of dwellings**, not buildings, so the flat shares overstate flats among buildings.
- **Shops, offices and industry:** unit counts only; nothing on their look.
- **Farm types:** regions from encyclopedia articles; no count by type except "a few thousand" stolp farms.
- **The 1930s house, the black barn-style house and the white rendered house** of the pack have no source.
- **Fetches that failed** (not cited): Dutch Wikipedia "Jaren 30-woning" and English "Housing in the Netherlands" (404, the titles were guesses); the heritage agency's study of farms of 1940–1965 (404); RVO's accountability report for the example dwellings (the text could not be read); a roofing trade paper on pitched roofs (read, no stock figures).
