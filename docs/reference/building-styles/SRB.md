# Serbia (SRB): ordinary building styles

Serbia counted 2,261,051 residential buildings in 2022, and 96% of them are family houses of one or two dwellings. The census is unusually useful for the look of buildings: it records the material of the outer walls and the number of floors. 88% of residential buildings have walls of brick, concrete or stone, 10% of rammed earth, wattle or adobe (mostly in Vojvodina) and 2% of wood, and 84% are counted as single-storey. A third of the buildings date from 1961 to 1980. Blocks of three or more dwellings are 4% of buildings and hold 35% of dwellings; only 1,269 buildings have ten storeys or more, 720 of them in the Belgrade region. Nothing official describes roofs, finishes or colours, and no photograph could be viewed, so those cells are empty. Kosovo is outside the census and this page.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `srb-country`.

Data: [`tables/SRB-regions.csv`](tables/SRB-regions.csv), [`tables/SRB-classes.csv`](tables/SRB-classes.csv), [`tables/SRB-sources.csv`](tables/SRB-sources.csv). Source ids such as `srb-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Serbia is surveyed as one region. A later split would start from these differences:

- **Vojvodina:** 40,618 of the 59,841 residential buildings older than 1919, and most of the earth-walled ones (srb-1). The old village house is long and narrow, of rammed earth, with its gable to the street (srb-10).
- **Belgrade:** most of the tall buildings (srb-1), the 72 blocks of New Belgrade (srb-15), and 231,773 of the 644,375 dwellings built since 2000 (srb-2).
- **The western mountains:** log houses under steep shingle roofs (srb-12, srb-13, srb-14).
- **Central, southern and eastern Serbia:** timber-frame houses with wattle or adobe infill under low tiled hip roofs (srb-11, srb-14); the south and east have had the least building since 2000 (srb-1, srb-2).

## National statistics

Residential buildings, census of 2022 (srb-1):

| Kind | Share | | Outer walls | Buildings | Share |
|---|---:|---|---|---:|---:|
| Family house, one dwelling | 87.7% | | Bricks, concrete or stone | 1,998,465 | 88.4% |
| Family house, two dwellings | 8.3% | | Rammed clay, wattle or boards | 141,495 | 6.3% |
| Three or more dwellings | 4% | | Adobe | 79,719 | 3.5% |
| | | | Wood | 41,372 | 1.8% |

- **Floors:** 1,898,029 buildings (84%) are single-storey; 1,269 have ten or more storeys (srb-1). The release does not say whether a lived-in roof space counts as a floor.
- **Period:** 59,841 buildings are older than 1919; 745,485 date from 1961 to 1980, the largest group; 242,015 were built after 2000 (srb-1).

Dwellings, census of 2022 (srb-2):

| | Dwellings | Share |
|---|---:|---:|
| In family houses of one or two dwellings | 2,360,273 | 65.3% |
| In buildings of three or more dwellings | 1,250,361 | 34.6% |
| On the ground floor | 2,282,483 | 63.2% |
| On the first to fourth floors of multi-storey buildings | 1,073,162 | 29.7% |
| Above the fourth floor | 189,175 | 5.2% |
| In basements and attics | 68,532 | 1.9% |

- **Dwellings by period:** 290,559 older than 1946; 1,217,457 from 1961 to 1989; 644,375 since 2000 (srb-2).
- **New building:** 36,390 dwellings were completed in 2025, with 2,645,216 m² (srb-3). In the permits of June 2024, 86.6% of new dwellings were in buildings of three or more (60.7 m² each) and 11.6% in one-dwelling houses (139.6 m² each) (srb-4).

The TABULA estimate (srb-6; a sample survey scaled to the 2011 stock, so an estimate, not a count):

| Type | Buildings | Dwellings | Before 1971 | 1971 to 1980 | 1981 to 1990 | 1991 to 2011 |
|---|---:|---:|---:|---:|---:|---:|
| Houses of up to four dwellings | 2,187,000 | 2,327,000 | 47.5% | 21.8% | 18.6% | 12.1% |
| Buildings of five or more dwellings | 60,000 | 861,000 | 30.0% | 25.0% | 23.3% | 21.7% |

- **Of all buildings:** free-standing family houses 92.1%, terraced houses 5.2%, multi-family houses 2.0%, apartment blocks 0.7% (srb-6).
- **Insulation and windows:** 16.3% of buildings have wall insulation, 5 cm on average; 90% of windows are of wood (srb-6).
- **A disagreement:** TABULA puts 136,000 buildings before 1919; the 2022 census counts 59,841.

## `srb-country`: the classes

- **`detached_house`**
  - **Walls:** nine in ten of hard material (srb-1). Solid brick until the 1950s, then hollow clay block, with concrete ties and slabs from the 1960s (srb-9).
  - **Height:** five in six residential buildings are single-storey (srb-1). The draft pack had two-storey houses as the commonest.
  - **Age:** almost half of houses are older than 1971 and one in eight was built from 1991 to 2011 (srb-6). Close to two thirds of all housing dates from 1946 to 1980 (srb-12).
  - **Streets:** houses of different size, height, ornament and colour stand side by side, many built without permits (srb-12).
  - **Not known:** roof form and covering, render against bare block, colours, windows.
- **`terrace_row`**
  - About 117,000 terraced houses by the TABULA estimate (srb-6). Nothing on their form.
- **`apartment`**
  - **Height:** dwellings on floors one to four outnumber those above the fourth by more than five to one (srb-2), so most blocks have five storeys or fewer.
  - **Structure:** masonry for mid-rise blocks, limited to three or four storeys from 1981; concrete frames and walls above that (srb-9).
  - **New Belgrade (srb-15, srb-16):** first blocks 1958; Block 23 (1969 to 1976) in prefabricated concrete panels; Block 45 (1968 to 1972) with 45 towers and 23 buildings of two and four storeys; brick-faced towers in the Sava blocks; one building 972 m long.
  - **Novi Sad:** Liman, multi-storey blocks from the early 1960s to the late 1990s (srb-20).
  - **Styles:** exposed concrete from the late 1950s; later prefabricated buildings moved away from it (srb-14).
  - **Not known:** roofs, finishes, colours, balconies.
- **`shop_commercial`**, **`industrial`**
  - Nothing found beyond named shopping centres (srb-15) and the zoning of post-war industry (srb-12).
- **`office`**
  - Seven buildings reach 100 m, all in Belgrade: three of 1964 to 1979 and four since 2020 (srb-18). The Western City Gate (1979) is of concrete panels (srb-17).
- **`rural_farm`**
  - **Vojvodina (srb-10, srb-11, srb-19):** single-storey, 5 to 6 m by 15 to 18 m, rammed-earth walls of 50 to 60 cm on a brick footing, a steep gable roof once of reed, the decorated gable to the street, a porch on the yard side, white limewash. A farmstead adds a barn, stable and granary.
  - **Centre, south and east (srb-11, srb-12, srb-13, srb-14):** a timber frame with wattle, mud or adobe infill, plastered white; a four-sided hip roof of about 30° in barrel tile; a porch; a stone cellar on slopes.
  - **Western mountains (srb-12, srb-13, srb-14):** log houses on stone cellars under steep hipped shingle roofs.
  - Modern farm sheds and corn cribs were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/SRB-sources.csv`](tables/SRB-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| srb-1 | S | SORS, 2022 census, residential buildings | Kind, period, floors, wall material |
| srb-2 | S | SORS, 2022 census, dwellings | Dwellings by building, period, floor |
| srb-3 | S | SORS, construction, dwellings | Completions in 2025 |
| srb-4 | S | SORS, building permits, June 2024 | New dwellings by kind and size |
| srb-5 | S | SORS, 2022 census, comparative overview | Definitions only |
| srb-6 | L | TABULA/EPISCOPE, Serbia page | Estimated stock by type and period |
| srb-7, srb-8 | L | Belgrade Faculty of Architecture: national typology and multi-family atlas (records) | That field surveys exist |
| srb-9 | L | Buildings 14(2), 2024 | Masonry practice by period |
| srb-10, srb-11 | L | ACEE 12(1) and 12(3), 2019 | Traditional houses by region |
| srb-12 | L | Novi Sad proceedings, 2019 | Traditional and post-war family houses |
| srb-13 | L | Project Rastko, traditional architecture | House types by region |
| srb-14 to srb-20 | L | Wikipedia: Architecture of Serbia, New Belgrade, Blokovi, Western City Gate, tallest buildings, Salaš, Liman | Estates, towers, vernacular types |
| srb-21 to srb-25 | Ph | Wikimedia Commons: three category pages, two photograph pages | Reference; pages read, images not viewed |

## Gaps

- **No statistics on roof form, roof covering, wall finish or colour.** Houses left without render, which the draft pack gave a fifth of houses, were not counted anywhere read.
- **"Single-storey":** the 84% is the census's own figure, but whether a house with rooms in the roof counts as single-storey is not stated. The census book that would settle it was over the fetch size limit.
- **The census periods** are known for three bands only; the full table was not read. Eras in the table are the TABULA estimate.
- **The national typology and its two atlases,** which describe each house and block type with photographs, could not be read: the book and the TABULA brochure were over the size limit.
- **Row houses** rest on one estimate; nothing describes them.
- **Non-residential buildings:** no count and no description.
- **Photographs:** pages could be read only as text.
- **Sources that failed:** a journal paper classifying the residential stock for earthquakes (503) and a conference paper on the same (blocked); two papers on the housing stock on a repository (403); a study of traditional house types (no answer); a thesis on the Vojvodina house (too large); a comparative study of vernacular houses (text not readable); Wikipedia pages guessed for the vajat and a museum village (404).
- **Köppen classes** are the compiler's, not from a source.
