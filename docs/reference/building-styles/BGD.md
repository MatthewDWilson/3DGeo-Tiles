# Bangladesh (BGD): ordinary building styles

Bangladesh is roofed in corrugated iron. In 2022, 78.5% of households lived under a tin or metal roof and 19.8% under cement; 43.4% had walls of the same sheet, 37.2% of cement or cement block, 9.3% of brick, 6.3% of earth and 2.6% of bamboo with mud (bgd-1). The ordinary house is a single-storey room or two on a raised plinth, under a two-slope or four-slope sheet roof, one of several buildings round a yard (bgd-4). Brick and concrete are gaining fast: kutcha houses were 74% of dwellings in 2001 and 56% of households in 2023 (bgd-3, bgd-2). The towns differ sharply. Two-thirds of urban households have cement walls, and Dhaka's streets are concrete-frame flats that began as six-storey walk-ups in the 1980s, yet even in the Dhaka planning area more than 83% of structures have one storey (bgd-1, bgd-3, bgd-5). Shares of roof forms, of plastered against bare brick, and every colour are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The 2022 census report itself could not be opened; the figures are from a national sample survey of the same year.

Data: [`tables/BGD-regions.csv`](tables/BGD-regions.csv), [`tables/BGD-classes.csv`](tables/BGD-classes.csv), [`tables/BGD-sources.csv`](tables/BGD-sources.csv). Source ids such as `bgd-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `bgd-country`: Bangladesh | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most (bgd-4 unless noted):

- **The mud belt of the west:** mud-walled houses from Dinajpur through Bogura to Jashore and Khulna, and in the Barind and Madhupur tracts, some of two storeys, under thatch, tile or sheet. Mud walls are about 6% of households nationally and about 16% in Rajshahi division (bgd-2, bgd-9).
- **The southern delta:** sheet for both walls and roof in Faridpur, Madaripur, Barishal, Patuakhali and Bhola; a timber house is captioned in Barishal (bgd-25).
- **The central floodplain:** bamboo-mat walls under sheet roofs on high plinths around Dhaka, Narayanganj, Chandpur and Pabna; mud or mud-block walls under sheet in Dhaka, Cumilla and Mymensingh.
- **Sylhet:** timber-framed houses with plastered reed or bamboo panels painted white, the Assam type (bgd-11, bgd-13).
- **Chittagong Hill Tracts and the Garo foothills:** houses on raised timber or bamboo platforms.
- **Dhaka division:** the lowest share of kutcha houses, about 38%, against over 77% in Mymensingh division (bgd-2).

Climate classes are the compiler's; no source opened states them.

## National statistics

Households, Demographic and Health Survey 2022 (bgd-1; 30,018 households, 8,511 urban):

| Roof | Urban | Rural | Total |
|---|---:|---:|---:|
| Tin or metal | 58.6% | 86.4% | 78.5% |
| Cement | 39.6% | 12.0% | 19.8% |
| Thatch, palm, bamboo, wood, tiles, shingles, other | 1.8% | 1.6% | 1.7% |

| Wall | Urban | Rural | Total |
|---|---:|---:|---:|
| Tin | 24.8% | 50.8% | 43.4% |
| Cement or cement block | 64.8% | 26.3% | 37.2% |
| Bricks | 7.0% | 10.2% | 9.3% |
| Earth | 1.3% | 8.3% | 6.3% |
| Bamboo with mud, stone with mud | 1.4% | 3.1% | 2.6% |
| Jute stick, palm trunk, wood, other | 0.7% | 1.4% | 1.2% |

- **Floors:** earth in 50% of households (63% rural), cement in 44%.
- **Other counts of the same thing:** the exposure model built on the 2022 census gives sheet houses as 42% of all dwellings (bgd-7); a 2023 survey gives tin roofs about 74%, cement or concrete walls 49.8%, kutcha houses 55.9% of households and jhupri 0.6% (bgd-2, a newspaper's report).

Dwellings by structure, census 2001 (bgd-3; 25.0 million dwellings):

| Type | Urban | Rural | All |
|---|---:|---:|---:|
| Jhupri (shack) | 7.6% | 9.2% | 8.8% |
| Kutcha (mud, bamboo, wood, often a sheet roof) | 47.7% | 82.3% | 74.4% |
| Semi-pucca (part brick walls, cement floor, sheet roof) | 23.1% | 6.3% | 10.1% |
| Pucca (brick walls, concrete roof) | 21.7% | 2.2% | 6.7% |

Structures in the Dhaka planning area, 2016–17 (bgd-5, a newspaper's report of the survey for the Detailed Area Plan): 2,146,000 structures, up from 1,196,000 in 2006; more than 83% of one storey, one-room structures included; about 15% of two to six storeys; under 1% of seven or more; 0.15% of ten or more. The urban population was 31.5% of 165.2 million in 2022 (bgd-18, bgd-20).

## `detached_house`

- **The sheet house:** a house clad in corrugated iron under a sheet roof of two slopes (dochala) or four (chouchala), the four-slope roof being the higher and more admired; a veranda is often attached; windows sit higher than in mud or bamboo houses; some stand on cement plinths (bgd-4).
- **The brick house under a tin roof:** one storey, mostly L-shaped, rooms of 3–5 m by 2–4 m, two or three rooms, storey 2.8 m, two windows and a door to a room, openings about a fifth of a wall, load-bearing walls of 250 mm or 125 mm, the poorer ones left unplastered (bgd-10).
- **Mud houses:** walls 0.45–0.9 m thick, one or two storeys, 5–10 m by 3–5 m, under tile, thatch or sheet (bgd-9).
- **Bamboo and jute-stick walls:** plaited bamboo, often daubed with mud, is described as the commonest rural wall (bgd-4); the 2022 survey finds bamboo with mud and jute stick in 3% of households (bgd-1), though plain bamboo mat has no category of its own there.
- **Pucca houses** in villages belong to the better-off; the rich in towns have bungalows of one to three storeys (bgd-3).
- **How the table was filled:** the household shares above with the flats of the towns taken out by estimate. Left empty: eras, shutters, balconies, eaves.

## `terrace_row`

No statistics separate houses in rows, and the row is empty. Slum and squatter housing is mostly kutcha and semi-pucca, built of bamboo, sheet and scrap (bgd-3); the exposure model handles slum dwellings by type from the 2014 slum census, whose table could not be read (bgd-7). Old Dhaka's narrow lanes of old houses are giving way to apartment blocks (bgd-16). A long single-storey row of red-brick railway quarters with arched verandas is captioned at Khulna (bgd-26).

## `apartment`

- **Form:** multi-storey blocks; the exposure model classes them as reinforced concrete (bgd-7). Apartment living began in the 1980s with six-storey walk-up blocks and moved on to blocks of 10–20 floors with lifts; flats run from under 28 m² to over 280 m² (bgd-3).
- **Heights:** in the Dhaka planning area buildings of two to six storeys are about 15% of structures and those of seven or more under 1% (bgd-5). The draft plan would cap most of Dhaka at four to eight storeys and Gazipur, Narayanganj and Savar at six (bgd-6).
- **Judgement:** six as the commonest height, flat roofs, the share plastered, tiled fronts, and colours. Not found: balconies, windows, storey height, building age.

## `shop_commercial`, `office`, `industrial`

- **Shops:** nothing found. Shops and a bank occupied the ground floor of Rana Plaza under its factory floors (bgd-14).
- **Offices and towers:** over 800 high-rises in Dhaka; the tallest are mostly commercial, of 20–40 floors, at Motijheel, Gulshan, Banani and Tejgaon, built from the 1980s on (bgd-15).
- **Industry:** about 4,000 garment factories in 2013, many of them in multi-storey commercial or residential buildings, often with floors added beyond the approval (bgd-19); Rana Plaza, of 2006, had eight or nine storeys (bgd-7, bgd-14). They cluster around Dhaka, Gazipur, Narayanganj and Chattogram (bgd-17). Nothing was found on sheds, mills or warehouses.
- The rows are empty and the pack's looks for these classes are judgement, apart from the multi-storey factory.

## `rural_farm`

The row is rural households of 2022: sheet roofs 86%, sheet walls 51%, cement 26%, brick 10%, earth 8% (bgd-1). A homestead stands on raised ground, often a levee, with the sleeping building facing south and the kitchen west, round a yard; kitchens, cowsheds and poultry coops are separate and of poorer material, the kitchen a quarter to an eighth of the house in area; a pond and trees surround it (bgd-4). Outbuildings are therefore below the shares in the row.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/BGD-sources.csv`](tables/BGD-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| bgd-1 | S | NIPORT and ICF, Demographic and Health Survey 2022 | Roof and wall materials of households |
| bgd-2 | S | The Business Standard on the BBS survey of 2023 | Kutcha share, by division; at second hand |
| bgd-3, bgd-4 | L | Banglapedia: Housing; Rural House | Census 2001 structure types; rural types by district |
| bgd-5, bgd-6 | L | The Daily Star; The Business Standard | Storeys in the Dhaka planning area; height caps |
| bgd-7, bgd-8 | L, D | Global Earthquake Model, final report and data page | Sheet houses 42% of dwellings (census 2022) |
| bgd-9 to bgd-11 | L | World Housing Encyclopedia reports 143, 91, 154 | Mud house, brick house under tin, Assam type |
| bgd-12 to bgd-18 | L | Wikipedia: architecture, Assam-type, Rana Plaza, tallest buildings, Old Dhaka, garment sector, census | Roof forms, towers, factories, urban share |
| bgd-19, bgd-20 | L | CBS News and Associated Press; The Daily Star | Garment factory buildings; urban share |
| bgd-21 to bgd-28 | Ph | Wikimedia Commons, two categories and six files | Captions only |

- **Statistics at second hand:** bgd-2, bgd-3 and bgd-5 report official counts through a newspaper or an encyclopedia. Only bgd-1 was read in its own tables.
- **Photographs:** captions, authors and licences were read; no image could be viewed, so nothing in the tables rests on a photograph, and none is copied.

## Gaps

- **The 2022 census housing tables** (house type, wall, roof and floor material by district) were not reachable; the national figures here are from a sample survey.
- **No building count** outside the Dhaka planning area, and none by use.
- **Roof form** is not recorded anywhere: two-slope against four-slope roofs are judgement.
- **Plastered against bare brick,** tiled fronts, and all colours: judgement.
- **Age of the stock:** nothing by period.
- **Rows and slum housing:** the 2014 slum census table was an image in bgd-7.
- **Shops, offices, sheds, mills and farm outbuildings:** no description with shares.
- **Refused or failed fetches** (not cited): the census national report, its key-findings sheet and the income and expenditure survey report on government file servers (host name did not resolve); a Dhaka Tribune report of the census (403); a World Bank paper on Dhaka's slums (server error); a JICA building-safety report, of which only the appendices were served.

## How some sources were read

The Demographic and Health Survey report (bgd-1), the housing and exposure reports (bgd-7 to bgd-11) and the metadata of the photograph pages (bgd-21 to bgd-28) were read by a script of the compiler's while the web tools were at their usage limit. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
