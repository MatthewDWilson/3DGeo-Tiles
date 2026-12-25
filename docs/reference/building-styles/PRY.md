# Paraguay (PRY): ordinary building styles

Paraguay is a country of one-storey brick houses. In the national MICS sample of 2016, 67.5% of households had brick walls and about a quarter timber (planks 19.5%, reused wood 4.9%); roofs were ceramic tile on 47.3%, metal sheet on 30.1%, fibre-cement on 13.8%, straw or palm on 4.0% and concrete slab on 3.8% (pry-1, pry-2). The household survey shows brick walls rising from 52% in 2002 to 74% in 2015 and wood falling from 41% to 25% (pry-4). Houses and ranchos were 92.7% of occupied dwellings in the 2022 census and flats 2.5% (pry-5). The rural house is the culata yobái: rooms either side of an open central space, with galleries in front and behind or all round (pry-9). Material shares below are statistics; forms, colours and windows are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/PRY-regions.csv`](tables/PRY-regions.csv), [`tables/PRY-classes.csv`](tables/PRY-classes.csv), [`tables/PRY-sources.csv`](tables/PRY-sources.csv). Source ids such as `pry-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `pry-country`, the whole country. The parts that differ most from the national row:

- **Greater Asunción and Central.** Brick, the flats and all but a few of the 22 towers of 100 m or more (pry-12, pry-14); 1940s chalets in the older districts (pry-10); 28% of maquila firms in Central and 9% in the capital (pry-8). Climate Cfa (pry-12).
- **The eastern belt** (Caaguazú, San Pedro, Alto Paraná). Timber and earth floors more common; sheet and fibre-cement on 57% of roofs in Caaguazú and San Pedro in 2015 (pry-4); Ciudad del Este, with 47% of maquila firms (pry-8, pry-13).
- **The Chaco.** Mennonite colonies such as Loma Plata (pry-16); no statistics opened describe it.

## National statistics

| | Value | Source |
|---|---:|---|
| Dwellings, census 2022 | 1,749,336 | pry-5 |
| Houses or ranchos; flats (occupied, 2022) | 92.7%; 2.5% | pry-5 |
| Walls: brick | 67.5% (MICS 2016); 74% (EPH 2015) | pry-1, pry-4 |
| Walls: timber | 24.4% (MICS 2016); 25% (EPH 2015) | pry-1, pry-4 |
| Walls: rendered adobe; palm trunk; cement block | 3.1%; 2.4%; 0.7% | pry-1 |
| Roof: ceramic tile | 47.3% | pry-2 |
| Roof: metal sheet | 30.1% | pry-2 |
| Roof: fibre-cement | 13.8% | pry-2 |
| Roof: straw or palm; concrete slab | 4.0%; 3.8% | pry-2 |
| Floor: earth | 15.7% (MICS 2016); 10% (EPH 2015) | pry-3, pry-4 |
| Owned; rented | 82.4%; 9.2% | pry-6 |
| Dwellings in qualitative deficit, 2022 | 1,008,534 | pry-7 |

- **Caveat:** the MICS shares are unweighted case counts of a national sample of 7,313 households; they agree with the household survey of 2015. The 2022 census tables of materials could not be opened (the INE server did not answer, the open-data portal was down).
- **Use in the tables:** the house row takes the MICS shares; how much brick is rendered is judgement.

## `detached_house`

- **Brick house under tile.** One storey of solid brick, bare or rendered, under clay tile, the commonest house by the statistics (pry-1, pry-2, pry-4).
- **Brick house under sheet or fibre-cement.** Sheet and fibre-cement together cover 44% of roofs, more in the east (pry-2, pry-4).
- **Timber house.** A quarter of dwellings (pry-1, pry-4).
- **The gallery.** The culata yobái and town houses keep front galleries; the gallery all round (korredor jere) is the prized form (pry-9).

## `terrace_row`

- No count. One-storey chalets of the 1940s with small gardens and a low front wall in Asunción (pry-10); 19th-century masonry houses (pry-11).

## `apartment`

- Flats are 2.5% of occupied dwellings, up from 1% in 1992 (pry-5); new residential towers in Asunción (pry-12).

## `shop_commercial`

- Ciudad del Este's commercial centre and malls (pry-13). Otherwise judgement.

## `office`

- 22 completed buildings of 100 m or more with 22 to 44 floors, built 1993-2025, almost all in Asunción; the tallest 172 m (pry-14).

## `industrial`

- Over 300 maquila companies in 2024: Alto Paraná 47%, Central 28%, Capital 9%, Amambay 6% (pry-8). The halls are not described.

## `rural_farm`

- The culata yobái: walls once of earth on posts, later adobe and brick; thatch or palm roofs; still built (pry-9). Wood and rustic roofs fall nationally (pry-4). Farm sheds and silos are not described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in `tables/PRY-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| pry-1 to pry-3 | D | MICS 2016 wall, roof and floor variables | Material shares |
| pry-4 | S | ABC Color report of the household survey 2002-2015 | Trend, regions |
| pry-5 to pry-7 | S | Press reports of the 2022 census | Types, tenure, deficit |
| pry-8 | S | La Nación report of MIC maquila data | Industry |
| pry-9 to pry-11 | L | Culata yobái; chalets of Asunción; Paraguayan architecture | House types |
| pry-12 to pry-14 | L | Wikipedia: Asunción, Ciudad del Este, tallest buildings | Setting, towers |
| pry-15 to pry-17 | Ph | One Commons category and two file pages | Reference; images not viewed |

Photographs: two file pages were read for author, licence and caption (Cmasi, CC BY-SA 4.0). The images were not viewed. Nothing is copied.

## Gaps

- **The 2022 census material tables** were not reached (INE server timeout, datos.gov.py under maintenance); the MICS shares are unweighted.
- **No storeys, building age or urban and rural split;** `stock_share` and `eras` are empty.
- **Rendered against facing brick** is not recorded.
- **Row houses, duplexes, shops and farm buildings** have no evidence.
- **Fetches that failed** (not cited): the IDB study of the housing value chain (403); the INE time-use survey catalogue (timeout); a FADU paper on earth building (host not found); the MITIC copy of the EPH 2016 results (host not found); a MarketData report of the indigenous census (405).
