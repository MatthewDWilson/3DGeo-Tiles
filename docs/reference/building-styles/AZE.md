# Azerbaijan (AZE): ordinary building styles

Azerbaijan is surveyed here as one region, the whole country. Two thirds of its households live in individual houses and under a third in flats; in the countryside almost everyone lives in a house, and in Baku three quarters live in flats. The wall that marks the country is sawn pale limestone from the Absheron peninsula: old one and two-storey houses, the five-storey blocks of the 1960s and the new houses of the regional towns are all described as built of it. Most flats are in blocks of five storeys or fewer put up between 1961 and 1990; towers of 15 to 25 storeys have risen in Baku since 2000. Dwelling type and building period rest on an official household survey. Wall and roof materials, roof forms and every colour are the compiler's estimates: no statistic on them could be read.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/AZE-regions.csv`](tables/AZE-regions.csv), [`tables/AZE-classes.csv`](tables/AZE-classes.csv), [`tables/AZE-sources.csv`](tables/AZE-sources.csv). Source ids such as `aze-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `aze-country`: Azerbaijan | whole country | Sawn limestone houses and blocks; two thirds of households in houses; Baku mostly in flats of 1961–1990. | none | low |

The country is not split. The parts that differ most, and would be the first regions of a later split:

- **Baku, Sumgait and Absheron:** 36% of the country's dwellings in 2019 and two thirds of the growth of the stock in 2015–2019 (aze-3). Only 26% of Baku's households and 34% of Absheron-Khizi's live in houses (aze-1). Limestone blocks, panel microdistricts, towers. Dry: 200–350 mm of rain a year (aze-15), climate class BSk (aze-10, aze-11).
- **The north-west foothills (Shaki, Zagatala):** wetter, class Cfa on the town's page, which flags it as doubtful (aze-12). Shaki is noted for its red roofs (aze-12).
- **The Lankaran coast:** humid subtropical, 1,600–1,800 mm of rain (aze-15). No source on its houses was read.
- **Ganja:** red brick was the old town's building material (aze-13).
- **Nakhchivan and the high mountain villages:** dry continental (aze-15); river-stone houses at Khinalug, 2,180 m (aze-14).

## National statistics

Households by kind of dwelling, household budget survey of 2024 (aze-1):

| Kind of dwelling | All | Urban | Rural |
|---|---:|---:|---:|
| Individual house | 68.5% | 47.8% | 94.3% |
| Part of an individual house | 0.7% | 0.7% | 0.6% |
| Separate flat | 29.2% | 50.1% | 3.3% |
| Part of a flat, communal flat | 0.4% | 0.7% | 0.1% |
| Hostel | 1.0% | 0.7% | 1.3% |

- **By economic region (aze-1), households in an individual house:** Baku 26.0%, Absheron-Khizi 33.6%, Eastern Zangezur 36.2%, Ganja-Dashkasan 79.7%, Shirvan-Salyan 82.1%, Central Aran 88.1%, Nakhchivan 88.8%, Karabakh 90.3%, Guba-Khachmaz 90.8%, Shaki-Zagatala 94.2%, Mountainous Shirvan 95.5%, Gazakh-Tovuz 96.7%, Lankaran-Astara 96.9%, Mil-Mughan 99.3%.
- **Year the dwelling was built (aze-1):** the national column could not be read by machine. In Baku: 3% before 1946, 7% in 1946–1960, 30% in 1961–1970, 22% in 1971–1980, 19% in 1981–1990, 11% in 1991–2000 and 8% since 2001. One column of a four-way table, close to the other three, gives for the country about 1% before 1946, 9% in 1946–1960, 54% in 1961–1990, 27% in 1991–2010 and 9% since 2011.
- **The stock in 2009 (aze-2):** 109.4 million m², 61.6 urban and 47.8 rural; 1,082,100 residential buildings, of which 7,500 had more than five storeys. Prefabricated blocks of the 1950s and early 1960s were 18% of the stock. About 500 towers of 15–25 storeys were built in Baku in 2000–2005. Some 800,000 buildings stood without permits, about 500,000 of them round Baku, nine tenths of those low-rise.
- **Why `stock_share` is empty:** the building count does not separate houses from low blocks, and no count of shops, offices or factories was found.

## `aze-country`: the classes

- **`detached_house`**
  - The majority dwelling: 68.5% of households, 94.3% in the countryside (aze-1).
  - Two regional cities are described alike: old houses of one or two floors in stone with thick walls, and new private houses of two to four floors, mostly of limestone (aze-7). Individual houses were 60% of housing output in 2008 (aze-2).
  - Roofs: the 2006 survey's own answer list names metal, cement-fibre sheet, slate, ceramic tile and bitumen felt or tar (aze-6), so all occur; the shares were not available. A timber roof frame under steel sheet is the form recommended for new houses (aze-7).
  - Walls in the same survey's list: stone in lime or cement, brick, cement block, plastered adobe (aze-5). The table's 0.55 stone, 0.35 render and the hip-roof majority are judgement.
  - Colours are judgement: pale yellow limestone, whitewash, grey sheet and red-brown metal. No photograph could be viewed.
- **`terrace_row`**
  - Houses built wall to wall: the pre-1920 quarters of Baku and the old towns, which the housing profile calls in poor condition (aze-2), and rows in the settlements round Baku.
  - A Baku street of such houses is the main content of the Commons category read (aze-21); one is dated 1911 (aze-24). Only 0.7% of households live in part of a house (aze-1).
- **`apartment`**
  - 29.2% of households, 50.1% in the towns (aze-1). Building periods as for Baku above: seven in ten flats date from 1961–1990.
  - Five-storey blocks of the late 1960s come in two kinds, reinforced-concrete panels and Absheron limestone (aze-7). Baku's nine microdistricts began in 1957–1958 with five-storey blocks; nine-storey panel blocks followed in the 1970s (aze-19). Blocks above five storeys were few in 2009 (aze-2).
  - Blocks of the 1940s and 1950s: rusticated limestone, pointed arches, arcaded loggias, cornices and parapets (aze-17, aze-18).
  - Some balconies have been altered or glazed in (aze-17). Towers since 2000: 15–25 storeys (aze-2).
  - The split between stone and panel walls (0.50 and 0.28) and the roofs are judgement.
- **`shop_commercial`**: no source describes ordinary shops. The row is empty.
- **`office`**: glass towers and mixed-use buildings in Baku since the late 1990s (aze-9, aze-10). Shares are judgement; storeys and colours were not found.
- **`industrial`**: nothing beyond the history of Sumgait's chemical and metal plants (aze-11). The row is empty.
- **`rural_farm`**: nearly all rural households live in houses (aze-1); river-stone houses in the high villages (aze-14). Byres, barns and sheepfolds were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/AZE-sources.csv`](tables/AZE-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| aze-1 | S | State Statistical Committee, household budget survey bulletin 2024 | Dwelling kind; year built |
| aze-2 | L | UNECE, Country Profiles on the Housing Sector: Azerbaijan, 2010 | Stock of 2009, storeys, periods |
| aze-3 | L | Aghayev, Baku Research Institute, regional differences in housing | Dwellings by area, growth |
| aze-4 | S | State Statistical Committee, list of housing-fund tables | What official tables cover |
| aze-5, aze-6 | D | Demographic and Health Survey 2006, wall and roof variables | Material categories only |
| aze-7 | L | UNDP, Efficient Use of Energy in Ganja and Barda Cities, 2021 | Building types of two cities |
| aze-8 to aze-16 | L | Wikipedia: Housing in Azerbaijan, Architecture of Azerbaijan, Baku, Sumgait, Shaki, Ganja, Khinalug, Geography of Azerbaijan, Khrushchevka | Periods, towns, climate |
| aze-17, aze-18 | L | Caliber.Az, two articles on post-war Baku buildings | Stone blocks of the 1940s and 1950s |
| aze-19 | L | WUF13, Our Urban Trace | Microdistricts, block heights |
| aze-20, aze-21 | Ph | Commons categories: Houses in Azerbaijan; Residential buildings in Baku | Where photographs were looked for |
| aze-22 to aze-25 | Ph | Four Commons files (Yaquboglu, CC0; Klarqa, CC BY-SA 4.0; Interfase, CC BY-SA 3.0; Abdulragimli, CC BY-SA 4.0) | Captions and dates only |

- **Photographs:** the four file pages were read for caption, author and licence. The fetch tool returns a page's text, so no image was seen and no colour or form was read from one. None is copied anywhere.
- **Texts** are summarised in the compiler's words.

## Gaps

- **No statistic on wall or roof material was readable.** Surveys record both (aze-5, aze-6) and the 2019 census has a housing part, but no table with frequencies was found. Every material and colour share is judgement.
- **Roof forms:** nothing gives shares of hipped, gabled and flat roofs. The flat tar-sealed roof of Absheron houses is supported only by its place in a survey's answer list.
- **The national building-period column** of aze-1 was unreadable; the figures used are Baku's and one unidentified column.
- **Shops, offices, industry and farm buildings:** no evidence; four rows are empty or nearly so.
- **Regions:** nothing was read on the houses of Lankaran, Nakhchivan or the rebuilt Karabakh settlements, and one sentence each on Shaki and Ganja.
- **Photographs:** none could be viewed.
- **Fetches that failed** (not cited): the official housing spreadsheets (connection dropped); the UNECE profile's record on preventionweb (403) and the UN digital library (403), read instead from another copy; a World Bank study of multifamily buildings in Baku and other cities (403); three papers on Absheron and Shaki-Zagatala houses (two timed out, one returned 520); a 1957 ethnographic paper on houses of the eastern Caucasus (timed out); a paper on Baku towers (403); a Turkish paper on Baku facades (opened, text not extractable).
