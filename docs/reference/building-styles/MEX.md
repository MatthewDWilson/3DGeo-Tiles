# Mexico (MEX): ordinary building styles

Mexico builds in masonry under a flat concrete slab. The 2025 intercensal survey counts 39.7 million occupied dwellings: 93% have walls of brick, block, stone or concrete and 81% a roof of concrete slab. Nine dwellings in ten are houses, most of one or two storeys, and many were built by or for the family that lives in them and extended over the years. Flats are 6% of dwellings nationally and 31% in Mexico City. The walls are confined masonry: concrete block or fired brick between concrete posts and beams, then rendered and painted, or left bare. Where the slab gives way, in the south and in the countryside, the roof is metal or fibre-cement sheet. Wall and roof material, age and floor area below are statistics; roof forms, the rendered share, storeys and every colour are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MEX-regions.csv`](tables/MEX-regions.csv), [`tables/MEX-classes.csv`](tables/MEX-classes.csv), [`tables/MEX-sources.csv`](tables/MEX-sources.csv). Source ids such as `mex-1` refer to the last file and to the [sources](#sources) list.

## Region

This is a country-level survey with one region, `mex-country`, covering the whole country. It was not split. The parts that differ most:

- **The south (Chiapas, Tabasco, Oaxaca).** A slab roofs only 38.5%, 40.9% and 55.6% of dwellings there, against 96–98% in the three highest states (Aguascalientes, Sinaloa and Tlaxcala, as the chart reads). Self-building of owned dwellings is highest in the same three states (mex-1).
- **Mexico City.** Flats in buildings are 30.9% of dwellings; the next state has 11.8% (mex-1). Half of the country's 50 tallest buildings are there (mex-12).
- **The north (Coahuila, Nuevo León, Chihuahua).** Bought houses are 46–58% of owned dwellings, against 34.9% nationally (mex-1); only 31.6% of owned dwellings in Nuevo León were built by the household in 2020 (mex-3). Export assembly plants cluster at the border (mex-14).
- **Town against country.** In cities of 100,000 or more, 92.0% of dwellings have a slab and 97.5% masonry walls; in localities under 2,500 people, 54.1% and 81.1% (mex-1).
- **Local traditions** named in the literature: the oval palm-roofed Maya house of Yucatán, raised timber houses at Chetumal, log houses in Michoacán, exposed brick and metal roofs in Sonora (mex-8).

## National statistics

Occupied private dwellings (mex-1 for 2020 and 2025; mex-2 for 2026; mex-3).

| Walls | 2020 | 2025 | Cities of 100,000+ | Under 2,500 people |
|---|---:|---:|---:|---:|
| Brick, block, stone, concrete | 91.6% | 93.3% | 97.5% | 81.1% |
| Wood or adobe | 7.1% | 5.6% | 2.0% | 16.4% |
| Sheet, cane, palm, wattle and daub | 0.9% | 0.7% | 0.5% (all other) | 2.3% (all other) |
| Waste or cardboard sheet | 0.4% | 0.3% | | |

| Roof | 2020 | 2025 | Cities of 100,000+ | Under 2,500 people |
|---|---:|---:|---:|---:|
| Concrete slab, or joists and blocks | 78.6% | 81.1% | 92.0% | 54.1% |
| Metal, asbestos or fibre-cement sheet | 16.4% | 14.9% | 5.1% | 38.6% |
| Palm, straw, wood or shingle | 2.3% | 2.0% | 2.9% (all other) | 7.1% (all other) |
| Earth on beams, or tile | 1.7% | 1.4% | | |
| Waste or cardboard sheet | 0.9% | 0.5% | | |

| Class of dwelling, 2026 (mex-2) | Share | | Age of dwelling, 2026 (mex-2) | Share |
|---|---:|---|---|---:|
| Single house on its lot | 71.6% | | 5 years or less | 5.1% |
| House sharing its lot with others | 15.6% | | 6 to 10 years | 12.0% |
| House in a horizontal condominium | 4.4% | | 11 to 20 years | 27.5% |
| Duplex, or flat in a condominium | 6.8% | | 21 to 30 years | 23.2% |
| Other (tenement room, roof room, non-dwelling) | 1.6% | | 31 to 50 years | 24.4% |
| | | | 51 years or more | 7.7% |

- **Flats:** 5.9% of dwellings are flats in a building in 2025: 9.5% in cities of 100,000 or more and 0.4% in rural localities (mex-1).
- **Floor area, 2026:** 6.8% of dwellings have up to 30 m², 9.6% 31–45 m², 8.9% 46–55 m², 18.3% 56–75 m², 22.2% 76–100 m², 16.6% 101–150 m², 9.4% 151–200 m² and 8.3% more (mex-2).
- **How owned dwellings were got, 2025:** 34.9% bought, 29.8% commissioned, 23.5% self-built, 9.7% inherited. In cities of 100,000 or more 56.0% were bought; in rural localities 6.7% (mex-1).
- **Unfinished:** 58.2% of owned dwellings need an extension or a further building on the lot (mex-2).
- **All buildings:** an exposure model counts 18.5 million residential, 4.7 million commercial and 0.7 million industrial buildings (mex-5).
- **Not in the statistics:** storeys, roof form, whether a wall is rendered, and any split between detached and row houses.

## The common pattern

- **Structure:** confined masonry, in use since the 1940s and called the most popular construction in the country; houses of up to two storeys are usually built without an engineer (mex-7). In the centre, courses of cheap concrete block alternate with fired brick, under cast slabs 10–12 cm thick, for houses and blocks of up to three storeys (mex-6).
- **Change of material:** concrete block and reinforced concrete have replaced adobe, stone and palm in private houses (mex-8). Adobe took most of the damage in the earthquakes of 1999 and 2003 (mex-7).
- **Colour:** Commons files house photographs under "blue houses" and "red houses" (mex-17), and one is described as colourful houses in Zacatecas (mex-18). No image was viewed, so the hex values in the tables are judgement.

## `detached_house`

- The house on its own lot, or sharing a lot with other houses: 87% of dwellings (mex-2).
- One or two storeys of block or brick under a slab, extended in stages. A quarter of dwellings have at most 55 m² and four in ten have 56–100 m² (mex-2).
- Whole cities were built plot by plot: Nezahualcóyotl grew from 2,000 people in 1949 to over a million, with services arriving later (mex-13).
- Sheet-roofed houses are 15% nationally and the majority in Chiapas and Tabasco (mex-1). Wood or adobe walls are 5.6%.
- The table's split of masonry into render (0.62), bare block (0.22) and brick (0.09) is judgement. Tile is entered at 0.02 because tile and earth roofs together are 1.4% (mex-1).

## `terrace_row`

- Developer-built estates of small houses in rows, bought with credit from the housing fund founded in 1972, which has granted over 12 million credits (mex-10). No source opened gives their dimensions.
- Self-built houses filling their lots wall to wall; the statistics count these as houses.
- Old street-front houses and courtyard tenements (vecindades: mostly one storey, rooms along a court, 19th century) in the centres (mex-9, mex-16). Dwellings over 50 years old are only 7.7% of the stock (mex-2).

## `apartment`

- Few nationally (5.9%), concentrated in Mexico City (mex-1).
- Confined-masonry blocks of four or five storeys are usual and six not uncommon (mex-7). The first high-density estate dates from 1947–49 (mex-8). Tlatelolco (1960–64) has 102 blocks of 4, 8 and 14 storeys and towers of 20, with 11,916 flats (mex-11).
- No source describes a large-panel precast block. Facade materials were not found; the shares are judgement.

## `shop_commercial`, `office`, `industrial`

- **Shops:** a fifth of all buildings are commercial (mex-5). Nothing was found on their form.
- **Offices:** only towers are documented: 47 over 150 m and 13 over 200 m, the tallest of 64 floors in Monterrey (2020), most completed 2015–2022 (mex-12). The list does not separate flats from offices.
- **Industry:** over 3,000 export assembly plants, most near the border (mex-14). No description of the buildings was found.

## `rural_farm`

- Rural dwellings are block or brick (81%) under slab (54%) or sheet (39%); wood or adobe walls are 16% (mex-1).
- Palm, cantera stone and adobe are the named local materials (mex-8). Haciendas are documented as estates, not as buildings (mex-15).
- No source covers barns, stores or shelters. One photograph page of a rural house was read (mex-19).

## Sources

20 sources: 4 statistics (mex-1 to mex-4), 1 dataset (mex-5), 11 literature (mex-6 to mex-16) and 4 photograph pages (mex-17 to mex-20). The strongest are INEGI's 2025 intercensal survey (mex-1) and 2026 housing survey (mex-2). Full list with URLs and licences: [`tables/MEX-sources.csv`](tables/MEX-sources.csv).

## Gaps

- **No statistics** on storeys, roof form, wall finish, or on any non-residential class. State tables of materials were not opened; only the charted extremes are used, and the order of some state labels in the charts was hard to read.
- **The 2020 census presentation** (mex-4) gave only its introduction as text; census values are those quoted in mex-1.
- **Photographs:** file pages were read but no image was viewed, so colours are unchecked.
- **Pages that failed:** the World Housing Encyclopedia's Mexico index and its report on concrete multi-storey buildings, the English Wikipedia page on housing in Mexico, the Spanish Wikipedia page on the Maya house, a 2000 census table and a state copy of the 2020 housing survey.
- **Not surveyed:** developer house dimensions, the bare-block share, industrial parks, farm buildings, and regional colour.
