# Honduras (HND): ordinary building styles

Honduras builds low and in three wall materials. The 2013 census found concrete block to be the main wall of 40.1% of occupied dwellings, adobe of 30.4% and fired brick of 13.0%, with timber at 9.6% and cane-and-mud (bahareque) at 4.6%. Roofs are zinc or aluzinc sheet on 63.7% of dwellings and clay tile on 23.6%; concrete roofs are under 3%. Nine dwellings in ten are independent houses and flats are 2% to 3%. Town and country differ sharply: in 2025 earth walls were 55% of rural dwellings and 11% of urban ones. Towers, flats and factory parks are confined to Tegucigalpa, San Pedro Sula and the Sula valley. Material shares below are statistics; forms, colours and windows are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/HND-regions.csv`](tables/HND-regions.csv), [`tables/HND-classes.csv`](tables/HND-classes.csv), [`tables/HND-sources.csv`](tables/HND-sources.csv). Source ids such as `hnd-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `hnd-country`, the whole country. Honduras has four belts (hnd-16): the interior highlands, where most people live, the Caribbean lowlands, the Mosquitia and the narrow Pacific lowlands. The parts that differ most from the national row:

- **The two big cities and the Sula valley** (Tegucigalpa with Comayagüela; San Pedro Sula, Choloma, Villanueva). Block and sheet; 11% of urban walls are earth (hnd-3). The capital was a city of two-storey buildings until the 1980s, and its poorest districts climb the slopes (hnd-10). All towers are here (hnd-9) and most factory parks are in the Sula valley (hnd-18). Climate Aw; Am at Choloma (hnd-10, hnd-11, hnd-13).
- **The rural west, centre and south.** Adobe under clay tile. Lenca households, in the western hills, had 74.3% adobe and 7.9% bahareque walls and 54.1% tile roofs in 2013 (hnd-1). Comayagua keeps colonial houses of the 18th century (hnd-14).
- **The Caribbean coast, the Bay Islands and the Mosquitia.** Hot and wet (Am at La Ceiba, hnd-12). Adobe is seldom used there (hnd-5). The ports grew with the banana companies (hnd-12); Commons holds ten photographs of painted houses on posts at Oak Ridge, Roatán (hnd-21). No statistics by department were opened.

A later split into the cities, the adobe interior and the Caribbean side is the obvious next step.

## National statistics

Occupied private dwellings in the censuses of 2001 and 2013 (hnd-1):

| | 2001 | 2013 |
|---|---:|---:|
| Occupied dwellings | 1,211,307 | 1,881,577 |
| Type: independent house | 92.0% | 92.3% |
| Type: flat | 2.3% | 3.2% |
| Type: room in a tenement (mesón, cuartería) | 4.5% | 3.5% |
| Walls: concrete block | 33.1% | 40.1% |
| Walls: adobe | 28.8% | 30.4% |
| Walls: fired brick (ladrillo rafón) | 13.1% | 13.0% |
| Walls: timber | 11.4% | 9.6% |
| Walls: bahareque | 10.3% | 4.6% |
| Walls: stone | 0.5% | 0.6% |
| Roof: zinc sheet | 47.9% | 55.1% |
| Roof: aluzinc sheet | not listed | 8.5% |
| Roof: clay tile | 33.9% | 23.6% |
| Roof: asbestos sheet | 11.4% | 8.0% |
| Roof: concrete | 2.2% | 2.7% |
| Roof: straw or palm | 2.0% | 0.03% |

- **Since 2013:** the 2024 household survey counts more than 2.6 million dwellings: independent houses 95.1%, rooms in tenements 3.0%, flats 1.6% (hnd-2). In 2025 six dwellings in ten were of brick, stone or block and three in ten of adobe, more than 819,000 dwellings (hnd-3, hnd-4).
- **Town and country in 2025:** rural walls 55% earth and about three in ten masonry; urban walls 11% earth (hnd-3).
- **What the trend says:** block gains, bahareque and thatch disappear, tile gives way to sheet, and adobe holds its share.
- **Use in the tables:** the `detached_house` row takes the 2013 shares for all dwellings, with bahareque counted as adobe. The census does not separate row houses from detached ones and records no storeys or building age.

## `detached_house`

- **The adobe house.** One storey, 4 to 6 m by 3 to 4 m, three rooms in line, walls about 0.3 m thick, a storey of 2.0 to 2.7 m, clay tile on sawn rafters, two small windows on the front. Sheet is replacing tile; a concrete-block wash place is a common addition. Found in the west, centre and south, seldom on the north and east coasts (hnd-5). The same house across the Nicaraguan border is 4 to 9 m long, sometimes with no window, with eaves too short to protect the plaster (hnd-6).
- **Block and brick houses.** In Tegucigalpa, plain, confined and reinforced masonry of brick or concrete block, one or two storeys, under light roofs of zinc sheet on steel purlins, with some tile and slab. Reinforced block is the commonest masonry built today (hnd-7).
- **Timber houses.** A timber frame under boards and a zinc roof, one or two storeys, in suburbs, old districts and settlements, seldom built now (hnd-7). A caption from a village of Choluteca calls timber the cheaper choice beside adobe (hnd-23).
- **Not known:** how much block and brick is rendered, roof forms, eaves and every colour.

## `terrace_row`

- No statistics: the census has no row-house class. The capital's zoning study has low residential zones of one and two storeys, old and of middle age (hnd-7).
- Old adobe buildings of up to two storeys, with timber floors and tile laid on cane, stand in the old quarters (hnd-7); Comayagua keeps its colonial houses (hnd-14).
- Rooms in tenements were 3.5% of dwellings in 2013 (hnd-1). No source describes the buildings.

## `apartment`

- Flats were 59,488 dwellings in 2013 (hnd-1) and 1.6% of dwellings in the 2024 survey (hnd-2).
- The capital's zoning study has one dense residential zone of three to five storeys, and lists concrete frames with concrete floors among the city's construction types (hnd-7). Apartment districts are named in the capital and residential high-rises in San Pedro Sula (hnd-10, hnd-11). The look is judgement.

## `shop_commercial`

- The capital has a low commercial zone of medium density (hnd-7); Comayagüela carries more than half of the district's daily trade and has shopping centres (hnd-10). Old houses of Comayagua hold restaurants (hnd-14). The row is judgement.

## `office`

- 16 buildings of 100 m or more, with 23 to 42 floors, all finished since 2011, in Tegucigalpa and San Pedro Sula; buildings of 70 m or more mostly have 15 to 25 floors (hnd-9). Uses are not listed. Wall materials are judgement.

## `industrial`

- About 330 companies work under the free-zone and industrial-park regimes. Parks were allowed inland from 1987: 70 to 100 companies at Choloma and about 40 at Villanueva (hnd-18, hnd-13). No source describes the halls. The row is judgement.

## `rural_farm`

- Earth walls on 55% of rural dwellings (hnd-3); the adobe house above (hnd-5). Palm and straw roofs have all but gone: 2.0% of dwellings in 2001, 0.03% in 2013 (hnd-1).
- The rural roof mix in the table lies between the Lenca figures and the national ones. Barns and sheds are not described by any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in `tables/HND-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| hnd-1 | S | INE, comparison of the 2001 and 2013 censuses (Lenca volume) | National type, wall and roof tables |
| hnd-2 to hnd-4 | S | La Prensa reports of the INE household surveys of 2024 and 2025 | Types; walls by town and country |
| hnd-5, hnd-6 | L | World Housing Encyclopedia reports 134 and 137 | The adobe house |
| hnd-7 | L | CAPRA Honduras, construction types of Tegucigalpa | Masonry, timber, zones |
| hnd-8 | D | GEM exposure model page | Totals only |
| hnd-9 | L | Wikipedia list of tallest buildings | Towers |
| hnd-10 to hnd-17 | L | Wikipedia: Tegucigalpa, San Pedro Sula, La Ceiba, Choloma, Comayagua, Roatán, geography, Hurricane Mitch | Setting, climate |
| hnd-18 | L | El Heraldo on free zones | Industry |
| hnd-19 to hnd-24 | Ph | Three Commons categories and three file pages | Reference; images not viewed |

Photographs: three file pages were read for author, licence and caption (chamo estudio, CC BY 2.0 and CC BY-SA 2.0; ZackClark, public domain). The images themselves could not be viewed, so no colour rests on a photograph. Nothing is copied.

## Gaps

- **The census is of 2013.** The stock has grown by about 40% since; the 2024 and 2025 survey figures come from press reports, not tables. A new census began in 2026.
- **No statistics by department, and none on storeys or building age.** `stock_share` and `eras` are empty.
- **Rendered against bare walls** is not recorded anywhere; brick in particular may be mostly rendered.
- **Timber houses of the Caribbean side** rest on one study of the capital, a list of photograph titles and the national 9.6%.
- **Colours, roof forms, windows and eaves** are judgement throughout: no photograph could be viewed.
- **Shops, offices, industry and farm buildings** have almost no evidence.
- **Fetches that failed** (not cited): the UNAH housing bulletin for 2022-2024 (aborted three times); the INE housing report of 2024 on the social ministry's repository (certificate error); the census volume for the Central District (host not found); the DHS reports site (403); a Zamorano thesis on rural house types (no answer); a paper on the banana town of Tela (certificate error); the GEM construction-practices page and the Spanish Wikipedia page guessed for Honduran architecture (404).
