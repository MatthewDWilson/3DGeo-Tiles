# Madagascar (MDG): ordinary building styles

Madagascar has two unlike building traditions. In the central highlands houses are built of red earth or fired brick, often two storeys high with steep roofs, a veranda and shutters; in the coastal lowlands they are light frames of timber, stems, bark and leaves, on posts, under palm or grass thatch. The 2018 census counted 6.1 million dwellings: walls of earth or unfired brick 39%, fired brick 22%, stems and leaves 21%, planks 10%; roofs of grass 38%, stems and leaves 18%, iron sheet 40% and tile 3%. In towns iron sheet roofs 78% of dwellings; in the countryside two roofs in three are of plant material. 83% of dwellings are individual houses and 12% are in a building or collective house (40% in Analamanga). Material shares rest on weighted census tables; forms, colours and windows are judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MDG-regions.csv`](tables/MDG-regions.csv), [`tables/MDG-classes.csv`](tables/MDG-classes.csv), [`tables/MDG-sources.csv`](tables/MDG-sources.csv). Source ids such as `mdg-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `mdg-country`: Madagascar | whole country | Asked for at country level; the page blends the highland and coastal traditions at their national weight. | none | medium |

The survey is at country level. The parts that differ most (mdg-1):

- **The highlands** (Analamanga, Vakinankaratra, Itasy, Haute Matsiatra, Amoron'i Mania): clay soils for brick and tile; walls of brick or rammed earth; roofs of sheet, grass or tile (tile on 12% in Haute Matsiatra, 8% in Vakinankaratra); buildings and collective houses 15-40% of dwellings. Antananarivo is `Cwa` at 1,280 m (mdg-7).
- **The east coast** (Vatovavy Fitovinany, Atsimo Atsinanana, Atsinanana, Analanjirofo): stems, bark and leaves on 39-66% of roofs; raised floors against damp; ravinala (traveller's palm) leaves. Toamasina is `Af` (mdg-8).
- **The north** (Diana, Sava): sheet roofs on 60-69% and leaf roofs on 25-32%.
- **The dry south and south-west** (Atsimo Andrefana, Androy, Ihorombe): grass roofs on 70-79%; walls of block or rammed earth; plank houses (mdg-1, mdg-6).

## National statistics

Dwellings by main material, census 2018, weighted (mdg-1):

| Wall | Madagascar | Urban | Rural | Roof | Madagascar | Urban | Rural |
|---|---:|---:|---:|---|---:|---:|---:|
| Earth, unfired brick | 39.1% | 13.1% | 46.0% | Sheet | 40.2% | 77.8% | 30.2% |
| Fired brick | 21.6% | 41.9% | 16.2% | Grass (bozaka) | 37.9% | 8.4% | 45.7% |
| Stems, bark, leaves | 20.6% | 9.1% | 23.7% | Stems, leaves, bark | 17.8% | 7.4% | 20.6% |
| Planks | 9.8% | 16.8% | 8.0% | Tile | 3.1% | 4.4% | 2.8% |
| Sheet | 3.9% | 9.6% | 2.4% | Cement, fibre cement | 0.7% | 1.6% | 0.5% |
| Block, stone | 2.6% | 8.2% | 1.0% | | | | |
| Grass | 2.3% | 1.1% | 2.6% | | | | |

- **Building type** (mdg-1): individual house or villa 82.9% (urban 65.2%, rural 87.6%), concession 5.5%, apartment, collective house or building 11.6% (urban 26.8%).
- **Agricultural households** (mdg-2): roofs of grass 44.2%, stems and leaves 20.0%, sheet 32.0%.
- **MICS 2018 sample** (mdg-3, mdg-4) has finer wall classes (mud 16%, bamboo with mud 9%, adobe 12%, cement 9%, brick 10%) but unweighted.
- **Not counted anywhere read:** storeys, age, plaster, non-residential buildings.

## `detached_house`

- **Highland earth and brick house (trano gasy):** often two storeys, a west-facing veranda on slender columns, peaked roof with eaves; brick from deep red to nearly white with the local earth; tiles replaced thatch in better-off homes from the 1830s (mdg-6, mdg-7). In the insecure rural south-west, households build in brick or concrete over two or three storeys under sheet (mdg-1).
- **Coastal plant-material house:** rectangular, one storey, on low posts; timber frame with infill and roof of eucalyptus, bamboo and traveller's palm, leaves tied to the rafters (mdg-6, mdg-9). More than 80% of coastal houses are self-built timber houses (mdg-10). Sizes of about 3 m by 2.5 m, larger (about 5.5 m by 2.7 m) in the south-east (mdg-6).
- **Plank houses:** the Antandroy house of vertical planks on a frame, on low stilts, without windows (mdg-6); planks are 17% of urban walls (mdg-1).

## `terrace_row`

- 5.5% of dwellings are in a concession (several dwellings in one enclosure), most in Atsimo Atsinanana, Anosy and Diana (mdg-1). Shared walls are not recorded.

## `apartment`

- The census's apartment, collective house or building (11.6%) is mostly a highland town type (mdg-1); much of it is the tall multi-household brick house of Antananarivo's hills (mdg-6, mdg-7) rather than blocks of flats.

## `shop_commercial`, `office`, `industrial`

- Commercial buildings are 3.2% and industrial 1.1% of the exposure model (mdg-5). The tallest building is a 33-floor office tower in Antananarivo, 2013 (mdg-12). Ordinary shops, offices and sheds are not described.

## `rural_farm`

- Agricultural households' roofs (mdg-2) and rural walls (mdg-1) are in the table; granaries and cattle pens are not described.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/MDG-sources.csv`](tables/MDG-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mdg-1 | S | INSTAT, RGPH-3 thematic report on housing, 2021 | Building type, walls and roofs by milieu and region; regional traditions |
| mdg-2 | S | INSTAT, RGPH-3 report on agricultural households, 2022 | Roofs of farm households |
| mdg-3, mdg-4 | S | MICS 2018 data dictionary | Roof and wall classes (sample counts) |
| mdg-5 | D | GEM global exposure model, Madagascar | Building counts by class and use |
| mdg-6 to mdg-8 | L | Wikipedia: architecture of Madagascar, Antananarivo, Toamasina | House types, sizes, climate |
| mdg-9 to mdg-11 | L | Edinburgh RC3 project: WCTE paper, Engineering Structures 2023, policy brief | Coastal timber houses |
| mdg-12 | L | Skyscraper Center | The tallest building |
| mdg-13, mdg-14 | Ph | Wikimedia Commons categories | Titles only |

- **Photographs:** none was viewed. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Refused or failed:** INSTAT's report on residential precarity in towns (over the fetch size limit); a page-fetch summary could not read the RC3 policy brief or WCTE paper directly, so both were read from a local text extraction of the fetched file.
- **Judgement throughout:** roof forms and pitches, colours, windows, plastered against bare brick, storeys, and every row, apartment, shop, office and industrial weight. `eras` is empty.
- **Vocabulary:** rammed earth and unfired brick are `adobe`; stem and leaf walls on a frame are `timber_frame_infill`; raised floors on posts, brick veranda pillars and roof horns cannot be expressed.
