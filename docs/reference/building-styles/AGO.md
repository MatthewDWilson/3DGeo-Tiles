# Angola (AGO): ordinary building styles

Angola's ordinary building is a one-storey house of sun-dried adobe or cement block under zinc sheets. In the 2018-19 household budget survey sample, zinc roofed 80% of homes and grass 12%, with fibre cement, concrete slab and tile under 7% together; walls were adobe for 44%, cement block for 31% and pau-a-pique (wattle and daub) for 11%. Two people in three now live in towns (24 of 36.6 million in 2024), and Luanda alone holds 8.8 million. Its musseques of self-built block houses surround a Portuguese-period city of modernist blocks, a skyline of 33 towers of 13-35 floors built mostly since 2003, and new centralidades such as Kilamba, 710 blocks with 20,000 flats. The planalto towns (Huambo, Lubango) were founded for Portuguese settlers. The material shares rest on an unweighted survey sample; forms, colours and windows are judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/AGO-regions.csv`](tables/AGO-regions.csv), [`tables/AGO-classes.csv`](tables/AGO-classes.csv), [`tables/AGO-sources.csv`](tables/AGO-sources.csv). Source ids such as `ago-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `ago-country`: Angola | whole country | Adobe and block houses under zinc occur across the country; their mix and the apartment and tower stock change. | none | low |

The survey is at country level. The parts that differ most:

- **Luanda:** a third of households rent; 90% of urban Luanda households have cement or tiled floors against 56% of households with earth floors nationally (ago-1); towers (ago-10), centralidades (ago-8, ago-9) and the musseques (ago-11). Climate `BSh` (ago-11).
- **The planalto** (Huambo, Bié, Huíla): towns at about 1,700 m with a `Cwb` climate (ago-12, ago-13).
- **The rural north and east and the pastoral south:** earth floors in 93% of rural households (ago-1); nothing read describes their houses.

## National statistics

Main materials, IDREA 2018-19, unweighted sample of 12,402 households (ago-5, ago-6):

| Roof | Share | Wall | Share |
|---|---:|---|---:|
| Zinc sheet | 80.3% | Adobe | 44.0% |
| Grass | 12.4% | Cement block | 30.5% |
| Fibre cement | 3.6% | Pau-a-pique | 11.1% |
| Concrete slab | 1.7% | Other | 12.2% |
| Tile | 1.6% | Brick | 1.4% |

- **Census 2014** (ago-1): 5.5 million households, 2.7 rooms per dwelling; 18.5% rent from a private owner (33% in Luanda); floors of beaten earth 56%, cement 34%. Its definitions separate the vivenda, the casa convencional of durable materials, the apartment, the rural cubata of local materials and the improvised barraca.
- **Census 2024** (ago-2, ago-3): 9.1 million households of 3.9 persons; no housing-material table in the documents read.
- **Caution:** the IDREA figures are case counts; the same survey's dwelling-type variable shows 41% apartments and 44% makeshift dwellings in buildings, which cannot be right, so its labels look shifted and it is not used (ago-4).

## `detached_house`

- **Adobe house:** the commonest wall in the sample (ago-5).
- **Block house:** cement block, bare or plastered, under zinc; the musseque and suburban house. A 1971 self-help estate in Lobito had 155 m² plots, walls of brick and site-made block, zinc, aluminium, fibre-cement or tile roofs, and a core of one room, kitchen and bathroom to be extended (ago-14).
- **Pau-a-pique:** wattle and daub, 11% of the sample (ago-5).
- **Villas:** tile roofs are 1.6% of the sample (ago-6), so the Portuguese-period tiled villa is a small share.

## `terrace_row`

- Rented rooms and annexes: tenure is counted (18.5% rent), dwelling type is not (ago-1).

## `apartment`

- Kilamba phase 1: 710 buildings, 20,000 two- to four-bedroom flats in three building types of five to 11 storeys (ago-9), planned as 4, 8 and 12 storeys (ago-8). About 3,000 five-storey flats were built after independence with Cuban help (ago-8).

## `shop_commercial`

- No source describing shops was opened; 4.7% of modelled buildings are commercial (ago-7).

## `office`

- Luanda's 33 buildings of 50 m or more: 13 to 35 floors, median about 26; one from 1971, the rest 2003-2018; offices, hotels and mixed use (ago-10).

## `industrial`

- 0.8% of modelled buildings (ago-7). Not described.

## `rural_farm`

- Rural households: beaten-earth floors 93% (ago-1); 68% hold a plot of land (ago-3). No rural wall or roof table was read.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/AGO-sources.csv`](tables/AGO-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ago-1 | S | INE, census 2014 definitive results (annex tables) | Households, tenure, rooms, floors, dwelling definitions |
| ago-2, ago-3 | S | INE, census 2024 presentation and synthesis report | Population, urban share, households |
| ago-4 to ago-6 | S | INE, IDREA 2018-19 data dictionary | Dwelling type (not used), walls, roofs (sample counts) |
| ago-7 | D | GEM global exposure model, Angola | Building counts by class and use |
| ago-8, ago-9 | L | Croese 2016; SAIIA 2014 | Kilamba, post-independence flats, musseques |
| ago-10 to ago-13 | L | Wikipedia: tallest buildings in Luanda, Luanda, Huambo, Lubango | Towers, cities, climate |
| ago-14 | L | ArchLabour, Alto Liro (Lobito) | A self-help estate's plots, materials and core house |
| ago-15, ago-16 | Ph | Wikimedia Commons categories | Titles only |

- **Photographs:** none was viewed. **Texts:** all are summarised in the compiler's words.

## Gaps

- **No weighted wall or roof shares:** the census 2014 annex tables read give floors only, and the 2024 documents read give no materials. A further INE publication found by the search was over the fetch size limit and was not read.
- **Refused or failed:** a Development Workshop study of housing on Luanda's periphery (403, not retried); the Kilamba Wikipedia page (404).
- **Judgement throughout:** roof forms and pitches, colours, windows, plastered against bare block, all row, apartment, shop, office, industrial and farm weights. Storeys and eras are not counted.
- **Vocabulary:** adobe and pau-a-pique are both `adobe`; stone-weighted zinc roofs, block screens and yard walls cannot be expressed.
