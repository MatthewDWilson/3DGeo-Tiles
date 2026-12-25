# Ecuador (ECU): ordinary building styles

Ecuador's ordinary house is a concrete frame filled with concrete block, one to three storeys, bare or rendered and painted. What covers it is more often a sheet than a slab: a household survey of December 2021 found zinc on 50% of dwellings, concrete on 29%, fibre cement on 14% and clay tile on about 5%. Walls of concrete, brick or block are 87%; timber, bare cane and adobe share the rest. The 2022 census counted 64.1% of occupied dwellings as houses and 21.1% as flats, up from 11.9% in 2010. In Quito most buildings are concrete frames with flat slabs and block infill, built without oversight. On the coast and in the Amazon lowlands light houses of timber and flattened bamboo stand on posts. Shares of wall finish, roof form, colour and windows below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ECU-regions.csv`](tables/ECU-regions.csv), [`tables/ECU-classes.csv`](tables/ECU-classes.csv), [`tables/ECU-sources.csv`](tables/ECU-sources.csv). Source ids such as `ecu-3` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `ecu-country`, the whole country. 62% of dwellings are urban (ecu-7). A later split into coast, highlands and Amazon lowlands is the obvious next step. The parts that differ most from the national row:

- **The coast with Guayaquil.** Block walls (71% of buildings permitted in 2025, brick 8%) under zinc (40%), fibre cement (27%) or concrete (25%) (ecu-3). Timber frames walled in planks or flattened bamboo, one or two storeys under sheet, are common in Manabí (ecu-13); prefabricated bamboo-panel houses have been made in Guayaquil since 1971 (ecu-16). Guayas has over a million houses (ecu-7).
- **The highlands with Quito.** Concrete frames with flat slabs and block infill are 60 to 80% of Quito's buildings (ecu-9, ecu-10). Brick is as common as block among highland permits (32% against 25%, with 43% unspecified), and concrete roofs reach 36% (ecu-3). Earth walls survive in the countryside: 7.76% of rural dwellings in the central highlands (ecu-11), 36% of buildings in one southern village, under clay tile (ecu-12).
- **The Amazon lowlands.** Block 66% and brick 32% of permitted walls, zinc 52% of roofs (ecu-3); stilt houses are what is photographed (ecu-20).
- **Galápagos.** Block is 95% of permitted walls (ecu-3).

## National statistics

Occupied private dwellings by type (ecu-1, ecu-2):

| Type | 2001 | 2010 | 2022 |
|---|---:|---:|---:|
| House or villa | 71.9% | 72.3% | 64.1% |
| Flat in a house or a building | 9.9% | 11.9% | 21.1% |
| Rancho (cane or rough timber under zinc or palm) | 3.1% | 5.4% | 5.5% |
| Mediagua (one storey, one roof slope, two rooms at most) | 6.0% | 4.1% | 5.3% |
| Rented room in a shared house | 6.7% | 4.8% | 3.0% |
| Covacha (waste materials) | 1.2% | 0.8% | 0.8% |
| Choza (earth or cane under thatch) | 0.7% | 0.6% | 0.2% |

- **Definitions** are those of the census manual (ecu-5).
- **Urban and rural** (ecu-7): urban houses 55.6% and flats 32.1%; rural houses 71.7%, ranchos 10% and mediaguas 8.8%.
- **Counts** (ecu-1): 2,008,655 occupied dwellings in 1990, 2,848,088 in 2001, 3,748,919 in 2010 and 5,062,218 in 2022. The era shares in the tables come from these and ignore rebuilding.

Materials of all dwellings, household survey (ENEMDU) of December 2021, as reported in the national housing plan (ecu-4):

| Roof | Share | Walls | Share |
|---|---:|---|---:|
| Zinc or aluminium sheet | 50.22% | Concrete, brick or block | 87.44% |
| Concrete slab | 28.54% | Timber | 5.83% |
| Fibre cement | 14.24% | Bare cane | 3.27% |
| Clay tile, palm and other | 7.00% | Adobe | 2.62% |

Buildings permitted in 2025, by region (ecu-3). This is new formal building, not the stock:

| | Coast | Highlands | Amazon | Galápagos |
|---|---:|---:|---:|---:|
| Walls: block | 71.3% | 25.3% | 65.7% | 95.0% |
| Walls: brick | 8.0% | 32.0% | 31.9% | 1.7% |
| Roof: zinc | 39.9% | 41.1% | 52.2% | 36.1% |
| Roof: concrete | 25.4% | 36.0% | 33.9% | 30.3% |
| Roof: fibre cement | 27.0% | 10.8% | 2.2% | 10.1% |

- Of 26,192 new buildings, 85.2% are residential, 10.5% non-residential (68% of those commercial, 16% industrial) and 4.3% mixed (ecu-3).
- Of the new residential buildings, 83.8% are houses (31% of them inside housing estates) and 16.2% blocks; 76% hold one dwelling (ecu-3).
- New dwellings: 28% up to 80 m², 31% of 81–120 m², 40% larger; in Quito 48% are up to 80 m² (ecu-3).

## `detached_house`

- **Structure.** Informal houses of one to three storeys are concrete frames with flat slabs 20 cm thick and unreinforced block infill, spans of 3–6 m and storeys of 2.4–3.0 m (ecu-10); the block is 40 by 20 by 15 cm (ecu-9). At least 60% of Quito's dwellings were built informally (ecu-10).
- **Roof.** Zinc leads in the national survey and in every region's permits (ecu-3, ecu-4); tile is about one roof in twenty.
- **Light houses.** The rancho and the mediagua are a tenth of dwellings between them (ecu-1). On the coast: timber frames with plank or flattened-bamboo walls, sometimes plastered, on one or two storeys (ecu-13).
- **Brick and earth** are highland materials (ecu-3, ecu-11, ecu-12). Finish (bare or rendered) and colour were not found in any source.

## `terrace_row`

- No statistics separate row houses. The Quito studies describe continuous low-rise streets of the frame-and-block house (ecu-9, ecu-10); 95% of residential buildings in Pichincha have three storeys or fewer (ecu-10). Estate houses are 31% of the houses permitted in 2025 (ecu-3). The shares in the table are judgement.

## `apartment`

- Flats rose from 9.9% of dwellings in 2001 to 21.1% in 2022; Pichincha has 584,820 and Guayas 342,978 (ecu-1, ecu-7). The census category includes flats inside houses.
- Blocks are 16.2% of the residential buildings permitted in 2025 (ecu-3). Buildings of four storeys or more are under 5% of Pichincha's residential buildings (ecu-10). Heights, facades and balconies were not found in any source.

## `shop_commercial`

- Commercial buildings are about 7% of the buildings permitted in 2025 and mixed ones 4.3% (ecu-3). No description was found; the row is empty.

## `office`

- The 20 tallest buildings have 19 to 36 floors (median 25); 12 are in Quito and 7 in Guayaquil; six date from the 1980s and twelve from 2010 on; the tallest is 137 m (ecu-15). Guayaquil has half a dozen towers (ecu-18). Mid-rise offices and all materials are undocumented.

## `industrial`

- 440 industrial buildings were permitted in 2025 (ecu-3). No description was found; the row is empty.

## `rural_farm`

- Rural dwellings: houses 71.7%, ranchos 10%, mediaguas 8.8% (ecu-7). A quarter of rural dwellings need replacing (ecu-8).
- **Central highlands:** pressed concrete block in 43% of rural dwellings and earth in 7.76%; the earth buildings are over 50 years old and most of those studied are abandoned (ecu-11). **Southern highlands:** bahareque (timber frame, cane lattice, clay plaster) under clay tile at a slope of 20–25%, about 70 m² (ecu-12).
- **Coast:** timber and bamboo houses as above (ecu-13, ecu-16); stilt houses photographed on plantations and in the Amazon lowlands (ecu-20).
- Barns, packing sheds and greenhouses were not found in any source. The shares in the table are judgement.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/ECU-sources.csv`](tables/ECU-sources.csv). Photographs are reference only and none is copied; texts are summarised in the compiler's words.

| Id | Kind | Source | Used for |
|---|---|---|---|
| ecu-1, ecu-2 | S | INEC, census 2022, national results (2023) and final results (2024) | Dwelling types and counts |
| ecu-3 | S | INEC, building statistics (permits) 2025 | New buildings by use, type, material and region |
| ecu-4 | S | MIDUVI housing plan 2021–2025, ENEMDU December 2021 | Roof and wall materials of all dwellings |
| ecu-5, ecu-6 | L, D | INEC housing-deficit method; census data catalogue | Definitions and categories |
| ecu-7, ecu-8 | L | Primicias, 2023 and 2025 | Urban and rural types; deficit |
| ecu-9, ecu-10 | L | Guamán-Naranjo and others 2024; Guerrero and Suárez 2025 | Quito's frame-and-block buildings |
| ecu-11, ecu-12 | L | Lara and Bustamante 2022; Correa-Jaramillo and others 2026 | Highland earth building |
| ecu-13 | L | Build Change, 2016 earthquake reconnaissance | Coastal building types |
| ecu-14 to ecu-18 | L | Wikipedia: Climate of Ecuador, tallest buildings, Hogar de Cristo, Cuenca, Guayaquil | Climate, towers, bamboo houses |
| ecu-19 to ecu-21 | Ph | Wikimedia Commons: categories Houses and Stilt houses in Ecuador, one file page | What is photographed; no image was viewed |

## Gaps

- **The 2022 census tables of roof and wall material were not reached.** The material shares are a 2021 household survey quoted in a ministry plan (ecu-4), national only, with tile and palm lumped together.
- **Detached against attached houses** are not separated; flats inside houses are counted with apartment buildings.
- **Bare block against render, colours, windows, eaves and roof pitch:** nothing found, and no photograph could be viewed (the fetch tool returns page text only). Those cells are empty.
- **Storeys** rest on one statement for Pichincha (ecu-10); construction year is not known. **Permits** cover formal building only, and 43% of highland walls are unspecified (ecu-3).
- **Cuenca's brick and tile, Guayaquil's arcaded streets and old timber houses:** the pages opened say nothing on them (ecu-17, ecu-18).
- **Shops, offices below tower height, industrial and farm buildings:** almost no evidence. Flower greenhouses and banana packing sheds were not found. **Köppen classes** are the compiler's reading of rainfall figures (ecu-14).
- **Fetches that failed** (not cited): the census bulletin page of INEC (its text did not load); a CRAterre guide to coastal housing on the Shelter Cluster site (403 after a redirect); a University of Valladolid thesis on bamboo houses (access denied to automated readers); a World Bank feature and a World Habitat page on bamboo housing (404); Quito's socio-economic atlas (over the size limit). A UNFPA post-census study was opened and has no housing-material table.
