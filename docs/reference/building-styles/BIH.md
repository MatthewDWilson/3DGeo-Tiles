# Bosnia and Herzegovina (BIH): ordinary building styles

Bosnia and Herzegovina is a country of family houses: by the national typology's estimate 94% of its 862,900 residential buildings are free-standing houses, 4% are row houses and 2% are blocks of flats, which hold a third of the dwellings. Three counts describe the look. In Republika Srpska, the one entity whose building tables could be read, 88% of buildings with dwellings are roofed with clay tile, 52% are ground floor only and 43% have one floor above it. In a national household survey, interviewers saw a finished facade on 65% of households' outer walls, bare brick on 19% and bare cement block on 11%. Six buildings in ten date from 1971 or later, and three in ten from 1992 to 2014, many of them never finished. Colours, roof forms, windows, and every class other than housing rest on a few descriptions or on nothing.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `bih-country`.

Data: [`tables/BIH-regions.csv`](tables/BIH-regions.csv), [`tables/BIH-classes.csv`](tables/BIH-classes.csv), [`tables/BIH-sources.csv`](tables/BIH-sources.csv). Source ids such as `bih-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Herzegovina:** a Mediterranean climate (Mostar is Cfa) and karst (bih-11, bih-18). Stone building is expected there, but no source read describes the Herzegovinian house; the page on Počitelj names a walled town in a karst hollow and says nothing of its houses (bih-17).
- **Sarajevo:** the Ottoman quarter, the Austro-Hungarian centre, and the tallest housing estates, with 19-storey towers at Alipašino Polje (bih-10, bih-13).
- **The Sava plain in the north:** continental, flat and farmed (bih-18). Nothing was found on its buildings.
- **The Dinaric mountains:** villages of stone houses under wooden roofs, such as Lukomir at 1,495 m (bih-16).
- **The Krajina in the north-west:** tall old houses over a cellar with a steep high roof (bih-8).
- **The two entities:** the building tables read are for Republika Srpska, about 35% of the population (bih-3, bih-20). The Federation, with Sarajevo, Tuzla, Zenica and Mostar, is likely to have more and taller blocks.

## National statistics

Residential buildings and dwellings, the TABULA estimate (bih-1; a survey scaled to the stock, 2014 base, so an estimate and not a count):

| Type | Buildings | Share | Dwellings | Share |
|---|---:|---:|---:|---:|
| Free-standing single-family house | 809,500 | 93.9% | 1,028,100 | 63.5% |
| Terraced house | 32,100 | 3.7% | 48,300 | 3.0% |
| Multi-family house | 15,800 | 1.9% | 270,500 | 16.7% |
| Apartment block | 5,500 | 0.5% | 272,400 | 16.8% |

| Period | Buildings of up to 3 dwellings | Buildings of 4 or more dwellings |
|---|---:|---:|
| Before 1971 | 134,800 (16%) | 10,400 (49%) |
| 1971 to 1980 | 203,300 (24%) | 4,400 (21%) |
| 1981 to 1991 | 242,000 (29%) | 2,100 (10%) |
| 1992 to 2014 | 261,500 (31%) | 4,400 (21%) |

- **Insulation and windows:** 28% of buildings have wall insulation, 7 cm on average; windows are of wood in 46% of buildings and of PVC in 26% (bih-1).
- **By floor area:** single-family housing has 73.7% of the gross residential floor area, and 90% of that was built from 1971 to 2014 (bih-6).

Buildings with dwellings in Republika Srpska, census of 2013 (bih-3; 425,554 buildings):

| Roof covering | Share | | Storeys | Share | | Built | Share |
|---|---:|---|---|---:|---|---|---:|
| Clay tile | 88.5% | | Ground floor only | 52.4% | | To 1945 | 3.8% |
| Sheet metal | 3.7% | | Ground plus one | 42.5% | | 1946 to 1960 | 7.3% |
| Concrete (flat roof or concrete tile) | 3.3% | | Ground plus two | 4.0% | | 1961 to 1970 | 14.8% |
| Fibre cement | 2.3% | | Ground plus three | 0.4% | | 1971 to 1980 | 22.0% |
| Bitumen sheet or shingle | 1.2% | | Ground plus four | 0.6% | | 1981 to 1990 | 20.0% |
| Stone, wood or straw | 0.3% | | Ground plus five to nine | 0.1% | | 1991 to 2000 | 10.0% |
| Other | 0.7% | | Ground plus ten or more | 52 buildings | | 2001 or later | 22.2% |

- **Structure:** 94.3% of hard material (concrete or steel frame, or walls of brick, stone or concrete block), 5.7% of weak material (adobe, rammed earth, timber frame and the like) (bih-3).
- **Storeys:** the census does not count a lived-in roof space, a basement or a mezzanine as a storey (bih-3).
- **Dwellings (584,261):** 61.9% in buildings of one dwelling, 16.6% in buildings of two, 21.0% in buildings of three or more, row houses included; 65.8% are on the ground floor and 1.4% above the fourth floor (bih-3).

Households in the national survey of 2011-2012, as the interviewer saw them (bih-4, bih-5; 5,778 households, case counts without weights, flats included):

| Outer wall | Share | | Roof | Share |
|---|---:|---|---|---:|
| Finished facade (render) | 65.0% | | Ceramic tiles | 84.6% |
| Bare bricks | 19.2% | | Cement | 7.7% |
| Bare cement blocks | 11.2% | | Metal | 3.9% |
| Stone with mortar | 1.3% | | Fibre cement | 2.8% |
| Cement | 1.2% | | Shingles, wood, other | 1.0% |
| Wood, adobe, other | 2.1% | | | |

## `bih-country`: the classes

- **`detached_house`**
  - **Walls:** solid brick until about 1970, then hollow clay block with concrete ring beams, plastered on both sides; the later typical houses have a layer of insulation (bih-2).
  - **Finish:** a third of households' walls were bare brick or block in 2011-2012 (bih-4). The typology says a great number of family houses were never completed, and that the houses of 1992-2014 are largely unfinished (bih-2). The draft pack gave bare houses a fifth of the class.
  - **Roofs:** nine in ten are of clay tile (bih-3, bih-5). The typical house of five of the typology's six periods has a timber gable roof with clay tiles, quite shallow on the oldest; one has a low hip roof (bih-2).
  - **Height:** in Republika Srpska half of the buildings are ground floor only (bih-3). The typology's typical houses are a ground floor, a ground floor with a lived-in attic, or a ground floor and one upper floor (bih-2). The draft pack had two full storeys as the commonest.
  - **Not known:** colours, windows, balconies, eaves, sizes.
- **`terrace_row`**
  - Rare: about 32,100 (bih-1). The typical row house of each period has a gable roof, a rectangular plan, one to three storeys and the walls of the houses of its time (bih-2).
- **`apartment`**
  - **Periods:** half of the buildings are older than 1971, but a third of the flats are from the 1970s (bih-1).
  - **Types (bih-2):** early blocks of plastered brick or hollow block with a hip roof; from the 1960s flat roofs; in the 1970s and 1980s reinforced-concrete walls and prefabricated panels; towers of square plan with 12 to 16 floors and a flat roof; recent infill blocks with insulated render and a part-pitched roof in sheet metal.
  - **Height:** in Republika Srpska almost all blocks have four or five storeys; 539 buildings are taller (bih-3). Sarajevo's estates are taller (bih-13).
  - **Brick blocks of the 1920s to 1960s** are about 6% of Sarajevo's stock; some gained a floor or two after 1996 (bih-7).
  - **Estates named:** Alipašino Polje (1970s), Dobrinja (1983 to the early 1990s), prefabricated blocks on Mostar's west bank, the estates built at Banja Luka after the 1969 earthquake (bih-11, bih-12, bih-13, bih-14).
- **`shop_commercial`**, **`industrial`**
  - Nothing found beyond names: Sarajevo's bazaar (bih-15), Banja Luka's main street (bih-12).
- **`office`**
  - Towers in Sarajevo only: the Unis towers (1986), Bosmal (120 m), the Avaz Twist Tower (2008, 142 m, glass) (bih-9, bih-10).
- **`rural_farm`**
  - Old houses: stone footings, clay and unburnt brick with timber ties below, a timber frame above, a wooden roof (bih-9); the tall Krajina house with a steep roof (bih-8); stone and wooden roof tiles at Lukomir (bih-16).
  - Weak-material buildings are 5.7% and natural roofs 0.3% in Republika Srpska (bih-3). Barns and sheds were not described anywhere.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/BIH-sources.csv`](tables/BIH-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| bih-1 | L | TABULA/EPISCOPE, country page | Estimated stock by type and period |
| bih-2 | L | Typology of Residential Buildings in Bosnia and Herzegovina, 2016 | Typical buildings by period |
| bih-3 | S | Republika Srpska census 2013, dwellings and buildings | Roof covering, storeys, period, structure |
| bih-4, bih-5 | S | Household survey (MICS) 2011-2012, wall and roof variables | Wall finish and roof covering as seen |
| bih-6 | L | STEPGRAD 2024, Derventa | Shares by floor area |
| bih-7 | L | Buildings 9(2), 2019 | Brick blocks in Sarajevo |
| bih-8 | L | Paper on the chardaklia house (abstract) | The tall Krajina house |
| bih-9 to bih-20 | L | Wikipedia: architecture, Sarajevo, Mostar, Banja Luka, Alipašino Polje, Dobrinja, Baščaršija, Lukomir, Počitelj, geography, country, census | Periods, estates, towers, climate |
| bih-21, bih-22 | Ph | Wikimedia Commons: one category, one photograph page | Reference; pages read, images not viewed |

## Gaps

- **The national census tables on dwellings and buildings were not read.** The statistics agency's site could not be reached, the final-results book was over the fetch size limit, and the census book that was fetched does not cover dwellings. The building counts are for Republika Srpska only.
- **The household survey figures are case counts without weights** and include flats; they show the order of size, not a national share.
- **The typology book's tables lost digits when the PDF was read,** so its counts are taken from the TABULA page and a paper that quotes it (bih-1, bih-6).
- **Roof forms are not counted anywhere;** the shares in the table are judgement from the typology's typical buildings.
- **No colour, window, balcony or eaves figure** was found, and no photograph could be viewed: pages were read as text.
- **Herzegovina's stone houses and stone roofs,** which the draft pack includes, are not described in any source read.
- **Non-residential buildings:** no count and no description. Farm buildings: old houses only.
- **Sources that failed:** a journal paper on the vulnerability of Sarajevo's residential buildings (503); the statistics agency's metadata page and construction release (host unreachable); the census final results (too large); a paper on traditional Bosnian houses on a repository (403).
- **Köppen classes** are given for Sarajevo and Mostar only.
