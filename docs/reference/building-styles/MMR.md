# Myanmar (MMR): ordinary building styles

Myanmar is a country of timber and bamboo houses. In the 2014 census 41.2% of households lived in a wooden house and 37.4% in a bamboo house; brick houses ("bungalow or brick" and "semi-pucca") held 13.3% and flats 4.5%. Half of all households had walls of bamboo, a fifth of wood and only 15.9% of brick or concrete. Roofs were corrugated iron for most (permanent roofs 63.6%, nearly all of them sheet), and leaf thatch (dhani, theke) for a third. Most houses stand on raised wooden or bamboo floors. In Yangon the type is the walk-up block of flats, up to eight storeys. Shares of roof forms, storeys and all colours below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. This page is at country level only: one region, `mmr-country`. See the [method](README.md).

Data: [`tables/MMR-regions.csv`](tables/MMR-regions.csv), [`tables/MMR-classes.csv`](tables/MMR-classes.csv), [`tables/MMR-sources.csv`](tables/MMR-sources.csv). Source ids such as `mmr-3` refer to the last file and to the [sources](#sources) table.

## Which parts of the country differ most

The country is not split into regions in this pass. A later split would follow these lines (households, 2014 census, mmr-1):

| Area | Permanent walls (brick, concrete, wood) | Permanent roofs (sheet, tile, concrete) | What differs |
|---|---:|---:|---|
| Union | 37.5% | 63.6% | |
| Urban / rural | 56.4% / 30.2% | 85.7% / 55.0% | |
| Yangon Region (urban) | | 91.6% | Walk-up flats, colonial downtown, condominiums (mmr-9) |
| Magway (dry zone) | 22.2% (lowest) | | Bamboo walls; Minbu district 13.7% permanent walls |
| Rakhine | | 27.2% (lowest) | Leaf roofs; part of the State not enumerated |
| Kayah, Chin | 67.8%; Hakha district 90.5% | | Wooden walls, counted as permanent |

- **Census gaps:** parts of Rakhine, Kachin and Kayin were not enumerated in 2014 (mmr-1).

## National statistics

- **Type of housing unit (mmr-1):** wooden house 41.2%, bamboo 37.4%, bungalow or brick house 6.8%, semi-pucca house 6.5%, condominium, apartment or flat 4.5%, huts about 2%, other 0.8%. In urban areas flats are 12.4% and brick houses 13.3%; in rural areas wooden and bamboo houses are 42.7% each.
- **Walls (mmr-1):** bamboo 51.2%, wood 21.6%, tile, brick or concrete 15.9%, leaf about 9.5%, corrugated sheet 0.5%, earth 0.2%.
- **Roofs (mmr-1, mmr-2):** the census gives durability only: corrugated iron, tile, brick or concrete 63.6%; wood or bamboo 2.4%; leaf 32.9%. The 2014-2015 survey sample splits the first group: corrugated sheet 65.1% of dwellings against tile, brick or concrete 3.4%.
- **Floors (mmr-1, mmr-4):** wood 50.8%, bamboo 25.0%, tile, brick or concrete 15.2%, earth 7.9%.
- **Survey sample (mmr-2, mmr-3):** unweighted counts of 3,648 dwellings. They agree with the census within a few points.
- **Not available:** storeys, construction year and roof form.

## `detached_house`

- **Timber house:** the "wooden house" of the census. A raised floor of boards on posts, boarded or bamboo walls, under corrugated iron. The space under the house is used for storage or later walled in. Wood is 61% of all buildings in the town of Sagaing (mmr-5).
- **Bamboo house:** a timber or bamboo frame walled in woven bamboo, on low posts, under leaf thatch or corrugated iron. This is the commonest house in the delta and the dry zone (mmr-1, mmr-8).
- **Brick houses:** the bungalow or brick house and the semi-pucca house (probably part brick, part timber; the report read gives no definition). Together 13.3% of households, 24% in towns (mmr-1).
- **Materials:** the table's wall and roof shares are census shares for all households. Bamboo and leaf walls are entered as timber because the vocabulary has no woven wall.
- **Colours:** dark oiled timber, pale bamboo, new grey and rusted brown zinc are the compiler's reading of descriptions. Photograph pages were read, not the images (mmr-14 to mmr-17).

## `terrace_row`

- The census has no row-house class. Yangon's older satellite towns are mostly one- and two-storey detached houses (mmr-9). Row shophouses of the towns are known to the compiler but no source read describes them. The row is judgement.

## `apartment`

- **Share:** 4.5% of households (488,485), 12.4% in urban areas (mmr-1). Nearly all are in Yangon and Mandalay.
- **Walk-up:** about 90% of Yangon's apartment buildings, built since the 1950s (mmr-6). The eight-storey walk-up is the hallmark, because lifts were required above 75 ft or eight storeys until 2008. Most are less than twenty years old but look older (mmr-9).
- **Downtown colonial buildings:** four storeys of mixed use, with 4.3 m ceilings that allow mezzanines (mmr-9). About 200 were put on the city heritage list in 1996 (mmr-9, mmr-11).
- **Condominiums:** Yangon had 176 buildings of nine storeys or more, over 90 of them residential, with shops on the lower floors (mmr-7).

## `shop_commercial`

- Downtown Yangon's colonial blocks have shops below and dwellings above (mmr-9). Markets, tea shops and roadside stalls: no source found. The row is judgement.

## `office`

- **Tall buildings:** 33 entries of 90-122 m and 20-34 floors, finished 1999-2020, 28 of them in Yangon (mmr-10).
- **Height cap:** buildings near the Shwedagon are held under 127 m above sea level (mmr-10). Most high-rises are condominiums in the northern townships (mmr-9).
- **Mid-rise offices:** no source found.

## `industrial`

- 28 industrial zones and 5 industrial wards with about 8,035 enterprises and 556,009 workers (2025, mmr-12). No source read describes the buildings. The row is judgement.

## `rural_farm`

- **Farmhouses:** the rural timber and bamboo houses above. In rural areas 41.1% of households have leaf roofs and 56.8% semi-permanent (mostly bamboo) walls (mmr-1).
- **Materials:** the indigenous materials are wood and bamboo for frame and walls and leaves or grass for roofs (mmr-8).
- **Other farm buildings:** granaries, cattle sheds and field huts were not found in any source.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/MMR-sources.csv`](tables/MMR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mmr-1 | S | Department of Population, 2014 census thematic report on housing conditions, 2017 | Dwelling type, walls, roofs, floors by area |
| mmr-2 to mmr-4 | S | Poverty and Living Conditions Survey 2014-2015, roof, wall and floor variables | Sheet against tile roofs; check of the census |
| mmr-5 | L | UN-Habitat, seismic risk assessment for Sagaing | Timber share of buildings |
| mmr-6 | L | Phyo Kyaw Kyaw and Tirapas, 2023 (abstract) | Walk-ups |
| mmr-7 | L | Zin Zin Moe, residential high-rises in Yangon | High-rise count |
| mmr-8 | L | Cho Oo and others, 2003 (abstract) | Indigenous materials |
| mmr-9 to mmr-11, mmr-13 | L | Wikipedia: Yangon; tallest buildings; Yangon Heritage Trust; Burmese architecture | Flats, downtown, towers |
| mmr-12 | L | Eleven Media, 2025 | Industrial zones |
| mmr-14 to mmr-16 | Ph | Commons categories: houses, stilt houses, houses in Yangon | Where photographs were found |
| mmr-17 | Ph | House style with zinc roof; Awmsawi; CC BY-SA 3.0 | Sheet roof |

- **Photographs:** only the file and category pages were read, not the images. None is copied. Texts are summarised in the compiler's words.

## Gaps

- **No statistic gives storeys, roof form, construction year or colours.** The census is of 2014 and the 2024 census tables were not found.
- **Semi-pucca house** is not defined in the report read.
- **Wall shares are households, flats included.** The house-only split is not published in the report read.
- **Non-residential buildings:** nothing beyond counts of zones and tall buildings.
- **Fetches that failed** (not cited):
  - The DHS 2015-2016 final report and the GEM Myanmar risk model (403 and over the size limit).
  - A Nottingham study of vernacular dwellings (403); a ZBW paper on affordable housing in Yangon (bot protection).
  - Frontier Myanmar on colonial flats and an OECD chapter on economic zones (403); an NPR story on downtown Yangon (no answer).
  - A World Monuments Fund page on teak farmhouses (no text). A Wikipedia page "Architecture of Yangon" does not exist (404).
