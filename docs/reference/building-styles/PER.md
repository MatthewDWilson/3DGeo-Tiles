# Peru (PER): ordinary building styles

Peru builds in two materials. On the rainless coast and in every city the ordinary house is fired brick between concrete columns under a flat concrete roof, built a floor at a time over twenty or thirty years and often left unrendered, with the columns standing above the roof for the next floor. In the highland countryside it is adobe under corrugated sheet or clay tile. The 2017 census found brick or cement block in 55.8% of occupied dwellings and adobe or rammed earth in 27.9%; concrete on 42.8% of roofs and sheet on 39.2%. Independent houses are 86.7% of dwellings and flats in buildings 8.1%, a quarter of Lima's. In the Amazon lowlands houses are timber. Shares of wall finish, roof form, colour and windows below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/PER-regions.csv`](tables/PER-regions.csv), [`tables/PER-classes.csv`](tables/PER-classes.csv), [`tables/PER-sources.csv`](tables/PER-sources.csv). Source ids such as `per-3` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `per-country`, the whole country. A later split into coast, highlands and Amazon lowlands is the obvious next step; the census tables by department would carry it. The parts that differ most from the national row:

- **Lima, Callao and the desert coast.** It almost never rains (Lima 16 mm a year, per-17), so roofs are flat. In Lima province 85.6% of walls are brick or block and 74.3% of roofs concrete; Arequipa, Tacna and Ica are close behind (per-1, per-2). Ica keeps flat roofs of cane and mats under mud (58,493 dwellings, per-1).
- **The highlands.** Adobe or rammed earth is the wall of 82.4% of dwellings in Huancavelica, 76.1% in Apurímac, 70.3% in Cajamarca and 67.3% in Cusco (per-1). Roofs are sheet or tile: tile covers 37% of dwellings in Cusco and Huancavelica, and thatch 16% in Puno (per-1).
- **The Amazon lowlands.** Timber is the wall of 72.0% of dwellings in Ucayali and 59.9% in Loreto; sheet covers about three roofs in four and palm thatch one in six in Loreto (per-1). Iquitos has stilt houses and huts (per-19).
- **Arequipa.** Old buildings are of white volcanic stone, sillar (per-16), but stone laid in mortar is only 0.6% of the country's walls (per-1).

## National statistics

Dwelling type, census of 2017, all private dwellings (per-1):

| Type | 2007 | 2017 | Urban 2017 | Rural 2017 |
|---|---:|---:|---:|---:|
| Independent house | 85.6% | 86.7% | 84.1% | 93.8% |
| Flat in a building | 5.0% | 8.1% | 11.2% | 0.0% |
| House in a shared court (quinta, vecindad) | 3.3% | 2.1% | 2.8% | 0.1% |
| Hut or cabin | 4.4% | 1.6% | – | 6.0% |
| Improvised dwelling | 1.5% | 1.3% | | |

Wall and roof material, occupied dwellings with people present, census of 2017 (per-1, per-2):

| Walls | 1993 | 2007 | 2017 | Urban | Rural |
|---|---:|---:|---:|---:|---:|
| Brick or cement block | 35.7% | 46.7% | 55.8% | 70.6% | 8.0% |
| Adobe or rammed earth | 43.3% | 34.8% | 27.9% | 15.1% | 69.5% |
| Timber | 7.0% | 9.7% | 9.5% | 8.0% | 14.0% |
| Plywood, sheet, mats and other | 4.9% | 3.7% | 3.1% | | |
| Cane and mud (quincha) | 4.7% | 2.9% | 2.1% | | |
| Stone with mud | 3.1% | 1.7% | 1.0% | | |
| Stone or sillar in mortar | 1.2% | 0.5% | 0.6% | | |

| Roofs, 2017 | All | Urban | Rural |
|---|---:|---:|---:|
| Reinforced concrete | 42.8% | 55.1% | 3.2% |
| Corrugated sheet or fibre cement | 39.2% | 32.4% | 61.2% |
| Clay tile | 7.8% | 3.8% | 20.7% |
| Cane or mats under mud | 3.4% | 3.8% | 2.1% |
| Thatch or palm | 2.9% | 0.3% | 11.4% |
| Boards, plywood, mats, reeds | 3.9% | 4.6% | 1.4% |

- **Growth:** occupied dwellings rose from 4.43 million in 1993 to 6.40 million in 2007 and 7.70 million in 2017 (per-2). The era shares in the tables come from these counts and ignore rebuilding.
- **Lima's buildings by storeys** (40 districts surveyed, per-3): one 28.2%, two 45.8%, three 19.9%, four 3.8%, five 1.1%, six to ten 0.8%, eleven and over 0.3%. By material: masonry 82.9%, timber and mat shelters 8.3%, concrete 6.9%, adobe 1.1%.
- **Self-building** (43 cities, per-7): 71% of 6.6 million dwellings. 20% are still being built, 10% stopped, 17% finished and 24% precarious; 29% were built conventionally. Self-built houses have 1.5 to 1.9 storeys now and their owners intend 2.4 to 2.7.

## `detached_house`

- **The brick house.** Clay brick walls with concrete tie-columns and beams, two or three storeys, 10–15 m by 5–10 m, rectangular or L-shaped, storeys of 2.6–2.8 m, concrete floors and roof, sills at 0.8–1.0 m (per-4). Owners add floors later (per-4, per-10).
- **Finish.** Unfinished houses are found across Lima and other cities: bare brick, above all on side walls that a neighbour may build against, and columns left standing above the roof (per-9). Hollow tubular brick is common in self-built walls (per-8). The bare-against-rendered split in the table is judgement guided by per-7.
- **The adobe house.** One storey, about 9 by 8 m, walls 0.3–0.8 m thick and 3 m high in the highlands (4 m on the coast), a timber roof under sheet, tile or mud (per-6). Near Puno: one door and two small windows, separate rooms round a yard, straw roofs giving way to sheet (per-11).
- **Shelters.** Timber-panel and mat shelters are 8.3% of Lima's buildings, mostly high on the hillsides (per-3); improvised dwellings are 1.3% of the country's (per-1).
- **Timber houses** of the Amazon lowlands: walls and roofs from the census only (per-1); no description was found. **Subsidised houses** start at 35 m² on lots of 66 m² with a 5.5 m front (per-12).

## `terrace_row`

- Self-built districts are continuous streets of the brick house above, each on its own lot of 125–150 m² (per-7), built against the neighbours (per-4). Storeys follow the Lima survey: two is commonest, one and three are frequent, four or more are 6% (per-3).
- Urban walls are 70.6% brick or block and 15.1% adobe; urban roofs 55.1% concrete (per-1).
- Old-centre houses of adobe and quincha (cane lattice under mud and plaster, a coastal technique; per-15) and Arequipa's sillar houses (per-16) are a small part. Their shares are not known.

## `apartment`

- Flats in buildings more than doubled between 2007 and 2017, from 378,926 to 820,605; 635,388 of them are in Lima province (per-1).
- The usual block is confined masonry: four to six storeys, about 20 by 12 m, 2.7 m storeys, four to eight flats, three or four windows of 1–2 m on each long front (per-5).
- Among Lima's buildings of four storeys or more, 63% have four storeys and 19% five (per-3). Subsidised flats start at 40 m² (per-12). Towers: see `office`. Facade finish was not found in any source.

## `shop_commercial`

- No statistics. Shops are mostly the ground floors of houses (per-10); the Lima survey lists two- and three-storey masonry buildings of mixed use among its commoner types (per-3). Gamarra, Lima's garment district, holds more than 40,000 businesses; the page gives no building heights (per-20). The row is nearly empty.

## `office`

- The 20 tallest buildings are 100–140 m and 19–41 floors, all in Lima, 13 in San Isidro, 18 finished since 2010 (per-18). Lima has about 18 buildings of 30 storeys (per-13). Buildings of six storeys or more are 1.1% of Lima's buildings (per-3). Mid-rise offices and all materials are undocumented.

## `industrial`

- No evidence found. The row is empty.

## `rural_farm`

- Rural dwellings are 23.6% of the total. Walls: adobe or rammed earth 69.5%, timber 14.0%, brick or block 8.0%. Roofs: sheet 61.2%, tile 20.7%, thatch 11.4% (per-1).
- Adobe is the wall of over 90% of dwellings in 649 of the 1,874 districts (per-2).
- The highland farmstead is several one-room adobe buildings of 23–28 m² round an open yard of 170–265 m², with the animal pen behind (per-11). In Puno 6.78% of dwellings are of stone and mud (per-11).
- Stores, pens, poultry sheds and other farm buildings are not counted or described anywhere.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/PER-sources.csv`](tables/PER-sources.csv). Photographs are reference only and none is copied; texts are summarised in the compiler's words.

| Id | Kind | Source | Used for |
|---|---|---|---|
| per-1 | S | INEI, census 2017, national results, chapter 4 | Dwelling type, walls, roofs, by area and department |
| per-2 | S | INEI, census 2017, dwellings and households, part 1 | Dwelling counts 1993–2017, materials by department |
| per-3 | L | CISMID (UNI), Lima building survey, 2019 | Storeys and materials of Lima's buildings |
| per-4 to per-6 | L | World Housing Encyclopedia reports 51, 50, 52 | Brick house, block of flats, adobe house |
| per-7 | L | GRADE, self-building in Peru, 2022 | Finished, unfinished and precarious shares; storeys |
| per-8, per-9 | L | Gestión 2021; BBC Mundo in La Opinión 2026 | Informal building; the unfinished look |
| per-10 | L | UCL Development Planning Unit blog, 2022 | One house's growth |
| per-11 | L | Chui Betancur and others, 2022 | Puno highland houses |
| per-12, per-13 | L | Andina 2025; Gestión 2025 | Subsidised sizes; tall buildings |
| per-14 to per-20 | L | Wikipedia: Pueblo joven, Quincha, Sillar, Climate of Peru, tallest buildings, Iquitos, Gamarra | Background, climate, towers |
| per-21 to per-23 | Ph | Wikimedia Commons: category Houses in Peru and two file pages | What is photographed; no image was viewed |

## Gaps

- **Detached against attached houses** are not separated by the census; both rows use the same material tables. **Storeys** are known for Lima only (per-3); construction year is not asked by the census.
- **Bare brick against render**, the main thing the eye sees, has no statistic. The split rests on one sample survey of self-building (per-7).
- **Colours, windows, eaves and roof pitch:** nothing found, and no photograph could be viewed (the fetch tool returns page text only). Those cells are empty.
- **Flat roofs of cane, mats or boards under mud** (7.3% of dwellings) have no term in the vocabulary.
- **Shops, offices below tower height, industrial and farm buildings:** no counts and almost no description. **Amazon timber houses and highland towns:** census shares only.
- **Fetches that failed** (not cited): an INEI press release on the 2017 dwelling count (certificate error); the PUCP repository copy of the South American residential exposure model and a PUCP journal article on rural houses at Langui, Cusco (access denied to automated readers); the Spanish Wikipedia page on the Belén district of Iquitos (404, the title was a guess). The English Wikipedia page on the architecture of Peru was opened and has nothing on ordinary housing.
