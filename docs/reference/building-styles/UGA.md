# Uganda (UGA): ordinary building styles

Uganda's ordinary building is a one-storey house under corrugated iron sheets. About three households in four live under iron sheets and one in four under grass thatch; clay tiles are under 1%. Walls are burnt clay brick for nearly half of households, sun-dried brick for about a fifth and mud packed on a frame of poles for a fifth to a quarter. In the household surveys seven homes in ten are detached houses, one in six is a hut and one in ten is a rented room in a row (a *muzigo*); flats are about one in a thousand. Towns are brick and iron: 88% brick walls and 90% iron roofs. Material shares below rest on household surveys and the 2024 census headline figures; forms, colours and windows are the compiler's judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/UGA-regions.csv`](tables/UGA-regions.csv), [`tables/UGA-classes.csv`](tables/UGA-classes.csv), [`tables/UGA-sources.csv`](tables/UGA-sources.csv). Source ids such as `uga-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `uga-country`: Uganda | whole country | The same houses (brick, sun-dried brick or mud on poles, under iron sheets or thatch) occur across the country; their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Greater Kampala and the central region:** brick walls for about nine builders in ten, tenements, the only apartments, arcades and towers (uga-8, uga-14, uga-18). 70% of Kampala's households rent (uga-2).
- **The north and north-east:** thatched mud houses. In Gulu about 2010, 64% of dwellings were grass-roofed and two thirds had pole walls (uga-8). No statistic by sub-region could be read for 2024.
- **The south-western highlands:** not described by any source opened. **Climate:** Kampala is tropical rainforest, `Af` (uga-15). The other classes in the table are the compiler's reading.

## National statistics

Households by type of dwelling, National Panel Survey 2019-20 (uga-4). These are unweighted counts of the 3,078 sampled households, not population estimates.

| Dwelling | Households | Share | Survey class |
|---|---:|---:|---|
| Detached house | 2,100 | 68.2% | `detached_house` |
| Hut | 485 | 15.8% | `detached_house` |
| Tenement (muzigo) | 332 | 10.8% | `terrace_row` |
| Semi-detached house | 133 | 4.3% | `detached_house` |
| Room of a main house, servants' quarters | 22 | 0.7% | – |
| Flat in a block of flats | 4 | 0.1% | `apartment` |
| Other | 2 | 0.1% | – |

Main material of roof and walls, share of households:

| Source | Iron sheets | Thatch | Tiles | Burnt brick | Unburnt brick | Mud and pole | Cement block |
|---|---:|---:|---:|---:|---:|---:|---:|
| Panel survey 2019-20, sample (uga-5, uga-6) | 72.8% | 26.6% | 0.3% | 48.0% | 20.8% | 28.5% | 1.3% |
| Household survey 2019/20, weighted (uga-3) | 76% | 23% | | 69% (all bricks) | | 28% | |
| – rural | 71% | 28% | | 63% | | 34% | |
| – urban | 90% | 8% | | 88% | | 10% | |
| Service delivery survey 2021 (uga-7) | 78% | | | 45% | | | |
| Census 2024, as reported (uga-1) | 74.7% | | | 60.7% (bricks) | | 21.2% | |

- **What agrees:** iron sheets on 73-78% of homes and thatch on most of the rest; burnt brick on 45-48%.
- **What does not:** "bricks" is 69% in one survey and 61% in the census report, and mud and pole 28% against 21%. The sources do not say whether sun-dried brick is counted with bricks each time.
- **Not counted anywhere read:** storeys, building age, plaster against bare brick, and every non-residential building.

## `detached_house`

- **Brick house:** burnt clay brick, made locally in clamps, is the commonest wall of one-storey buildings; the bricks are irregular, so walls take thick mortar and are often plastered to get an even face (uga-8). A taxonomy report names fired solid brick with shallow foundations as the construction for all building types (uga-12). How many stay bare is not counted; the table's 0.30 bare to 0.19 plastered is judgement.
- **Sun-dried brick house:** widely used, mostly rural, treated as temporary and not accepted in towns (uga-8). About a fifth of sampled households (uga-6). The draft pack had no such house.
- **Mud on poles:** a frame of branches at 0.6 m with canes across, filled with earth and smeared with earth and ash; walls about 125 mm thick (uga-13).
- **One measured house** in a western village: 6 m by 5 m, two bedrooms, sitting and dining room, 2.5 m to the eaves, corrugated steel at about 20° with a 0.76 m overhang, a window and a mesh vent to each room, no ceiling, a separate brick kitchen of 1.2 m by 2.4 m (uga-13). Houses are built in stages over years (uga-8, uga-13).
- **Hut:** 16% of sampled households (uga-4). Round with a conical thatched roof in the compiler's knowledge; no source opened describes it.
- **Bungalows and villas:** a three-bedroom bungalow is the middle-income house of Kampala; larger ones are contractor-built (uga-8). Tiles are the roof of the rich: 6% to 18% of Kampala roofs in two surveys, 0.3% nationally (uga-5, uga-8). Tiles and bricks are also factory-made at Kajjansi (uga-17).
- **Plots:** standards ask 200-300 m² at least; real subdivisions in Kampala go down to 60 m² (uga-8).

## `terrace_row`

- **Tenements (mizigo):** rows of single rooms built by private landlords to rent, the commonest housing of dense urban areas; about 47% of urban households rented one around 2010 (uga-8). A room is under 10 m² (uga-9).
- **Materials:** urban walls are 88% brick and 10% mud and pole (uga-3). One photograph's caption describes a single-room rental of bricks and mud (uga-25).
- **Semi-detached houses:** 4.3% of sampled households (uga-4); 18% of urban households in the 2010 profile (uga-8). They are counted with detached houses in the table.

## `apartment`

- Flats are 0.1% of sampled households (uga-4). The 2010 profile lists two- and three-bedroom apartments as contractor-built, and a planning standard allows up to eight units in "vertical buildings" on high-density plots (uga-8). Nothing read describes height, form or materials. The row is nearly empty.

## `shop_commercial`

- **Shop-houses:** a shop at the front and rooms behind; households run businesses from home and sublet rooms (uga-8, uga-24).
- **Arcades:** storeyed blocks of small shops in central Kampala; the city authority inspected 247 in 2021 (uga-18). No counts and no descriptions of form or materials.

## `office`

- Kampala's 20 tallest completed buildings have 9 to 34 floors; seven date from 1965-1980 and twelve from 2001-2019 (uga-14). All 25 commercial banks have head offices in the centre (uga-15).
- Ordinary mid-rise offices are not described by any source opened.

## `industrial`

- Industry is moving to the 894 ha park at Namanve, east of Kampala: factories, warehouses, distribution centres (uga-15, uga-16).
- The exposure model has about 0.1 million industrial and 0.2 million commercial buildings in 11.8 million (uga-10).

## `rural_farm`

- Rural households: iron sheets 71%, thatch 28%; bricks 63%, mud and poles 34% (uga-3). The row uses these; they describe rural homes, not farm buildings.
- The homestead has a separate small kitchen and a pit latrine (uga-13). Stall-feeding of cattle is a recorded practice (uga-19); the sheds are not described.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/UGA-sources.csv`](tables/UGA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| uga-1 | S | SoftPower News on the 2024 census final results | Census roof and wall headline shares |
| uga-2 | S | UBOS, census 2024, Kampala profile | Tenure and household size in Kampala |
| uga-3 | S | UBOS, household survey 2019/20, presentation | Roof and wall shares, rural and urban |
| uga-4 to uga-6 | S | UBOS panel survey 2019-20, data dictionary | Dwelling type, roof, wall (sample counts) |
| uga-7 | S | UBOS, service delivery survey 2021 | Iron sheets, burnt brick |
| uga-8, uga-9 | L | UN-Habitat, Uganda urban housing sector profile, 2010; Reall and CAHF, market shaping indicators, 2021 | Urban types, materials, Kampala and Gulu; tenement rooms |
| uga-10, uga-11 | D | GEM global exposure model, Uganda and Africa | Building counts by use |
| uga-12 | L | GEM taxonomy report, Uganda | Fired-brick construction |
| uga-13 | L | Harry, Village homes in Western Uganda, 2020 | A measured village house |
| uga-14 to uga-17 | L | Wikipedia: tallest buildings, Kampala, Namanve park, Uganda Clays | Towers, city, industry, tiles |
| uga-18, uga-19 | L | KCCA notice on arcades, 2021; WOCAT record, zero grazing | Number of arcades; stall-feeding exists |
| uga-20 to uga-22 | D, L | UBOS malaria survey 2024-25, data dictionary; UBOS announcement of the census report | Material categories only; where the report is |
| uga-23 to uga-28 | Ph | Wikimedia Commons: two categories and four file pages | Titles and captions only |

- **Photographs:** none was viewed. The page-fetch tool returns a file page's text, so only titles, captions, authors and licences were read. None is copied. **Texts:** all are summarised in the compiler's words.

## Gaps

- **The 2024 census report was not read.** Volume 1 and the Buganda profile are over the fetch size limit; the figures come from a news report (uga-1). The 2014 census report opened but its text could not be decoded and is not cited.
- **The dwelling-type and unburnt-brick shares are unweighted sample counts** (uga-4 to uga-6), not population estimates.
- **No regional statistics:** thatch by sub-region is known only for Gulu about 2010.
- **Plaster against bare brick, roof form, pitch, colours, windows:** judgement throughout. No statistics exist and no photograph was viewed. **Storeys and building age:** not counted in anything read. `eras` is empty in every row.
- **Non-residential buildings:** no counts by type and no descriptions. The shop, office and industrial rows are nearly empty.
- **Round huts** have no roof form in the vocabulary; `pyramid` stands in. Mud on poles and sun-dried brick are both entered as `adobe`.
- **Refused or failed:** the Daily Monitor (403, two articles, not retried); a New Vision article on house styles (text cut off); a seismic-risk paper on Uganda's building stock (publisher page 503, repository PDF not decodable); the UDHS 2022 report and the 2014 housing monograph (over the size limit).
