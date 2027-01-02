# Croatia (HRV): ordinary building styles

Croatia is a country of family houses: 59% of occupied dwellings are in buildings of one or two dwellings, and 76% of people live in a house. The official estimate of the stock counts 471,708 family houses and 290,689 multi-residential buildings, and the second figure is less urban than it sounds, because the average "multi-residential" building has under 200 m² of floor area. Buildings are masonry: solid brick inland and stone on the coast before 1940, concrete and hollow block afterwards, with precast panel estates in the cities from the late 1950s. Two thirds of buildings stand in continental Croatia and one third in the coastal climate zone. Beyond that, the statistics stop. Croatia's census records the dwelling's age and the kind of building, but not wall or roof material, roof form or storeys, and no photograph could be viewed. Most of the table is therefore empty, and what is said about the look of buildings comes from a few studies of single places.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `hrv-country`.

Data: [`tables/HRV-regions.csv`](tables/HRV-regions.csv), [`tables/HRV-classes.csv`](tables/HRV-classes.csv), [`tables/HRV-sources.csv`](tables/HRV-sources.csv). Source ids such as `hrv-4` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Croatia is surveyed as one region. A later split would start from these differences:

- **The Adriatic coast and islands:** stone walls of 30 to 60 cm before 1940 (hrv-4). The coastal climate zone (coldest month above 3 °C) holds 168,386 family houses and 103,767 multi-residential buildings, 36% of each (hrv-4).
- **Slavonia and Baranja:** long single-storey houses of rammed earth, adobe and brick, gable to the street (hrv-9).
- **Posavina, Turopolje and Hrvatsko zagorje:** houses of oak planks or beams (hrv-10, hrv-11, hrv-12).
- **Zagreb:** nearly a fifth of the population; a brick Lower Town of the late 19th and early 20th century and panel estates south of the Sava (hrv-7, hrv-14).

## National statistics

Occupied dwellings by kind of building and period of construction, census of 2021 (hrv-2). Unknown years are left out of the percentages.

| Period | One or two dwellings | Three or more dwellings |
|---|---:|---:|
| before 1946 | 8.1% | 9.3% |
| 1946 to 1970 | 23.3% | 23.2% |
| 1971 to 1990 | 36.7% | 36.5% |
| 1991 to 2010 | 24.8% | 23.4% |
| after 2010 | 7.2% | 7.5% |
| **Occupied dwellings** | **842,999** | **567,858** |

- **Kinds of building:** 46.0% of the 1,433,445 occupied dwellings are in buildings of one dwelling, 12.8% of two, 39.6% of three or more, 1.6% in non-residential buildings (hrv-2). In 2011 the shares were 48.5%, 13.8% and 37.6% of 1,496,558 (hrv-3).

The official estimate of the building stock (hrv-4, figures by the energy agency REGEA, 2017):

| Kind | Buildings | Floor area, m² | Mean, m² | Continental | Coastal |
|---|---:|---:|---:|---:|---:|
| Family houses (one or two dwellings, up to 400 m²) | 471,708 | 86,738,615 | 184 | 303,322 | 168,386 |
| Multi-residential (three or more dwellings) | 290,689 | 55,438,063 | 191 | 186,922 | 103,767 |
| Commercial | 44,728 | 36,540,459 | 817 | 29,968 | 14,760 |
| Public | 80,196 | 13,801,902 | 172 | 53,731 | 26,465 |

- **Age of that stock:** 13.7% of family houses date from before 1941, 32.1% from 1941 to 1970, 34.2% from 1971 to 1987, and 20.0% from 1988 to 2011 (hrv-4).
- **Urban and rural:** 56% of residential buildings are in urban areas (hrv-4).
- **New building, 2023 (hrv-5):** 3,404 one-dwelling buildings (199 m² each), 609 two-dwelling buildings, and 1,359 buildings of three or more dwellings holding 10,558 dwellings (7.8 each, 774 m² each); 215 industrial buildings and warehouses (2,247 m² each); 101 retail buildings (1,805 m²); 38 office buildings (1,549 m²); 90 hotels (1,065 m²).
- **Zagreb, residential buildings by structure (hrv-7):** unreinforced masonry about 52%, confined masonry about 39%, reinforced concrete about 8%, timber about 1%.

## `hrv-country`: the classes

- **`detached_house`**
  - **Construction by period (hrv-4):** to 1940, solid brick 30 to 60 cm thick, or stone on the coast, with timber floors; 1941 to 1970, the same beside thin reinforced concrete; from 1971, concrete and block with 2 to 4 cm of insulation.
  - **Family houses in Zagreb:** small masonry houses with timber roofs, often raised by a storey in confined masonry (hrv-7).
  - **Not known:** roof form and covering, render against bare block, storeys, colours. The draft pack's steep tiled gable inland and low barrel tile on the coast were not contradicted and not confirmed.
- **`terrace_row`**
  - No source separates row houses from other family houses. The row is empty.
- **`apartment`**
  - **Late 19th and early 20th century:** perimeter blocks of solid brick with timber floors, about five storeys of 3.5 to 4.0 m, ground-floor walls of 45 to 60 cm, in blocks of about 100 by 50 m (hrv-7).
  - **After 1945:** mass housing in masonry with concrete floors, some of it unreinforced; one block of 1960 has 11 storeys (hrv-7).
  - **From the late 1950s:** semi-precast panel systems by a Zagreb maker, used across Novi Zagreb (hrv-7, hrv-14, hrv-16); the largest block, of 1974, has 19 floors and 1,169 flats (hrv-15).
  - **Since 1990:** small buildings marketed as "urban villas", packed closely on Zagreb's slopes (hrv-25).
  - **Size:** the mean multi-residential building has 191 m² (hrv-4, hrv-8), so the typical one is a house with three or four flats.
- **`shop_commercial`**, **`office`**, **`industrial`**
  - Counts and mean sizes only (hrv-4, hrv-5). Nothing was found on their look. The office and industrial rows are empty.
- **`rural_farm`**
  - **Slavonia and Baranja (hrv-9):** single-storey, on the plot edge, much longer than wide (one house 6.5 by 29 m); the gable faces the street on 91 of 106 houses surveyed and the ridge runs along it on 15. Walls of 0.38 to 0.55 m in rammed earth, adobe or brick, limewashed, with a darker plinth. Gable roofs of 34 to 46° (mean 41°) in single-lap plain clay tile, eaves of 0.2 to 0.4 m. A veranda runs the length of the yard side.
  - **Posavina (hrv-10, hrv-12):** houses of oak planks, mostly two-storey with the living floor above, covered outside stairs and porches; gable roofs once thatched, then shingled, now plain tile. One village keeps more than 80.
  - **Hrvatsko zagorje (hrv-11):** oak-beam houses on stone footings, mostly single-storey, some over a stone cellar; gable roofs of rye thatch, cement tile or flat tile.
  - Modern farm sheds and the stone farm buildings of the coast were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/HRV-sources.csv`](tables/HRV-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| hrv-1 | S | DZS, 2021 census results, index | Finding the tables |
| hrv-2 | S | DZS, 2021 census, housing units | Dwellings by kind of building and period |
| hrv-3 | S | DZS, 2011 census, the same table | Check |
| hrv-4 | L | Ministry of Construction, renovation strategy 2017 | Stock estimates, construction by period |
| hrv-5 | S | DZS, completed buildings and dwellings 2023 | New buildings and their sizes |
| hrv-6 | S | Eurostat, Housing in Europe 2025 | People living in houses |
| hrv-7 | L | Zagreb structural typology (Buildings, 2024) | Zagreb building types |
| hrv-8 | L | Exposure model for Osijek (Sustainability, 2020) | Stock totals, mean sizes |
| hrv-9 | L | Earthen houses of Slavonia and Baranja (Buildings, 2024) | The house of the plain |
| hrv-10 | L | Ministry of Culture, Posavina wooden house handbook | Oak-plank houses |
| hrv-11 | L | Museums of Hrvatsko Zagorje, exhibition page | Zagorje houses |
| hrv-12 | L | Total Croatia News, Krapje | A wooden village |
| hrv-13 | L | Wikipedia, Architecture of Croatia | Dated housing; little else |
| hrv-14 | L | Wikipedia, Novi Zagreb | Estates |
| hrv-15 | L | Wikipedia, Mamutica | Largest panel block |
| hrv-16 | L | Hrčak, review of Jugomont systems (abstract) | Prefabrication |
| hrv-17 | L | Wikipedia, Donji grad (Zagreb) | Towers named |
| hrv-18 to hrv-27 | Ph | Wikimedia Commons: five category pages and five photograph pages (Brač, Konavle, a village house, two Zagreb apartment buildings) | Reference; pages read, images not viewed |

## Gaps

- **No statistics on wall or roof material, roof form or storeys.** The census does not ask. Every such cell is empty except the farm row, which describes traditional houses of the north and east only.
- **No colours, windows, balconies or shutters:** the photograph pages could be read only as text.
- **Houses left without render:** the draft pack gives them a seventh of houses. No figure was found for or against.
- **Row houses** are not separable from family houses.
- **The coast:** no study of the Dalmatian or Istrian house was read. A thesis on the Dalmatian house and the Ministry of Culture's book on traditional building were over the fetch size limit; a property site on house types refused (403).
- **Panel housing:** no count of dwellings or buildings in panel estates was found; the review of the maker's systems gave its abstract only.
- **Non-residential buildings:** counts and sizes only, and "commercial" in hrv-4 mixes shops, offices, hotels and private industry.
- **The stock estimate (hrv-4)** is an estimate built from yearbooks, not a register, and ends in 2011.
- **Also failed:** Wikipedia pages guessed for Split 3 and the Istrian stone hut (404); the national chamber's rural tourism catalogue (too large). A conference paper found by search turned out to be about Ljubljana and is not cited.
- **Köppen classes** are the compiler's, not from a source.
