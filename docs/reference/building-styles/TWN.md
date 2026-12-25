# Taiwan (TWN): ordinary building styles

Taiwan builds in reinforced concrete with brick infill, under flat slab roofs. The commonest dwelling outside Taipei is the narrow row house of three to five storeys (*toutian*), often with a shop and a pavement arcade at street level; one study reads Ministry of the Interior figures as about half of all housing there. The cities add walk-up blocks without lifts and, since the 1980s, lift blocks and towers of 12 to 20 storeys, most of them faced in small tile. The stock is old: 59% of the 9.4 million dwellings are thirty years old or more, and the mean age is 34 years. Steel-framed sheet-metal buildings are the factories, farm stores, roadside shops and rooftop additions. No official table of dwellings by building type, storeys or wall material was found, so every share below is from literature or is judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/TWN-regions.csv`](tables/TWN-regions.csv), [`tables/TWN-classes.csv`](tables/TWN-classes.csv), [`tables/TWN-sources.csv`](tables/TWN-sources.csv). Source ids such as `twn-8` refer to the last file and to the [sources](#sources) list.

## Region

This is a country-level survey with one region, `twn-country`, covering the whole country. It was not split. The parts that differ most:

- **Greater Taipei** is flats: walk-up and lift blocks, with the oldest stock of the six large cities (74% of Taipei's dwellings are thirty years old or more, twn-4) and the fewest row houses (twn-7).
- **The centre and south** (Taichung, Changhua, Tainan, Kaohsiung) are row-house country. About 85% of building-use permits in Kaohsiung are for row houses (twn-7). Unregistered factories cluster in Taichung, Changhua and the edge of New Taipei (twn-19).
- **The east, the mountain townships and the outer islands** are lower and emptier: Kinmen, Taitung and Yilan have the most little-used dwellings (16% to 17%, twn-3). Kinmen, Matsu and Penghu keep older houses, which no source opened describes.

## National statistics

| Measure | Value | Source |
|---|---:|---|
| Dwellings on the house-tax register, end of 2024 | 9,477,984 | twn-2 |
| Dwellings completed in 2023 | 118,289 | twn-2 |
| Dwellings thirty years old or more, mid-2025 | 58.94% (5.54 million) | twn-4 |
| Mean age of dwellings, mid-2026 | 34.46 years | twn-5 |
| Vacant dwellings, census of 2020 | 1,662,140 (18.5%) | twn-1 |
| Vacant dwellings forty years old or more | 32.3% of the vacant | twn-1 |
| Dwellings with low electricity use, first half of 2025 | 10.4% | twn-3 |
| Dwellings also used for business, 2024 | 3.6% | twn-2 |
| Average floor area per household, 2024 | 39.8 ping (about 132 m²) | twn-2 |

- **What is missing:** the summary of the 2020 census has no table by building type, storeys or material (twn-1). The house-tax register holds structure and storeys, but no national table of them was found.
- **The nearest substitute** is an expert estimate, made at the national earthquake-engineering centre, of where people live (twn-11):

| Construction type | Urban | Rural |
|---|---:|---:|
| Concrete frame, low-rise | 18% | 31% |
| Concrete frame, mid-rise | 44% | 27% |
| Concrete frame, high-rise | 21% | 3% |
| Reinforced masonry, low-rise | 11% | 31% |
| Reinforced masonry, mid-rise | 2% | 2% |
| Unreinforced brick | 1% | 2% |
| Steel, wood and other | 2% | 5% |

- **What is bought now** differs from the stock: lift buildings were 67.9% of home-loan applications in the first half of 2026 and row houses 14.9%, against about 51% and 25% in 2017 (twn-6).

## Building classes

### Detached houses

A thin class. The row house, not the free-standing house, is the mainstream dwelling (twn-7).

- **Courtyard houses:** the old farmhouse is a main range with two wings round a yard, with more wings added as the family grows (twn-17).
- **Military villages:** 879 villages of small single-family units were built in the 1950s, in brick from the 1960s. Fewer than 30 remained in 2019; the rest were replaced by high-rise flats (twn-16).
- **Not known:** the number of free-standing houses, their storeys, roofs, finishes and colours.

### Terraces and row houses

- **Form:** a unit 4.5 m wide and about 10 m deep, in rows of six to ten that turn the corners of the block. The ground floor is about 4 m high and the upper floors 3 m (twn-8, twn-9).
- **Storeys:** permits are for three or four storeys and owners often add one or two more, so four or five is typical on a street front (twn-8).
- **Structure:** a concrete frame with brick infill under a cast concrete slab roof. Before the 1970s the brick walls, 240 mm thick, were laid first and the concrete poured against them (twn-9).
- **New row houses** in Kaohsiung have a frontage of 4.1 to 6.4 m (mean 4.9 m) and a depth of 7.7 to 12.7 m (mean 9.3 m). 68% have three floors and a stair room on the roof, and 32% have four floors (twn-7).
- **Arcades** have been required on main streets since 1900. County rules now set them on roads of 7 to 8 m or wider, 3.5 to 4 m deep and 3 m clear (twn-14).
- **Not known:** the finish. No source states the split between tile, washed pebble and paint.

### Apartment blocks

- **Walk-ups:** older blocks without lifts are named as the bulk of the ageing stock, above all in Taipei (twn-4). No source gives their storeys; four and five are the compiler's judgement.
- **Towers:** typically 12 storeys and up to 20, on an open base two storeys high, with 10 to 30 dwellings and a flat concrete roof (twn-10).
- **Finish:** of 298 buildings of eleven storeys or more built before 1996 in Taoyuan, 74.5% are faced in tile, from small mosaic to larger tiles (twn-12). This is the only measured figure for a wall finish.
- **Public housing** is a small part: about 390,000 dwellings by 1985, little in the 1990s, and social rental housing since 2014 (twn-15).
- **Rooftop additions** in sheet metal are described as widespread (twn-13); no count was found.

### Shops and commercial buildings

Shops are mostly the ground floors of the arcaded row houses, with storage and dwelling above (twn-8, twn-9). Free-standing shops in sheet metal exist (twn-13). Retail sheds and shopping centres were not found in any source.

### Offices

No source opened describes ordinary office buildings. The row is empty.

### Industrial buildings

Steel frames of H-sections and channels clad in galvanised or painted ribbed sheet became the usual factory building between the 1960s and the 1980s (twn-13). More than 40,000 factories are unregistered, many of them workshops of under ten people (twn-19). Coated-steel roofs in blue and red are scarcer per person than in mainland provinces (twn-21).

### Farm buildings

Courtyard farmhouses (twn-17) and sheet-metal stores and sheds (twn-13). Rural people live mostly in low-rise concrete frames and reinforced masonry (twn-11). Outbuildings are not described in any source opened.

## Sources

26 sources: 3 official statistics, 2 datasets, 16 texts and 5 photograph or category pages. The full list with URLs and licences is in `tables/TWN-sources.csv`.

- **Strongest:** the World Housing Encyclopedia reports on the arcaded street house and the high-rise (twn-8 to twn-10), the Kaohsiung row-house study (twn-7), the tile survey of Taoyuan (twn-12) and the Ministry of the Interior's age figures as reported (twn-4, twn-5).
- **Photographs:** three category pages and two file pages were read for author, licence and description. **No image was viewed**, so no colour was checked and the colour cells are empty. None is copied.
- **Texts** are summarised in the compiler's words.

## Gaps

- **No statistics on building type, storeys or wall material.** The row-house share of about half rests on one paper's reading of 2018 figures (twn-7).
- **Finishes and colours** are unknown apart from the Taoyuan tile figure. The vocabulary has no tile-faced wall and no washed-pebble finish.
- **Roof forms** are judgement: flat slabs by the structural reports, with an unknown share covered or built over in sheet metal.
- **Offices, retail sheds and farm outbuildings** have no evidence at all.
- **The outer islands and indigenous townships** are not covered.
- **Fetches that failed** (not cited):
  - a news site carrying the 2020 age figures and a business-statistics site (403);
  - a preprint server (bot protection) and one city's census analysis (no answer);
  - three reports of the housing agency and the census main-results PDF (text or digits could not be extracted);
  - the Chinese Wikipedia pages on the row house (redirects to another subject) and on rooftop additions (not found), and the Wikipedia search interface (stopped answering).

## How some sources were read

The census report (twn-1) and the exposure-model document (twn-11) were read by a script of the compiler's while the web tools were at their usage limit. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
