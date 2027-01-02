# Chile (CHL): ordinary building styles

Chile's ordinary building is a low house under a light pitched roof of metal sheet. Earthquakes set the pattern: walls are brick masonry tied with concrete columns, or a light timber frame, seldom more than two storeys, and roofs are timber with sheet on top. The 2024 census counted 7,642,716 dwellings: 78.7% houses and 19.9% flats, against 82.7% and 12% in 2002. Masonry is the main wall of 43% of dwellings, and metal or fibre-cement sheet covers 68% of roofs. Flats are concrete in the cities of the north and in Santiago, where towers of 30 to 43 floors now stand. Wall and roof material and dwelling type rest on statistics; every colour, window and roof-form figure is the compiler's estimate, and no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/CHL-regions.csv`](tables/CHL-regions.csv), [`tables/CHL-classes.csv`](tables/CHL-classes.csv), [`tables/CHL-sources.csv`](tables/CHL-sources.csv). Source ids such as `chl-7` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `chl-country`, the whole country. Chile is 4,000 km long and far from uniform. The parts that differ most from the national row:

- **The north** (Arica to Atacama). Desert; concrete is the main wall of 67% of the housing floor area authorised in Arica y Parinacota in 2002–2021 and 57% in Antofagasta (chl-7). The share of flats has risen most in Arica y Parinacota (13.5 points since 2002), ahead of the Metropolitan Region (12.9), Tarapacá (11.5) and Antofagasta (10) (chl-1). Iquique has 11 of the country's 40 buildings over 100 m (chl-17).
- **Santiago.** 35% of dwellings are flats, and over 80% in Providencia, Santiago and Ñuñoa (chl-3). Concrete is 63% of authorised housing area (chl-7).
- **The central valley** (Valparaíso to Biobío). The home of brick masonry: 82% of the country's masonry houses (chl-9), 56% of authorised area in Maule and 52% in O'Higgins (chl-7). Also the home of adobe: patio houses and estate houses under clay tile (chl-12, chl-15).
- **The south** (Araucanía to Magallanes). Timber: 60% of authorised housing area in Los Ríos, 51% in Aysén, 50% in Los Lagos (chl-7). Shingle-clad houses and stilt houses in Chiloé (chl-14, chl-21). Valparaíso's hill houses, from the late nineteenth century and the rebuilding after 1906, are a small case of their own (chl-18).

A later split into north, Santiago, central valley and south is the obvious next step.

## National statistics

Dwellings by type, censuses of 2002, 2017 and 2024 (chl-1, chl-3):

| Type | 2002 | 2017 | 2024 |
|---|---:|---:|---:|
| House | 82.7% | – | 78.7% (5,040,254) |
| Flat | 12% | 17.5% | 19.9% (1,274,376) |
| Emergency house (mediagua) | 3.6% (141,145) | – | 0.3% (19,936) |

- The ministry's own reading of the same census gives flats 20.7% and 27,490 emergency houses (chl-3); the denominators differ. **Derived eras.** The 2002 figures imply about 3.9 million dwellings, so about 0.47 million flats and 3.2 million houses. On that reading 63% of today's flats and 36% of today's houses were built after 2002. This is the compiler's arithmetic, not a published table.

The census does not split houses into detached and attached. The 2022 household survey does, here for people aged 60 and over only (chl-6):

| Dwelling type | 2015 | 2017 | 2022 |
|---|---:|---:|---:|
| Detached house | 50.1% | 48.0% | 46.3% |
| House paired on one side | 28.4% | 31.4% | 28.8% |
| House paired on both sides | 11.4% | 11.0% | 13.4% |
| Flat, building with lift | 3.6% | 3.2% | 5.2% |
| Flat, building without lift | 5.7% | 5.7% | 6.0% |

Wall and roof material, same survey and group (chl-6), with the census where it gives a figure (chl-1):

| Material | 2015 | 2022 | Census 2024, all dwellings |
|---|---:|---:|---:|
| Walls: reinforced concrete | 12.5% | 14.4% | – |
| Walls: masonry (the row label is cut in the source) | 53.0% | 51.0% | 43% |
| Walls: lined timber or steel frame | 29.5% | 29.2% | – |
| Walls: unlined frame | 2.0% | 2.8% | – |
| Walls: adobe, mud or wattle | 3.0% | 2.5% | – |
| Roof: metal sheet | 59.9% | 64.6% | 68% with fibre cement |
| Roof: fibre-cement sheet | 21.5% | 12.9% | |
| Roof: tiles or shingles of any kind | 10.7% | 12.4% | – |
| Roof: concrete slab | 7.9% | 9.9% | – |

Other figures:

- **Structures.** A model built from the 2002 census and the permits of 2002–2014 counts 4.26 million residential structures, 99.5% of them houses. Of houses, timber is 32%, reinforced brick masonry 26%, adobe 4.6%, emergency houses 1.5%. Of 22,553 apartment buildings, 45% are masonry (three storeys 14%, four 25%, five 6%) and 55% concrete (3 to 9 storeys 37%, 10 to 24 16%, 25 and more 2%) (chl-8). Urban dwellings: masonry 50%, concrete 25%, timber 22%, adobe 3%. Rural: timber 57%, masonry 31%, adobe 10%, concrete 2% (chl-8).
- **New building.** Housing floor area authorised in 2002–2021: concrete 45.7%, masonry 33.5%, timber 17.0%, steel 1.1%. Masonry led in 2002 and has fallen steadily; concrete has grown strongly since 2010 (chl-7).
- **Condition.** Wall, roof and floor materials are acceptable for 88.9% of households, 90.1% in towns and 80.4% in the country (chl-4). In 2024 walls are acceptable in 95.3% of dwellings and roofs in 99.7% (chl-2). 71,961 households lived in informal camps in 2022 (chl-5).

## Classes

### Detached houses, pairs and rows

- **Form.** One or two storeys, regular rectangular plan; the usual extension pushes the dining room out to the building line and leaves an L (chl-9). The minimum clear height is 2.3 m (chl-9). State-built units are 5 by 6 m to 7 by 7 m (chl-10).
- **Walls.** Clay brick, machine-made hollow or handmade, 14 to 20 cm thick, with concrete tie-columns and beams; built since the 1930s and now by contractors in large batches (chl-9). The census respondent often cannot tell rendered masonry from concrete (chl-8). The rest is timber frame lined with boards or sheet.
- **Roofs.** Timber trusses with timber gables and screwed sheet (chl-9). Fibre-cement sheet is giving way to metal (chl-6).
- **Emergency houses.** Timber panels, 6.1 by 3 m, zinc roof (chl-13); now 0.3% of dwellings (chl-1). Not known: bare against rendered brick, the cladding of timber houses, roof-form shares, every colour.
- **Rows.** Houses joined on both sides are 11 to 13% of older people's dwellings (chl-6). Two kinds: rows of state housing, two storeys in groups of up to eight (chl-10), and old continuous streets of one-storey adobe houses in the central valley (chl-12, chl-15). Stilt houses in Chiloé also stand in rows (chl-15).

### Apartment blocks

- **Masonry walk-ups** of three and four storeys, 12 to 30 m long and 5 to 8 m deep, in parallel rows on housing estates since the 1980s; sheet roofs on timber; openings 25 to 30% of the wall; balconies often filled in (chl-10, chl-11).
- **Concrete blocks and towers.** Anything over five storeys is reinforced concrete (chl-8). One Santiago commune approved 75 towers of 30 to 43 floors in 2014–2016 (chl-16). Nothing was found on their facades, balconies or colours.

### Shops, offices, industry, farms

- No source was found for shops or industrial buildings; the rows are empty. Offices: only the tallest are listed. 40 buildings reach 100 m, 26 in Santiago; 31 date from 2000 or later (chl-17).
- **Farm buildings.** Rural dwellings are 57% timber, 31% masonry and 10% adobe (chl-8). The adobe estate house is one storey round a yard, under clay tile with eaves for shade (chl-12, chl-15). Nothing was found on barns or sheds.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/CHL-sources.csv`](tables/CHL-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| chl-1 | S | INE, 2024 census housing release | Dwelling types, masonry and sheet-roof shares |
| chl-2 | S | Housing ministry, census booklet no. 2 | Dwelling count, condition |
| chl-3 | L | Pauta, the ministry's census analysis | Flats by year and place |
| chl-4 | S | Casen 2017, housing results | Material condition by zone |
| chl-5 | S | Casen 2022, housing results | Camps; context |
| chl-6 | S | CIES infographic, Casen 2015–2022, older people | Detached, paired, rows; wall and roof material |
| chl-7 | S | CIM UC, permit database 2002–2021 | Wall material of new housing by region |
| chl-8 | L | Álvarez and others, exposure model | Structures by material and height |
| chl-9 | L | World Housing Encyclopedia 181 | Confined masonry house |
| chl-10 | L | World Housing Encyclopedia 7 | State housing in masonry |
| chl-11 | L | World Housing Encyclopedia 8 | Estate blocks |
| chl-12 | L | Wikipedia (es), Arquitectura de Chile | Adobe, timber, periods |
| chl-13 | L | Wikipedia (es), Mediagua | Emergency house |
| chl-14 | L | Wikipedia (en), Chilotan architecture | Chiloé timber and shingles |
| chl-15 | L | Marca Chile, traditional architecture | Central-valley house, stilt houses |
| chl-16 | L | CIPER, Estación Central towers | Towers of 30 to 43 floors |
| chl-17 | L | Wikipedia (es), tallest buildings | Tall buildings by city and decade |
| chl-18 | L | Wikipedia (es), Valparaíso | Hill housing, periods |
| chl-19 | Ph | Commons category, Houses in Chile | Types photographed |
| chl-20 | Ph | Commons category, Wooden houses in Chile | Where timber houses are photographed |
| chl-21 | Ph | Shingle house, Puerto Varas; Marisa Garrido; public domain | Southern shingle house |
| chl-22 | Ph | Country house, Marchigüe, 1900; unknown; public domain mark | Central-valley country house |

- **Photographs:** none was viewed. The tool used returns a page's text, so only category lists, descriptions, authors and licences were read. Nothing is copied. **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept.

## Gaps

- **No colour evidence at all:** every colour cell is empty. **Bare brick against render, and the cladding of timber houses,** are not in any statistic; the splits in the table are judgement.
- **Detached against attached houses** come from a survey table for people aged 60 and over, who live in flats less than others. The full tables of Casen and of the census were not reached.
- **The census wall table** beyond the one masonry figure was not found; the parliament library's statistics page shows the categories without values. **The masonry row label** in chl-6 is cut; it is read as masonry because the other rows cover concrete, frames and adobe.
- **Roof forms, pitches, eaves, windows, shutters:** no source. **Shops, offices, industrial and farm buildings:** no counts and no descriptions beyond the tallest buildings and the adobe estate house.
- **Eras** rest on two census counts and the compiler's arithmetic; no table of dwellings by construction year was found. **Köppen classes** are the compiler's.
- **Requests that failed** (not cited): an article on the Estación Central towers (403); a paper on state housing types of 1966–1972 (no answer); a study of rural buildings in Araucanía (over the size limit); a regional permit summary (404); a Spanish Wikipedia page on Chiloé's architecture (404, the title was a guess). The exposure model's journal version is behind a paywall and was not opened.
