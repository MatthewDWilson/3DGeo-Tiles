# Slovakia (SVK): ordinary building styles

Slovakia's ordinary buildings are rendered masonry family houses and painted panel blocks. The 2021 census counted 1,234,592 houses; almost 88% are family houses and they hold 49.2% of the dwellings, while 77,113 apartment buildings hold 45.9% (svk-2, svk-4). Almost 30% of all houses date from 1961 to 1980, the years of the self-built two-storey square house (svk-1, svk-19). Of the apartment buildings, 33,666 are large-panel, and 93% of those have been renovated (svk-6). Masonry is the bearing material of 72% of houses, adobe of 6.5%, timber of 3% (svk-4).

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SVK-regions.csv`](tables/SVK-regions.csv), [`tables/SVK-classes.csv`](tables/SVK-classes.csv), [`tables/SVK-sources.csv`](tables/SVK-sources.csv). Source ids such as `svk-4` refer to the last file and to the [sources](#sources) list.

## Region

This survey is at country level: one region, `svk-country`, the whole country. Three parts differ most from the national picture:

- **The Bratislava region.** The newest stock: houses built after 2016 are 12% of its houses, and only 3.6% predate 1919 (svk-4). It has the largest panel estate, Petržalka, begun in 1977 (svk-14), about 1.76 million m² of modern offices (svk-9) and most of the demand for logistics halls (svk-10).
- **The northern mountains** (Orava, Kysuce, Liptov, Turiec, and the Prešov region in the north-east). Log houses under steep roofs are the old house (svk-15, svk-16, svk-17). Timber is the bearing material of 4.05% of houses in the Prešov region against 3% nationally (svk-4, svk-5). The pitched-roof "Orava" version of the square house, on three floors, belongs here (svk-19).
- **The southern lowland** (the Danube plain, Žitný ostrov, the eastern lowland). Long single-storey houses of earth or adobe on a stone plinth, lime-washed, once roofed in reed or straw (svk-15). The Nitra region has the largest share of the country's houses, 15.4%, and the most from 1961 to 1980 (svk-1).

A later split into these three and a central remainder is the obvious next step.

## National statistics

Houses, census of 1 January 2021 (svk-1, svk-2, svk-4). "Houses" are all houses and other dwellings, occupied or not (svk-3).

| Measure | Value |
|---|---|
| Houses | 1,234,592 |
| Family houses | almost 88% of houses; 49.2% of the 2,235,586 dwellings |
| Apartment buildings | 77,113 (6.25% of houses); 45.9% of dwellings |
| Panel apartment buildings | 33,666 (over 43% of apartment buildings); 93% renovated (svk-6) |

| Period of construction | Share of houses |
|---|---:|
| before 1919 | 5.2% |
| 1919–1945 | almost 13% |
| 1961–1980 | 29.3% |
| 2001–2010 | almost 7% |
| 2011–2020 | 9.9% |
| 1946–1960, 1981–2000 and unknown | the remaining 36%, not split in the sources opened |

| Bearing material | Share of houses |
|---|---:|
| Masonry (brick, block) | 72% |
| Adobe (unfired brick) | almost 6.5% |
| Panel | 3.2% |
| Timber | 3% |
| Stone | 2.6% |
| Other, including stone with brick | 12% |

- **Renovation:** 32.2% of houses have renewed cladding (insulation) and 54.4% renewed windows; almost 39% have never been renovated (svk-1).
- **The census tables could not be opened.** The data pages returned no data (svk-3). The figures above are the headline values of the Statistical Office's news pages and of two reports that cite it.

## Classes

### `detached_house`

- **The old village house** (before 1946, about 18% of houses). Three rooms in a row; log walls in the north, earth and adobe in the south, brick in Záhorie. In the south it is whitewashed over a plinth painted blue, black, ochre or red; in the west it is pale blue or white. Roofs are hipped or gabled, steeper in the north (svk-15).
- **The square house** (1960s to 1980s). The commonest larger house of the period, built across the country (svk-18, svk-19).
  - Two identical floors over a partly sunk basement, often over 200 m² of floor area, built for two generations (svk-19, svk-20).
  - Brick or block walls; balconies, glass block and mosaic as decoration (svk-19, svk-20).
  - The flat-roofed cube is described as the commonest type of the 1970s and 1980s; a late version has a shed roof (svk-20). No source opened describes the low pyramid roof that many of these houses carry, so its share is judgement.
  - The "Orava" version has a pitched roof and three floors (svk-19).
- **Since 2001** (about 17% of houses). A new catalogue house has 100 to 120 m² (svk-20). Its form (bungalow with a low hip roof, or a house with a lived-in attic) is not described in any source opened.
- **Colours** are judgement. A third of houses have renewed cladding (svk-1).

### `terrace_row`

- The census does not separate row or semi-detached houses (svk-4).
- The square house was also joined into pairs and rows (svk-19). The Commons index lists town houses (svk-21); no image was viewed.
- The row is judgement.

### `apartment`

- **Before 1945:** two and three storeys, solid brick, timber floors, sloping roofs, no type designs (svk-11).
- **1945 to 1960:** up to six floors; type designs from 1950; mainly sloping roofs, with flat-roofed systems at the end of the 1950s (svk-11).
- **1960 to 1991:** prefabricated panel systems, up to thirteen floors; most flats were built in the 1960s and 1970s (svk-11). A typical example is a thirteen-floor block of 1978 in Bratislava with 48 dwellings and a flat roof (svk-12). Blocks reached sixteen storeys in former Czechoslovakia (svk-13).
- **Today:** 93% of panel buildings are renovated with new windows, a new envelope and a repaired roof (svk-6). The pastel colours of the renovated estates are judgement; the sources say only that the blocks were repainted (svk-13).
- Recent blocks were not surveyed.

### `shop_commercial`

No source was found. The row is empty.

### `office`

Bratislava has about 1.76 million m² of modern offices, 22% class A+, 39% class A and 39% class B (svk-9). Nothing on form or materials was found.

### `industrial`

About 4.8 million m² of class-A industrial space stood at the end of 2025, with demand around Bratislava and Senec (svk-10). Older factories and the form of the halls were not surveyed.

### `rural_farm`

- **Structure:** 25,658 farms on 1.89 million ha; legal entities (cooperatives and companies) are 12.2% of farms and farm 80% of the land; 47.3% of farms have under 5 ha (svk-8). Large cooperative yards therefore hold most farm buildings by area. No source describes them.
- **Old farmsteads:** barns across the rear of the plot, often side by side; separate granaries; in Záhorie the barns stand together outside the village (svk-15).

## Sources

24 sources, 7 of them statistics; see [`tables/SVK-sources.csv`](tables/SVK-sources.csv).

- **Statistics:** the Statistical Office's census news and data pages (svk-1, svk-2, svk-3); reports citing the census (svk-4, svk-5, svk-6); Eurostat (svk-7).
- **Literature:** farm structure (svk-8); office and industrial market notes (svk-9, svk-10); multi-family building by era (svk-11); a panel-block case study (svk-12); Wikipedia on panel blocks, Petržalka, folk architecture, Vlkolínec, Čičmany and Partizánske (svk-13 to svk-17, svk-24); the square house (svk-18, svk-19, svk-20).
- **Photographs, reference only:** three Wikimedia Commons category indexes (svk-21, svk-22, svk-23). No image was viewed.

## Gaps

- The census tables by type, period, floors and material were not readable; two period bands and every cross-tabulation are missing.
- No statistic on roof form, roof material or colour exists in what was opened. All of these are judgement.
- Row houses, shops, offices, factories and cooperative farm buildings have no descriptive source.
- The pyramid roof of the square house and the form of houses since 2001 rest on the compiler's knowledge.
- Refused or unreachable: the long-term renovation strategy on the European Commission's energy site (403), the OECD economic survey (403), a property agency's office figures (403), a Slovak newspaper article behind a paywall redirect, a news page on renovating old houses (403), the ministry's housing-construction report (connection reset twice), an architecture site (403). The national analytical report of the census and a ministry catalogue of house types were too large to fetch.
