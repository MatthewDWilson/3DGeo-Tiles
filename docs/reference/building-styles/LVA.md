# Latvia (LVA): ordinary building styles

Latvia's cadastre holds 363,991 residential buildings: 309,929 single-dwelling houses, 13,938 two-dwelling houses and 39,477 buildings with three or more dwellings. The houses are old, of timber or of mixed timber and masonry, with white sand-lime brick from the Soviet years, and most have roofs of asbestos-cement sheet. The multi-apartment buildings hold more floor area than all the houses together, and two thirds of the people live in flats. By number they are mostly small and old: over a quarter have wooden walls, a third are masonry buildings of one or two storeys, and 45% date from before 1941. By people the Soviet blocks dominate: brick walk-ups of series 316, 318 and 103 and panel blocks of series 464, 467, 602, 119 and 104, mostly of five and nine storeys. A third of the people live in Riga, which adds tenements of about 1900 and some 4,000 wooden buildings. Counts, storeys, ages and the wood and brick shares of multi-apartment buildings are statistics. Roof shares, the materials of houses and all colours are estimates; no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/LVA-regions.csv`](tables/LVA-regions.csv), [`tables/LVA-classes.csv`](tables/LVA-classes.csv), [`tables/LVA-sources.csv`](tables/LVA-sources.csv). Source ids such as `lva-1` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `lva-country`: Latvia | whole country | This pass is at country level only. The Soviet series of blocks stand in Riga and the other towns alike (lva-10, lva-11). | none | medium |

Parts of the country that differ most, and would be the first regions in a later split (residential buildings by region, lva-1):

| Region | Single-dwelling | Two-dwelling | Three or more dwellings | What sets it apart |
|---|---:|---:|---:|---|
| Riga | 14,786 | 2,204 | 11,710 | Tenements, a third of the centre Art Nouveau (lva-17); about 4,000 wooden buildings (lva-18); the panel estates (lva-15, lva-16); all the tall buildings (lva-25) |
| Pierīga | 81,114 | 2,886 | 5,513 | The ring round Riga, with the most living space per person (lva-2); Jūrmala's wooden resort houses (lva-21) |
| Latgale | 81,245 | 3,780 | 5,931 | A quarter of all houses; wooden houses of the Old Believers in another style (lva-22) |
| Vidzeme | 62,748 | 1,930 | 5,860 | – |
| Kurzeme | 40,989 | 2,445 | 7,075 | Wooden town houses of Kuldīga and Liepāja (lva-18, lva-27) |
| Zemgale | 29,047 | 693 | 3,388 | – |

## National statistics

Buildings by main use in the cadastre (lva-1). The table also lists 826,671 "other" buildings (outbuildings) and 32,116 engineering structures, left out here.

| Use | Buildings | Floor area, million m² | Survey class |
|---|---:|---:|---|
| Single-dwelling houses | 309,929 | 36.50 | `detached_house` |
| Two-dwelling houses | 13,938 | 2.20 | `detached_house` |
| Houses with three or more dwellings | 39,477 | 51.55 | `apartment`, `terrace_row` |
| Wholesale and retail buildings | 8,089 | 5.08 | `shop_commercial` |
| Office buildings | 7,124 | 6.53 | `office` |
| Industrial production buildings | 32,976 | 18.21 | `industrial` |
| Warehouses, silos, bunkers | 17,384 | 9.07 | `industrial` |
| Agricultural non-residential buildings | 85,003 | 23.17 | `rural_farm` |
| Hotels | 2,928 | 2.35 | – |

Multi-apartment buildings by kind and period (lva-1):

| Kind | to 1941 | 1941–1960 | 1961–1979 | 1980–1992 | 1993–2002 | 2003–2014 | 2015–2019 | All |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Wooden walls | 8,622 | 1,472 | 472 | 77 | 20 | 34 | 7 | 10,704 |
| 1–2 storeys | 5,257 | 2,833 | 3,057 | 638 | 91 | 226 | 26 | 12,128 |
| 3–5 storeys | 2,644 | 918 | 5,350 | 3,385 | 243 | 597 | 63 | 13,200 |
| 6–9 storeys | 674 | 32 | 361 | 657 | 52 | 195 | 36 | 2,007 |
| 10 or more storeys | 0 | 0 | 172 | 264 | 23 | 72 | 9 | 540 |

- **Wall material of multi-apartment buildings:** brick 53.4%, wood 27.8% (lva-1).
- **Dwellings, census 2021:** 1,063,939, of which 76% occupied; 32.6% are from before 1961, 59.1% from 1961–2000 and 7.6% from the last twenty years. Of the 26,700 dwellings of the last ten years, 47.2% are in private houses, 48.3% in apartment buildings and 4.2% in two-dwelling houses (lva-2). 65% of the population lived in flats in 2021 (lva-5).
- **People by wall material of their building, census 2000:** brick or stone 38.8%, concrete 31.7%, wood 17.9%, mixed 10.4%, other 1.1% (lva-3).
- **People by building, census 2000:** single-family house 25.9%, two-dwelling house 3.8%, 3–9 dwellings 10.3%, 10–49 dwellings 25.5%, 50 or more 34.6% (lva-3).
- **Dwelling floor area by age, census 1989:** in the countryside 45% was from before 1941 and 43% from 1961–1988; in towns 25% and 64% (lva-4).
- **Asbestos-cement sheet roofing:** about one million tonnes in the cadastre in 2022, some 40% on dwellings and 60% on other buildings; it fell by about 12,000 tonnes from 2015 to 2022. One municipality estimates it on four in five of its houses (lva-8).
- **Use in the tables:** `stock_share` is over 544,167 buildings: the residential ones and the non-residential ones with a stated use. Housing-stock statistics are no longer published by the statistics office (lva-7).

## `detached_house`

- **Count:** 323,867 houses of one or two dwellings; three in ten people lived in them in 2000 (lva-1, lva-3).
- **Age (derived):** about 0.40 from before 1941, 0.46 from 1941–1990, 0.14 since; from the rural floor areas of 1989 (lva-4) and the tenth of residential buildings built after 2003 (lva-1).
- **Walls (derived):** timber boards 0.42 and logs 0.08, brick 0.30, render 0.18. The census of 2000 gives wood and mixed walls for 28% of all people while 30% lived in houses (lva-3); some of the wood is in apartment houses. The split of masonry into bare brick and render is judgement.
- **Roofs:** asbestos-cement sheet is set at 0.50 on the strength of lva-8; the rest is judgement.
- **Not found:** any description of the houses of each period, including the prefabricated "Līvāni" house of the 1980s, which the first draft of the style pack drew.

## `terrace_row`

- No count and no description; row houses fall under buildings with three or more dwellings (lva-1). The row is empty apart from two storeys, which is judgement.

## `apartment`

- **Wooden apartment houses (28% of buildings):** four fifths are from before 1941 (lva-1). In Riga mostly nineteenth-century, rebuilt after the fire of 1812; two-storey workers' houses in Grīziņkalns; facades with surrounds, pilasters, cornices and shutters (lva-18, lva-19, lva-20).
- **Masonry buildings of one or two storeys (31%):** built in every period to 1979 (lva-1). No source describes them.
- **Tenements, to 1941:** 3,318 buildings of three to nine storeys (lva-1). In central Riga a third of buildings are Art Nouveau, mostly of 1904–1914, limited to six storeys (lva-17).
- **Stalin-era, 1941–1960:** brick, two to six storeys, plastered and coloured (lva-12).
- **Brick series, 1960s–1990s:** 316 and 318, five storeys, white sand-lime brick with red-brick accents, the earliest without balconies; 103, mostly five storeys, brick cross walls with panels, from the early 1970s, the most widespread series (lva-11, lva-13).
- **Panel series:** 464 and 467-A, five storeys, grey panels, balconies then loggias; 467, nine storeys, light grey panels and gravel plaster; 602, nine storeys, expanded-clay panels faced in white tile, from the mid-1970s; 119, nine storeys, early 1980s; 104, towers to sixteen storeys (lva-10, lva-12, lva-13). Panel blocks have flat roofs (lva-12).
- **Since 1993:** 4% of buildings (lva-1, lva-9).
- **Tables:** the eras and the wood and brick shares are those of the buildings; flat roofs (0.50) follow from the storey table, and roof materials are judgement.

## `shop_commercial`, `office`, `industrial`

- Counts and floor areas only (lva-1): an average shop building has 630 m², an office building 920 m², an industrial building 550 m².
- Tall buildings: 19 completed, of 13 to 32 floors, all in Riga, from 1955 to 2024; offices, a hotel and public buildings among those named (lva-25).
- No source describes materials. The rows carry only the stock shares.

## `rural_farm`

- **Count:** 85,003 agricultural buildings, about 270 m² each (lva-1).
- **The farmstead:** separate timber buildings round a yard, with the dwelling in the middle: cattle shed with a hay loft, granary, threshing barn on a rise apart, bath-house (lva-22, lva-23). Roofs were gabled and thatched (lva-22). Homesteads of the 1930s are shown as a group of their own in the open-air museum (lva-24).
- **Now:** asbestos-cement sheet is widespread on non-residential roofs (lva-8).
- **Not found:** collective-farm buildings and modern sheds, which must make up most of the 85,003.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LVA-sources.csv`](tables/LVA-sources.csv).

- **S:** lva-1, renovation strategy 2020 with cadastre tables; lva-2, census 2021 as reported by LSM; lva-3, census 2000; lva-4, census 1989 in the housing concept of 1995; lva-5, Eurostat; lva-6 and lva-7, statistics-office tables (structure and notices only).
- **L, reports:** lva-8, asbestos waste evaluation 2023; lva-9 to lva-11, Ministry of Economics on the stock and the series.
- **L, web:** lva-12 and lva-13 on the building series; lva-14 to lva-17, lva-21 and lva-24 to lva-26, Wikipedia; lva-18 to lva-20 on Riga's wooden buildings; lva-22 and lva-23 on farmsteads.
- **Ph:** lva-27 to lva-30, Wikimedia Commons pages. Only lists of files and one file page were read; no image could be viewed, so no photograph stands behind any figure.

## Gaps

- **Houses by age and by wall material** are derived from censuses of 1989 and 2000 that count floor area and people, not houses.
- **No roof statistics** beyond the tonnage of asbestos-cement sheet. Roof forms and the split of roof materials are judgement.
- **Colours:** only the apartment row has any, read from descriptions of the series. No photograph could be viewed.
- **The Līvāni house, row houses, new suburban houses, shops, offices, sheds and collective-farm buildings:** no description found.
- **Buildings against people:** the apartment row counts buildings, so small old buildings weigh heavily. A style that follows people would weight panel blocks more.
- **The Riga row of the 2000 wall-material table** does not add up in the published text, so it is not used.
- **Not opened or failed:**
  - The census 2021 report of the statistics office (over the size limit) and its database tables (figures not readable; one server error).
  - The English text of the renovation strategy on the European Commission site (403); the Latvian text was read instead.
  - The Springer chapter on Riga's housing estates (service unavailable); Riga Technical University papers (redirected or host not found); an Interreg guide (403); a Vytautas Magnus University paper (404).
  - Wikipedia pages on the Līvāni house, on Riga's wooden architecture and on Imanta (404, the titles were guesses); a Commons category name (404).
