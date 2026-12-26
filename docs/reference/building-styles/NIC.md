# Nicaragua (NIC): ordinary building styles

Nicaragua is a country of one-storey houses under corrugated zinc. In 2022 houses were 99.0% of dwellings and zinc covered 94.7% of roofs, clay or cement tile 4.0% (nic-2). Walls were concrete block on 42.4% of dwellings, timber boards on 14.3%, fired brick 10.8%, quarry stone (piedra cantera) 10.3%, adobe or taquezal 8.4% and the half-and-half minifalda (masonry below, boards above) 6.2% (nic-2). Town and country differ sharply: in the 2005 census, 65.7% of urban walls were concrete or block against 24.3% of rural ones, and 40.2% of rural walls were wood (nic-1). Material shares below are statistics; forms, colours and windows are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/NIC-regions.csv`](tables/NIC-regions.csv), [`tables/NIC-classes.csv`](tables/NIC-classes.csv), [`tables/NIC-sources.csv`](tables/NIC-sources.csv). Source ids such as `nic-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `nic-country`, the whole country. The parts that differ most from the national row:

- **Managua.** 80.3% of walls concrete or block and 8.8% wood in 2005 (nic-1). The 1972 earthquake destroyed 90% of the centre and the city grew outward (nic-11); minifalda houses are often built side by side (nic-7). Climate Aw.
- **The Pacific colonial towns** (León, Granada, Masaya). Adobe, taquezal and albardeado houses of the colonial period, many still lived in (nic-10, nic-12, nic-13). León had 26.1% brick walls in 2005 (nic-1).
- **The northern hills.** One-storey adobe houses, mainly near the Honduran border (nic-8).
- **The rural centre and the Caribbean side.** Timber; Bluefields is Af (nic-14) and its waterfront houses are timber (nic-17).

## National statistics

| | 2005 census (nic-1) | 2022 survey (nic-2) |
|---|---:|---:|
| Occupied dwellings | 978,335 | |
| Houses | | 99.0% |
| Walls: concrete or block | 47.9% | 42.4% |
| Walls: wood | 23.9% | 14.3% |
| Walls: brick | 9.5% | 10.8% |
| Walls: quarry stone | (in concrete or other) | 10.3% |
| Walls: adobe or taquezal | 8.7% | 8.4% |
| Walls: concrete and wood (minifalda) | (in other) | 6.2% (about 7% in 2005, nic-7) |
| Walls: zinc sheet | (in other) | 3.5% |
| Walls: plant material | 3.1% | |
| Roof: zinc | | 94.7% (93.6% in 2021) |
| Roof: clay or cement tile | | 4.0% |
| Roof: fibre-cement sheet | | 0.9% |
| Floor: earth | | 25.2% |

- **Urban and rural, 2005** (nic-1): urban walls concrete 65.7%, wood 11.7%, brick 10.2%, adobe 4.8%; rural walls wood 40.2%, concrete 24.3%, adobe 14.0%, brick 8.6%, plant material 6.5%.
- **Households by income** (377,381 households, area not stated; nic-3): zinc roofs 89.8%; block walls rise from 40.8% in the poorest fifth to 81.8% in the richest, wood falls from 18.6% to 2.4%.
- **The 2005 living-standards sample** (unweighted, rural oversampled; nic-4, nic-5): zinc 77.6% and tile 13.3% of roofs, straw or palm 3.7%; wood 34.3% of walls. Tile has nearly gone since.
- **Use in the tables:** the house row takes the 2022 shares with minifalda counted as boards; the farm row takes the rural column of 2005.

## `detached_house`

- **Block or brick house.** One storey of block, brick or quarry stone, rendered or bare, under zinc; block is the wall of the better-off (nic-3).
- **Minifalda.** Masonry to about a metre, vertical boards above; one storey on a 6 x 6 m module, storey 2.2 to 3.5 m, small windows (about 0.4 m) in the timber part, gable or mono-pitch roof of tile, zinc or asbestos sheet; introduced after 1972; about 7% of dwellings in 2005, falling (nic-7).
- **Timber house.** 14.3% of all dwellings (nic-2), commoner in the country and on the Caribbean side (nic-1, nic-17).
- **Not known:** how much block and brick is rendered; colours; roof forms.

## `terrace_row`

- No row-house count: the survey's "casa" covers all houses. Minifalda houses are built continuously in Managua (nic-7). Colonial houses of León and Granada in adobe and taquezal (nic-10); Granada was largely burned in the 1850s (nic-13).

## `apartment`

- Flats are under 1% of dwellings (houses 99.0%, nic-2). The look is judgement.

## `shop_commercial`, `office`, `industrial`

- No source opened describes shops, offices, tall buildings or the free-zone parks. These rows are judgement.

## `rural_farm`

- Rural walls in 2005: wood 40.2%, block 24.3%, adobe 14.0%, brick 8.6% (nic-1). The adobe house: one storey, 4 to 9 m by 2.8 to 4 m, often no window, sheet or tile on timber rafters (nic-8). Barns are not described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in `tables/NIC-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| nic-1 | S | UN Demographic Yearbook housing table 12 (census 2005) | Walls by area |
| nic-2 | S | INIDE housing report 2021-2022 | Types, walls, roofs, floors |
| nic-3 | S | Banco Central table of households by income | Walls and roofs by income |
| nic-4, nic-5 | D | EMNV 2005 wall and roof variables | 2005 sample |
| nic-6 | L | Habitat for Humanity, social housing 2008 | Quality, urbanisation |
| nic-7, nic-8 | L | World Housing Encyclopedia 148 and 137 | Minifalda, adobe |
| nic-9, nic-10 | L | Weissenböck 2015; Estrada Castillo 2021 | Taquezal, colonial systems |
| nic-11 to nic-14 | L | Wikipedia: Managua, León, Granada, Bluefields | Setting, climate |
| nic-15 to nic-19 | Ph | One Commons category and four file pages | Reference; images not viewed |

Photographs: four file pages were read for author, licence and caption (Oliverhenriquez, CC BY 3.0; Danbob wind, public domain; Osopolar and Gartuz, GFDL or CC BY-SA 3.0). The images were not viewed. Nothing is copied.

## Gaps

- **Roofs by area and walls by department** for 2022 were not found; the 2005 census roof table was not found.
- **No statistics on storeys or building age;** `stock_share` and `eras` are empty.
- **Rendered against bare walls** is not recorded.
- **Shops, offices, towers and industry** have no evidence: the free-zone reports (La Prensa, The Logistics World) and Skyscraper Center pages were refused (403) or members-only.
- **Fetches that failed** (not cited): the INIDE household module of 2017 on esmap.org (403); a CEPAL repository paper (403); the World Housing Encyclopedia Nicaragua category page (404); Vianica and Wikivoyage pages on Bluefields (404, no content).
