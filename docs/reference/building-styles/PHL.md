# Philippines (PHL): ordinary building styles

The Philippines is a country of small single houses under galvanized iron roofs. In the 2020 census 87.6% of occupied housing units were single houses, 79.4% were in one-storey buildings, and 85.9% had a roof of galvanized iron or aluminium. Outer walls were concrete, brick or stone in 60.4% of units (in practice plastered concrete hollow block), wood in 14.5%, half concrete and half wood in 11.5%, and bamboo, sawali, cogon or nipa in 11.1%. Two thirds of units have less than 50 m² of floor area, and more than half were built after 2000. Attached houses and apartments are about one unit in eight, most of them in and around Metro Manila, which also has nearly all the towers. Roof forms and all colours below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. This page is at country level only: one region, `phl-country`. The census figures were read at second hand, in a news report of the statistics office's release (phl-1), because the office's own pages refused the fetch. See the [method](README.md).

Data: [`tables/PHL-regions.csv`](tables/PHL-regions.csv), [`tables/PHL-classes.csv`](tables/PHL-classes.csv), [`tables/PHL-sources.csv`](tables/PHL-sources.csv). Source ids such as `phl-1` refer to the last file and to the [sources](#sources) table.

## Which parts of the country differ most

The country is not split into regions in this pass, and no regional table of materials could be read. A later split would follow these lines:

- **Metro Manila and its suburbs:** 12.9% of occupied units are in the capital region, 15.2% in Calabarzon and 11.5% in Central Luzon (phl-1). Townhouses, apartments, developers' estates (phl-27), condominium towers (phl-19) and large informal settlements: 30.5% of the capital's people lived in slums in 1993 (phl-10).
- **Rural Visayas and Mindanao:** more wood and bamboo houses on posts (phl-5, phl-7).
- **Cordillera and Batanes:** stilt houses of the Ifugao (phl-13); Ivatan houses with limestone walls about a metre thick and thick cogon roofs (phl-11).
- **Muslim Mindanao and Sulu:** houses over the sea (phl-16); the timber torogan survives in a few examples, and concrete houses are now usual (phl-12).
- **Old town centres:** houses with a masonry ground floor and a timber upper floor in Ilocos, Batangas, Cebu, Bohol, Negros and Iloilo (phl-9).

## National statistics

Occupied housing units, census of 1 May 2020: 25.18 million (phl-1).

| Type of building | Share | Outer wall | Share | Roof | Share |
|---|---:|---|---:|---|---:|
| Single house | 87.6% | Concrete, brick or stone | 60.4% | Galvanized iron or aluminium | 85.9% |
| Apartment, accessoria or row house | 6.5% | Wood | 14.5% | Cogon, nipa or anahaw | 4.7% |
| Duplex | 3.0% | Half concrete, half wood | 11.5% | Concrete or clay tile | 4.5% |
| Other multi-unit residential | 2.1% | Bamboo, sawali, cogon, nipa | 11.1% | Other | 4.9% |
| Condominium or condotel | 0.7% | Other | 2.5% | | |

| Storeys | Share | Year built | Share | Floor area | Share |
|---|---:|---|---:|---|---:|
| One | 79.4% | 1980 or earlier | 10.8% | Under 20 m² | 27.2% |
| Two | 16.9% | 1981-1990 | 9.1% | 20-29 m² | 18.6% |
| Three | 2.0% | 1991-2000 | 15.5% | 30-49 m² | 19.5% |
| More than three | 1.5% | 2001-2010 | 20.6% | 50-89 m² | 20.4% |
| | | 2011-2020 | 34.6% | 90 m² or more | 13.7% |

- **Denominator:** housing units, not buildings. A row of six houses is six units; a tower is hundreds.
- **State of repair:** 1.4% of units were unfinished and 1.3% under construction; 11.9% had no floor finish (phl-1).
- **Metro Manila, 2000 (phl-2):** 1,325,896 residential buildings; 981 buildings of 10 to 30 storeys and 119 of more than 30.

## `detached_house`

- **Concrete house:** the "concrete, brick or stone" class of the census. Hollow blocks came into use in the American period (phl-8), and plain concrete buildings replaced older houses after the war (phl-8). A two-storey example: phl-25.
- **Half concrete, half wood (11.5%):** a masonry lower part under timber. Its ancestor is the town house with a stone or brick ground floor and a timber upper floor with sliding windows, under a steep roof of tile and later galvanized iron (phl-9).
- **Wood (14.5%) and bamboo (11.1%):** timber-framed houses clad in boards, bamboo or woven palm, floors raised on posts, gable or hipped roofs with an open band under the eaves (phl-5). The bamboo house on posts has walls of woven split bamboo (sawali) or thatch panels and a steep thatch roof with long eaves (phl-7); thatch is now under 5% of roofs (phl-1).
- **Size and height:** four in five units have one storey; 46% have under 30 m² (phl-1).
- **In the table:** materials, storeys and eras are the census figures for all units. Roof forms and colours are judgement.

## `terrace_row`

- **Share:** 6.5% of units are in an apartment, accessoria or row house and 3.0% in a duplex (phl-1). The first class mixes row houses with low blocks of flats.
- **Estates:** developers' gated estates of rows and small houses round Metro Manila (phl-24, phl-27).
- **Informal settlements:** houses built wall to wall on vacant land, along waterways and under bridges (phl-6, phl-10, phl-26). No source read describes their materials.
- **In the table:** materials are judgement leaning on the national figures; colours and windows are left empty.

## `apartment`

- **Share:** other multi-unit residential buildings 2.1% of units, condominiums 0.7% (phl-1).
- **Height:** only 1.5% of units are in buildings of more than three storeys (phl-1), so most blocks are low.
- **Towers:** about 90 structures of 150 m or more, mostly 37 to 60 floors, a third to a half residential, nearly all in Metro Manila (phl-19).
- Walk-up public housing and boarding houses: no source found.

## `shop_commercial`

- **Sari-sari stores:** about 800,000, 93% in residential communities, run from the front of the keeper's house behind a screen or bars (phl-14). They are part of a house, not a building type.
- **Shophouses:** post-war and 1970s examples with covered footways in Manila and Baliwag (phl-15).
- **Malls:** one chain has 91, opened from 1985 (phl-20).
- Materials and shares: no source found. The row is judgement.

## `office`

- **Makati:** first high-rises in the early 1960s, first skyscrapers in the 1990s (phl-17). **Bonifacio Global City:** 240 ha of office and condominium towers planned from 1995, the tallest of 65 storeys (phl-18). **IT parks and centres:** 262 of the 345 economic zones of 2016 (phl-21); Makati has over 35 zones and Quezon City 18 (phl-22).
- Materials and mid-rise offices: judgement.

## `industrial`

- 74 manufacturing and 22 agro-industrial economic zones in 2016; about 396 zones of all kinds in 2019 (phl-21, phl-22). No source read describes the buildings. The row is judgement.

## `rural_farm`

- Farm families live in the single houses described above, with more wood and bamboo: the three rural communities studied in phl-5 had timber-framed houses with bamboo, palm or board cladding on posts dug into the ground, some on a concrete slab. Rice mills, piggeries, poultry sheds and stores: no source found.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/PHL-sources.csv`](tables/PHL-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| phl-1 | S | Real Estate News PH, 2023, reporting the 2020 census release | All national housing figures |
| phl-2 | L | JICA, Metro Manila earthquake study, 2004 | Building counts of 2000 |
| phl-3, phl-4 | D | NDHS 2022 roof and wall variables | Categories only |
| phl-5 | L | Stephenson, Finlayson and Miranda Morel, 2018 | Rural timber and bamboo houses |
| phl-6 | L | Habitat III national report, 2016 | Informal settlements |
| phl-7 to phl-9 | L | Wikipedia: Bahay kubo; Architecture of the Philippines; Bahay na bato | House traditions |
| phl-10 | L | Wikipedia: Squatting in the Philippines | Scale of informal settlement |
| phl-11 to phl-13 | L | Wikipedia: Ivatan people; Torogan; Ifugao | Regional traditions |
| phl-14 to phl-16 | L | Wikipedia: Sari-sari store; Shophouse; Stilt house | Shops; houses over water |
| phl-17 to phl-19 | L | Wikipedia: Makati CBD; Bonifacio Global City; tallest buildings | Offices and towers |
| phl-20 to phl-22 | L | Wikipedia: SM Supermalls; economic zones; PEZA | Malls, zones |
| phl-23, phl-24 | Ph | Commons categories: Houses; Housing developments | Where photographs were found |
| phl-25 | Ph | Two-storey house, Cabanatuan; Captainmorlypogi1959; CC BY-SA 4.0 | Two-storey house |
| phl-26 | Ph | House at Talisay, Cebu; Øyvind Holmstad; CC BY-SA 4.0 | Informal settlement |
| phl-27 | Ph | Camella Homes, Las Piñas, from the air; Ervin Malicdem; CC BY-SA 4.0 | Developer's estate |

- **Photographs:** only the text of each file page could be read, not the image. None is copied. Texts are summarised in the compiler's words.

## Gaps

- **The census was read at second hand** (phl-1). Its figures should be checked against the statistics office's own tables.
- **No regional figures.** The office's regional releases refused the fetch.
- **Hollow block is not named in the census:** "concrete, brick or stone" is one class. That it is mostly plastered hollow block is general knowledge, supported only by the survey categories in phl-4.
- **Bamboo and woven walls** have no word in the survey vocabulary; they are entered as timber.
- **Attached houses and apartments:** shares of units only. No materials, storeys or eras by type.
- **Every colour is judgement.** No photograph could be viewed. Windows, balconies, eaves and storey heights are left empty.
- **Non-residential buildings:** counts of zones, malls and towers only. Köppen classes are the compiler's.
- **Fetches that failed** (not cited):
  - Philippine Statistics Authority: the national housing release and its report (403), a regional release and the OpenStat table (403), the census data dictionary (403). The NDHS 2022 final report at the DHS Program (403); the survey variable pages give categories without counts.
  - The Shelter Cluster's Haiyan assessment in a web archive (browser check); Build Change and Next City articles (404, 403). BusinessWorld (403); the 2008 rules for economic and socialized housing at lawphil.net (404) and an Inquirer note on them (403); a Lund University thesis on social housing in Metro Manila (moved); a World Bank housing summit paper (500).
