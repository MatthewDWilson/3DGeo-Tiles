# Fiji (FJI): ordinary building styles

Fiji's ordinary building is a single-storey house under a low corrugated metal roof. The 2017 census counted 191,910 households: 96% live under a metal roof, and the walls divide almost evenly three ways between concrete block (37%), corrugated metal on a timber frame (36%) and timber (24%). Towns have more concrete and the countryside more metal and timber. The thatched bure, the traditional house, is under 1% of the stock. Flats, shops, offices and sheds are few beside the houses, and almost nothing is published about them: those classes below are mostly judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/FJI-regions.csv`](tables/FJI-regions.csv), [`tables/FJI-classes.csv`](tables/FJI-classes.csv), [`tables/FJI-sources.csv`](tables/FJI-sources.csv). Source ids such as `fji-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `fji-country`: Fiji | whole country | The same three house types and the same metal roof occur in every province; only their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Suva–Nausori corridor and the west (Ba, Nadroga-Navosa):** about half of urban walls are concrete; the only tall buildings and most flats are in Suva.
- **The north (Bua, Cakaudrove, Macuata):** timber leads, with about half of all walls, urban and rural.
- **Rural areas and outer islands:** metal walls lead (45%), concrete is under a quarter.
- **Climate:** wet windward south-east (Suva, about 3,000 mm of rain a year, fji-10) and a drier monsoonal west (Nadi, about 2,000 mm, fji-12). The classes `Af` and `Am` are the compiler's reading; no source gives the codes.

## National statistics

Households by main material of the outer walls, census 2017. The counts are sums made by the compiler from the provincial tables reproduced in fji-1.

| Wall material | Urban | Rural | All | Share of all |
|---|---:|---:|---:|---:|
| Concrete, cement or brick | 52,428 | 18,775 | 71,203 | 37.1% |
| Metal, iron or aluminium | 32,181 | 37,611 | 69,792 | 36.4% |
| Wood | 22,130 | 23,823 | 45,953 | 23.9% |
| Masonite | 1,398 | 1,084 | 2,482 | 1.3% |
| Traditional materials | 67 | 1,144 | 1,211 | 0.6% |
| Other | 511 | 758 | 1,269 | 0.7% |
| **All** | **108,715** | **83,195** | **191,910** | **100%** |

Households by main material of the roof (same source):

| Roof material | Urban | Rural | Share of all |
|---|---:|---:|---:|
| Metal, iron or aluminium | 103,191 | 80,907 | 95.9% |
| Concrete, cement or brick | 3,577 | 793 | 2.3% |
| Wood | 1,722 | 826 | 1.3% |
| Traditional materials | 65 | 302 | 0.2% |
| Other | 160 | 367 | 0.3% |

- **By area (walls, urban):** Central division provinces 48% concrete, 29% metal, 21% wood; western provinces 55%, 31%, 12%; northern provinces 19%, 23%, 55%.
- **A second count:** the 2021 household survey sample gives metal roofs 96.5%, and walls of cement or block 36%, corrugated iron 31%, wood planks 16% and plywood 11% (fji-2, fji-3). These are unweighted sample counts, with plywood as its own answer; they agree with the census.
- **Dwelling type:** 77% of households live in a detached one-family house (fji-1). The split of the rest was in a chart that could not be read.
- **Size:** the median floor area is about 80 m² for concrete houses and 60 m² for timber-frame houses, reached by adding on over the years (fji-1).
- **Age:** no data on the age of the stock exists (fji-1). The `eras` cells are empty.
- **Informal settlements:** about 60,000 people, 15% of the urban population, in about 200 settlements by one national estimate (fji-1); 17% to 30% of Greater Suva by two counts (fji-5, fji-6); about 140,000 people in substandard settlement housing by another (fji-7).

## `detached_house`

- **Three types,** which the census separates by wall material: the rendered and painted concrete block house; the timber-framed house clad in corrugated iron; the timber house. A recovery guide uses the same three, plus the bure and makeshift houses (fji-1).
- **Roof:** corrugated metal on nearly all. Gable and hip shares, pitch and eaves are judgement.
- **Settlement houses** are built of second-hand corrugated metal, wood and plastic (fji-9); the census counts them with metal or wood.
- **The bure** (timber frame, thatch, no windows) is about 1% of the stock (fji-1). Navala in the Ba highlands is the one village still built of them, with over 200 (fji-14). Elsewhere the word now means a resort cabin (fji-15).
- **New low-cost houses** are of local timber, concrete and metal roofing (fji-7). Cyclone Winston damaged over 30,000 houses in 2016 (fji-8), so much of the rural stock is recent.

## `terrace_row`

- No source describes attached houses, and none counts them. Nadi is said to build medium-density complexes (fji-12). The row holds a roof material and a storey range only.

## `apartment`

- Central Suva is gaining multi-storey apartment blocks, executive apartments and multi-unit rental flats as land runs short (fji-5).
- The Public Rental Board lets 1,553 flats across the country and adds blocks of 36 to 48 flats (fji-20). The Housing Authority and a relief trust also build (fji-5, fji-6).
- Heights, forms and finishes are judgement.

## `shop_commercial`

- Levuka, the old capital, keeps wooden colonial stores, the oldest of 1878 (fji-13). Suva has colonial shop streets and a six-storey shopping centre of 2009 (fji-10); Lautoka a main shopping street and market (fji-11).
- The ordinary two-storey concrete shop of the towns is not described in any source read.

## `office`

- All tall buildings are in central Suva: a 17-floor concrete tower of 1985 (65 m), two others of 61 m and 78 m, and a 28-floor tower topped out in 2021 and still unfinished (fji-17, fji-18, fji-19). Mid-rise offices are not described anywhere; the row is judgement.

## `industrial`

- Suva: Walu Bay (factories, warehouses, shipyards, a brewery), Vatuwaqa, Raiwaqa and Laucala Beach (fji-10). Lautoka: the sugar mill of 1903, the port, timber mills, a distillery and steelworks (fji-11). Nothing describes the sheds; the row is judgement.

## `rural_farm`

- The row describes rural dwellings: village houses and the houses of cane farms. Rural walls are 45% metal, 29% wood and 23% concrete; 97% of roofs are metal (fji-1).
- Village by-laws ask for a house of at least 27 m² and 5.5 m between houses; many village houses have a separate kitchen building (fji-1).
- Sugar cane is a main export, grown by smallholders since the indenture period (fji-16); Lautoka is the mill town of the cane region (fji-11). No source read describes farm sheds.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/FJI-sources.csv`](tables/FJI-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| fji-1 | S | UNDP, Pacific housing guide 2023 (census 2017 tables) | Wall and roof material, dwelling type, sizes |
| fji-2, fji-3 | S | Fiji MICS 2021, wall and roof variables | A second count of materials |
| fji-4 | S | Census 2007, wall variable | Census categories |
| fji-5, fji-6 | L | UN-Habitat, Greater Suva and national urban profiles, 2012 | Settlements, flats, providers |
| fji-7 | L | Habitat for Humanity, Fiji profile | Settlement numbers, new houses |
| fji-8 | L | Elkharboutly and Wilkinson 2022 (abstract) | Cyclone damage, traditional houses |
| fji-9 | L | The Fiji Times, 2023 | Settlement house materials |
| fji-10 to fji-16 | L | Wikipedia: Suva, Lautoka, Nadi, Levuka, Navala, Bure, Fiji | Towns, industry, bure, climate |
| fji-17, fji-18 | L | Wikipedia: two Suva towers | Tall buildings |
| fji-19 | D | The Skyscraper Center, Fiji | Heights |
| fji-20 | L | Fijivillage, 2018 | Public rental flats |
| fji-21, fji-22 | Ph | Commons: Buildings in Suva; one street photograph | Reference only |

- **Photographs:** no image was viewed. The tool used returns a page's text, so only the category list and one description page were read. Colours in the tables are therefore judgement throughout. Texts are summarised in the compiler's words; nothing was copied or saved.

## Gaps

- **Everything visual:** colours, roof forms, windows, verandas and eaves rest on no source.
- **No statistics** on storeys, building age, or any non-residential class. Dwelling types other than detached are not split.
- **Flats, shops, offices and sheds** rest on a few sentences each.
- **Fetches that failed** (not cited):
  - The 2017 census report on a regional data portal (expired certificate) and the government's census release page (404); the exposure summary for Fiji in a global risk model (404) and the catastrophe-risk country brochure (403).
  - Two shelter-sector reports on Fijian building practice in a web archive (blocked by an automated-access check); a journal paper on rebuilding at Navala (the repository returned its header only); a sugar-farming paper (503); census variables for 1986 and 1996 (404); the housing ecosystem report of a housing charity (no text could be read from the file).
  - Commons category "Houses in Fiji" (404; the name was a guess).
