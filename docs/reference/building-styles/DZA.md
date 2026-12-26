# Algeria (DZA): ordinary building styles

Most Algerians live in houses, and most of those are one kind of house: a concrete frame filled with hollow clay brick, two or three floors over a ground floor kept for a garage or a shop, under a flat slab roof, built by its owner a floor at a time. Many stand for years in bare brick; the rest are faced in cement render and painted. In the 2008 census 60.3% of occupied dwellings were individual houses, 19.1% were in apartment buildings, 13.8% were traditional houses and 4.0% precarious. Since 1999 the state has built housing on a very large scale: more public rental and other programme flats were completed between 1999 and 2018 than the country had apartments in 2008, so the typical apartment block is now a rendered state housing block, not a colonial building. Roofs are flat: eight households in ten live under a concrete slab, and only about one in twenty under tiles. Shares of materials below rest on household surveys; colours and everything about shops, offices, industry and farms are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/DZA-regions.csv`](tables/DZA-regions.csv), [`tables/DZA-classes.csv`](tables/DZA-classes.csv), [`tables/DZA-sources.csv`](tables/DZA-sources.csv). Source ids such as `dza-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `dza-country`: Algeria | whole country | Flat-roofed frame houses over a garage or shop, in bare hollow brick or cement render; ranks of rendered state housing blocks; tiles only in a minority. | none | medium |

The survey is at country level, at the owner's request. The parts that differ most, and would need their own region in a later pass:

- **Algiers and the colonial-era coastal centres (Oran, Annaba, Constantine):** stone-walled apartment buildings of four to six storeys from before the 1950s (dza-9), boulevards and arcaded streets on the model of Paris (dza-20), the old town of Algiers with its lime-finished patio houses (dza-16), and the only towers (dza-23).
- **Kabylie and the Aurès:** stone houses with pitched tiled roofs in Kabylie, now largely replaced by concrete houses (dza-14, dza-15); flat-roofed mud-brick houses in the Aurès (dza-15).
- **The high plateaux and the steppe:** dry, with cold winters (dza-21); regular low houses (dza-10).
- **The Sahara:** whitewashed hill towns of the M'zab (dza-15, dza-17), domed gypsum houses of the Souf (dza-19), oasis towns growing by private subdivisions (dza-18).
- **Climate:** `BWh` is stated for El Oued (dza-19). The other classes in the table are the compiler's reading of the zones in dza-21: 400 to 670 mm of rain on the coast and the Tell, 15 mm at Adrar.

## National statistics

Type of construction, censuses of 1998 and 2008. Dwellings are from a table drawn from the census by the authors of dza-2; population is from the national report (dza-1).

| Type of construction | Occupied dwellings 2008 | Share | Population 2008 | Population 1998 |
|---|---:|---:|---:|---:|
| Individual house | 3,198,252 | 60.3% | 63.2% | 55.0% |
| Apartment building | 1,015,751 | 19.1% | 15.4% | 13.1% |
| Traditional house | 734,394 | 13.8% | 14.5% | 20.0% |
| Precarious | 209,734 | 4.0% | 3.6% | 4.8% |
| Other and not stated | 146,213 | 2.8% | 3.3% | 7.1% |
| **All** | **5,304,344** | **100%** | | |

Materials of households' dwellings, MICS files (dza-3 to dza-6). These are case counts of the survey files, not weighted results; shares are of valid cases.

| Roof | 2012-13 | 2018-19 | | Outer walls | 2012-13 | 2018-19 |
|---|---:|---:|---|---|---:|---:|
| Cement, reinforced concrete | 80.9% | 86.3% | | Cement | – | 57.0% |
| Zinc or fibre-cement sheet | 7.9% | 6.5% | | Brick | 49.5% | 22.0% |
| Tiles | 6.4% | 5.0% | | Concrete block | 31.2% | 7.6% |
| Wood planks | 2.2% | 1.2% | | Concrete wall | – | 5.5% |
| Thatch or palm | 1.0% | 0.4% | | Stone in lime or cement | 9.3% | 4.5% |
| Other | 1.5% | 0.6% | | Stone in mud | 1.9% | 1.3% |
| | | | | Dried earth | 5.6% | 1.2% |

- **Reading the walls:** the 2018-19 questionnaire added the answers "cement" and "concrete wall". The compiler reads "cement" as a cement-faced (rendered) wall and "brick" and "concrete block" as walls left bare. That reading is a judgement; the two surveys cannot be compared answer by answer.
- **Dwellings completed 1999 to March 2018, as the minister reported them (dza-7):** rural housing 1,583,000; public rental 1,176,000; LPP and LPA 456,000; self-build 448,000; AADL rent-to-own 156,000; free promotional 138,000. The stated total was 3.6 million; the items sum to about 4.0 million.
- **What that says about apartments:** about 1.9 million programme flats were completed in 1999 to 2018, against 1.0 million occupied flats in 2008. The `eras` cell of the apartment row is that arithmetic, not a table.
- **Other counts:** 561,000 precarious dwellings were counted in 2007 (dza-1). The urban share of the population was 31.4% in 1966, 66% in 2008 and 70% in 2018 (dza-10).
- **Why `stock_share` is empty for houses:** the census does not say which individual houses stand alone and which are built wall to wall. No count of shops, offices or industrial buildings was found.

## The classes

- **`detached_house`**
  - The frame house: one to three storeys, three typical, about 15 by 10 m; upper floors of 3 m and a ground floor of 4 to 5 m for parking or trade; hollow clay tile infill; built since the 1980s without an engineer (dza-8). Its authors put it at 60 to 70% of the housing of the north; the census gives 60.3% for all individual houses.
  - Houses are lived in for years behind bare brick; a 2008 law on finishing them had little effect (dza-12). Self-build is put at about 80% of the urban fabric by the head of the order of architects (dza-13), an estimate.
  - The house has turned from rooms around a yard to rooms facing outward, then grown by filling the plot and adding floors (dza-10).
  - Traditional houses were 13.8% of dwellings in 2008 and falling (dza-1, dza-2): tile-roofed stone houses in Kabylie, flat-roofed earth houses in the Aurès and the south (dza-10, dza-15).
  - Sheet roofs (6.5 to 8% of households) are commoner than tiled roofs (5 to 6%).
- **`terrace_row`**
  - The same frame house built wall to wall in subdivisions; plots over 500 m² in one studied at Oran, with garages turned into shops (dza-2).
  - Medina houses: attached, one street front, a patio, about two floors on 30 to 60 m², lime finish, an earth roof terrace, upper rooms jettied over the lane; 1,200 counted in Algiers in 1962, many since lost (dza-16).
- **`apartment`**
  - State housing since 1999 is the bulk of the stock (dza-7). Flats of three rooms (70 m²) and four rooms (85 m²) in the rent-to-own programme (dza-22). No source opened gives the height or finish of these blocks.
  - ZHUN estates of the 1970s and 1980s: repeated prefabricated blocks set apart on open ground (dza-10, dza-11); residents bar the balconies and loggias (dza-11).
  - Colonial buildings: four to six storeys of 3.5 m, about 25 by 15 m, rubble stone walls, tiles on timber, openings a quarter of the wall (dza-9).
- **`shop_commercial`:** trade at the foot of houses (dza-2, dza-8); arcaded streets in central Algiers (dza-20). Nothing else was found.
- **`office`:** towers of 21 to 37 floors, nearly all since 2009, in Algiers and Oran only (dza-23). Nothing on ordinary offices.
- **`industrial`:** nothing found; the exposure model's page gives only a national building count (dza-24).
- **`rural_farm`:** 1.58 million aided rural houses since 1999 (dza-7); concrete has replaced stone and tile in Kabyle villages (dza-14). Farm buildings themselves are not described anywhere.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| dza-1 | statistics | Algeria, National Report on Housing for Habitat III, 2014 | Population by type of construction 1998 and 2008; precarious dwellings |
| dza-2 | statistics | Bendeddouche, Yamani and Aït Amirat, Insaniyat 108, 2025 | Dwellings by type, census 2008; subdivisions at Oran |
| dza-3 to dza-6 | statistics | MICS 2012-13 and 2018-19, household files (World Bank Microdata Library) | Roof and wall materials |
| dza-7 | statistics | Algérie Eco, 22 June 2018 | Dwellings completed 1999 to 2018 by programme |
| dza-8, dza-9 | literature | World Housing Encyclopedia reports 103 and 75 | The frame house; the colonial apartment building |
| dza-10, dza-11 | literature | Sétif course notes after M. Côte; Naceur and Farhi 2003 | House types and their change; ZHUN estates |
| dza-12 to dza-14 | literature | Algérie360, 2014 and 2024 | Unfinished houses; self-build; Kabyle villages |
| dza-15 to dza-23 | literature | Wikipedia articles (English and French) | Vernacular types, the Casbah, the M'zab, the Souf, Algiers, climate, AADL, towers |
| dza-24 | dataset | GEM Global Exposure Model, Africa | Modelled building count |
| dza-25 to dza-28 | photo | Wikimedia Commons: two categories and two files | Reference only; licences in the table |

## Gaps

- **No table of the national statistics office was opened.** The census figures come through a journal article and a government report; the office's own housing volume and any table of storeys or building age were not found.
- **The wall answers are ambiguous** between structure and finish, so the split between bare brick and render is a reading.
- **Programme figures are a minister's statement** reported by the press, and their items do not sum to the stated total.
- **No photograph could be viewed.** Only the pages of Wikimedia Commons were read, so every colour is judgement.
- **Shops, offices, industry and farm buildings:** no evidence beyond a few sentences.
- **The height of state housing blocks and towers** is not in any source opened.
- **Not opened:** the housing-finance yearbook profile and the UN rapporteur's report on housing in Algeria refused the request; a press summary of the 2008 census refused; the World Housing Encyclopedia's own site returned an error and its reports were read on a mirror.
