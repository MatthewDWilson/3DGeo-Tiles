# Albania (ALB): ordinary building styles

Albania has about 633,000 residential buildings and 1.08 million dwellings, and the two counts describe different countries. By buildings it is a land of small houses: 94% of residential buildings are detached or semi-detached houses, 85% had a single floor in 2011, and three in five of those with a known date were built after 1990, many of them without a permit. By dwellings it is half urban flats: 40% of dwellings are in apartment buildings, which are only 3% of buildings. The blocks built to 1990 are of brick or silicate brick and stop at five storeys; those built since are concrete frames with brick infill, up to 15 storeys, mostly in Tirana, Durrës and the coastal towns. A third of all dwellings were not occupied at the 2023 census. The statistics give type, floors and period; roof covering, render and every colour rest on a few engineering descriptions, and no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `alb-country`.

Data: [`tables/ALB-regions.csv`](tables/ALB-regions.csv), [`tables/ALB-classes.csv`](tables/ALB-classes.csv), [`tables/ALB-sources.csv`](tables/ALB-sources.csv). Source ids such as `alb-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Albania is surveyed as one region. A later split would start from these differences:

- **Tirana and Durrës:** most blocks and most new building. Of the 317 new buildings permitted in the last quarter of 2024, 114 were in Tiranë prefecture and 76 in Durrës, and Tiranë had seven tenths of the floor area (alb-3). Informal suburbs of self-built houses grew round both after 1990 (alb-13, alb-17).
- **The coast from Vlorë to Sarandë:** hotels and holiday flats; Sarandë has had an uncontrolled building boom (alb-16).
- **The south (Gjirokastër, Berat):** tall stone houses under stone-slab roofs, and old quarters of many-windowed houses (alb-11, alb-14).
- **The northern mountains:** fortified stone tower houses (alb-10); stone houses are photographed in Tropojë and Theth (alb-19).
- **Korçë and the south-east:** low houses and villas on cobbled streets (alb-15).

## National statistics

Dwellings by type of building, census of 2023 (alb-1), and residential buildings as the renovation strategy counts them from the same census (alb-5):

| Type of building | Dwellings | Share | Not occupied | Buildings | Share | Survey class |
|---|---:|---:|---:|---:|---:|---|
| Detached house | 508,643 | 47.0% | 29.2% | 508,643 | 80.4% | `detached_house` |
| Semi-detached house | 88,028 | 8.1% | 24.3% | 88,028 | 13.9% | `detached_house` |
| Row or terraced house | 54,000 | 5.0% | 29.8% | 15,692 | 2.5% | `terrace_row` |
| Apartment building | 431,858 | 39.9% | 39.4% | 20,573 | 3.3% | `apartment` |
| **All** | **1,082,529** | | **32.9%** | **632,936** | | |

- **Semi-detached houses** are counted one building per dwelling by alb-5; counted as pairs they would be 44,000 buildings.
- **Apartment buildings are large:** 302,821 of their dwellings are in buildings of 21 dwellings or more (alb-1).

Floors and period of residential buildings, census of 2011 (598,267 buildings; alb-2, table from alb-6):

| Floors | Buildings | Share | | Period, known dates only | Detached | Row | Apartment building |
|---|---:|---:|---|---|---:|---:|---:|
| 1 | 510,528 | 85.3% | | to 1960 | 9.0% | 26.4% | 8.3% |
| 2 | 60,862 | 10.2% | | 1961–1980 | 17.3% | 23.9% | 30.8% |
| 3–5 | 20,804 | 3.5% | | 1981–1990 | 15.6% | 9.8% | 22.0% |
| 6–10 | 5,575 | 0.9% | | 1991–2000 | 31.4% | 25.3% | 11.8% |
| 11 or more | 498 | 0.1% | | 2001–2011 | 26.7% | 14.6% | 27.1% |

- **Unknown dates:** 30.9% of detached houses, 26.9% of row houses and 13.4% of apartment buildings had no period recorded; the shares above leave them out.
- **Since 2011:** of occupied dwellings in 2023, 26.1% date from before 1981, 37.5% from 1981 to 2000 and 36.4% from 2001 on, 12.4% of them from 2011 on (alb-1).
- **Main material, census of 2001** (buildings to 1995, alb-6): bricks and stones 89.8%, prefabricated concrete 3.5%, wood 1.0%, other 5.5%. "Bricks and stones" includes concrete frames with brick infill, so it is a structure, not a finish.
- **New building, last quarter of 2024** (alb-3): 215 residential buildings (59 of one dwelling, 93 of two, 45 of three or more, 18 residences for communities) and 102 others (33 industrial, 20 hotels, 16 trade, 5 offices, 28 other). In all of 2024, 1,336 new buildings with 2.5 million m².

## Classes

### `detached_house`

- **Share and size:** 94% of residential buildings with the semi-detached, holding 55% of dwellings (alb-1, alb-5). Almost half of occupied dwellings have 40 to 69 m² (alb-1).
- **Storeys:** overwhelmingly one. The engineers' report reads the 2011 count as half the population living in single-storey buildings (alb-6).
- **Types:** the renovation strategy's reference houses are a single-storey house of red brick, with stone as a subgroup, under a tiled roof or a plain concrete roof, and a two-storey villa of more than 100 m² a floor under tiles (alb-5).
- **Structure and roofs:** plain or confined masonry, or a concrete frame with light clay or concrete brick infill. The roof is a timber one with clay tiles, a flat concrete slab, or sometimes a sloping slab covered with tiles for looks (alb-6, alb-8).
- **Informal building:** after 1990, and most of all to 2000, many low buildings went up without permits, and floors were added on top or beside (alb-6). An official estimated 400,000 such buildings; the squatters' houses at Bathore are permanent, of good quality and often of several storeys (alb-13, alb-17).
- **Not found:** the split between tiled and flat roofs, render against bare brick, colours, windows. The cells are empty.

### `terrace_row`

- 15,692 buildings of three to five dwellings, 2.5% of buildings (alb-1, alb-5). They are the oldest type: a quarter date from before 1961 (alb-2).
- Nothing was read on their form. The old quarters of Berat and Gjirokastër are close-built houses, not rows in the census sense (alb-11, alb-14).

### `apartment`

- **Share:** 3.3% of buildings and 39.9% of dwellings; 39.4% of the flats are not occupied (alb-1).
- **To 1990:** masonry blocks to template designs of three to five storeys, drawn between 1963 and 1978, in solid red clay brick or white silicate brick, with storeys of 2.8 to 3.0 m, and large-panel blocks of up to five or six storeys from the 1960s on (alb-5, alb-6, alb-8). Three in five of the apartment buildings with a known date in 2011 were from before 1991.
- **Since about 1980, and mostly since 1999:** concrete frames with plastered hollow-brick infill, 5 to 15 storeys, balconies cantilevered 1 to 2 m, in the larger towns and along the coast (alb-7). In 2001 to 2011 buildings of 6 to 10 floors were built three times as often as in the decade before, and those of 11 or more four times (alb-2).
- **Roofs:** almost always flat slabs (alb-6, alb-8).
- **Colour:** from 2000 many blocks in Tirana were painted in bright colours (alb-12, alb-22); fronts in Korçë were painted too (alb-15). No colour values were read.

### `shop_commercial`, `office`, `industrial`

- Only permits were found (alb-3). The renovation strategy states that no data exist on commercial buildings by age, size or type, and that they are mostly of brick (alb-5).
- Kiosks and shops were built on public ground after 1990 (alb-10). Hotels are the commonest new non-residential building after industrial ones.

### `rural_farm`

- No source on barns or sheds. Rural buildings were 378,110 of 598,267 in 2011 (alb-2).
- Old rural houses are described by layout: a house with a porch and a ground floor for farm use on the plain, stone tower houses in the north and south (alb-10).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/ALB-sources.csv`](tables/ALB-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| alb-1 | S | INSTAT, census 2023, main results | Dwellings by building type, vacancy, period |
| alb-2 | S | INSTAT, census 2011, dwelling and living conditions | Buildings by type, floors and period |
| alb-3, alb-4 | S | INSTAT, building permits, Q4 2024 (release and page) | New buildings by kind and prefecture |
| alb-5 | L | Long-term building renovation strategy (consultation draft) | Building counts 2023, reference types |
| alb-6 | L | EEFIT field report on the 2019 earthquake | Floors and materials tables, roofs, block types |
| alb-7 | L | World Housing Encyclopedia report 208 | Concrete-frame blocks |
| alb-8 | L | Bilgin and others 2023, masonry typologies | Template blocks, bricks, storey height |
| alb-9 | L | Novikova, Csoknyai, Szalay 2018 | Building periods, background |
| alb-10 to alb-16 | L | Wikipedia: Architecture of Albania, Gjirokastër, Tirana, Squatting in Albania, Berat, Korçë, Sarandë | Regional and historic types, informal building |
| alb-17 | L | Pojani 2013 (abstract) | Houses at Bathore |
| alb-18 to alb-20 | Ph | Commons categories: Houses in Albania, Stone houses in Albania, Buildings in Tirana | Lists only |
| alb-21 | Ph | Shkozet residential area; Jan Pešula; CC0 1.0 | Page only |
| alb-22 | Ph | Apartment building in Tirana; Gertjan R.; CC BY-SA 3.0 | Page only |
| alb-23 | Ph | 9 katëshet, Tirana; JoraK; CC BY-SA 4.0 | Page only |
| alb-24 | Ph | Pogradec 2018 06; Pasztilla aka Attila Terbócs; CC BY-SA 4.0 | Page only |

- **Photographs:** the fetch tool returns a page's text, not the image, so no photograph was looked at. The four file pages are cited for what their descriptions say. Nothing was copied or saved.
- **Texts** are summarised in the compiler's words. PDFs were read as extracted text; table layout was rebuilt by hand and checked against the totals.

## Gaps

- **Roof form and covering of houses:** sources name tiled timber roofs and flat slabs but give no shares.
- **Finish and colour:** nothing on render against bare brick, on unfinished houses, or on any colour. All colour cells are empty.
- **Floors after 2011:** the 2023 main results give no table of buildings by floors. Houses built since 2011 are probably taller than the stock; this was not measured.
- **Unknown dates:** three in ten houses had no period in 2011.
- **Non-residential buildings:** no stock figures at all; only one quarter's permits.
- **Farm buildings and greenhouses:** nothing read.
- **Windows, balconies, eaves, footprints:** nothing beyond the balconies of frame blocks.
- **Köppen classes** are the compiler's.
- **Fetches that failed** (not cited): the Simaku 2017 typology paper (two addresses, 404); the UNECE country profile on housing at a university repository (403); the JRC data report on enlargement countries (service unavailable); a preprint on cast-in-place buildings (page returned no text); an earlier address of the permits release (404).
