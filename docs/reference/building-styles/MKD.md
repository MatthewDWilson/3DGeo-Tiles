# North Macedonia (MKD): ordinary building styles

North Macedonia is a country of family houses. The 2021 census counted 839,174 dwellings in 533,659 buildings, 1.6 dwellings a building, and seven in ten people live in a detached house, the highest share in Europe. Most houses are self-built: nearly 300,000 structures put up without permits had been legalised by 2023, most of them individual houses. Engineers describe plain masonry to the 1964 seismic code and masonry tied with concrete posts and beams after it, with concrete frames and walls for the apartment estates built in Skopje and the larger towns after the 1963 earthquake. More than a third of dwellings are vacant, half of them in the south-west. That is nearly all that is known in numbers: the census tables found give no split by type of building, floors, period or material, so this page is thinner than most, and no roof, wall or colour share is given.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `mkd-country`.

Data: [`tables/MKD-regions.csv`](tables/MKD-regions.csv), [`tables/MKD-classes.csv`](tables/MKD-classes.csv), [`tables/MKD-sources.csv`](tables/MKD-sources.csv). Source ids such as `mkd-4` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

North Macedonia is surveyed as one region. A later split would start from these differences:

- **Skopje:** 29% of dwellings (mkd-5). Rebuilt after 1963 at low density, with tower blocks in Karpoš (1970s), the Aerodrom estate (from 1977) and a centre bordered by long concrete buildings; individual houses and industry in the suburbs; building without permits in the northern quarters (mkd-13, mkd-21).
- **Polog and the south-west (Tetovo, Gostivar, Struga, Ohrid, Kičevo):** 39 to 51% of dwellings vacant (mkd-5); sprawl of houses built without permits at Tetovo (mkd-24); large houses built from money earned abroad are described for the wider region (mkd-18).
- **The mountain west (Galičnik, Reka):** stone houses under stone-slab roofs, and stone tower houses (mkd-14, mkd-23).
- **The east and the lowlands:** old single-storey timber-framed houses with earth infill (mkd-14).

## National statistics

Census of 2021, as reported from the State Statistical Office's data sets (mkd-4, mkd-5, mkd-6):

| Measure | Value |
|---|---:|
| Dwellings | 839,174 |
| Occupied | 531,987 (63.4%) |
| Vacant | 307,187 (36.6%) |
| Buildings | 533,659 |
| Dwellings per building | 1.57 |
| Buildings with an energy-efficient facade | 182,274 (34.2%) |
| Mean floor area, occupied and vacant dwellings | 103 m² and 90 m² |

Dwellings by region (mkd-5):

| Region | Dwellings | Vacant |
|---|---:|---:|
| Skopje | 243,252 | 29.0% |
| Pelagonia | 107,602 | 38.7% |
| Southwest | 101,078 | 50.8% |
| Polog | 100,647 | 38.9% |
| East | 84,324 | 39.0% |
| Southeast | 74,588 | 36.5% |
| Northeast | 68,580 | 39.5% |
| Vardar | 59,103 | 29.5% |

- **What the census publishes:** five tables on dwellings and buildings (occupancy and floor area, installations, rooms, and buildings with an efficient facade or a lift). None is by type of building, floors, period or material (mkd-2). The first release and the brochure carry households only (mkd-1, mkd-3).
- **Legalisation:** 296,810 structures built without permits were legalised by March 2023; individual houses were most of them, blocks with added floors few (mkd-7).

An expert estimate, not a count: the share of people living in each kind of structure, from the national earthquake institute in 2009 (mkd-11). The urban column sums to 102 and the rural one to 78 in the source.

| Structure | Urban | Rural |
|---|---:|---:|
| Rubble stone | 1% | 5% |
| Mud walls | 1% | 5% |
| Plain brick masonry in mud mortar | 5% | 15% |
| Plain brick masonry in cement mortar, concrete floors | 5% | 15% |
| Masonry confined by concrete posts and beams | 20% | 30% |
| Concrete frames, with or without seismic design | 40% | 10% |
| Concrete frames with shear walls, and shear walls | 30% | 3% |

## Classes

### `detached_house`

- **Share:** not published. There are 1.57 dwellings a building, and 71.2% of people live in a detached house (mkd-10, from Eurostat's income and living conditions survey; the year is not given), so houses are by far the commonest building.
- **Structure:** plain masonry to 1964; masonry strengthened with vertical and horizontal concrete ties very often after the 1963 earthquake, for new houses and low public buildings; a rough 34.7% of the stock dates from before 1971 and is not earthquake resistant (mkd-12).
- **Older houses:** in Gostivar many buildings predate the 1964 code, and the old masonry is mainly of sun-dried brick (mkd-17).
- **Facades:** a third of buildings have an energy-efficient facade (mkd-4), which implies a finished, rendered front; nothing says how many of the rest are rendered.
- **Not found:** storeys, roof form and covering, wall finish, colours, windows. No photograph was viewed. The cells are empty.

### `terrace_row`

- No evidence. Bitola's main street is described as 19th-century neoclassical (mkd-25), without detail.

### `apartment`

- **Material:** concrete, used for mid- and high-rise housing from 1965 and widely after 1970 (mkd-12); 70% of urban people are put in concrete buildings (mkd-11).
- **Aerodrom, Skopje (from 1977):** large-panel, tunnel-form and frame systems; floor height 2.80 m; fronts of concrete walls plastered over insulation, aerated-concrete block painted in colours, hollow clay block, and facing brick (mkd-13).
- **Other estates:** tower blocks in Karpoš in the 1970s; apartment buildings donated by the Soviet Union and prefabricated houses from Sweden and Finland after 1963, some still standing (mkd-20, mkd-21). Concrete blocks of the Yugoslav decades ring the centre of Tetovo (mkd-24).
- **Central Skopje:** classical fronts were put on existing buildings in 2010 to 2014 (mkd-22).
- **Not found:** number of blocks, storeys, share by period, colours.

### `shop_commercial`, `office`, `industrial`

- No evidence beyond the old bazaars of Skopje and Bitola, landmark public buildings and the plan that put industry in Skopje's suburbs (mkd-19, mkd-21, mkd-25). The rows are empty.

### `rural_farm`

- **Old village houses** (mkd-14, mkd-15): a single-storey timber-framed house with earth infill, in the lowlands and the east; a stone tower house of three or four storeys with a small footprint, in the western mountains; a house of two or three storeys with an open upper gallery, stone on the ground floor and timber frame above, which became the main type in Polog villages after 1850. At Galičnik the walls are of stone tied with timber beams and the roofs of stone slabs (mkd-23).
- Nothing was read on barns, sheds or modern farm buildings.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/MKD-sources.csv`](tables/MKD-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mkd-1 to mkd-3 | S | State Statistical Office: first census release, MAKStat list of dwelling tables, brochure | Households; what is published |
| mkd-4 to mkd-6 | S | News reports of the census data sets (Meta.mk, CivilMedia, MIA) | Dwellings, buildings, vacancy, facades |
| mkd-7 | S | MIA, legalised constructions (cadastre agency) | Building without permits |
| mkd-8, mkd-9 | S | Eurostat permit metadata; MAKStat construction tables (list) | What exists; no figures |
| mkd-10 | L | Landgeist map of Eurostat data | People in detached houses |
| mkd-11 | L | WHE-PAGER inventory form, Garevski 2009 | People by structure (estimate) |
| mkd-12 | L | Apostolska and others 2020 | Structural groups by period |
| mkd-13 | L | Dimkov and others 2022 | Aerodrom estate systems and fronts |
| mkd-14 to mkd-16 | L | Namičev and co-authors 2018, 2015, 2023 | Old house types |
| mkd-17 | L | Ibraimi and others 2025 | Gostivar's building stock |
| mkd-18 | L | Haluzík 2022 (abstract) | Remittance houses |
| mkd-19 to mkd-28 | L | Wikipedia: Architecture of North Macedonia, 1963 Skopje earthquake, Skopje, Skopje 2014, Galičnik, Tetovo, Bitola, Kruševo, Ohrid, 2021 census | Towns, estates, old houses |
| mkd-29 to mkd-32 | Ph | Commons categories: houses, timber-framed houses, apartment buildings, buildings in Skopje | Lists only |
| mkd-33, mkd-34 | Ph | House in Vratnica; Resen house; Rašo (Raso mk); CC BY-SA 3.0 or GFDL | Pages only |

- **Photographs:** the fetch tool returns a page's text, not the image, so no photograph was looked at. Nothing was copied or saved.
- **Press reports** (mkd-4 to mkd-7) are counted as statistics because they repeat official figures; the official tables themselves could not be drawn.

## Gaps

- **No stock statistics by type, floors, period or material.** The census tables found do not hold them, and the database returns figures only to a query the fetch tool cannot send; its table of buildings with a lift would give a count of tall blocks. Köppen classes are the compiler's. `stock_share`, `storeys` and `eras` are empty in every row.
- **Houses:** nothing on roof form, tile against other coverings, render against bare block, or colour. The commonest building in the country is the least described.
- **Apartment buildings:** one estate is described; no national count, heights or periods.
- **Fetches that failed** (not cited): a news site carrying the vacancy report (402); the JRC data report on enlargement countries (service unavailable); a 2014 survey catalogue page and a housing fact sheet (404); a Build Up Skills status report (404); a property-market page and a data vendor's page (403); a paper on single-family houses (expired certificate); a Swiss study of migrants' house building at Tetovo (moved); Eurostat's data service (400). A housing study opened as a PDF held no stock figures and is not cited.
