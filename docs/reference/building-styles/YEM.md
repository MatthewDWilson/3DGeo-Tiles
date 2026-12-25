# Yemen (YEM): ordinary building styles

Yemen's ordinary buildings are flat-roofed houses of several floors, built in the material of the place: stone or stone below and brick above in the highlands, brown brick in Taiz, mud and straw in Saada, low houses of reeds and palm wood or of rubble and brick on the Tihama plain, and tall mud-brick towers in Hadramawt (yem-1, yem-6). Since 1970 the cities have grown with concrete and concrete-block houses, many faced with stone or brick veneer in a neo-traditional style, plain reinforced-concrete houses, low villas with fenced yards and, in Sana'a, high-rise blocks (yem-3). No census or survey table on materials or dwelling types could be read, so every share below is the compiler's estimate. War has damaged much of the urban stock: 40% of assessed housing in 16 cities by 2020 (yem-11).

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `yem-country`.

Data: [`tables/YEM-regions.csv`](tables/YEM-regions.csv), [`tables/YEM-classes.csv`](tables/YEM-classes.csv), [`tables/YEM-sources.csv`](tables/YEM-sources.csv). Source ids such as `yem-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Western highlands (Sana'a, Ibb, Dhamar, Amran):** stone tower houses with brick upper floors and white plaster bands round windows (yem-1); old Sana'a alone has about 6,500 (yem-2). New districts use block with stone or brick veneer (yem-3). Climate BWk at Sana'a (yem-3).
- **Taiz and the southern uplands:** brown-brick houses in the old quarter (yem-6); climate BSh.
- **Saada and the north:** mud-and-straw houses that taper upward (yem-1, yem-9).
- **Tihama (Hodeidah, Zabid):** low houses of one or two floors; reeds and palm wood in the north, rubble stone and brick in the south (yem-1). In Zabid 40% of houses have been replaced by concrete (yem-5). Climate BWh (yem-8).
- **Aden and the south coast:** a port city of districts round the old harbour, heavily damaged in 2015 (yem-7, yem-10).
- **Hadramawt:** mud-brick towers, Shibam's of 5 to 11 floors (yem-4), with lime plaster on the top floors (yem-1).

## Statistics

- **Surveys exist but their tables were not reached.** The 2013 health and demographic survey records the main wall material as straw, cloth, dirt, carved stone, plain stone, cement blocks, local adobe or covered adobe, and the roof as wood with cement or dirt, straw, cane and mud, metal or concrete (yem-12, yem-13). The 2014 budget survey adds sun-dried and burnt brick (yem-14). The 2005-06 budget survey records house, apartment, villa, hut and tent (yem-15). The pages show the categories only; the 2013 report itself refused the request.
- **The 2004 census** is the last; no housing table from it was found.
- **Damage:** in 16 cities with close to 60% of the pre-war urban population, 39% of assessed housing was partly damaged and 1% destroyed by January 2020 (yem-11).
- **What the categories show:** stone in two grades, cement block and two kinds of adobe are common enough to be separate answers; straw and cane walls and metal roofs exist.

## Building classes

- **`detached_house`**
  - **Highland stone house:** several floors with the ground floor for animals and stores and the best room at the top (yem-1). New houses are block or concrete with plaster decoration, or block faced with stone or brick (yem-3). Weighted most because most people live in the highlands; judgement.
  - **Villa:** low, with a fenced yard, in the south and west of Sana'a (yem-3).
  - **Tihama house and hut:** one or two floors; reeds and palm wood in the north (yem-1). Drawn as a thatched hut in the pack.
  - **Mud houses:** Saada and Hadramawt (yem-1, yem-4).
- **`terrace_row`**
  - The old towns: tower houses wall to wall in Sana'a (yem-2), mud towers in Shibam (yem-4), brick in Taiz (yem-6) and Zabid (yem-5).
- **`apartment`**
  - High-rise in the south-west of Sana'a since the 1990s (yem-3). Nothing on heights or finishes.
- **`shop_commercial`**, **`office`**, **`industrial`**
  - Not described in any source opened.
- **`rural_farm`**
  - The farmhouse is the house, with animals below (yem-1). No farm building described.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/YEM-sources.csv`](tables/YEM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| yem-1 | L | Wikipedia, Architecture of Yemen (2026) | Mud, stone or both, with timber roofs |
| yem-2 | L | Wikipedia, Old City of Sana'a (2026) | About 6,500 houses of several floors with flat roofs, friezes and stained-glass windows |
| yem-3 | L | Wikipedia, Sanaa (2026) | Growth after 1970, largely unplanned |
| yem-4 | L | Wikipedia, Shibam (2026) | About 500 mud-brick tower houses of 5 to 11 floors, some over 30 m |
| yem-5 | L | Wikipedia, Zabid (2026) | UNESCO: 40% of the town's houses replaced by concrete buildings |
| yem-6 | L | Wikipedia, Taiz (2026) | Old-quarter houses of brown brick, whitewashed mosques |
| yem-7 | L | Wikipedia, Aden (2026) | Districts (Crater, Tawahi, Ma'alla) |
| yem-8 | L | Wikipedia, Hodeidah (2026) | Climate class BWh on the Red Sea plain |
| yem-9 | L | Wikipedia, Saada (2026) | Old city walled, building in its medieval style without interruption |
| yem-10 | L | Wikipedia, Mukalla (2026) | Sixth city, about 595,000 people (2023) |
| yem-11 | S | World Bank, Updated Dynamic Needs Assessment for Yemen (2020) | In 16 cities with close to 60% of the pre-war urban population, 39% of assessed housing partly damaged and 1% destroyed (January 2020) |
| yem-12 | D | World Bank Microdata Library, National Health and Demographic Survey 2013 (2015) | Wall categories recorded: straw or cane, cloth, dirt, carved stone, plain stone, cement blocks, local adobe, covered adobe |
| yem-13 | D | World Bank Microdata Library, National Health and Demographic Survey 2013 (2015) | Roof categories recorded: wood with cement or dirt, wood, straw or cane, cane and mud, metal plates, concrete |
| yem-14 | D | IHSN Survey Catalog, Household Budget Survey 2014 (2014) | Wall categories: cut stone, regular stone, cement block, sun-dried brick, burnt brick, mud, straw, textile, metal |
| yem-15 | D | IHSN Survey Catalog, Household Budget Survey 2005-2006 (2006) | Dwelling categories: single-family house, apartment, villa, habitable establishment, clad shelter, hut, tent |
| yem-16 | Ph | Wikimedia Commons, various authors, Category (2026) | Where house photographs are: 19 files (Sana'a, Haraz, Taiz, Tihama, Socotra), listed by name only |

- **Photographs:** none could be viewed. One Commons category is cited as a place to look.
- **Texts:** all are summarised in the compiler's words.

## Gaps

- **No shares of anything.** The survey categories show which materials are common, not how common.
- **Colours, roofs, windows and storeys** are judgement; no colour is given in the tables.
- **Dark basalt houses** of the volcanic plateau were in the first draft; no source opened mentions them.
- **Post-2015 building and war damage** outside the 16 assessed cities are unknown.
- **Fetches that failed** (not cited): the 2013 survey report (403); the CRAterre shelter response profile (403 on two hosts); a Durham thesis on Yemeni building (too large); two papers on Yemeni materials (403, 500); a King Saud University paper (404); UN-Habitat's Sana'a and Aden city profiles (no answer; too large).
