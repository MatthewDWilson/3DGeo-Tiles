# Türkiye (TUR): ordinary building styles

Türkiye has two building stocks that look nothing alike. By count, most buildings are low: 44% have one storey and 29% two, and half of the buildings standing in 2000 were load-bearing masonry of brick, concrete block, stone or adobe (tur-4, tur-5). By people, the country lives in flats: about 80% of urban households are in concrete-frame apartment blocks of three to seven storeys with hollow-brick infill, rendered, with balconies, and usually a tiled timber roof over the top slab (tur-8). The stock is young: among households that know the age of their building, half live in one built since 2001 (tur-1). Storeys, building age, structural system and wall material rest on the Building Census 2000, building permits and the 2021 household survey; roof forms, roof materials, the share of rendered walls, colours and every non-residential class are the compiler's judgement or are left empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The stock figures predate the earthquakes of February 2023.

Data: [`tables/TUR-regions.csv`](tables/TUR-regions.csv), [`tables/TUR-classes.csv`](tables/TUR-classes.csv), [`tables/TUR-sources.csv`](tables/TUR-sources.csv). Source ids such as `tur-4` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `tur-country`: Türkiye | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most are set by the wall material of masonry buildings, mapped by province in tur-4:

- **Aegean, Marmara, western and central Black Sea:** brick.
- **Eastern Mediterranean and the south-east:** concrete block (briket), still preferred to brick there after 2000.
- **Central and eastern Anatolia:** stone; adobe in central Anatolia, where masonry is still built (Yozgat, Nevşehir, Kırşehir, Niğde).
- **Eastern and central Black Sea:** timber.
- **The largest cities:** tall buildings are confined to a few of them (tur-5).

Climate classes are the compiler's; no source opened states them.

## National statistics

Buildings, from the Building Census 2000 and occupancy permits 2001–2015 (tur-4):

| | Census 2000 | Permits 2001–2015 |
|---|---:|---:|
| Buildings | 7,838,675 | 1,221,607 |
| Dwellings per building | 2.4 | 5.1 |
| Residential | 86.0% | 85.7% |
| Load-bearing masonry | 51.2% | 5.7% |
| Frame (concrete, with a little steel and timber) | 48.5% | about 91% concrete |
| Prefabricated | 0.3% | 1.3% |

- **Age:** 3.27 million buildings from before 1980 (74% masonry), 4.50 million from 1980–2000 (37% masonry), 1.22 million permitted in 2001–2015 (tur-4).
- **Walls of masonry buildings, 2000:** brick 40%, concrete block 22%, stone 18%, adobe 14%. **Infill of framed buildings:** brick 79%, block 14% (tur-4). Across the whole stock about 65% of buildings have brick walls or infill (tur-5).
- **Storeys of buildings** (census 2000 with permits to 2018, 9.39 million buildings): one 44.4%, two 29.5%, three 5.9%; 78.9% are low-rise by the thesis's definition (tur-5).

Households, Survey on Building and Dwelling Characteristics 2021 (tur-1, cross-checked with tur-3):

| Storeys of the building | Households | Period built | Households |
|---|---:|---|---:|
| One | 11.7% | 1980 or earlier | 12.6% |
| Two | 17.3% | 1981–2000 | 30.9% |
| Five | 14.4% | 2001–2010 | 19.3% |
| Six | 13.0% | 2011–2021 | 28.1% |
| Ten or more | 9.5% | Not known | 9.1% |

- The other heights were shown only in charts that could not be read.
- Of households in buildings of three or more storeys, 53.6% have no lift.

## `detached_house`

- **Form:** one storey in most cases, by the building counts above. Traditional houses have a four-pitched roof with wide eaves (tur-12); rural masonry houses have tiles on timber or an earth roof on beams (tur-11). The roof-form shares are judgement.
- **Walls:** masonry of brick, concrete block, stone or adobe, by region as listed above, and concrete frames with brick infill in newer houses (tur-4). Adobe and timber all but stop after 1990 (tur-4). How many brick walls are left unrendered is not recorded; the table's 0.10 is judgement.
- **Timber:** the timber frame with infill (hımış) and lath-and-plaster (bağdadi) are the old town and village systems (tur-11, tur-12).
- **Eras:** 36% of buildings are from before 1980, 50% from 1980–2000, 14% from 2001–2015 (tur-4, all buildings).
- **Left empty:** windows, shutters, eaves, storey height and footprint.

## `terrace_row`

No statistics separate attached houses, and the row is empty. Two types are described: the old town house with a stone ground floor and a timber-framed upper floor that projects over the street (tur-12), and informal gecekondu quarters built by migrants since the 1950s, now being replaced by mass housing (tur-13). Istanbul's municipality is quoted as saying 60% of the city's dwellings are unlicensed (tur-11).

## `apartment`

- **The ordinary block:** a cast-in-place concrete frame of three to seven storeys, storey height 2.7 to 3.0 m with a taller ground floor of 3.5 to 4.5 m, plan about 12 by 18 m on its plot, hollow clay tile infill, large windows and cantilevered balconies, and a timber roof on rafters over the top slab (tur-8). Upper floors often overhang the ground floor, which is often open-fronted (tur-10).
- **Tunnel-form blocks:** shear-wall buildings cast in steel forms since about 1980, of four to six storeys or of ten to sixteen, with precast facade panels, about four flats a floor (tur-9, tur-10).
- **Mass housing:** TOKİ delivered more than 590,000 dwellings between 1984 and 2017 (tur-14), a few per cent of the stock.
- **Storeys and age:** see the household table; five and six storeys are the commonest heights after one and two.
- **Judgement:** hip against flat roofs, tile against other coverings, the share rendered, balconies on 0.8 of blocks, and colours. Mosaic-faced fronts have no vocabulary term.

## `shop_commercial`, `office`, `industrial`

- **Shops:** mostly the ground floor of apartment blocks (tur-8, tur-10). No source on shop buildings as such.
- **Offices:** nothing found.
- **Industry:** counts only. Non-residential buildings are 14% of the stock; prefabricated systems are rare and use light panels; industrial buildings and warehouses were 2.5 of the 32 million m² permitted in the third quarter of 2024 (tur-4, tur-7).
- The rows are empty and the pack's looks for these classes are judgement.

## `rural_farm`

Rural masonry is mostly stone, concrete block and adobe, where urban masonry is mostly brick (tur-4). Roofs are tile on timber or earth (tur-11). No source describes barns or sheds, so the shares in the row are judgement guided by the census wall materials. Earth roofs are entered as `concrete_slab` for want of a term.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/TUR-sources.csv`](tables/TUR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| tur-1 | S | TÜİK, Building and Dwelling Characteristics 2021 (bulletin text, reproduced) | Households by storeys and period |
| tur-2, tur-3 | L | TÜİK press notice; Hürriyet Daily News | Confirmation and cross-check |
| tur-4 | L | Ay and Eroğlu Azak 2021 | Census 2000 and permits: system, walls, age |
| tur-5 | L | Talas Soylu 2019 (thesis) | Census 2000 and permits: storeys |
| tur-6, tur-7 | L | Eroğlu Azak and Ay 2023; permit statistics in the press | Background; floor area by use |
| tur-8 to tur-10 | L | World Housing Encyclopedia reports 64 and 101, and a 2026 note | Apartment blocks |
| tur-11, tur-12 | L | Korkmaz and others 2010; Ministry of Culture and Tourism | Rural and traditional houses |
| tur-13 to tur-15 | L | Wikipedia: Gecekondu, TOKİ; Housing Europe | Informal and mass housing |
| tur-16 to tur-20 | Ph | Wikimedia Commons, two categories and three files | Where photographs are |

- **Statistics at second hand:** tur-4 and tur-5 are academic tabulations of TÜİK's census and permit data, and tur-1 is the bulletin's text on another site. TÜİK's own tables were not opened.
- **Photographs:** only the pages were read; the images could not be viewed, so nothing in the tables rests on a photograph, and none is copied.

## Gaps

- **Roofs:** no statistics on roof form or covering. A trade-association breakdown of roofing sales exists but the pages refused the fetch.
- **Render against bare brick or block,** and all colours: judgement.
- **Storeys three, four and seven to nine** of the 2021 survey were in charts only.
- **The census is from 2000.** Later buildings are known from permits, which leave out unlicensed building.
- **Houses against other low buildings** are not separated, so `stock_share` is empty.
- **Shops, offices, industry and farm buildings:** no description found.
- **Regions** are described in words only, from maps in tur-4.
- **Refused or failed fetches** (not cited): the DHS 2018 final report (403); three press pages on the roofing sector (403); a paper on the classification of rural houses (403); Habertürk's report of the 2021 survey (aborted); an OECD table of dwelling types (moved); a World Bank feature (404).
