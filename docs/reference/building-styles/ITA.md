# Italy (ITA): ordinary building styles

Italy's ordinary buildings are masonry or concrete-frame, rendered and painted in warm colours (cream, yellow ochre, off-white, peach, some pink and red), with shuttered portrait windows and low roofs of clay tile. The 2011 census counted 12,187,698 residential buildings holding 31,208,161 dwellings; 57.2% of the buildings are of load-bearing masonry. Just over half of them are single-family houses, and the multi-family ones hold only 4.4 dwellings on average, so the small block of flats (the palazzina) and the two- to four-dwelling house are far commoner than the tall condominium. Two thirds of dwellings date from 1946 to 1990. The South and the islands hold 41% of residential buildings; there flat terrace roofs, white render and unfinished self-built houses are common. Shares of forms, materials and colours below are the compiler's estimates: Italy's census records the structure, age and storeys of buildings, not what they look like, and the tables with storeys and building types could not be reached.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ITA-regions.csv`](tables/ITA-regions.csv), [`tables/ITA-classes.csv`](tables/ITA-classes.csv), [`tables/ITA-sources.csv`](tables/ITA-sources.csv). Source ids such as `ita-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `ita-country`: Italy | whole country | Rendered masonry and concrete-frame buildings in warm colours under low clay-tile roofs; small multi-family buildings and balconied blocks in the towns; flat roofs in the South; precast concrete sheds. | none | low |

This survey is at country level by its brief. The parts of the country that differ most, and would be regions in a fuller survey:

- **The Alps** (Aosta, Trentino-Alto Adige, the mountain parts of Piedmont, Lombardy, Veneto and Friuli): broad gables, steeper roofs, wide eaves, timber balconies and barns. Small in numbers: Aosta and Trentino-Alto Adige together hold 254,156 residential buildings, 2.1% of Italy's (ita-3). Alto Adige has about 13,300 Alpine farm holdings (ita-22).
- **The Po plain:** brick, courtyard farms (ita-11), gallery-access workers' housing in Milan and Turin (ita-19), and the densest belt of precast industrial sheds (ita-10).
- **The centre** (Tuscany, Umbria, Marche, Lazio, Abruzzo): stone and brick hill towns of narrow row houses (ita-7, ita-8, ita-9).
- **The South and the islands:** 5,009,024 residential buildings, 41% of the total (ita-3). Dense rural towns (ita-2), flat roofs, white render, and the highest rates of building without a permit: over 40 new illegal dwellings for every 100 authorised, against about 15 nationally in 2022 (ita-2).
- **Climate:** `Csa` on the coasts and in the south, `Cfa` in the Po plain, `Cfb` and `Dfb` in the mountains. These are the compiler's; no source opened gives Köppen classes.

## National statistics

Buildings in use by kind of use, census 2011 (ita-3):

| Use | Buildings | Share | Survey class |
|---|---:|---:|---|
| Residential | 12,187,698 | 88.9% | `detached_house`, `terrace_row`, `apartment`, most of `rural_farm` |
| Productive | 287,039 | 2.1% | `industrial` |
| Commercial | 246,082 | 1.8% | `shop_commercial` |
| Offices and services sector | 60,462 | 0.4% | `office` |
| Tourist | 61,426 | 0.4% | – |
| Services | 178,356 | 1.3% | – |
| Other | 688,182 | 5.0% | – |
| **All in use** | **13,709,245** | **100%** | |

Residential buildings by macro-area (ita-3): North-West 22.5%, North-East 19.6%, Centre 16.8%, South 25.2%, islands 15.9%.

Dwellings in residential buildings by period of construction, census 2011 (ita-1):

| to 1945 | 1946–1970 | 1971–1990 | 1991–2000 | 2001–2005 | 2006–2011 |
|---:|---:|---:|---:|---:|---:|
| 20.7% | 33.0% | 31.0% | 7.4% | 4.3% | 3.6% |

- **Single-family against multi-family** (ita-6, census-based): 6,541,746 single-family buildings and 5,645,952 multi-family buildings with 24,596,532 dwellings, 4.4 a building.
- **2021** (ita-2): 13,004,136 residential buildings, a little under 80% in town and village centres, 5.8% in hamlets and 14.2% (over 1.8 million) among scattered houses. About 35.3 million dwellings: nearly one in ten from before 1919, 8.4% from 1919–1945, over 70% from the 1950s to 2000 (half of those from 1961–1980) and 11.4% since 2000. About 27% of dwellings were not occupied by residents.
- **Condition** (ita-2): over 17% of residential buildings were in mediocre or bad repair in 2011.
- **What is missing:** residential buildings by number of storeys, by type (detached, in a row) and by structure and period together. Istat publishes them, but its site did not answer (see [Gaps](#gaps)). `stock_share` is therefore empty for the three residential classes.

## `ita-country`: Italy

- **`detached_house`**
  - One to three storeys, usually two, of rendered clay-block or stone masonry or a rendered concrete frame; a low gabled or hipped roof of clay tile. The curved coppo is named as the commonest tile in Italy, and such tiles suit gentle slopes (ita-20).
  - Many "houses" hold two to four dwellings, one a floor: multi-family buildings are 46% of residential buildings and average 4.4 dwellings (ita-6).
  - In the South, flat-roofed concrete-frame houses, often built in stages by the family and left unrendered for years (ita-23, ita-2).
  - Colours: the Commons categories of house photographs by colour put white (17 files) and yellow (16) ahead of red, green, pink and orange (ita-26). This is what was photographed, not a share.
  - Roller blinds are the ordinary window closure of dwellings (ita-15); no share was found, so the shutters cell is empty.
- **`terrace_row`**
  - The old-town row of central Italy: fronts of 3–4 m, depths of 6–9 m, two to five storeys (three typical; up to six on the downhill side), about 3 m a storey; roughly squared stone or brick in lime mortar; a two-pitch tiled timber roof falling to the street and the back; no openings in the party walls; the ground floor a store, now often a garage (ita-7, ita-8).
  - The modern suburban row house: narrow front, deep plan, a garden behind; with a shop window it is a casa bottega (ita-17). Its share is judgement.
  - Low white rows with terrace roofs in southern and island towns: judgement, weighted by the South's 41% of buildings (ita-3).
- **`apartment`**
  - The palazzina: a multi-family building of four or five storeys with at least one flat a floor (ita-16). By count it is the main type (ita-6).
  - Condominium blocks of the boom years: a third of all dwellings date from 1946–1970 and another third from 1971–1990 (ita-1). One Commons file title describes a post-war block near Rome with stacked projecting balconies in horizontal bands (ita-28).
  - Public housing: the INA-Casa programme of 1949–1963 built about 355,000 dwellings in over 5,000 municipalities, with local materials and small firms (ita-18).
  - Older types: gallery-access blocks of up to three storeys round a courtyard in Milan and Turin (ita-19); masonry blocks of three to five storeys in the hill villages of Abruzzo (ita-9).
  - Flat against tiled roofs, facing brick and clinker tile against render, colours and balconies are judgement.
- **`shop_commercial`**
  - 1.8% of buildings in use (ita-3); shops under flats are counted as residential. Shop fronts close with roller shutters (ita-15). Nothing else was found; the row is mostly empty.
- **`office`**
  - 0.4% of buildings in use (ita-3). No source on their look was found.
- **`industrial`**
  - 2.1% of buildings in use by the census (ita-3). A wider count puts almost 80,000 industrial buildings in Emilia-Romagna alone, about 12% of Italy's (ita-10).
  - Most are single-storey precast concrete frames: columns fixed in the ground, main girders resting on them, roof elements across. Case buildings have columns of 7 and 9.5 m, girder spans of 15 to 24 m and a plan of 60 by 24 m; some have an office floor at one end (ita-10).
  - Walls are precast concrete panels about 200 mm thick, increasingly replaced by light sandwich panels; roofs are vaulted or double-T precast elements, or sawtooth (ita-10, ita-24). Steel sheds exist beside them (ita-24).
- **`rural_farm`**
  - **North:** the courtyard farm (cascina a corte) of the Lombard and Piedmontese plain: ranges of dwellings, byres, haylofts and stores round one or more yards, always masonry, mostly of the 1700s and 1800s (ita-11). Alpine farms in Alto Adige (ita-22).
  - **Centre:** sharecroppers' farmhouses; the two examples one page gives were painted red (ita-14).
  - **South:** the walled courtyard farm (masseria) in stone or brick, with the owner's floors above stores and workers' rooms, mostly founded in the 16th to 18th centuries (ita-12); dry-stone conical trulli in central Puglia, about 1,500 in Alberobello alone (ita-13); lava-stone domed dammusi with white-limed roofs on Pantelleria (ita-21).
  - Modern farm sheds were not found in any source; their share is judgement.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/ITA-sources.csv`](tables/ITA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ita-1 | S | ANCE on Istat, the housing stock at the 2011 census | Buildings, dwellings, periods |
| ita-2 | S | Istat, note to the Chamber of Deputies, December 2025 | 2021 stock, masonry share, illegal building |
| ita-3 | S | Istat census 2011, buildings by use and region (Aosta yearbook table) | Stock shares, macro-areas |
| ita-4, ita-5 | S | Eurostat, Housing in Europe 2024 and 2025 | EU context only |
| ita-6 | L | EPISCOPE/TABULA country page, Politecnico di Torino | Single- and multi-family counts |
| ita-7, ita-8, ita-9 | L | World Housing Encyclopedia reports 28, 29, 206 | Old-town rows and blocks |
| ita-10 | L | Minghini and Tullini 2021 | Precast industrial sheds |
| ita-11 to ita-14, ita-21, ita-22 | L | Wikipedia (it): Cascina a corte, Masseria, Trullo, Casa colonica, Dammuso, Maso chiuso | Farm types |
| ita-15 to ita-20 | L | Wikipedia (it): Serranda, Palazzina, Casa a schiera, INA-Casa, Casa di ringhiera, Tegola | Shutters, building types, tile |
| ita-23, ita-24 | L | Wikipedia (it): Abusivismo edilizio, Capannone | Self-built houses, sheds |
| ita-25 to ita-28 | Ph | Commons categories: houses, houses by colour, rural houses, apartment buildings | Listings and counts only |

- **Photographs:** none was viewed. The fetch tool returns a page's text, so only category listings, file names and counts were read. No image or file is copied anywhere.
- **Texts** are summarised in the compiler's words. Wikipedia pages are CC BY-SA 4.0; several carry notices that they lack sources.

## Gaps

- **No statistics on the look of buildings.** Italy's census records structure, age, storeys and state of repair, not wall finish, roof form or roof covering. Every material and colour share is judgement.
- **Storeys and building types not reached.** Istat's site did not answer on four attempts at four different pages (the 2014 note on buildings and dwellings, two press releases, the yearbook chapter), so buildings by storeys, by period and structure together, and by number of dwellings come only from secondary sources.
- **The TABULA typology** (typical walls, roofs and sizes by period) was not read: the Politecnico di Torino copy of the report refused the request (403) and the brochure is an encrypted file.
- **Refused or failed:** Springer (503, two papers on the national exposure model), the University of Bologna repository (403), the University of Genoa repository (expired certificate), Idealista (403), the Greenwich repository (403), the ministry's rural-architecture site (no such host). A regional digest of Istat building data and an arXiv paper came as files whose text could not be read.
- **Eurostat** gives the EU split between houses and flats but no figure for Italy on the pages read; its Statistics Explained service was closed until 4 January.
- **Shops and offices:** counts only. **Farms:** types from encyclopaedia pages, no counts, nothing on modern sheds.
- **Row houses:** the two reports describe hill towns of central Italy; rows elsewhere, and the modern suburban row, are judgement.
- **Hex colours** are the compiler's and were checked against no photograph.
