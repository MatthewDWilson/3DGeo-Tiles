# Botswana (BWA): ordinary building styles

Botswana's ordinary building is a one-storey house of conventional brick or cement block, usually plastered, under corrugated iron. Iron roofs three households in four and roof tiles one in six; thatch is down to 4%. Brick or block walls make up 87%, while mud brick, mud and poles, and iron sheets make up the rest.

Botswana's housing changed fast. In 1991, 64% of households lived in traditional dwellings; by 2022 only 5.7% did. Over the same years, rented rooms rose from 7.5% to about a fifth of households. They are rows of single rooms in a yard, sublet to tenants. Flats and town houses are few, built mostly by the housing corporation in Gaborone.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/BWA-regions.csv`](tables/BWA-regions.csv), [`tables/BWA-classes.csv`](tables/BWA-classes.csv), [`tables/BWA-sources.csv`](tables/BWA-sources.csv). Source ids such as `bwa-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `bwa-country`: Botswana | whole country | Plastered block houses under iron, and rows of rented rooms, occur in every town and village; the mix of tiles, thatch and huts changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Gaborone and the towns:** tiles roof 29.4% of town households and 38.0% in Gaborone; flats hold 5.9% and rooms 27.4% of town households (bwa-1).
- **Rural areas:** traditional dwellings hold 15.3% and mixed homesteads 27.2% of households, and 10.4% of roofs are thatch; thatch reaches 15% in Kweneng West and mud brick 31% of walls in the Okavango Delta (bwa-1).
- **Climate:** Gaborone and Francistown are `BSh` (bwa-8, bwa-10). `BWh` for the Kalahari is the compiler's reading.

## National statistics

Households by type of housing unit and locality, 2022 census (bwa-1), in percent:

| Type | Towns | Urban villages | Rural | Total |
|---|---:|---:|---:|---:|
| Traditional | 0.1 | 0.9 | 15.3 | 5.7 |
| Mixed | 1.0 | 12.0 | 27.2 | 14.9 |
| Detached | 57.1 | 53.8 | 34.4 | 47.9 |
| Semi-detached | 4.2 | 5.3 | 2.3 | 4.0 |
| Town house | 3.4 | 1.0 | 0.3 | 1.3 |
| Flats | 5.9 | 1.3 | 0.2 | 1.9 |
| Shack | 0.3 | 0.4 | 7.4 | 2.8 |
| Rooms | 27.4 | 24.7 | 11.8 | 20.9 |

Trend of the main types, in percent of households (bwa-3, bwa-2):

| Type | 1991 | 2001 | 2011 | 2017 | 2022 |
|---|---:|---:|---:|---:|---:|
| Traditional | 64.0 | 22.2 | 13.2 | 7.8 | 5.7 |
| Detached | 20.1 | 34.1 | 43.4 | 48.3 | 47.9 |
| Rooms | 7.5 | 13.8 | 22.9 | 25.4 | 20.9 |

**Roofs** of 697,245 households (bwa-1):

| Roof | Total | Towns | Urban villages | Rural |
|---|---:|---:|---:|---:|
| Corrugated iron | 76.8% | 65.9% | 79.1% | 80.6% |
| Tiles | 16.7% | 29.4% | 18.2% | 7.0% |
| Thatch | 4.0% | | | |
| Slate | 0.7% | | | |
| Asbestos | 0.6% | | | |
| Concrete | 0.3% | | | |

The roof shares by locality not shown were not recorded. Thatch was 41% of roofs in 1991 (bwa-2). Afrobarometer 2022 has metal 80%, tiles 10% and thatch 9% (bwa-4).

**Walls** (bwa-1): conventional brick or block 87.1%, mud brick 5.9%, corrugated iron 3.4%, mud and poles 2.6%.

## `detached_house`

Detached, mixed, traditional and shack dwellings hold 71.3% of households (bwa-1).

- **Roofs:** iron 0.76 and tiles 0.17, following the census.
- **Walls:** within the 87% of conventional walls, the split into plastered, bare block and face brick is judgement.
- **Rondavels:** a cylinder under a cone, of mud or block, mostly thatched (bwa-9). `pyramid` stands in for the cone.

## `terrace_row`

Rooms hold 20.9% of households: 27.4% in towns and 11.8% in rural areas. Semi-detached houses hold 4.0% and town houses 1.3% (bwa-1). Rooms are dwellings sublet to tenants. Their rise is in bwa-2, bwa-3 and bwa-5.

## `apartment`

Flats hold 1.9% of households (5.9% in towns). The census counts them in buildings of two or more storeys (bwa-1). The housing corporation builds apartments at Tsholofelo and Block 7 in Gaborone, with a rental stock of about 9,900 units (bwa-6), and flats under Bonno Target 3000 (bwa-7). No source gives their materials.

## `shop_commercial`

No statistics count shops. Gaborone has the Main Mall (bwa-8). Francistown began in 1897 as one street of shops, hotels and banks (bwa-10).

## `office`

Gaborone has a modernist centre and a business district with towers (bwa-8). No heights were found.

## `industrial`

Francistown has an industrial park (bwa-10). No source describes the buildings.

## `rural_farm`

Rural households live 15.3% in traditional, 27.2% in mixed and 34.4% in detached dwellings. Their roofs are 80.6% iron and 10.4% thatch (bwa-1). Sheds at the lands and cattle posts are not described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/BWA-sources.csv`](tables/BWA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| bwa-1 | S | Statistics Botswana, 2022 census analytical report vol. 2 | Types, walls, roofs by locality and district |
| bwa-2 | S | Mafatlane and Mafatlane, housing and work activity, 2024 | Trends 1991-2022, roofs |
| bwa-3 | S | Statistics Botswana, human settlements report 2018 | Types 1991-2017 |
| bwa-4, bwa-5 | S | Afrobarometer 2022, Botswana: roof, shelter | Sample counts |
| bwa-6, bwa-7 | L | Botswana Gazette on the housing corporation, 2022; Bonno Target 3000 practice sheet | Apartments, rental stock |
| bwa-8 to bwa-10 | L | Wikipedia: Gaborone, Rondavel, Francistown | Climate, plan, rondavel form |
| bwa-11 to bwa-15 | Ph | Wikimedia Commons: one category, four file pages | Titles and descriptions only |

- **Photographs:** none was viewed. Only titles, descriptions, authors and licences were read, and none is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Judgement:** whether conventional walls are plastered, the tile type, roof forms, pitch, colours and windows. No photograph was viewed.
- **Non-residential buildings:** no counts and no descriptions.
- **Refused or failed** (not retried): the Centre for Affordable Housing Finance country page (403); the Frescura essay on Tswana architecture (500); an MSU library paper (access limited); a Hamburg study of Gaborone (timeout); a housing journal article (403); Wikipedia pages for the housing corporation, Old Naledi, the self-help agency and iTowers (404).
