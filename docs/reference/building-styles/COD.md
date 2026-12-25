# Democratic Republic of the Congo (COD): ordinary building styles

The ordinary building of the Democratic Republic of the Congo is a one-storey traditional house of earth: in the 2024 household survey two households in three (66.9%) lived in one, and walls were pisé (earth on a pole frame) for 29.1% and adobe brick for 28.1%, against fired brick 14.1%, concrete or cement block 12.0% and wood or planks 11.0%. Roofs were thatch for 47.5% of households and sheet metal for 47.8% (a quarter of that salvaged sheet). The towns are different: in Kinshasa 64% of walls are concrete or block, 89% of roofs are sheet and none is thatch, and a third of households rent rooms or studios on shared plots (parcelles). Modern houses on a parcelle are 16.7% of households nationally and 52.3% in Kinshasa; apartments 0.7% and 3.0%. Those shares are statistics. Roof forms, every colour and every window are not: no photograph could be viewed, and the cells for them are empty.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/COD-regions.csv`](tables/COD-regions.csv), [`tables/COD-classes.csv`](tables/COD-classes.csv), [`tables/COD-sources.csv`](tables/COD-sources.csv). Source ids such as `cod-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `cod-country`: Democratic Republic of the Congo | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. The parts that differ most:

- **Kinshasa** (about 18.5 million people, cod-7): cement block walls, sheet roofs, rooms and studios on parcelles (cod-1). Fired brick gave way to cement block after the city's brickworks failed in the early 1990s (cod-3). The colonial Office des Cités Africaines built over 40,000 homes by 1959, including two-storey houses and the first blocks of flats in Matete, Bandalungwa and Lemba; Kasa-Vubu and Ngiri-Ngiri have twin houses and single-level rows (cod-7).
- **The other towns:** fired brick 33.9% and adobe 27.4% of walls, thatch on 14.4% of roofs (cod-1). Lubumbashi has a colonial grid of 1910 and the cités of Kenia, Katuba and Ruashi (cod-8).
- **The countryside:** pisé 39.3% and adobe 32.6% of walls, thatch 66.2% of roofs (cod-1). Around Kinshasa, Kongo Central is adobe (47%) and fired brick (30%) (cod-3).
- **The Kivus:** adobe and wattle-and-daub houses under thatch or sheet in Masisi and Rutshuru (cod-4); close-packed plank houses in Goma (cod-5). Katanga's brick and Kasai's earth towns were not looked at further.

Climate classes (`Af`, `Am`, `Aw`, `Cwb`) are the compiler's, not from a source.

## National statistics

Households by type of dwelling, ECVM household survey 2024 (cod-1, table 7-1):

| Type | DR Congo | Kinshasa | Other towns | Rural | Survey class |
|---|---:|---:|---:|---:|---|
| Traditional single house | 66.9% | 8.3% | 42.4% | 85.8% | `detached_house` |
| Modern house in a parcelle | 16.7% | 52.3% | 33.9% | 4.6% | `detached_house` |
| Studio | 5.1% | 16.8% | 5.3% | 2.5% | `terrace_row` |
| Rooms without outbuildings | 4.8% | 12.1% | 6.2% | 2.9% | `terrace_row` |
| Row house (ONL type) | 2.5% | 3.7% | 6.8% | 1.3% | `terrace_row` |
| Apartment | 0.7% | 3.0% | 1.4% | 0.1% | `apartment` |
| Villa | 0.1% | 0.2% | 0.1% | 0.0% | `detached_house` |
| Other | 3.1% | 3.5% | 3.9% | 2.8% | – |

Walls and roofs (cod-1, table 7-2):

| Walls | DR Congo | Kinshasa | Urban | Rural | | Roof | DR Congo | Kinshasa | Urban | Rural |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|---:|
| Pisé | 29.1% | 1.2% | 7.4% | 39.3% | | Thatch | 47.5% | – | 7.5% | 66.2% |
| Adobe brick | 28.1% | 8.4% | 18.3% | 32.6% | | Galvanised sheet | 36.1% | 72.1% | 66.5% | 22.0% |
| Fired brick, stabilised block | 14.1% | 10.0% | 22.5% | 10.1% | | Salvaged sheet | 11.7% | 16.5% | 17.4% | 9.0% |
| Concrete, cement block | 12.0% | 64.1% | 34.8% | 1.4% | | Concrete slab | 1.0% | 5.5% | 2.9% | 0.1% |
| Wood, planks | 11.0% | 3.6% | 9.1% | 11.8% | | Tile | 0.9% | 1.3% | 2.3% | 0.3% |
| Plants, mats | 3.0% | 0.1% | 0.8% | 4.1% | | Fibre-cement (éternit) | 0.6% | 3.5% | 1.8% | 0.1% |
| Sheet metal | 2.4% | 12.4% | 6.8% | 0.5% | | Slate, tarpaulin, other | 2.0% | 1.2% | 1.5% | 2.3% |
| Other | 0.2% | 0.3% | 0.3% | 0.1% | | | | | | |

- **Kinshasa over twenty years:** in the 1-2-3 survey of 2004 cement block made 81.8% of walls, galvanised sheet 78.8% of roofs, salvaged sheet 8.3% and fibre-cement 8.1% (14.7% in the planned quarters); 77.9% of households lived in houses on a parcelle (cod-2). A table from a UNDP profile of about 2009 gives block 83.1%, fired brick 6.5%, adobe 5.4% (cod-3).
- **How the tables are used:** `detached_house` takes the national materials (it holds 84% of households); `terrace_row` the urban materials; `rural_farm` the rural shares. The survey counts households, not buildings, so `stock_share` is empty. Pisé and adobe are both `adobe`; wood is `timber_weatherboard`; plants and mats are left out; sheet-metal walls are `metal_cladding`.

## `cod-country`: the classes

- **`detached_house`**
  - Traditional houses, modern houses on parcelles and villas: 83.7% of households (cod-1). One storey.
  - Walls 57% earth, 14% fired brick, 12% block; roofs half thatch, half sheet (cod-1). Villas are rare (0.1%).
- **`terrace_row`**
  - Studios, rooms without outbuildings and ONL row houses: 12.4% of households, 32.6% in Kinshasa (cod-1). Urban walls: block 35%, fired brick 23%, earth 26%; roofs 84% sheet.
- **`apartment`**
  - 0.7% of households, 3.0% in Kinshasa (cod-1). The first blocks of flats were the colonial estates of Bandalungwa, Matete and Lemba, 1954-1960 (cod-7). No materials by type.
- **`shop_commercial`, `office`, `industrial`**
  - No description found. Gombe, the colonial centre, holds Kinshasa's offices (cod-7); Lubumbashi has copper smelting, brick making and textiles (cod-8). About 0.4 million commercial and 0.1 million industrial buildings against 22.8 million residential in the exposure model (cod-6). Rows empty.
- **`rural_farm`**
  - Rural dwellings: 85.8% traditional houses, pisé and adobe 72% of walls, thatch 66% of roofs (cod-1). Outbuildings are in no statistics.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/COD-sources.csv`](tables/COD-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| cod-1 | S | INS RDC, ECVM 2024 final report | Types, walls, roofs: Kinshasa, other towns, urban, rural, national |
| cod-2 | S | Otchia Samen, UNIKIN thesis on the 1-2-3 survey of 2004 (2006) | Kinshasa walls, roofs, types, 2004 |
| cod-3 | L | Mango-Itulamya, Liège doctoral thesis (2019) | Cement block in Kinshasa; Kinshasa and Kongo Central walls |
| cod-4 | L | UN-Habitat, housing reconstruction in eastern DRC (2016) | Houses of Masisi and Rutshuru |
| cod-5 | L | Radio Okapi via AllAfrica (2026) | Plank-house quarters of Goma |
| cod-6 | D | GEM exposure model, DR Congo | Building counts by use (modelled) |
| cod-7, cod-8 | L | Wikipedia: Kinshasa, Lubumbashi | Colonial estates, districts, industry |
| cod-9 to cod-11 | Ph | Commons categories: Buildings in Kinshasa, Shops in Kinshasa, Buildings in Lubumbashi | Where photographs were looked for |
| cod-12, cod-13 | Ph | Two Commons files (Antoine Moens de Hase; Lizzywol) | Reference only |

- **Photographs:** two file pages were opened for their author and licence. The images could not be viewed, so nothing in the tables is read from them. None is copied. All texts are summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints.** No photograph could be viewed and no source gives them.
- **No regional table but Kinshasa:** the survey report gives Kinshasa, other towns and the countryside; Katanga, Kasai and the Kivus are described only in words, and only the Kivus at that.
- **Roof forms are judgement,** and so is the split of block walls into plastered and bare.
- **No eras. Shops, offices, towers, industry and farm outbuildings:** no description.
- **Fetches that failed** (not cited): a shelter-cluster catalogue of local construction in the DRC (archive bot check); the Wikipedia page for the Limete interchange tower (404).
