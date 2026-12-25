# Zimbabwe (ZWE): ordinary building styles

Zimbabwe's ordinary building is a one-storey house of burnt brick or cement block. About half of households live under strong roofs: in practice mostly corrugated asbestos-cement sheets, with some tiles. Three in ten are under metal sheets and about one in five under thatch. Nine households in ten have walls of burnt brick, cement block or stone set in cement.

Rural homesteads are the second big stock. A mixed homestead has brick houses beside round thatched huts, and traditional homesteads are huts only; together they house 46% of households. In the towns, detached and semi-detached township houses dominate. Flats are few, mostly in Harare's Avenues and older townships. Harare and Bulawayo have towers of 18 to 28 floors.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ZWE-regions.csv`](tables/ZWE-regions.csv), [`tables/ZWE-classes.csv`](tables/ZWE-classes.csv), [`tables/ZWE-sources.csv`](tables/ZWE-sources.csv). Source ids such as `zwe-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `zwe-country`: Zimbabwe | whole country | The same brick houses under asbestos-cement or iron, and brick-and-hut homesteads, occur across the country; their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Harare and Bulawayo:** mostly detached and semi-detached houses. Strong roofs cover 76.1% of homes in Harare and 86.1% in Bulawayo (zwe-1). Older suburbs of 1950-85 are roofed with asbestos-cement (zwe-10).
- **The rural provinces:** traditional and mixed homesteads.
  - Matabeleland North stands out: 52.9% of its roofs are weak (thatch or wood) and 40.6% of its walls moderate (mud or unburnt brick) (zwe-1).
- **Climate:** Bulawayo is `BSh` (zwe-8). The highveld classes in the table are the compiler's reading.

## National statistics

Households by type of dwelling, 2022 census (zwe-1):

| Type | National | Urban | Rural |
|---|---:|---:|---:|
| Traditional | 15.5% | 0.9% | 25.9% |
| Mixed | 30.3% | 1.6% | 50.7% |
| Detached | 39.0% | 71.5% | 16.0% |
| Semi-detached | 9.6% | 17.5% | 4.0% |
| Flat or town house | 3.4% | 5.6% | 1.8% |
| Shack | 1.1% | 1.5% | 0.8% |
| Cluster house | 0.6% | 0.8% | 0.5% |
| Households | 3,818,734 | 1,583,933 | 2,234,801 |

The census groups walls and roofs by strength (zwe-1):

- **Walls:** strong (burnt brick, cement block, cement, stone with cement) 90.4%; moderate (mud, unburnt brick, stone with mud) 7.4%; weak 2.2%.
- **Roofs:** strong (asbestos, tiles, shingles) 50.1%; moderate (metal, concrete) 31.3%; weak (thatch, wood) 18.7%. About 75% of urban and 33% of rural roofs are strong.

Afrobarometer 2022, unweighted, 1,200 respondents (zwe-2, zwe-3):

- **Roofs:** asbestos 46.1%, metal 21%, thatch 21%, tiles 7.9%.
- **Shelter:** formal house 71.4%, traditional 23.2%, single room 1.7%, hostel 1.7%, flat 0.9%.

## `detached_house`

Detached, mixed and traditional dwellings and shacks hold 85.9% of households. In the table:

- **Roofs:** asbestos-cement (`fibre_cement`) 0.46, iron 0.25, thatch 0.20, tiles 0.09. This follows the census strength groups and the Afrobarometer split.
- **Walls:** brick 0.62, plastered 0.25 and mud 0.10, within the census's 90% strong walls. The split between bare and plastered brick is judgement.
- **Hut roofs:** `pyramid` stands in for the cone of the round hut.

## `terrace_row`

Semi-detached houses hold 9.6% of households (17.5% in towns) and cluster houses 0.6% (zwe-1). Townships grew through core houses and aided self-help from the 1930s to 2000 (zwe-5). The materials are those of urban strong roofs and walls; their detail is judgement.

## `apartment`

Flats and town houses hold 3.4% of households: 5.6% in towns, and 37,134 households in Harare (zwe-1). Examples:

- the mid-century flats of the Avenues (zwe-7);
- 14 blocks in Mbare (zwe-9);
- new walk-ups since the 2019 policy asked for at least 40% multi-storey housing (zwe-5).

No source gives their materials.

## `shop_commercial`

No statistics count shops. Bulawayo's centre has wide streets (zwe-8). The other cells are left empty.

## `office`

The tallest buildings have 18 to 28 floors (zwe-6):

- Reserve Bank, 28 floors;
- Joina City, 24;
- NRZ headquarters in Bulawayo, 23;
- several more at 18 to 21.

Ordinary offices are not described.

## `industrial`

Bulawayo has industrial suburbs (zwe-8). No source describes the buildings.

## `rural_farm`

Of 2.23 million rural households, 1.13 million live in mixed and 0.58 million in traditional homesteads (zwe-1). Tobacco curing barns are fired with wood or coal (zwe-11), but no source describes their form.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/ZWE-sources.csv`](tables/ZWE-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| zwe-1 | S | ZimStat, 2022 census, living conditions thematic report (2025) | Dwelling types; wall and roof strength by area |
| zwe-2, zwe-3 | S | Afrobarometer 2022, Zimbabwe: roof, shelter | Sample counts |
| zwe-4 | S | ZimStat and UNICEF, Bulawayo province profile | Living-conditions indicators only |
| zwe-5 | L | Manyunzu, Wits MA report, 2022 | Walk-up flats, housing policy, townships |
| zwe-6 to zwe-9 | L | Wikipedia: tallest buildings, Avenues, Bulawayo, Mbare | Towers, flats, climate |
| zwe-10, zwe-11 | L | Property Zone asbestos guide, 2026; Farmer's Weekly on tobacco curing, 2017 | Asbestos roofs; barns |
| zwe-12 to zwe-15 | Ph | Wikimedia Commons: two categories, two file pages | Titles and descriptions only |

- **Photographs:** none was viewed. Only titles, descriptions, authors and licences were read, and none is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Material shares:** the census gives only strength groups. The split of asbestos from tiles and of metal from concrete rests on an unweighted sample (zwe-2).
- **Judgement:** bare against plastered brick, roof form, pitch, colours and windows. No photograph was viewed.
- **Non-residential buildings:** no counts and no descriptions. Tobacco barns and farm sheds are not described.
- **Refused or failed** (not retried):
  - the Chronicle (403);
  - the Centre for Affordable Housing Finance country page (403);
  - a news page that redirected to an unrelated article.
