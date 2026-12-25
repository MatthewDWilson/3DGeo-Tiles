# Bolivia (BOL): ordinary building styles

Bolivia's ordinary building is a low house of brick or adobe under a roof of corrugated metal sheet (calamina). The census of 2012 found brick, cement block or concrete to be the main wall of 52.2% of occupied dwellings and adobe of 37.4%; metal sheet covered 53.1% of roofs, tile 27.9%, straw or palm 10.9% and concrete slab 6.2%. Houses and huts were 81.6% of dwellings and flats only 5.1%, four in ten of them in the city of La Paz. The country is changing fast: it had 2.27 million dwellings in 2001 and 4.48 million in 2024, and brick has been replacing adobe throughout. The three belts of the country build differently. The high plateau is sheet metal over brick and adobe, the valleys add tile, and the eastern lowlands are rendered brick under tile.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/BOL-regions.csv`](tables/BOL-regions.csv), [`tables/BOL-classes.csv`](tables/BOL-classes.csv), [`tables/BOL-sources.csv`](tables/BOL-sources.csv). Source ids such as `bol-3` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `bol-country`, the whole country. Bolivia is far from uniform. The parts that differ most from the national row, with the 2012 census figures for the three metropolitan regions (bol-3):

| Part | Brick, block or concrete walls | Adobe walls | Sheet roofs | Tile roofs | Slab roofs |
|---|---:|---:|---:|---:|---:|
| Bolivia | 52.2% | 37.4% | 53.1% | 27.9% | 6.2% |
| La Paz region (with El Alto) | 60.1% | 38.8% | 82.8% | 5.5% | 9.1% |
| Cochabamba region | 77.1% | 21.0% | 56.9% | 30.6% | 9.8% |
| Santa Cruz region | 93.0% | 1.9% | 17.6% | 71.4% | 6.9% |

- **The high plateau with La Paz and El Alto.** Cold (Köppen Cwc in El Alto, Cwb in La Paz; bol-11, bol-12). Sheet metal on four roofs in five. El Alto was 89.4% adobe in 1992, 77.1% in 2001 and 45.5% in 2012, with sheet on 92.1% of roofs (bol-4). Sources describe hillside La Paz and El Alto as bare brick (bol-8, bol-12, bol-13).
- **The valleys** (Cochabamba, Sucre, Tarija). Temperate. Tile on about a third of Cochabamba's roofs. Sucre's colonial houses are painted white (bol-18).
- **The eastern lowlands** (Santa Cruz, Beni, Pando). Tropical (Aw in Santa Cruz, bol-15). Brick on nine walls in ten and tile on seven roofs in ten in the Santa Cruz region. The old house has galleries on posts and patios (bol-16); in the mission towns the houses had open galleries and reed roofs (bol-19).
- **Town against country.** Urban dwellings were 71.5% brick and 24% adobe; rural ones 16.1% brick and 63% adobe (bol-3).

A later split into high plateau, valleys and lowlands is the obvious next step.

## National statistics

Dwellings counted at each census (bol-1, bol-2):

| Census | Dwellings | Urban share of dwellings |
|---|---:|---:|
| 1992 | 1,701,142 | – |
| 2001 | 2,270,731 | 58.5% |
| 2012 | 3,159,350 | 63.9% |
| 2024 | 4,480,201 | 64.7% |

**Derived eras.** On these counts 38% of today's dwellings existed in 1992, 13% were added in 1992–2001, 20% in 2001–2012 and 29% in 2012–2024. This is the compiler's arithmetic; it ignores demolition, so the oldest band is an upper bound.

Occupied private dwellings by type (bol-3):

| Type | 2001 | 2012 |
|---|---:|---:|
| House, hut or pahuichi | 1,612,584 (81.5%) | 2,287,878 (81.6%) |
| Flat | 77,669 (3.9%) | 142,041 (5.1%) |
| Loose rooms | 276,465 (14.0%) | 339,382 (12.1%) |
| Improvised, or not built as a dwelling | 10,947 (0.6%) | 34,681 (1.2%) |

Other figures:

- **Where the flats are (2012).** La Paz municipality 58,204, Cochabamba 19,551, Santa Cruz de la Sierra 19,040, El Alto 9,789: three quarters of all flats in four municipalities (bol-3).
- **Materials over time.** Brick, block or concrete 36.1% in 2001 and 52.2% in 2012; adobe 52.8% and 37.4%. The number of adobe dwellings stayed level while brick ones doubled. Sheet roofs 49.0% and 53.1%; straw or palm 19.2% and 10.9% (bol-3).
- **Plaster.** About three quarters of dwellings had plastered walls in both censuses, about 85% in the metropolitan regions (bol-3). The census question is on inside walls, so it does not say how many fronts are bare.
- **Quality.** Dwellings of high quality 39.3% in 2001 and 66.9% in 2024; in the country 12.6% and 40.9% (bol-2).
- **Four cities, 2012.** A survey of La Paz, El Alto, Cochabamba and Santa Cruz found sheet on 58% of cases, tile of clay, cement or fibre cement on 32.8% and slab on 8.9%, unweighted (bol-5, bol-6).

## Classes

### Detached houses
- **Form.** One or two storeys in a walled lot, built in stages by the owner (bol-4, bol-12). Low pitched or single-pitch roofs; the forms are judgement.
- **Walls.** Statistics for all houses: brick or block about half, adobe over a third, the rest timber, wattle, cane and stone (bol-3). How much of the brick is left bare is not measured.
- **Roofs.** Sheet metal on the plateau, tile in Santa Cruz and part of Cochabamba (bol-3). The 'tile' class takes in cement and fibre-cement tile (bol-5).

### Terraces and rows
- Street-front houses of the highland cities, brick with shops or a gate below (bol-8, bol-9); white colonial streets in Sucre (bol-18). El Alto's rows were still 45.5% adobe in 2012 (bol-4). No statistic separates rows from other houses.

### Apartments
- Few: 5.1% of dwellings in 2012, concentrated in La Paz (bol-3). Middle-class high-rise flats near the centre of La Paz (bol-12); over 117 towers of ten floors or more in Santa Cruz in 2025 (bol-15). Of 77 buildings of 80 m or more, 44 are residential (bol-14).
- Loose rooms (12.1%) are a separate census class; they are not apartment blocks.

### Shops and commercial
- Galleries on posts over the pavement in old Santa Cruz (bol-16, bol-17). Shops under halls and flats in El Alto (bol-9). No counts.

### Offices
- Tall buildings of 20 to 46 floors, two thirds in La Paz (bol-14). The neo-Andean buildings of El Alto, over 100 since 2005, are coloured fronts on the usual brick structure (bol-8, bol-10).

### Industrial
- No source found.

### Rural and farm
- Rural dwellings were 63% adobe in 2012 (bol-3). Straw or palm roofs, a tenth of the national total, are almost all rural. Lowland houses with galleries and reed roofs (bol-19); huts and pole houses among the photographs listed (bol-21). Nothing on barns.

## Sources

22 sources: 4 statistics (S), 2 datasets (D), 14 literature (L), 2 photograph categories (Ph). Full details in `tables/BOL-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| bol-1 | S | INE, main results of the 2012 census | Dwelling counts by department |
| bol-2 | S | INE, 2024 census release | Dwelling counts 1992–2024, urban share, quality |
| bol-3 | S | RENASEH and CEP-UMSS, census 2001 and 2012 tabulated | Type, wall and roof material, metropolitan regions |
| bol-4 | L | Díaz, Revista INVI 2015 | El Alto: adobe to brick, sheet roofs |
| bol-5, bol-6 | D | World Bank STEP survey 2012 | Roofs in four cities; what 'tile' covers |
| bol-7 | S | INE, 2012 census volume | Census classes only |
| bol-8, bol-9, bol-10 | L | Wikipedia: neo-Andean architecture, cholet, the architect | El Alto buildings |
| bol-11, bol-12, bol-15, bol-18 | L | Wikipedia: El Alto, La Paz, Santa Cruz, Sucre | Climate, cityscape |
| bol-13 | L | Wikipedia (es), Arquitectura de Bolivia | Adobe, tile, bare brick |
| bol-14 | L | Wikipedia, tallest buildings | Tall buildings by city and use |
| bol-16, bol-17 | L | ARQA; ArchDaily | Santa Cruz gallery house |
| bol-19 | L | Wikipedia, Jesuit Missions of Chiquitos | Lowland gallery houses |
| bol-20 | L | Wikipedia, Geography of Bolivia | The three belts |
| bol-21, bol-22 | Ph | Commons categories: Houses in Bolivia; El Alto | Which types are photographed |

- **Photographs:** none was viewed. The tool used returns a page's text, so only category lists were read. Nothing is copied. **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept.

## Gaps

- **The 2024 census material tables** (walls, roofs, dwelling type) were not found; only the press release was read. All material shares are from 2012, since when the stock has grown by 42%.
- **Bare brick against render** is in no statistic. **No colour evidence at all:** every colour cell is empty.
- **Rural roofs** are derived from national and metropolitan figures, not published. **Storeys, roof forms, windows, eaves:** no source.
- **Shops, offices, industry and farm buildings:** no counts; industry has no source at all.
- **Eras** are the compiler's arithmetic on four census counts. **Köppen classes** are the compiler's reading.
- **Requests that failed** (not cited): INE's household-survey catalogue (connection refused on two pages); the census tables mirrored by Peru's statistics office (404, three files); a policy unit's document on unmet needs (500); a journal article on El Alto (500); an earthquake-exposure paper on South American housing (bot check; a conference copy failed its secure connection); UNESCO's page on Sucre (403); the Commons category for cholets (404).
