# Costa Rica (CRI): ordinary building styles

Costa Rica lives in single-storey houses under metal sheet. In the household survey of 2018, 97.7% of dwellings had a roof of metal or zinc sheet, and no other roof covering reached 2%. Walls are concrete block in three dwellings out of five, precast concrete posts and planks in about one in seven, and timber in one in nine. Almost two thirds of dwellings stand on their own lot and a third in rows; fewer than one in twenty is in a condominium, and under 2% are in a building of flats. Towers are recent and nearly all in San José. Only the houses rest on statistics; shops, offices, industry and farm buildings are almost undescribed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/CRI-regions.csv`](tables/CRI-regions.csv), [`tables/CRI-classes.csv`](tables/CRI-classes.csv), [`tables/CRI-sources.csv`](tables/CRI-sources.csv). Source ids such as `cri-2` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `cri-country`, the whole country. No statistics by region were reached. The parts that differ most from the national row:

- **Greater San José and the Central Valley.** 1,093,308 of the 1,778,254 occupied dwellings of 2023 are in the Central region (cri-8). Rows of joined houses, gated condominiums and all the towers are here (cri-17, cri-18), and so are the last adobe and bahareque houses (cri-15, cri-16).
- **The Caribbean lowlands around Limón.** Timber houses of the railway and banana-company period, raised on posts against floods, with wide corridors and tall windows (cri-14).
- **Guanacaste and the Pacific coast.** The fastest-growing part: Santa Cruz alone took 9.8% of the residential floor area permitted in 2025 (cri-10). Rain is about 1,600 mm a year at Liberia against over 5,000 mm on the Caribbean slopes (cri-21).
- **The former banana towns of the south Pacific** (Quepos, Golfito, Palmar Sur). Over 3,000 two-storey timber company houses were built there in the late 1930s (cri-13).

## National statistics

Dwelling type (cri-1, cri-9):

| Type | 2018 file, unweighted | 2023, weighted |
|---|---:|---:|
| Independent house | 62.6% | 62.7% |
| In a row or contiguous | 32.7% | 32.2% |
| House in a condominium or gated estate | 2.4% | 4.8% (with flats) |
| In a building (flat) | 1.7% | |
| Shack (tugurio) and tenement | 0.5% | under 0.25% |

Wall and roof material (cri-2, cri-3, cri-5, cri-6):

| Material | 2018, 35,096 dwellings | 2011, 5,561 households |
|---|---:|---:|
| Walls: block or brick | 60.2% | 59.7% (cement, cement block, brick) |
| Walls: prefabricated concrete | 14.0% | 10.8% |
| Walls: timber | 11.0% | 14.1% (planks 9.6%, reused timber 4.5%) |
| Walls: zócalo (masonry base, timber or sheet above) | 7.7% | 11.0% |
| Walls: fibre-cement sheet | 5.3% | not a category |
| Walls: zinc sheet and waste | 1.8% | 1.9% |
| Roof: metal or zinc sheet | 97.7% | 97.3% |
| Roof: a floor above, or cement | 1.1% | 0.9% |
| Roof: fibre cement | 0.5% | 0.6% |

- Both files are unweighted case counts from the survey catalogues, not official tables. They agree with each other and, for dwelling type, with the weighted 2023 figures.
- **Stock and growth.** 1,211,964 occupied dwellings in 2011 (cri-7) and 1,778,254 in 2023 (cri-8): about a third of the occupied stock is newer than 2011.
- **State.** 7.7% of dwellings are in bad and 34.6% in fair state in 2023 (cri-8); the roof is bad on 12.5% (cri-4).
- **What is built now.** 24,525 dwellings and 2.44 million m2 in the permits of 2023, 99 m2 a dwelling; dwellings of 40 to 70 m2 are about half of new ones over ten years, and small ones are commonest away from the Central region (cri-8). Housing is 66% of the floor area permitted in 2025 (cri-10).

## Classes

### Detached houses

- **The block house.** Reinforced hollow concrete block is the country's own masonry: 86% of 1,856 buildings surveyed in the canton of San José, nearly all of one or two storeys (cri-12). Whether it is rendered is not recorded; the 0.50 render and 0.10 bare block in the table are judgement.
- **The precast house.** Concrete columns at most 1.5 m apart with horizontal planks slotted between them and a tie beam on top; single-storey; over 40 years in use and the usual system of subsidised housing (cri-11). Its share is 10.8% in 2011 and 14.0% in 2018 (cri-5, cri-2); one article gives 23.8% for 2016 (cri-11).
- **Timber and mixed walls.** Timber falls from about 14% to 11% between the two files; zócalo and fibre-cement sheet together hold 13% (cri-2).
- **Earth.** Adobe was banned after the earthquake of 1888 (cri-13). Six cases in 5,561 had earth walls in 2011 (cri-5). Escazú had 683 adobe and bahareque houses in the early 1960s, 28% of its houses (cri-15); 450 were recorded in four districts of Santo Domingo de Heredia (cri-16).
- **Roofs.** Metal sheet everywhere. Tile is not a survey category and survives on old earth houses only (cri-15).

### Houses in rows

- A third of dwellings (cri-1, cri-9). No source describes them apart from the materials of all dwellings; the row in the table repeats those.

### Apartment blocks

- 1.7% of dwellings in 2018 (cri-1). Apartment buildings are 47% of the housing projects on sale in 2023 (cri-8).
- Condominium towers in the four central districts of San José from about 2005, up to 97 m by 2012 (cri-18).

### Shops

- No source. In San José nine buildings in ten of any use are block masonry of one or two storeys (cri-12).

### Offices

- Public office buildings of 1967 to 1982, 50 to 80 m; private towers from 2012, the tallest 140 m with 38 floors (2021); three buildings reach 100 m (cri-17, cri-19).
- Reinforced concrete is 11% of buildings in the central district of El Carmen (cri-12). Concrete frames, brick infill, aluminium and tinted glass from the mid-century (cri-13).

### Industry

- Steel is 15% of buildings in La Uruca (cri-12). Parks at El Coyol de Alajuela, with over 100,000 m2 under construction in 2019, and sheds of 3,800 m2 near the port of Caldera (cri-20).

### Farm buildings

- The national roof figure leaves no room for another material in the countryside (cri-3). Old country houses with corridors in the Central Valley (cri-16); timber on posts in the Caribbean lowlands (cri-14). Nothing on barns, dairies or packing sheds.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/CRI-sources.csv`](tables/CRI-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| cri-1 to cri-4 | S | INEC household survey 2018, variables in the IHSN catalogue | Dwelling type, walls, roof, roof state |
| cri-5, cri-6 | S | MICS 2011, variables in the World Bank catalogue | Walls and roof in 2011 |
| cri-7 | S | INEC, census 2011, provincial indicators | Occupied dwellings in 2011 |
| cri-8 | S | UCR, FUGEHAB and CFIA, housing sector report 2023 | Stock, state, permits, sizes |
| cri-9 | L | El Financiero on the 2023 survey | Weighted dwelling types |
| cri-10 | L | Delfino.cr on construction statistics 2025 | Floor area by use and place |
| cri-11 | L | Métodos y Materiales (UCR), precast house standard | The post-and-plank system |
| cri-12 | L | Esquivel Salas, San José building inventory | Structure and storeys in San José |
| cri-13 | L | Wikipedia (es), Arquitectura de Costa Rica | Periods, earth, timber, concrete |
| cri-14 | L | Teletica, Limón's timber houses | Caribbean houses |
| cri-15, cri-16 | L | Teletica; La Nación, adobe houses | Earth houses, counts |
| cri-17, cri-18 | L | La Nación, tall buildings and towers | Heights, dates, districts |
| cri-19 | D | Skyscraper Center, Costa Rica | Ten tallest buildings |
| cri-20 | L | El Financiero, industrial parks | Sheds and their places |
| cri-21 | L | Wikipedia (en), Geography of Costa Rica | Climate |
| cri-22, cri-23 | Ph | Commons categories, houses and farmhouses | What is photographed |
| cri-24 | Ph | Tirrases street; Ll1324; public domain | Residential street |
| cri-25 | Ph | Timber house, Santa Cruz; Antonio.solera; GFDL or CC BY-SA 4.0 | Timber house |

- **Photographs:** none was viewed. The tool returns a page's text, so only titles, descriptions, authors and licences were read. Nothing is copied. **Texts:** all summarised in the compiler's words. PDFs and one EPUB were read with a text extractor and not kept.

## Gaps

- **No official table of wall or roof material was reached.** The figures are unweighted counts from survey catalogues. The census tables of 2011 were not found, and the census of 2022 covered only part of the country.
- **The precast share** is 14% in the 2018 file and 23.8% in one article for 2016; the difference is not explained.
- **Render against bare block,** and corrugated against ribbed sheet, are not in any source.
- **No colour evidence.** Every colour cell is empty; "soft tones" for Limón is all that was found. **Roof forms, pitches, eaves, windows, balconies, eras:** no source.
- **No regional or urban and rural split** of materials. **Low apartment buildings, shops, mid-rise offices, sheds and farm buildings** are undescribed. **Köppen classes** are the compiler's.
- **Requests that failed** (not cited): the national exposure-model paper (503 at the publisher); the regional exposure documentation (404); the housing report of 2022 (file too large for the tool); one journal host (certificate error).
