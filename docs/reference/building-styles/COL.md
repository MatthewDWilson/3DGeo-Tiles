# Colombia (COL): ordinary building styles

Colombia builds in fired clay. Houses and blocks are brick or hollow clay block between concrete columns, left bare or rendered and painted, and they grow floor by floor: a self-built house in Bogotá is as likely to have two or three storeys as one. The 2018 census found 61.5% of dwellings to be houses and 32.75% apartments, with 60% apartments in Bogotá. Roofs are zinc sheet, asbestos-cement sheet or a concrete slab waiting for the next floor; clay tile covers about one dwelling in twelve. Away from the Andes the picture changes: plank houses in the Pacific, Amazon and eastern lowlands, and limewashed bahareque in the coffee region. Dwelling type and wall and roof material rest on statistics, though the material tables are unweighted survey counts; bare brick against render, every colour and all non-residential classes are not documented.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/COL-regions.csv`](tables/COL-regions.csv), [`tables/COL-classes.csv`](tables/COL-classes.csv), [`tables/COL-sources.csv`](tables/COL-sources.csv). Source ids such as `col-3` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `col-country`, the whole country. 77.1% of people live in municipal seats (col-1). The parts that differ most from the national row:

- **Bogotá and the eastern highlands.** Reddish brick left bare, from the savanna's clay: on houses, on low-cost housing formal and informal, and on the buildings of the architects who made it their material (col-15, col-16). 60% of Bogotá's dwellings are apartments (col-7).
- **The Caribbean coast.** Asbestos-cement sheet on 48% of roofs and almost no clay tile; bahareque on 12% of walls; palm thatch on 6% of roofs (col-3). Republican-period buildings are more colourful here than in the highlands (col-12). Cartagena and Barranquilla hold 11 of the 28 buildings over 150 m (col-18).
- **The coffee region** (Caldas, Quindío, Risaralda, north of Valle del Cauca; col-14). Bahareque, a cane or timber lattice filled with earth and limewashed, kept for its behaviour in earthquakes, under clay tile and later zinc or fibre cement (col-13, col-17).
- **The Pacific coast, the Amazon and the eastern plains.** Rough timber is 18% of walls on the Pacific side, 43% in the Amazon and 18% in the plains; zinc is 42%, 82% and 66% of roofs (col-3). Houses stand on timber posts over water on the Pacific coast (col-3).

A later split into highlands, Caribbean, coffee region and wet lowlands is the obvious next step.

## National statistics

Dwelling type, census of 2018 (col-1, col-7):

| Type | Share |
|---|---:|
| House | 61.53% |
| Apartment | 32.75% |
| Room | 4.38% |
| Indigenous dwelling | 1.1% |
| Other | 0.21% |

- Houses fell 7.15 points and apartments rose 7.94 between 2005 and 2018 (col-7). Houses exceed 84% in Arauca, Chocó, Guaviare, Sucre and Caquetá; apartments are 60% in Bogotá and 46% in Medellín (col-7).
- **What is built now.** Of the floor area started in 23 urban areas in 2025, apartments are 65.5%, houses 10.7%, shops 5.2%, warehouses 4.2%, offices 1.5% (col-6).
- **An apartment is not always a block.** In self-built districts each floor of a house is one or two apartments (col-10), and the census counts them so.

Wall and roof material by natural region, quality-of-life survey 2022, 87,878 households, unweighted sample counts (col-3):

| Region | Block, brick, stone | Rammed earth, adobe | Bahareque | Rough timber | Roof: slab | Clay tile | Asbestos cement | Zinc or metal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Andean | 85.7% | 3.0% | 5.0% | 4.5% | 27.9% | 10.5% | 26.0% | 34.3% |
| Caribbean | 77.2% | 0.3% | 11.9% | 8.4% | 8.8% | 0.3% | 48.4% | 35.8% |
| Pacific | 68.9% | 5.3% | 5.7% | 18.3% | 25.4% | 12.5% | 19.6% | 41.8% |
| Eastern plains | 74.1% | 0.8% | 0.5% | 17.7% | 9.2% | 0.4% | 17.1% | 65.7% |
| Amazon | 51.1% | 0.1% | 1.9% | 42.8% | 4.9% | 0.3% | 8.1% | 82.4% |

- The first wall class also holds planed timber. The sample over-represents thinly peopled regions, so its national total is not used; the national cells in the table weight the regions by the compiler's rough population shares.
- **Other counts.** A 2019 survey file, unweighted: block, brick or stone 84.8%, bahareque 6.2%, rough timber 5.8%, rammed earth or adobe 1.7% (col-4). Rural dwellings in a 2016 survey file, unweighted, 1,860 cases: brick or block 56%, rough timber 24.2%, bahareque 9.6%, adobe or rammed earth 6.5% (col-5).
- **Census.** 949,251 of 14.06 million households (6.7%) live behind walls of rough timber, cane, matting or waste; the largest counts are in Antioquia, Córdoba, Bolívar, Nariño and Chocó, and the share is about half of households in Chocó and four in five in Vaupés (col-2).

## Classes

### Houses, detached and in rows

The census does not separate detached houses from street-front rows, so the two rows of the table share their roof figures and have no stock share.

- **The owner-built Andean house.** Brick or block bearing walls, two storeys growing to three or four, about 6 by 15 m, storeys of 2.5 m; openings take 25 to 40% of the wall; the roof is clay tile on timber or a concrete slab. About 60% of housing in Antioquia, Caldas, Risaralda, Quindío, Tolima and Valle (col-8).
- **Self-built districts of Bogotá.** One storey 22%, two 50%, three 24%. Each floor has two bedrooms, a living room, kitchen and bath. 31.6% of houses hold a shop, 70% have no garage, and 71% of owners say the house is not finished (col-10).
- **Walls.** Block brick on low-cost housing, solid brick on fronts (col-15); bare and unpainted in Bogotá (col-16). Elsewhere how much is rendered is not known.
- **Old houses.** One-storey patio houses of the colonial towns (col-11); bahareque and rammed earth, limewashed (col-13).

### Apartment blocks

- **The five-storey masonry block.** About 17 by 17 m with four flats a floor, or half that with two; storeys of 2.6 m; openings about 30% of the wall; brick or concrete block bearing walls; a slab, or sheet on timber, as the roof. About half of four- to six-storey housing (col-9).
- **Towers.** Apartments dominate new building (col-6). Nothing was found on the height, structure or facing of residential towers.

### Shops, offices, industry

- No source describes them; the rows are empty apart from shares of new floor area (col-6) and the tallest buildings: 28 of 150 m or more, 20 of them since 2010 (col-18).

### Farm buildings

- Rural walls are brick or block in a little over half of dwellings, rough timber in a quarter, bahareque and earth in a sixth (col-5). Rural masonry buildings have one or two storeys (col-9).
- The bahareque farmhouse of Caldas stands at 1,200 to 2,100 m and is the work of local carpenters, with guadua bamboo in its walls (col-17). Nothing was found on sheds.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/COL-sources.csv`](tables/COL-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| col-1 | S | DANE, 2018 census results release | Dwelling types |
| col-2 | S | DANE, housing deficit bulletin | Poor wall materials by department |
| col-3 | S | Rodríguez-Zambrano and others, 2022 survey tables | Type, walls, roofs by region |
| col-4 | S | DANE microdata, 2019 survey, wall variable | Wall material, unweighted |
| col-5 | S | DANE microdata, 2016 survey, rural wall variable | Rural wall material, unweighted |
| col-6 | S | DANE, building census, fourth quarter 2025 | New floor area by use |
| col-7 | L | Ciencuadras, census by city | Houses and apartments by place |
| col-8 | L | World Housing Encyclopedia 10 | Owner-built brick house |
| col-9 | L | World Housing Encyclopedia 12 | Five-storey masonry block |
| col-10 | L | Camargo Sierra, self-built districts of Bogotá | Storeys, shops, subdivision |
| col-11 | L | Wikipedia (en), Architecture of Colombia | Patio houses, periods |
| col-12 | L | Wikipedia (es), Arquitectura de Colombia | Periods, coast against highlands |
| col-13 | L | Wikipedia (es), Bahareque | Bahareque and its roofs |
| col-14 | L | Wikipedia (es), Paisaje cultural cafetero | Extent of the coffee region |
| col-15 | L | Bloomberg Línea, brick in Bogotá | Brick kinds and history |
| col-16 | L | Pulzo, brick in Bogotá | Unpainted red brick |
| col-17 | L | Banco de la República, review of a book on bahareque | Farm building in Caldas |
| col-18 | L | Wikipedia (es), tallest buildings | Tall buildings by city |
| col-19 | Ph | Commons category, Houses in Colombia | Types photographed |
| col-20 | Ph | Commons category, Brick houses in Colombia | Brick houses, mostly Bogotá |
| col-21 | Ph | Houses in Jardín, Antioquia; XalD; CC BY-SA 4.0 | Coffee-region town houses |

- **Photographs:** none was viewed. The tool used returns a page's text, so only category lists, descriptions, authors and licences were read. Nothing is copied.
- **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept.

## Gaps

- **No official national table of wall or roof material was reached.** The census records walls and floors; its tables were not found, only the deficit count. Roofs come from one secondary paper's unweighted tables.
- **The national roof and wall cells** use the compiler's rough population weights for the regions. They are estimates, not statistics.
- **Bare brick against render** is not in any statistic, although it is the main thing the eye sees. The 0.40 and 0.39 in the table are judgement.
- **No colour evidence.** Every colour cell is empty.
- **Detached against attached houses:** no source separates them; no stock share for either.
- **Towers and cast-concrete housing,** the fastest-growing part of the stock, are undescribed. Searches found only titles of theses on industrialised systems; none was opened.
- **Eras:** no table of dwellings by construction year was found.
- **Shops, offices, industrial and farm sheds:** nothing beyond shares of new floor area.
- **Roof forms, pitches, eaves, windows, balconies:** no source.
- **Köppen classes** are the compiler's.
- **Requests that failed** (not cited): the Antioquia exposure-model paper (503 at the publisher, an empty page at the university repository); a conference paper on exposure in Bogotá, Medellín and Cali (TLS failure); an insurer's data sheet on bahareque (403); a paper on apartment building systems (connection dropped); a Spanish Wikipedia page on social housing (404, the title was a guess). The 2024 quality-of-life bulletin was opened but has no housing-material table.
