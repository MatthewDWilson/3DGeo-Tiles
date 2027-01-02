# Argentina (ARG): ordinary building styles

Argentina builds in brick. A national household survey of 2014–15 found masonry walls on 95% of households and render or cladding on the outside of 87%. Roofs are flatter and plainer than the country's image of tiled chalets suggests: 39% of households live under an asphalt or membrane covering, 22% under a bare slab or paved terrace, 28% under metal sheet, and only 8.5% under tile or slate. Houses are over three quarters of dwellings in the 2022 census and flats under a fifth, but in the city of Buenos Aires flats are about three quarters. The old house is one tall storey between party walls on a lot 8.66 m wide; the city-centre building is a balconied apartment block between blind party walls. Wall and roof shares below come from the survey; roof forms, storeys, ages and every colour are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ARG-regions.csv`](tables/ARG-regions.csv), [`tables/ARG-classes.csv`](tables/ARG-classes.csv), [`tables/ARG-sources.csv`](tables/ARG-sources.csv). Source ids such as `arg-1` refer to the last file and to the [sources](#sources) list.

## Region

This is a country-level survey with one region, `arg-country`, covering the whole country. It was not split. The parts that differ most:

- **The city of Buenos Aires.** Flats are almost three quarters of occupied dwellings and houses 22.6%; nationally houses are over 76%. In the densest district flats reach 96.5%; only two districts have more houses than flats (arg-2).
- **The north-west and Cuyo.** Adobe and stone are the traditional materials (arg-10). In San Juan, rural houses are adobe under flat cane-and-mud roofs, and town houses are low confined masonry under slabs, built to earthquake codes since 1948–51 (arg-6, arg-7, arg-8).
- **Córdoba.** Apartment buildings faced in exposed red brick since the 1970s (arg-10, arg-14).
- **The Atlantic coast.** Stone-fronted tiled chalets at Mar del Plata, Necochea and Miramar (arg-12).
- **Patagonia and the north-east.** Named as distinct in the draft pack (timber); wood is the wall of 3.4% of households nationally (arg-1), but no source opened describes these houses.

## National statistics

Households, national survey of 2014–15, weighted (arg-1). The survey is not the census; no census table of walls or roofs was found.

| Type of dwelling | Share | | Outer walls | Share |
|---|---:|---|---|---:|
| House | 80.0% | | Masonry (brick, block, panels) | 94.9% |
| Flat | 16.1% | | Wood | 3.4% |
| Shack (casilla) | 1.9% | | Adobe | 0.9% |
| Rancho | 0.8% | | Metal or fibre-cement sheet | 0.4% |
| Rented room, other | 0.8% | | Rendered or clad outside: yes / no | 87.4% / 12.2% |

| Outer covering of the roof | Share of households | About, for houses only |
|---|---:|---:|
| Asphalt covering or membrane | 39.2% | 34% |
| Paving or slab, no covering | 21.8% | 19% |
| Metal sheet, no covering | 27.8% | 35% |
| Slate or tile | 8.5% | 10% |
| Fibre-cement or plastic sheet | 1.4% | 2% |

- **The last column** is the compiler's arithmetic: it takes the 16% of households in flats out of the first two rows, assuming all flats lie under a membrane or slab, and rescales. It is not a published figure.
- **Census 2022:** houses are over 76% of occupied dwellings, flats under 20% and precarious types 3.7% (arg-2). The census defines the rancho as adobe walls, an earth floor and a roof of sheet or straw, typical of rural areas (arg-4).
- **One province:** in Entre Ríos flats rose from 7.5% of dwellings in 2010 to 11.3% in 2022 (arg-4).
- **Capital:** dwellings rose from 1.42 million in 2010 to 1.61 million in 2022 (arg-2). Almost three plots in four still hold buildings of two floors or fewer, and nine new buildings in ten replaced a house or shop of up to two floors (arg-21).
- **All buildings:** an exposure model counts 11.3 million residential, 0.6 million commercial and 0.2 million industrial buildings (arg-5).
- **Not found:** any statistic on age of buildings, storeys, roof form or colour. The provisional census report opened has no table of dwelling type or materials (arg-3).

## `detached_house`

- **The flat-roofed house** is the commonest by the roof statistics: about half of houses lie under a membrane or a bare slab (arg-1). In San Juan the town house is one storey of brick or block with concrete posts under a ribbed slab, about 10 by 6.5 m to 11 by 8.5 m, 2.8–3.3 m to the storey, with openings of 11–13% of the wall; the brick type is about 30% of houses in the provincial capital (arg-6, arg-7).
- **The sheet-roofed house:** about a third of houses (arg-1).
- **The chalet:** whitewashed walls, a porch with an arch, two pitches of terracotta tile; popular from the 1930s to the 1950s and spread by state housing plans of 1934–1955, in the Buenos Aires suburbs, the centre, the Litoral and the northern cities (arg-11). At Mar del Plata the front is faced in local stone (arg-12). Tile is the roof of only about one house in ten (arg-1).
- **Unrendered walls:** 12.2% of households (arg-1). The statistics do not tell bare hollow brick from facing brick.
- **Gated estates** of single-family houses surround Buenos Aires (arg-10, arg-17); no count was found.
- **Informal settlements:** 6,467 registered in 2023; houses start precarious and are improved (arg-16). Shacks are 1.9% of households (arg-1).

## `terrace_row`

- **Casa chorizo:** rooms in a line along a side patio on a 10-vara lot (8.66 m), one storey, with a tall rendered front in imitation stone, narrow tall openings, iron balustrades and a carved door. Built from about 1850 to the 1930s in Buenos Aires, Rosario and other cities (arg-9, arg-10).
- **Conventillos:** courtyard tenements of the late 19th century, of sheet and timber in La Boca (arg-15).
- **State estates** of low houses since 1977 (arg-13).
- No statistic separates houses between party walls from detached ones.

## `apartment`

- Buildings in separate ownership (law of 1948, arg-18) appeared from the 1930s in the international style and were mass-produced from the late 1960s; from the late 1970s they replaced older houses and left blank party walls (arg-10).
- In Córdoba's Nueva Córdoba many exceed ten storeys and are faced in exposed brick (arg-14).
- State monoblocks: estates of apartment blocks financed from 1977, in Buenos Aires, Rosario and Santa Fe (arg-13).
- Older: French-inspired buildings and petit hôtels with mansards, about 1880 to the 1920s (arg-10).
- No source describes a large-panel precast type. Storeys and shares in the table are judgement.

## `shop_commercial`, `office`, `industrial`

- Nothing was found on the form of shops, mid-rise offices or industrial buildings; the rows hold judgement only.
- **Towers:** 11 buildings over 150 m; the tallest has 54 floors (2017). They are mainly residential and mostly from after 2000, in Buenos Aires, Rosario, Córdoba and Mar del Plata (arg-20).

## `rural_farm`

- **Adobe house of Cuyo:** one storey on a U or C plan of about 11.5 by 7.4 m, adobe blocks laid in mud, a flat roof of cane with a mud coat on poplar logs, openings of 8% of the wall; almost 40% of construction in one San Juan valley (arg-8).
- **Rancho:** 0.8% of households; adobe walls 0.9% (arg-1).
- **Pampas:** ranches with permanent buildings date from the 19th century (arg-19); no source opened describes farmhouses, sheds or their materials. The row's shares are judgement.

## Sources

25 sources: 4 statistics (arg-1 to arg-4), 1 dataset (arg-5), 16 literature (arg-6 to arg-21) and 4 photograph pages (arg-22 to arg-25). The strongest are the household survey's frequencies (arg-1) and the 2022 census figures in the capital's report (arg-2). Full list with URLs and licences: [`tables/ARG-sources.csv`](tables/ARG-sources.csv).

## Gaps

- **No census table** of wall or roof material, dwelling type by province, age or storeys was opened; the national shares rest on one survey of 2014–15.
- **Regional evidence** is thin outside San Juan, Córdoba and Buenos Aires. Nothing was found on Patagonia, the north-east or the pampas countryside.
- **Photographs:** category and file pages were read but no image was viewed, so colours are unchecked.
- **A page that refused:** the City of Buenos Aires's guide to its building types (HTTP 403). It was not retried.
- **Not surveyed:** shops, offices, industry, farm buildings, window patterns, roller blinds, balconies.
