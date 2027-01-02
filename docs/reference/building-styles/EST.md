# Estonia (EST): ordinary building styles

Estonia has two kinds of ordinary building. Most buildings are houses: 206,529 of the 242,284 buildings with dwellings in the 2021 census are one-family houses. Three in five of them are built of timber, as log or frame, and boarded or rendered; the rest are masonry, much of it the white sand-lime brick of the Soviet years. About three in ten are older than the Second World War. Most people, though, live in flats: buildings with three or more flats hold 70% of occupied dwellings, and most of those flats were built between 1961 and 1990 as five-storey brick walk-ups and as panel blocks of five, nine and sixteen storeys. Older towns keep two-storey wooden apartment houses. Roofs are asbestos-cement sheet and sheet metal; tile is rare. The counts of buildings and the ages are statistics. The shares of wall and roof materials are estimates guided by a few figures, and no colour is given, because no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/EST-regions.csv`](tables/EST-regions.csv), [`tables/EST-classes.csv`](tables/EST-classes.csv), [`tables/EST-sources.csv`](tables/EST-sources.csv). Source ids such as `est-2` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `est-country`: Estonia | whole country | This pass is at country level only. The Soviet series of blocks were built in almost every town (est-14, est-15). | none | medium |

Parts of the country that differ most, and would be the first regions in a later split:

- **Tallinn:** about 1,000 Lender houses and over 500 Tallinn houses, both wooden apartment houses of two storeys (est-12, est-13); the largest panel districts, with Lasnamäe alone housing a quarter of the city (est-21); 18 of the country's 19 tall buildings (est-26); a district of private houses at Nõmme (est-25).
- **The north-east:** Narva has the largest blocks of flats in the country, 64 dwellings each on average (est-1). Nothing else was read about it.
- **The islands and the west coast:** the smallest blocks (9 dwellings each on Hiiumaa, est-1) and many of the barn-dwellings photographed (est-29).
- **The south:** long low farmhouses with high half-hipped roofs, some of brick (est-19).

## National statistics

Buildings with dwellings, census of 31 December 2021 (est-1, est-2). The two releases count buildings differently and do not say why.

| Building type | Buildings (est-2) | Share | Buildings (est-1) | Occupied dwellings (est-1) | Survey class |
|---|---:|---:|---:|---:|---|
| One-family house | 206,529 | 85.2% | 206,529 | 154,426 (27.7%) | `detached_house` |
| House with two flats (semi-detached) | 6,287 | 2.6% | 8,572 | 8,736 (1.6%) | `detached_house` |
| Building with three or more flats | 26,318 | 10.9% | 47,847 | 389,101 (69.8%) | `apartment`, `terrace_row` |
| Non-residential building with a dwelling | 3,150 | 1.3% | 3,527 | 4,883 (0.9%) | – |
| **All** | **242,284** | **100%** | **266,475** | **557,146** | |

- **Dwellings:** 737,873, of which 557,146 are occupied (76%) (est-1). In 2011 there were 215,620 buildings with dwellings, 23,616 of them apartment houses holding 68.8% of dwellings (est-5).
- **Terraced houses** are not counted apart: the census puts them with flats (est-3).
- **Age:** the average building dates from 1965 and the average dwelling from 1972 (est-3).
  - Houses: 10,000 to 30,000 completed per decade, most of all before 1919 (est-2). About 30% of detached houses are older than the Second World War (est-9).
  - Flats: 90,000 to 120,000 per decade in 1961–1990, fewer than 30,000 per decade before, about 30,000 after (est-2). Three quarters of apartment buildings are from 1961–1990 (est-8).
  - Since 2012: 17,167 new buildings with dwellings, 82.1% of them houses and 11.2% blocks of flats (est-1). 11% of dwellings were in buildings from after 2000 in 2018 (est-7).
- **Material:** 61% of more than 190,000 detached houses have a wooden load-bearing structure, and about half of the wooden ones are over a hundred years old (est-10). No statistic of wall or roof material was found for any other class.
- **Use in the tables:** `stock_share` is over the 242,284 buildings with dwellings, so only the two residential rows have one. The `eras` cells are derived from the figures above, not read from one table: the census table by period (est-4) could not be read.

## `detached_house`

- **Before 1946 (about 0.30):** timber houses, mostly of logs (est-9).
  - In the countryside the log house was the main type. Surveyed examples stand on limestone or granite foundations, are generally boarded, and all have steep roofs (est-9).
  - Their roofs today: asbestos-cement sheet on 74%, metal sheet on 14%, shingle on 3% and reed on 3%; older thatch or shingle often lies under the sheets (est-9).
  - In towns: private houses of the 1920s and 1930s, as in Nõmme (est-25). On farms: dwellings built to approved designs with state loans (est-19).
- **1946–1990 (about 0.48):** self-built houses.
  - Houses of the 1950s stand in rows with uniform gable roofs (est-20).
  - Floor area was limited to 90 m² until 1987 and 130 m² after; houses of the 1980s are large, of several volumes, with roofs on several levels (est-20).
  - Sand-lime brick was made in Estonia from 1910 (est-16) and its quality varied between batches (est-20). How many houses are faced with it was not found.
- **Since 1990 (about 0.22):** 14% more private houses in 2021 than ten years earlier (est-1). No source describes them.
- **Tables:** boards 0.50, render 0.25 and brick 0.18 of walls are judgement that keeps timber near the 61% of est-10. Asbestos-cement sheet is set at 0.40 of roofs, below the 74% of old rural houses, on the judgement that newer and re-roofed houses have metal and tile.
- **Size:** four rooms or more and at least 100 m² on average (est-5).

## `terrace_row`

- No count, no age and no description was found. The row is empty apart from two storeys, which is judgement.

## `apartment`

- **Wooden apartment houses, to 1940:**
  - The Lender house of about 1900–1914: two storeys, horizontal boards, a limestone plinth, a gable roof covered in tar paper, four small flats per floor; about 1,000 remain in Tallinn (est-13).
  - The Tallinn house of 1920–1935: two storeys and an attic, timber with a central stone stairwell; over 500 remain (est-12).
  - Workers' wooden apartment houses were built in Kalamaja after 1870 (est-24).
- **Brick walk-ups, 1955–1970:** series 1-317, designed in Tallinn (est-27).
  - Two to five storeys, sand-lime brick and later ash blocks, low gable roofs (est-14, est-15).
  - A two-storey version with one stair and eight flats was built mainly in the countryside (est-15).
  - Found in almost every town; over 10,000 flats in Tallinn (est-15).
- **Panel blocks, 1962–1990** (est-8, est-14):
  - Series 1-464, five storeys, balconies on both sides, from 1962.
  - Series 111-121, five, nine and sixteen storeys, loggias in front, in the 1970s and 1980s.
  - Series 111-133, five storeys with loggias, in Tartu and the smaller towns.
  - Walls are insulated sandwich panels or single-layer expanded-clay concrete (est-8).
  - Districts: Mustamäe 1962–1973 (est-22), Lasnamäe from 1973 (est-21), Annelinn from 1969 (est-23).
- **Since 1990:** about 30,000 flats per decade (est-2). No description was found.
- **Tables:** panel 0.40, brick 0.28, render 0.15 and boards 0.14 of walls are judgement from the above. The flat-roof share (0.60) follows from panel and recent blocks; brick walk-ups and wooden houses are pitched.

## `shop_commercial`, `office`, `industrial`

- Nothing was found beyond one figure: 27,000 non-residential buildings from before 2000 are to be renovated (est-11).
- Tall buildings: 19 completed over 60 m or 20 floors, built from 1972 to 2024; 18 are in Tallinn and one in Tartu (est-26).
- The three rows are empty and marked `judgement`.

## `rural_farm`

- **The old farmhouse:** the barn-dwelling, a long building of horizontal logs with a high thatched roof taking two thirds of its height, lived in and used for drying grain (est-17, est-18). It went out of use by the early twentieth century, and separate dwellings were built from the later nineteenth (est-17).
- **Later:** low houses gained attics, dormers and porches before 1914; farm buildings were renewed even more than dwellings (est-19).
- **Roofs now:** asbestos-cement sheet, as on the surveyed log houses (est-9).
- **Not found:** byres and barns of stone or boards, collective-farm buildings, modern sheds. The row describes dwellings only.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/EST-sources.csv`](tables/EST-sources.csv).

- **S:** est-1 to est-3, Statistics Estonia, census 2021 (dwellings and buildings by type; age); est-4, census table RL21214 (structure only); est-5 and est-6, census 2011; est-7, dwelling stock 2018.
- **L, studies:** est-8, Kalamees and others 2011, panel apartment buildings; est-9, Põdra 2024, rural log houses; est-10, Tallinn University of Technology on wooden detached houses; est-11, ERR on the renovation strategy.
- **L, encyclopaedia and web:** est-12 to est-18, Wikipedia on the Tallinn house, the Lender house, panel buildings, walk-up blocks, sand-lime brick, the barn-dwelling and vernacular architecture; est-19, Mulgimaa rural architecture; est-20, Reidla on houses of the 1980s; est-21 to est-27, Wikipedia on districts, tall buildings and the walk-up block.
- **Ph:** est-28 to est-30, Wikimedia Commons category pages. Only the lists of files were read; no image could be viewed, so no photograph stands behind any figure.

## Gaps

- **No statistic of wall or roof material** except the 61% of wooden detached houses. Every other material share is judgement.
- **No colours.** No photograph could be viewed, and no source describes colours. The colour cells are empty.
- **Ages are derived.** The census tables by construction period (est-4 and its 2011 counterpart) could not be read; shares come from sentences in releases.
- **Two counts of buildings** (242,284 and 266,475, with 26,318 or 47,847 blocks of flats) are unexplained.
- **Terraced houses, shops, offices, industrial and farm buildings:** no count and almost no description.
- **Houses and blocks since 1990** were not described by any source opened.
- **Not opened or failed:**
  - Estonia's long-term renovation strategy on the European Commission site (not tried after Latvia's was refused there); it holds the building register's counts by use.
  - Two Tallinn University of Technology theses and a slide set of the Academy of Sciences (over the size limit).
  - The Springer chapters on Estonian housing estates (service unavailable).
  - A 2008 ministry report on asbestos-cement roofing (certificate error); a renovation-programme slide set (no readable text).
  - Wikimedia Commons: a category name guessed wrongly (404).
