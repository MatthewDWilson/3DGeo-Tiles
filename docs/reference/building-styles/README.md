# Regional building styles: survey

What ordinary buildings look like, by country and region: houses, terraces, apartment blocks, shops, offices, industrial sheds and farm buildings. 3DGeo-Tiles reconstructs building shapes from footprints and LiDAR; the *look* (roof and wall materials and colours, windows, proportions) comes from a style. This survey is the evidence for regional styles and style packs (ADR 0114).

**Status:** desk research by software agents, December 2026. A person has not yet checked it. Shares are estimates unless a row says `measured` or `statistics`. Corrections from people who know a place are welcome: open an issue titled `Building styles: <ISO3>` with a source.

## Files

| File | Contents |
|---|---|
| `<ISO3>.md` | One page per country: its regions, each building class per region, the evidence and the gaps. |
| `tables/regions.csv` | One row per region. |
| `tables/classes.csv` | One row per region and building class. |
| `tables/sources.csv` | Every source used: literature, statistics, datasets and reference photographs, with licences. |
| `FINDINGS.md` | What the workstream found, the limits of its evidence and of what renders today, and the open items for the end-of-work review. |
| `measured.md` | Counts, heights, footprints, roof forms and roof colours measured from our own built sites, per archetype. |
| `tables/<ISO3>-regions.csv`, `-classes.csv`, `-sources.csv` | The per-country files the three tables above are joined from. |

## Method

### Regions

A region is the largest area inside one country where ordinary buildings look alike. Split a country only where the look differs enough to see from the street: roof form or material, wall material, colour. Typical causes are climate, the local building material, history and planning rules. Most countries need 2–8 regions; small uniform countries need one.

- **Id:** `<iso3>-<kebab-name>`, lower case, for example `usa-southwest` or `nzl-canterbury`.
- **Extent:** ISO 3166-2 codes of the first-level units it covers. Where a boundary cuts a unit, list the unit in the region holding most of its buildings and say so in the note.
- **Every part of the country belongs to exactly one region.**

### Building classes

| Class | Meaning | Archetypes in the style schema |
|---|---|---|
| `detached_house` | A house standing alone, including semi-detached pairs | `detached_house` |
| `terrace_row` | Houses sharing side walls: terraces, row houses, townhouses | `attached_house` |
| `apartment` | Multi-dwelling blocks of three storeys or more | `apartment_block` |
| `shop_commercial` | Shops, high-street buildings, retail sheds, shopping centres | `shop_office_lowrise` |
| `office` | Office buildings from mid-rise to towers | `commercial_midrise`, `tower` |
| `industrial` | Factories, warehouses, workshops | `industrial_shed` |
| `rural_farm` | Farmhouses, barns and other farm buildings | `farm_building` |

Describe the **existing stock**, weighted by how many buildings there are, not what is built today and not the famous or picturesque. Where two eras look different and both are common, give both in the page and the mix in the table.

### What is recorded per region and class

Columns of `classes.csv`. Lists use `;` between items and `:` before a share, for example `gable:0.55;hip:0.35;flat:0.10`. Shares in one cell sum to 1. Leave a cell empty when there is no evidence; do not guess to fill the table.

| Column | Content |
|---|---|
| `region_id`, `class` | As above. |
| `stock_share` | Rough share of the region's buildings in this class (0–1); empty if unknown. |
| `roof_forms` | Shares of: `flat`, `flat_parapet`, `shed`, `gable`, `hip`, `half_hip`, `gambrel`, `mansard`, `pyramid`, `sawtooth`, `barrel`, `complex`. |
| `roof_pitch_deg` | Typical pitch of the pitched roofs, `min-max`. |
| `roof_materials` | Shares of: `corrugated_metal`, `standing_seam_metal`, `pressed_metal_tile`, `concrete_tile`, `clay_tile`, `slate`, `stone_slab`, `asphalt_shingle`, `wood_shingle`, `fibre_cement`, `membrane`, `gravel`, `thatch`, `green`, `concrete_slab`, `earth`, `paved_terrace`. |
| `roof_colours` | Up to 6 typical colours as `#rrggbb:share`. |
| `wall_materials` | Shares of: `timber_weatherboard`, `vinyl_siding`, `fibre_cement_sheet`, `brick`, `render` (plaster, stucco), `stone`, `concrete`, `concrete_block`, `precast_panel`, `metal_cladding`, `glass_curtain`, `timber_frame_infill`, `timber_log`, `adobe`, `tile_hung`, `shingle`, `tile_faced`, `slate_hung`, `rammed_earth`, `cob`, `metal_siding`, `brick_veneer` (`brick` is solid brick). |
| `wall_colours` | Up to 8 typical colours as `#rrggbb:share`. |
| `window_wall_ratio` | Glazed share of the street facade, `min-max`. |
| `window_shape` | `portrait`, `square`, `landscape`, `ribbon` or `curtain`. |
| `window_rhythm` | Windows per bay and bay width, in words: for example `1 per 3.0 m bay, regular`. |
| `shutters` | Share of buildings with external shutters or roller blinds (0–1); the note says `roller` or `hinged`. |
| `balconies` | Share of buildings with balconies or verandas on the street side (0–1), and the kind in the page. |
| `eaves_m` | Typical eaves overhang, `min-max` in metres. |
| `storeys` | `min-max` and the commonest, as `1-2 (1)`. |
| `storey_height_m` | Typical floor-to-floor height. |
| `footprint_m2` | Typical footprint, `min-max`. |
| `eras` | Main building periods with shares, for example `pre-1945:0.2;1945-1980:0.4;post-1980:0.4`. |
| `evidence` | Strongest kind of evidence behind the row: `measured` (our products), `statistics` (census or official building statistics), `literature`, `photos` or `judgement`. |
| `confidence` | `low`, `medium` or `high`. `high` needs statistics or measurement for the shares. |
| `source_ids` | Ids from `sources.csv`, separated by `;`. |
| `note` | Anything that qualifies the row. |
| `stock_basis` | What `stock_share` counts: `dwellings` (preferred), `buildings`, `households` or `floor_area`; empty when unknown (ADR 0130). |
| `evidence_detail` | Evidence per group of columns, as `group=evidence;...`. Groups: `storeys`, `eras`, `walls`, `roofs`, `colours`, `windows`, `sizes`; terms as in `evidence`. Leave out a group the note says nothing about (ADR 0130). |
| `wall_basis` | What `wall_materials` records: `finish` (what the eye sees) or `structure` (what statistics count); empty when unknown (ADR 0130). |

Columns of `regions.csv`: `region_id`, `iso3`, `name`, `units` (ISO 3166-2 codes separated by `;`), `climate` (Köppen–Geiger classes), `distinct_because` (one sentence), `example_places`, `built_sites` (3DGeo-Tiles sites inside it, if any), `confidence`, `source_ids`, `note`.

Columns of `sources.csv`: `source_id` (`<iso3>-<n>`), `iso3`, `kind` (`statistics`, `literature`, `dataset`, `photo`, `product`), `title`, `author_or_publisher`, `year`, `url`, `licence`, `accessed` (date), `used_for`.

### Evidence, in order of weight

1. **Our own products** where a site is built: roof-form shares from roofer's plane counts and roof colours measured in the orthophoto (`scripts/catalogue/building_stats.py`, [buildings catalogue](../../catalogue/buildings.md)). These are `measured`, but for one site, not the region.
2. **Official statistics:** censuses and building registers that record wall or roof material, dwelling type, storeys or construction year.
3. **Literature:** building-typology studies (for example TABULA/EPISCOPE for Europe), national housing surveys, architectural histories, design guides and building codes.
4. **Photographs, as reference only:** Wikimedia Commons categories and similar. They show what a type looks like; they do not give shares. Record each photograph's page URL, author and licence in `sources.csv`. **No photograph is copied into the repository or shipped**, whatever its licence; the survey links to it.
5. **Judgement** of the compiler, marked as such.

Colours are given as hex values so that styles can use them. Unless measured from a product they are the compiler's reading of photographs and descriptions, and the row's evidence says so.

### Rules for compilers

- Cite only pages you opened. No URL from memory.
- Never copy text or images from a source; summarise in your own words.
- Say what is not known. An empty cell is better than an invented number.
- Record the licence of every photograph and dataset. Share-alike and non-commercial material may be cited as reference, never shipped.

## Country pages

Each `<ISO3>.md` has: a one-paragraph summary; the regions table with why each is distinct; one section per region with a short description of each class (form, materials, colours, windows, proportions, eras); the measured evidence from our own sites where there is any; sources; and a list of gaps.

## The first pass (23 December 2026)

Ten pilot countries, 71 regions, 497 region-and-class rows and 521 sources. Each page was compiled by desk research in one sitting and has **not been checked by a person**. Read every share as a starting value.

| Country | Regions | Rows | Medium confidence | Low confidence | Rows resting on statistics or measurement | Sources |
|---|---|---|---|---|---|---|
| [Australia](AUS.md) | 8 | 56 | 12 | 44 | 21 | 54 |
| [Brazil](BRA.md) | 6 | 42 | 6 | 36 | 6 | 43 |
| [Canada](CAN.md) | 6 | 42 | 4 | 38 | 0 | 45 |
| [Switzerland](CHE.md) | 7 | 49 | 6 | 43 | 14 | 55 |
| [Germany](DEU.md) | 7 | 49 | 3 | 46 | 3 | 44 |
| [Spain](ESP.md) | 8 | 56 | 8 | 48 | 24 | 45 |
| [United Kingdom](GBR.md) | 8 | 56 | 17 | 39 | 24 | 69 |
| [Luxembourg](LUX.md) | 3 | 21 | 5 | 16 | 10 | 42 |
| [New Zealand](NZL.md) | 6 | 42 | 9 | 33 | 11 | 53 |
| [United States](USA.md) | 12 | 84 | 41 | 43 | 60 | 71 |

- **No row has high confidence.** 111 rows are medium and 386 are low.
- **What is well founded:** dwelling type, storeys and building age, where a census or a national survey gives them by region. Wall and roof material of houses is well founded in the United States, Brazil, Christchurch and (nationally) England, New Zealand and Australia.
- **What is judgement almost everywhere:** roof-form shares, the split between roof materials, every colour, windows, eaves, and the shop, office, industrial and farm classes. No country publishes statistics on them.
- **Photographs** were of little use: Wikimedia Commons rate-limited the searches, so most pages cite ten or so photographs at most, and some compilers could read only a photograph's page, not the image. Such rows say so.
- **Our own sites** contribute roof colours (Christchurch, Zurich, Luxembourg) and roof-plane counts. Plane counts cannot tell a hip from a gable, so they guide the roof-form shares and do not set them.

### Method questions the first pass raised: answered

The eight questions are answered in [ADR 0130](../../decisions/0130-survey-method-answers.md) (27 December 2026):

1. **`stock_share`:** kept as the source gives it. A new column, `stock_basis`, names the denominator: `dwellings` is preferred, then `buildings`, `households` or `floor_area`.
2. **Evidence per group:** a new column, `evidence_detail`, gives the evidence for each group of columns (`storeys=statistics;colours=photos`). `evidence` stays as the strongest evidence behind the row.
3. **Low blocks of flats** (plexes, two-flats, four-in-a-block, garden flats) go in `terrace_row`, and mobile homes in `detached_house`. Informal housing is a look of the class whose form it has. No class is added.
4. **Shops under flats:** `apartment` when there are two or more storeys of flats above the shop, otherwise `shop_commercial`. Older rows are not reclassified.
5. **Vocabulary:** the terms are added to the column table above (`flat_parapet`, `earth`, `paved_terrace`, `tile_faced`, `slate_hung`, `rammed_earth`, `cob`, `metal_siding`, `brick_veneer`, and `roller` or `hinged` shutters).
6. **Era bins** stay national, because eras are descriptive.
7. **Belts across units** stay in words in the region's note.
8. **Wall look against structure:** a new column, `wall_basis`, says whether `wall_materials` is the `finish` or the `structure`. Packs need the finish.

The three new columns were then filled row by row from what each note says, and a silent note leaves the cell empty. Of 1,498 class rows, 1,170 have `evidence_detail`, 296 a `stock_basis` and 171 a `wall_basis`. 72 shares stay without a basis because the notes do not name one; most are Brazil's and the United States' house rows.

### Joining and checking

`scripts/catalogue/building_styles_join.py` writes `tables/regions.csv`, `tables/classes.csv` and `tables/sources.csv` from the per-country files and checks the rules above (headers, seven classes per region, share lists that sum to 1, colours, source ids). A unit test runs the same check.

## Country-wide surveys (25 December 2026)

The owner asked for country-wide style packs for as many countries as possible, each backed by a survey (hub #41, 2026-12-23). For these countries the survey treats **the whole country as one region**, `<iso3>-country`, with `units` left empty: one row per building class, seven rows a country. This is an exception to the region rule above, made to get a first pack for every country. Each page lists the regions the country would need.

128 countries, 896 rows and 3,001 sources, of which 658 are statistics. With the ten pilot countries, every country with a style pack now has a survey. Each page was compiled by desk research in one sitting, through web search and page reading only, and has **not been checked by a person**.

| Country | Medium-confidence rows (of 7) | Rows resting on statistics | Sources | Statistics among them | Pack confidence |
|---|---|---|---|---|---|
| [Afghanistan](AFG.md) | 1 | 3 | 20 | 3 | low |
| [Albania](ALB.md) | 2 | 6 | 24 | 4 | medium |
| [Algeria](DZA.md) | 1 | 3 | 28 | 7 | low |
| [Angola](AGO.md) | 0 | 3 | 16 | 6 | low |
| [Argentina](ARG.md) | 1 | 2 | 25 | 4 | low |
| [Armenia](ARM.md) | 1 | 3 | 33 | 3 | low |
| [Austria](AUT.md) | 2 | 5 | 21 | 3 | low |
| [Azerbaijan](AZE.md) | 0 | 2 | 25 | 2 | low |
| [Bangladesh](BGD.md) | 2 | 2 | 28 | 2 | low |
| [Belarus](BLR.md) | 1 | 2 | 22 | 3 | low |
| [Belgium](BEL.md) | 3 | 3 | 24 | 6 | medium |
| [Bolivia](BOL.md) | 1 | 4 | 22 | 4 | low |
| [Bosnia and Herzegovina](BIH.md) | 1 | 2 | 22 | 3 | low |
| [Botswana](BWA.md) | 1 | 4 | 15 | 5 | low |
| [Bulgaria](BGR.md) | 1 | 2 | 23 | 6 | low |
| [Burkina Faso](BFA.md) | 3 | 4 | 13 | 2 | low |
| [Cambodia](KHM.md) | 1 | 2 | 17 | 3 | low |
| [Cameroon](CMR.md) | 3 | 4 | 14 | 3 | low |
| [Chile](CHL.md) | 2 | 3 | 22 | 6 | low |
| [China](CHN.md) | 3 | 3 | 31 | 10 | medium |
| [Colombia](COL.md) | 0 | 3 | 21 | 6 | low |
| [Costa Rica](CRI.md) | 2 | 4 | 25 | 8 | low |
| [Croatia](HRV.md) | 0 | 4 | 27 | 5 | low |
| [Cuba](CUB.md) | 0 | 2 | 24 | 3 | low |
| [Cyprus](CYP.md) | 0 | 3 | 16 | 6 | low |
| [Czechia](CZE.md) | 2 | 2 | 28 | 8 | medium |
| [Côte d'Ivoire](CIV.md) | 2 | 4 | 28 | 4 | low |
| [Democratic Republic of the Congo](COD.md) | 3 | 4 | 13 | 2 | low |
| [Denmark](DNK.md) | 1 | 3 | 24 | 3 | low |
| [Dominican Republic](DOM.md) | 2 | 4 | 29 | 8 | low |
| [Ecuador](ECU.md) | 1 | 2 | 21 | 4 | low |
| [Egypt](EGY.md) | 0 | 1 | 30 | 6 | low |
| [El Salvador](SLV.md) | 1 | 3 | 16 | 3 | low |
| [Estonia](EST.md) | 2 | 2 | 30 | 7 | low |
| [Ethiopia](ETH.md) | 1 | 3 | 24 | 6 | low |
| [Fiji](FJI.md) | 2 | 2 | 22 | 4 | low |
| [Finland](FIN.md) | 3 | 6 | 34 | 9 | medium |
| [France](FRA.md) | 2 | 2 | 34 | 8 | medium |
| [Georgia](GEO.md) | 1 | 2 | 26 | 5 | low |
| [Ghana](GHA.md) | 2 | 5 | 21 | 2 | low |
| [Greece](GRC.md) | 2 | 5 | 28 | 11 | medium |
| [Guatemala](GTM.md) | 1 | 2 | 31 | 6 | low |
| [Haiti](HTI.md) | 0 | 0 | 21 | 1 | low |
| [Honduras](HND.md) | 1 | 3 | 24 | 4 | low |
| [Hungary](HUN.md) | 2 | 2 | 25 | 3 | medium |
| [Iceland](ISL.md) | 2 | 2 | 31 | 8 | medium |
| [India](IND.md) | 1 | 4 | 28 | 3 | low |
| [Indonesia](IDN.md) | 1 | 2 | 25 | 8 | low |
| [Iran](IRN.md) | 0 | 3 | 27 | 3 | low |
| [Iraq](IRQ.md) | 0 | 3 | 21 | 9 | low |
| [Ireland](IRL.md) | 1 | 3 | 26 | 7 | low |
| [Israel](ISR.md) | 1 | 3 | 28 | 8 | low |
| [Italy](ITA.md) | 0 | 3 | 28 | 5 | low |
| [Jamaica](JAM.md) | 1 | 3 | 35 | 9 | low |
| [Japan](JPN.md) | 2 | 3 | 30 | 8 | medium |
| [Jordan](JOR.md) | 2 | 2 | 19 | 6 | medium |
| [Kazakhstan](KAZ.md) | 2 | 4 | 25 | 7 | medium |
| [Kenya](KEN.md) | 1 | 3 | 30 | 12 | low |
| [Kuwait](KWT.md) | 0 | 5 | 17 | 7 | low |
| [Kyrgyzstan](KGZ.md) | 2 | 3 | 34 | 5 | low |
| [Laos](LAO.md) | 1 | 2 | 15 | 3 | low |
| [Latvia](LVA.md) | 2 | 6 | 30 | 7 | medium |
| [Lebanon](LBN.md) | 0 | 1 | 17 | 1 | low |
| [Libya](LBY.md) | 0 | 0 | 15 | 0 | low |
| [Lithuania](LTU.md) | 1 | 4 | 31 | 3 | low |
| [Madagascar](MDG.md) | 1 | 4 | 14 | 4 | low |
| [Malawi](MWI.md) | 1 | 2 | 14 | 5 | low |
| [Malaysia](MYS.md) | 3 | 3 | 24 | 9 | medium |
| [Mali](MLI.md) | 3 | 4 | 18 | 2 | medium |
| [Malta](MLT.md) | 0 | 3 | 15 | 4 | low |
| [Mexico](MEX.md) | 1 | 3 | 20 | 4 | low |
| [Moldova](MDA.md) | 2 | 3 | 14 | 6 | low |
| [Mongolia](MNG.md) | 1 | 3 | 15 | 8 | low |
| [Montenegro](MNE.md) | 1 | 3 | 31 | 6 | low |
| [Morocco](MAR.md) | 2 | 4 | 28 | 8 | low |
| [Mozambique](MOZ.md) | 1 | 2 | 16 | 2 | low |
| [Myanmar](MMR.md) | 1 | 3 | 17 | 4 | low |
| [Namibia](NAM.md) | 1 | 3 | 17 | 9 | low |
| [Nepal](NPL.md) | 1 | 1 | 23 | 5 | low |
| [Netherlands](NLD.md) | 3 | 3 | 31 | 6 | medium |
| [Nicaragua](NIC.md) | 2 | 3 | 19 | 3 | low |
| [Nigeria](NGA.md) | 1 | 4 | 30 | 9 | low |
| [North Macedonia](MKD.md) | 0 | 0 | 34 | 9 | low |
| [Norway](NOR.md) | 3 | 4 | 36 | 6 | medium |
| [Oman](OMN.md) | 1 | 3 | 16 | 3 | low |
| [Pakistan](PAK.md) | 1 | 2 | 31 | 3 | low |
| [Panama](PAN.md) | 2 | 4 | 26 | 5 | low |
| [Papua New Guinea](PNG.md) | 0 | 2 | 31 | 10 | low |
| [Paraguay](PRY.md) | 1 | 3 | 17 | 5 | low |
| [Peru](PER.md) | 3 | 4 | 23 | 2 | low |
| [Philippines](PHL.md) | 1 | 3 | 27 | 1 | low |
| [Poland](POL.md) | 2 | 2 | 25 | 4 | low |
| [Portugal](PRT.md) | 2 | 3 | 26 | 8 | medium |
| [Qatar](QAT.md) | 0 | 4 | 26 | 7 | low |
| [Romania](ROU.md) | 2 | 2 | 37 | 2 | low |
| [Russia](RUS.md) | 0 | 0 | 29 | 1 | low |
| [Rwanda](RWA.md) | 2 | 3 | 23 | 3 | low |
| [Samoa](WSM.md) | 2 | 2 | 15 | 4 | low |
| [Saudi Arabia](SAU.md) | 0 | 2 | 23 | 3 | low |
| [Senegal](SEN.md) | 2 | 4 | 21 | 3 | low |
| [Serbia](SRB.md) | 1 | 2 | 25 | 5 | low |
| [Singapore](SGP.md) | 1 | 3 | 32 | 7 | low |
| [Slovakia](SVK.md) | 2 | 2 | 24 | 7 | medium |
| [Slovenia](SVN.md) | 2 | 2 | 21 | 7 | medium |
| [Solomon Islands](SLB.md) | 2 | 4 | 15 | 3 | low |
| [South Africa](ZAF.md) | 1 | 2 | 30 | 10 | low |
| [South Korea](KOR.md) | 2 | 4 | 21 | 8 | low |
| [Sri Lanka](LKA.md) | 1 | 4 | 22 | 4 | medium |
| [Sudan](SDN.md) | 1 | 3 | 14 | 4 | low |
| [Sweden](SWE.md) | 2 | 3 | 18 | 5 | medium |
| [Taiwan](TWN.md) | 0 | 0 | 26 | 3 | low |
| [Tajikistan](TJK.md) | 0 | 2 | 16 | 5 | low |
| [Tanzania](TZA.md) | 2 | 7 | 23 | 4 | low |
| [Thailand](THA.md) | 1 | 4 | 31 | 5 | low |
| [Tonga](TON.md) | 2 | 4 | 15 | 4 | low |
| [Tunisia](TUN.md) | 2 | 3 | 24 | 5 | medium |
| [Türkiye](TUR.md) | 2 | 2 | 20 | 1 | low |
| [Uganda](UGA.md) | 1 | 3 | 28 | 7 | low |
| [Ukraine](UKR.md) | 1 | 2 | 20 | 3 | low |
| [United Arab Emirates](ARE.md) | 0 | 5 | 26 | 9 | low |
| [Uruguay](URY.md) | 2 | 3 | 27 | 8 | medium |
| [Uzbekistan](UZB.md) | 2 | 3 | 18 | 7 | medium |
| [Vanuatu](VUT.md) | 1 | 3 | 15 | 6 | low |
| [Venezuela](VEN.md) | 1 | 2 | 26 | 7 | low |
| [Vietnam](VNM.md) | 1 | 2 | 25 | 4 | low |
| [Yemen](YEM.md) | 0 | 0 | 16 | 1 | low |
| [Zambia](ZMB.md) | 1 | 3 | 17 | 6 | low |
| [Zimbabwe](ZWE.md) | 1 | 3 | 15 | 4 | low |

- **No row has high confidence.** 167 rows are medium and 729 are low. 25 packs are medium and 103 are low.
- **What the surveys changed in the packs:** mostly the weights between looks. The drafts, written from general knowledge, gave too much weight to recent houses, two-storey houses and large panel blocks; censuses by building period, storeys, and wall and roof material corrected that.
- **No photograph was viewed.** The page reader returns a page's text, not its images, so photograph sources record the page, author and licence only. Every colour, window and roof-form share is still judgement.
- **Fewer than 15 sources:** a few countries surveyed last (Burkina Faso, Cameroon, DR Congo, Madagascar, Malawi, Sudan, Moldova) have 13 or 14; their pages say what could not be reached.
- **Shop, office and industrial rows** are mostly empty: almost no source describes ordinary commercial buildings.
- **Statistics read at second hand:** where a statistics office refused the request, figures were taken from a report of them (press or a secondary paper), and the row says so. Some tables are unweighted sample counts from survey catalogues, marked in the notes.
- **Sources read by script:** for ten countries (China, Taiwan, India, Bangladesh, Indonesia, Malaysia, Singapore, Nepal, Japan, South Korea) the compiler read some sources with its own script while the web tools were at their usage limit. That was outside the method; the rule was then tightened. The owner chose to keep those sources (hub #41, 2026-12-25), and each of those pages ends with a note saying which they are.
- **Confidence set by the styles agent:** the packs of Denmark, Chile, the Philippines, Türkiye, Algeria and Moldova were lowered from medium to low when staged; each note says why.

## Regional surveys for China and India (27 December 2026)

The owner approved regional packs for **China and India only** (hub #41, 26 December 2026). Every other country stays at country level. Each regional survey keeps the country survey's sources and ids and adds its own, and its region rows join the country's tables beside the `<iso3>-country` row, which stays.

- **China:** [CHN-REGIONAL.md](CHN-REGIONAL.md), seven regions: north-east, north, north-west, Yangtze, south coast, south-west and Tibet.
  - Tibet was split from the south-west because its flat-roofed stone and earth houses differ from the street.
  - The regions rest on the 2010 census by province (storeys, structure, period built) and the 2016 agricultural census by macro-region. Roofs, colours and windows are judgement.
  - Taiwan keeps `twn-country`.
- **India:** [IND-REGIONAL.md](IND-REGIONAL.md), eight regions: Himalaya, north, Ganges plain, east, north-east, west, centre and south.
  - The hill states were split from the north. Goa joins the south, because its tiled roofs and laterite walls follow the Kerala pattern.
  - No new state table could be read: the census sites did not answer. So the regions rest on the census 2011 state shares and the 2008-09 dwelling shares the country survey had recorded. 52 of the 56 rows are low confidence.
