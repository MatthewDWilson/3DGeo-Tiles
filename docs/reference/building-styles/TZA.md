# Tanzania (TZA): ordinary building styles

Tanzania counted its buildings in 2022, so the ordinary building is unusually well described. Of 14,348,372 buildings, 94.4% are single storey and only 0.5% multi storey; 94.3% stand alone; 91.4% are residential; 77.7% are roofed in corrugated iron sheets (tza-2). Walls are of four kinds in comparable numbers: burnt brick (36.3% of buildings), cement or stone block (22.3%), sun-dried brick (21.4%) and poles with mud (16.4%). Which one depends on where: cement block is 95.6% of households' walls in Dar es Salaam and 76.9% in Zanzibar, burnt brick about 80% in Ruvuma and Rukwa, sun-dried brick half of Singida and Tabora, poles and mud half of Tanga (tza-1). Thatch has fallen to a ninth of roofs. Multi-storey buildings are 68,724 in the whole country, nearly half of them in Dar es Salaam. Roof forms, every colour, windows and what shops, offices and sheds look like rest on the compiler's judgement or are left empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/TZA-regions.csv`](tables/TZA-regions.csv), [`tables/TZA-classes.csv`](tables/TZA-classes.csv), [`tables/TZA-sources.csv`](tables/TZA-sources.csv). Source ids such as `tza-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `tza-country`: Tanzania | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most (households' main dwellings, 2022 census; tza-1):

- **Dar es Salaam:** 95.6% cement block walls; 96.5% iron sheets, 1.6% tiles and 1.4% concrete roofs. It holds 32,219 of the country's 68,724 multi-storey buildings, and 8.1% of its buildings combine shop and dwelling (tza-2, tza-3).
- **Zanzibar:** 76.9% cement or rock block and 92.5% iron sheets; Stone Town's 1,709 coral-rag buildings (tza-14); 28.6% of buildings under construction against 13.9% on the Mainland (tza-2).
- **Southern highlands and the west:** burnt brick, 81.7% in Rukwa, 80.4% in Ruvuma, 67.9% in Kigoma, 57.6% in Morogoro and 57.0% in Iringa.
- **Central plateau:** sun-dried brick, 50.5% in Singida, 47.8% in Tabora and 33.2% in Dodoma; mud-and-leaf roofs on 13.7% of dwellings in Singida and 10.0% in Dodoma.
- **Coast and north-east:** poles and mud, 49.4% in Tanga, 44.4% in Lindi, 34.1% in Pwani and 29.4% in Arusha; grass or leaf roofs on 33.5% in Lindi and 26.1% in Mtwara (and 30.2% in Tabora).
- **Kilimanjaro and Arusha:** cement block 41.4% and 46.9%; Kilimanjaro has the most iron roofs outside the cities (96.3%).

Climate classes are the compiler's; no source opened states them.

## National statistics

Buildings, 2022 building census (tza-2; 14,348,372 buildings, 4,310,171 urban):

| | Urban | Rural | Total |
|---|---:|---:|---:|
| Single storey | 92.4% | 95.2% | 94.4% |
| Multi storey | 1.3% | 0.1% | 0.5% |
| Under construction (storeys not given) | 6.3% | 4.7% | 5.1% |
| Detached | 91.0% | 95.8% | 94.3% |
| Terrace or row | 5.9% | 2.7% | 3.6% |
| Semi-detached | 3.1% | 1.6% | 2.0% |
| Walls: burnt brick | 30.4% | 38.9% | 36.3% |
| Walls: cement or stone block | 51.2% | 9.9% | 22.3% |
| Walls: sun-dried brick | 10.1% | 26.3% | 21.4% |
| Walls: poles, planks or mud | 4.8% | 21.4% | 16.4% |
| Roof: corrugated iron sheets | 87.6% | 73.4% | 77.7% |
| Roof: grass or palm leaves | 2.3% | 16.4% | 12.1% |
| Roof: none yet | 8.5% | 6.2% | 6.9% |
| Roof: tiles, concrete or asbestos | 1.1% | 0.2% | 0.5% |

- **Use:** residential 91.4%, commercial-residential 3.4%, non-residential 5.2%. Of the non-residential, 43.1% are commercial (330,302 buildings), 16.5% institutions, 14.6% religious, 7.6% offices and 7.1% godowns or warehouses; the last two are read from a chart.
- **Units:** 98.2% of residential buildings hold one unit, 1.4% two and 0.4% three or more. 58.7% have one or two bedrooms.
- **Status:** 71.7% completed, 14.4% under construction, 5.6% temporary.
- **Multi-storey buildings by the census's count of storeys:** 53,348 with one, 8,587 with two, 3,318 with three, 1,485 with four, 752 with five and 1,234 with six or more. The compiler reads the count as floors above the ground floor.

Households by material of the main dwelling, 2022 census (tza-1; 14,152,803 households):

| | Urban | Rural | Total |
|---|---:|---:|---:|
| Walls: baked brick | 27.9% | 38.8% | 34.5% |
| Walls: cement or rock block | 56.5% | 9.5% | 28.1% |
| Walls: sun-dried brick | 9.3% | 24.5% | 18.5% |
| Walls: poles and mud | 4.2% | 23.2% | 15.7% |
| Walls: stone | 1.5% | 1.0% | 1.2% |
| Roof: iron sheets | 96.2% | 77.3% | 84.8% |
| Roof: grass or leaves | 1.9% | 18.0% | 11.6% |
| Roof: mud and leaves | 0.3% | 3.8% | 2.4% |
| Roof: tiles | 0.8% | 0.2% | 0.4% |
| Roof: concrete | 0.5% | 0.0% | 0.2% |

- **Over time (tza-4, Mainland households):** modern roofs, nearly all iron sheets, 43.6% in 2000/01, 67.6% in 2011/12 and 84.0% in 2017/18; brick, concrete or stone walls 24.7%, 48.2% and 59.1%. Tiles in Dar es Salaam fell from 3.2% to 1.0% of households between the last two rounds.
- **Wealth (tza-1):** the poorest fifth live mostly behind poles and mud (49.8%) under grass (46.6%); the richest fifth behind cement block (72.1%).

## `detached_house`

- **Block house:** sand-cement block on a proper foundation under iron sheets, lately also roofing tiles (tza-6). Most houses are self-built in cash and by stages; paint, coloured sheets and glass windows mark the better house (tza-8). 14.4% of all buildings were under construction in 2022 (tza-2).
- **Brick house:** burnt brick is the largest single wall material, and the usual one inland; in Iringa district 68.5% of modern houses in a small survey were of burnt brick (tza-10).
- **Earth house:** sun-dried brick, or poles packed with mud; two photograph pages describe brick houses rising beside the mud house they replace (tza-22, tza-23).
- **Swahili house:** the urban type, single storey, a corridor from a street veranda to the backyard with rooms on both sides, six rooms on average and up to twelve (tza-6); now of block and iron, extended with rental rooms round a courtyard, with netting and bars in the windows and open eaves (tza-7).

Hip against gable (0.45 and 0.40) and all colours are judgement; no photograph could be viewed.

## `terrace_row`

Terraces are 3.6% and semi-detached buildings 2.0% of buildings (tza-2). The material cells repeat the urban households' shares, which is judgement.

## `apartment`

Buildings with three or more units are 0.4% of residential buildings, and multi-storey buildings of every use 0.5% (tza-2). Of the 68,724, only 15,376 have two or more storeys by the census's count. Dar es Salaam has 32,219; Arusha (1.3% of its buildings) and Zanzibar's Mjini Magharibi (3.1%) follow. Zanzibar has the long Michenzani blocks of the 1970s (tza-18). No source describes the blocks themselves.

## `shop_commercial`, `office`, `industrial`

- **Shops:** 3.4% of buildings combine shop and dwelling and 2.3% are commercial only (tza-2). In Kariakoo Swahili houses were turned into commercial space (tza-9); its market is now a six-storey complex (tza-12).
- **Offices:** about 0.4% of buildings. A list of 63 tall buildings runs from 8 to 37 floors, about 56 of them in Dar es Salaam (tza-13).
- **Industry:** godowns, warehouses and industries are about 0.5% of buildings (tza-2); the exposure model has 0.1 million (tza-5).

## `rural_farm`

Rural houses stand for farm buildings. Rural households: 38.8% baked brick, 24.5% sun-dried brick, 23.2% poles and mud, 9.5% cement block; 77.3% iron sheets, 18.0% grass, 3.8% mud and leaves (tza-1). The old Chagga house was a round thatched beehive in a banana grove (tza-16).

## Sources

23 sources: 4 statistics, 1 dataset, 13 literature, 5 photograph pages. Full list: [`tables/TZA-sources.csv`](tables/TZA-sources.csv).

| Ids | What |
|---|---|
| tza-1 to tza-4 | 2022 census housing monograph; 2022 building census, national and Dar es Salaam; Household Budget Survey 2017/18 |
| tza-5 | Global Exposure Model: building counts (reference only) |
| tza-6 to tza-10 | UN-Habitat on Dar es Salaam's informal settlements; a study of Swahili houses; a self-build policy brief; Kariakoo; Iringa |
| tza-11 to tza-18 | Wikipedia: Swahili architecture, Kariakoo, tallest buildings, Stone Town, Dar es Salaam, Chaga people, Dodoma, Zanzibar |
| tza-19 to tza-23 | Wikimedia Commons: two categories and three photograph pages (text only) |

## Gaps

- **No photograph could be viewed.** Every colour, the roof forms, pitches, windows and eaves are judgement or empty.
- **Materials are not given by building type or use:** the rows other than houses borrow the urban or the Dar es Salaam shares.
- **Construction year** is not in any table read; `eras` is empty throughout.
- **The census's count of storeys** may start at the ground floor or above it; the report does not say.
- **Shops, offices, industry and farm outbuildings** have no descriptive source.
- **Refused or failed:** the building census's copy on the statistics office's main site and an article on the Swahili house (both over the fetch size limit); the housing-finance yearbook page (403); a journal article on Kariakoo (403); a scanned paper on house types (no text layer); Wikipedia pages for the architecture of Tanzania and the housing corporation (404).
