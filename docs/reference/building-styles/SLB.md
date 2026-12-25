# Solomon Islands (SLB): ordinary building styles

Solomon Islands is a country of villages: about three quarters of its 131,566 private households (2019 census) are rural. Its ordinary house is a single-storey timber or sheet-clad house, often raised on posts, under a corrugated iron roof, or a village house of sago-leaf and other bush materials. Walls are 60% wood and 31% traditional materials; concrete is under 4%, and 14% even in Honiara. Roofs divide between iron (50%) and leaf thatch (43%), and many timber houses carry leaf roofs. Nine households in ten live in a detached house; in Honiara one in six lives in a semi-detached house. There is no tall building: a planned eight-storey bank will be the tallest. Shops, offices and sheds are barely described: those classes below are mostly judgement.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SLB-regions.csv`](tables/SLB-regions.csv), [`tables/SLB-classes.csv`](tables/SLB-classes.csv), [`tables/SLB-sources.csv`](tables/SLB-sources.csv). Source ids such as `slb-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `slb-country`: Solomon Islands | whole country | Timber houses and leaf houses occur in every province; the mix and the roof material change. | none | medium |

The survey is at country level. The parts that differ most:

- **Honiara (16% of households):** wood walls 77%, concrete 14%, iron roofs 80%; detached houses 73%, semi-detached 16%, flats 5% (slb-1). About 40% of its people live in informal settlements (slb-6).
- **Temotu, Central and Makira-Ulawa:** traditional walls lead (66%, 55%, 51%) and leaf roofs lead (slb-1).
- **Western, Choiseul and Rennell-Bellona:** iron roofs lead (65%, 59%, 93%) (slb-1).
- **Climate:** `Af`, as given for Honiara, about 2,000 mm of rain a year; about 3,000 mm nationally (slb-7).

## National statistics

Private households by main wall and roof material, census 2019 (slb-1):

| Material | Walls | Share | Urban walls | Roofs | Share | Urban roofs |
|---|---:|---:|---:|---:|---:|---:|
| Wood | 79,571 | 60.5% | 76.8% | 5,288 | 4.0% | 5.7% |
| Traditional materials | 40,467 | 30.8% | 5.0% | 56,372 | 42.8% | 16.1% |
| Concrete, cement, brick | 4,842 | 3.7% | 10.7% | 1,688 | 1.3% | 1.7% |
| Tin, corrugated iron | 3,681 | 2.8% | 4.0% | 65,465 | 49.8% | 74.2% |
| Makeshift | 2,036 | 1.5% | 1.8% | 2,075 | 1.6% | 1.7% |
| Other | 969 | 0.7% | 1.7% | 678 | 0.5% | 0.7% |
| **All** | **131,566** | | 33,206 | | | |

- **Type of living quarters (slb-1):** detached 89.3%, semi-detached 5.9%, apartments or flats 1.3%, buildings where two or more households share a kitchen or toilet 2.0%, attached to a shop 0.6%, lodging house 0.7%.
- **Floors (slb-1):** wood 75.6%, traditional 15.7%. Raised floors on posts are common, but the census does not count houses on posts.
- **A finer split of walls (slb-2):** a phone sample of 2022 gives wood planks 26%, masonite or fibro 26%, timber 10%, reused wood 9%, cane or palm 8%, plywood 7%. The census "wood" therefore holds a large share of sheet-clad houses; the tables split it in this ratio. Roofs in the same sample: corrugated iron 69%, thatch or palm leaf 18% (slb-3); phone owners are better off than average.
- **Age:** not found. `eras` is empty.

## `detached_house`

- **The town house:** timber frame clad in boards or fibre-cement sheet, louvres, low iron roof, often on posts. A new housing estate west of Honiara builds its houses on light metal stilts (slb-11).
- **The leaf house:** frame and walls of bush materials under sago-palm leaf thatch; the materials last two to three years, and the house is often taken down and moved. A "permanent" house has a tin roof and timber walls and floor; cement is wanted but rarely used. Mixed houses (tin roof, wooden floor, bush walls) are common (slb-4). A village house being re-roofed with sago leaf is photographed on Nughu Island (slb-14).
- **Settlement houses:** in a 2006 survey of Honiara's informal settlements, 29% of houses were permanent, 34% semi-permanent and 37% temporary (slb-5).
- Roof forms, pitches, colours, windows and heights are judgement; no photograph was viewed.

## `terrace_row`

- 5.9% of households nationally and 15.6% in Honiara live in a semi-detached dwelling (slb-1). Nothing describes them.

## `apartment`

- Apartments or flats house 1.3% of households, 4.9% in Honiara (slb-1). Nothing describes the buildings.

## `shop_commercial`

- Honiara's Chinatown was known for high front porches (slb-7); much of it was destroyed in 2006, burned again in 2021, and still a shell a year later (slb-8, slb-11). Commons holds a few photographs of Honiara shops (slb-12).

## `office`

- A planned eight-storey central bank is expected to become the tallest building in the country (slb-10); a four-storey hospital block will be the tallest on its campus (slb-11).

## `industrial`

- No source read describes industrial buildings.

## `rural_farm`

- Village dwellings of 98,360 rural households: walls wood 55.0%, traditional 39.5%; roofs traditional 51.9%, tin 41.5% (slb-1). Coastal villages moved to houses on short stumps in local materials (slb-9). Farm sheds and copra driers are not described.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/SLB-sources.csv`](tables/SLB-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| slb-1 | S | Census 2019, national report volume 1 | Living quarters, walls, floors, roofs by province |
| slb-2, slb-3 | S | Phone survey 2022, wall and roof variables | Sheet against boards |
| slb-4 | L | Chung 2015, Red Cross survey of Guadalcanal and Savo | Leaf and permanent houses |
| slb-5, slb-6 | L | UN-Habitat Honiara profile 2012; Keen and Kiddle 2017 | Informal settlements |
| slb-7, slb-8 | L | Wikipedia: Honiara; Chinatown, Honiara | Town, climate, Chinatown |
| slb-9 | L | Moore, Village life | Houses on stumps; urban and rural numbers |
| slb-10, slb-11 | L | Island Sun 2026; Georgetown CANZPS 2022 | Tallest buildings; new estate |
| slb-12 to slb-15 | Ph | Commons: buildings, houses, stilt houses; one photograph | Reference only |

- **Photographs:** no image was viewed; only category lists and one description page were read. Colours are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or kept.

## Gaps

- **Everything visual:** colours, roof forms, windows, eaves and the height of posts rest on no source.
- **No statistics** on storeys, raised floors, building age or any non-residential class.
- **slb-9** could be read only in part (captions and its first page).
- **Fetches that failed** (not cited): the global exposure model summary for the Solomon Islands (404); a travel site's page on architecture (server error 522).
