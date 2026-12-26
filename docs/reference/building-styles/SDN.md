# Sudan (SDN): ordinary building styles

Sudan's ordinary buildings are one-floor houses round walled yards. The 2014 MICS survey describes what they are made of (sdn-1): six households in ten live behind natural walls (cane, palm stalks or plain mud, the jaloos), three in ten behind finished walls (brick, cement block or plastered mud); nearly four in ten under thatch, a third under the traditional flat roof of mats, poles and mud, and a quarter under metal sheet or concrete. The towns are different: in Khartoum state only 1.5% of roofs are thatch and 57% of walls are finished, and a survey of a Khartoum third-class area found 88% brick walls (sdn-4). The flat-roofed mud box-house is the type of the north and centre, and round thatched huts that of the wetter south and west (sdn-5). Since 2023 the war has damaged Khartoum heavily (sdn-6, sdn-13); the survey describes the stock before it.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `sdn-country`.

Data: [`tables/SDN-regions.csv`](tables/SDN-regions.csv), [`tables/SDN-classes.csv`](tables/SDN-classes.csv), [`tables/SDN-sources.csv`](tables/SDN-sources.csv). Source ids such as `sdn-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences (state shares from sdn-1):

- **Khartoum (Khartoum, Omdurman, Khartoum North):** finished walls 56.7%, roofs half traditional (49.5%) and half finished (48.4%), thatch 1.5%. Brick houses with flat roofs, steel doors and steel-and-glass windows (sdn-4).
- **The Nile states (Northern, River Nile, Gezira, White Nile):** natural roofs 2% to 20%, traditional roofs 61% to 84%: flat mud roofs over mud or brick. Nubian mud houses in the far north (sdn-5, sdn-8).
- **The east (Kassala, Gedaref, Red Sea):** Gedaref has natural roofs on 84.8% of households, Kassala 53.2%; Red Sea 5.3%, with Port Sudan the seat of government since 2023 (sdn-10). Old coral houses of Suakin are ruins (sdn-9).
- **Kordofan and Darfur:** natural roofs 70% to 87% in the five Darfur states, 63% and 78% in North and West Kordofan, 35% in South Kordofan; natural walls 68% to 85% except South Kordofan (36%): round thatched huts and cane-walled houses (sdn-5, sdn-7).

## Statistics

Households by main material, MICS 2014, weighted (sdn-1):

| Material group | Sudan | Urban | Rural | Khartoum state |
|---|---:|---:|---:|---:|
| Roof natural (thatch, palm, sod) | 38.7% | 14.2% | 49.1% | 1.5% |
| Roof rudimentary (mat, wood, traditional roof) | 34.7% | 34.3% | 34.8% | 49.5% |
| Roof finished (metal, wood, tiles, concrete) | 25.0% | 50.5% | 14.2% | 48.4% |
| Walls natural (cane, palm, dirt) | 60.6% | 36.3% | 70.8% | 36.8% |
| Walls rudimentary (mud with stone or bamboo, uncovered adobe) | 4.9% | 7.5% | 3.8% | 4.7% |
| Walls finished (brick, block, stone, covered adobe) | 28.1% | 50.8% | 18.5% | 56.7% |

- **Inside the groups,** unweighted case counts (sdn-2, sdn-3): roofs thatch 42.7%, traditional 25.0%, metal 20.7%, cement 3.6%; walls cane or palm 29.6%, dirt 26.1%, bricks 11.1%, covered adobe 10.2%, uncovered adobe 3.0%, cement blocks 2.5%, no walls 5.9%. Unweighted counts over-represent small states; they set only the split inside a group.
- **Rooms:** 30% of households sleep in one room, 42% in two, 28% in three or more (sdn-1).
- **Not counted:** dwelling type, storeys and age. The 2008 census recorded dwelling type (tukul, house of one floor in mud or brick, and others), but no table of it was reached.

## Building classes

- **`detached_house`**
  - **Mud box-house (bayt jalus):** rectangular rooms of sun-dried mud with a flat roof of poles, mats and mud, round a walled yard (sdn-5); the commonest house of the north and centre.
  - **Brick house:** red brick, flat local or concrete roof, steel door and windows; rooms about 4.4 by 4.2 m and 3.8 m high (sdn-4). Commonest in Khartoum.
  - **Round thatched hut (tukul, gottiya)** and cane-walled houses: the south and west (sdn-5, sdn-7); thatch is on 38.7% of all roofs (sdn-1).
  - **Plastered mud (bayad):** covered adobe is one household in ten (sdn-3).
- **`terrace_row`**
  - Brick and mud houses along the yards of town blocks (sdn-4); not counted separately.
- **`apartment`**, **`shop_commercial`**, **`office`**, **`industrial`**
  - Not described in any source opened, beyond the towers of 2009-2011 in Khartoum (sdn-5, sdn-6).
- **`rural_farm`**
  - Rural dwellings: half under thatch and seven in ten behind natural walls (sdn-1). The Gezira scheme is the largest irrigated area (sdn-11).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/SDN-sources.csv`](tables/SDN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| sdn-1 | S | Central Bureau of Statistics and UNICEF Sudan, via IPUMS-MICS, Sudan Multiple Indicator Cluster Survey 2014 (2016) | Weighted shares of households by grouped floor, roof and wall material, urban, rural and by state |
| sdn-2 | S | World Bank Microdata Library, Sudan MICS 2014 (2016) | Unweighted case shares of roof materials: thatch or palm leaf 42.7%, traditional mat-and-wood roof 25.0%, metal 20.7%, cement 3.6% |
| sdn-3 | S | World Bank Microdata Library, Sudan MICS 2014 (2016) | Unweighted case shares of wall materials: cane, palm or trunks 29.6%, dirt 26.1%, bricks 11.1%, covered adobe 10.2%, uncovered adobe 3.0%, cement blocks 2.5%, no walls 5.9% |
| sdn-4 | L | A. A. M. A. Mohammed and H. Takaguchi, Journal of Environmental Engineering (AIJ) 83(744), Study of Khartoum Single Floor House Layouts Using Google Satellite High Resolution Images (2018) | Survey of 96 houses in a third-class area of Khartoum: brick walls 88%, local roofs 38%, steel doors 76%, steel and glass windows 82% |
| sdn-5 | L | Wikipedia, Architecture of Sudan (2026) | The flat-roofed mud box-house (bayt jalus) as the dominant type |
| sdn-6 | L | Wikipedia, Khartoum (2026) | Mud and stone houses replaced straw after 1854 |
| sdn-7 | L | Wikipedia, Tukul (2026) | The round hut of Sudan, South Sudan, Ethiopia and Eritrea |
| sdn-8 | L | Wikipedia, Nubian architecture (2026) | Sun-dried brick as in present-day Sudan |
| sdn-9 | L | Wikipedia, Suakin (2026) | Coral-stone houses of up to four floors, white plaster, large casement windows |
| sdn-10 | L | Wikipedia, Port Sudan (2026) | Seat of government 2023-2026 |
| sdn-11 | L | Wikipedia, Gezira Scheme (2026) | About 8,800 km2 of irrigated tenant farms between the Niles |
| sdn-12 | L | Wikipedia, Omdurman (2026) | About 1.2 million people (2025) |
| sdn-13 | S | European Union Agency for Asylum, Sudan (2026) | Structural damage on 7.8% of Khartoum's urban area (March 2026) |
| sdn-14 | Ph | Wikimedia Commons, various authors, Category (2026) | Where house photographs are: 58 files (Tuti island, Toteil, Dongola, Wadi Halfa, a farmer's house, roofing) and 7 subcategories, listed by name only |

- **Photographs:** none could be viewed. One Commons category is cited as a place to look.
- **Texts:** all are summarised in the compiler's words. sdn-1 was read from the report's PDF.

## Gaps

- **Dwelling types and storeys** are not in the survey; the 2008 census tables were not reached (World Bank and UNHCR catalogue pages 404 and 403).
- **The war:** the survey is of 2014. Khartoum's damage is known only as a share of urban area (sdn-13); displacement since 2023 has moved millions into camps and host towns.
- **Non-residential buildings** are not described anywhere opened.
- **Colours** are judgement.
- **Fetches that failed** (not cited): UNICEF's copy of the MICS report (too large; the IPUMS copy was read); a Lund paper on Khartoum housing classes (moved); Sudan Tribune (403).
