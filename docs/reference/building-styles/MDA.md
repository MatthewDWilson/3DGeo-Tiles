# Moldova (MDA): ordinary building styles

Moldova is a country of houses. The 2024 census counted more than 1.12 million residential buildings, 97.7% of them individual houses and 81% in villages; apartment buildings number about 9,800 and are under 1% of the stock, mostly in Chișinău. By dwellings the picture is less lopsided: in 2014, 72.5% of 1,236,575 dwellings were in individual or row houses and 27.5% were flats. The walls are of stone, which in Moldova mostly means the sawn shell-limestone block (cotileț), or of clay: stone dominates in the centre and Chișinău, clay in the south and Gagauzia. Most of the stock was built between 1946 and 1990; only about 13% after 1990. Roof covering, colours and windows rest on judgement and a few descriptions; no photograph could be viewed.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `mda-country`.

Data: [`tables/MDA-regions.csv`](tables/MDA-regions.csv), [`tables/MDA-classes.csv`](tables/MDA-classes.csv), [`tables/MDA-sources.csv`](tables/MDA-sources.csv). Source ids such as `mda-2` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Moldova is surveyed as one region. A later split would start from these differences:

- **Chișinău:** about a quarter of the housing stock and a third of the people; 16.5% of its stock built in 1991-2000 and 15.3% in 2001-2010, against 9.1% and 4.6% nationally (mda-2); about 70% of new residential floor area over 15 years (mda-7); the "city of white stone" (mda-10).
- **The centre against the south:** stone houses in the central districts, clay houses in the south and Gagauzia (mda-3); carved gable ornaments ("spears") on village houses of the south (mda-11).
- **Transnistria:** outside the census figures used here.

## National statistics

Census 2014 (mda-1), all dwellings:

| | Dwellings | Share |
|---|---:|---:|
| In individual and row houses | 897,027 | 72.5% |
| Flats (including family-type hostels) | 339,548 | 27.5% |
| **All** | **1,236,575** | **100%** |
| of which urban | 487,430 | 39.4% |

- **Wall material (mda-1):** the infographic gives the national split of dwellings as stone or brick 48.1%, adobe (chirpici) 36.8%, concrete or monolithic 13.9% and other (wood, mixed) 1.2%, and an urban split with stone or brick 61.0% and concrete 34.5%. The text layer of the infographic is scrambled, so which figure belongs to which label is the compiler's reading; the national split is consistent with the statement that clay and stone are the main materials (mda-3).
- **Residential buildings, census 2024 (mda-2):** over 1.12 million, 97.7% individual houses; 81% rural, 18.7% urban.
- **Apartment buildings by storeys, 2024 (mda-2):** about 9,800: five storeys 30.4%, two storeys 25.8%, nine 10.9%, ten or more 10.9%, the rest three, four and six to eight; the tallest has 24.
- **Residential buildings by period, 2024 (mda-2):** 1946-1960 22.0%, 1961-1970 18.9%, 1971-1980 18.7%, 1981-1990 15.3%, 1991-2000 9.1%, 2001-2010 4.6%; the remaining 11.4% are before 1946 or after 2010, not split in the source.
- **Stock and new building (mda-4 to mda-7):** 1,331.3 thousand dwellings and 91.2 million m2 on 1 January 2024; 4,800 dwellings completed in 2014; about 4,900 flats in 2023 and a historic low since.
- **Why `stock_share` is of buildings:** the 2024 figures are of residential buildings; they are used for the house, row and apartment classes.

## Classes

- **`detached_house`** (97.7% of residential buildings)
  - **Walls:** stone (sawn limestone, used in masonry for over 60 years, mda-9) or adobe; near half each in the table, derived by the compiler from mda-1 and mda-3.
  - **Form:** mostly one storey; old houses whitewashed or painted blue (mda-14), with moulded plaster surrounds round windows and doors and wooden cut-outs on the gables (mda-12); carved or sheet-metal gable ornaments in the south (mda-11).
  - **Roof:** hip against gable and the covering (fibre-cement sheet, metal) are judgement.
  - **Eras:** those of all residential buildings (mda-2).
- **`terrace_row`**: row houses are counted with individual houses (mda-1). The compiler puts the two-storey apartment buildings, about 2,500, here.
- **`apartment`** (about 7,300 buildings of three storeys or more; 27.5% of dwellings)
  - Khrushchev series of four to five storeys until 1962, then panel series; the nine-storey series 143 designed in Chișinău (mda-8). In urban dwellings stone or brick outnumbers concrete about 61 to 35 (mda-1).
  - More than half the apartment buildings of Chișinău had no major repair for 35 years by 2010 (mda-8).
  - 74.3% of Chișinău households live in dwellings of 1951-1990 (mda-10).
- **`shop_commercial`**, **`office`**, **`industrial`**, **`rural_farm`**: no source found. 81% of residential buildings are rural (mda-2), but farmsteads, yard outbuildings and collective-farm sheds are not described.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| mda-1 | S | NBS, census 2014 infographic on dwellings | Houses and flats; wall material; urban share |
| mda-2 | S | Logos Press, census 2024 (English) | Buildings, houses, rural share, blocks by storeys, periods |
| mda-3 | S | Logos Press, census 2024 (Romanian) | Wall materials by area; storeys of blocks |
| mda-4 to mda-6 | S | NBS, dwelling stock 2014 and 2024; dwellings built 2014 | Stock and new building |
| mda-7 | L | Logos Press, housing construction low | Completions; Chișinău's share |
| mda-8 | L | Boroushkina and Sapunova 2023, Docomomo Journal 68 | Soviet series, periods, condition |
| mda-9 | L | Albu 2021 (abstract) | The limestone block |
| mda-10 | L | Wikipedia, Chișinău | White stone; Soviet-period dwellings; climate |
| mda-11, mda-12 | L | RFE/RL; a travel blog | Gable ornaments; plaster surrounds |
| mda-13, mda-14 | Ph | Wikimedia Commons: one category, one photograph page | Reference; pages read, images not viewed |

## Gaps

- **Wall material by type of building:** not found; the house and apartment splits are derived from totals whose labels had to be read from a scrambled layout.
- **Roofs:** no statistic on roof form or covering.
- **Census 2024 tables:** only news reports of them were read; the NBS release pages opened carried totals only.
- **Non-residential:** nothing on shops, offices, factories, wineries or farm buildings.
- **Photographs:** pages read as text only; colours are judgement.
- **Sources that failed:** the UNECE country profile of 2015 (403); an ethnographic museum page on the Moldovan house (no answer); a guessed Wikipedia list of tall buildings (404); a guessed Commons photograph page (404).
- **Köppen class** Dfa for Chișinău is from mda-10; Dfb for the north is the compiler's.
