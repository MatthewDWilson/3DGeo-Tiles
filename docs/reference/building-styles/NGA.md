# Nigeria (NGA): ordinary building styles

Nigeria builds in cement block and in mud, under metal sheet. In 2023/24, 61.5% of households had outer walls of cement or concrete, and four in five roofs were zinc or corrugated iron sheet (nga-1). The divide runs north to south and town to country: cement walls are 84% in towns and 51% in the country, 88% in the South East and under half in the North West and North East, where mud is the majority (nga-1). Mud is giving way fast: in a 2006 survey 54% of sample households had mud walls, 13% mud roofs and 18% thatch (nga-5, nga-6). The ordinary dwelling is a room or a few rooms in a single-storey building shared with other households: 44.5% of sample households in 2018/19 called their dwelling a compound house, 19.6% a separate house and 12.6% a flat (nga-2). Roof forms, storeys, every colour and all the non-residential classes rest on the compiler's judgement or are left empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). Nigeria's last census was in 2006 and its housing tables could not be found, so the statistics are from household surveys; several are unweighted sample counts and say so.

Data: [`tables/NGA-regions.csv`](tables/NGA-regions.csv), [`tables/NGA-classes.csv`](tables/NGA-classes.csv), [`tables/NGA-sources.csv`](tables/NGA-sources.csv). Source ids such as `nga-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `nga-country`: Nigeria | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most:

- **North West and North East:** mud walls in 56.5% and 56.6% of households (nga-1); Hausa courtyard compounds behind a perimeter wall, of red laterite earth, repaired each dry season, with tin now replacing mud and thatch roofs (nga-16, nga-17, nga-21).
- **South East and South South:** cement or concrete walls in 88.4% and 85.2% of households (nga-1); stilted timber houses under zinc sheet along the coast and in the delta (nga-12).
- **South West and Lagos:** 72.6% cement walls and 13.1% asbestos roofs, four times the national share (nga-1); rooming houses, blocks of flats and the stuccoed Afro-Brazilian houses of old Lagos (nga-7, nga-15, nga-16).
- **North Central:** half cement, half mud (50.9% cement; nga-1), with Abuja's planned districts and towers (nga-19).

Climate classes are the compiler's; no source opened states them.

## National statistics

Households by wall and roof material. Only the 2023/24 figures are weighted estimates; the others are sample counts from data dictionaries and are not population estimates. An empty cell means the figure was not read.

| Walls | 2006 (nga-5) | 2018/19 (nga-3) | 2021 (nga-8) | 2023/24 (nga-1) |
|---|---:|---:|---:|---:|
| Cement, concrete, cement or sandcrete block | 38.7% | 52.2% | 64.7% | 61.5% |
| Mud, mud brick, unburnt brick, mud with stone or bamboo | 54.2% | 43.6% | 21.9% to 25.0% | rural 41.7% |
| Wood or bamboo | 1.7% | 2.4% | 1.4% | |
| Burnt brick | 0.8% | 0.7% | 2.3% | |

| Roof | 2006 (nga-6) | 2018/19 (nga-4) | 2021 (nga-9) | 2023/24 (nga-1) |
|---|---:|---:|---:|---:|
| Metal sheet (iron, zinc, long span) | 62.9% | 80.4% | 82.5% | 79.9% |
| Thatch or palm | 18.3% | 11.2% | 9.4% | |
| Mud | 13.0% | 2.9% | | |
| Asbestos or fibre cement | 1.7% | 3.2% | 1.6% | 13.1% in the South West |
| Concrete | 1.8% | 1.8% | 1.1% | |
| Tiles or shingles | 0.2% | 0.2% | 3.3% | |

- **Town and country, 2023/24 (nga-1):** urban walls 84.1% cement or concrete; rural 51.1% cement or concrete and 41.7% mud. Roof material differs little between town and country. The report's text gives no national figure for mud; about three in ten households is the compiler's inference.
- **Dwelling type, 2018/19 sample (nga-2):** compound house 44.5%, separate house 19.6%, flat 12.6%, huts in the same compound 12.1%, semi-detached 5.6%, huts in another compound 4.3%.
- **Lagos, 2005-06 sample (nga-7):** multi-household house 49.7%, room in a main dwelling 25.2%, flat in a block 11.9%, single-household house 5.5%, bungalow, storey building or town house 4.4%, shacks 2.9%.
- **Rooms, 2023/24 (nga-1):** two rooms 29.3% of households, three 25.2%, one 13.7%; one or two rooms in 55.5% of urban households.
- **Stock:** about 41 million dwellings in 2020 in one model, 79% of them informal (nga-11); 50.3 million buildings in another, 49.0 million of them residential (nga-13).

## `detached_house`

Every house that is not a block of flats. Four kinds make up the class (nga-11, nga-12):

- **Bungalow:** a single-storey house of hollow sandcrete block, often behind a fence wall, with a pitched roof of corrugated metal on timber. Sandcrete is a yellow-white cement and sand block of about 45 by 30 by 15 cm (nga-18).
- **Compound or rooming house, "face-me-I-face-you":** one- or two-room lettings on both sides of a passage that runs to the front door, kitchen and bathrooms shared; usually one storey; under one roof or one roof per row (nga-12, nga-15).
- **Mud house:** laterite earth walls, once under thatch and now mostly under zinc sheet, with kitchen and store as separate buildings in the yard (nga-12). In the north it is a walled compound (nga-17).
- **Improvised house:** timber on stilts under zinc sheet in coastal settlements (nga-12).

The wall and roof shares in the table are the compiler's reading of the survey figures with flats taken out. Roof forms (hip 0.50, gable 0.30) are judgement; one study of staff houses names gable and hip as the usual forms and galvanised iron and long-span aluminium as the usual sheets (nga-22). A trader describes corrugated iron and zinc as the cheap roofs and aluminium and stone-coated steel as the dear ones, sold in several colours (nga-23). Colours are the compiler's reading of descriptions: bare and weathered sheet, rust, painted render, grey block, red earth.

## `terrace_row`

Left empty. Semi-detached houses were 5.6% of sample households (nga-2). Rows of rooms sharing walls are described under the compound house (nga-12). No source opened describes terraces of duplexes.

## `apartment`

Flats were 12.6% of sample households nationally and 11.9% in Lagos, where half the households lived in multi-household houses (nga-2, nga-7). Blocks have two storeys or more, sandcrete block walls and pitched metal roofs; informal blocks share bathrooms (nga-11, nga-12). Storeys, roof forms and colours are empty.

## `shop_commercial`, `office`, `industrial`

- **Shops:** empty. Markets are named (Idumota, Balogun, Kurmi; nga-20, nga-21); no source describes shop buildings.
- **Offices:** 45 tall buildings of 11 to 34 floors are listed, 31 in Lagos, 7 in Abuja and 3 at Eko Atlantic, built from 1960 to 2026 (nga-19); the business district is on Lagos Island (nga-20). Materials are not described.
- **Industry:** empty. Industry sits on the Lagos mainland, at the ports and in free zones (nga-20); the exposure model has 0.2 million industrial and 1.1 million commercial buildings (nga-13).

## `rural_farm`

Village houses stand for farm buildings. Rural walls are 51.1% cement or concrete and 41.7% mud (nga-1). Thatch needs a pitch of 34 to 45 degrees and sheet 12 to 18 (nga-24). Poultry houses are open-sided and gabled, with mesh above low walls, and no wider than 8 m (nga-25).

## Sources

30 sources: 9 statistics, 2 datasets, 14 literature, 5 photograph pages. The full list with URLs and licences is in [`tables/NGA-sources.csv`](tables/NGA-sources.csv).

| Ids | What |
|---|---|
| nga-1 | General Household Survey-Panel, Wave 5, 2023/24 (NBS): weighted wall and roof shares, by zone in the text |
| nga-2 to nga-4 | Living Standards Survey 2018/19: dwelling type, walls, roofs (sample counts) |
| nga-5, nga-6 | Core Welfare Indicators Survey 2006: walls, roofs (sample counts) |
| nga-7 | Lagos Household Survey 2005-06: house type (sample counts) |
| nga-8, nga-9 | Multiple Indicator Cluster Survey 2021: walls, roofs (sample counts) |
| nga-10 to nga-12 | Asylum agency country report; a residential stock model and its supplement |
| nga-13, nga-14 | Global Exposure Model: building counts (CC BY-NC-SA, reference only) |
| nga-15 to nga-21 | Wikipedia: rooming house, architecture, Hausa building, sandcrete, tall buildings, Lagos, Kano |
| nga-22 to nga-25 | A roof study (abstract), a roofing trader, two FAO manuals |
| nga-26 to nga-30 | Wikimedia Commons: one category and four photograph pages (captions only) |

## Gaps

- **No census tables.** The 2006 census housing tables (type of housing unit, walls, roofs) were not found. The 2018/19 survey report was too large to open and the 2021 MICS snapshot refused the request, so those two surveys are cited from unweighted data-dictionary counts.
- **The 2023/24 appendix tables could not be read,** so only the figures in the report's text are used: mud walls nationally and thatch in that year are not given.
- **No photograph could be viewed.** Photograph pages gave captions only. Every colour, the roof forms, pitches, windows and eaves are judgement or empty.
- **Storeys:** no statistics. Construction year: none.
- **Shops, offices below tower height, industry and farm buildings:** no source describes them.
- **Refused or failed:** two Nigerian newspaper pages (403), the MICS snapshot (403), the NBS survey report (too large), two NBS catalogue addresses (404; the same tables were read at another NBS address).
