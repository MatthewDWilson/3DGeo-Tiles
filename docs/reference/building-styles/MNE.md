# Montenegro (MNE): ordinary building styles

Montenegro counted 392,909 dwellings in 2023, and only 285,734 of them are for permanent housing: 89,083 are for seasonal use, most of them on the coast. Of the dwellings lived in all year, 55% are in houses of one or two dwellings, 3% in row houses and 41% in buildings of three or more. Walls are of block (63%), brick (17%) and stone (9%). A third of the dwellings were built since 2001, and in Budva more than half. Most blocks are low: one dwelling in twenty is above the fourth floor. A household survey saw ceramic tiles on seven roofs in ten and sheet metal on one in eight. The six coastal municipalities hold 41% of all dwellings, the centre with Podgorica 37% and the mountain north 21%, and the three build differently: stone and channel tile by the sea, blocks in Podgorica and Nikšić, wood and metal roofs in the mountains. Nothing official describes finishes, roof forms or colours, and no building register exists.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `mne-country`.

Data: [`tables/MNE-regions.csv`](tables/MNE-regions.csv), [`tables/MNE-classes.csv`](tables/MNE-classes.csv), [`tables/MNE-sources.csv`](tables/MNE-sources.csv). Source ids such as `mne-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Montenegro is surveyed as one region, though its three parts differ more than a national mix can show. A later split would follow them:

- **The coast** (Herceg Novi, Kotor, Tivat, Budva, Bar, Ulcinj; climate Csa, mne-28):
  - 162,298 dwellings, 41% of the country's, and most of the seasonal ones (mne-2).
  - Old houses of grey limestone under channel tiles, with green shutters (mne-7, mne-9); walled old towns of Venetian time, repaired after the 1979 earthquake (mne-21, mne-24, mne-27).
  - The newest stock: 58% of Budva's lived-in dwellings date from 2001 or later, and tall buildings replace the small houses of the early 1990s (mne-1, mne-24).
- **The centre** (Podgorica, Nikšić, Danilovgrad, Cetinje, Zeta, Tuzi; Csa and Cfa at Podgorica, Cfb at Cetinje and Nikšić):
  - 146,272 dwellings, 37% (mne-2). Podgorica alone has 86,886.
  - Podgorica was heavily bombed in the Second World War and rebuilt as Titograd (mne-20); Nikšić has a planned core of low row houses ringed by tall socialist blocks (mne-25); Cetinje has street-front houses of the 1870s to 1914 (mne-22).
  - Stone is common in Cetinje and the karst villages (mne-1, mne-8).
- **The mountain north** (thirteen municipalities from Pljevlja to Plav; Dfb):
  - 84,339 dwellings, 21% (mne-2). Individual houses are masonry; recent blocks of flats are of reinforced concrete (mne-14).
  - Wood and wood-with-stone walls are common in Žabljak, Pljevlja, Kolašin and Bijelo Polje (census chart, mne-1). Old houses: huts, log houses, wattle houses, stone houses and towers (mne-10, mne-11).
  - Snow lies about 120 days a year on Durmitor (mne-26).

## National statistics

Dwellings for permanent housing, census of 2023 (mne-1; 285,734 dwellings, 21,920,079 m²):

| Kind of building | Dwellings | Share | | Outer walls | Share |
|---|---:|---:|---|---|---:|
| One dwelling | 111,967 | 39.2% | | Blocks | 62.8% |
| Two dwellings, one above the other | 38,728 | 13.6% | | Brick | 17.1% |
| Semi-detached pair | 7,685 | 2.7% | | Stone | 8.7% |
| Row house (three or more joined) | 9,842 | 3.4% | | Other (wood, mixed, prefabricated) | 10.5% |
| Three to nine dwellings | 32,281 | 11.3% | | No data | 0.9% |
| Ten or more dwellings | 85,105 | 29.8% | | | |

| Built | Dwellings | Share | | Floor of the dwelling | Share |
|---|---:|---:|---|---|---:|
| To 1945 | 12,583 | 4.4% | | Ground floor | 43.6% |
| 1946 to 1960 | 19,912 | 7.0% | | First floor | 24.8% |
| 1961 to 1980 | 74,728 | 26.2% | | Second floor | 8.8% |
| 1981 to 2000 | 76,593 | 26.8% | | Third and fourth floors | 9.1% |
| 2001 to 2011 | 45,232 | 15.8% | | Fifth to ninth floors | 5.1% |
| 2012 to 2023 | 47,759 | 16.7% | | Tenth floor or higher | 0.3% |
| Unknown | 8,885 | 3.1% | | Attic, two floors, basement, no data | 8.3% |

- **Use (mne-2):** of all 392,909 dwellings, 72.7% are for permanent housing, 22.7% for seasonal use and 4.3% only for business; a quarter of the permanent ones are vacant.
- **Size (mne-3):** an occupied dwelling has 79.3 m² on average, with 2.9 people.
- **Towns (mne-4):** 179,000 of the 286,000 permanent dwellings are in urban settlements. Companies finish 1,200 to 1,700 dwellings a year.
- **By municipality (mne-1):** the oldest stock is in Cetinje (22% of dwellings from before 1946); the newest in Budva and Podgorica (24% of Podgorica's dwellings date from 2012-2023).

Households in the survey of 2018, as the interviewer saw them (mne-5, mne-6; 3,826 households, case counts without weights, flats included):

| Roof | Share | | Outer wall | Share |
|---|---:|---|---|---:|
| Ceramic tiles | 71.4% | | Bricks | 34.4% |
| Metal | 12.9% | | Cement | 30.8% |
| Cement | 10.5% | | Cement blocks | 21.1% |
| Asbestos or fibre cement | 3.1% | | Stone with mortar | 7.8% |
| Shingles, wood, other, none | 2.1% | | Wood, stone with mud, other | 5.9% |

## `mne-country`: the classes

- **`detached_house`**
  - **Stock:** 55% of lived-in dwellings; one in four of those dwellings is in a house of two dwellings, one above the other (mne-1). The draft pack had no such count.
  - **Walls:** block, then brick, then stone (mne-1). The census gives the structure and the survey does not separate render from bare block, so the finish is not known.
  - **Roofs:** tile on about seven in ten, sheet metal on one in eight, cement (flat concrete roofs) on one in ten (mne-5).
  - **Without permits:** up to a third of the housing stock; 62,000 applications to legalise since 2017 (mne-17).
  - **Not known:** roof forms, colours, windows, balconies, sizes of ordinary houses.
- **`terrace_row`**
  - 3.4% of dwellings (mne-1). Low row houses in the core of Nikšić (mne-25); ground-floor houses and houses with attics along the streets of Cetinje (mne-22).
- **`apartment`**
  - 41% of lived-in dwellings, three quarters of them in buildings of ten or more dwellings (mne-1).
  - **Height:** dwellings on the fifth floor or higher are 5.4% of all, on the tenth or higher 0.3% (mne-1). The draft pack's blocks were taller.
  - **Age:** not given by kind of building; Podgorica and Budva have the youngest stock (mne-1).
  - **Not known:** roofs, finishes, balconies, colours. Holiday flats are outside the permanent count but are a fifth of all dwellings (mne-2).
- **`shop_commercial`**, **`office`**, **`industrial`**
  - Nothing found beyond the names of hotels and works (mne-20, mne-25).
- **`rural_farm`** (old village houses; nothing on modern farm buildings)
  - **Bay of Kotor (mne-7):** grey limestone walls of 50 to 100 cm; a cellar, a floor and a lived-in loft; 9 to 13 m by 6 to 8 m; two-pitch roofs of 25 to 32 degrees, of stone slab until tile replaced it from the early 1900s; green shutters; stone balconies in the seaside settlements.
  - **Paštrovići (mne-9):** hewn stone walls of 50 to 80 cm, a single-pitch roof of channel tiles following the slope, windows in stone frames taking 10 to 15% of the front, a terrace under a pergola.
  - **Skadar Lake (mne-8):** small stone ground-floor houses with one or two windows.
  - **North-east (mne-11):** huts, log houses on the ground or over a cellar, wattle houses, stone houses, towers; roofs once of rye straw, less often shingle.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/MNE-sources.csv`](tables/MNE-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mne-1 to mne-3 | S | MONSTAT, 2023 census: three releases on dwellings | Kind of building, walls, period, floor, use, size |
| mne-4 | S | MONSTAT, Statistical Yearbook 2025, construction | Town share, yearly completions |
| mne-5, mne-6 | S | Household survey (MICS) 2018, roof and wall variables | Roof covering and walls as seen |
| mne-7, mne-8, mne-9 | L | Sustainability 2019 and 2022; Tehnički vjesnik 2019 | Stone houses of the coast and Skadar Lake |
| mne-10, mne-11, mne-12 | L | Overview of traditional houses; two Novi Sad papers | House kinds by region |
| mne-13 to mne-16 | L | Four papers on seismic exposure | Structure by period; lack of a register |
| mne-17 | L | UNECE, 2026 | Building without permits |
| mne-18 | L | Prostor 2021 (abstract) | Rural settlements by region |
| mne-19 to mne-29 | L | Wikipedia: architecture, Podgorica, Kotor, Cetinje, Perast, Budva, Nikšić, Žabljak, the 1979 earthquake, geography, katun | Towns, periods, climate |
| mne-30, mne-31 | Ph | Wikimedia Commons: one category, one photograph page | Reference; pages read, images not viewed |

## Gaps

- **No statistics on roof form, wall finish or colour,** and none on buildings as distinct from dwellings: the stock shares in the table are shares of dwellings.
- **The census periods and wall materials are not split by kind of building,** so the eras of houses and of blocks are not known separately.
- **Seasonal dwellings** (89,083) are counted but not described: their kind of building, age and place within the coast were not read.
- **The household survey figures are case counts without weights;** its wall classes mix structure and finish.
- **Ordinary houses and blocks are not described in any source read;** the literature covers old stone houses. Houses left without render, mountain houses with steep metal roofs and coastal houses built to let rooms, all in the draft pack, have no source.
- **Non-residential and farm buildings:** nothing. Summer herders' huts (katuns) are named, not described (mne-29).
- **Photographs:** pages could be read only as text.
- **Sources that failed:** a journal paper on masonry building classes (503); a paper on a journal repository (over the fetch size limit); a disaster-risk profile (403); a news article on traditional houses (500). A further census release, on installations, was read and holds nothing on the look of buildings.
- **Köppen classes** are those the pages give for the coast, Podgorica, Cetinje, Nikšić and Žabljak.
