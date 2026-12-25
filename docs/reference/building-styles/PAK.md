# Pakistan (PAK): ordinary building styles

Pakistan builds in burnt brick under flat roofs. In the 2019-20 household survey about four households in five lived behind walls of burnt brick or concrete block and about one in seven behind raw brick or mud; only a third had a concrete slab overhead, more had brick tiles on steel girders, and nearly a quarter had a roof of timber or bamboo under earth. Punjab, with half the country's people, is almost wholly brick. Balochistan is mostly mud. Karachi builds concrete frames with block infill, and is the one city where flats are the middle-income home. The northern hills build in stone, block and timber-laced walls under sheet-metal or earth roofs. The statistics record material, not appearance: whether brick is left bare or rendered, and every colour, is the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `pak-country`.

Data: [`tables/PAK-regions.csv`](tables/PAK-regions.csv), [`tables/PAK-classes.csv`](tables/PAK-classes.csv), [`tables/PAK-sources.csv`](tables/PAK-sources.csv). Source ids such as `pak-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Pakistan is surveyed as one region. A later split would start from these differences:

- **Balochistan:** 59% of households have raw-brick or mud walls and 61% a wood or bamboo roof; 9% have a concrete slab (pak-1).
- **Punjab:** 92% burnt-brick walls; half of all roofs are steel girders and T-irons under brick tiles (pak-1). In the 2017-18 cluster survey 87% of households had finished walls, 98% in the major cities and 80% in villages (pak-2).
- **Karachi:** concrete frames with concrete-block infill, apartment blocks of ten to twenty floors (pak-8); 2.73 million housing units in 2017, 35% rented against 11% in the country (pak-3); 94% of houses in the division are pacca (pak-5), and about 60% of residents live in katchi abadis (pak-5).
- **The northern hills** (Gilgit-Baltistan, Chitral, Swat, Hazara, Kashmir): stone, block and timber-laced walls; roofs of earth on timber, flat sheet or pitched sheet (pak-9, pak-10, pak-11).
- **Sindh and Khyber Pakhtunkhwa:** a fifth of households in mud walls; wood or bamboo roofs on 29% and 35% (pak-1).
- **Islamabad:** a planned grid of two-kilometre sectors (pak-20); 97% pacca (pak-4).

## National statistics

Household shares by province, PSLM 2019-20, as tabulated in a World Bank technical paper (pak-1). The paper gives no national row; the last column is the compiler's blend with rough household weights (Punjab .53, Sindh .23, Khyber Pakhtunkhwa .17, Balochistan .06).

| | Punjab | Sindh | Khyber Pakhtunkhwa | Balochistan | Blend |
|---|---:|---:|---:|---:|---:|
| Walls: burnt brick or block | 91.7% | 74.2% | 62.8% | 36.6% | 79% |
| Walls: raw brick or mud | 7.1% | 20.7% | 19.7% | 58.5% | 15% |
| Roof: RCC or RBC slab | 35.6% | 32.9% | 35.1% | 8.5% | 33% |
| Roof: metal sheet, girders and T-iron | 50.0% | 30.6% | 20.8% | 25.1% | 39% |
| Roof: wood or bamboo | 12.6% | 28.7% | 35.3% | 61.3% | 23% |

- **What the roof classes mean:** all three are flat on the plains. The girder roof carries brick tiles; the wood or bamboo roof carries reeds and earth (pak-6). The survey puts sheet metal and girders in one class, so pitched sheet roofs cannot be counted.
- **Punjab, MICS 2017-18** (51,660 households, pak-2): finished roofing 93.2%; finished walls 86.6% (rural 80.2%, urban 97.4%); natural floors 35.3% (rural 52.0%); 40.7% of households sleep in one room.
- **Karachi** (pak-3): housing units 858,035 in 1981, 1,457,096 in 1998 and 2,730,368 in 2017; one-room houses fell from 30.1% to 25.7%; semi-pakka and kacha houses are about 5%.
- **Why `stock_share` is empty:** no count of buildings by class was opened. One loss model counts about 31.3 million residential buildings (pak-13).
- **Not opened:** the census tables of 2017 and 2023 and the survey's own tables, on the Pakistan Bureau of Statistics site. See [Gaps](#gaps).

## `pak-country`: the classes

- **`detached_house`** (medium for the material groups, judgement for the rest)
  - **The brick house:** load-bearing burnt-brick walls 230 mm thick, one to three floors of about 3 m, plots of about 9 by 18 m or 18 by 27 m, a concrete slab roof (pak-7). Brick masonry is put at 62% of the built environment (pak-6).
  - **Finish:** walls are often left as bare brick and mortar in villages and poorer households; others are plastered, painted or tiled (pak-6). The table's split (bare brick .33, render .36) is judgement.
  - **Single-storey village houses** have lighter roofs: timber or bamboo and straw under mud, steel girders, or sheet held down by weights (pak-6).
  - **Mud houses:** 15% of households in the blend above; .17 in the table because houses standing alone are more rural.
  - **Hill houses:** stone is 5% of the built environment, with roofs of sheet on timber trusses, mud on planks, or a slab (pak-9). Timber-laced dhajji houses have one or two floors, mud plaster and roofs that are hipped far more often than gabled, now mostly in sheet metal (pak-10). In 41 northern towns about 38% of buildings were block masonry, 36% stone and 20% confined masonry; about 35% had earth roofs and 11% pitched sheet roofs (pak-11).
  - **Spacing:** houses on plots of about 100 m² touch; larger ones stand 3 to 10 m apart (pak-7).
  - **Openings:** a door and one or two windows of 1.2 to 1.8 m² to a wall, 20 to 30% of its length (pak-7).
- **`terrace_row`** (low)
  - Plots of up to 200 square yards (167 m²) may be built over in full, so small-plot houses share side walls and often carry three or more floors, a family to a floor (pak-8).
  - Brick in the Punjab plains, concrete block in Karachi (pak-8). Orangi's self-built houses have two or three rooms (pak-18).
  - Shares and colours are judgement. Ceramic-tile fronts are named as a finish (pak-8) but have no word in the vocabulary.
- **`apartment`** (low)
  - Concrete frames with brick or block infill: three to five floors in the smaller cities, ten to twenty in Karachi; legal limits of two or three upper floors on small plots are often exceeded (pak-8).
  - Finishes: plaster with whitewash or paint, ceramic tile, stone veneer, metal cladding; upper floors added later are often left unplastered (pak-8).
  - Flat slab roofs carrying water tanks, usually closed to residents (pak-8).
  - No count of flats was found.
- **`shop_commercial`** (low): no source describes ordinary shops. Values are judgement and colours are empty.
- **`office`** (low): high-rises on I. I. Chundrigar Road and in Clifton and DHA, Karachi (pak-19); international-style towers are spreading (pak-17). Nothing on materials.
- **`industrial`**: no evidence. The row is empty.
- **`rural_farm`** (low): the row describes rural dwellings from pak-1, pak-2, pak-6 and pak-11. Nothing was found on stores, cattle sheds or poultry sheds.

## Sources

Kinds: S statistics, L literature, D dataset, Ph photograph or category page (reference only).

| Id | Kind | Source | Used for |
|---|---|---|---|
| pak-1 | S | World Bank, Pakistan Poverty Map 2019-20 technical paper, annex tables | Roof and wall shares of households by province (PSLM 2019-20, HIES 2018-19) |
| pak-2 | S | Bureau of Statistics Punjab and UNICEF, MICS Punjab 2017-18 | Finished, rudimentary and natural walls, roofs, floors; rooms |
| pak-3 | S | Hasan, Hashim and Alvi, Karachi: What the Census Tells Us | Karachi census tables of 1981, 1998, 2017 restated |
| pak-4, pak-5 | L | EU Agency for Asylum, Pakistan: Country Focus (Islamabad, Karachi) | 2023 census pacca shares quoted; katchi abadis |
| pak-6 to pak-10 | L | World Housing Encyclopedia reports 173, 112, 167, 176, 146 | Brick, concrete-frame, stone and timber-laced construction |
| pak-11 | L | Rafi and others, building inventory for northern Pakistan | Fourteen building types with counts in 41 towns |
| pak-12, pak-13 | L | A 2012 conference paper; Mehmood and others 2025 (abstract) | Census material classes; number of residential buildings |
| pak-14, pak-15 | L | UN-Habitat country report 2023; Dawn 2026 | Backlog, katchi abadis, renting |
| pak-16 to pak-20 | L | Wikipedia: Housing in Pakistan, Architecture of Pakistan, Orangi, Karachi, Islamabad | Background |
| pak-21, pak-22 | D | World Bank Microdata Library, DHS 2017-18 variables | Survey categories only; no shares on the page |
| pak-23 to pak-31 | Ph | Wikimedia Commons: five category pages, four photograph pages | Reference; pages read, images not viewed |

## Gaps

- **The census and the national survey tables were not opened.** Seven pages of the Pakistan Bureau of Statistics (2017 and 2023 census housing tables, PSLM 2019-20 tables) returned "not found" to the fetch tool. The provincial figures come through pak-1; the national blend is the compiler's.
- **No statistics on appearance:** bare brick against render, colour, roof form, windows. Pitched sheet roofs share a survey class with girder roofs.
- **Dwelling type, storeys and building age:** nothing opened. `eras` is empty in every row.
- **Flats:** no count, in Karachi or nationally.
- **Non-residential buildings:** no count and no description of shops, offices, factories or farm buildings.
- **Photographs:** pages could be read only as text; no colour or form was checked.
- **Other sources that failed:** the DHS 2017-18 final report (403); the OpenQuake exposure notes for South Asia (404); a UN-Habitat report on Pakistani cities (no answer); a Springer paper on material stocks in Pakistani houses (503); the World Housing Encyclopedia's own site (404), read on its mirror instead.
- **Köppen classes** are the compiler's, not from a source.
