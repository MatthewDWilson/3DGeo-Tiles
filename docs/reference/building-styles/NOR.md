# Norway (NOR): ordinary building styles

Norway builds its houses of timber. Almost every detached house, two-family house, row house and farm building has a timber frame (older ones are log) under board cladding, painted white, red, ochre or grey, stained brown in the 1970s and often dark grey or black today, with a pitched roof of concrete tile, sheet metal, felt shingle or slate. Masonry and concrete belong to the cities: rendered brick tenements from 1870 to 1930, four-storey rendered blocks of the 1950s, concrete blocks of the 1960s and 1970s, and a large recent stock of flat-roofed blocks. Detached houses are three quarters of residential buildings and hold 47% of dwellings; blocks are 3% of residential buildings and hold 26% of dwellings, and four in ten block dwellings are from 2001 or later.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/NOR-regions.csv`](tables/NOR-regions.csv), [`tables/NOR-classes.csv`](tables/NOR-classes.csv), [`tables/NOR-sources.csv`](tables/NOR-sources.csv). Source ids such as `nor-3` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `nor-country`: Norway | whole country | This pass is at country level only. Timber houses under pitched roofs are the rule everywhere outside city centres (nor-7, nor-13). | none | medium |

Parts of the country that differ most, and would be the first regions in a later split:

- **Oslo and the inner Oslofjord:** the only city with an old ban on timber building; rendered brick tenements of three to five storeys (nor-7, nor-12, nor-23), the first satellite towns of blocks (nor-8), and most of the tall buildings (nor-28).
- **The south and west coasts (Agder, Rogaland, Vestland):** wooden towns where white paint is the rule (nor-24); two-family houses in Stavanger (nor-7); painted timber and light rendered masonry in Bergen (nor-25); the largest new detached houses, 215 m² on average in 2020 (nor-5).
- **North Norway:** about 12,000 homes in Finnmark were destroyed in 1944–45 and replaced by small standard reconstruction houses (nor-8, nor-23); new detached houses are the smallest, 183 m² in 2020 (nor-5).
- **The inland valleys and Trøndelag:** farms laid out round a yard, with log buildings and storehouses on posts (nor-21, nor-23).

## National statistics

Dwellings and residential buildings (nor-1, nor-2), January 2026:

| Building type | Dwellings | Share | Buildings | Share of residential buildings | Survey class |
|---|---:|---:|---:|---:|---|
| Detached house | 1,306,558 | 47.3% | 1,193,952 | 74.2% | `detached_house` |
| Two-dwelling house | 244,516 | 8.9% | 179,323 | 11.1% | `detached_house` |
| Row, linked and other small houses | 332,898 | 12.1% | 185,673 | 11.5% | `terrace_row` |
| Block of flats | 725,715 | 26.3% | 45,532 | 2.8% | `apartment` |
| Residences for communities | 76,517 | 2.8% | 5,625 | 0.3% | – |
| Other building types | 76,300 | 2.8% | – | – | – |
| **All** | **2,762,504** | **100%** | **1,610,105** | **100%** | |

Dwellings by period of construction, 2026, unknown years left out (nor-3):

| Period | Detached | Two-dwelling | Row and small houses | Block of flats |
|---|---:|---:|---:|---:|
| before 1946 | 18.0% | 18.4% | 8.9% | 16.2% |
| 1946–1960 | 13.3% | 21.0% | 10.5% | 9.5% |
| 1961–1980 | 29.4% | 16.1% | 25.6% | 21.6% |
| 1981–2000 | 23.7% | 18.3% | 24.4% | 12.1% |
| 2001 and later | 15.6% | 26.2% | 30.6% | 40.6% |

- **Other buildings (nor-2):** 489,649 fishery and agriculture buildings, 119,412 industrial and warehouse buildings, 38,732 office and business buildings (not split), and 1,992,345 holiday buildings and house garages. `stock_share` uses the 2,366,016 buildings left when the last group is taken out.
- **Floors (nor-4):** 46% of dwellings are in buildings registered with one or two floors, 25% with three, 9% with four, 17% with five to nine and 2.4% with ten or more. Small houses hold 68% of dwellings, so the register appears to count basement and attic floors; the figures do not give storeys above ground.
- **What no statistic covers:** wall material, roof form, roof material and colour. No published table on them was found.

## Building classes

### Detached houses (`detached_house`)

- **Form:** one and a half or two storeys on a basement, gable roof. Older houses have a steep roof and rooms in the attic, sometimes with a raised knee wall (nor-31). Swiss style houses of 1840–1910 and later have wide eaves, projecting gables and verandas, and the style spread over the whole country (nor-13).
- **Eras:** 18% of dwellings are from before 1946, 42% from 1946–1980 and 40% later (nor-3). State loans capped dwellings at 100 m² from 1950 (nor-9). In 1990, 85–90% of new detached houses were catalogue houses (nor-5), built of prefabricated timber parts (nor-10).
- **Size:** new detached houses averaged 165 m² of floor space in 1994 and 204 m² in 2020 (nor-5).
- **Walls:** timber frame and board cladding (nor-7, nor-14, nor-15); the archetype study describes wooden houses with basements (nor-27). The 0.90 share for timber is judgement; no count exists.
- **Colours:** white, long the costly colour and still the rule in the southern coastal towns; ochre and red on older and plainer houses; dark grey and black on recent houses (nor-24); a brown house is among the photographs listed (nor-33). Brown stain as the colour of the 1970s is from a search summary only, not from a page opened. Shares are judgement.
- **Roofs:** concrete or clay tile, metal sheet, felt shingle, slate, and asbestos-cement sheet on houses from before about 1975 (nor-16, nor-26). Slate has largely given way to tile and felt (nor-17). Turf survives on cabins (nor-18).

### Row houses and small multi-dwelling houses (`terrace_row`)

- **Form:** rows of three or more houses, straight or stepped, and linked houses joined by carports; a house is about 7 m wide (nor-11). The statistics class also holds houses with three or more dwellings (nor-3).
- **Eras:** a young class: 55% of dwellings are from after 1980 and 31% from 2001 or later (nor-3). Garden suburbs of the 1920s in Oslo are the old examples (nor-11); the 1970s brought dense low housing of rows and prefabricated small houses (nor-8).
- **Walls and roofs:** timber cladding, vertical boards on the example illustrated (nor-15). Shares, roofs and colours are judgement.

### Apartment blocks (`apartment`)

- **Tenements, 1870–1930:** three to four storeys in the 1870s, four to five in the 1890s, round courtyards (nor-12); plastered brick (nor-23), in Oslo above all (nor-7). In Bergen rendered or brick-faced, in muted light tones (nor-25).
- **1950s:** mostly four-storey blocks with pitched roofs and through flats (nor-8).
- **1960s and 1970s:** industrialised blocks of more storeys, then a turn to dense low housing; the State Housing Bank refused a loan for a twelve-storey block in 1973 (nor-8, nor-9). Concrete floor decks are typical of blocks (nor-27).
- **Since 2001:** 41% of all block dwellings (nor-3). No source on their look was found; the flat roofs and the mix of render, brick, boards and panels in the table are judgement.
- **Storeys:** the register's floor counts include basements (see above), so `3-9 (4)` is judgement guided by the literature.

### Shops, offices and industrial buildings (`shop_commercial`, `office`, `industrial`)

- **Counts only:** 38,732 office and business buildings and 119,412 industrial and warehouse buildings (nor-2).
- **Tall buildings:** five over 100 m and 27 over 60 m in the list read, among them churches, factories and hotels; no residential building over 60 m is listed (nor-28). Yet 65,943 dwellings are in buildings of ten floors or more (nor-4).
- **Look:** nothing was found. Form, material and colour cells are empty.

### Farm buildings (`rural_farm`)

- **Barns:** from the late 1800s the unit barn put threshing floor, hay loft and livestock under one roof: a tall timber-framed building over masonry livestock rooms, with a bridge to the upper floor (nor-19, nor-20). Many are painted red (nor-20, nor-24). Newer buildings are low, with feed stores beside the livestock and tower silos (nor-19).
- **Storehouses:** the stabbur, log or stave built, on posts 1 to 1.5 m high, with one room or two storeys (nor-21).
- **Farmyards:** dwelling, barn, stable and storehouses stand as separate buildings round a yard (nor-23).

## Sources

36 sources: 6 statistics, 22 literature, 8 photograph pages. The full list with links and licences is in `tables/NOR-sources.csv`.

- **Statistics:** Statistics Norway's dwelling and building-stock pages and two StatBank tables (nor-1 to nor-4), an analysis of detached houses (nor-5) and the historical statistics (nor-6).
- **Literature:** Store norske leksikon articles on the housing stock, social housing, the State Housing Bank, house types, cladding, roofing and barns (nor-7 to nor-19); Wikipedia (nor-20 to nor-23, nor-28); colour and roofing guides (nor-24 to nor-26); an archetype study, abstract only (nor-27).
- **Photographs:** Wikimedia Commons categories and five file pages (nor-29 to nor-36). Only the page text could be read, not the images, so they support no colour or share.

## Gaps

- **No statistics on wall material, roof form, roof material or colour.** Every such share is judgement.
- **Could not be opened:** the national typology brochure and report of NTNU and SINTEF (EPISCOPE; page not found), SINTEF's page on Nordic building typologies (refused), the archetype paper's repository copy (refused), and a housing-cooperative history (unreadable file). The typology's stock numbers by type and cohort would sharpen the eras.
- **Storeys above ground** cannot be read from the register's floor counts.
- **Shops, offices and industrial buildings:** no source on their look.
- **New blocks (2001 and later)** are 41% of block dwellings and nothing was found on their facades.
- **Photographs** could not be viewed; colours are read from descriptions only.
- **Regions:** this page does not split the country; the four parts listed above would need their own rows.
