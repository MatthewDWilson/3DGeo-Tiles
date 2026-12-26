# Tunisia (TUN): ordinary building styles

Tunisia is a country of low houses. In the 2024 census 49.1% of its 4.27 million dwellings were attached houses or floors of them, 26.1% villas, 15.9% traditional courtyard houses and only 8.4% apartments. Nearly all are built the same way: hollow extruded brick in a concrete frame under a flat concrete slab, which covered 96.4% of dwellings in 2014. Houses start with a ground floor and gain a first and sometimes a second floor over the years. The finished house is rendered and painted, white above all; the unfinished one shows bare red brick, concrete beams and starter bars. Tiled roofs and vaults together cover about 3% of dwellings. Apartment buildings are young, of four to nine floors, and concentrated in Greater Tunis and the coastal cities. The shares of dwelling types, roofs and building age below are census figures; colours and everything about shops, offices, industry and farms are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/TUN-regions.csv`](tables/TUN-regions.csv), [`tables/TUN-classes.csv`](tables/TUN-classes.csv), [`tables/TUN-sources.csv`](tables/TUN-sources.csv). Source ids such as `tun-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `tun-country`: Tunisia | whole country | Low flat-roofed houses of hollow brick in a concrete frame, white-rendered or left bare, mostly attached; few apartments. | none | medium |

The survey is at country level, at the owner's request. The parts that differ most, and would need their own region in a later pass:

- **Greater Tunis:** a quarter of the population; the European town laid out on a grid east of the medina from 1881; a belt of self-built suburbs since 1945; offices at the Berges du Lac (tun-14); six of the seven buildings of 16 floors or more (tun-17).
- **The medinas (Tunis, Sfax, Sousse, Kairouan):** courtyard houses with few outer windows on irregular lanes (tun-9, tun-13).
- **Djerba and the south-east:** windowless whitewashed courtyard houses under vaults and domes on scattered farm holdings (tun-10); stone granaries and pit houses inland (tun-9, tun-15).
- **The oases of the south-west:** facades of yellow-brown brick in geometric patterns at Tozeur (tun-12).
- **The north-west:** the wettest part, up to 1,000 mm of rain (tun-16). Nothing opened describes its houses.
- **Climate:** `BWh` is stated for Tozeur (tun-12). The other classes in the table are the compiler's reading of the zones in tun-16.

## National statistics

Dwellings by type, censuses of 2014 (tun-1) and 2024 (tun-2):

| Type of dwelling | 2014 | Share | 2024 | Share | Urban 2024 | Rural 2024 | Survey class |
|---|---:|---:|---:|---:|---:|---:|---|
| Attached house or a floor of one (*logement jumelé*) | 1,274,507 | 38.7% | 2,093,500 | 49.1% | 58.3% | 24.6% | `terrace_row` |
| Villa or duplex | 872,567 | 26.5% | 1,111,200 | 26.1% | 22.8% | 34.8% | `detached_house` |
| Courtyard house (*houch*, *dar arbi*, *borj*) | 835,839 | 25.4% | 677,700 | 15.9% | 7.1% | 39.2% | both |
| Apartment | 293,532 | 8.9% | 360,100 | 8.4% | 11.4% | 0.7% | `apartment` |
| Rudimentary | 13,456 | 0.4% | 23,200 | 0.5% | 0.4% | 0.8% | – |
| **All** | **3,289,901** | **100%** | **4,265,600** | **100%** | | | |

- **Reading the types:** the attached type was new in 2014 and takes in houses that earlier censuses counted as courtyard houses or villas (tun-1); studios move between rows in the two censuses. The fall of the courtyard house is partly real: of some 41,000 abandoned dwellings in 2014, 39% were *houch* and 23% *dar arbi* (tun-1).
- **Apartments over time (tun-1, tun-2):** 41,900 in 1975, 72,500 in 1984, 109,200 in 1994, 186,200 in 2004, 250,200 in 2014 in that series (293,532 in the annex table of the same volume) and 360,100 in 2024. So about 12% of today's apartments existed in 1975 and 30% in 1994.

Materials, covered area and age of dwellings, census of 2014 (tun-1), with covered area in 2024 (tun-2):

| Roof | All | Urban | Rural | | Completed | Share | | Covered area | 2014 | 2024 |
|---|---:|---:|---:|---|---|---:|---|---|---:|---:|
| Concrete slab | 96.4% | 97.7% | 93.0% | | 1955 or before | 5.6% | | under 50 m² | 8.8% | 4.0% |
| Wood, tile or vault | 3.3% | 2.1% | 6.3% | | 1956–1971 | 8.2% | | 50–99 m² | 35.3% | 33.6% |
| Other | 0.3% | 0.2% | 0.8% | | 1972–1986 | 18.2% | | 100–149 m² | 38.5% | 44.9% |
| | | | | | 1987–1999 | 22.8% | | 150–199 m² | 11.2% | 12.5% |
| | | | | | 2000–2014 | 45.2% | | 200 m² and over | 6.2% | 5.1% |

- **Walls:** stone or brick in 99.1% of dwellings in 2014 (tun-1); the census does not separate the two. In 2024, 99.8% had walls and roofs of stone, brick, slab or concrete (tun-2).
- **The MICS file of 2011-12 (tun-4, tun-5; case counts, not weighted):** roofs of cement 97.8%, tiles 0.9%; outer walls of cement 61.0%, brick 26.3%, stone in lime or cement 9.3%, cement block 2.8%. The compiler reads "cement" as a cement-faced wall and "brick" as brick left bare; that is a judgement.
- **Occupancy in 2024:** 80.7% of dwellings occupied, 10.0% vacant, 9.0% second homes or homes of households abroad (tun-2).
- **What is missing:** the census counts dwellings, not buildings, and has no storeys. No count of shops, offices or industrial buildings was found.

## The classes

- **`detached_house`**
  - Villas are the fastest-growing type in the 2000s, on plots of 300 to 900 m², generally of two to four floors, some with a dwelling on each floor (tun-6). The census counts each floor as a dwelling.
  - The courtyard house is built around a court that gives light and air, on one or two floors; it is two fifths of rural dwellings (tun-2, tun-6).
  - Hollow extruded brick is used at every level of building, from self-built extensions to infill in engineered frames; older walls are of stone or fired brick in lime, older roofs of wood beams or shallow tile vaults (tun-6).
  - Facades often look unfinished: bare brick, concrete beams, starter bars. The ground floor is painted first, in white or colours, or faced in stucco or stone (tun-7). A southern self-built quarter went from stone to red hollow brick and cement after 1960 (tun-8).
  - Colour: whitewash on Djerba and in the medinas (tun-10, tun-18); white with blue shutters and doors at Sidi Bou Said since the 1920s (tun-11).
- **`terrace_row`**
  - Half of all dwellings and 58.3% of urban ones (tun-2). Most houses in Tunis have a first floor and some a second; public rehousing schemes of the 1980s gave ground-floor houses for owners to extend by up to two levels (tun-7).
  - Private individuals build the large majority of new dwellings; formal architecture is put at 35% of what is built (tun-6, tun-7).
  - Medina houses stand on plots of about 600 m² with roof terraces in use (tun-13).
- **`apartment`**
  - Buildings are usually of four to nine floors with two to four flats a floor, built by developers and by the state companies; the national housing company had built about 261,000 dwellings of all kinds by 2010 (tun-6).
  - Social housing blocks of up to ten floors stand unpainted; residents decorate the loggias (tun-7).
  - The European town of Tunis dates from 1881 (tun-9, tun-14); its buildings are at most a small part of the 12% of apartments older than 1975.
- **`shop_commercial`:** small shops along medina streets (tun-13); stores and cafés on the main avenue of Tunis (tun-14). Nothing else was found.
- **`office`:** seven buildings of 16 floors or more, hotels, banks and one government building, 1971 to 2018 (tun-17); offices at the Berges du Lac (tun-14).
- **`industrial`:** nothing found.
- **`rural_farm`:** the Djerba holding of 2 to 5 ha with its courtyard house, workshops, barns and oil press (tun-10); roofs of wood, tile or vault on 6.3% of rural dwellings (tun-1). Farm buildings elsewhere are not described.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| tun-1 | statistics | INS, census 2014, volume 6 (dwellings) | Types, materials, area, age, apartments since 1975 |
| tun-2, tun-3 | statistics | INS, Flash Logements, September 2025; press account | Types, area and occupancy in 2024 |
| tun-4, tun-5 | statistics | MICS 2011-12, household file (World Bank Microdata Library) | Roof and wall materials |
| tun-6 | literature | D. Sims, Tunisia Housing Profile, UN-Habitat, 2011 | Housing types, builders, materials |
| tun-7, tun-8 | literature | Khaldi 2015; Abachi 1999 | Self-built facades in Tunis; a self-built quarter of Tozeur |
| tun-9 to tun-18 | literature | Wikipedia articles (English and French); Arab America | Vernacular types, Djerba, Sidi Bou Said, Tozeur, the medina, Tunis, climate, tall buildings |
| tun-19 | dataset | GEM Global Exposure Model, Africa | No figures for Tunisia on the page |
| tun-20 to tun-24 | photo | Wikimedia Commons: two categories and three files | Reference only; licences in the table |

## Gaps

- **The 2014 census volume was read through a rough text dump** of the file; one of its fonts lost digits, so only figures that appear cleanly (the annex tables and the tables quoted above) were used.
- **No storeys, no buildings:** the census counts dwellings. Storey counts rest on two descriptions (tun-6, tun-7).
- **Bare brick against render** is a reading of one survey answer and of one study of Tunis.
- **No photograph could be viewed.** Only the pages of Wikimedia Commons were read, so every colour is judgement.
- **Pitched roofs in the north-west, vaults in the Sahel:** the census lumps wood, tile and vault; nothing opened separates them.
- **Shops, offices, industry and farm buildings:** no evidence beyond a few sentences.
- **Not opened:** the housing-finance yearbook profile and the UNESCO page for Djerba refused the request; a thesis on informal quarters of Greater Tunis sat behind a bot check; a study of the garden houses of Sfax was too large to fetch.
