# Vietnam (VNM): ordinary building styles

Vietnam is a country of individual houses: in the 2019 census 97.8% of households lived in a single house and 2.2% in an apartment building. Most houses are plastered and painted brick. Two thirds of the households sampled in 2020-2021 had brick walls, and their roofs were sheet metal (46%), a concrete slab (25%), fibre-cement sheet (14%) or clay tile (14%). In towns the usual house is the narrow street house (tube house, shop house) on a plot about 4 m wide and 20 m deep, from one storey under sheet metal on the urban fringe to four or five storeys under a concrete roof. Three quarters of dwellings were first used after 2000. Shares of roof forms, storeys and all colours below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. This page is at country level only: one region, `vnm-country`. See the [method](README.md).

Data: [`tables/VNM-regions.csv`](tables/VNM-regions.csv), [`tables/VNM-classes.csv`](tables/VNM-classes.csv), [`tables/VNM-sources.csv`](tables/VNM-sources.csv). Source ids such as `vnm-3` refer to the last file and to the [sources](#sources) table.

## Which parts of the country differ most

The country is not split into regions in this pass. A later split would follow these lines (households, 2019 census, vnm-2):

| Area | Less permanent or simple houses | In apartment buildings | What differs |
|---|---:|---:|---|
| Whole country | 6.9% | 2.2% | |
| Urban / rural | 1.8% / 9.7% | 5.8% / 0.3% | |
| Northern midlands and mountains | 15.6% | 0.3% | Timber stilt houses, earth walls (vnm-17, vnm-25); 42% simple houses in Ha Giang |
| Red River delta | 0.7% | 4.6% | Brick throughout; Hanoi has 12.9% of households in apartments (23.0% of its urban households) |
| North and south central coast | 2.7% | 0.6% | Single-storey brick houses under tile or sheet, built against typhoons (vnm-6, vnm-10) |
| Central highlands | 9.7% | 0.2% | Timber houses |
| South-east | 1.6% | 4.6% | Ho Chi Minh City has 8.2% in apartments; rented rooms |
| Mekong delta | 19.2% | 0.2% | Timber-framed houses with board, sheet or leaf walls, some on stilts (vnm-9); 35% simple houses in Ca Mau |

## National statistics

- **House type (vnm-2):** single houses 97.8% of households, apartment buildings 2.2%. The census class "single house" holds detached and street houses together.
- **Sturdiness (vnm-1, vnm-2):** 93.1% of households in permanent or semi-permanent houses. The classes count how many of columns, walls and roof are of sturdy materials (vnm-5, vnm-6).
- **Age (vnm-1):** 76.8% of households live in dwellings first used since 2000, and 37.1% of those in dwellings of the last ten years. Floor area is 23.2 m² of floor area per person; 20.1 m² in apartments.
- **Roof and wall material (vnm-3, vnm-4):** unweighted counts of 13,359 sample households, 2020-2021. They are not population estimates, and the published weighted table could not be fetched.

| Roof | Share | Wall | Share |
|---|---:|---|---:|
| Metal sheet | 46.2% | Bricks | 66.6% |
| Cement (concrete slab) | 24.7% | Wood planks, reused wood, plywood | 12.0% |
| Cement fibre sheet | 13.7% | Cement blocks | 6.3% |
| Ceramic tile | 13.5% | Covered adobe, dirt | 5.8% |
| Thatch, palm, bamboo, mat | 1.6% | Cement, stone with mortar | 3.7% |
| Other | 0.3% | Cane or palm, other | 5.6% |

- **Urban stock in 2009 (vnm-5):** permanent 41% (mostly shop houses; apartments of all kinds perhaps 10% of the urban stock), semi-permanent 53%, temporary 3.3%, simple 2.6%. About three quarters of all housing was built by its owners.

## `detached_house`

- **Rural brick house:** one storey, load-bearing brick walls, a roof of corrugated sheet or clay tile; called a grade-four house (vnm-6). Bamboo, timber and thatch gave way to brick, tile and sheet as incomes rose (vnm-6).
- **Three-bay house:** single storey, three bays in a row, a deep veranda, a clay or cement tile roof; in the centre and south a later form of about 1970-1995 pushes one bay forward into an L (vnm-10). Scored cement render, limewash in yellow or off-white, doors and shutters in blue or green (vnm-10).
- **Timber houses:** timber-framed houses of the Mekong delta with walls of boards, plywood, corrugated sheet or nipa leaf, on the ground or on stilts beside rivers (vnm-9); stilt houses of the mountains (vnm-17, vnm-19). Wood and plant walls are about 14% of the sample (vnm-4).
- **Newer houses:** two-storey flat-roofed houses and houses with steep tiled hip roofs are widely built, but no source read describes or counts them. Villas are few (vnm-5).
- **In the table:** roof and wall materials are the national sample for all households. Roof forms, storeys and colours are judgement.

## `terrace_row`

- **Street house (tube house, shop house):** called the archetypal urban dwelling (vnm-5) and the type that dominates Vietnamese cities (vnm-7, vnm-8, vnm-16).
  - **Old:** 2-4 m wide, 20-60 m deep, two storeys, tile roof, timber beams, courtyards (vnm-7); ground floor plus one at most (vnm-5).
  - **Since 1986:** plots of about 4 m by 20-25 m fully built over, a concrete frame with brick walls 110-200 mm thick, a concrete roof, four floors on average and five the legal limit, though seven and more are found (vnm-5, vnm-7). One source puts it at about 75% of the housing stock (vnm-7); this was not checked against statistics.
- **Fringe house:** the small semi-permanent house of the urban edge, about 3 m by 15 m, one storey or two, red brick walls, a sheet metal roof on a timber or steel frame; also rows of single rooms for rent, about 3 m by 20 m. This class was 53% of the urban stock in 2009 (vnm-5).
- **Colours:** described only as bright (vnm-16). Hex values are judgement.

## `apartment`

- **Share:** 2.2% of households; 5.8% in urban areas (vnm-2, vnm-12).
- **State blocks:** built 1954-1985 for state employees in the north, three to five storeys, shared kitchens and toilets, now much extended by their residents (vnm-7).
- **Since 2000:** resettlement and social housing of six to thirteen floors; developers' towers averaging nineteen floors (vnm-5).
- **Mini apartment blocks:** five to ten floors on a house plot, built privately and often above the permitted height. About 2,000 in Hanoi; over 60,000 buildings with 600,000 flats counted in Ho Chi Minh City under a wider definition (vnm-13). One Hanoi block had ten storeys and 45 flats on under 200 m² (vnm-14).

## `shop_commercial`

- The shop is the ground floor of a street house, open to the pavement; even houses on minor streets trade from their frontage (vnm-5, vnm-18). Old shop houses survive in Hanoi, Nam Dinh and Hoi An (vnm-22, vnm-24).
- Markets, retail sheds and shopping centres: no source found. The row is judgement.

## `office`

- About 115 buildings of 150 m or more, with 32 to 81 floors, all finished since 2010; 49 in Hanoi and 37 in Ho Chi Minh City (vnm-20). The list mixes offices, hotels and flats. Mid-rise offices: no source found; materials are judgement.

## `industrial`

- 563 industrial parks in 61 provinces in 2022, of which 292 operate; most are in the south-east, the Red River delta and the central coast, with ready-built factories and warehouses for rent (vnm-15). No source read describes the buildings. The row is judgement.

## `rural_farm`

- Farmhouses are the rural houses described under `detached_house`. A Red River delta farm has the dwelling and an animal building on two sides of a yard (vnm-23). Mountain houses include earth-walled Hmong houses (vnm-25) and timber stilt houses (vnm-17).
- Livestock sheds, stores and other farm buildings: no source found.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/VNM-sources.csv`](tables/VNM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| vnm-1 | S | General Statistics Office, 2019 census press release | Simple houses, age of dwellings, floor area |
| vnm-2 | S | General Statistics Office, 2019 census completed results, table 16 | House type and sturdiness by region and province |
| vnm-3, vnm-4 | S | MICS 2020-2021, roof and wall variables (World Bank Microdata Library) | Roof and wall material, sample counts |
| vnm-5 | L | UN-Habitat, Viet Nam Housing Sector Profile, 2014 | Urban typology, dimensions, 2009 shares |
| vnm-6 | L | Tran Tuan Anh and others, IIED working paper, 2013 | Grade-four house, central Vietnam |
| vnm-7 | L | Nguyen, Bokel and van den Dobbelsteen, 2016 | Old and new tube houses, state blocks |
| vnm-8 | L | To Kien, 2008 (abstract) | Street house since 1986 |
| vnm-9 | L | Pham Phi Phuong and others, 2024 | Mekong delta timber houses |
| vnm-10 | L | Hoi An heritage centre, 2026 | Three-bay house, colours |
| vnm-11 | L | Anh-Vu Le and others, 2026 (abstract) | Background only |
| vnm-12 to vnm-14 | L | VnExpress International, 2023 | Apartment share; mini apartment blocks |
| vnm-15 | L | Vietnam Briefing, 2023 | Industrial parks |
| vnm-16 to vnm-20 | L | Wikipedia: Tube house; Vietnamese architecture; Shophouse; Stilt house; tallest buildings | Form, traditions, towers |
| vnm-21, vnm-22 | Ph | Commons categories: Houses in Vietnam; Shophouses in Vietnam | Where photographs were found |
| vnm-23 | Ph | Red River delta farm; Jean-Pierre Dalbéra; CC BY 2.0 | Farm layout |
| vnm-24 | Ph | 126 Minh Khai, Nam Dinh; I Love Triệu Đà; CC BY-SA 4.0 | Old street house |
| vnm-25 | Ph | House building in northern Vietnam; Alfred Boc; public domain | Earth-walled mountain house |

- **Photographs:** only the text of each file page could be read, not the image. They support what a type is, not its colours. None is copied. Texts are summarised in the compiler's words.

## Gaps

- **No statistic separates detached from street houses,** gives storeys, or gives roof form. The census class is "single house".
- **Roof and wall materials are unweighted sample counts.** The weighted survey report was refused (see below); the census volume read has no material table.
- **"Covered adobe" (4.7%)** in the wall table is unexplained; it may be plastered earth or wattle walls. It is entered as `adobe`.
- **Every colour is judgement.** No photograph could be viewed and only one text names colours (vnm-10). Windows, balconies, eaves and storey heights are left empty.
- **Newer house types** (flat-roofed two-storey houses, steep tiled "Thai" roofs, villas) are known to the compiler but appear in no source read.
- **Non-residential buildings:** nothing beyond counts of industrial parks and tall buildings.
- **The 75% share of tube houses** (vnm-7) and the Ho Chi Minh City count of mini apartment buildings (vnm-13) use unclear definitions. Köppen classes are the compiler's.
- **Fetches that failed** (not cited):
  - The weighted MICS 2020-2021 report: refused (403) at the survey programme's file store, and over the fetch size limit at IPUMS. ISET's 2012 paper on housing types in central Vietnam and a Can Tho city page on delta houses (404); a preventionweb copy of an ISET case study (download page only).
  - Development Workshop France's impact study at World Habitat (403); a University of Huddersfield thesis and a preprint on mapping rural buildings (bot protection). Vietnamese Wikipedia pages on the tube house and the grade-four house (404; the titles were guesses); the Commons category "Tube houses in Vietnam" (404).
