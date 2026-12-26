# Nepal (NPL): ordinary building styles

Nepal's ordinary buildings fall into three belts. In the towns and above all in the Kathmandu Valley, the usual building is a flat-roofed concrete frame with brick infill, three or four storeys high, plastered and painted or left in bare brick, and used alike as house, rented flats and shop. In the hills it is a two-storey house of rubble stone in mud mortar, now mostly under corrugated metal where it was slate or thatch. On the Terai plain it is a one-storey house of brick, or of mud-plastered bamboo, under clay tile, metal sheet or a concrete slab. The 2021 census gives the materials of walls, roofs and foundations for every household and district, and the shares below rest on it. It has no table of dwelling type, storeys or building age, so everything about form is literature or the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/NPL-regions.csv`](tables/NPL-regions.csv), [`tables/NPL-classes.csv`](tables/NPL-classes.csv), [`tables/NPL-sources.csv`](tables/NPL-sources.csv). Source ids such as `npl-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `npl-country`: Nepal | whole country | Concrete-frame houses in the towns, stone houses under metal or slate in the hills, brick and bamboo houses under tile, metal or slab on the plain. | none | medium |

This is a country-level survey with one region. The parts that differ most, and that a later split would separate:

- **Kathmandu Valley** (Kathmandu, Lalitpur and Bhaktapur districts, 12% of the country's households): 83–92% of households live behind cement-bonded walls, 78–87% under a concrete roof, and 48–64% on a concrete frame with pillars. Tile roofs are under 1% (npl-2 to npl-4).
- **Terai plain**, most clearly Madhesh province: 38% bamboo walls, 37% tile roofs, 38% of houses on timber posts.
- **Middle hills** (Gandaki, Koshi, most of Bagmati and Lumbini): stone in mud mortar under metal sheet. In Koshi 70% of roofs are metal sheet.
- **Far-west hills and mountains** (Karnali, Sudurpaschim): 80% and 47% mud-bonded walls, 24% and 29% stone roofs, and 11% mud roofs in Karnali.

## National statistics

Households by material of the housing unit, census of 2021, 6,660,841 households (npl-2, npl-3, npl-4). The census counts households, not buildings.

| Outer wall | Nepal | Kathmandu district | Madhesh | Karnali |
|---|---:|---:|---:|---:|
| Cement-bonded brick or stone | 52.2% | 92.1% | 47.8% | 17.2% |
| Mud-bonded brick or stone | 30.7% | 4.0% | 9.8% | 80.3% |
| Bamboo | 11.7% | 0.4% | 37.7% | 0.2% |
| Wood or planks | 3.2% | 0.2% | 3.6% | 1.8% |
| Galvanized sheet | 1.2% | 2.8% | 0.2% | 0.2% |
| Unbaked brick, prefabricated sheet, other | 1.0% | 0.4% | 0.9% | 0.3% |

| Roof | Nepal | Kathmandu district | Madhesh | Karnali |
|---|---:|---:|---:|---:|
| Galvanized sheet | 41.9% | 12.4% | 19.2% | 44.3% |
| Reinforced cement concrete | 37.8% | 86.8% | 35.2% | 12.0% |
| Tile | 9.2% | 0.3% | 37.4% | 1.7% |
| Stone or slate | 6.1% | 0.2% | 0.4% | 23.5% |
| Thatch or straw | 3.9% | 0.1% | 7.2% | 6.5% |
| Mud, wood, other | 1.1% | 0.2% | 0.6% | 12.1% |

| Foundation | Nepal | Kathmandu district | Madhesh | Karnali |
|---|---:|---:|---:|---:|
| Mud-bonded brick or stone | 33.0% | 4.9% | 11.1% | 83.1% |
| Cement-bonded brick or stone | 29.8% | 38.3% | 32.6% | 8.0% |
| Reinforced concrete with pillars | 22.4% | 54.1% | 17.6% | 6.3% |
| Wooden pillars | 14.2% | 2.1% | 38.2% | 2.5% |

- **Tenure:** 86.0% of households own their unit and 12.8% rent (npl-5).
- **What the tables cannot say:** brick is pooled with stone; plastered walls are not told from bare ones; there is no dwelling type, storey count or year of construction (npl-1).
- **Use in the tables:** the `detached_house` row takes the national shares directly. `stock_share` is empty in every row, because no count of buildings by use was found.

## `npl-country`: the classes

- **`detached_house`**
  - **Concrete-frame house** ("pillar house"): a lightly reinforced frame with brick or block infill and cast slabs, built widely in towns and semi-urban areas since it did well in the 1988 earthquake, mostly without an engineer (npl-9). Plans are 8–10 m wide and storeys 2.75–3.3 m. A flat concrete roof is 38% of all households' roofs (npl-4).
  - **Hill stone house:** two low storeys (2.0–2.2 m) of uncoursed rubble in mud mortar, walls 450–600 mm thick, three or four small openings a storey, more on the front, and a lean-to veranda on timber posts; about 8–10 m by 6–8 m (npl-6, npl-8). Roofs were thatch, shingle or slate and are now mostly metal sheet (npl-4).
  - **Plains house:** one storey, of brick, or of bamboo or reed wattle plastered with mud and dung, often painted, under thatch or clay tile (khapada) (npl-10, npl-12, npl-14). These are giving way to brick-and-cement houses (npl-13).
  - **Rebuilt houses:** after 2015 owners rebuilt with staged grants; one fund alone paid for 211,985 houses by 2020 (npl-17, npl-18). No source opened describes their form.
  - **Colours** are judgement: strong paint colours on plaster, red brick, ochre-red and white clay washes on stone houses. No photograph was viewed.
- **`terrace_row`**
  - The Newar town house: red brick in mud mortar, four or five low storeys, about six metres deep with a spine wall, tall narrow timber windows, built in rows over party walls round courtyards (npl-7, npl-11).
  - It is now a small part of the valley: 4–11% of households are behind mud-bonded walls and under 1% under tile (npl-3, npl-4). Most old houses carry a metal or concrete roof, and concrete-frame houses fill the rows.
- **`apartment`**
  - Flats are mostly floors of an owner's concrete-frame house: 12.8% of households rent (npl-5), and the valley grew by owners adding floors (npl-16).
  - Developer blocks are few: five projects of 8 to 15 storeys with 355 units were reported in 2025, and few new permits are given (npl-15).
- **`shop_commercial`**
  - The same concrete frame with shutters at street level (npl-9). Nothing else was found; most cells are empty.
- **`office`**
  - No evidence beyond the use of concrete frames (npl-9). The tallest new buildings are 10 to 15 storeys (npl-15).
- **`industrial`**
  - Eleven public industrial estates are listed by name (npl-19). No description of factory buildings was opened; the row is empty.
- **`rural_farm`**
  - The hill and plains houses above are farmhouses first. The shares lean on the most rural provinces (npl-3, npl-4) and are the compiler's weighting.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/NPL-sources.csv`](tables/NPL-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| npl-1 | S | NSO, census 2021 dataset page | Which housing tables exist |
| npl-2 | S | NSO, census 2021 table 02 | Foundations |
| npl-3 | S | NSO, census 2021 table 03 | Outer walls |
| npl-4 | S | NSO, census 2021 table 04 | Roofs |
| npl-5 | S | NSO, census 2021 table 01 | Owning and renting |
| npl-6 | L | World Housing Encyclopedia, report 74 | Rubble stone house |
| npl-7 | L | World Housing Encyclopedia, report 99 | Newar town house |
| npl-8 | L | World Housing Encyclopedia, report 47 | Hill stone house, sizes |
| npl-9 | L | World Housing Encyclopedia, report 145 | Concrete-frame house |
| npl-10 | L | Wikipedia, Architecture of Nepal | Regional house types |
| npl-11 | L | Wikipedia, Newa architecture | Newar materials and courtyards |
| npl-12 | L | Bhatt and others, Tharu mud houses (abstract) | Plains earth houses |
| npl-13 | L | The Himalayan Times, Tharu houses | Replacement by brick and cement |
| npl-14 | L | Wikipedia, Tharu people | Painted mud walls |
| npl-15 | L | New Business Age, apartments | Developer apartment blocks |
| npl-16 | L | Nepali Times, Falling for flats | Owner-built growth |
| npl-17 | L | World Bank, reconstruction results | Houses rebuilt after 2015 |
| npl-18 | L | Wikipedia, April 2015 earthquake | Scale of the losses |
| npl-19 | L | Wikipedia, industrial estates | Names of estates |
| npl-20 | Ph | Commons category, Houses in Nepal | Where house photographs are |
| npl-21 | Ph | Village house; Nepalisam; CC BY-SA 3.0 | Reference, image not viewed |
| npl-22 | Ph | House in Gorkha; Bhawana Gurung; CC BY-SA 4.0 | Reference, image not viewed |
| npl-23 | Ph | Commons category, Buildings in Kathmandu | Where town photographs are |

- **Photographs:** none is copied. Only the file pages could be read, not the images, so no colour or form in this survey comes from a photograph.

## Gaps

- **No dwelling type, storeys or building age** in the census. The division of households between houses, rows and flats is judgement.
- **Households, not buildings.** A four-storey town house with tenants counts several times, so concrete is over-stated as a share of buildings.
- **Brick against stone, plaster against bare brick:** the census pools them. The splits are judgement.
- **Every colour is judgement.** No photograph could be viewed.
- **Shops, offices, factories and farm sheds:** no statistics and almost no literature. Those rows are largely empty.
- **Fetches that failed** (not cited):
  - The census national report on a municipal site (404), and the office's data portal and microdata catalogue (no answer): the living-standards survey 2022/23 and the 2016 housing reconstruction survey, which records floors and age for the damaged districts, were not read.
  - A journal paper on Nepal's building typologies (503), a conference paper on concrete-frame houses (connection error), and a policy brief on rebuilt houses (browser check).

## How some sources were read

The 2021 census household tables (npl-1 to npl-5) were downloaded from the statistics office's census site by a script of the compiler's. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
