# Sweden (SWE): ordinary building styles

Sweden's houses are timber-clad: wood is 63% of the facade area of its one- and two-dwelling houses, brick 21% and render 8%, and 84% of them have plain gable roofs, covered in concrete tile (45% of roof area), clay tile (23%) or sheet metal (22%). Apartment buildings are brick (39% of facade area) or rendered (37%), three storeys in most cases, and three in four have gable roofs: flat roofs are rare, even on the estates of the 1960s. These figures come from Boverket's national sample survey of the stock built up to 2005 (BETSI), and Statistics Sweden gives the dwellings by type and period. Colours are not in any statistic: the red of the timber house and barn, the yellow and white of villas and the earth colours of rendered blocks are described in the literature, and their shares below are estimates.

**Status:** desk research by a software agent, 25 December 2026, at country level only. Not checked by a person. See the [method](README.md).

Data: [`tables/SWE-regions.csv`](tables/SWE-regions.csv), [`tables/SWE-classes.csv`](tables/SWE-classes.csv), [`tables/SWE-sources.csv`](tables/SWE-sources.csv). Source ids such as `swe-3` refer to the last file and to the [sources](#sources) table.

## Region

One region, `swe-country`, the whole country. Climate `Cfb;Dfb;Dfc` is the compiler's reading of swe-17: oceanic or humid continental on the southern coast, humid continental in the centre, subarctic in the north. No 3DGeo-Tiles site is built in Sweden, so nothing is measured.

Parts of the country that differ most, and would be the first candidates for a split:

- **Scania and the south-west:** the Scanian long house, timber-framed and limewashed under a steep roof, of a kind also found in Blekinge, Halland and Denmark (swe-14). The national figures hide this.
- **Inner Stockholm and Gothenburg:** street blocks of three to six storeys (swe-9); Gothenburg's governor's houses, a masonry ground floor under two timber floors, about 3,290 built to 1947 and 1,380 standing in 2001 (swe-12).
- **Norrland and poorer districts:** barns left unpainted and grey (swe-15). **Cities against the rest:** apartment buildings are commonest in the larger cities and their neighbours, houses in small and sparsely settled municipalities (swe-4, in words only). No regional table was read.

## National statistics

Dwellings at the end of 2025 by period (swe-2). Houses (småhus) are detached, paired, row and chain houses; apartment buildings hold three dwellings or more.

| Period | Dwellings in houses | Share | Dwellings in apartment buildings | Share |
|---|---:|---:|---:|---:|
| before 1931 | 416,541 | 19% | 216,457 | 8% |
| 1931–1960 | 440,417 | 21% | 805,100 | 29% |
| 1961–1980 | 714,889 | 33% | 884,878 | 32% |
| 1981–2000 | 314,969 | 15% | 325,331 | 12% |
| after 2000 | 248,953 | 12% | 536,482 | 19% |
| **All** (with period unknown) | **2,144,363** | | **2,777,269** | |

- **Dwellings:** 41% are in houses and 52% in apartment buildings (2024, swe-3); a house has 122 m² and a flat 67 m² on average. 51% of people live in houses (swe-4). **Buildings (2005, swe-1, swe-5):** 1,888,000 houses and 165,000 apartment buildings. Of the houses 82% are detached, 9% row, 6% chain and 3% paired. Of the apartment buildings 41% are lamella blocks, 25% houses of a few flats, 8% point blocks, 8% slab blocks and 7% gallery-access blocks.

Envelope of the stock built to 2005, from the national sample survey (swe-1). Shares of area; ± as published, brackets where the survey calls the figure uncertain.

| Facade | Houses, million m² | Share | Apartment buildings, million m² | Share |
|---|---:|---:|---:|---:|
| Wood | 163 ± 26 | 63% | 14 ± 5 | 13% |
| Brick | 53 ± 11 | 21% | 43 ± 11 | 39% |
| Render | (21 ± 15) | 8% | 41 ± 11 | 37% |
| Sheet metal | (6 ± 6) | 2% | 5 ± 2 | 5% |
| Boards | (5 ± 5) | 2% | 4 ± 3 | 4% |
| Other | (9 ± 7) | 4% | 4 ± 2 | 4% |

| Roof covering | Houses, million m² | Share | Apartment buildings, million m² | Share |
|---|---:|---:|---:|---:|
| Concrete tile | 128 ± 19 | 45% | 30 ± 10 | 35% |
| Clay tile | 67 ± 21 | 23% | 14 ± 6 | 16% |
| Steel sheet | 35 ± 15 | 12% | 24 ± 11 | 28% |
| Aluminium and other sheet | 28 | 10% | 3 ± 2 | 3% |
| Roofing felt | 18 ± 9 | 6% | 13 ± 4 | 15% |
| Other | 11 ± 6 | 4% | 2 ± 1 | 2% |

| Roof form (share of buildings) | Houses | Apartment buildings |
|---|---:|---:|
| Gable | 83.8% | 73.8% |
| Mansard | 7.0% | 4.3% |
| Mono-pitch | 4.6% | 3.5% |
| Hipped | 2.8% | 10.4% |
| Horizontal; falling inwards | 1.3%; (0.2%) | 1.5%; 6.1% |

- **Pitch:** 84% of the roof area of all buildings is steeper than 15°, 14% is 4–14° and 2% is 0–3° (swe-1). **Limits:** a sample survey with wide margins; concrete fronts have no group and sit in "other"; nothing after 2005.

## Classes

### `detached_house`

- Timber-clad in two cases out of three, with a gable roof in concrete or clay tile (swe-1). 19% are older than 1931 and a third date from 1961–1980 (swe-2).
- Small standard houses from catalogues, partly prefabricated, were built with state loans from 1904 to the 1960s (swe-11). Red paint output peaked in the 1930s at over 2,000 tonnes a year against about 500 in 2012 (swe-10).
- Sand-lime facing brick in yellow, brown, pink and grey tints marks the houses of the late 1960s and 1970s (swe-16). Typology examples: 125 or 160 m², with 22 m² of window to 100 m² of wall (swe-6).
- **In the table:** materials, roof forms and eras are statistics. Colours are judgement.

### `terrace_row`

- Row houses are 9% and chain houses 6% of houses. Few before 1960 (5% of houses not detached), many in 1961–1995 (27% to 46%) (swe-1).
- Row and chain houses were held to be the best family housing of the 1950s; some had flat sheet-metal roofs; the 500 chain houses of Ella gård are prefabricated timber (swe-13). The survey does not split materials by kind of house. Those cells are judgement; colours are empty.

### `apartment`

- **Before 1930:** street blocks of three to six storeys (swe-9).
- **1930s–1950s:** lamella blocks of up to four storeys, first flat-roofed and rendered, then mostly with saddle roofs and brick fronts; point blocks of four or five storeys, later eight to ten (swe-9). Housing of 1945–1960: rough sprayed render in oxblood, green, yellow and ochre, or bare facing brick, tiled saddle roofs, balconies and bay windows (swe-13).
- **1965–1974:** about a million dwellings, a third each in high blocks, low blocks and houses; a quarter of the buildings have six storeys or more; render most common, facing brick common, precast concrete fronts only late (swe-7, swe-8). Typology example: 1,420 m², 180 m² of window to 560 m² of wall, 470 m² of roof (swe-6).
- **In the table:** materials, roof forms and eras are statistics. Colours, balconies and the commonest storey count are judgement.

### `shop_commercial`, `office`, `industrial`

- Nothing was found. The national survey sampled offices, care and public buildings, but the tables read give only their floor and attic areas. The rows are empty.

### `rural_farm`

- Barns that hold both animals and fodder; painted red generally from about 1900, doors tarred, grey and unpainted in poorer and northern parts (swe-15).
- The Scanian long house: 4.8–6 m deep, two to five times as long, timber-framed with clay, brick or stone infill, limewashed, roof of 45–55°, once thatched, now also fibre cement, felt, sheet metal or tile (swe-14). No statistics: roof cells are empty; wall shares are judgement.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/SWE-sources.csv`](tables/SWE-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| swe-1 | S | Boverket, technical status of the Swedish building stock (BETSI), 2010 | Facade and roof materials, roof forms, building types |
| swe-2, swe-3 | S | Statistics Sweden, dwelling stock 2025 and 2024 | Dwellings by type and period, sizes |
| swe-4 | S | Statistics Sweden, housing in Sweden | People and households by house type |
| swe-5 | S | TABULA/EPISCOPE country page Sweden | Buildings by period |
| swe-6 | L | TABULA typology brochure, Mälardalen University | Example buildings, window areas |
| swe-7, swe-8 | L | Wikipedia (sv, en): Million Programme | Housing of 1965–1974 |
| swe-9 | L | Wikipedia (sv): Flerbostadshus | Kinds of apartment building |
| swe-10 to swe-16 | L | Wikipedia (sv): Falu rödfärg, Egnahemsrörelsen, Landshövdingehus, Folkhemsarkitektur, Skånelänga, Ladugård, Mexisten | Types, materials, colours |
| swe-17 | L | Wikipedia, Climate of Sweden | Climate |
| swe-18 | Ph | Commons category, Falu red houses in Sweden | Reference only |

- No photograph could be viewed: only the Commons category page was read. Nothing is copied from any source. swe-1 and swe-6 are PDFs read with a simple text extractor; table rows were checked against the report's own totals where it states them.

## Gaps

- **Colours:** no statistic. The shares of red, yellow, white and grey houses are judgement.
- **After 2005:** the envelope figures stop there; 12% of dwellings in houses and 19% of those in apartment buildings are newer.
- **Non-residential buildings and modern farm sheds:** nothing found; three rows are empty. **Regions:** no regional table of materials or types was read; the national survey has too small a sample for one.
- **Row houses:** materials are not split from other houses. **Storeys:** no table of apartment buildings by storeys was found.
- **Fetches that failed:** municipal and museum guides to houses of the 1960s and 1970s and to modernist facades and roofs (Lomma and Värmlands museum, 404; Kulturen, 403); Strängnäs's guide to newer villas and the county board's report on Värmland farm buildings (fetched, no extractable text); a Boverket page on facade materials (404). The table in Statistics Sweden's 2024 release is an image, so the 2025 release was used.
