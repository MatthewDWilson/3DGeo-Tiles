# Finland (FIN): ordinary building styles

Finland's building stock is young and of two kinds. Three quarters of all registered buildings are detached houses, nearly all timber-framed and one or one and a half storeys high: the steep-roofed veteran's house of 1940–1956, low board-clad or brick-faced houses of the 1960s to 1980s, and newer painted timber houses. Roofs are sheet metal, felt or concrete tile, mostly dark. The other kind is the block of flats, which holds 47% of dwellings: rendered blocks up to the 1950s, then precast concrete panel blocks from the 1960s on, painted, with exposed aggregate or faced in brick tile, under flat roofs and with balconies. A third of the buildings registered as blocks have only two storeys. Row houses arrived late; nine in ten are from 1970 or after.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/FIN-regions.csv`](tables/FIN-regions.csv), [`tables/FIN-classes.csv`](tables/FIN-classes.csv), [`tables/FIN-sources.csv`](tables/FIN-sources.csv). Source ids such as `fin-2` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `fin-country`: Finland | whole country | This pass is at country level only. Type houses and precast blocks were built to the same patterns across the country (fin-13, fin-23); precast elements were of even quality everywhere (fin-11). | none | medium |

Parts of the country that differ most, and would be the first regions in a later split:

- **The Helsinki region:** most of the flats and of new building; 11,300 of the 13,100 dwellings completed there in 2020 were in blocks (fin-5). Most buildings over 60 m are in Helsinki, Espoo and Tampere (fin-24).
- **Ostrobothnia:** the long log farmhouse of one or two storeys, built from the 1700s to the early 1900s (fin-18).
- **Eastern Finland:** an older farm tradition of log cowhouses with large roofs and open sheds (fin-21); the west built separate log buildings round a yard (fin-23).
- **The surviving wooden towns** (Porvoo, Rauma and others), mostly nineteenth-century (fin-23).
- Lapland and Åland were not researched; nothing in the sources opened sets them apart.

## National statistics

Buildings, dwellings and floor area at the end of 2020 (fin-1, fin-2). The register leaves out free-time residences, farm buildings, saunas and outbuildings.

| Building type | Buildings | Share | Dwellings | Gross floor area, million m² | Survey class |
|---|---:|---:|---:|---:|---|
| One- and two-dwelling houses | 1,169,903 | 76.1% | 1,178,861 | 169.5 | `detached_house` |
| Terraced houses | 84,022 | 5.5% | 419,694 | 36.4 | `terrace_row` |
| Blocks of flats, 1–2 storeys | 20,603 | 1.3% | 164,707 | – | – (below three storeys) |
| Blocks of flats, 3–9 storeys | 44,434 | 2.9% | 1,279,779 | – | `apartment` |
| Blocks of flats, 10 storeys or more | 283 | 0.02% | 22,383 | – | `apartment` |
| Commercial buildings | 32,030 | 2.1% | – | 30.6 | `shop_commercial` |
| Office buildings | 10,557 | 0.7% | – | 20.0 | `office` |
| Industrial buildings and warehouses | 69,596 | 4.5% | – | 74.8 | `industrial` |
| **All buildings** | **1,536,650** | **100%** | **3,124,286** | **505** | |

- **Storeys:** 66% of all buildings have one storey and 95% one or two; about 30,800 have four or more and 118 more than twelve (fin-1).
- **Frame material:** timber in 84.7% of residential buildings and 55.6% of other buildings; stone (brick and concrete) in 13.2% and 37.9% (fin-3). This is the load-bearing frame, not the facade.
- **Facades of the whole stock:** timber cladding 34%, brick facing 26%, concrete 13%, from a trade association's market study (fin-10).
- **Age:** about 86,000 buildings (6%) are from before 1921 (fin-1). In 2007, 63% of dwellings in blocks, 91% of terraced dwellings and slightly over half of detached dwellings were from 1970 or later (fin-6).
- **Eras in the tables are derived:** from dwellings by type in 1990, 2007 and 2020 (fin-5, fin-6). The tables of buildings by year of construction could not be read.

## Building classes

### Detached houses (`detached_house`)

- **Veteran's house (rintamamiestalo), 1940–1956:** one and a half storeys on a near-square plan round one chimney, steep gable roof, board frame or log, often with a cellar; about 200,000 were built and the type stayed the usual new house for twenty years (fin-13). Roofs were concrete tile, sheet metal or felt (fin-26).
- **1960s and 1970s:** low single-storey houses with gentle gable roofs, later also flat roofs; brick houses, brick facing on timber frames, board and render; fibre-cement board on facades and roofs, pale grey or yellowish (fin-20, fin-25, fin-26).
- **1980s:** plain catalogue-built boxes, often with a carport; white or pale rough brick, sometimes yellow or red, with dark brown timber parts; gentle roofs in black or dark brown; small windows (fin-28).
- **1990s and later:** timber cladding again, hip and shed roofs mixed with gables; new masonry houses with very gentle roofs (fin-25, fin-26).
- **Roofs:** sheet metal, seamed or tile-profiled, is named as the most used covering (fin-27).
- **Size:** 113 m² per dwelling on average in 2020, up from 66 m² in 1970 (fin-5).
- **Judgement:** the brick share (0.22), roof forms and all colours.

### Row houses (`terrace_row`)

- **Form:** three or more dwellings side by side, each with its own door and yard, usually one or two storeys (fin-15); five dwellings to a row on average and 71 m² a dwelling (fin-2, fin-5).
- **Eras:** 30,000 dwellings in 1970 and 420,000 in 2020 (fin-5); the class shares the materials of houses of the 1970s and 1980s (fin-25, fin-28). Shares are judgement.

### Apartment blocks (`apartment`)

- **Up to the 1950s:** rendered brick blocks; the first prefabricated blocks of the 1950s had four or five storeys and brick or sandwich-panel facades (fin-12, fin-23).
- **1960s to 1990s:** estates of precast blocks, most built in the 1960s and 1970s, about 400,000 dwellings in all (fin-16, fin-17). Some 45 million m² of concrete facade and a million balconies were built (fin-11).
- **Finish of precast facades:** by sample counts from condition surveys of blocks built 1960–1996: brushed and painted 37%, exposed aggregate 26%, brick tile 13%, painted form face 11%, ceramic tile 6%, unpainted 5%, white concrete 2% (fin-11). A building usually shows at least two finishes.
- **Since 2000:** brick, concrete and render together are about 80% of new block facades (fin-10).
- **Storeys:** about 26,500 blocks have more than three storeys, so three is the commonest count among blocks of three or more (fin-2, fin-5). Early estates were held to three or four storeys; later ones reached seven to nine (fin-16, fin-23).
- **Two-storey blocks:** 20,603 buildings, a third of all registered blocks, with 11% of block dwellings (fin-2). They fall below this class's three storeys and have no row; the pack needs a look for them.

### Shops, offices and industrial buildings (`shop_commercial`, `office`, `industrial`)

- **Size:** commercial buildings average 955 m², offices about 1,900 m², industrial buildings about 1,490 m² and warehouses about 690 m² of gross floor area (fin-1).
- **Facades of new commercial and office buildings in the 2000s:** metal 30–55%, concrete about 20% (fin-10).
- **Tall buildings:** 381 buildings of ten storeys or more in 2020, 283 of them blocks of flats (fin-1, fin-2); five over 100 m (fin-24).
- **Look of the stock:** nothing else was found; form, material and colour cells are empty.

### Farm buildings (`rural_farm`)

- **Cowhouses:** timber at first; stone from the 1860s to the 1910s; later brick-lined with board cladding and a hay loft reached by a ramp; today large loose-housing sheds (fin-21).
- **Barns:** log or vertical-board field and yard barns on corner stones, gable roofed, now under sheet metal; over a million in the 1960s, many now gone or going (fin-22).
- **Farmhouses:** log, long in Ostrobothnia (fin-18). Red ochre boiled paint is the traditional finish of timber buildings (fin-19, fin-23).
- **No count:** farm buildings are not in the building statistics (fin-1).

## Sources

34 sources: 9 statistics, 20 literature, 5 photograph pages. The full list with links and licences is in `tables/FIN-sources.csv`.

- **Statistics:** Statistics Finland's building-stock and dwelling-stock reviews and tables (fin-1 to fin-8) and an article on renovation by decade (fin-9).
- **Literature:** two articles in the concrete industry's journal, on facade markets and on precast facades (fin-10, fin-11); Docomomo (fin-12); Wikipedia (fin-13 to fin-24); decade guides for house owners (fin-25 to fin-27); two news articles on houses by decade (fin-28, fin-29).
- **Photographs:** Wikimedia Commons categories and two file pages (fin-30 to fin-34). Only the page text could be read, so they support no colour or share.

## Gaps

- **Statistics Finland's database tables** (buildings by use and year of construction, dwellings by type and year) could not be read: the database refused the requests. Eras are therefore derived from three reviews.
- **The building register records facade material**, but no published table of it was found; the stock-wide facade shares come from a trade study (fin-10).
- **Refused or unreadable:** Tampere University's repository (the BeKo dissertation and a study of low type houses of the 1960s and 1970s), a data paper on materials of Finnish residential buildings by decade, the European Commission's copy of Finland's renovation strategy, and two reports in files that could not be read.
- **No statistics on roof form, roof material or colour.** Every such share is judgement.
- **Shops, offices and industrial buildings:** only counts, sizes and new-building facade shares.
- **Farm buildings:** no count at all.
- **Photographs** could not be viewed; colours are read from descriptions only.
- **Lapland, Åland and the Swedish-speaking coast** were not researched.
