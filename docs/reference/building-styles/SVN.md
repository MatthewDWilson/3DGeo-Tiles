# Slovenia (SVN): ordinary building styles

Slovenia is a country of one-family houses. Of its 864,323 dwellings in 2021, 54.1% were in one-dwelling buildings, 60.2% with two-dwelling buildings added, and 36.6% in buildings of three or more dwellings (svn-1). Single-unit houses are 95% of the 518,598 residential buildings (svn-5). The typical house is a white rendered, self-built house of the 1960s to 1980s: square or rectangular, one or two storeys on a raised ground floor, under a gable roof of 25 to 30 degrees (svn-8, svn-10). Nearly a third of houses are in the register's oldest age class (svn-5). Towns have brick blocks of four to six storeys from 1920 to 1965 and later slab blocks and towers (svn-11, svn-13).

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SVN-regions.csv`](tables/SVN-regions.csv), [`tables/SVN-classes.csv`](tables/SVN-classes.csv), [`tables/SVN-sources.csv`](tables/SVN-sources.csv). Source ids such as `svn-5` refer to the last file and to the [sources](#sources) list.

## Region

This survey is at country level: one region, `svn-country`, the whole country. A typology study found no regional marks in houses built since 1900: the same types stand everywhere (svn-8). The older stock does differ, and three parts differ most:

- **The Littoral and the Karst** (Obalno-kraška and Goriška). Stone houses with enclosed courtyards, arched stone entrances and carved stone surrounds (svn-16); in the north-west, rubble-stone houses of two or three storeys with tile roofs and few openings (svn-12). No hayracks (svn-14). The Obalno-kraška region has the lowest share of occupied dwellings in one-dwelling houses, 41.8% (svn-1).
- **The Pannonian north-east** (Pomurska, the east of Podravska). The Pomurska region has the highest share of occupied dwellings in one-dwelling houses, 74.9%, and the lowest in multi-dwelling buildings, 14.8% (svn-1). No hayracks in Prekmurje and eastern Styria (svn-14).
- **Ljubljana and the Osrednjeslovenska region.** 51.4% of dwellings are in buildings of three or more dwellings and 40.1% in one-dwelling houses (svn-1).

The Posavska region has the most dwellings in one-dwelling houses of all, 75.2% (svn-1). The Alpine north-west could not be described from the sources opened beyond its hayracks.

## National statistics

Dwellings, 1 January 2021 (svn-1, svn-2, svn-4):

| Measure | Value |
|---|---|
| Dwellings | 864,323, of them 80.8% occupied; 84 m² on average |
| In one-dwelling buildings | 54.1% (62.6% of residents live in occupied ones) |
| In one- or two-dwelling buildings | 60.2% |
| In buildings of three or more dwellings | 36.6% |
| Built 2011–2021 | 36,400 dwellings: 25,100 in houses (131 m² each), 11,300 in multi-dwelling buildings (63 m²) |

Dwellings by period of construction, 2018 (svn-3). The 13.5% not listed in the source's table are taken here as older than 1919.

| Period | Share | Period | Share |
|---|---:|---|---:|
| before 1919 (inferred) | 13.5% | 1971–1980 | 20.5% |
| 1919–1945 | 6.7% | 1981–1990 | 16.4% |
| 1946–1960 | 9.4% | 1991–2000 | 7.4% |
| 1961–1970 | 14.3% | 2001–2020 | 11.9% |

Residential buildings by age class, registry of buildings 2009 (svn-5). The page numbers the classes from oldest to newest and does not print their year limits.

| Age class | Single-unit houses | Share | Multi-unit buildings | Share | Dwellings per multi-unit building |
|---|---:|---:|---:|---:|---:|
| 1 (oldest) | 153,579 | 31.1% | 11,623 | 45.9% | 9.0 |
| 2 | 102,546 | 20.8% | 6,027 | 23.8% | 12.4 |
| 3 | 90,189 | 18.3% | 3,165 | 12.5% | 21.1 |
| 4 | 122,862 | 24.9% | 3,074 | 12.1% | 18.6 |
| 5 | 23,961 | 4.9% | 1,408 | 5.6% | 15.4 |
| 6 (newest) | 146 | 0.03% | 18 | 0.1% | 64.5 |

No statistic on wall or roof material was found.

## Classes

### `detached_house`

- **Before about 1960.** The adapted farmhouse of about 1900: rectangular, ground floor or one upper floor, a steep gable roof in clay tile, plaster and timber ornament on the street side. The town house of the 1920s and 1930s: square plan, steep gable or hip roof over two floors, upright windows set symmetrically (svn-8).
- **The new town house, from the 1960s** (svn-8). The house that spread to every village, called the cube or the type house.
  - Square plan at first, rectangular later; one or two storeys; the ground floor is often raised over a basement.
  - A gable roof of 25 to 30 degrees, often in pale corrugated sheet.
  - A balcony, a porch, often a terrace; large square windows; four different fronts.
  - It stands in the middle of a square plot of 400 to 1,000 m² (svn-13).
- **Construction.** Houses of hollow clay block with concrete ties, built since the 1970s, are put at about 40% of the housing stock: one or two storeys, 10–14 m by 8–12 m, 2.75 m a storey, a pitched timber roof in concrete or clay tile or in metal, asbestos-cement or plastic sheet. Openings are about 25% of the sunny wall and 10% of the shaded one (svn-10).
- **Roofing.** Asbestos-cement was made until 1996, peaked in the mid-1980s, and is reported to cover about a quarter of buildings still; the report names no source (svn-17).
- **Late 1980s and 1990s.** Houses return to the form and roof pitch of the farmhouse (svn-8).
- **Since the late 1990s.** The modern house: a plan of several rectangles, asymmetric fronts, a flat, shed or curved roof, brick and concrete with timber, glass and metal (svn-8). One photograph page of such a house was read, not the image (svn-20).
- **Colours** are judgement throughout.

### `terrace_row`

- The row house appears as a variant of the new town house (svn-8). The planning handbook defines the pair and the row of at least three houses (svn-9).
- No count exists. The row is judgement.

### `apartment`

- **Brick blocks, 1920 to 1965:** four to six storeys, 25–90 m long and 10–13 m deep in two to five stair sections, solid brick walls 38 cm thick, 2.85 m a storey, openings about 30% of the long walls, a timber pitched roof or a concrete flat one (svn-11).
- **Estates:** free-standing blocks and towers (svn-13). One Ljubljana estate has four-storey and twelve-storey blocks (svn-13).
- **Types in the planning handbook:** slab block of three to six floors, small tower of five to eight, tower of more than eight, the small "vila blok" (svn-9).
- **By count,** the oldest age class is 46% of multi-unit buildings with nine dwellings each; the largest buildings are in the third class, 21 dwellings each (svn-5).
- Wall finish, roof material and colours were not found.

### `shop_commercial`

No source was found. The row is empty.

### `office`

Only market figures for Ljubljana: about 46,000 m² completed in early 2026, vacancy about 3% (svn-18).

### `industrial`

No source was found. The row is empty.

### `rural_farm`

- **Structure:** 67,576 holdings of 7.0 ha on average, 60% under 5 ha; 44,976 keep livestock, 9.1 livestock units each; 1,210 have over 50 (svn-6). The planning handbook defines the farm as a dwelling with one or more outbuildings, joined or set around a yard (svn-9).
- **Hayracks:** free-standing timber drying racks, single or double (the roofed double one is the toplar), in seven variants; about 80% of all hayracks are in Slovenia (svn-14, svn-15). Over 650 stand in the Mirna valley alone (svn-14).
- **Karst farms:** enclosed courtyard, arched entrance, stone surrounds (svn-16).

## Sources

21 sources, 7 of them statistics; see [`tables/SVN-sources.csv`](tables/SVN-sources.csv).

- **Statistics:** the ministry's housing report with SURS data (svn-1); the environment agency's indicators (svn-2, svn-3, svn-6); a report of the SURS release (svn-4); the residential typology's register counts (svn-5); Eurostat (svn-7).
- **Literature:** the typology of one-family houses (svn-8); the planning handbook of building types (svn-9); three World Housing Encyclopedia reports (svn-10, svn-11, svn-12); housing construction past and present (svn-13); hayracks (svn-14, svn-15); the Karst house (svn-16); asbestos-cement roofing (svn-17); the office market (svn-18).
- **Photographs, reference only:** two Wikimedia Commons category indexes and one file page (svn-19, svn-20, svn-21). No image was viewed.

## Gaps

- No statistic on wall material, roof material, roof form or storeys was opened.
- The year limits of the register's age classes are not on the page read.
- The Alpine and Pannonian old houses, row houses, shops, offices, factories and recent blocks have no descriptive source.
- All colours are judgement.
- Refused or unreachable: a property agency's office figures (403), the national digital library's article server (timeout), a geographical overview chapter (timeout), a vernacular-architecture site (account suspended). The long-term renovation strategy sits on a European Commission host that had refused another request, so it was not tried. A book on block estates in Maribor was too large to fetch.
