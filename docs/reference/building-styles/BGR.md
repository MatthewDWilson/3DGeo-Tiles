# Bulgaria (BGR): ordinary building styles

Bulgaria has 2.12 million residential buildings and 4.26 million dwellings, and the two counts describe different countries. By buildings it is a land of low brick houses: 87.5% of residential buildings are houses, 55% have one floor and 37% two, 84% are of brick, and three in five stand in villages, where fewer than half are still lived in. By dwellings it is urban: 68% of dwellings are in towns, most of them in blocks of flats, of which the census counts 83,382. Large-panel buildings, the best-known Bulgarian housing type, are only 0.7% of residential buildings. The 2021 census records the kind of building, floors, structure and period. It does not record roof form, roof covering, the wall finish or any colour, and no photograph could be viewed, so those cells are empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `bgr-country`.

Data: [`tables/BGR-regions.csv`](tables/BGR-regions.csv), [`tables/BGR-classes.csv`](tables/BGR-classes.csv), [`tables/BGR-sources.csv`](tables/BGR-sources.csv). Source ids such as `bgr-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Bulgaria is surveyed as one region. A later split would start from these differences:

- **Sofia:** 17.7% of dwellings (bgr-2) and 9,598 of the 28,330 residential buildings of six or more floors (bgr-1). Its largest estate, Lyulin, was begun in 1971 and has 120,530 people (bgr-15). All six buildings above 100 m are here (bgr-14).
- **The Black Sea coast:** Burgas and Varna follow Sofia in tall residential buildings (bgr-1). Dwellings in Burgas district grew by 21.0% between 2011 and 2021, and 47.0% of them are fully insulated outside, the highest share in the country (bgr-2). Sunny Beach had 108 hotels by 1989 (bgr-19).
- **The villages of the north-west and the Danube plain:** the fewest renovated dwellings (9 to 10% in Montana, Vidin and Lovech, bgr-2), and old houses of adobe on stone with stone-slate roofs (bgr-9).
- **Mountain towns with National Revival houses:** Koprivshtitsa alone lists 383 monuments, dated 1810 to 1869 (bgr-17); Tryavna, Veliko Tarnovo and old Plovdiv keep others (bgr-18).

## National statistics

Residential buildings at the 2021 census (bgr-1): 2,123,142, of which 824,416 (38.8%) in towns and 1,298,726 (61.2%) in villages.

| Kind of building | Buildings | Share |
|---|---:|---:|
| House (one to three floors; includes twin and row houses) | 1,858,596 | 87.5% |
| Villa | 109,542 | 5.2% |
| Block of flats or cooperative building | 83,382 | 3.9% |
| Mixed-use buildings, hostels, summer kitchens and others | 71,622 | 3.4% |

| Floors | Share | | Structure and main material | All | Towns | Villages |
|---|---:|---|---|---:|---:|---:|
| One | 55.3% | | Brick with a concrete floor slab | 42.4% | 57.6% | 32.7% |
| Two | 37.2% | | Brick with timber joist floors, no concrete | 41.7% | 31.9% | 48.0% |
| Three to five | 6.2% | | Concrete frame with slabs and columns | 2.4% | 3.8% | 1.5% |
| Six or more | 1.3% | | Large panel | 0.7% | 1.4% | 0.3% |
| | | | Other (stone, adobe, timber and others) | 12.7% | 5.3% | 17.5% |

| Period of construction | All | Towns | Villages |
|---|---:|---:|---:|
| to 1959 | 34.8% | 22.8% | 42.4% |
| 1960 to 1969 | 20.8% | 21.8% | 20.2% |
| 1970 to 1979 | 15.8% | 19.2% | 13.7% |
| 1980 to 1989 | 13.6% | 15.5% | 12.4% |
| 1990 to 1999 | 6.7% | 8.7% | 5.4% |
| 2000 to 2009 | 4.5% | 6.9% | 3.0% |
| 2010 to 2021 | 3.8% | 5.2% | 2.9% |

- **Lived in:** 1,152,978 residential buildings (54.3%), against 73.1% in 2011; 64.9% in towns and 47.6% in villages (bgr-1).
- **Dwellings (bgr-2):** 4,261,454, of which 2,907,616 (68.2%) in towns; 80.3 m² each on average; 755,889 in Sofia. Fully insulated outside 24.2%, partly 7.7%; new windows throughout 38.9%.
- **Since the census:** 4,360,805 dwellings at the end of 2025 (bgr-3).
- **New building, first quarter of 2026 (bgr-4):** 1,241 residential buildings with 4,151 dwellings; 81.6% of the buildings are houses and 11.5% blocks; 74.1% have a concrete frame, 21.2% solid brick walls, 0.6% panels.
- **Earlier counts:** the 2011 census gave 1,773,216 residential buildings by period in the TABULA tables, 24% of them older than 1950 (bgr-7); the 2009 series gave 2,136,000 buildings and 3,789,000 dwellings (bgr-5).

## `bgr-country`: the classes

- **`detached_house`**
  - **What the census shows:** most houses are small and old. More than half of residential buildings have a single floor, a third were built before 1960, and two in five have brick walls with timber floors, the way of building before concrete slabs became usual (bgr-1).
  - **The later house:** brick with a concrete slab, 42.4% of buildings and 57.6% in towns (bgr-1). The census does not cross structure with floors, so the share of two-storey slab houses is not known.
  - **Empty houses:** nearly half of residential buildings are not lived in (bgr-1).
  - **Houses since 1989** are described as a break with the older house (bgr-11); buildings since 2000 are 8.3% of the stock.
  - **Not known:** roof form and covering, render against bare brick, colours, windows.
- **`terrace_row`**
  - Counted with houses; a twin house on one plot is one building (bgr-1). The row is empty.
- **`apartment`**
  - **Count:** 83,382 blocks and cooperative buildings; the class starts at two storeys with two flats to a floor (bgr-1).
  - **Structure:** about 15,000 large-panel and 51,000 concrete-frame residential buildings (0.7% and 2.4%, bgr-1). By subtraction most other blocks are of brick, but the census does not cross kind with structure.
  - **Panel building:** from 1958-59 to the early 1990s, in series of 4, 6 and 8 storeys, from about 30 plants (bgr-8, an unsourced article).
  - **Insulation:** 24.2% of dwellings are fully insulated outside and 7.7% in part (bgr-2), so many facades are no longer bare concrete or render.
  - **Not known:** dwellings by kind of building, storeys of blocks, roofs, finishes, colours.
- **`shop_commercial`**, **`industrial`**
  - Nothing found. 2.8% of residential buildings hold business premises (bgr-1).
- **`office`**
  - Tall buildings only: six above 100 m, five of them built since 2015; older tall buildings are hotels and state offices of 1967 to 1983 (bgr-14). Business Park Sofia is in Mladost (bgr-16).
- **`rural_farm`**
  - **Devetaki plateau (bgr-9):** undressed stone plinths, adobe walls with or without a timber frame, low hipped roofs on oak and acacia timbers, covered with loose limestone slates, Roman tile or 1950s interlocking clay tile.
  - **Village houses of the 1920s and 1930s** have ornamented, sometimes painted facades; many are neglected and in shared ownership (bgr-12).
  - Barns, byres and modern sheds were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/BGR-sources.csv`](tables/BGR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| bgr-1 | S | NSI, 2021 census, residential buildings | Kind, floors, structure, period, occupancy |
| bgr-2 | S | NSI, 2021 census, dwellings | Dwellings, size, insulation by district |
| bgr-3 | S | NSI, housing fund 2025 | Dwellings at the end of 2025 |
| bgr-4 | S | NSI, new residential buildings, Q1 2026 | New buildings by kind and structure |
| bgr-5 | S | NSI, housing fund 2009 | Earlier totals, definitions |
| bgr-6 | S | Eurostat, Housing in Europe 2025 | Overcrowding (33%); no house and flat split |
| bgr-7 | L | TABULA/EPISCOPE, Bulgaria page | Buildings by period in 2011 |
| bgr-8 | L | Bulgarian Wikipedia, panel block | Panel series, storeys, dates |
| bgr-9 | L | IHBC, the Devetaki Project | Village houses of one plateau |
| bgr-10 | L | Studia Historiae Oeconomicae 2026 (abstract) | Prefabricated estates; no figure |
| bgr-11 | L | TU Wien thesis record, 2016 (abstract) | Houses since 1989 |
| bgr-12 | L | Radio Bulgaria, Houses and People | Village houses of the 1920s and 1930s |
| bgr-13 | L | Ministry of Regional Development, 2026 | Renovation targets |
| bgr-14 | L | Wikipedia, tallest buildings in Bulgaria | Tall buildings |
| bgr-15 to bgr-19 | L | Wikipedia: Lyulin, Mladost, Koprivshtitsa, National Revival, Sunny Beach | Places |
| bgr-20 to bgr-23 | Ph | Wikimedia Commons: two category pages, two photograph pages | Reference; pages read, images not viewed |

## Gaps

- **No statistics on roof form, roof covering, wall finish or colour.** The census records structure, not appearance. Every such cell is empty.
- **Dwellings by kind of building:** the share of dwellings in blocks, and in panel blocks, was not found. The census release on dwellings does not give it.
- **Structure is not crossed with floors or period,** so the two-storey house of the 1960s to 1980s, which the draft pack made the commonest house, cannot be counted.
- **Row and twin houses** are not separable from houses.
- **Non-residential buildings:** no count and no description of shops, offices, factories or farm buildings.
- **Photographs:** pages could be read only as text; no colour or form was checked.
- **Sources that failed:** the World Bank housing assessment of 2017 (403) and its feature page (404); a paper on renovating multi-storey housing (403); the national radio's page on panel blocks (certificate error); the 2011 census report (host not found); a Wikipedia page guessed for Revival architecture and a Commons category guessed for panel buildings (404); a journal paper on Revival houses (the link led to the journal's front page). The TABULA brochure for Bulgaria was fetched but its text could not be read.
- **Köppen classes** are the compiler's, not from a source.
