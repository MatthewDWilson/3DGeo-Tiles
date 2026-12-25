# Mozambique (MOZ): ordinary building styles

Mozambique's ordinary building is a small one-storey house whose walls are sun-dried adobe, wattle and daub (pau-a-pique), cement block, burnt brick or reed, under grass thatch or zinc sheets. The household budget survey of 2022 weights 6.9 million households: walls of adobe 32%, cement block 21%, pau-a-pique 20%, burnt brick 16%, bamboo, reed and palm 9%; roofs of grass and palm 52%, zinc 44%, concrete slab, fibre cement and tile together under 4%. Since 2014/15 block and brick walls rose from 26% to 37% and zinc roofs from 35% to 44%. Towns are block and zinc (urban walls 48% block, roofs 70% zinc); the countryside is adobe, pau-a-pique and thatch. The cement cities of Maputo and Beira add Portuguese modernist blocks of flats and a few towers. Material shares rest on weighted survey tables; forms, colours and windows are judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 25-26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MOZ-regions.csv`](tables/MOZ-regions.csv), [`tables/MOZ-classes.csv`](tables/MOZ-classes.csv), [`tables/MOZ-sources.csv`](tables/MOZ-sources.csv). Source ids such as `moz-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `moz-country`: Mozambique | whole country | The same few house types occur from north to south; the provinces differ in their mix of wall material. | none | medium |

The survey is at country level. The parts that differ most (all moz-1):

- **Maputo city and province:** cement block on 88-93% of homes, zinc on 81-91%, concrete slab roofs on 7-14%; apartments.
- **The south (Inhambane, Gaza):** bamboo, reed and palm walls on 29-44% of homes, yet zinc roofs on 69-85%.
- **The centre:** burnt brick leads in Tete and Manica (44-51%); pau-a-pique in Sofala and Cabo Delgado (36-59%).
- **The north (Niassa, Nampula, Zambezia):** adobe on 46-62% and grass on 70-79% of roofs.
- **Climate:** Maputo, Beira and Nampula are `Aw` (moz-5 to moz-7).

## National statistics

Households by main wall and roof material, weighted, IOF 2022 (moz-1), with 2014/15 from moz-3:

| Wall | 2014/15 | 2022 | Urban | Rural |
|---|---:|---:|---:|---:|
| Adobe or adobe block | 39.5% | 32.1% | 20.3% | 38.1% |
| Cement block | 26.3% (with brick) | 21.2% | 47.6% | 7.8% |
| Burnt brick | | 16.1% | 14.9% | 16.8% |
| Pau-a-pique | 23.0% | 19.7% | 10.1% | 24.7% |
| Bamboo, reed, palm | 9.6% | 8.8% | 4.8% | 10.8% |
| Wood and zinc | 1.1% | 1.6% | 1.9% | 1.4% |

| Roof | 2014/15 | 2022 | Urban | Rural |
|---|---:|---:|---:|---:|
| Grass, thatch, palm | 60.2% | 52.4% | 21.3% | 68.2% |
| Zinc sheet | 35.0% | 44.2% | 70.4% | 30.8% |
| Concrete slab | 1.4% | 1.6% | 4.0% | 0.3% |
| Fibre cement | 2.7% | 1.5% | 3.4% | 0.5% |
| Tile | 0.3% | 0.3% | 0.6% | 0.1% |

- **Dwelling type** is not tabulated in the surveys read. The 2007 census, as reported, had huts (palhotas) at a little over two thirds of dwellings, mixed houses 17% and basic houses 11.4%; apartments mattered only in Maputo city, about 10% (moz-3).
- **Not counted anywhere read:** storeys, age, plaster, non-residential buildings.

## `detached_house`

- **Adobe house:** sun-dried blocks, commonest in the north; rectangular or square (moz-1, moz-3).
- **Pau-a-pique:** poles with stones and earth packed between, smeared with mud; under grass or macuti (palm) thatch (moz-3).
- **Block house:** cement-and-sand block, bare or plastered, under zinc; the urban house (moz-1, moz-11). Concrete-block houses were banned in the colonial suburbs of Lourenço Marques, where only reed and wood-and-zinc houses were tolerated; about 5% of structures were masonry in 1966 (moz-10).
- **Wood-and-zinc house:** a timber frame clad in zinc, about 6 m by 3.5 m because of the sheet size (moz-3, moz-11); 1.6% of homes today (moz-1).
- **Reed house:** the south's caniço; most people in the Makuti Town of the Island of Mozambique live in reed houses (moz-8).
- **Form by region:** round huts and rectangular one-room houses in the south, square and rectangular small houses per family member in the centre, many-roomed rectangular houses in the north (moz-3).

## `terrace_row`

- Rented rooms and colonial-era paired houses; not counted. Materials follow the urban block-and-zinc picture (moz-1, moz-11).

## `apartment`

- Modernist blocks of the 1950s-1970s in Maputo (Prometheus, Dragão, Leão que Ri; moz-9, moz-14) and Beira. About 10% of Maputo's dwellings in 2007 (moz-3).

## `shop_commercial`

- Not described by any source opened; 2.1% of the exposure model's buildings are commercial (moz-4).

## `office`

- The 19-storey Maputo Business Tower and a 22-storey hotel are named as the tallest (moz-5).

## `industrial`

- 0.8% of modelled buildings (moz-4). A Beira damage map lists warehouse-type buildings and many asbestos-cement roofs (moz-12).

## `rural_farm`

- Rural households: grass roofs 68%, zinc 31%; adobe 38%, pau-a-pique 25%, brick 17%, reed 11% (moz-1). Granaries and kitchens are not described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/MOZ-sources.csv`](tables/MOZ-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| moz-1, moz-2 | S | INE, IOF 2022 and IOF 2019/20 final reports | Weighted wall and roof shares, urban, rural, provinces |
| moz-3 | L | UN-Habitat, housing sector profile, 2018 | IOF 2014/15 by province, 2007 dwelling types, house types by zone |
| moz-4 | D | GEM global exposure model, Mozambique | Building counts by class and use |
| moz-5 to moz-9 | L | Wikipedia: Maputo, Beira, Nampula, Island of Mozambique, Pancho Guedes | Cities, climate, towers, modernist blocks |
| moz-10, moz-11 | L | Morton 2018; ArchDaily 2016 | Reed, wood-and-zinc and block houses of Maputo's suburbs |
| moz-12 | D | REACH, Beira damage map, 2019 | Warehouses and roof materials in one neighbourhood |
| moz-13 to moz-16 | Ph | Wikimedia Commons categories | Titles only |

- **Photographs:** none was viewed. **Texts:** all are summarised in the compiler's words.

## Gaps

- **The 2017 census** results brochure could not be opened (certificate error at the statistics office site); dwelling type comes only from the 2007 census as reported (moz-3).
- **Refused or failed:** the shelter cluster's building-back-safer guidance (bot check at the web archive); the Princeton record of the census brochure (redirect chain not followed further); the Portuguese Wikipedia page on the 33-storey building (404).
- **Judgement throughout:** roof forms and pitches, colours, windows, plastered against bare block, every row, flat, shop, office and industrial weight. Storeys and eras are not counted.
- **Vocabulary:** pau-a-pique and adobe are both `adobe`; reed, bamboo and palm walls have no class (`timber_weatherboard` stands in); palm (macuti) thatch is `thatch`.
