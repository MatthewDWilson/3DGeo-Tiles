# Jordan (JOR): ordinary building styles

Jordan's ordinary buildings are flat-roofed, of concrete and cement block, and pale. The 2015 census counted 794,949 conventional buildings (jor-1): 489,364 houses (*dar*), 288,491 buildings of flats (*amarah*) and 17,094 villas. Houses are plain: half have walls of cement block and a quarter of concrete, and seven in ten have one floor. Buildings of flats are the stone ones: nearly half are faced in cut limestone, as Amman's law has required on facades since the 1970s (jor-12). Flats hold 86% of all housing units (jor-3), so the street of a Jordanian city is mostly two- to four-floor blocks of flats in white or cream stone, with one- and two-floor block houses round them. Shares of materials and floors below are census counts; colours and roofs are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `jor-country`.

Data: [`tables/JOR-regions.csv`](tables/JOR-regions.csv), [`tables/JOR-classes.csv`](tables/JOR-classes.csv), [`tables/JOR-sources.csv`](tables/JOR-sources.csv). Source ids such as `jor-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Greater Amman and Zarqa:** most buildings of flats and most stone. Amman's zoning sets plots of 1,000, 750, 500 and 300 m2 for residential zones A to D, four floors and 15 m (jor-5); towers stand only at Abdali and a few other sites (jor-13).
- **Urban and rural:** 18% of buildings are rural, and 89% of those are houses (jor-2).
- **The north (Irbid, Mafraq):** white and reddish limestone near Irbid and black volcanic stone further east (jor-11, jor-17).
- **Salt:** a late Ottoman town of yellow limestone houses with tall arched windows, listed by UNESCO in 2021 (jor-15).
- **Jordan Valley:** one-storey flat-roofed adobe rows in the past (jor-14); farming country today.
- **Camps:** the refugee camps began as tents and prefabricated shelters and were rebuilt by their residents in concrete (jor-16).

## Statistics

Conventional buildings, census 2015 (jor-1):

| | Dar (house) | Amarah (flats) | Villa | All |
|---|---:|---:|---:|---:|
| Buildings | 489,364 | 288,491 | 17,094 | 794,949 |
| Cut stone | 11% | 31% | 91% | 20% |
| Cut stone with concrete | 9% | 17% | 4% | 12% |
| Concrete | 28% | 24% | 2% | 26% |
| Cement block | 50% | 27% | 3% | 41% |
| Mud and stone, other | 2% | 1% | 0% | 1% |
| One floor | 70% | 9% | 24% | 47% |
| Two floors | 30% | 32% | 61% | 31% |
| Three to five floors | 0% | 56% | 15% | 21% |
| Six floors or more | 0% | 4% | 0% | 1% |

- **Age (jor-2):** 18.6% of buildings have no year. Of the rest, 1.8% were founded before 1960, 13.6% in 1960-1979, 38.1% in 1980-1999 and 46.5% in 2000-2015.
- **Housing units (jor-3):** 2,342,455, of which 1,959,369 apartments, 299,704 dar, 16,970 villas, 38,469 caravans and 5,014 tents; 549,131 were not occupied. A dar building often holds more than one unit.
- **Household surveys (jor-7 to jor-9):** unweighted cases agree on the mix. Apartments are 46% to 55% of households and houses 42% to 47%; cement block is the commonest wall (72% of JLMPS 2010 cases). These are sample counts, not population figures.
- **Archetypes (jor-6):** an urban building of flats of five floors with two units a floor, an urban house of two floors and a rural house of one floor hold 84% of buildings in a study built on the census.

## Building classes

- **`detached_house`**
  - The *dar*: a house of one floor (70%) or two, of cement block (50%) or concrete (28%), with a flat concrete roof (jor-1). The census does not say whether the walls are rendered; bare block and rendered block are both judgement. Upper floors are added later; a third of new units were built without a permit before construction (jor-5).
  - **Villas:** few (2% of buildings) but nearly all of cut stone, mostly two floors (jor-1). Amman's zone A plot is 1,000 m2 with 5 to 7 m setbacks (jor-5).
  - **Stone colours:** white Ma'an and Ajlun limestone, white and yellow from Salt, white and reddish from Irbid; dressed by hand until the 1960s, rough-pitched (*mufajjar*) from the 1980s, sawn and polished since the 1990s (jor-11).
- **`terrace_row`**
  - No census class. Amman's zoning has attached plots of 500 m2 (two floors) and popular attached plots of 150 m2 (three floors) (jor-5). Old Salt and the camps are wall to wall (jor-15, jor-16).
- **`apartment`**
  - The *amarah*: three floors is the commonest (34%), then two (32%); 4% have six or more (jor-1). Amman caps residential buildings at four floors above the street, with flats below on sloping plots, and most have a balcony on every floor but the ground (jor-13).
  - **Walls:** 48% stone (cut stone or cut stone with concrete), 25% concrete, 27% cement block (jor-1). Stone is white or beige (jor-13).
- **`shop_commercial`**
  - Not described beyond polished stone and large blocks on commercial buildings (jor-11) and stone, plastic or glass cladding (jor-13).
- **`office`**
  - Abdali's first phase has seven towers and its second two more; Jordan Gate has two (jor-13). No list of tall buildings could be opened.
- **`industrial`**
  - No evidence.
- **`rural_farm`**
  - Rural buildings are mostly houses (jor-2). Old valley houses are flat-roofed adobe of one storey (jor-14). No farm building is described.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/JOR-sources.csv`](tables/JOR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| jor-1 | S | Department of Statistics (Jordan), Population and Housing Census 2015, table 1.12: conventional buildings by number of floors, type of building, main material of external walls, urban/rural and governorate (2015) | 794,949 conventional buildings: dar (house) 489,364, amarah (building of flats) 288,491, villa 17,094 |
| jor-2 | S | Department of Statistics (Jordan), Population and Housing Census 2015, table 1.3: conventional buildings by year of laying foundations, type of building, urban/rural and governorate (2015) | Buildings by period of foundation for each type |
| jor-3 | S | Department of Statistics (Jordan), Population and Housing Census 2015, table 2.16: housing units, households and persons by type of housing unit, urban/rural and governorate (2015) | 2,342,455 housing units: apartments 1,959,369, dar 299,704, villas 16,970, caravans 38,469, tents 5,014 |
| jor-4 | D | Department of Statistics (Jordan), Population and Housing Census 2015: list of tables (2015) | Index of the census building and housing tables |
| jor-5 | L | World Bank, Jordan Housing Sector Review (Housing Sector Assessment) (n.d. (data to 2017)) | Greater Amman zoning: plots of 1,000, 750, 500 and 300 m2 for residential A to D, four floors, 15 m, setbacks |
| jor-6 | L | R. Alasmar, Y. Schwartz, E. Burman, CIBSE Technical Symposium, Evaluation of Energy Performance of the Most Prevalent Housing Archetypes in Jordan (2022) | Three archetypes hold 88% of units and 84% of buildings: urban apartment building of 5 floors with 2 units a floor, urban house of 2 floors, rural house of 1 floor |
| jor-7 | S | Economic Research Forum data portal, Labor Market Panel Survey (JLMPS) 2010: type of dominant material for the exterior walls of the building (2010) | Unweighted cases: cut stone 14.8%, concrete 13.0%, cement bricks 72.1%, mud bricks and stones 0.2% |
| jor-8 | S | Economic Research Forum data portal, Labor Market Panel Survey (JLMPS) 2016: type of housing (q301) (2016) | Unweighted cases: apartment 45.7%, house 46.5%, villa 0.7%, hut 2.6%, temporary shelter 1.0% |
| jor-9 | S | Economic Research Forum data portal, National Child Labour Survey 2016: type of dwelling (HA1) (2016) | Unweighted households: apartment 55.0%, private house 41.6%, villa 0.4%, caravan 2.8% |
| jor-10 | D | World Bank Microdata Library, Population and Family Health Survey 2017-2018: main wall material (hv214) (2018) | Wall categories used in Jordan (cement bricks, cut stones, cut stone and concrete, concrete, mud bricks) |
| jor-11 | L | M. Shaer, Center for the Study of the Built Environment, Stone as Wall Paper: The Evolution of Stone as a Sheathing Material in Twentieth-Century Amman (2000 (page 2021)) | Limestone is almost always the cladding in Amman |
| jor-12 | L | C. Ghisleni, ArchDaily, Amman Architecture City Guide: 11 projects in a capital shaped by migration and stone (2026) | Local limestone on facades required by law since the 1970s |
| jor-13 | L | Wikipedia, Amman (2026) | Residential buildings limited to four floors above the street, faced in white or beige stone, balconies on every floor but the ground |
| jor-14 | L | Wikipedia, Architecture of Jordan (2026) | Vernacular: dry-stone highland villages |
| jor-15 | L | Wikipedia, As-Salt (2026) | Late Ottoman houses of yellow limestone with tall arched windows |
| jor-16 | L | Wikipedia, Baqa'a refugee camp (2026) | Tents replaced by 8,048 prefabricated shelters in 1969-1971, since rebuilt by residents in concrete |
| jor-17 | L | Wikipedia, Umm el-Jimal (2026) | Basalt as the building stone of the north-east |
| jor-18 | Ph | Wikimedia Commons, various authors, Category:Houses in Jordan (2026) | Where house photographs are |
| jor-19 | Ph | Wikimedia Commons, various authors, Category:Houses in Amman (2026) | Where photographs of Amman houses are (22 files) |

- **Photographs:** none could be viewed; the fetch tool returns text only. Two Commons categories are cited as places to look.
- **Texts:** all are summarised in the compiler's words. The census tables were read from the statistics office's PDFs with a local text extractor.

## Gaps

- **Roofs:** no source opened gives roof material or form. The health survey records the roof (jor-10), but its report refused the request (403). Flat concrete roofs everywhere are judgement.
- **Rendered or bare:** the census records the structure of the wall (block, concrete), not its finish. How many block houses are plastered or painted is not known.
- **Non-residential buildings** (shops, offices, factories, farm buildings) have no statistics and almost no description.
- **Hex colours** are the compiler's reading of written descriptions of the stone (jor-11, jor-13), not of photographs.
- **Fetches that failed** (not cited): the health survey report on the DHS site (403); the list of tallest buildings in Jordan (404); a Wageningen news page on valley greenhouses (404); UN-Habitat's 2024 land and housing report (its PDF text could not be extracted). JLMPS 2016's wall question uses categories (bricks, reinforced concrete) that do not match the census and was not used.
