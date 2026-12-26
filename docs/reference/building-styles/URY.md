# Uruguay (URY): ordinary building styles

Uruguay's ordinary building is a one-storey house of brick, rendered and painted. What changes across the country is the roof and the share of flats. In 2006 brick, hollow tile or block was the wall of 97% of households, finished for 87.1% and left unfinished for 10.0%. Concrete slab roofed 60.6% of households and light roofs of sheet or tile on timber 38.1%; slab was 82% in Montevideo, 48% in the towns of the interior and 21% in the country. Houses were 77.9% of dwellings at the 2011 census and flats 20.8%: 43.9% in Montevideo, 27.8% in Maldonado and under 7% in every other department. The stock is old, with more than half of dwellings over thirty years old in 2006. The 2023 census counted 1,659,048 dwellings, a fifth of them unoccupied, many of them holiday homes on the coast.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/URY-regions.csv`](tables/URY-regions.csv), [`tables/URY-classes.csv`](tables/URY-classes.csv), [`tables/URY-sources.csv`](tables/URY-sources.csv). Source ids such as `ury-2` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `ury-country`, the whole country. Climate is humid subtropical (Cfa) and fairly uniform (ury-20, ury-21). The parts that differ most from the national row:

- **Montevideo.** 36.8% of the population (ury-20). Flats are 43.9% of dwellings (ury-1); slab roofs 82% (ury-2); 81% of dwellings have resistant floors, walls and roof (ury-3). Streets of patio houses from 1880–1930 (ury-9, ury-10), art deco from the mid 1920s (ury-10), apartment buildings of ten to twenty floors along the river (ury-12). The outer municipalities are poorer: 63% of households in adequate dwellings against 98% on the coast (ury-7).
- **The coast of Maldonado and Rocha.** Flats are 27.8% of Maldonado's dwellings (ury-1). 45.2% of Maldonado's and 43.2% of Rocha's dwellings are unoccupied, most for seasonal use (ury-4). Apartment towers in Punta del Este since about 1980 (ury-18).
- **The interior.** Houses are 92 to 97% of dwellings (ury-1). 49% of dwellings have heavy walls under a light roof and 42% are resistant throughout (ury-3).

Two or three regions would be enough if the country is split later.

## National statistics

Households by dwelling type, first quarter of 2006, urban areas (ury-2); rural areas have houses only:

| Type | Montevideo | Interior towns of 5,000 or more | Smaller towns | All urban |
|---|---:|---:|---:|---:|
| House | 58.4% | 89.9% | 95.4% | 75.9% |
| Flat or house in a complex | 9.5% | 5.3% | 3.8% | 7.1% |
| Flat in a tall building | 21.9% | 2.1% | 0.1% | 11.0% |
| Flat in a one-storey building | 10.0% | 2.3% | 0.3% | 5.7% |

Households by wall and roof material, same survey (ury-2):

| Material | Montevideo | Urban interior | Rural | Whole country |
|---|---:|---:|---:|---:|
| Walls: brick, hollow tile or block, finished | 91.0% | 84.3% | 83.0% | 87.1% |
| Walls: the same, unfinished | 6.9% | 12.5% | 11.2% | 10.0% |
| Walls: light materials | 1.8% | 2.7% | 3.4% | 2.4% |
| Walls: adobe | 0.0% | 0.2% | 2.0% | 0.2% |
| Roof: concrete slab with protection (tiles or other) | 61.1% | 24.8% | 10.7% | 39.4% |
| Roof: concrete slab without protection | 20.9% | 22.9% | 10.3% | 21.2% |
| Roof: light, with a ceiling | 10.4% | 39.4% | 59.8% | 28.3% |
| Roof: light, without a ceiling | 7.3% | 11.5% | 12.8% | 9.8% |
| Roof: thatch (quincha) | 0.1% | 1.3% | 6.0% | 1.1% |

Age of the dwelling, or time since it was rebuilt, 2006 (ury-2):

| Age | Montevideo | Urban interior | Rural | Whole country |
|---|---:|---:|---:|---:|
| Under 5 years | 4.4% | 7.5% | 9.9% | 6.4% |
| 5 to 10 years | 9.0% | 16.5% | 13.3% | 13.1% |
| 11 to 20 years | 11.1% | 19.2% | 15.3% | 15.5% |
| 21 to 30 years | 13.5% | 13.2% | 11.9% | 13.3% |
| Over 30 years | 62.0% | 43.5% | 49.5% | 51.7% |

Other figures:

- **Houses only.** Flats are about a quarter of households and all under slab. Taking them out leaves houses about half slab and half light roof. This is the compiler's arithmetic, not a published table.
- **Condition.** Dwellings in good structural condition were 73.6% in 2006 and 88.4% in 2021; modest or precarious ones fell from 12.4% to 7.4% (ury-6). In Montevideo in 2023, 80.4% of households had adequate walls, roof and floor and 6.9% inadequate (ury-7); unfinished walls and light roofs count as less than adequate (ury-8).
- **Cooperatives.** Over 500 mutual-aid cooperatives with about 20,000 families in 2020 (ury-13); 3.1% of Montevideo's households are cooperative members (ury-7).
- **Rural housing.** The rural housing body has built over 30,000 dwellings since 1967 (ury-15, ury-16).

## Classes

### Detached houses
- **Form.** One storey, seldom two. Flat roofs in Montevideo, low pitched sheet roofs in the interior; the forms are judgement on the roof statistics.
- **Walls.** Brick or block throughout (ury-2). One household in ten lives behind unfinished walls. How much of the finished stock is facing brick and not render is not measured.
- **Roofs.** About half slab and half light (ury-2, ury-3). Thatch is 1.1% of households, though holiday homes are undercounted in a household survey (ury-4).

### Terraces and rows
- The standard or patio house, mostly 1880–1930: a lot 8.66 m wide, rooms in a line beside patios, ceilings of 4 to 5 m, a narrow ornamented front with a tall door and tall windows (ury-9). It spread through Montevideo and most towns (ury-10). Flats in one-storey buildings are one household in ten in Montevideo (ury-2).
- Art deco street houses from the mid 1920s (ury-10). Duplex rows of cooperatives and of rural housing (ury-14, ury-15).

### Apartments
- Tall buildings (11.0% of urban households) and estates (7.1%) (ury-2). Ten to twenty floors along the river in Pocitos, built after the horizontal-property rules of 1946 (ury-12). Over 300 cooperatives in Montevideo (ury-13).

### Shops and commercial
- No counts. Shops share the street-front buildings of the houses (ury-9, ury-10).

### Offices
- Centro and Ciudad Vieja, much of it art deco (ury-10, ury-26). 12 buildings of 80 m or more, 10 in Montevideo (ury-19). A free-zone park of over 30 buildings (ury-24).

### Industrial
- Thin vaults of reinforced brick over factories, depots and silos in fourteen towns (ury-17). No source on ordinary sheds.

### Rural and farm
- Rural households: light roofs 72.6%, slab 21.0%, thatch 6.0%; walls of brick or block 94%, adobe 2.0% (ury-2). Standard rural houses with roofs of galvanised sheet (ury-15). The earth-and-thatch rancho (ury-11, ury-22) is now rare. Nothing on sheds.

## Sources

27 sources: 8 statistics (S), 16 literature (L), 3 photograph categories (Ph). Full details in `tables/URY-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| ury-1 | S | MIDES, census 2011 | Houses and flats by department |
| ury-2 | S | Casacuberta for INE, housing survey 2006 | Type, walls, roofs, age, by area |
| ury-3 | S | ANV, census 2011 | Light roofs in the interior |
| ury-4, ury-5 | S | INE and Presidencia, census 2023 | Dwelling count, unoccupied dwellings |
| ury-6 | S | MIDES, household survey 2006–2021 | Structural condition |
| ury-7, ury-8 | S | Intendencia de Montevideo, surveys 2023 and 2022 | Adequacy, cooperative members |
| ury-9, ury-10, ury-11 | L | Wikipedia: Casa chorizo; architecture of Uruguay (es, en) | Patio house, art deco |
| ury-12, ury-23 | L | Wikipedia (es): Pocitos; Carrasco | Apartment buildings; garden suburb |
| ury-13, ury-14 | L | Wikipedia (es); Di Paula 2008 | Housing cooperatives |
| ury-15, ury-16 | L | Presidencia; MEVIR | Rural housing |
| ury-17 | L | Wikipedia (es), Eladio Dieste | Brick vault sheds |
| ury-18, ury-19, ury-24 | L | Wikipedia: Punta del Este; tallest buildings; Zonamerica | Towers, offices |
| ury-20, ury-21 | L | Wikipedia: Montevideo; climate | Climate, population |
| ury-22 | L | Wikipedia (es), Rancho | Earth-and-thatch house |
| ury-25, ury-26, ury-27 | Ph | Commons categories | Which types are photographed |

- **Photographs:** none was viewed. The tool used returns a page's text, so only category lists were read. Nothing is copied. **Texts:** all summarised in the compiler's words. PDFs were read with a text extractor and not kept.

## Gaps

- **The main material tables are from 2006.** The 2011 census is known here only through two summaries, and no 2023 census table on type or materials was found.
- **Detached against attached houses** is in no statistic. **Render against facing brick** is not measured. **No colour evidence at all:** every colour cell is empty.
- **Sheet metal, fibre cement and tile** are one class ("light") in the statistics; the split is judgement. Slab "with protection (tiles or other)" does not say how many slabs look tiled.
- **Storeys, roof forms, windows, shutters, eaves:** no source. **Shops, offices, industry and farm buildings:** no counts.
- **Holiday homes** are missed by household surveys; the 2023 census gives their number, not their materials.
- **Requests that failed** (not cited): a planning-school study of building rules in grid towns (403); a development-agency report on housing cooperatives (over the size limit).
