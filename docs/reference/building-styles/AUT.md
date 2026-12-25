# Austria (AUT): ordinary building styles

Austria's ordinary buildings are rendered masonry under tiled pitched roofs. Almost two thirds of all buildings are houses with one dwelling, and most of those were built between 1945 and 2000 of hollow clay block under white or pale render. The building census of 31 October 2021 counted 2,374,777 buildings: 64% houses with one dwelling, 12% with two, 12% residential buildings with three or more dwellings, and 12% other buildings. More than half of all dwellings are in the 12% of larger buildings. The register records type, size, period and owner, but no wall or roof material, so every material share and every colour below is the compiler's estimate from literature, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/AUT-regions.csv`](tables/AUT-regions.csv), [`tables/AUT-classes.csv`](tables/AUT-classes.csv), [`tables/AUT-sources.csv`](tables/AUT-sources.csv). Source ids such as `aut-2` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `aut-country`, the whole country. Austria is not uniform, and three parts differ most from the national picture:

- **The Alpine west** (Vorarlberg, Tyrol, Salzburg, Carinthia, upper Styria). Shallow roofs with wide eaves, timber balconies, boarded or shingled upper floors over a masonry ground floor (aut-15, aut-16, aut-17). Hotels and inns are over 30% of non-residential buildings in Tyrol and 29% in Salzburg, against 16% nationally (aut-2).
- **Vienna.** Almost 29% of its dwellings date from before 1919 (aut-6). It has the tenements (aut-13), over 2,300 municipal blocks (aut-12), nearly all the panel estates (aut-18) and 67 of the country's 77 buildings over 70 m (aut-20). Offices are 28% of its non-residential buildings (aut-2).
- **The Pannonian east** (Burgenland, Weinviertel). Closed rows of single-storey houses standing gable-on or eaves-on to the village street, clay-tiled (aut-14).

The rest (Upper and Lower Austria, Styria) is close to the national row. A later split into these four is the obvious next step.

## National statistics

Buildings by kind, building census of 31 October 2021 (aut-2):

| Kind | Buildings | Share | Survey class |
|---|---:|---:|---|
| Residential, one dwelling | 1,531,514 | 64% | `detached_house`, `terrace_row` |
| Residential, two dwellings | 292,752 | 12% | `detached_house`, `terrace_row` |
| Residential, three or more dwellings | 273,730 | 12% | `apartment` |
| Other buildings | 276,781 | 12% | see below |

Other buildings by kind (aut-2): industry and storage 32.3%, offices 17.1%, hotels and similar 16.0%, wholesale and retail 15.8%, culture, leisure, education and health 13.5%, transport 3.3%. Farm outbuildings are not counted.

Residential buildings by period, register counts of 2014 (aut-4; buildings of unknown period left out):

| Period | One or two dwellings | Three or more dwellings |
|---|---:|---:|
| before 1919 | 11.8% | 21.3% |
| 1919–1944 | 6.8% | 9.8% |
| 1945–1960 | 10.9% | 11.7% |
| 1961–1980 | 29.0% | 25.1% |
| 1981–1990 | 15.5% | 10.2% |
| 1991–2000 | 11.8% | 9.8% |
| 2001–2013 | 14.1% | 12.1% |

- **What the eras say:** two thirds of houses date from 1945 to 2000. Larger buildings are older: three in ten are from before 1945.
- The 1991–2000 class is slightly under-counted because of a gap in the register (aut-5).

## Classes

### Detached houses

- **Form.** Two storeys, or one storey and a lived-in attic, under a gable roof; outline about 11 by 9 m to 12 by 11 m (aut-5). Hip roofs and, since the 1990s, mono-pitch and flat roofs on recent houses. Among timber-built houses permitted in Lower Austria the gable roof fell from 64% (2007) to 42% (2013), while hip roofs rose to 22% and flat or mono-pitch roofs to 29% (aut-10).
- **Walls.** Rendered solid brick 29 to 60 cm thick before 1919; plain rendered brick 25 to 38 cm from 1919 to 1960; rendered hollow clay block or lightweight concrete block since, with timber frame from the 1980s (aut-5). In Lower Austria 43% of new single-family houses were timber-built in 2013, but only about a quarter of those show timber; the rest are rendered (aut-10).
- **Roofs.** Clay tile on old houses (aut-5). Of pitched-roof coverings sold in 2012, clay tiles were under 30%; concrete tiles, fibre cement and metal made up the rest, with fibre cement gaining (aut-7). Fibre-cement sheet is an Austrian invention of 1900 (aut-19).
- **Colours, windows.** White, cream and pale yellow render; red-brown, brown and dark grey roofs. These are judgement: no photograph was read.

### Terraced houses and pairs

- The register does not separate terraced houses (aut-4, aut-5), so there is no share. The typology has model row houses for each period, 7 by 11 m to 12 by 8 m, rendered (aut-5).
- Workers' settlements of rows began in the late nineteenth century (aut-5). The eastern street villages are rows of a different kind: low, one room deep, with a gateway (aut-14).

### Apartment blocks

- **Before 1919 (21%).** The Vienna tenement: street and court wings, tall storeys, ornamented rendered fronts on solid brick, steep roofs (aut-5, aut-13).
- **1919–1960 (22%).** Municipal and cooperative blocks around courts, plain rendered brick; 382 Vienna blocks of 1919 to 1934 survive, and about 96,000 municipal flats were built from 1945 to 1970 (aut-12, aut-5).
- **1961–1990 (35%).** Mostly masonry, rendered, with continuous balcony slabs; sandwich and precast walls begin (aut-5). Panel building was concentrated in Vienna, where it reached about 74% of housebuilding in the early 1970s and ended in 1983 (aut-18).
- **Since 1990 (22%).** Insulated render, large windows, flat or pitched roofs (aut-5).
- Model buildings are 16 by 12 m (small) to 14 by 42 m (large) in outline (aut-5).

### Shops, offices and industry

- Only the counts are known (aut-2): about 44,000 retail and wholesale buildings, 47,000 office buildings, 89,000 industrial and storage buildings and 44,000 hotels and inns. Their look is judgement.
- Towers: 77 buildings of 70 m or more, about as many residential as office, most opened between 1998 and 2023 (aut-20).

### Farm buildings

- **Vierkanter** (between Linz, Wels, Steyr and Amstetten): two-storey ranges around a yard under one ridge height, walls at least half a metre thick, rendered or of bare brick with whitewashed surrounds (aut-11).
- **Streckhof** (Weinviertel, Burgenland): a narrow range at right angles to the street, originally of unfired clay, clay-tiled since the nineteenth century (aut-14).
- **Einhof and Paarhof** (the Alps): house and barn under one roof, or two parallel two-storey buildings; masonry below and timber above; shingle roofs, shallow in the west and steeper in the east (aut-15, aut-16, aut-17).
- No count of farm buildings was found.

## Sources

21 sources: 3 statistics, 17 literature, 1 photograph category. The full list with URLs and licences is in [`tables/AUT-sources.csv`](tables/AUT-sources.csv).

| Id | Source | Used for |
|---|---|---|
| aut-1 to aut-3 | Statistik Austria: building stock page, 2021 census presentation, census method | Buildings by kind and state |
| aut-4, aut-5 | EPISCOPE/TABULA country page and typology brochure (Austrian Energy Agency, 2014) | Periods, constructions, sizes |
| aut-6 | ORF report of the 2021 census | Dwellings by period, Vienna |
| aut-7 to aut-9 | Baulinks reports of Branchenradar roofing studies | Roof coverings sold |
| aut-10 | Timber share in Lower Austria 2013 (final report) | New houses: timber, roof forms, fronts |
| aut-11 to aut-20 | Wikipedia (de) articles | Farm types, tenements, municipal housing, panels, towers |
| aut-21 | Wikimedia Commons category | Reference only |

## Gaps

- **No wall or roof material statistics.** The register does not record them. Roof-form and material shares are judgement.
- **No regional split.** The state tables of the register were charts or downloads that could not be read; the Alpine share of the stock is not quantified.
- **Terraced houses** are not separated in the register.
- **No photographs were read.** One Commons category index was opened; the other category names tried did not exist. All colours are judgement.
- **Not opened or not readable:** Eurostat's housing pages (site closed from 23 December to 4 January); the national timber-share studies (one address not found, one file without readable text); the farm-structure statistics page (not found).
- **Storeys** are not published in the tables read.
