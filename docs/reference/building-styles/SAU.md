# Saudi Arabia (SAU): ordinary building styles

Saudi Arabia's ordinary buildings are young and alike in construction: nine in ten dwellings of Saudi households are reinforced concrete (sau-3), nearly all under flat roofs. The 2022 census counted 8.17 million dwellings (sau-1). Half are apartments in buildings. The rest are villas, the older and plainer houses that the census calls traditional, and floors or apartments inside villas and houses. The villa, a two-floor house set back on all sides inside a plot wall, arrived in Riyadh in the 1950s and became the preferred home; its fronts run from yellow to beige, with stone as a mark of standing (sau-5). Mud, coral and stone houses of the old towns survive as small heritage quarters and ruins. Shares of materials and colours below are the compiler's estimates; no statistic records them.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `sau-country`.

Data: [`tables/SAU-regions.csv`](tables/SAU-regions.csv), [`tables/SAU-classes.csv`](tables/SAU-classes.csv), [`tables/SAU-sources.csv`](tables/SAU-sources.csv). Source ids such as `sau-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Hejaz (Makkah and Madinah regions):** two thirds of dwellings are apartments and under 9% are villas (sau-2). Old Jeddah keeps tall town houses with projecting timber windows (sau-13); about 1,000 traditional buildings were counted there in 1979 (sau-14).
- **Centre and north (Riyadh, Qassim, Hail, Northern Borders):** the villa regions. Villas are 32% of dwellings in Qassim, 27% in Hail and 23% in Riyadh; traditional houses reach 13% in Riyadh (sau-2). Pale Riyadh limestone on fronts (sau-11).
- **South-west (Jazan, Najran, Al-Baha, Asir):** villas let floor by floor. A floor in a villa is 36% of dwellings in Jazan and 19% to 23% in the others (sau-2). The Asir highlands keep stone tower houses (sau-16) and are the one region with painted colour (sau-7).
- **Eastern region:** 51% apartments and 20% villas (sau-2); 243,500 of its 700,000 Saudi households hold their home under "other" tenure and 17,500 from an employer, far more than elsewhere (sau-4).
- **Official characters:** the 2025 map names 19 regional styles for new building, from Najdi to Farasan Islands (sau-7, sau-8). The guidelines themselves were not opened.

## Statistics

Dwellings by type, census 2022 (sau-1), and dwellings of Saudi households, 2024 (sau-4):

| Type | All dwellings 2022 | Share | Saudi households 2024 | Survey class |
|---|---:|---:|---:|---|
| Apartment in a building | 4,136,120 | 50.6% | 45.0% | `apartment` |
| Villa | 1,390,010 | 17.0% | 31.0% | `detached_house` |
| Traditional house | 920,000 | 11.3% | 12.4% | `detached_house` |
| Floor in a villa | 558,500 | 6.8% | 10.8% (all floors) | `detached_house` |
| Apartment in a villa | 520,400 | 6.4% | | `detached_house` |
| Apartment or floor in a house | 283,540 | 3.5% | | `detached_house` |
| Other | 366,110 | 4.5% | 0.8% | – |

- **By region (sau-1):** Riyadh 2.27 million dwellings (28%), Makkah 2.13 million (26%), Eastern 1.35 million, Madinah 0.52 million, Asir 0.48 million; the other eight regions have under 0.32 million each.
- **Buildings, not dwellings:** the census counts dwellings. If a divided villa holds two or three dwellings, about a quarter of villa buildings are divided, and traditional houses are about a third of all house buildings. This is the compiler's arithmetic, not a published figure.
- **Material and age (sau-3):** 90% of Saudi households' dwellings are reinforced concrete; the source opened does not split the rest. The commonest age is 10 to 19 years (35.1%) and the commonest size 150 to 299 m2 (44.7%).
- **No row houses in the statistics:** neither count has a class for attached houses, and neither records roofs, finishes or storeys.

## Building classes

- **`detached_house`**
  - **Villa:** on a square plot with setbacks on all sides, first single-storey, with a second floor added from the late 1960s; rectangular or square windows; the stair moved inside in the 1980s, freeing the street front for arches, columns and curved walls (sau-5). Rules of 2024 allow 75% of the plot on two floors, an upper annex, and floors as separate dwellings (sau-10).
  - **Fronts:** yellow to beige, some dark on the latest villas, with sprayed plaster on the side walls (sau-5). Stone on fronts and gateways since the 1960s (sau-5); limestone is the commonest, and Riyadh stone is white with grey or golden veins (sau-11).
  - **Traditional house:** the census class for older, plainer houses. In the centre the old form is one or two floors of mud brick round a courtyard, with small high openings and a crenellated parapet (sau-6); most in Riyadh are derelict (sau-15). In Asir, stone houses of three floors and more (sau-7, sau-16).
- **`terrace_row`**
  - Duplexes, two houses side by side, are one of the three housing models of Riyadh since 1980 (sau-5). Attached plots need 10 m on the street and 200 m2 (sau-9). Recent state-backed estates are large (sau-20), but their house types were not found.
  - Old towns were built wall to wall (sau-5, sau-13). No count of attached houses exists.
- **`apartment`**
  - Half of all dwellings. The first blocks in Riyadh date from 1959, with windows and balconies to the street; later ones opened on all four sides (sau-5). Developers built them with many openings and no control of their form (sau-5).
  - Height, finish and colour are not in any source opened. Four floors as the commonest is judgement.
- **`shop_commercial`**
  - No evidence beyond the names of commercial streets (sau-15). The row is nearly empty.
- **`office`**
  - Towers: 95 buildings of 100 m or more, most of 20 to 60 floors, 80 of them finished since 2010; Riyadh 53, Jeddah 20, Mecca 15 (sau-12). Of the 34 whose use the list shows, 13 are residential, 11 offices and 8 hotels; the Mecca towers are hotels and flats. The financial district of Riyadh has 95 buildings (sau-19).
  - Public buildings of the 1980s and 1990s in Riyadh are faced in desert-beige stone (sau-15). Mid-rise offices are not described.
- **`industrial`**
  - Almost a third of the country's factories are in Riyadh, whose industrial cities date from the 1970s (sau-15); Jeddah's district is the fourth largest (sau-14). No building is described.
- **`rural_farm`**
  - Date gardens at Al-Ahsa, Qatif and Qassim, pivot fields in the north, poultry in climate-controlled houses, and dairy on a few very large farms at Al Kharj (sau-17, sau-18). No farm building is described.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/SAU-sources.csv`](tables/SAU-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| sau-1 | S | Argaam, from the General Authority for Statistics, Here's all you need to know about housing in Saudi Arabia (2023) | Census 2022: 8.17 million dwellings by type (apartment, villa, traditional house, floor or apartment in a villa or house) and by region |
| sau-2 | L | U. L. Dano, International Journal of Housing Markets and Analysis 18(5), Regional distribution of housing types and characteristics in Saudi Arabia (2025) | Census 2022 housing types by region (the paper's table 3): apartments, villas, floors in villas and traditional houses in each of the 13 regions |
| sau-3 | S | Saudi Gazette, carried by Zawya, Saudi families occupy 4.4mln homes (2025) | Housing of Saudi households 2024: 90% reinforced concrete |
| sau-4 | S | Argaam, from the General Authority for Statistics, Saudi households' homes rise to 4.4M in 2024 (2025) | Housing of Saudi households 2024 by type (apartment 45.0%, villa 31.0%, traditional house 12.4%, floor 10.8%), by region and by tenure |
| sau-5 | L | M. N. A. Taha, Journal of Architecture and Planning (King Saud University) 35(4), An Overview of the Factors Influencing the Formation Transformations of Residential Building Facades in Riyadh (2023) | Riyadh houses in three periods (to 1950, 1950-1980, 1980-2000): mud courtyard houses, the villa with setbacks, stone on fronts, the second floor, duplexes, apartment buildings, facade colours |
| sau-6 | L | Wikipedia, Najdi architecture (2026) | Traditional house of the centre: thick mud-brick walls, mud plaster, one or two floors round a courtyard, small openings, crenellated parapet |
| sau-7 | L | Wikipedia, Architecture of Saudi Arabia (2026) | Traditional building by region (Hejaz, Najd, east coast, Asir) |
| sau-8 | L | Saudipedia, List of Saudi Architecture Characters Map (2025) | Names of the 19 official regional characters, as a guide to where the country differs |
| sau-9 | L | Bayut.sa blog, Setbacks in Saudi building regulations (2026) | Subdivision rules: plots of 200 m2 at least after division |
| sau-10 | L | Arab News, Saudi regulations permitting additional floors in villas come into effect (2024) | Villa rules of July 2024: 75% plot cover on two floors, 70% for upper annexes, floors may be separate dwellings, the front wall may go for parking |
| sau-11 | L | Arab News (N. N. Al-Eqtisadiah), Saudi stone gains ground against Italian marble in construction market (2026) | Limestone as the stone most used on house and public fronts |
| sau-12 | L | Wikipedia, List of tallest buildings in Saudi Arabia (2026) | 95 buildings of 100 m or more by city and decade |
| sau-13 | L | Wikipedia, Al-Balad, Jeddah (2026) | Old Hejazi town houses with projecting timber windows, some over 30 m high |
| sau-14 | L | Wikipedia, Jeddah (2026) | About 1,000 traditional buildings counted in 1979 |
| sau-15 | L | Wikipedia, Riyadh (2026) | Grid suburbs of detached houses since Al-Malaz |
| sau-16 | L | Wikipedia, Rijal Almaa (2026) | Asir stone tower houses: about 60 buildings of stone, clay and wood, up to eight floors, brightly painted timber windows |
| sau-17 | L | Wikipedia, Agriculture in Saudi Arabia (2026) | Kinds and places of farming: dates, pivot-irrigated crops, climate-controlled poultry houses, sheep and goats |
| sau-18 | L | Wikipedia, Almarai (2026) | Four large dairy farms at Al Kharj replaced ten small ones in the 1990s |
| sau-19 | L | Wikipedia, King Abdullah Financial District (2026) | 95 buildings with about 1.6 million m2 of floor space in Riyadh, founded 2007 |
| sau-20 | L | Wikipedia, Roshn (2026) | Seven state-backed housing estates announced 2021-2024 in Riyadh, Jeddah, Mecca, Hofuf and Dhahran, 1.4 to 21 km2 each |
| sau-21 | Ph | Wikimedia Commons, various authors, Category (2026) | Where house photographs are |
| sau-22 | Ph | Wikimedia Commons, various authors, Category (2026) | Where photographs of mud, stone and tower houses are |
| sau-23 | Ph | Wikimedia Commons, various authors, Category (2026) | Where street photographs of Riyadh are |

- **Photographs:** none could be viewed; the fetch tool returns text only. Three Commons categories are cited as places to look.
- **Texts:** all are summarised in the compiler's words. sau-5 was read from the journal's PDF.

## Gaps

- **No official table was opened.** The statistics authority's site refused every request, so the census and survey figures come from press reports (sau-1, sau-3, sau-4) and one paper (sau-2).
- **No statistics on roofs, finishes, colours or storeys,** and none on non-residential buildings. Every such share is judgement.
- **Reinforced concrete at 90%:** what the other 10% is (block, mud, stone) was not in the report opened.
- **"Traditional house"** is a census class; the reading of it as the older popular house is the compiler's.
- **Apartment buildings:** no source gives their height, size or finish, although they hold half of all dwellings.
- **Hex colours** are the compiler's reading of one written description (sau-5) and one of stone (sau-11).
- **Fetches that failed** (not cited): the General Authority for Statistics (request rejected, three pages); Saudi Gazette (402); Gulf Times and Amlak (403); a property site's villa-facade guide (403); the GEM seismic risk profile on PreventionWeb (403); MDPI (robot check); two King Saud University papers on lot sizes (404); a Zenodo PDF on Madinah frames (no text layer).
