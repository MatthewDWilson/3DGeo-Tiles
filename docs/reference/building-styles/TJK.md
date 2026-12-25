# Tajikistan (TJK): ordinary building styles

Tajikistan is surveyed here as one region, the whole country. In the living-standards survey of 2007 three quarters of sampled households lived in a single-family house and a fifth in a flat. Walls were of earth on more than half of the households (mud, adobe, brick earth), stone on one in seven, and baked brick or concrete on most of the rest, which are largely the blocks of flats. Two thirds of roofs were grey fibre-cement sheet (slate), 15% concrete slabs of the blocks and 12% flat earth roofs. Two thirds of dwellings dated from 1961-1990. Blocks were mostly of four or five storeys. These are unweighted sample counts from 2007, so the shares are a starting value; forms and colours are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/TJK-regions.csv`](tables/TJK-regions.csv), [`tables/TJK-classes.csv`](tables/TJK-classes.csv), [`tables/TJK-sources.csv`](tables/TJK-sources.csv). Source ids such as `tjk-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `tjk-country`: Tajikistan | whole country | Single-storey earthen houses round walled yards under fibre-cement sheet or flat earth roofs; brick and panel blocks of four or five storeys. | none | low |

The country is not split. The parts that differ most, and would be the first regions of a later split:

- **Dushanbe:** Soviet blocks and, since about 2010, new apartment towers replacing older low buildings (tjk-11). Climate class Csa; high seismic hazard (tjk-12).
- **Sughd and the Fergana edge (Khujand, Istaravshan, Isfara):** old quarters of courtyard houses (tjk-14, tjk-16). Climate class BSk at Khujand (tjk-13).
- **Khatlon:** the cotton valleys of the south-west; no text on its houses was read beyond a Commons subcategory (tjk-14).
- **The mountains (Zarafshan, Rasht, Gorno-Badakhshan):** stone and flat earth roofs; the Pamiri house (tjk-15). Only photographs of interiors were found.

## National statistics

Sampled households, Living Standards Survey 2007 (tjk-1 to tjk-5; 4,644 households; case counts, not weighted):

| Dwelling type | Share | Walls | Share | Roof | Share |
|---|---:|---|---:|---|---:|
| Single-family house | 75.5% | Mud | 35.2% | Slate (fibre-cement sheet) | 67.8% |
| Shared house | 3.9% | Concrete | 16.8% | Bitumen-covered concrete slab | 15.0% |
| Separate flat | 18.4% | Adobe | 13.8% | Mud | 11.5% |
| Communal flat | 0.9% | Stone | 13.8% | Metal sheet | 4.7% |
| Barrack, dormitory, other | 1.3% | Baked brick | 12.4% | Thatch, tiles, other | 1.1% |
| | | Brick earth | 7.5% | | |
| | | Wood, other | 0.5% | | |

- **Period of construction (tjk-4):** before 1945 3.1%, 1945-1960 13.4%, 1961-1980 41.2%, 1981-1990 26.5%, after 1990 15.8%.
- **Floor of the flat (tjk-5, 896 flats):** first 28.7%, second 19.9%, third 21.1%, fourth 17.1%, fifth 5.5%, sixth to ninth 7.3%, higher 0.5%.
- **Stock:** 1.23 million dwelling units in 2011, 163 per 1,000 people, the lowest in Europe and Central Asia (tjk-9). The exposure model has 1.4 million residential and 0.1 million commercial buildings for 2025, from TajStat data of 2020 (tjk-6).
- **Newer figures:** 1.75 million m² of housing was completed in 2022 against 1.43 million in 2021 (tjk-11). The housing tables of the 2020 census were not found.
- **Why `stock_share` is empty:** the counts are of households.

## `tjk-country`: the classes

- **`detached_house`**: houses of adobe or of mud and timber, rectangular, round a walled yard with garden and fruit trees, mostly flat-roofed or slightly sloping, some covered with iron sheet; newer ones of concrete (tjk-10, a secondary compilation). The 2007 counts point the other way on roofs: fibre-cement sheet is the commonest, earth about one house in seven. The wall shares in the row remove the blocks' concrete and part of their brick; that is the compiler's inference.
- **`terrace_row`**: 3.9% of sampled households in a shared house (tjk-1); old courtyard houses in Khujand (tjk-16). Nothing on form.
- **`apartment`**: brick blocks of two or three storeys of 1940-1955 and a confined-brick block of four storeys of 1964, both with hipped slate roofs and 20-49 flats (tjk-7, tjk-8); most flats on floors one to four (tjk-5); new towers in Dushanbe (tjk-11).
- **`shop_commercial`, `office`, `industrial`**: only modelled counts (tjk-6) and the new government complex of 13-15 storeys in Dushanbe (tjk-11).
- **`rural_farm`**: village houses as above; byres and stores are described by no source opened.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/TJK-sources.csv`](tables/TJK-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| tjk-1 to tjk-5 | S | Living Standards Survey 2007 in the World Bank microdata catalogue: dwelling type, walls, roof, period, floor | Shares (counts) |
| tjk-6 | D | Global Earthquake Model, Tajikistan exposure model | Building counts |
| tjk-7, tjk-8 | L | World Housing Encyclopedia taxonomy forms (Niyazov; Yasunov) | Brick blocks |
| tjk-9 | L | Habitat for Humanity, country profile 2017 | Stock |
| tjk-10 | L | Facts and Details, Tajik homes (secondary) | House form |
| tjk-11 | L | Robert 2023, The Beet | Dushanbe's rebuilding |
| tjk-12, tjk-13 | L | Wikipedia: Dushanbe; Khujand | Climate |
| tjk-14 to tjk-16 | Ph | Commons categories and one file (Sa'diev, CC BY-SA 4.0) | Where photographs were looked for; captions |

- **Photographs:** the pages were read for caption, author and licence; no image was seen and none is copied anywhere.
- **Texts** are summarised in the compiler's words.

## Gaps

- **No weighted statistic:** all shares are unweighted sample counts of 2007, before the building boom; the census of 2020 recorded housing but its tables were not found.
- **Roof material has no term** for an earth roof; `roof_materials` is empty for houses.
- **Roof forms and all colours** are judgement; no photograph could be viewed.
- **Mountain and Pamiri houses, the raised roof with an open loft, shops, offices, industry and farm buildings:** no description found.
- **Fetches that failed** (not cited): the UNECE housing profile of Tajikistan (403 on PreventionWeb); a Czech ministry slide deck on Tajik housing (images only); the CABAR article on Dushanbe (host not found); a Eurasianet article on Dushanbe's building boom (403); the OpenQuake Central Asia construction-practices page (404); the DHS 2017 wall and roof variables (no frequencies shown); a census dissemination paper (timed out).
