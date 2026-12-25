# South Africa (ZAF): ordinary building styles

South Africa lives in single-storey houses of brick and concrete block. In the 2022 census 88.5% of households had a formal dwelling, 8.1% an informal one (a shack) and 3.1% a traditional one; the 2023 household survey puts these at 83.5%, 12.2% and 3.9% (zaf-1, zaf-3). Three households in ten (29.9%) live in a house the government built or subsidised, the small "RDP" house of about 40 square metres (zaf-4, zaf-19). Corrugated iron is the roof of 55.9% of households, tile of 29.0% and asbestos-cement sheet of 9.9% (zaf-2). Walls are brick for about six households in ten, cement block for two, and corrugated iron for one (zaf-5). Flats are few and stand in the city centres and along some suburbs; walled townhouse complexes are the growing type in the cities (zaf-12, zaf-21). Shares of roof forms, of face brick against plaster, and every colour are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The statistics office's own website refused every request, so its figures were read from copies on the government's website, from its news agency and from a university data archive.

Data: [`tables/ZAF-regions.csv`](tables/ZAF-regions.csv), [`tables/ZAF-classes.csv`](tables/ZAF-classes.csv), [`tables/ZAF-sources.csv`](tables/ZAF-sources.csv). Source ids such as `zaf-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `zaf-country`: South Africa | whole country | The survey is at country level in this pass: brick and block houses under iron or tile, the subsidy house, shacks, few flats. | none | medium |

The parts of the country that differ most:

- **Eastern Cape and KwaZulu-Natal:** traditional dwellings are 11.7% and 8.0% of households in the census, 17.1% and 10.3% in the 2023 survey (zaf-1, zaf-3). These are the rural homesteads with round thatched houses (zaf-16, zaf-30).
- **Western Cape and Gauteng:** the most shacks, about 11% of households each in the census and 19.2% and 18.4% in the 2023 survey; 16.0% across the metros (zaf-1, zaf-3). Gauteng also has the townhouse complexes (zaf-21) and the office and flat towers (zaf-17, zaf-18).
- **Northern Cape and Free State:** the most subsidy houses, 40% and 37.6% of households (zaf-4).
- **Limpopo and Mpumalanga:** almost wholly formal houses (94.7% and 92.2%), yet Limpopo has the fewest subsidy houses, 18.3% (zaf-1, zaf-4): these are houses that families built themselves in the villages.
- **Western Cape winelands:** whitewashed, thatched Cape Dutch farmhouses (zaf-15).

## National statistics

Households by type of main dwelling, percent (zaf-1; the last column is the 2023 household survey, zaf-3):

| Type | 1996 | 2001 | 2011 | 2022 | GHS 2023 |
|---|---:|---:|---:|---:|---:|
| Formal | 65.1 | 68.8 | 77.6 | 88.5 | 83.5 |
| Traditional | 18.3 | 14.8 | 7.9 | 3.1 | 3.9 |
| Informal | 16.2 | 16.4 | 13.6 | 8.1 | 12.2 |
| Other | 0.4 | 0.0 | 0.9 | 0.3 | |

- **Formal** includes houses, flats, cluster and town houses, semi-detached houses and formal rooms in a backyard (zaf-1, zaf-9). The census counts these separately, but no page that could be opened gives the counts.
- **The two sources disagree on shacks** (8.1% against 12.2%). Both are kept; the pack uses about one in ten.

Roof and wall material of the main dwelling:

| Material | Roof, GHS 2023 published (zaf-2) | Roof, GHS 2025 sample (zaf-6) | Wall, GHS 2025 sample (zaf-5) |
|---|---:|---:|---:|
| Corrugated iron or zinc | 55.9% | 65.5% | 9.6% |
| Tile | 29.0% | 22.3% | |
| Asbestos | 9.9% (16.9% in 2002) | 8.1% | 0.2% |
| Cement block or concrete | | 2.8% | 22.9% |
| Bricks | | | 61.4% |
| Mud, or mud and cement | | 0.1% | 4.5% |
| Thatch or grass | | 0.7% | 0.0% |
| Wood | | 0.0% | 0.8% |

- **The sample columns are unweighted** counts of 20,095 households from a data archive's catalogue; they are close to, but not the same as, published estimates. A second catalogue page for 2023 shows only 1,000 cases and was not used (zaf-7, zaf-8).
- **Other figures:** 58.6% of formal dwellings had five rooms or more in 2023 (zaf-2). Earth floors fell from 16.0% of households in 1998 to 1.2% in 2016 (zaf-10). About 6.7 million residential properties are registered, 35% of them in Gauteng (zaf-12).
- **Homes completed in the five largest metros, 2014–2023:** 248,687, of which 53% detached houses, 21% townhouses and 25% sectional-title flats (zaf-12).

## `detached_house`

- **The suburban house:** one storey, double-skin fired clay brick, a pitched roof (zaf-12). Whether the brick is left as face brick or plastered and painted is not in any statistic. Estate houses since the 1990s are "Tuscan": plastered, with terracotta-coloured tile roofs; the newest are white and grey boxes with much glass (zaf-22).
- **The subsidy house:** about 7.2 m by 6 m, two bedrooms, 140 mm walls plastered outside, a two-slope roof at 23° with a 0.35 m overhang (zaf-19); a surveyed batch of 1998–2006 measured 7 m by 5 m with four rooms (zaf-20). Over 1.1 million were built by early 2001, in uniform rows (zaf-13). They are 29.9% of households (zaf-4).
- **The township house and the shack:** older brick houses stand beside shacks and backyard shacks; in one Johannesburg township in 2001, 24% of residents lived in brick structures, 43% in shack areas and 27% in backyard shacks (zaf-14). Corrugated-iron walls are 9.6% of households (zaf-5).
- **Roofs:** the table above. Tile is commoner on the suburban house and iron and asbestos on the township and subsidy house; that split is judgement.

## `terrace_row`

- **Townhouse complexes:** walled groups of 20 to 30 units, each on one floor or two (zaf-23). 32,774 sectional-title schemes were registered in Gauteng in 1988–2011, housing about 18% of the province (zaf-21). A documented complex of 1988 has two-storey rows in white bagged plaster under gabled corrugated-iron roofs, a type its architects had built since the late 1960s (zaf-24).
- **Backyard rooms:** extra units behind township houses, let for income; plots hold about six families on average (zaf-14).
- **Not found:** shares, face brick against plaster, the Victorian terraces of the old inner suburbs. The table row is nearly empty.

## `apartment`

- Low-rise blocks are the older ones, in the suburbs; high-rise ones are in the centres (zaf-12). Inner Johannesburg was rebuilt as tower blocks after 1945; the tallest has 54 storeys (zaf-17).
- New building in the metros is one quarter sectional-title flats (zaf-12).
- Hostels for single workers were the first township housing (zaf-14). Materials and colours of flats were not found.

## `shop_commercial`, `office`, `industrial`

- **Shops:** nothing was found beyond the large malls of the new business districts (zaf-18).
- **Offices:** head offices left central Johannesburg for Sandton in the 1990s; it has a 55-storey tower of 2018 (zaf-18). No description of the ordinary office block was found.
- **Industrial:** nothing was found. The exposure model has 20.1 million buildings for the country, residential and other together (zaf-11); its tables by use were not opened.

## `rural_farm`

- **Homesteads:** the rondavel is round, with stone or block walls and a conical thatched roof; newer ones have cement block walls and sheet roofs (zaf-16). Ndebele houses are painted in bright patterns (zaf-22). Traditional dwellings fell from 18.3% of households in 1996 to 3.1% in 2022 (zaf-1).
- **Cape farmhouse:** whitewashed walls, thatch, a central gable, wooden sashes and green shutters, on an H plan, in the Western Cape winelands (zaf-15, zaf-22).
- **Commercial farms:** the farmhouse with a stoep and the steel shed are in the pack from the compiler's knowledge; no source opened describes them. The photographs filed as farmhouses are mostly wine estates (zaf-26, zaf-29).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Titles, URLs and licences are in [`tables/ZAF-sources.csv`](tables/ZAF-sources.csv).

| Ids | Kind | Source | Used for |
|---|---|---|---|
| zaf-1 | S | Statistics South Africa, Census 2022 statistical release | Dwelling types 1996–2022 and by province |
| zaf-2, zaf-3 | S | General Household Survey 2023, as published on gov.za | Roof materials; dwelling types by province |
| zaf-4 | S | SAnews on the census release | Subsidised dwellings, tenure |
| zaf-5 to zaf-9 | S | DataFirst catalogue pages, household surveys 2023 and 2025, census sample | Wall and roof material (unweighted); categories |
| zaf-10 | S | DHS Program data API | Floors 1998 and 2016 |
| zaf-11 | D | GEM exposure model, Africa | Building count (CC BY-NC-SA, reference only) |
| zaf-12 to zaf-18 | L | Wikipedia: housing, RDP, townships, Cape Dutch, rondavel, Hillbrow, Sandton | Types and districts |
| zaf-19 | L | Limpopo province, standard urban RDP house plan | The subsidy house's dimensions |
| zaf-20 | L | Nqasha and others 2025 | Low-cost masonry houses |
| zaf-21 to zaf-24 | L | PARI essay; Wise Move; Private Property; Heritage Portal | Townhouse complexes, estate styles |
| zaf-25 to zaf-30 | Ph | Wikimedia Commons: two categories, four file pages | Reference only; images not viewed |

- **Photographs:** the fetch tool returns a file page's text, not the picture. Authors and licences are recorded, but no colour or form was read from an image. None is copied.

## Gaps

- **Flats, townhouses, semi-detached and backyard dwellings:** the census counts them, but the statistics office's site refused the requests and the archive page shows no counts. The split of formal dwellings by type is therefore missing.
- **Face brick against plaster, concrete against clay tile, roof forms, every colour and window:** no statistics; judgement.
- **Shops, offices, factories, farm sheds:** no evidence at all.
- **Eras:** no construction-period statistics were found; the `eras` cells are empty.
- **Requests that failed (not cited):** every page on the statistics office's main site (403), and its older census tables site (503); Africa Check (403); a university blog on subsidy housing (403); two fetches of articles on house styles (500 and 502); a medical-archive article on backyard dwellings (verification page); a university thesis repository (no answer).
