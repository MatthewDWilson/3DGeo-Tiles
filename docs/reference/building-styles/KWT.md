# Kuwait (KWT): ordinary building styles

Kuwait is one urban area of large family houses. The register-based census of 2021 counted 211,278 buildings (kwt-1, kwt-2): 158,298 villas, palaces and Arab houses (75%), 13,095 residential buildings of flats (6%), 34,426 other conventional buildings and 3,775 marginal ones. The house of a Kuwaiti family stands on its own plot behind a wall, with setbacks on every side, at most three floors including the ground and 15 m, often with basements below and a roof level above (kwt-8, kwt-9). The state has handed out 102,068 plots and 60,235 ready-built houses since 1956 (kwt-7), on plots of 400 to 600 m2 (kwt-10). The foreign majority lives in about 13,000 investment buildings of some 32 flats each, nine in ten of them in three governorates (kwt-3, kwt-5). Towers are offices in the capital (kwt-12). Building counts below are official; every material, roof and colour share is the compiler's estimate.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `kwt-country`.

Data: [`tables/KWT-regions.csv`](tables/KWT-regions.csv), [`tables/KWT-classes.csv`](tables/KWT-classes.csv), [`tables/KWT-sources.csv`](tables/KWT-sources.csv). Source ids such as `kwt-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Villa suburbs:** the citizens' areas of private housing, built on state plots since the 1952 master plan (kwt-7, kwt-11).
- **Investment-housing districts:** Hawalli (43% of investment buildings), Ahmadi (25%) and Farwaniya (21%) (kwt-5), with Salmiya, Jleeb Al-Shuyoukh and Mahboula in the metropolitan area (kwt-13).
- **Kuwait City centre:** all 18 buildings of 150 m or more (kwt-12).
- **New towns:** state projects of tens of thousands of homes in the south and north (kwt-10).

## Statistics

Buildings by type (kwt-1, census 2021; kwt-3, end of 2024):

| Type | 2021 | Share | End of 2024 | Survey class |
|---|---:|---:|---:|---|
| Villa, palace, Arab house | 158,298 | 74.9% | 167,800 houses | `detached_house` |
| Residential building (flats) | 13,095 | 6.2% | 13,170 investment buildings | `apartment` |
| Other classic | 34,426 | 16.3% | 36,850 | shops, offices, others |
| Marginal | 3,775 | 1.8% | 3,830 | – |
| Under construction, not stated | 1,684 | 0.8% | 926 | – |
| Total | 211,278 | | 222,633 | |

- **By use (kwt-3, kwt-4):** residential 65-66%, residential and work 17%, work only 6%, empty 8%.
- **Flats:** about 400,000 in about 12,500 investment buildings at the end of 2022, 32 a building (kwt-5).
- **State housing (kwt-7):** 102,068 plots, 60,235 houses and 1,364 flats handed out from 1956 to 2022.
- **Other counts (kwt-6):** 157,900 villas, 16,400 houses, 2,813 chalets, 1,220 factories and 6,971 farms in 2026; the article's own totals do not agree, so these are read as orders of size.
- **No statistics** on walls, roofs, storeys, ages or colours were found.

## Building classes

- **`detached_house`**
  - **The villa:** a large house filling most of its plot inside a 2.5-3 m wall, setbacks of 1.5-5 m, three floors including the ground at most, 15 m, a 2 m roof parapet (kwt-8); built area up to 210% of the plot or 960 m2 until 2023, with one or two basements under the whole plot (kwt-9). A recent design has basement, ground, first floor and roof terrace (kwt-15).
  - **Fronts:** stone cladding is usual enough that its import routes matter (kwt-14); light stone screens with arched openings on new houses (kwt-15). Render and stone shares are not known.
  - **State-built houses:** 60,235 since 1956 (kwt-7), about four in ten of today's villas; their form is not described.
  - **Before oil:** courtyard houses of sea stone and rubble with mud plaster (kwt-11); almost none remain in the stock.
- **`terrace_row`**
  - Not counted or described; the rules require setbacks on every side (kwt-8).
- **`apartment`**
  - Investment buildings of about 32 flats (kwt-5); height and finish not described.
- **`shop_commercial`**
  - 5,081 commercial buildings (kwt-6) and many mixed buildings (kwt-3); not described.
- **`office`**
  - 18 towers of 150 m or more, 27 to 84 floors, 17 of them offices, finished since 2000 (kwt-12).
- **`industrial`**
  - 1,220 factories (kwt-6); Shuwaikh's industrial area (kwt-13).
- **`rural_farm`**
  - 6,971 farms (kwt-6); no farm building described.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/KWT-sources.csv`](tables/KWT-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| kwt-1 | S | Central Statistical Bureau (Kuwait), General Census of Kuwait State: buildings by abbreviated building type (2021) | 211,278 buildings: villa, palace or Arab house 158,298 |
| kwt-2 | L | Central Statistical Bureau (Kuwait), Historical Overview of the Census (2026) | The latest census (2021) is register-based, drawn from administrative records with the civil information authority |
| kwt-3 | S | The Times Kuwait, from Al Rai and government data, Kuwait's skyline expands as 4,630 new buildings added in 2024 (2025) | End of 2024: 222,633 buildings |
| kwt-4 | S | Arab Times, from the Public Authority for Civil Information, Kuwait adds 1,982 buildings in 6 months as vacancy rate dips (2025) | June 2025: 224,615 buildings, 146,500 residential (65.2%), 38,973 residential and work, 13,821 workers' housing |
| kwt-5 | S | Arab Times, from Modon Group and the Public Authority for Civil Information, Insights into housing and living conditions in Kuwait (2023) | End of 2022: about 12,500 investment buildings with about 400,000 flats, 32 a building on average |
| kwt-6 | S | Aurum PropTech Pulse, from the Public Authority for Civil Information, Kuwait's building stock reaches 229,748 nationwide (2026) | First half of 2026: 157,900 villas, 16,400 houses, 2,813 chalets |
| kwt-7 | S | The Times Kuwait, PAHW distributes 163.6 thousand housing units in 66 years (2022) | Housing welfare since 1956: 102,068 plots, 60,235 government-built houses, 1,364 flats |
| kwt-8 | L | Y. Mahgoub, Evolution and Development of Architecture and Urbanism in Kuwait (lecture slides) (2010) | Private housing rules of 1985, 1996 and 2000: setbacks of 1.5 to 5 m, built area 150-170% of the plot, at most three floors including the ground, 15 m, 2 m roof parapets, 2.5-3 m plot walls |
| kwt-9 | L | Arab Times, Kuwait's municipality issues two key amendments to private housing regulations (2023) | Built area 210% of the plot or 960 m2 on plots over 400 m2 until 2023 |
| kwt-10 | L | Oxford Business Group, Project developments (Kuwait 2018 report) (2018) | Government plots of 400 to 600 m2 |
| kwt-11 | L | Wikipedia, Architecture of Kuwait (2026) | Pre-oil courtyard houses of sea stone and rubble with mud plaster and mud brick |
| kwt-12 | L | Wikipedia, List of tallest buildings in Kuwait (2026) | 18 finished buildings of 150 m or more, 27 to 84 floors, 17 offices, all in Kuwait City, all since 2000 |
| kwt-13 | L | Wikipedia, Kuwait City (2026) | Hot desert climate |
| kwt-14 | L | N. Snan, Kuwait Times, Building for a lifetime: Kuwaiti architect rethinks the family home (2026) | Large family houses with big reception floors |
| kwt-15 | L | e-architect (AlHumaidhi Architects), Twin House, Abdullah Al Salem, Kuwait (2024) | A new house of basement, ground, first floor and roof terrace behind a light stone screen with arched openings |
| kwt-16 | S | Zawya Projects, Kuwait added 13,000 houses in 2023 (n.d.) | About 13,000 houses added in 2023 |
| kwt-17 | Ph | Wikimedia Commons, various authors, Category:Buildings in Kuwait (2026) | Where building photographs are (86 files) |

- **Photographs:** none could be viewed; the fetch tool returns text only. One Commons category is cited.
- **Texts:** all are summarised in the compiler's words. Building counts of 2024-2026 come from press reports of the civil information authority's figures.

## Gaps

- **No statistic on materials, roofs or storeys.** The split between rendered, stone-clad and brick villas, and every colour, is judgement.
- **Investment buildings:** their height, finish and age are not in any source opened.
- **State house designs** are not described, although they are a large share of villas.
- **Hex colours** are read from 'light stone' descriptions (kwt-15), not from photographs.
- **Fetches that failed** (not cited): CEIC's building series (403); the investment promotion authority's housing sector PDF (its text could not be extracted); the census dashboard page (its figures do not agree with the buildings page and were not used).
