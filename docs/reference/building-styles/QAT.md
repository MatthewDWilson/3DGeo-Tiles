# Qatar (QAT): ordinary building styles

Qatar is one city region: over 80% of its people live in greater Doha (qat-17). The 2020 census counted about 222,700 buildings and 403,800 housing units, 53.1% of them apartments (qat-1). The buildings themselves are mostly houses: more than 80% of buildings were residential in 2019 (qat-2), and villas are three quarters or more of the new residential buildings permitted each month (qat-6, qat-7). The villa is a concrete house of two floors or more behind a plot wall, described as boxy, beige and much alike (qat-12). Nearly half the adult population lives in workers' accommodation (qat-5), which is a building type of its own. Almost nothing older than the 1950s stands outside a few restored quarters. Shares of materials and colours below are the compiler's estimates; no statistic records them.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `qat-country`.

Data: [`tables/QAT-regions.csv`](tables/QAT-regions.csv), [`tables/QAT-classes.csv`](tables/QAT-classes.csv), [`tables/QAT-sources.csv`](tables/QAT-sources.csv). Source ids such as `qat-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. The differences are between districts of one city:

- **Doha municipality:** 67.7% of the country's apartments (qat-1), the towers of West Bay (qat-18, qat-25), the rebuilt centre at Msheireb (qat-21) and what is left of the old districts (qat-17).
- **Villa suburbs:** Al Rayyan, Al Daayen, Al Wakrah and Umm Salal took 33%, 20%, 13% and 7% of permits in August 2024 (qat-7). 82% of Al Daayen's adults live in households, not camps (qat-5).
- **Workers' districts:** 85% of adults in Al Sheehaniya and 53% in Doha municipality live in labour camps (qat-5); the Industrial Area alone had 313,754 residents in 2020 (qat-22).
- **New waterfront districts:** The Pearl, with 67 residential towers and themed low-rise quarters (qat-20), and Lusail, with towers of 15 to 80 levels and mid-rise flats (qat-19).
- **The north and the interior:** few people; farms, and labour camps at Al Khor and Al Shamal (qat-5, qat-23).

## Statistics

Housing units by type (qat-3 for 2010 and 2015, from the census reports; qat-1 for 2020):

| Type | 2010 | 2015 | Share 2015 | 2020 | Survey class |
|---|---:|---:|---:|---:|---|
| Apartments | 93,376 | 141,324 | 45.0% | 53.1% of units | `apartment` |
| Palaces and villas | 62,496 | 105,976 | 33.8% | | `detached_house` |
| Arabic, popular and elderly houses | 29,006 | 25,198 | 8.0% | | `detached_house` |
| Other (rooms, parts of buildings, additions) | 74,184 | 41,383 | 13.2% | | – |
| **All** | **259,066** | **313,881** | | **about 403,800** | |

- **Buildings:** 148,804 in 2010, 216,740 in 2019 (200,417 complete) and about 222,700 in 2020 (qat-1, qat-2). In 2019 over 80% were residential and 16% facilities (qat-2). No count of buildings by type was opened.
- **Older houses are shrinking:** Arabic and popular houses fell from 29,006 to 25,198 units between 2010 and 2015 while villas rose by 70% (qat-3). They were 19% of house units in 2015.
- **Apartments are new:** their number rose from 93,376 in 2010 to about 214,000 in 2020 (53.1% of 403,800), so over half are newer than 2010. This is the compiler's arithmetic from qat-1 and qat-3.
- **New residential buildings** (qat-6, qat-7): October 2023 permits were 208 villas (75%), 50 housing-loan houses (18%) and 14 apartment buildings (5%); completions 166, 34 and 10. August 2024 permits were 201 villas (86%) and 31 apartment buildings (13%).
- **New non-residential buildings,** October 2023 completions (qat-6): 48 commercial (54%), 26 workshops and factories (29%), 8 government.
- **Where people live:** 60% of the population was in labour camps and gatherings in 2015 (qat-4); 46.6% of those aged 15 and over in 2020, 1.33 million people (qat-5).

## Building classes

- **`detached_house`**
  - **Villa:** freestanding, walled, of concrete block and reinforced concrete, replacing the courtyard house from the 1960s (qat-11, qat-16). Beige, boxy and alike, growing upward (qat-12). Rules allow 16 m of height, a plot wall of up to 3.4 m and a separate majlis building of up to 10 m (qat-10, qat-15).
  - **Popular house:** the state's standard house from the early 1970s, of block and concrete inside a walled plot of about 30 by 30 m, with a roof parapet; since built up with added rooms, garages and shops in the wall (qat-13).
  - **Before the 1960s:** single-storey rooms round a walled yard, stone and mud walls 0.4 to 0.6 m thick under brown mud render, white plaster only on rich houses, flat roofs on poles (qat-11). Few remain.
- **`terrace_row`**
  - Old houses of the inner districts share walls (qat-11); those districts were cleared in the 1970s and are still being cleared (qat-17). Planned rows are recent: 188 town houses in one quarter of The Pearl (qat-20). Compounds of alike houses are named in passing only (qat-12).
- **`apartment`**
  - Concrete frame with hollow block infill. Early blocks have two floors and two flats a floor; inner-ring blocks four or five floors over shops; government staff blocks up to nine (qat-3). Newer mid-rise districts have 5 to 8 levels (qat-19).
  - **Workers' accommodation** is put in this class: it houses 1.33 million adults (qat-5). No source describes the buildings; three floors and long plans are judgement.
- **`shop_commercial`**
  - Shops under flats in central Doha, and garages in plot walls turned into shops (qat-3, qat-13). Malls and showrooms are not described in any source opened.
- **`office`**
  - About 163 buildings of 90 m or more, almost all since 2000: West Bay has about 49 of the 73 over 150 m and Lusail 13 (qat-18). Between 90 and 149 m, half are offices, 30% residential and 20% hotels, typically of 25 to 35 floors (qat-18). Office space is about 7.4 million m2 (qat-9).
- **`industrial`**
  - Workshops and factories are built steadily (26 finished in one month, qat-6); the Industrial Area covers 32.1 km2 (qat-22). No building is described.
- **`rural_farm`**
  - Small farms owned by citizens and run by managers; dates, vegetables, fodder, sheep, goats and camels (qat-23). One dairy company has 40 barns on two farms (qat-24). No farm building is described.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/QAT-sources.csv`](tables/QAT-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| qat-1 | S | Qatar News Agency, Planning and Statistics Authority announces results of Qatar Census 2020 (2021) | Census 2020: about 222,700 buildings and 403,800 housing units |
| qat-2 | S | Qatar Living, from the Planning and Statistics Authority, Qatar's housing sector records enormous growth in 10 years (2019) | 2019: 216,740 buildings (200,417 complete) against 148,804 in 2010 |
| qat-3 | L | J. Lockerbie, catnaps.org, Islamic design (2026) | Housing units by type in the censuses of 2010 and 2015 (apartments, villas, Arabic and popular houses, other) |
| qat-4 | S | Gulf Labour Markets, Migration and Population Programme, from the Ministry of Development Planning and Statistics, Qatar (2016) | Census 2015: 1.44 million people (60%) in labour camps and gatherings, 0.96 million in households |
| qat-5 | S | Gulf Labour Markets, Migration and Population Programme, from the Planning and Statistics Authority, Qatar (2023) | Census 2020: 1.33 million people aged 15 and over (46.6%) in labour camps, by municipality |
| qat-6 | S | Qatar News Agency, Planning and Statistics Authority (2023) | October 2023 permits and completion certificates by type: villas, housing-loan houses, apartment buildings, commercial, industrial |
| qat-7 | S | The Peninsula, Building permits issuance surges 223% in Q3 (2024) | August 2024 new residential permits: 201 villas (86%), 31 apartment buildings (13%) |
| qat-8 | S | The Peninsula (D. John), Over 14,500 building permits issued in 2025, up 6.1% year-on-year (2026) | 14,513 building permits in 2025 and 13,680 in 2024 |
| qat-9 | L | Oxford Business Group, Built to last (2025) | About 394,000 homes and 7.4 million m2 of office space |
| qat-10 | L | Qatar News Agency, Municipality Ministry undersecretary (2026) | Villa rules: height up to 16 m, plot wall up to 3.4 m, side setbacks 1.5 m, a separate majlis building up to 10 m |
| qat-11 | L | D. Eddisford and R. Carter, author manuscript on UCL Discovery, The Vernacular Architecture of Doha, Qatar (2015) | Houses before the 1960s: single-storey rooms round a walled yard, stone and mud walls, brown mud render, flat pole roofs |
| qat-12 | L | N. Al-Naimi, Building Doha (Northwestern University in Qatar), Morphology of urban Qatari homes (2017) | Villas along Doha's streets as boxy, beige, cemented and alike |
| qat-13 | L | J. Lockerbie, catnaps.org, Islamic design (2026) | State popular houses from the early 1970s: block and concrete, inside a walled plot of about 30 by 30 m, roof with parapets |
| qat-14 | L | J. Lockerbie, catnaps.org, Islamic design (2026) | 1970s study for staff housing: single-storey courtyard houses and two-storey rows on 35 m plots |
| qat-15 | L | J. Lockerbie, catnaps.org, Islamic design (2026) | The majlis as a separate building by the gate or a room by the entrance |
| qat-16 | L | Wikipedia, Qatari architecture (2026) | Traditional stone, coral slab and gypsum plaster |
| qat-17 | L | Wikipedia, Doha (2026) | Old districts cleared in the 1970s and since |
| qat-18 | L | Wikipedia, List of tallest buildings in Doha (2026) | About 163 buildings of 90 m or more by height, use, district and decade |
| qat-19 | L | Wikipedia, Lusail (2026) | New city since 2006: districts of towers (15 to 80 levels), mid-rise flats (5 to 8 levels) and villas |
| qat-20 | L | Wikipedia, The Pearl Island (2026) | Island of 12 districts since 2004: 67 residential towers in three districts, 188 town houses, Mediterranean and Venetian themes |
| qat-21 | L | Wikipedia, Msheireb Downtown Doha (2026) | Rebuilt centre, 31 ha, about 100 light-coloured buildings, 2010-2022 |
| qat-22 | L | Wikipedia, Industrial Area (2026) | 32.1 km2 with 313,754 residents in 2020, nearly all men |
| qat-23 | L | Wikipedia, Agriculture in Qatar (2026) | 883 farms by 1986 |
| qat-24 | L | Wikipedia, Baladna (2026) | Two dairy farms with 40 barns and about 22,000 cows near Al Khor |
| qat-25 | L | Wikipedia, West Bay (2026) | Business district on land dredged in the late 1970s |
| qat-26 | Ph | Wikimedia Commons, one file by an author not shown on the page, Category (2026) | Where a street photograph of Doha is |

- **Photographs:** none could be viewed; the fetch tool returns text only. One Commons category is cited as a place to look.
- **Texts:** all are summarised in the compiler's words. qat-11 was read from the repository's PDF.

## Gaps

- **No official table was opened.** The census figures come from the news agency's summary (qat-1), a press report (qat-2) and tables reproduced on a personal site (qat-3). The 2020 count of buildings and units by type was not found.
- **No statistics on roofs, finishes, colours or storeys.** Every such share is judgement; beige is from one essay (qat-12).
- **Workers' accommodation:** the number of people is known, the number and form of the buildings are not.
- **Compounds and attached houses** have no count. Shops, mid-rise offices, sheds and farm buildings are not described anywhere.
- **Tower uses** are known only for the 90 to 149 m band; the list gives no use for the 73 taller buildings.
- **Hex colours** are the compiler's reading of the word "beige".
- **Fetches that failed** (not cited): Gulf Times (403, two pages); AGBI (403); Commons category "Houses in Qatar" (404, the title was a guess); one catnaps page that has moved (not found).
