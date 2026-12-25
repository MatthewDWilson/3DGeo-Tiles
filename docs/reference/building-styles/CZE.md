# Czechia (CZE): ordinary building styles

Czechia is a country of rendered brick family houses and of panel housing estates. The 2021 census counted 2,317,276 houses, over two million of them family houses; yet 54% of occupied dwellings are in apartment houses, which are only about a tenth of the houses. The census records wall material, storeys and period of building for every house, so the residential rows rest on statistics: 92% of family houses have walls of brick, stone or block, 39% have one storey and 58% two, and 32% of apartment houses have panel walls. Roof forms, roof coverings and all colours are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/CZE-regions.csv`](tables/CZE-regions.csv), [`tables/CZE-classes.csv`](tables/CZE-classes.csv), [`tables/CZE-sources.csv`](tables/CZE-sources.csv). Source ids such as `cze-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `cze-country`, the whole country. The parts that differ most:

- **Prague.** A third of its houses are apartment houses, 43.5% of its occupied houses have three storeys or more, and 11.1% of its houses have panel walls, the highest share (cze-4, cze-5, cze-9). It has 40 of the 66 listed buildings over 60 m (cze-26).
- **The northern borderland** (Liberec and neighbouring regions). Timber houses are 4.6% of houses in the Liberec region against 2.1% nationally (cze-9); log and frame houses with a timber arcade stand along the northern border (cze-19). New timber-built houses are also commonest here: 23.9% of dwellings completed in family houses in 2021 (cze-6).
- **Central Bohemia and Vysočina.** Family houses are over 93% of houses in Central Bohemia, whose stock grew by 38% since 1991 (cze-4); Vysočina has the highest masonry share, 93.4% (cze-9).
- **South Bohemia** has the decorated farmstead fronts of the nineteenth century (cze-22). No source was found for south Moravia or the Ostrava coalfield, which the draft pack named.

## National statistics

Occupied houses with dwellings, census of 26 March 2011 (cze-1). A census house is one entrance. Shares leave out houses with no answer.

| | Family houses | Apartment houses |
|---|---:|---:|
| Houses | 1,554,794 | 211,252 |
| Walls of stone, brick or block | 91.9% | 65.9% |
| Wall panels | 1.0% | 31.6% |
| Unfired brick | 1.8% | – |
| Timber | 1.7% | 0.1% |
| Other and mixed | 3.7% | 2.4% |
| One storey | 39.2% | 1.9% |
| Two storeys | 57.8% | 18.7% |
| Three storeys | 3.1% | 24.7% |
| Four or five storeys | – | 35.4% |
| Six storeys or more | – | 19.2% |

Period of building or rebuilding (cze-1):

| Period | Family houses | Apartment houses | Panel houses, share of all apartment houses |
|---|---:|---:|---:|
| before 1920 | 13.1% | 12.6% | – |
| 1920–1945 | 17.8% | 13.4% | – |
| 1946–1960 | 7.4% | 14.8% | 0.8% |
| 1961–1970 | 9.3% | 16.1% | 7.7% |
| 1971–1980 | 15.0% | 18.5% | 11.6% |
| 1981–1990 | 12.2% | 12.3% | 8.6% |
| 1991–2000 | 11.8% | 6.1% | 1.9% |
| 2001–2011 | 13.4% | 6.1% | 0.8% |

- **What the tables say:** apartment houses are not only panel blocks. Masonry houses of 1961 to 1990 are 18% of them, and one in five apartment houses has only one or two storeys.
- The 2021 census counted 159,000 more houses than 2011 (cze-4) and gives 87.7% masonry, 4.5% panels and 2.1% timber for all houses (cze-3, cze-9).
- By dwellings the picture reverses: panel blocks hold 32% of all dwellings, other apartment houses 25% and family houses 43% (2001 census, in cze-10).

## Classes

### Detached houses

- **Before 1945 (31%).** Brick, or mixed stone and brick; unfired brick in villages. Gable roofs on timber trusses with fired tiles; attics unused before 1920 and more often lived in afterwards (cze-10). About 237,000 of these houses have one storey (cze-1): the long village house and the small house with an attic.
- **1946–1990 (44%).** Brick, later hollow brick, and cinder-concrete block where brick was short. Roofs were either pitched with fired tiles or single-skin flat roofs; most houses stand over a basement (cze-10). Two storeys dominate: 70% of the houses of 1971 to 1980 (cze-1). The best-known type design, a living floor over a garage with a glazed front and a narrow balcony, was built about 20,000 times (cze-17, cze-28). Prefabricated timber-frame houses faced in fibre-cement board appear from the early 1970s (cze-18).
- **Since 1991 (25% in 2011, more now).** Hollow clay block with external insulation, no basement, pitched tiled or flat roofs (cze-10). Of family houses built in 2011, 87% were masonry and 9% timber (cze-10); in 2021, 14.4% of dwellings completed in family houses were timber-built (cze-6).
- **Roof coverings.** No statistics. A survey of roofers put tiles at 42% of demand in 2016, metal roofing at 40% and shingles at about 10% (cze-13); a paid article reports that half of people would choose tiles and a fifth metal (cze-15). Much of this is re-roofing of older houses.
- **Walls to the eye.** Render throughout. Scraped cement render in sand, grey or white was popular between the wars and in the 1960s and 1970s (cze-21).

### Terraced houses and pairs

- A family house may be detached, a pair or a row house by definition (cze-25), but the tables read do not separate them, and the 2001 map of types has no readable figures (cze-8). Everything in this row is judgement.

### Apartment blocks

- **Masonry before 1920 (12% of apartment houses).** Brick walls 45 cm and more, up to five storeys, tiled roofs or single-skin flat roofs (cze-10).
- **Masonry 1920–1945 (13%).** Brick, and concrete frames with infill; flat roofs usual in functionalist building (cze-10).
- **Masonry 1946–1960 (14%).** Two-year-plan flats and the brick type-T blocks with pitched tiled roofs; flat roofs spread from the mid-1950s (cze-10). Poruba and Havířov are whole districts of the 1950s (cze-20).
- **Panel houses (32%).** From 1954 (the Zlín G40) to about 1990; about 80,000 buildings with 1.2 million flats, over half built in the 1970s. Flat roofs, storey height 2.8 m, up to 12 storeys in the last system (cze-16, cze-27). Many were insulated and repainted from 2006 (cze-16).
- **Other masonry houses of 1961–1990 (18%) and since 1991 (9%).** Masonry dominates new apartment houses: 231 of 298 built in 2011 (cze-10).

### Shops, offices and industry

- No source was found for shops or industry. Towers: 66 listed buildings of 60 m or more, about 20 residential, 15 to 17 office and 10 hotel, most from the 1970s and 1980s (cze-26).

### Farm buildings

- Common stables were built for the collective farms from 1950, first by adapting old buildings (cze-24). No count or description of cowsheds was found. Old farmsteads are documented only for south Bohemia (cze-22) and the timber north (cze-19).

## Sources

28 sources: 8 statistics, 19 literature, 1 photograph category. The full list with URLs and licences is in [`tables/CZE-sources.csv`](tables/CZE-sources.csv).

| Id | Source | Used for |
|---|---|---|
| cze-1, cze-2 | ČSÚ, census 2011, tables 250 and 251 | Houses by kind, period, storeys, wall material |
| cze-3 to cze-7 | ČSÚ releases on the 2021 census and on completions | 2021 totals, wall material, timber |
| cze-8 | ČSÚ map of family-house types, 2001 | Nothing readable |
| cze-9, cze-12 | News reports of the 2021 census | Regional wall-material shares |
| cze-10, cze-11 | TABULA/EPISCOPE brochure and country page (STÚ-K, 2014) | Constructions and roofs by period |
| cze-13 to cze-15 | Trade press on roof coverings | Roof-covering demand |
| cze-16 to cze-27 | Wikipedia (cs, de) articles | Panel houses, type houses, render, farms, towers |
| cze-28 | Wikimedia Commons category | Reference only |

## Gaps

- **The 2021 tables by period, storeys and wall material** are in the statistical office's database and open data, which were not read; the detailed shares here are from 2011.
- **Detached, paired and terraced houses** are not separated in what was read.
- **Roof forms and coverings** have no statistics; the trade surveys are weak and one is a paid article.
- **No photographs were read.** One Commons category index was opened; other category names tried did not exist. All colours are judgement.
- **Shops, industry and farm buildings** have no source.
- **Not opened:** Eurostat's housing pages (site closed from 23 December to 4 January); three census analyses on the statistical office's old address (not found after the redirect); the census portal page tried (not found).
