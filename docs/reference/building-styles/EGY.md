# Egypt (EGY): ordinary building styles

Almost every ordinary building in Egypt has a flat roof and a reinforced-concrete frame filled with fired red brick. Most are left bare, the grey frame showing between the brick panels; the rest are rendered in beige. The commonest building is a family building of three or four floors, built wall to wall along the Nile valley and in the Delta, with taller informal blocks in greater Cairo. Three quarters of households in the 2017 census sample live in an apartment, and the census counted 16.18 million buildings holding 43.2 million units. The desert new towns add beige compounds of villas and apartment blocks. Mud brick, once the village norm, has largely gone. Statistics were found only for the type of dwelling, the number of buildings and who builds; shares of materials, storeys and colours below are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/EGY-regions.csv`](tables/EGY-regions.csv), [`tables/EGY-classes.csv`](tables/EGY-classes.csv), [`tables/EGY-sources.csv`](tables/EGY-sources.csv). Source ids such as `egy-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `egy-country`: Egypt | whole country | Flat-roofed frame and red-brick buildings, bare or beige, along the Nile; beige compounds in the desert new towns. | none | low |

The survey is at country level, at the owner's request. The parts that differ most, and would need their own region in a later pass:

- **Greater Cairo:** the tallest and densest informal blocks; 60% of the country's informal housing (egy-14); the European-style centre of about 1870–1930 (egy-16).
- **Alexandria and the north coast:** the only part with winter rain, 20–200 mm a year (egy-18); white was the colour ordered for coastal governorates in 2019 (egy-24).
- **The Delta villages:** the densest belt of family buildings in frame and red brick (egy-11).
- **Upper Egypt and Nubia:** light beige in the 2019 order (egy-24); the last mud brick, Nubian vaults and pigeon towers (egy-21, egy-22, egy-23).
- **The desert new towns:** 49 towns in four generations since 1977 (egy-13), with gated compounds, malls and factory zones (egy-15, egy-19).
- **Sinai, the Red Sea and the oases:** nothing was opened on them beyond one photograph title of an oasis earth town (egy-27).
- **Climate:** hot desert, `BWh`, for essentially the whole country (egy-18).

## National statistics

Households by type of dwelling. These are case counts of the public census sample files, which the portal warns are not weighted population results (egy-1, egy-3).

| Type of dwelling | 2006 | 2017 |
|---|---:|---:|
| Apartment | 70.7% | 75.7% |
| House | 15.8% | 12.3% |
| Villa | 5.4% | (not a category) |
| One or more separate rooms | 2.1% | 6.7% |
| Rooms in a housing unit | 5.8% | 2.6% |
| One floor or more | 0% | 2.4% |
| Other | 0.3% | 0.2% |

Buildings and units, census 2017 as reported in the press (egy-4, egy-5):

| Measure | Value |
|---|---:|
| Buildings, 2017 | 16.18 million |
| Buildings, 2006 | 11.59 million |
| Buildings in residential use | 13.5 million |
| Buildings in business use | about 833,000 |
| Units of all kinds | 43.2 million |
| Completed buildings fully occupied, partly occupied, vacant | 59.5%, 22.1%, 12.3% |
| Vacant, unfinished or closed housing units | 12.8 million |

- **What they say:** a building holds about 2.7 units on average, so the typical "apartment" is a floor of a small family building, not a flat in a large block. More than a quarter of all buildings were built between 2006 and 2017.
- **Who builds:** of 738,000 units built in 2020/21, 54% were informal private, 23% formal private and 23% public; over two thirds of housing built in 2008–2018 was informal (egy-12).
- **Not found:** the census recorded floors, units, year of the oldest part and building material for every building (egy-2), but no table of them could be opened. `stock_share` is empty in every row.

## The common pattern

- **Structure:** a reinforced-concrete frame with fired-brick or cement-brick panels dominates building, in villages too (egy-10).
- **Bare brick:** exteriors are often left unfinished, with the frame and the brick courses showing (egy-11). In January 2019 the government ordered unfinished facades to be painted: white for the coast, light beige for Upper Egypt, dark beige for greater Cairo (egy-24). Red-brick buildings house up to 11 million people in Cairo, about two thirds of the city (egy-25).
- **Roofs:** flat slabs. No source gives a share of pitched roofs; the few per cent in the tables stand for tiled compound villas and are judgement.
- **Colours:** brick red, and the beige and white of the 2019 order. All hex values are the compiler's.

## The classes

- **`detached_house`**
  - Free-standing family houses at village edges, and villas in the compounds of the new towns (egy-15).
  - One to four floors, frame and red brick, bare or rendered; wealthier owners plaster and paint (egy-11).
  - Households in a "house" fell from 15.8% to 12.3% between the two census samples (egy-1, egy-3); the census does not say whether a house stands alone.
- **`terrace_row`**
  - The family building: three or four floors, attached on three sides, upper floors and balconies cantilevered over the lane, light from small wells (egy-11).
  - It replaced the one-storey mud-brick house: in the early 1970s about 75% of village dwellings had one storey and 25% two (egy-11).
  - The split of 0.60 brick to 0.37 render is judgement.
- **`apartment`**
  - Informal blocks on former farmland in greater Cairo, in bare brick; rendered private blocks; public walk-up estates; apartment blocks of the new towns (egy-12, egy-13, egy-15).
  - The European-style blocks of downtown Cairo, in Beaux-Arts and revival styles, are a small protected district (egy-16).
  - The exposure model puts nearly all residential buildings at one to three storeys (egy-8). It is a model with even splits between classes, and it also assigns a large share to stone and earth, which the literature does not support (egy-10); it was used only as a check on height.
- **`shop_commercial`**
  - Mostly ground floors of residential buildings; malls in the new towns (egy-15). No description of shop buildings was found; the row is nearly empty.
- **`office`**
  - The new capital's business district: 18 towers of about 55 to 394 m; the tallest has 77 floors, an office tower 35 and a residential tower 49 (egy-17). Older offices are in the centre of Cairo (egy-16).
- **`industrial`**
  - Factory zones of the new towns: 5,083 factories on about 70 km² at 10th of Ramadan (egy-19). Their construction is not described; the exposure model classes about 27% of industrial buildings as steel (egy-8).
- **`rural_farm`**
  - The old farm dwelling: one storey of sun-dried mud brick with straw, rooms round a yard, a roof of palm or casuarina poles, reeds and mud, small windows above eye level (egy-11).
  - Now mostly frame and fired brick (egy-10, egy-11). Mud-brick vaults survive in Nubia and in revival projects (egy-21, egy-22); fortress-like pigeon towers stand in Upper Egypt (egy-23).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/EGY-sources.csv`](tables/EGY-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| egy-1, egy-2 | S | Census 2017 sample on the ERF data portal | Type of dwelling; what was recorded |
| egy-3 | S | Census 2006 sample on the ERF data portal | Type of dwelling |
| egy-4, egy-5 | S | Invest-Gate; Egyptian Streets (reporting CAPMAS) | Buildings, units, vacancy |
| egy-6 | S | CAPMAS presentation at a UN conference | Census stages |
| egy-7 to egy-9 | D | GEM global exposure model, Egypt | Modelled classes and storeys; licence |
| egy-10 | L | Mohamed and Mahmoud 2023 | Frame and brick dominate; earth building gone |
| egy-11 | L | Mahgoub 2000 | Village house, old and new |
| egy-12 to egy-23 | L | Wikipedia: housing, new towns, Cairo, climate and others | Context named in the text |
| egy-24, egy-25 | L | Al-Monitor; Arab News, 2019 | The order to paint; colours; Cairo's red brick |
| egy-26 | L | UN-Habitat housing profile page | Scope only |
| egy-27 to egy-30 | Ph | Wikimedia Commons categories and one file | What is photographed; no shares |

- **Photographs:** three category pages and one file page were read, as reference only. The images themselves could not be viewed, so no colour rests on a photograph. Nothing is copied.
- **Texts:** all statistics, papers and articles are summarised in the compiler's words.

## Gaps

- **No table of wall material, floors or building age.** The census has them; the CAPMAS site could not be reached. Every material share and every storey range is literature or judgement.
- **Type of dwelling is from sample case counts,** not published tables, and "apartment" covers both family buildings and large blocks.
- **Bare brick against render:** the best-known feature of the stock has no number that could be opened and checked.
- **Non-residential buildings:** one count of buildings in business use; nothing on their look. **Colours:** none measured and none read from an image.
- **Regions:** Alexandria, Upper Egypt, Nubia, Sinai and the oases are described from a line or two each.
- **Fetches that failed** (not cited):
  - CAPMAS census catalogue (host not found) and the CAPMAS results file (no answer).
  - The 2014 Demographic and Health Survey report (403); its variable pages listed categories without counts.
  - UN-Habitat's Egypt housing profile, both copies (over the size limit); the World Bank housing demand survey (500).
  - The UCL case study of Cairo's informal housing, a University of Minnesota thesis and a paper on bearing walls (403 each); a Springer chapter (503); Ahram Online (403); PreventionWeb's risk profile (403).
  - Two PDFs opened but gave no readable text: a paper on rural earth architecture and a Wilson Center paper on Cairo.
  - The IPUMS page for the 2006 dwelling type showed no codes; two Wikipedia titles did not exist.
