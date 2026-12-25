# Guatemala (GTM): ordinary building styles

Guatemala's ordinary building is a low house of concrete block under corrugated metal sheet (lámina). The 2018 census, as reported, found brick, block or concrete to be the main wall of 64.7% of dwellings, adobe of 15.3% and timber of 12.1%; metal sheet covered 68.1% of roofs. Concrete slab roofs are the second kind: about a fifth of households in 2014 and 28% of the households that receive money from abroad. Adobe is in long retreat (30.6% of dwellings in 1980) but still makes half the walls of two departments. Towers and nearly all flats stand in the capital. The official census tables could not be opened, so the figures here come from news reports of the census, a United Nations study that used it and an earlier survey; no table of dwelling types or building ages was found.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/GTM-regions.csv`](tables/GTM-regions.csv), [`tables/GTM-classes.csv`](tables/GTM-classes.csv), [`tables/GTM-sources.csv`](tables/GTM-sources.csv). Source ids such as `gtm-2` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `gtm-country`, the whole country. The country has three belts (gtm-21): the highlands, where most cities are, the Pacific coast and the northern lowland of Petén. The parts that differ most from the national row:

- **The capital region** (Guatemala City, Mixco, Villa Nueva and neighbours; about 3 million people; gtm-17, gtm-22). Adobe is 2.2% of walls in the department (gtm-2) after the earthquakes of 1917, 1918 and 1976 (gtm-17, gtm-18). All the towers, most flats and most estates of houses in series are here (gtm-12, gtm-14). Climate Aw bordering Cwb (gtm-17).
- **The western and central highlands.** Cool (Cwb at Quetzaltenango, gtm-20). Adobe is 50.8% of walls in Totonicapán, 44.5% in Quiché and 37.9% in Huehuetenango (gtm-2). Money from abroad is replacing two-room adobe houses with painted concrete houses of two and three storeys (gtm-11).
- **The east.** Hotter and drier (gtm-21); adobe is 50.8% of walls in Jalapa, 30.7% in Chiquimula and 28.6% in Jutiapa (gtm-2).
- **The Pacific coast, the Caribbean side and Petén.** Hot and humid (gtm-21). Adobe is rare below 1,000 m (gtm-8). Timber and palm thatch are expected here, but no source opened gives shares by department.

A later split into the capital region, the highlands and the lowlands is the obvious next step.

## National statistics

Walls and roofs of dwellings. The 2018 figures are the census as reported by the press (gtm-1, gtm-2, gtm-3); the 2014 column is the living-conditions survey (gtm-5); the last column is the census figure for households that receive remittances (gtm-4).

| Material | 2018, all | 2014 survey | 2018, remittance households |
|---|---:|---:|---:|
| Walls: brick, block or concrete | 64.7% | block 58.2% | block 66.1%, concrete 6.5% |
| Walls: adobe | 15.3% | 16.4% | 16.2% |
| Walls: timber | 12.1% | – | – |
| Walls: metal sheet, bajareque, poles or cane, other | 7.9% (remainder) | – | – |
| Roof: metal sheet | 68.1% | 72.3% | 64.0% |
| Roof: concrete | – | 19.9% | 28.1% |
| Roof: tile | – | – | 6.0% |
| Roof: straw or palm | 1.7% | – | – |

- **Counts:** 3,275,931 households (gtm-1); about 3.9 million private dwellings, 604,600 of them of adobe (gtm-2); more than 2.68 million dwellings under metal sheet (gtm-3).
- **Trend:** block rose from 40.8% of households in 2000 to 58.2% in 2014 and concrete roofs from 12.4% to 19.9%; adobe fell from 25.0% to 16.4% (gtm-5), and was 13.3% in the 2022-2023 survey, 19.6% in the country and 8.4% in towns (gtm-2).
- **What the census asks:** dwelling type (formal house, flat, room in a tenement, rancho, improvised) and the wall and roof categories above (gtm-6). The shares of dwelling types were not found.
- **Use in the tables:** the `detached_house` row takes these shares for all dwellings. The concrete-roof share (0.22) lies between the two figures above; tile (0.05) and asbestos cement (0.03) are estimates.

## `detached_house`

- **The block house.** The most widely built type: one storey, 6 to 10 m square, a storey of about 3 m, 0.14 m walls of concrete block tied by concrete columns and beams, and mainly a light roof of galvanised sheet on steel profiles. It spread after the 1976 earthquake destroyed adobe houses (gtm-10, gtm-18).
- **The adobe house.** One storey, walls 0.4 to 0.6 m thick, a storey of about 2.5 m, a gabled or single-pitch timber roof under clay tile, thatch or sheet. Common above 1,000 m. Rural houses are separate rectangles; urban ones are L- or U-shaped round a yard (gtm-8). The smallest are one room of 3 to 6 m a side with two doors and no window, roofed in sheet with tile hoped for later (gtm-9).
- **The remittance house.** Two or three storeys of concrete, 150 to 200 m², in turquoise, yellow, blue, pink, orange or purple, with mirrored or tinted glass, metal balconies and often a shop below (gtm-11).
- **The timber house.** 12.1% of dwellings have timber walls (gtm-2). No source describes it.
- **Not known:** how much block is rendered and painted, roof forms, eaves and every colour. The colours in the table are judgement.

## `terrace_row`

- The census has no row-house category. Houses in series were 14% of the floor area permitted in seven municipalities of the capital region (gtm-12), and Mixco is made of residential neighbourhoods (gtm-22).
- **Informal settlements:** a count of 150 in five municipalities of the capital region found block or brick walls in 88% of settlements and sheet-metal walls in 68%; sheet roofs in 94.7% and slab roofs ("terraza") in 58% (gtm-7). These are shares of settlements, not of houses.
- **Colonial towns:** Antigua is largely adobe (gtm-9). The page on the town describes monuments only (gtm-19), and the street photograph found could not be viewed (gtm-30). The ochre and red fronts in the pack are judgement.
- All shares in the row are judgement.

## `apartment`

- Multi-family buildings were 17% of permitted floor area in the capital region, mostly in zones 4, 9, 10, 11, 13, 14, 15 and 16; a third of projects offer homes of 51 to 80 m², some of about 35 m² (gtm-12, gtm-13).
- No source describes the buildings, and none covers the self-built blocks of rented rooms. Materials and storeys are judgement.

## `shop_commercial`

- Remittance houses put a shop, eating place or store on the ground floor (gtm-11). Urban adobe buildings have shop openings over 2 m wide (gtm-8). A highland town street is catalogued under houses, balconies and shops (gtm-29, not viewed).
- Commercial building was 23% of permitted floor area in the capital region (gtm-12). Nothing was found on shopping centres or retail sheds.

## `office`

- 41 buildings of 70 m or more, with 15 to 32 floors (median 21), nearly all in zones 10, 14 and 15, most finished since 2008 (gtm-14). Zone 10 is the main business and hotel district (gtm-23).
- Heights are capped under the airport approach: 60 m in zone 10 (gtm-17). The tallest building is 112 m (gtm-14); a second list gives 101 m (gtm-15).
- The lists give no uses. Many recent towers are residential by name. Wall materials are judgement.

## `industrial`

- An industry body counts about 10,900 industrial units and more than 414 warehouse and park projects, growing south of the capital at Villa Nueva, Escuintla and Puerto Quetzal (gtm-25). The buildings are not described. The row is judgement.

## `rural_farm`

- Adobe is the wall of 19.6% of rural dwellings (gtm-2). Palm or straw roofs are 1.7% of all dwellings (gtm-1). A photograph is captioned as a hut under manaca palm leaf near the Golfo Dulce (gtm-31, not viewed).
- Barns, stores and packing sheds are not described by any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in `tables/GTM-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| gtm-1 to gtm-3 | S | Press reports of the 2018 census (Emisoras Unidas, Prensa Libre, La Hora) | Wall and roof shares, adobe by department and year |
| gtm-4 | S | OIM and UNFPA, migration study on the 2018 census | Materials of remittance households |
| gtm-5 | S | INE, living-conditions survey 2014 (presentation) | Block, adobe, concrete and sheet, 2000 to 2014 |
| gtm-6 | S | INE, 2018 census questionnaire | Categories |
| gtm-7 | L | TECHO, count of informal settlements 2021 | Settlement materials |
| gtm-8 to gtm-10 | L | World Housing Encyclopedia reports 144, 136, 161 | Adobe and block houses |
| gtm-11 | L | BBC News Mundo on remittance houses | Highland houses |
| gtm-12, gtm-13 | L | Prensa Libre; Estrategia y Negocios | Permits, flats |
| gtm-14, gtm-15 | L, D | Wikipedia list of tallest buildings; CTBUH | Towers |
| gtm-16 | D | GEM exposure model page | Totals only |
| gtm-17 to gtm-24 | L | Wikipedia: Guatemala City, 1976 earthquake, Antigua, Quetzaltenango, geography, Mixco, Zona 10, Hurricane Mitch | Setting, climate |
| gtm-25 | L | News in America on warehouses | Industry |
| gtm-26 to gtm-31 | Ph | Two Commons categories and four file pages | Reference; images not viewed |

Photographs: four file pages were read for author, licence and caption (Luis-Ro Martinez, Sapfan, Rene Hernandez, Jjaz; all share-alike). The images themselves could not be viewed, so no colour rests on a photograph. Nothing is copied.

## Gaps

- **No official census table was opened.** The INE census site returned an empty page. Shares come from press reports and a study; timber is from one article, and sheet-metal, bajareque and cane walls are only a remainder.
- **No dwelling-type, storey or age statistics.** `stock_share` and `eras` are empty in every row.
- **Tile and asbestos-cement roofs** have no national share; concrete roofs have none for 2018.
- **No shares by department** except adobe. Timber and thatch in the lowlands are assumed, not shown.
- **Colours, roof forms, windows and eaves** are judgement throughout: no photograph could be viewed.
- **Shops, offices, industry and farm buildings** have almost no evidence.
- **Fetches that failed** (not cited): the INE census portal (empty); the ENCOVI 2014 report (over the size limit); the IADB housing value-chain study and the DHS reports site (403); the USAC metropolitan study (no answer); a census infographic (host not found); the GEM construction-practices page and two older World Housing Encyclopedia addresses (404); the Spanish Wikipedia pages guessed for housing and architecture (404).
