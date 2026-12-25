# Zambia (ZMB): ordinary building styles

Zambia's ordinary building is a small one-storey house under corrugated iron sheets. Six housing units in ten have a metal roof, nearly three in ten are thatched, and one in ten has asbestos-cement sheets, tiles or concrete. Walls are burnt clay brick on about a third of units, sun-dried mud brick on nearly a quarter and cement or concrete block on a fifth. Pole and dagga makes up most of the rest. A quarter of all units are huts, almost all in the countryside. In the towns, semi-detached houses and one-storey terraces house three households in ten. True blocks of flats are few, and what Zambians call a "flat" is often a small terraced unit. Lusaka has a short skyline of towers on and near Cairo Road.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ZMB-regions.csv`](tables/ZMB-regions.csv), [`tables/ZMB-classes.csv`](tables/ZMB-classes.csv), [`tables/ZMB-sources.csv`](tables/ZMB-sources.csv). Source ids such as `zmb-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `zmb-country`: Zambia | whole country | The same houses occur across the country (brick, mud brick or block, under iron, thatch or asbestos-cement); their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Lusaka and the Copperbelt towns (Kitwe, Ndola, Chingola):**
  - Walls are mostly block and brick: cement and concrete block are 40% of urban walls (zmb-1).
  - There are many semi-detached and terraced council and mine houses.
  - Asbestos-cement roofs are common: "other" roofs are 43% of units in Lusaka Central and 23% in Kitwe (zmb-1).
  - About 70% of Lusaka's people live in unplanned settlements (zmb-12).
- **The rural provinces:** huts are 41% of rural units and half of rural roofs are thatch (zmb-1).
- **Climate:** Lusaka is `Cwa` (zmb-12). The other classes in the table are the compiler's reading.

## National statistics

Housing units by type, 2022 census (zmb-1):

| Type | National | Urban | Rural |
|---|---:|---:|---:|
| Hut | 23.8% | 3.7% | 41.4% |
| Detached house | 54.8% | 59.7% | 50.5% |
| Semi-detached | 8.9% | 14.1% | 4.4% |
| Terraced | 8.4% | 16.6% | 1.3% |
| Flat | 3.0% | 4.8% | 1.4% |
| Units | 4,025,402 | 1,878,094 | 2,147,308 |

Roof of housing units (zmb-1): thatch 28.9%, metal 61.1%, other 10.0%. "Other" covers asbestos, Harvey tiles and concrete (zmb-2). In towns the shares are 4.8%, 77.1% and 18.1%; in the countryside, 50.1%, 47.0% and 2.9%. Two sample surveys give similar figures:

- Afrobarometer 2022 (zmb-3): metal 70%, thatch 23%, asbestos 6%, tiles 0.2%.
- FinScope 2015 (zmb-5): iron 52%, thatch 31%, concrete or asbestos 17%.

Wall of housing units (zmb-1):

| Wall | National | Urban |
|---|---:|---:|
| Burnt brick | 35.4% | 27.9% |
| Mud brick (sun-dried) | 23.2% | 13.9% |
| Cement block | 13.2% | 26.4% |
| Concrete block | 6.9% | 13.8% |
| Pole and dagga, pole and grass | 10.2% | 1.0% |
| Pan brick | 4.9% | 7.0% |
| Compressed mud or cement brick | 4.9% | 8.3% |

Bedrooms (zmb-1): one bedroom 46.7%, two 33.0%, three 15.8%.

## `detached_house`

Huts and detached houses together are 78.6% of units. In the table:

- **Roofs** follow the census: iron 0.62, thatch 0.29, fibre-cement 0.08.
- **Walls:** brick 0.35 and adobe 0.34; adobe stands in for mud brick and pole and dagga. Block is split between bare (0.15) and plastered (0.16), a split that is judgement.
- **Hut roofs:** `pyramid` stands in for the hut's cone.
- **Windows:** steel frames are used because of termites (zmb-7).
- **Size:** most units have one or two bedrooms (zmb-1).
- **Sun-dried brick:** mining townships also used it; Chambishi's company houses were of Kimberley brick (zmb-11).

## `terrace_row`

Semi-detached and terraced units are 17.3% of units nationally and 30.7% in towns (zmb-1). The housing profile describes a one-storey urban stock that is detached or semi-detached. It calls small two-room terraced dwellings "flats" (zmb-7). Their materials come from the urban census walls and roofs; how they are spread across rows is judgement.

## `apartment`

Flats are 3.0% of units (zmb-1) and 3.5% of Afrobarometer respondents (zmb-4). The profile warns that many are one-storey terraces. Real walk-up blocks, such as the Kabwata flats of the 1970s, are few (zmb-7). No source describes their materials.

## `shop_commercial`

No statistics count shops. Cairo Road, 1.8 km long, is Lusaka's main business street (zmb-13). The other cells are left empty.

## `office`

Findeco House has 23 storeys and is about 90 m tall. Four of Lusaka's five tallest buildings are on Cairo Road, and another tower is 58 m (zmb-12). Ordinary offices are not described.

## `industrial`

The Chilanga asbestos-cement works is named (zmb-7). No source describes factory buildings.

## `rural_farm`

Rural units are 41% huts and 51% detached houses; their roofs are half thatch and half iron (zmb-1). No source describes farm sheds, stores or poultry houses.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/ZMB-sources.csv`](tables/ZMB-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| zmb-1 | S | ZamStats, 2022 census, Series M housing tables | Type, roof, wall, bedrooms; urban, rural, district |
| zmb-2 | S | ZamStats, 2022 census summary report part 2 | Roof and wall categories |
| zmb-3, zmb-4 | S | Afrobarometer 2022, Zambia: roof, shelter | Sample counts |
| zmb-5, zmb-6 | S | FinScope 2015: roof, floor | Sample counts |
| zmb-7 | L | UN-Habitat, Zambia urban housing sector profile, 2012 | Urban types, materials, flats, informality |
| zmb-8 to zmb-10 | D | DHS 2013-14, 2018, 2024 data dictionaries | Roof categories only |
| zmb-11 to zmb-13 | L | Wikipedia: Chambishi, Lusaka, Cairo Road | Mine houses, climate, towers, main street |
| zmb-14 to zmb-17 | Ph | Wikimedia Commons: two categories, two file pages | Titles and descriptions only |

- **Photographs:** none was viewed; the page-fetch tool returns a file page's text, so only titles, descriptions, authors and licences were read. None is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Afrobarometer and FinScope** figures are unweighted sample counts.
- **Census shares count housing units**, not buildings, and include huts.
- **Rural walls:** not split in the tables read. The asbestos share inside "other" roofs is not given by the census.
- **Judgement throughout:** plastered against bare block, roof form, pitch, colours and windows. No photograph was viewed.
- **Non-residential buildings:** no counts and no descriptions. The shop, office and industrial rows are nearly empty.
- **Missing vocabulary:** round huts have no roof form (`pyramid` stands in). Sun-dried brick and pole and dagga are both `adobe`.
- **Refused or failed** (not retried): UNDP poverty report page (403) and the 2022 LCMS report (over the size limit); DHS 2018 final report (403); USAID document server (DNS failure); Centre for Affordable Housing Finance country page (403); Copperbelt history blog (connection refused); a Lund housing paper (redirect, not followed); Wikipedia pages for the tallest buildings in Zambia and Findeco House (404).
