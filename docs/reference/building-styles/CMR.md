# Cameroon (CMR): ordinary building styles

Cameroon's ordinary building is a one-storey house under a sheet-metal roof, its walls of earth, cement block or planks depending on where it stands. In the 2007 household survey 84% of households had a sheet or tile roof (almost all sheet), 13% thatch and 2% cement. Walls were earth or earth brick for 51% (pisé included), concrete, block or fired brick for 37% and planks or carabote (offcut boards) for 11%. Forty per cent lived in a single house, 35% in a house of several dwellings (rows of rented rooms), 20% in a compound of separate huts (saré) and only 3% in an apartment building and 1% in a villa. The regions differ more than in most countries: Douala is 73% block and 26% planks, Yaoundé has 29% earth and 65% of its households in houses of several dwellings, and the North and Far North live in saré compounds with earth walls and 40% thatch. Those shares are statistics, from 2007; no later table was opened. Roof forms, every colour and every window are not: no photograph could be viewed, and the cells for them are empty.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/CMR-regions.csv`](tables/CMR-regions.csv), [`tables/CMR-classes.csv`](tables/CMR-classes.csv), [`tables/CMR-sources.csv`](tables/CMR-sources.csv). Source ids such as `cmr-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `cmr-country`: Cameroon | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. The parts that differ most (cmr-1, cmr-2):

- **Douala** (about 3.8 million people, cmr-8): concrete or block walls 73.3%, planks 19.5%, carabote 6.7%; earth almost absent. 45.8% of households in houses of several dwellings. 33 unstructured quarters cover 692 ha (cmr-11).
- **Yaoundé** (about 3.8 million, cmr-9): concrete or block 61.9%, earth brick 13.7%, pisé 15.5%; 64.6% of households in houses of several dwellings.
- **The western grassfields** (West, North-West): single houses dominate (55.9% and 45.3%); the old square raffia-and-mud houses with tall thatched cones now serve as barns and stores, and new houses are of earth brick or concrete under sheet (cmr-7).
- **The North and Far North:** saré compounds house 64.2% and 51.7% of households; earth walls 85% and 75%; thatch roofs 42% and 39%. The domed Musgum houses of the Far North are now rare (cmr-6).

Climate classes (`Am`, `Af`, `Aw`, `Cwb`, `BSh`) are the compiler's, not from a source.

## National statistics

Households by type of dwelling, ECAM 3 household survey, 2007 (cmr-1; definitions in cmr-3):

| Type | Cameroon | Urban | Rural | Douala | Yaoundé | Survey class |
|---|---:|---:|---:|---:|---:|---|
| Single house (maison isolée) | 40.0% | 34.3% | 47.3% | 39.8% | 24.9% | `detached_house` |
| House of several dwellings | 35.4% | 44.2% | 24.3% | 45.8% | 64.6% | `terrace_row` |
| Compound of separate huts (concession, saré) | 20.3% | 14.9% | 27.1% | 7.4% | 4.0% | `detached_house` |
| Apartment building | 3.1% | 4.7% | 1.0% | 5.6% | 4.4% | `apartment` |
| Villa | 1.2% | 1.9% | 0.3% | 1.5% | 2.1% | `detached_house` |

Walls and roofs, ECAM 3, 2007 (cmr-2):

| Walls | Cameroon | Urban | Rural | Douala | Yaoundé | North | Far North |
|---|---:|---:|---:|---:|---:|---:|---:|
| Concrete, block, fired brick | 37.0% | 55.0% | 14.2% | 73.3% | 61.9% | 14.6% | 22.1% |
| Earth or simple brick | 40.4% | 27.6% | 56.7% | 0.2% | 13.7% | 64.4% | 49.6% |
| Pisé or packed earth | 10.7% | 5.6% | 17.1% | 0.1% | 15.5% | 20.2% | 25.8% |
| Planks | 6.2% | 7.3% | 4.8% | 19.5% | 7.1% | 0.0% | 0.1% |
| Carabote | 4.8% | 4.2% | 5.5% | 6.7% | 1.8% | 0.0% | 0.1% |
| Other (stone, mats) | 0.9% | 0.4% | 1.7% | 0.3% | 0.0% | 0.8% | 2.2% |
| **Roof: sheet or tile** | 83.9% | 95.2% | 69.6% | 94.0% | 94.1% | 56.5% | 56.1% |
| **Roof: thatch, leaves, mats** | 12.8% | 1.1% | 27.6% | 0.2% | 0.0% | 42.2% | 39.0% |
| **Roof: cement** | 2.4% | 3.6% | 0.9% | 5.7% | 5.9% | 0.9% | 0.7% |

- **A later and conflicting figure:** an AFD paper on ECAM 3 and ECAM 4 classes 41.8% of the urban population behind concrete, block or brick walls in 2007 and 26.3% in 2014, and 99% under sheet or tile (cmr-4). Its 2007 figure is well below the 55.0% of urban households above; the classes and denominators differ, and the 2014 figure is not used.
- **How the tables are used:** `detached_house` takes the national materials (no table by type); `terrace_row` the urban materials, since houses of several dwellings are mostly urban; `rural_farm` the rural shares. The survey counts households, not buildings, so `stock_share` is empty. Planks and carabote are counted as `timber_weatherboard`; mats are left out.

## `cmr-country`: the classes

- **`detached_house`**
  - Single houses, saré compounds and villas: 61.5% of households (cmr-1). One storey.
  - A maison isolée is a house of one block in its yard without the standing of a villa; a villa is a single house of durable materials with some standing; a saré is a group of separate buildings round a main one, housing one household (cmr-3).
- **`terrace_row`**
  - Houses of several dwellings: 35.4% of households, two in three in Yaoundé (cmr-1). Urban walls 55% block, 33% earth, 11.5% planks; roofs 95% sheet (cmr-2).
- **`apartment`**
  - 3.1% of households, 5.6% in Douala (cmr-1). The state company SIC, founded in 1952, builds rental estates; a programme of 10,000 social dwellings begun in 2009 has advanced slowly (a new start was made in December 2023), beside a component of 1,520 dwellings with Chinese cooperation and smaller programmes (cmr-5). No materials by type.
- **`shop_commercial`, `office`, `industrial`**
  - No description of shops. Bonanjo, the administrative district of Douala, has the higher buildings (cmr-8); Douala's industrial zones are Bonabéri and Bassa (cmr-8). About 0.2 million commercial and 0.1 million industrial buildings against 5.7 million residential in the exposure model (cmr-10). Rows empty.
- **`rural_farm`**
  - Rural dwellings: earth walls 74%, planks and carabote 10%, sheet roofs 70%, thatch 28% (cmr-2). The thatched grassfield cones survive as barns and stores (cmr-7). Outbuildings are in no statistics.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/CMR-sources.csv`](tables/CMR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| cmr-1 to cmr-3 | S, L | Gouetna Sandio, ISSEA thesis on ECAM 3 (2011): tables 3, 5, 6 and definitions | Types, walls, roofs: national, urban, rural, cities, regions |
| cmr-4 | S | Kobou and others for AFD (2021) | Urban wall and roof classes, 2007 and 2014 |
| cmr-5 | L | Mounpe Chare, Afrique contemporaine (2025) | Social housing programmes |
| cmr-6 to cmr-9 | L | Wikipedia: Musgum mud huts, Bamileke people, Douala, Yaoundé | Northern and grassfield houses; the two cities |
| cmr-10 | D | GEM exposure model, Cameroon | Building counts by use (modelled) |
| cmr-11 | L | Camer.be (2017) | Unstructured quarters of Douala |
| cmr-12 | Ph | Commons category: Buildings in Yaoundé | Where photographs were looked for |
| cmr-13, cmr-14 | Ph | Two Commons files (Franco237; SuSanA / Annie-Claude Pial) | Reference only |

- **Photographs:** two file pages were opened for their author and licence. The images could not be viewed, so nothing in the tables is read from them. None is copied. All texts are summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints.** No photograph could be viewed and no source gives them.
- **The statistics are from 2007,** read from a thesis that reproduces the survey's tables, not from the survey report. No census or later survey table of materials was opened.
- **Roof forms are judgement,** and so is the split of block walls into plastered and bare.
- **No eras. Shops, offices, towers, industry and farm outbuildings:** almost no description.
- **Fetches that failed** (not cited): a World Bank report on housing finance in Cameroon (server error); UN-Habitat's spatial profile of Douala III (over the size limit).
