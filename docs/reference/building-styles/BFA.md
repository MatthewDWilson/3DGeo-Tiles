# Burkina Faso (BFA): ordinary building styles

Burkina Faso's ordinary building is a one-storey house under a sheet-metal roof. In the 2019 census four households in five had a sheet roof (80.4%); 8.6% had a flat earth roof, 6.8% thatch and 1.3% concrete. Walls were banco (earth) for 53.4% of households, cement (dur) for 26.9% and semi-dur (earth rendered with cement) for 16.9%. Three households in four (76.3%) lived in a simple single house, one in ten (10.4%) in a building of several dwellings (rows of rented rooms), 7.0% in a hut, 4.2% in a villa and 0.6% in an apartment block. The towns differ: in Ouagadougou 59% of walls are cement and 19% banco, in Bobo-Dioulasso 71% and 6%, and urban roofs are 94% sheet. Those shares are statistics. Roof forms, every colour and every window are not: no photograph could be viewed for this page, and the cells for them are empty.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/BFA-regions.csv`](tables/BFA-regions.csv), [`tables/BFA-classes.csv`](tables/BFA-classes.csv), [`tables/BFA-sources.csv`](tables/BFA-sources.csv). Source ids such as `bfa-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `bfa-country`: Burkina Faso | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. The parts that differ most:

- **Ouagadougou** (2.4 million people in 2019, bfa-5): cement walls 59.0%, banco 18.8%; 15.4% of households in villas and 15.5% in rows of rooms; 27.1% live in unplanned (non-loti) areas (bfa-1).
- **Bobo-Dioulasso** (0.9 million in 2019, bfa-6): cement walls 71.3%, banco 6.3%; 27.0% of households in rows of rooms (bfa-1).
- **The countryside:** banco walls 68.5%, earth roofs 12.1% and thatch 9.7%, huts 10.0% of households (bfa-1). Some small eastern towns are still 70% banco (Gayéri, Pama).
- **The south:** the flat-roofed earth compounds of the Lobi round Gaoua (bfa-8) and the painted earth houses of the Kassena round Tiébélé (bfa-9, bfa-10). The Sahelian north was not looked at.

Climate classes (`BSh`, `Aw`) are the compiler's, not from a source.

## National statistics

Households by type of dwelling, census of 2019 (bfa-1, tables VI.15 and VI.23):

| Type | Burkina Faso | Urban | Rural | Ouagadougou | Bobo-Dioulasso | Survey class |
|---|---:|---:|---:|---:|---:|---|
| Simple single house | 76.3% | 68.4% | 79.7% | 67.3% | 59.1% | `detached_house` |
| Building of several dwellings (not a block) | 10.4% | 18.0% | 7.0% | 15.5% | 27.0% | `terrace_row` |
| Hut (case) | 7.0% | 0.4% | 10.0% | 0.0% | 0.0% | `detached_house` |
| Villa | 4.2% | 11.2% | 1.1% | 15.4% | 11.4% | `detached_house` |
| Apartment block | 0.6% | 1.4% | 0.3% | 1.3% | 2.0% | `apartment` |
| Tent, other | 1.5% | 0.6% | 1.9% | 0.5% | 0.5% | – |

Walls and roofs (bfa-1, tables VI.11, VI.12 and VII.42):

| Walls | Burkina Faso | Urban | Rural | Ouaga | Bobo | | Roof | Burkina Faso | Urban | Rural | Ouaga | Bobo |
|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| Banco | 53.4% | 20.5% | 68.5% | 18.8% | 6.3% | | Sheet metal | 80.4% | 93.9% | 74.3% | 93.7% | 93.7% |
| Cement (dur) | 26.9% | 57.5% | 12.9% | 59.0% | 71.3% | | Earth | 8.6% | 1.0% | 12.1% | 0.2% | 0.2% |
| Semi-dur | 16.9% | 21.4% | 14.8% | 21.5% | 21.8% | | Thatch | 6.8% | 0.4% | 9.7% | 0.0% | 0.0% |
| Straw, tarpaulin | 1.7% | 0.1% | 2.4% | 0.0% | 0.0% | | Concrete | 1.3% | 3.6% | 0.2% | 4.8% | 5.1% |
| Other | 1.1% | 0.5% | 1.4% | 0.4% | 0.3% | | Tile, tarpaulin, other | 2.9% | 1.1% | 3.7% | 1.3% | 1.0% |

- **What 'dur' means:** concrete, concrete block or cut stone (bfa-2); semi-dur is earth brick rendered with cement on a durable footing (bfa-4). Only 5.1% of people live in a dwelling with durable walls, a tiled floor and a sheet, concrete or tile roof (bfa-2).
- **Towns:** the census tables some fifty towns; among them cement walls run as low as 13% (Toma) and as high as 72% (Tenkodogo), sheet roofs as low as 70% (Gayéri, where 25% is thatch) and up to 98% (bfa-1, VI.18, VI.20).
- **The earth roof** is labelled 'terre battue' (packed earth) in table VI.12 and 'terre cuite' in VII.42 with the same shares; it is read here as a flat earth roof.
- **How the tables are used:** `detached_house` takes the national materials (no table by type); `terrace_row` the urban materials, since rows of rooms are an urban type; `rural_farm` the rural shares. The census counts households, not buildings, so `stock_share` is empty. Earth roofs have no word in the vocabulary and are counted as `concrete_slab` (a flat terrace); straw walls have none either and are left out.

## `bfa-country`: the classes

- **`detached_house`**
  - Simple single houses, huts and villas: 87.5% of households (bfa-1). One storey.
  - A state estate shows the formal villa: the Cité An III in Ouagadougou has 207 one-storey villas of about 73 to 94 m2 on plots of about 300 m2, block walls with a sprayed render, aluminium sheet roofs on steel purlins and metal louvred windows behind 1.4 m block walls; owners later raised the walls, added kitchens and annexes in half the yards and a floor in 3% (bfa-4).
  - Before renewal the quarter held banco houses with earth roofs, banco houses under sheet, and semi-dur houses (bfa-4).
- **`terrace_row`**
  - Buildings of several dwellings: 10.4% of households, 18.0% in towns, 27.0% in Bobo-Dioulasso (bfa-1). Materials are the urban ones: 79% cement or semi-dur walls, 94% sheet roofs.
- **`apartment`**
  - 0.6% of households. The Cité An III has 23 two-storey blocks of four flats with shops below (bfa-4). No materials by type.
- **`shop_commercial`, `office`, `industrial`**
  - No description found. About 0.2 million commercial and 0.1 million industrial buildings against 4.1 million residential in the exposure model (bfa-3); industrial areas of Kossodo and Gounghin (bfa-5). Rows empty.
- **`rural_farm`**
  - Rural dwellings: banco 68.5%, sheet roofs 74.3%, earth roofs 12.1%, thatch 9.7% (bfa-1).
  - The Lobi soukala: one-storey rectangular or polygonal earth compounds with a broad flat roof terrace reached by a notched ladder (bfa-8). Kassena houses: square for families, round for bachelors, figure-eight for grandparents, earth on timber roofs, walls painted by women in red, black and white (bfa-10).

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/BFA-sources.csv`](tables/BFA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| bfa-1 | S | INSD, 5th census (2019), volume of statistical tables | Types, walls, roofs: national, urban, rural, 50 towns |
| bfa-2 | S | INSD, 5th census: spatial disparities in housing quality | Wall and roof summary; what counts as durable |
| bfa-3 | D | GEM exposure model, Burkina Faso | Building counts by use (modelled) |
| bfa-4 | L | Master's thesis on the Cité An III, Ouagadougou (2008) | Estate villas and blocks, their materials and changes |
| bfa-5 to bfa-9 | L | Wikipedia: Ouagadougou, Bobo-Dioulasso, Sudano-Sahelian architecture, Lobi people, Tiébélé | Population, industry, earth building |
| bfa-10 | L | Field Study of the World, Kassena architecture (2018) | Kassena house forms and painting |
| bfa-11, bfa-12 | Ph | Commons categories: Buildings in Ouagadougou, Architecture of Burkina Faso | Where photographs were looked for |
| bfa-13 | Ph | A Commons file (Syced) | Reference only |

- **Photographs:** one file page was opened for its author and licence. The image could not be viewed, so nothing in the tables is read from it. None is copied. All texts are summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints**, except the Cité An III villas. No photograph could be viewed.
- **Roof forms are judgement:** the census gives the material only. How many sheet roofs hide behind a parapet is not known.
- **No materials by type of dwelling;** the national, urban and rural shares stand in.
- **No eras:** no source gives construction periods. **Shops, offices, towers, industry and farm outbuildings:** no description.
- **Fetches that failed** (not cited): IRD papers on Ouagadougou housing and the célibatorium (the server asks for a VPN). No source on the célibatorium itself was opened, so the word is not used in the tables.
