# Mongolia (MNG): ordinary building styles

Four in ten Mongolian households live in a ger, the round felt tent, which is not a building and is outside every class here. Of the rest, about two in five live in a house and three in five in a flat. The national household survey records the walls, facade and roof of every dwelling that is not a ger: walls of wood (35%), concrete (30%), block (18%) and brick (15%); facades of cement plaster (56%), brick (20%), wood (13%) and metal or plastic sheet (7%); roofs of metal (68%) or other sheet (27%). Houses stand on fenced plots in the ger districts of Ulaanbaatar and in aimag and soum centres; flats are in Soviet-period blocks of four to twelve storeys and in the blocks and towers built since 2000. Colours rest on one description and on judgement; no photograph could be viewed.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `mng-country`.

Data: [`tables/MNG-regions.csv`](tables/MNG-regions.csv), [`tables/MNG-classes.csv`](tables/MNG-classes.csv), [`tables/MNG-sources.csv`](tables/MNG-sources.csv). Source ids such as `mng-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Mongolia is surveyed as one region. A later split would start from these differences:

- **Ulaanbaatar's apartment districts and centre:** registered mid-rise and high-rise buildings are concentrated here (mng-9); all 20 buildings of 17 floors or more (mng-13).
- **Ulaanbaatar's ger districts:** 62% of the city's people, of whom 43% live in gers and the rest in self-built houses on plots behind two-metre wooden fences (mng-11, mng-10).
- **Darkhan, Erdenet and Baganuur:** towns built in the socialist period round blocks of flats (mng-12).
- **The herding countryside:** almost all gers; in 2010, 45.2% of all households and 32.7% of urban ones lived in gers (mng-8).

## National statistics

Household Socio-Economic Survey (HSES), National Statistics Office. The figures are unweighted sample cases, which the source warns are not population statistics; they are used as the best shares available.

| Dwelling, HSES 2024 (mng-1) | Households | Share | Survey class |
|---|---:|---:|---|
| Ger | 6,581 | 42.4% | – (tent) |
| House ("apartment" in the English label) | 3,289 | 21.2% | `detached_house` |
| Convenient single-family house | 184 | 1.2% | `detached_house` |
| Apartment ("separate apartment") | 5,246 | 33.8% | `apartment` |
| Dormitory, non-living quarters, other | 213 | 1.3% | – |

- **Reading the labels:** HSES 2017 lists detached house 20.3% and apartment 33.2% (mng-6); 2020 has the same pattern as 2024 (mng-5). The compiler takes code 2 as houses and code 4 as flats.
- **Outside walls, 2024 (mng-2; 8,882 non-ger dwellings):** wood, planks or logs 35.4%; concrete or cement 29.8%; block 18.1%; brick 15.1%; sandwich or OSB sheets 0.9%. In 2016: bricks 35.9%, wood 34.0%, cement 25.8% (mng-7).
- **Facade finish, 2024 (mng-3):** cement plaster 55.5%; plain brick 14.8%; wood 12.7%; facing brick 5.5%; metal sheet 4.2%; PVC sheet 2.9%; straw and clay 1.9%; stone sheet 0.8%.
- **Roof, 2024 (mng-4):** metal 61.8%; corrugated steel tile 6.4%; sheet such as slate or tiles 26.6%; wood 3.5%; bitumen 1.5%.
- **Ulaanbaatar building inventory (mng-9):** 32,550 registered buildings, gers excluded. Storeys: 27,454 of 1-3, 2,917 of 4-7, 1,873 of 8-15, 306 of 16 or more. Structure: timber 7,444, RC frame 2,924, masonry 1,887, precast 1,673, steel 292, unknown 17,883. Period (dated only): 406 before 1960, 2,099 in 1961-1990, 9,405 after 1990.
- **Why `stock_share` is of households:** no count of buildings by type for the country was found.

## Classes

- **`detached_house`** (22.4% of households)
  - **Walls and facade:** most wooden walls and most metal roofs belong to houses, since flats are in concrete, block or brick buildings; the table's split (render 45%, timber 28%, brick 20%) is the compiler's derivation from mng-2 and mng-3, not a published figure.
  - **Form:** one storey, small, on a fenced plot often beside a ger; built of wood, concrete or brick (mng-10, mng-11).
  - **Roof:** metal sheet in strong colours; one source describes the coloured roofs of a ger district (mng-14). The colours in the table are judgement.
- **`terrace_row`**: no source.
- **`apartment`** (33.8% of households)
  - Soviet-period blocks of four, five and nine storeys built quickly in the 1960s and 1970s; nine-storey and V-shaped twelve-storey blocks after 1974 (mng-12).
  - In Ulaanbaatar 1,673 registered buildings are precast and 2,179 of 8 storeys or more (mng-9).
  - Most dated buildings in the city are from after 1990 (mng-9).
- **`office`**: 20 towers of 17 to 55 floors since 2009; few with a stated use (mng-13).
- **`shop_commercial`**, **`industrial`**: no source.
- **`rural_farm`**: herders live in gers (mng-8); no source opened describes winter shelters or corrals.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| mng-1 to mng-4 | S | NSO, HSES 2024: dwelling type, walls, facade, roof | Shares of houses and flats; materials |
| mng-5 to mng-7 | S | NSO, HSES 2020 and 2017 dwelling type; HSES 2016 walls | Reading the labels; earlier walls |
| mng-8 | S | NSO, census 2010 main findings | Households in gers and in buildings |
| mng-9 | L | Tumurbaatar, Miura and Tsamba 2022 | Ulaanbaatar buildings by storeys, structure, period |
| mng-10 | L | World Bank blog 2009 | Ger districts; house materials |
| mng-11 to mng-13 | L | Wikipedia: Ger district, Mongolian architecture, tallest buildings | Ger districts; Soviet blocks; towers |
| mng-14 | Ph | Eternal Landscapes, ger district roofs | Coloured roofs; plot fences (page read) |
| mng-15 | Ph | Wikimedia Commons, Houses in Mongolia | Reference list; images not viewed |

## Gaps

- **Census 2020 housing tables:** not found; the presentation opened carried no figures.
- **Houses and flats are pooled** in the wall, facade and roof questions; the split by class is derived.
- **Roof form:** no statistic; gable against shed and flat is judgement.
- **Non-residential:** no count or description of shops, offices, warehouses or herders' shelters.
- **Colours:** one description of coloured roofs, no colours named; photographs read as pages only.
- **Sources that failed:** a guessed Commons category for Ulaanbaatar ger districts (404); a news site link (redirect to a home page, not followed).
- **Köppen classes** are the compiler's, not from a source.
