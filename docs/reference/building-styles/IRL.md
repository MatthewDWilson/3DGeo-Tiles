# Ireland (IRL): ordinary building styles

Ireland is a country of houses, and outside the cities of detached houses. In the 2022 census 41% of occupied dwellings were detached, 25% semi-detached, 20% terraced and 13% flats (irl-3). In the countryside 80–87% of dwellings are detached; many are single houses built on their own plots, and about a third of all detached dwellings are bungalows (irl-5, irl-8). The usual wall is concrete block under painted render, the usual roof a gable or hip of concrete tile or slate; brick and terraces are concentrated in Dublin and the other cities (irl-11). The stock is young: 32% of dwellings date from 2001 or later and only 15% from before 1946 (irl-3). Dwelling types and ages below are statistics; materials, roof forms and every colour are the compiler's estimates from descriptions.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/IRL-regions.csv`](tables/IRL-regions.csv), [`tables/IRL-classes.csv`](tables/IRL-classes.csv), [`tables/IRL-sources.csv`](tables/IRL-sources.csv). Source ids such as `irl-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `irl-country`: Ireland | whole country | Detached rendered houses in the countryside; semi-detached estates in the towns; brick and terraces in the cities. | none | medium |

This survey is at country level: one region, not split. It covers the Republic only. The parts that differ most:

- **The cities, Dublin above all.** In the cities a third of dwellings are terraced, 30% semi-detached, a quarter flats and only 10.5% detached (irl-3). Flats became the commonest dwelling in Dublin City in 2016 (irl-5). County Dublin holds 26% of the country's flats, and half its dwellings are terraced in the address database (irl-8). Georgian terraces and ten of the 14 tallest buildings are in Dublin (irl-17, irl-20).
- **The west and north-west.** The highest shares of one-off detached houses, over 60% of dwellings in county Galway (irl-5); Leitrim is 49% detached (irl-8). Farms are smaller: 42% of all farms, averaging 25.8 ha against 39 ha in the south and east (irl-7).
- **Climate:** `Cfb` throughout; the west gets 1,000–1,250 mm of rain a year and the east 750–1,000 mm (irl-19).

## National statistics

Occupied dwellings by type, census 2022 (irl-3):

| Type | State | Cities | Rural areas |
|---|---:|---:|---:|
| Detached house | 756,660 (41.2%) | 10.5% | 80–87% |
| Semi-detached house | 466,261 (25.4%) | 30.3% | |
| Terraced house | 372,849 (20.3%) | 33% | 3–7% |
| Purpose-built flat | 190,197 (10.4%) | 21.2% | |
| Flat in a converted building | 49,102 (2.7%) | 4.8% | |

Occupied dwellings by year built, census 2022 (irl-3; 2.3% not stated):

| before 1919 | 1919–45 | 1946–60 | 1961–70 | 1971–80 | 1981–90 | 1991–2000 | 2001–10 | 2011 on |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8.4% | 6.2% | 7.2% | 6.7% | 12.2% | 10.1% | 14.5% | 24.5% | 7.8% |

- **Stock:** 2,112,121 dwellings in 2022, of which 163,433 vacant and 66,956 holiday homes (irl-2).
- **Address database, mid-2025** (irl-8), which counts all dwellings and defines types its own way: detached 30.7%, terraced 28.6%, semi-detached 24.7%, bungalow 14.3% (316,488), duplex 1.2%; 10.9% of dwellings are in buildings of five or more.
- **One-off houses:** 442,669 in 2016, 26% of occupied dwellings and about 62% of detached houses (irl-5).
- **Flats by period:** purpose-built flats were 3% of the dwellings built in 1971–80, over 20% of 2001–10 and 15% of 2016–22 (irl-1). Applied to the dwellings of each period, about half of all purpose-built flats date from 2001–10; that figure is derived, not published.
- **Commercial units:** 210,658 at the end of 2025, 14.6% vacant. Of 152,316 occupied units with a sector, services are 49.5%, retail and wholesale 21.8%, health 9.6% and industry 5.1% (irl-9).
- **Why `stock_share` is empty:** the counts are of dwellings and units; no source counts buildings by class.

## `irl-country` by class

- **`detached_house`** (detached and semi-detached, 67% of dwellings)
  - **Walls by period**, from the typology study, which gives no shares (irl-11): stone before 1900, solid brick to 1929, mass concrete in 1930–49, hollow concrete block from 1950, cavity walls from 1967, timber frame from 1994. Block walls are rendered.
  - **The bungalow.** A pattern book first published in 1971, with twelve editions to 2000, spread the single-storey concrete house with white walls and large windows across the countryside in the 1970s and 1980s (irl-15). The typology takes a bungalow as the typical detached house in most age bands (irl-11).
  - **Finishes:** painted or unpainted rough render and pebble dash are the usual ones a county design guide names; the same guide lists dormers, wide gables and arches among what recent houses added (irl-14). Roughcast is said to stay popular in rural Ireland, in a sentence its source marks as uncited (irl-21).
  - **Roofs:** natural slate, fibre-cement slate, concrete tile and clay tile are what is sold (irl-16); no source gives shares.
  - **Old farmhouses:** one room deep, a door and three windows in front, lime-plastered, long and low under a double-pitched roof (irl-13, irl-14).
  - Thatch survives on several thousand houses; many more lie under corrugated iron, and up to 40% were lost in under two decades in some counties (irl-12).
- **`terrace_row`** (20% of dwellings)
  - A city and town form: a third of city dwellings, 3–7% in rural areas (irl-3).
  - Georgian terraces of three and four storeys, 1714–1830, survive in parts of Dublin (irl-17). The typology has terraced types in solid brick to 1929 and in mass concrete and hollow block to 1966 (irl-11).
  - Altered vernacular houses line the cores of most small towns and villages (irl-12).
  - Half of the dwellings built in 2016–22 are semi-detached or terraced (irl-1). The split between brick and render is judgement.
- **`apartment`** (13% of dwellings)
  - Mostly recent: flats were rare before 1990 and peaked in 2001–10 (irl-1). One dwelling in five in the cities is a purpose-built flat (irl-3).
  - The typology has one apartment type from before 1977, in brick and concrete (irl-11). The one large system-built estate, seven fifteen-storey towers of 1966–69, was demolished in 2004–15 (irl-22).
  - Storeys, forms, materials and colours are judgement; no description of recent blocks was read.
- **`shop_commercial`**
  - Painted shopfronts are described as a distinctive vernacular form throughout the country (irl-18). Retail, food and accommodation are 55,000 of the 152,000 classified units (irl-9). The row is otherwise judgement.
- **`office`**
  - Few and low: the 14 tallest buildings are mostly 58–66 m with 13–18 floors, the tallest 82 m with 22 floors (irl-20).
  - Dublin's docklands were rebuilt with offices and flats from the 1990s (irl-23).
- **`industrial`**
  - Industry is 5.1% of classified commercial units (irl-9). The look is judgement.
- **`rural_farm`**
  - 135,037 farms in 2020, averaging 33.4 ha; over half are specialist beef farms, 17,435 sheep and 15,319 dairy (irl-7).
  - **Old outbuildings:** small, of rubble stone or mud, with few openings, under slate or corrugated iron; thatched ones are now very rare (irl-13).
  - **The hay barn:** an open iron barn under a curved roof, brought in from the mid nineteenth century and called the most familiar farm building in the country; red oxide is its typical paint (irl-13). Barrel-roofed sheds with a lean-to are named for Kilkenny (irl-14).
  - **Now:** concrete block replaced rubble stone, and slatted sheds are the large buildings farms need (irl-13).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Titles, URLs and licences are in [`tables/IRL-sources.csv`](tables/IRL-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| irl-1 to irl-6 | S | CSO: census 2022 (occupied dwellings, stock, urban and rural, joint publication, summary) and census 2016 | Types, ages, areas, one-off houses |
| irl-7 | S | CSO, Census of Agriculture 2020 | Farms |
| irl-8, irl-9 | D | GeoDirectory residential (Q2 2025) and commercial (Q4 2025) reports | Bungalows, counties, commercial units |
| irl-10, irl-11 | L | TABULA/EPISCOPE country page and typology brochure | Wall construction by period |
| irl-12 | L | Government strategy on vernacular heritage, 2021 | Vernacular houses, thatch |
| irl-13 | L | Heritage Council and Teagasc, traditional farm buildings | Farm buildings |
| irl-14 | L | County Kilkenny rural design guide | Rural house form and finishes |
| irl-15, irl-16 | L | RTÉ on the pattern-book bungalow; Irish Examiner on roof coverings | Bungalows, roofs |
| irl-17 to irl-23 | L | Wikipedia: Georgian Dublin, architecture, climate, tallest buildings, roughcast, Ballymun, Dublin Docklands | Terraces, offices, climate |
| irl-24 to irl-26 | Ph | Commons: two category pages and one file (County Kerry) | Reference only |

- **Photographs:** only the pages could be read, not the images, and the categories hold one file each. They support no colour or share. Nothing is copied.
- **Texts** are summarised in the compiler's words.

## Gaps

- **No statistics on wall or roof material, roof form or storeys.** Render against brick, concrete tile against slate and one storey against two (beyond the bungalow count) are judgement.
- **Every colour is judgement:** no photograph could be viewed, and no site is built here.
- **One design guide stands for the whole countryside** (Kilkenny); the west and north-west are not described.
- **Recent apartment blocks, shops, offices and industry:** counts only; nothing on their look.
- **The two type counts disagree** (terraced 20% in the census, 29% in the address database) because they define types and count vacant dwellings differently.
- **Fetches that failed** (not cited): Wikipedia "Bungalow Bliss", "Herbert Simms" and "Housing in Ireland" (404, the titles were guesses); five guessed Commons categories for Irish bungalows, terraces, barns, thatched cottages and farmhouses (404); the energy agency's presentation on traditional homes and the Cork rural design guide (files over the fetch size limit); the geological survey's site on building stone (connection refused).
