# Samoa (WSM): ordinary building styles

Samoa's ordinary building is a single-storey house under a low corrugated iron roof, standing in a family compound beside one or more open-sided fale. The 2016 census counted 52,123 dwellings owned or rented by households, several per household: 71% were European-style houses and 29% Samoan fale. Two in five buildings have no walls at all (open fale and open rectangular houses); of the rest, about half have timber walls and the other half cement. Iron covers 85% of roofs and thatch about 12%. Two-storey houses are under 2% of buildings, and the census has no apartment or row-house type. Shops, offices and sheds are few and almost undescribed: those classes below are mostly judgement.

**Status:** desk research by a software agent, 25 and 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/WSM-regions.csv`](tables/WSM-regions.csv), [`tables/WSM-classes.csv`](tables/WSM-classes.csv), [`tables/WSM-sources.csv`](tables/WSM-sources.csv). Source ids such as `wsm-2` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `wsm-country`: Samoa | whole country | The same house types and iron roofs occur on both islands; only the mix of open and closed buildings changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Apia urban area:** closed European houses are 57% of buildings, open-walled buildings 19%, iron roofs 95%, cement walls 39% (wsm-2). Nearly all two-storey houses and all multi-storey buildings are here.
- **Savai'i and the rest of Upolu:** open-walled buildings are nearly half, thatch 11% to 14% of roofs, and small faleo'o 9% to 13% of buildings (wsm-2).
- **Climate:** `Af`, as given for Apia, with about 3,090 mm of rain a year (wsm-6).

## National statistics

Dwellings (buildings) by type, census 2016 (wsm-2), and households by type of their main house, census 2021 (wsm-1):

| Type | 2016 buildings | Share | 2021 main house | Share |
|---|---:|---:|---:|---:|
| Open Samoan fale, with or without extension | 9,517 | 18.3% | 4,424 | 14.2% |
| Closed Samoan fale, with or without extension | 1,495 | 2.9% | 1,903 | 6.1% |
| Open European house, with or without extension | 15,135 | 29.0% | 7,120 | 22.9% |
| Closed European house, with or without extension | 17,611 | 33.8% | 16,576 | 53.2% |
| Two-storey European house | 906 | 1.7% | 627 | 2.0% |
| Two-storey Samoan fale | 130 | 0.2% | 80 | 0.3% |
| Faleo'o (small fale) | 4,140 | 7.9% | 199 | 0.6% |
| Incomplete small European house | 3,150 | 6.0% | 208 | 0.7% |
| **All** (2016 includes 39 not stated) | **52,123** | | **31,137** | |

- **Definitions (wsm-2):** a Samoan fale has a round plan; a European house is square or rectangular. "Open" means no walls; an extension may be open or closed. Both kinds are roofed in iron sheet, with thatch on some fale.
- **Walls, 2016 (wsm-2):** none 39.0%, cement 26.9%, wood 22.5%, wood planks 9.0%, tin 1.3%, other 1.3%. Apia: none 18.9%, cement 39.3%, wood 34.0%. Savai'i: none 48.8%, cement 20.0%, wood and planks 27.4%.
- **Roofs, 2016 (wsm-2):** iron 85.0%, thatch 9.9%, iron and thatch 3.9%, wood 1.0%, cement 0.1%. Apia 94.9% iron; Savai'i 79.8% iron and 13.8% thatch.
- **A second count (wsm-3, wsm-4):** the 2019-20 household survey sample gives metal roofs 93%, and walls of cement and cement blocks 37%, none 29%, plywood 11%, wood 10%, bricks 9%. These are unweighted sample counts of main houses, and agree with the census.
- **Age:** the 2021 census asked when each house was built, but the tables read do not report it (wsm-1). `eras` is empty.
- **Population:** 205,557 in 2021, nearly three quarters on Upolu (wsm-7); Apia 35,974 (wsm-6).

## `detached_house`

- **The compound:** a closed European-style house (rendered block or painted timber, louvres, low hipped or gabled iron roof) next to an open fale on posts. The 2016 counts give the mix: open buildings 39%, timber-walled 31%, cement-walled 27% (wsm-2).
- **The fale:** traditionally round or oval with a domed thatched roof; modern ones are mostly rectangular and roofed with iron; no walls, only woven blinds (wsm-5). The census still separates round fale (18% of buildings open, 3% closed) from open rectangular houses (29%).
- **Thatch** is not gone: 10% of buildings have thatch roofs and 4% iron and thatch (wsm-2), mostly fale and faleo'o in the villages.
- **Two storeys** is rare: 2% of main houses (wsm-1).
- **Housing quality:** most houses in Apia have cement or timber walls and iron roofs; pockets of substandard houses below the building code stand on the floodplains (wsm-8).
- Roof forms, pitch, colours, eaves and window details are judgement; round fale roofs are entered as `complex`.

## `terrace_row`

- The census types have no attached house (wsm-1, wsm-2). The row holds a roof material and a storey range only.

## `apartment`

- No flat or apartment type is counted; any blocks of flats are too few to register (wsm-2). The row is judgement.

## `shop_commercial`

- Downtown Apia is the business centre, with several new multi-storey buildings and a mall opened in 2013 (wsm-6). The village store and the town shop are not described in any source read.

## `office`

- The tallest building is the Samoan Government Building, 34 m (wsm-9). Government offices and the central bank are multi-storey (wsm-6); the new central bank building is three storeys (wsm-10). Heights and walls are judgement.

## `industrial`

- Industry is at Vaitele west of Apia: a brewery and a large factory complex, used for 25 years by a wiring-harness maker and refitted as three factories in 2017 (wsm-6, wsm-11). The sheds are not described.

## `rural_farm`

- The row describes village dwellings of Savai'i and the rest of Upolu (26,477 buildings): open 48%, timber 27%, cement 22%; roofs iron 82%, thatch 13%, iron and thatch 5% (wsm-2). Open European houses are the commonest type there.
- Plantation and farm sheds are not described in any source read.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/WSM-sources.csv`](tables/WSM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| wsm-1 | S | Census 2021, basic tables | Main house type of every household |
| wsm-2 | S | Census 2016, brief no. 4 (housing) | Buildings by type, roof and wall material, by region |
| wsm-3, wsm-4 | S | MICS 2019-20, wall and roof variables | A second count of materials |
| wsm-5 to wsm-7 | L | Wikipedia: Architecture of Samoa, Apia, Samoa | Fale forms, town, climate, population |
| wsm-8 | L | UN-Habitat, Apia vulnerability assessment, 2014 | Housing quality |
| wsm-9 | D | The Skyscraper Center, Samoa | Tallest building |
| wsm-10, wsm-11 | L | Samoa Observer, 2024 and 2017 | Central bank building; Vaitele factories |
| wsm-12 to wsm-15 | Ph | Commons: Buildings in Samoa; three fale photographs | Reference only |

- **Photographs:** no image was viewed. The tool used returns a page's text, so only the category list and three description pages were read. Colours are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or kept.

## Gaps

- **Everything visual:** colours, roof forms and pitches, windows and eaves rest on no source.
- **No statistics** on storeys beyond the two-storey types, on building age, or on any non-residential class.
- **Fetches that failed** (not cited):
  - The household survey's findings report (403); the Cyclone Evan post-disaster needs assessment on a disaster-risk site (403); a news feature on Samoan architects on two news sites (403); a regional environment agency page (403); the UNESCO study of the fale (403).
  - The country risk profile of a Pacific catastrophe-risk programme (host not found) and its country note (403); a regional risk profile on a foreign ministry site (403); the global exposure model summary for Samoa (404).
  - A housing charity's assessment report (no text could be read from the file); Wikipedia "Beach fale" and Commons "Houses in Samoa" (404).
