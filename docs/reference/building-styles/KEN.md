# Kenya (KEN): ordinary building styles

Kenya is roofed in iron sheets: 80.3% of households in the 2019 census, with concrete slabs second at 8.2% (ken-2). Walls divide the country. Mud or cow dung is the wall of 27.5% of households, stone with lime or cement of 16.5%, concrete or concrete block of 16.3% and fired brick of 10.2% (ken-1); about 41% of rural houses are mud (ken-3). Mud leads in the west, Nyanza, much of the Rift Valley and behind the coast; sawn timber in Meru, Nyeri and Nyandarua; brick in Makueni, Kitui and Machakos; stone in Kiambu, Mombasa and Nakuru; concrete in Nairobi (ken-1). The ordinary dwelling is a single-storey house that the family built: 93.9% of owned dwellings were built by their owners (ken-2). In the towns most people rent a room, in a row of rooms or in a walk-up tenement of five to ten floors that covers its whole plot (ken-16, ken-17). Shares of roof forms and every colour are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The census volume itself could not be opened; its figures are read from a statistics site and two newspapers that report its tables, and from the statistics bureau's own survey archive.

Data: [`tables/KEN-regions.csv`](tables/KEN-regions.csv), [`tables/KEN-classes.csv`](tables/KEN-classes.csv), [`tables/KEN-sources.csv`](tables/KEN-sources.csv). Source ids such as `ken-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `ken-country`: Kenya | whole country | The survey is at country level in this pass: iron-sheet roofs nearly everywhere, over walls that change by county. | none | medium |

The parts of the country that differ most, by each county's leading wall material in 2019 (ken-1):

- **West, Nyanza, Rift Valley, coast hinterland:** mud or cow dung, for example West Pokot 74.8%, Kakamega 71.7%, Vihiga 70.4%, Narok 60.7%, Kisii 60.3%, Kwale 46.3%.
- **Central highlands:** timber in Meru 57.8%, Nyeri 51.6%, Tharaka-Nithi, Laikipia, Nyandarua and Kirinyaga; stone in Kiambu 40.3% and Murang'a 30.2%.
- **South-east:** fired brick in Makueni 55.7%, Kitui 46.4% and Machakos 31.5%.
- **Nairobi and the large towns:** concrete in Nairobi 40.3%; stone in Mombasa 38.1% and Nakuru 32.5%; iron sheets in Kajiado 32.4%.
- **North-east:** grass or reeds in Wajir 41.4%, Mandera 33.6% and Garissa 29.2%.
- **The coast's old towns:** coral stone, whitewash, carved doors and stone benches (ken-20, ken-21).

## National statistics

Households by material of the main dwelling. The census columns are the published shares as reported (ken-1, ken-2); the survey columns are unweighted counts of sampled households from the statistics bureau's archive (ken-6, ken-7, ken-10, ken-11).

| Walls | Census 2019 | Budget survey 2015–16 | Renters 2012/13 |
|---|---:|---:|---:|
| Mud or cow dung (with wood or bamboo) | 27.5% | 36.6% | 17.2% |
| Stone with lime or cement | 16.5% | 13.8% | 40.8% |
| Concrete, cement, cement block | 16.3% | 13.4% | 22.6% (with brick) |
| Bricks | 10.2% | 8.6% | |
| Wood planks, timber | not found | 9.7% | 9.2% |
| Iron sheets | not found | 4.7% | 9.2% |
| Grass, reeds, cane, palm | not found | 6.6% | 0.1% |

| Roofs | Census 2019 | Budget survey 2015–16 | Renters 2012/13 |
|---|---:|---:|---:|
| Iron sheets | 80.3% | 80.1% | 85.9% |
| Concrete | 8.2% | 2.7% | 7.5% |
| Grass, thatch, makuti | not found | 13.6% | 1.6% |
| Tiles | not found | 0.3% | 2.1% |
| Asbestos sheet | not found | 0.8% | 2.1% |

Type of dwelling, same samples (ken-5, ken-9):

| Type | Budget survey 2015–16 | Renters 2012/13 |
|---|---:|---:|
| Bungalow (a house) | 60.7% | 42.8% |
| Manyatta or traditional house | 14.0% | 1.9% |
| Landhi (a row of rooms) | 10.9% | |
| Swahili house (rooms off a corridor) | 8.2% | 28.2% |
| Flat | 3.9% | 15.1% |
| Shanty | 1.0% | 9.5% |
| Maisonette | 0.7% | 1.6% |

- **The descriptions in brackets are the compiler's:** no source opened defines these types.
- **Floors** show the pace of change: natural floors fell from 68.5% of households in 1993 to 33.9% in 2022 (ken-12); cement floors were 43.7% in the census (ken-2).
- **Tenure:** 61.3% of households own their dwelling, and of those 93.9% built it themselves (ken-2). Permanent dwellings are 94% concrete, stone or brick (ken-15).

## `detached_house`

- **Form:** one storey; "bungalow" is three households in five (ken-5). Two-storey maisonettes are under 1%.
- **Walls:** the tables above. Machine-cut stone gives an even wall that needs little mortar or plaster; hand-cut stone is for foundations and load-bearing walls (ken-24). New houses are faced with stone in place of paint: grey, brown and black Mazeras, white coral, purple-grey blue stone (ken-25).
- **Roofs:** iron sheets on four in five. Thatch was 13.6% in the 2015–16 sample and is falling. Tiles are rare.
- **Not found:** hipped against two-slope roofs, the share of coloured against plain sheets, sizes and windows.

## `terrace_row`

- **Rows of rooms:** the landhi and the Swahili house together house about a fifth of the 2015–16 sample and over a quarter of renters (ken-5, ken-9). Rented dwellings are stone for 40.8%, brick or block for 22.6%, mud for 17.2%, wood and iron sheet for 9.2% each (ken-10).
- **Nairobi's shacks:** iron-sheet roofs, iron-sheet or mud walls, one storey, rooms of about 9 square metres; 34% of the city's households rent such a room (ken-16).
- **Old public housing:** rows of stone houses near the centre, with added rooms that look like shacks (ken-16, ken-28).
- **Coast:** coral-stone houses with carved doors, benches and balconies in Lamu and Mombasa (ken-20).

## `apartment`

- **Tenements:** quarry stone walls with steel and concrete; 5 to 10 walk-up storeys; the block covers the whole plot; rooms of about 9 square metres with shared taps and toilets on each floor (ken-16). About eight floors is usual, sometimes ten, with shops on the ground floor (ken-17); seven by 2007 (ken-19); built back to back, without lifts (ken-18). They stand in Pipeline, Huruma, Mathare, Kayole, Githurai, Zimmerman and Kawangware, and house 36% of Nairobi's households (ken-16, ken-17, ken-18).
- **Other flats:** blocks built to rehouse Kibera's residents (ken-22). Middle-income blocks and towers were not found in any source.

## `shop_commercial`, `office`, `industrial`

- **Shops:** only the shops under tenements (ken-17). Nothing on market-centre shop rows or kiosks.
- **Offices:** Upper Hill in Nairobi took offices from the centre from the 1990s: towers of 200 m and 163 m and a 22-storey block (ken-23). Nothing on the ordinary mid-rise office.
- **Industrial:** nothing was found. The exposure model has 17.4 million buildings for the country (ken-13); its tables by use were not opened.

## `rural_farm`

- **The smallholding house** is the rural house of the tables: mud in two rural houses in five (ken-3), timber in the central highlands, brick in the south-east (ken-1), nearly always under iron sheets.
- **Traditional houses:** manyatta or traditional houses were 14.0% of the 2015–16 sample and thatch 13.6% of roofs (ken-5, ken-7). Pastoral houses are plastered with cattle dung and stand inside a fenced enclosure (ken-26).
- **Not found:** cow sheds, stores, and the buildings of tea, coffee and flower estates.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Titles, URLs and licences are in [`tables/KEN-sources.csv`](tables/KEN-sources.csv).

| Ids | Kind | Source | Used for |
|---|---|---|---|
| ken-1 to ken-4 | S | Stats Kenya; Kenyans.co.ke; The Star; The Standard, reporting the 2019 census | Wall, roof and floor materials; counties |
| ken-5 to ken-7 | S | Statistics bureau archive, budget survey 2015–16 | Dwelling type, walls, roofs (unweighted) |
| ken-8 to ken-11 | S | Statistics bureau archive, housing survey 2012/13, renters | Dwelling type, walls, roofs (unweighted) |
| ken-12 | S | DHS Program data API | Floors 1993–2022 |
| ken-13, ken-14 | D | GEM exposure model; census microdata description | Building count; definitions |
| ken-15 | L | FSD Kenya, housing conditions | Permanent and semi-permanent materials |
| ken-16 to ken-19 | L | IIED briefing and blog; SDI; Huchzermeyer 2007 (abstract) | Nairobi shacks and tenements |
| ken-20 to ken-23, ken-26 | L | Wikipedia: Swahili architecture, Lamu, Kibera, Upper Hill, Maasai | Coast, settlements, offices, pastoral houses |
| ken-24, ken-25 | L | Construction Kenya; Business Daily | Building stone and stone facing |
| ken-27 to ken-30 | Ph | Wikimedia Commons: one category, three file pages | Reference only; images not viewed |

- **Photographs:** the fetch tool returns a file page's text, not the picture. Authors and licences are recorded, but no colour or form was read from an image. None is copied.

## Gaps

- **The census volume was not opened.** National shares of timber, iron-sheet and grass walls, and of thatch and tile roofs, in 2019 are missing; the survey samples that fill the gap are older and unweighted. No urban and rural split of the 2019 tables was read.
- **Types are not defined** in any source opened (bungalow, landhi, Swahili house, shanty).
- **Roof forms, coloured against plain iron sheets, every colour and window:** no statistics; judgement.
- **Shops, offices, warehouses, farm buildings, middle-income flats and towers:** almost no evidence.
- **Eras:** no construction-period statistics were found; the `eras` cells are empty.
- **Requests that failed (not cited):** the statistics bureau's main site (certificate error) and the census portal (404); the open-data copy of the census tables (403); the copy of census volume IV on a United Nations site (over the size limit); the Demographic and Health Survey report (403); the parliament library's copy of the housing survey (unreachable); a university housing background paper (403); a paper on Nairobi's settlements (access denied); a university note on tenements (certificate error); the exposure model's page on construction practices (404). Three newspaper articles on the census were behind a paywall and gave only their first lines.
