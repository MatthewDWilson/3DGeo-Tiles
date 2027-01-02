# Luxembourg (LUX): ordinary building styles

Luxembourg is small and its ordinary buildings are alike across the country: solid masonry walls under mineral render, in off-white, cream and ochre, with stone or rendered window surrounds, and steep two-pitch roofs in dark slate. Communal building rules from the north, the south, the Moselle and the capital all prescribe this look, so it is also what new buildings in old quarters copy. What changes from place to place is the mix of building types more than the materials. The capital is mostly flats and offices. The steel towns of the south are rows of town houses, with red brick beside the render. The rest is villages of detached houses and long farmhouses. The 2011 census counted 130,091 inhabited residential buildings: 83.5% were single-family houses and 12.5% apartment buildings. Shares of materials and colours below are the compiler's estimates from rules and photographs, not statistics.

**Status:** desk research by a software agent, 23 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/LUX-regions.csv`](tables/LUX-regions.csv), [`tables/LUX-classes.csv`](tables/LUX-classes.csv), [`tables/LUX-sources.csv`](tables/LUX-sources.csv). Source ids such as `lux-3` refer to the last file and to the [sources](#sources) table.

## Regions

| Region | Cantons (ISO 3166-2) | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `lux-capital`: Luxembourg City and its canton | LU-LU | Dense capital. Apartment blocks and rendered, slate-roofed terraces; the glass and stone offices of Kirchberg. | Luxembourg City | medium |
| `lux-minett`: Minett (Red Lands) industrial south | LU-ES | Steel towns grown from villages after 1870. Long rows of town and workers' houses, red brick with stone dressings beside render, mansard roofs. | none | low |
| `lux-gutland-eislek`: Gutland, Moselle and Éislek villages and small towns | LU-CA, LU-CL, LU-DI, LU-EC, LU-GR, LU-ME, LU-RD, LU-RM, LU-VD, LU-WI | Villages of rendered stone houses under slate gable or half-hipped roofs; long farmhouses; detached houses in the majority. | none | medium |

How the split was decided:

- **Three regions, not four.** The brief candidates were the capital, the Minett, the Éislek (Oesling) and the Gutland with the Moselle.
- **The Éislek and the Gutland are kept together.**
  - They differ in stone (schist and quartzite in the north, sandstone in the centre and south; lux-23, lux-25) and in climate (the north is cooler and wetter; lux-23, lux-24).
  - But an Éislek commune (Troisvierges, lux-10), the heritage institute's model text (lux-8) and a Minett commune (Kayl, lux-11) prescribe the same things: mineral render and black or anthracite slate. The walls are rendered, so the stone underneath is seldom seen.
  - The three farmhouse photographs read, two from the Éislek and one from the western Gutland (lux-29, lux-30, lux-31), show the same house.
  - The Moselle differs a little: Grevenmacher also allows red, brown or anthracite tile and pre-weathered zinc (lux-12).
  - A later split into Éislek and Gutland-Moselle is the obvious candidate if a site is built there.
- **The Minett is separate.** Exposed red brick with stone dressings appears in two of the three Esch photographs read (lux-34, lux-35); it is absent from the rural photographs and forbidden or exceptional in the rural rules (lux-8, lux-12). The building mix also differs: 74% of dwellings completed in the canton in 1992–2012 were flats (lux-4).
- **The capital is separate** for its mix (90% of dwellings completed in the city in 1992–2012 were flats, lux-4) and for Kirchberg's office district (lux-21, lux-38).
- **Boundaries cut two cantons.** Canton Luxembourg holds suburban communes and a few villages; canton Esch holds Gutland villages in its north (lux-22). Both stay with the region that has most of the canton's buildings.
- **Climate:** `Cfb` for all three. No source opened states a Köppen class; this is the compiler's reading of the temperatures and rainfall in lux-24.

## National statistics

Inhabited residential buildings, census of 1 February 2011 (lux-3). These are national; no regional split of the stock was found.

| Building type | Buildings | Share | Survey class |
|---|---:|---:|---|
| Detached single-family house | 49,321 | 37.9% | `detached_house` |
| Semi-detached house | 32,586 | 25.0% | `detached_house` |
| Terraced house | 26,775 | 20.6% | `terrace_row` |
| Single house, kind not given | 1,968 | 1.5% | – |
| Farm | 2,509 | 1.9% | `rural_farm` |
| Apartment building, residential only | 10,927 | 8.4% | `apartment` |
| Apartment building with business use | 5,340 | 4.1% | `apartment`, `shop_commercial` |
| Other (homes, hostels, hotels and so on) | 665 | 0.5% | – |
| **All** | **130,091** | **100%** | |

Period of construction by type (lux-3):

| Period | All | Detached | Semi-detached | Terraced | Apartment building |
|---|---:|---:|---:|---:|---:|
| before 1919 | 13.6% | 9.0% | 13.8% | 18.3% | 7.0% |
| 1919–1945 | 15.1% | 5.9% | 16.7% | 30.3% | 11.5% |
| 1946–1960 | 13.5% | 8.4% | 16.3% | 19.3% | 14.4% |
| 1961–1970 | 9.7% | 10.0% | 10.5% | 8.5% | 11.6% |
| 1971–1980 | 12.9% | 18.0% | 11.8% | 7.4% | 11.3% |
| 1981–1990 | 11.1% | 18.0% | 8.5% | 4.5% | 7.8% |
| 1991–2000 | 12.5% | 19.0% | 9.6% | 4.8% | 15.3% |
| 2001–2010 | 11.5% | 11.7% | 12.8% | 6.7% | 21.2% |

- **What the eras say:** terraces are old (half are from before 1946), detached houses are mostly from 1971–2000, and apartment buildings are the newest type.
- **Use in the tables:** the `eras` cells collapse these to three bands. They are the national figures for each type, repeated in every region, and they stop at 2010.
- **Why `stock_share` is empty everywhere:** the census covers residential buildings only and gives no regional split. No count of shops, offices or industrial buildings was found.

Dwellings completed 1992–2012 by canton (lux-4). This is new building, not the stock, but it shows the regional mix:

| Area | Region | Dwellings | Houses | Flats | Dwellings per apartment building |
|---|---|---:|---:|---:|---:|
| Luxembourg City | `lux-capital` | 8,658 | 9.8% | 90.2% | 10.5 |
| Rest of canton Luxembourg | `lux-capital` | 7,926 | 37.3% | 62.7% | 6.5 |
| Canton Esch-sur-Alzette | `lux-minett` | 15,446 | 26.0% | 74.0% | 8.1 |
| The ten other cantons | `lux-gutland-eislek` | 23,399 | 54.7% | 45.3% | 5.0–7.9 |

- **Other figures from lux-4:**
  - Houses were 73% of completed dwellings in canton Redange, 63% in Vianden, 62% in Wiltz and 61% in Grevenmacher.
  - The share of detached houses among new single-family houses fell from 68.3% in 1998 to 40.6% in 2012.
  - A new house had 163 m² of living area in 1992 and 193 m² in 2012; a new flat 76 m² and 88 m².
  - Apartment buildings grew from about 6 dwellings each before 1990 to 7.8 after.
- **Since 2011:** the share of houses in the housing stock has kept falling (lux-6), and houses still dominate in the least populated communes (lux-7). The 2021 report itself could not be fetched.

## The common pattern

These points hold in all three regions and are not repeated below.

- **Walls:** solid masonry, rendered.
  - Old houses are rubble stone under lime render; the sand gives the render its colour (lux-9, lux-14).
  - The energy-certificate typology treats the stock as solid construction (masonry, concrete) with timber pitched roofs in every age band (lux-20).
  - Rules require mineral render in one colour and forbid bare block, brick or stone, and shiny claddings (lux-8, lux-10).
- **Surrounds:** windows and doors are framed in dressed stone or in smooth render raised 1–2 cm, 12–15 cm wide (lux-10). The stone is Luxembourg sandstone (grey-beige), bluestone, or the red sandstone of the west (lux-9, lux-10, lux-18).
- **Wall colours:** off-white, cream, ochre, beige and warm and cool greys.
  - Grevenmacher lists its permitted render colours as NCS codes in seven groups: off-white, ochre, beige, green, warm grey, cool grey and stone (lux-12).
  - The hex values in the tables are the compiler's conversion of typical codes from that list, checked against photographs. They are `judgement`.
- **Roofs:** two pitches of 30–42° in the model text (lux-8), up to 45° in Kayl and Luxembourg City (lux-11, lux-13).
  - Eaves are tight: at most 0.15 m at the eaves and 0.05 m at the verge in the model text (lux-8). Post-war houses have more.
  - Mansards are allowed in the towns (lux-11, lux-13) and are common on town houses of 1900–1930 (lux-33, lux-34).
  - Dormers are small and slate-clad or zinc-clad (lux-12, lux-29).
- **Roof materials:** natural slate, or artificial (fibre-cement) slate that looks the same, in black or anthracite and not shiny (lux-8, lux-10, lux-11).
  - Luxembourg City asks for natural slate or a patinated metal in its protected sectors (lux-13).
  - Clay tile is allowed where it is the historic covering (lux-8), dark brown tile in one Kayl street (lux-11), and red, brown or anthracite tile at Grevenmacher (lux-12).
  - The shares of natural slate, fibre-cement slate and tile in the tables are `judgement`. The two slates cannot be told apart in photographs.
- **Roof colours:** dark blue-grey to anthracite; some red-brown and dark brown tile. Hex values are read from photographs, except in `lux-capital` (see [Measured evidence](#measured-evidence)).
- **Windows:** portrait, in regular axes. Roller blinds are near universal on the houses and flats photographed in the towns (lux-33, lux-34, lux-35); hinged louvred shutters survive on farmhouses (lux-29, lux-30).
- **Storey height:** 2.9–3.0 m is derived from the 2.50 m minimum clear height in Luxembourg City (lux-13) plus a floor. Older town houses are taller; this was not measured.

## `lux-capital`: Luxembourg City and its canton

Canton LU-LU. The city on its plateau and in the valleys, the quarters of 1870–1940 around it (Bonnevoie, Limpertsberg and others), the Kirchberg plateau developed after the war for European institutions and banks (lux-21), and suburban communes.

- **`detached_house`**
  - Mostly in the suburban communes. Villas and houses of 1920–1960 in the city; estates of 1970–2000 outside.
  - One or two storeys and an attic; gable or hip roofs in slate, fibre-cement slate or tile; pale render.
  - New houses in the canton are the largest in the country, about 190 m² (lux-4).
  - No photograph from this canton was read; the suburban street in lux-32 is in the next canton. Low confidence.
- **`terrace_row`**
  - The typical street of the city's older quarters. Two or three storeys, two or three window axes per house, built to the street line.
  - Cream or off-white render, sandstone-coloured surrounds, segment-headed portrait windows, a slate roof with rooflights and small dormers, almost no eaves (lux-36).
  - From the air the quarter is rows and perimeter blocks under dark grey pitched roofs (lux-37).
  - Mansards on some. Roller blinds.
- **`apartment`**
  - The main type: 90% of dwellings completed in the city in 1992–2012, with 10.5 dwellings per building (lux-4).
  - Older blocks are town-house rows of three to five storeys with pitched or mansard slate roofs. Later ones are flat-roofed, often with a set-back top storey, which the rules require to have a flat or low roof (lux-13).
  - No photograph of a post-1960 block was read. Window shape, rhythm and balconies are left empty.
- **`shop_commercial`**
  - Shops on the ground floor of town houses and apartment buildings; sheds with pale flat roofs by the railway (lux-37).
  - No photograph of a shopping street in the capital was read. The row follows the Remich street (lux-40). Low confidence.
- **`office`**
  - Kirchberg: slabs and towers with flat roofs, glass curtain walls and pale stone or precast banding, from about five storeys to towers of twenty or more (lux-21, lux-38).
  - Read from one distant aerial view. Roof materials are judgement. Low confidence.
- **`industrial`**
  - Copies the national pattern: steel-framed sheds in pale metal cladding with low or flat roofs and a flat-roofed office annex (lux-39).
- **`rural_farm`**
  - A few former farms in the villages and old cores. Copies `lux-gutland-eislek`.

## `lux-minett`: Minett (Red Lands) industrial south

Canton LU-ES. Esch-sur-Alzette, Differdange, Dudelange, Pétange, Kayl, Schifflange and Bettembourg along the French border, the most densely settled part of the country (lux-22). The steel industry turned villages into towns between about 1870 and 1930 (lux-15).

- **`detached_house`**
  - Often semi-detached. The steel company built detached and paired houses for its senior staff about 1912, with a cellar, a raised ground floor, an upper floor and an attic (lux-19).
  - Kayl fixes a 33–35° two-pitch roof, 7 m to the eaves and 12 m to the ridge in one house quarter (lux-11).
  - New houses here are among the smallest in the country: 143 m² in Differdange, 151 m² in Pétange (lux-4).
- **`terrace_row`**
  - The typical street. Company colonies and garden-suburb estates met only a small part of the need (lux-15, lux-16); most rows were built privately.
  - Two forms were photographed: cream-rendered rows with decorated panels, round-arched windows in threes and slate mansards with turrets (lux-33); and red brick with pale stone bands, sills and heads (lux-35).
  - Kayl's rules for its workers' quarters describe the plain version: medium-grain render, sandstone or brick mouldings to be kept, black or anthracite slate, and no hinged shutters to be added (lux-11).
  - Nationally 30% of terraced houses date from 1919–1945 (lux-3). The brick share (0.18) is judgement from three photographs.
- **`apartment`**
  - 74% of dwellings completed in the canton in 1992–2012; 15.9 dwellings per building in the commune of Esch in 2008–2012 (lux-4).
  - The one older block photographed has four storeys and a slate mansard, cream render with moulded window heads, French balconies in wrought iron and roller blinds (lux-34). Its new neighbour is in dark grey brick.
  - Recent blocks were not surveyed.
- **`shop_commercial`**
  - Shops under three or four floors of flats on the main shopping street of Esch, with roller shutters on the shopfronts (lux-34).
  - Retail sheds exist but none was looked at.
- **`office`**
  - Belval, a former steelworks site redeveloped since 2002 with a university, public offices and housing (lux-26). No visual evidence was opened. The row is empty.
- **`industrial`**
  - Copies the national pattern. The remaining steelworks halls are far larger and are not described.
- **`rural_farm`**
  - Few. Copies `lux-gutland-eislek`.

## `lux-gutland-eislek`: Gutland, Moselle and Éislek

The ten other cantons: the forested Éislek plateau in the north at 400–560 m (lux-23, lux-24), the farmed Gutland, and the Moselle vineyards in the east.

- **`detached_house`**
  - The majority type. Houses were 43–73% of the dwellings completed in these cantons in 1992–2012 (lux-4).
  - The old village house: two storeys, four or five axes, white or cream render, surrounds in stone or in beige-painted render with keystones, slate roof, sometimes half-hipped (lux-31).
  - The post-war house: one or two storeys, hip or gable roof in dark slate or red-brown tile, pale render, set back behind a hedge (lux-32).
  - Recent houses with flat roofs and timber or zinc cladding are in the tables at a few per cent; this is judgement.
- **`terrace_row`**
  - Village streets where houses and former farmhouses stand wall to wall (lux-14, lux-30), and rows in the small towns.
  - In Remich the town houses are three and four storeys, rendered in cream, yellow, pale blue and red, with sandstone ground floors and surrounds and wrought-iron balconies (lux-40).
- **`apartment`**
  - Small blocks of 5 to 8 dwellings (lux-4), mostly since 1990. Troisvierges requires a two-pitch or a flat roof on main volumes (lux-10).
  - No photograph was read. Low confidence.
- **`shop_commercial`**
  - Ground-floor shops in small-town main streets (lux-40). Retail sheds at town edges were not looked at.
- **`office`**
  - No evidence found. The row is empty.
- **`industrial`**
  - Activity zones: Troisvierges limits buildings to 12 m and pitched roofs to 10–25°, and does not apply its colour rules there (lux-10).
  - Otherwise the national pattern.
- **`rural_farm`**
  - **Form:** dwelling, byre and barn in line under one ridge, the south-west German one-roof house found in eastern and south-eastern Luxembourg (lux-14), or a courtyard farm with a gatehouse (lux-17). Two rooms deep; the model text limits depth to 12 m (lux-8).
  - **Dwelling:** two storeys, four or five axes, a dressed door surround with the date in the lintel (lux-14, lux-18). Dated examples are of 1842 and 1908 (lux-18).
  - **Barn:** an arched gate, small byre windows and loft hatches, all in sandstone surrounds; some brick arches (lux-18, lux-30).
  - **Walls:** rubble stone, rendered at least on the front, in off-white and cream (lux-14); weathered cream with ochre-painted surrounds in lux-30.
  - **Roof:** slate. A half-hipped roof with small dormers is named as typical of Gutland farmhouses (lux-17). Once thatch or shingle, then tile, with slate near the Moselle and in the north (lux-14).
  - **Shutters:** hinged, louvred, dark green or dark brown on two of the three farmhouses photographed (lux-29, lux-30).
  - **Modern farm sheds:** metal roofs are allowed on detached farm volumes (lux-10). They were not surveyed; the 0.20 share of metal roofing is judgement.

## Measured evidence

One site is built: Luxembourg City, in `lux-capital` ([buildings catalogue](../../catalogue/buildings.md), sections 2, 5 and 8; lux-1).

- **Official buildings:** 96.0% of the buildings in the site are the official textured LoD2.2 models of the cadastre administration (BD-L-BATI3D 2023, CC0). They carry the publisher's facade and roof photographs, so the site already shows the real look. No shares were extracted from those textures for this survey.
- **Roof forms**, from the roofer-only product (5,110 buildings reconstructed from LiDAR):

  | flat | stepped flat | shed | gable | hip | pyramid | complex |
  |---:|---:|---:|---:|---:|---:|---:|
  | 3.0% | 0.5% | 1.1% | 4.0% | 9.1% | 2.6% | 79.8% |

  - This is a count of roof planes, not of forms. A gable roof with dormers, a mansard or a rear wing has five planes or more and counts as complex.
  - It fits the description above: a city of dormered and mansarded slate roofs has very few plain two-plane roofs.
  - It does not give gable, mansard or hip shares, and it is not split by class. The `roof_forms` cells for `lux-capital` are therefore judgement, not this table.
  - The flat share (3.5% with stepped flat) is lower than the judgement shares for apartments and offices would suggest. The site is the old city; Kirchberg is outside it or a small part of it. This was not checked.
- **Roof colours**, from the `luxembourg` style (`styles/luxembourg.json`, lux-2): `#92929b` 0.29, `#adafb4` 0.29, `#c7cbd1` 0.24, `#777885` 0.15, `#262530` 0.04.
  - All five are greys. This agrees with slate, zinc and grey flat roofs, and with the near absence of red tile.
  - They are sunlit medians seen from above, so slate reads much paler than the `#3d424b` read from street photographs.
  - They pool all buildings. They are used for the `terrace_row`, `apartment` and `shop_commercial` rows of `lux-capital`, with weights renormalised to sum to 1.
- **Rows marked `measured`:** only the roof colours in those rows are measured. Everything else in them is statistics, rules, photographs or judgement, as each note says.

## Sources

Opened on 23 December 2026. Kinds: product (P), statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LUX-sources.csv`](tables/LUX-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| lux-1 | P | 3DGeo-Tiles buildings catalogue, Luxembourg City site | Roof-form table, official buildings |
| lux-2 | P | Style `luxembourg`, measured roof palette | Roof colours, `lux-capital` |
| lux-3 | S | STATEC, census 2011, first results no. 8 | Buildings by type and period |
| lux-4 | S | STATEC, Regards 30/2014, buildings completed in 2012 | Completions by canton, sizes |
| lux-5 | S | STATEC, Regards 02/2012 | Completions 2006–2009, background |
| lux-6 | S | STATEC, census 2021 no. 13, publication page | Falling share of houses |
| lux-7 | S | STATEC, housing seminar slides 2024 | Headings only |
| lux-8 | L | SSMN (now INPA), model text for protected sectors | Roof pitch, eaves, slate, render |
| lux-9 | L | INPA, built heritage and energy efficiency | Stone, lime render, slate |
| lux-10 | L | Troisvierges, PAP QE written part | Éislek rules; activity zones |
| lux-11 | L | Kayl, PAP QE written part | Minett rules; workers' quarters |
| lux-12 | L | Grevenmacher, PAP QE written part | Moselle rules; NCS colour palette |
| lux-13 | L | Luxembourg City, PAP QE written part | Capital rules; storey height |
| lux-14 | L | Krebs, farmhouse types of Saar-Lor-Lux | Farmhouse form and materials |
| lux-15 | L | Hudemann, workers' settlements in Luxembourg | Minett housing history |
| lux-16 | L | Hudemann, workers' and industrial housing | Background |
| lux-17 | L | COPAC opinion, farm at Bettendorf | Courtyard farm, half-hip roof |
| lux-18 | L | COPAC opinion, farm at Rippweiler | Long farm, surrounds, dates |
| lux-19 | L | COSIMO opinion, 80 rue de Luxembourg, Esch | Company staff houses of 1912 |
| lux-20 | L | Ministry of the Economy, U-value typology 2007 | Construction classes |
| lux-21 | L | Wikipedia, Kirchberg | Office district |
| lux-22 | L | Wikipedia, Red Lands | Extent of the Minett |
| lux-23 | L | Wikipedia (de), Ösling | Éislek cantons, geology |
| lux-24 | L | Wikipedia, Geography of Luxembourg | Regions, climate figures |
| lux-25 | L | Wikipedia (de), Luxemburger Sandstein | Building stone |
| lux-26 | L | Wikipedia, Belval | Redevelopment |
| lux-27 | L | Wikipedia, ISO 3166-2:LU | Canton codes |
| lux-28 | L | Wikipedia, Architecture of Luxembourg | Kirchberg landmarks |
| lux-29 | Ph | Farmhouse, Kautenbach; Jwh; CC BY-SA 3.0 lu | Éislek farmhouse |
| lux-30 | Ph | Farmhouse and barn, Useldange; Jwh; CC BY-SA 3.0 lu | Long farm |
| lux-31 | Ph | House, Hachiville; Cayambe; CC BY-SA 3.0 | Éislek village house |
| lux-32 | Ph | Rue de la Forêt, Capellen; Cayambe; CC BY-SA 4.0 | Post-war detached houses |
| lux-33 | Ph | 36–40 rue Emile Mayrisch, Esch; Zinneke; CC BY-SA 4.0 | Rendered row, mansards |
| lux-34 | Ph | 138 rue de l'Alzette, Esch; Zinneke; CC BY-SA 4.0 | Shop and flats; brick |
| lux-35 | Ph | 50–52 Lëtzebuergerstrooss, Esch; Jwh; CC BY-SA 3.0 lu | Red brick houses |
| lux-36 | Ph | Place du Parc 10–14, Bonnevoie; Cayambe; CC BY-SA 3.0 | Capital terrace |
| lux-37 | Ph | Bonnevoie from the air, 2018; Bdx; CC BY-SA 4.0 | Roofs of a city quarter |
| lux-38 | Ph | Kirchberg from the air, 2014; Bdx; CC BY-SA 4.0 | Offices |
| lux-39 | Ph | Shed and office annex; Cornischong; CC BY-SA 1.0 | Industrial shed |
| lux-40 | Ph | Main street, Remich; Taurus65; CC BY-SA 4.0 | Moselle town street |
| lux-41 | Ph | Commons category, Farmhouses in Luxembourg | Where the farm photographs came from |
| lux-42 | Ph | Commons category, Buildings in Esch-sur-Alzette | Where the Esch photographs came from |

- **Photographs:** twelve were looked at, as reference only. None is copied into the repository. All are share-alike and must not be shipped.
- **How they were read:** each was opened at 960 px. Authors and licences are as returned by the Commons API for each file; the file description pages themselves were not opened.
- **Texts:** all rules, statistics and papers are summarised in the compiler's words. The STATEC, INPA, ministry and commune documents state no licence.

## Gaps

What is not known, and what failed.

- **No regional stock statistics.** Building types and periods are national (2011). The regional mix rests on completions for 1992–2012. `stock_share` is empty in every row.
- **No statistics on roof or wall materials.** The census does not record them. Every material and colour share is judgement from rules and photographs. Rules say what is permitted in old quarters, not what stands on post-war estates.
- **Natural slate against fibre-cement slate against tile:** the split is a guess.
- **Non-residential buildings:** no counts, and little evidence of any kind. The office rows for `lux-minett` and `lux-gutland-eislek` are empty. The industrial rows rest on one commune's rules and two photographs, one of them of unknown location.
- **Post-1960 apartment blocks and post-2000 houses** were not seen in any photograph, although apartment buildings are the newest and fastest-growing type.
- **Photographs are few and not a sample:** twelve, chosen from heritage-minded Commons categories, which favour old and well-kept buildings.
- **Hex colours** are read by eye from photographs or converted by eye from NCS codes. Only the `lux-capital` roof palette is measured.
- **The measured roof-form table** cannot separate gable, mansard and hip roofs, and is not split by class. The official textured buildings were not analysed for facade colours or window ratios; that would be the best next step.
- **Köppen class** is the compiler's, not from a source.
- **The Éislek–Gutland question** was decided on three farmhouse photographs and three sets of communal rules. Someone who knows the villages should check it.
- **Moselle wine villages:** one town street was seen; no village and no winegrower's house.
- **Fetches that failed** (not cited):
  - STATEC census 2021 report no. 13 (PDF over the fetch size limit) and its university-repository copy (certificate error); the STATEC "overview of residents' housing" page (404).
  - INPA inventory volumes for Larochette and Kehlen (over the size limit); the Colmar-Berg inventory (403). The other INPA inventory and restoration volumes found by search were not opened.
  - Luxembourg's long-term renovation strategy on the European Commission site (403); the ministry's energy-perspectives study was not opened. These hold the residential typology by age class.
  - A German Wikipedia page on the Martelange slate quarries (404, the title was a guess).
  - Wikimedia Commons: a direct API client was rate-limited (429) and the file search was busy, so photographs came only from the categories that could be listed.
