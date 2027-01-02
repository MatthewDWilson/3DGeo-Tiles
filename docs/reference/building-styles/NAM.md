# Namibia (NAM): ordinary building styles

Namibia's ordinary building is a one-storey house under corrugated iron. Four people in five live under iron roofs, one in nine under thatch, and very few under tiles or asbestos-cement. The walls are split three ways:

- **Cement block, brick or stone:** about 44% of people, in the formal houses.
- **Corrugated iron:** a third of people. These are the shacks that ring Windhoek and every other town: 28.7% of households live in one.
- **Poles, reeds or mud:** about a sixth of people. These are mostly the huts of traditional homesteads in the north.

Flats, town houses and semi-detached houses together hold under 5% of people. The coastal towns keep German-era buildings.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/NAM-regions.csv`](tables/NAM-regions.csv), [`tables/NAM-classes.csv`](tables/NAM-classes.csv), [`tables/NAM-sources.csv`](tables/NAM-sources.csv). Source ids such as `nam-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `nam-country`: Namibia | whole country | Block houses and iron shacks occur in every town; the north adds thatched homesteads. The mix changes, not the types. | none | medium |

The survey is at country level. The parts that differ most:

- **The north-central regions:** traditional homesteads. Round thatched huts and block buildings stand inside palisades of packed poles, in about 113,000 rural homesteads (nam-12). Shacks are only 8-11% of households in Omusati, Ohangwena and Zambezi (nam-8, nam-9).
- **Khomas (Windhoek) and Omaheke:** shacks are about 47% of households (nam-8), and Otjozondjupa has 40% (nam-9).
- **The coast:** Swakopmund's German colonial town. It gets under 20 mm of rain and much fog (nam-13).
- **Climate:** the classes are the compiler's reading of the geography.

## National statistics

Type of housing unit, 2023 census 20% microdata sample, valid cases (nam-1). The file mixes person and household records, so these are mostly shares of persons (nam-5).

| Type | Share | | Type | Share |
|---|---:|---|---|---:|
| Formal house | 33.6% | | Backyard formal unit | 3.5% |
| Traditional dwelling | 32.6% | | Flat | 2.5% |
| Shack, not in a backyard | 19.1% | | Town house | 1.1% |
| Backyard shack | 5.7% | | Semi-detached | 0.6% |

Households: 217,000 of 756,339 (28.7%) live in shacks (nam-8). The 2019-21 census mapping counted 507,249 dwelling units, 36.6% of them detached houses and about a quarter shacks (nam-10).

Roof (nam-2): corrugated iron 79.3%, thatch 11.3%, asbestos 3.6%, wood or plastic 2.5%, tiles 1.1%, concrete 0.5%. Afrobarometer 2021 has metal 67%, thatch 14%, asbestos 4%, tiles 0.2% (nam-7).

Wall (nam-3): cement block, brick or stone 43.9%; corrugated iron 33.1%; poles, sticks, grass or reeds 7.8%; mud or clay brick 5.5%; sticks with mud 4.6%; wood or plastic 3.2%; face brick 1.0%.

Sleeping rooms (nam-4): one 22.2%, two 23.3%, three 21.2%, four 12.4%.

## `detached_house`

Formal houses, traditional dwellings and free-standing shacks hold 85.3% of cases. In the table:

- **Roofs:** iron 0.83, thatch 0.12.
- **Walls:** iron sheet (`metal_cladding`) 0.33; bare and plastered block 0.48; mud and poles 0.17.

A shack is built in a day of corrugated iron on a plot of about 300 m² (nam-11). `pyramid` stands for the conical thatched hut (nam-12). Plastered against bare block is judgement.

## `terrace_row`

Backyard shacks (5.7%) and backyard formal rooms (3.5%) are entered here, with town houses (1.1%) and semi-detached houses (0.6%) (nam-1). Treating backyard rooms as rows is the compiler's reading.

## `apartment`

Flats are 2.5% and cluster houses 0.2% of cases (nam-1), and flats 2.7% of Afrobarometer respondents (nam-6). No source describes the blocks.

## `shop_commercial`

No statistics count shops. Swakopmund keeps German colonial buildings (nam-13).

## `office`

No source opened describes offices or gives building heights.

## `industrial`

No source opened describes industrial buildings.

## `rural_farm`

North-central homesteads are round huts with conical roofs of grass or millet stalks. Their walls are poles or sun-dried mud blocks, inside palisades 2-3 m high made of about 2,000 poles. Block buildings under iron stand among the huts, and mesh, block and iron are replacing palisades (nam-12). Commercial farmhouses and sheds are not described by any source opened.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/NAM-sources.csv`](tables/NAM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| nam-1 to nam-4 | S | NSA, 2023 census 20% microdata: type, roof, wall, rooms | Shares of valid cases |
| nam-5 | D | NSA, microdata dictionary | Record types |
| nam-6, nam-7 | S | Afrobarometer 2021, Namibia: shelter, roof | Sample counts |
| nam-8 to nam-10 | S | Namibian Sun 2024; New Era 2024 and 2022 (census reports) | Shack shares by region; dwelling units |
| nam-11 | L | Weber, Namibian Journal of Environment, 2017 | Shacks, erven, building rates |
| nam-12 | L | Erkkilä and Indongo, homestead relocation (book chapter) | North-central homesteads |
| nam-13, nam-14 | L | Wikipedia: Swakopmund, Katutura | Coast; plot sizes |
| nam-15 to nam-17 | Ph | Wikimedia Commons: one category, two file pages | Titles and descriptions only |

- **Photographs:** none was viewed. Only titles, descriptions, authors and licences were read, and none is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Shares are of census valid cases** in a file that mixes persons and households, not of households or buildings. The census main report was read only through news reports.
- **Judgement:** plastered against bare block, roof forms, pitch, colours and windows. No photograph was viewed.
- **Non-residential buildings:** no counts and no descriptions. Commercial farms are not described.
- **Missing vocabulary:** palisades and round huts have no form in the vocabulary.
- **Refused or failed** (not retried): the Centre for Affordable Housing Finance country page (403).
