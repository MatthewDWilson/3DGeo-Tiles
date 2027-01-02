# United Kingdom (GBR)

Compiled 2026-12-23 by desk research. Method and vocabulary: [README.md](README.md).
Tables: [tables/GBR-regions.csv](tables/GBR-regions.csv), [tables/GBR-classes.csv](tables/GBR-classes.csv), [tables/GBR-sources.csv](tables/GBR-sources.csv).
Source ids such as `gbr-8` refer to rows of the sources table.

## Summary

The United Kingdom has about 28.5 million homes, 84% of them in England (`gbr-8`). It is a country of houses joined to their neighbours: 27% of dwellings are terraced, 25% semi-detached, 18% detached, 9% bungalows and 21% flats (2017, `gbr-8`). The stock is old. One home in five was built before 1919, and only 17% since 1990 (`gbr-8`). Almost everything is masonry: in England 71% of dwellings have walls of pointed brick or stone, and only 9% are timber, concrete or steel framed (`gbr-3`). Roofs are pitched and covered in slate on older buildings and in concrete or clay tiles on newer ones. What changes from region to region is the wall material and its colour, the roof covering, and the mix of terraces, semis and flats. London is yellow-brown stock brick and flats. The South East and East add tile-hanging, weatherboard, flint and colour-washed render to red brick. The South West is stone and render under slate. The Midlands are red brick. The North is red-brick and gritstone terraces under Welsh slate. Wales has the oldest stock, in stone and render. Scotland houses its towns in sandstone tenements and covers newer walls in roughcast. Northern Ireland has the newest stock and the most bungalows. There is no 3DGeo-Tiles site in the UK, so nothing here is measured.

## How to read this page

- **Statistics cover dwellings, not buildings.** The censuses and house condition surveys count dwellings. A block of 40 flats counts 40 times.
- **`stock_share`** is filled for the three housing classes only. It converts dwelling shares to building shares with two assumptions of the compiler: 8 flats per block, and 6% of all buildings being non-domestic. The four non-domestic classes are left empty because no count of buildings by class and region was found.
- **Shares of roof forms, roof materials and wall materials are judgement** in every row. They are informed by the literature cited in the row, and for England by one national statistic on wall finish (`gbr-3`). No regional statistics on roof covering or wall finish were found.
- **Colours are `photos` or `judgement` evidence.** Ten photographs were opened and read by eye (`gbr-60` to `gbr-69`). The other hex values come from written descriptions ("honey-coloured", "yellow stock", "grey granite"). None was sampled by instrument. No photograph was copied.
- **`eras`** for housing is judgement anchored on the national age profiles (`gbr-8`) and on the few type-by-age figures found. For shops and offices it is the floor-area age split of the Building Energy Efficiency Survey for England and Wales (`gbr-11`). It is empty for industrial and farm buildings, and for non-domestic classes in Scotland and Northern Ireland.
- **`evidence`** names the strongest kind behind a row. A housing row marked `statistics` has statistics behind its stock share and eras only. No row is marked `high`.
- **Cob** (earth walling) is recorded as `adobe`. **Pantiles** are `clay_tile`. **Stone slates** are `stone_slab`. **Profiled steel sheet** is `corrugated_metal`. **Fibre-cement and old asbestos-cement sheet** are `fibre_cement`. **Harling, roughcast, pebbledash and stucco** are `render`. London's valley roofs behind parapets are `complex`.
- **Semi-detached houses** belong to `detached_house`, as the README says. Footprints in that class are per dwelling, not per pair.

## National background

### Dwelling types, 2017 and 2021

By nation, share of dwellings, 2017 (`gbr-8`, from the four national house condition surveys; Northern Ireland is 2016):

| Nation | Dwellings (thousand) | Terraced | Semi-detached | Detached | Bungalow | Flat | Mean floor area |
|---|---|---|---|---|---|---|---|
| England | 23,950 | 28.0% | 25.5% | 17.1% | 9.2% | 20.3% | 94 m² |
| Scotland | 2,464 | 21.7% | 19.5% | 22.5% | within the others | 36.3% | 98 m² |
| Wales | 1,342 | 28.0% | 27.5% | 22.1% | 11.5% | 11.0% | 102 m² |
| Northern Ireland | 780 | 28.3% | 23.0% | 21.0% | 21.0% | 6.7% | 105 m² |
| **United Kingdom** | 28,536 | 27.4% | 25.0% | 17.9% | 8.8% | 20.9% | 95 m² |

By English region and Wales, share of dwellings, Census 2021 (`gbr-1`, Figure 2 data; bungalows are counted with houses):

| Area | Detached | Semi-detached | Terraced | Flat | Caravan or other |
|---|---|---|---|---|---|
| North East | 17.3% | 38.9% | 28.3% | 15.3% | 0.2% |
| North West | 18.6% | 35.7% | 28.2% | 17.1% | 0.4% |
| Yorkshire and the Humber | 21.1% | 36.6% | 26.1% | 15.3% | 0.8% |
| East Midlands | 32.5% | 34.9% | 19.2% | 12.1% | 1.4% |
| West Midlands | 24.2% | 36.9% | 21.6% | 16.9% | 0.5% |
| East of England | 29.3% | 30.5% | 21.1% | 18.3% | 0.8% |
| London | 5.8% | 17.6% | 20.5% | 55.9% | 0.1% |
| South East | 27.5% | 27.7% | 21.0% | 22.8% | 0.9% |
| South West | 29.6% | 27.5% | 22.1% | 19.9% | 1.0% |
| Wales | 28.2% | 30.9% | 26.5% | 13.5% | 0.9% |

What the tables show:

- London stands apart: more than half its dwellings are flats.
- Semi-detached houses lead in the three northern regions and the Midlands.
- The South West, East Midlands and East of England have the most detached houses.
- Scotland has almost twice the UK share of flats and the fewest terraces.
- Northern Ireland has more than twice the UK share of bungalows and very few flats.
- The Valuation Office Agency's count for England and Wales in 2024 agrees in outline: 25.9% terraced, 23.7% semi-detached, 23.6% flats; flats 57% in London (`gbr-9`).

### Dwelling age, 2017

Share of dwellings by period built (`gbr-8`):

| Nation | Pre-1919 | 1919–1944 | 1945–1964 | 1965–1980 | 1981–1990 | Post-1990 |
|---|---|---|---|---|---|---|
| England | 20.8% | 15.8% | 19.1% | 19.6% | 7.9% | 16.8% |
| Scotland (1965–1982, 1982–1990) | 19.0% | 11.8% | 22.1% | 20.9% | 7.9% | 18.4% |
| Wales | 26.2% | 9.9% | 16.3% | 22.7% | 7.4% | 17.5% |
| Northern Ireland | 10.5% | 8.7% | 16.2% | 24.3% | 12.8% | 27.7% |
| **United Kingdom** | 20.6% | 15.0% | 19.2% | 20.0% | 8.0% | 17.3% |

- Wales has the oldest stock, mainly because of its pre-1919 terraces (`gbr-7`, `gbr-8`).
- Northern Ireland has the newest: 40% built since 1980 (`gbr-7`).
- London is older than the rest of England: 54% of its homes were built before 1945, against 34% elsewhere (2013, `gbr-4`).
- About 3 million pre-1919 terraced houses stand in the UK (`gbr-8`).

### Walls and roofs of houses

- **Wall construction, England 2014 (`gbr-3`):** cavity masonry with pointed brickwork 56%; solid masonry with pointed brickwork 15%; timber, concrete and steel frames together 9%; the rest is rendered or mixed-finish masonry. In the private sector about 10% of dwellings are rendered cavity walls.
- **Timing:** walls were solid before 1919; cavity walls took over between the wars, at different speeds in different places; timber frames faced in brick grew from the 1980s (`gbr-8`, `gbr-28`).
- **Brick:** local brick gave each area its colour until the railways. Fletton brick from the Oxford clay near Peterborough and Bedford then spread everywhere: 43% of the brick market in 1973, and about 5 million houses built with it (`gbr-29`).
- **Scotland:** 74% of dwellings have brick or block cavity walls and 26% solid walls of stone, single brick, system building or timber frame (`gbr-14`). The cavity walls are usually roughcast, not facing brick (`gbr-17`, `gbr-27`).
- **Render:** pebbledash became common in England and Wales in the 1920s, to cover cheap brickwork; roughcast is still usual on new houses in Scotland and rural Ireland (`gbr-27`).
- **Roofs:** Welsh slate roofed the industrial towns of the 19th century; output peaked in 1898 at over half a million tons, then fell as cheaper tiles took the market (`gbr-24`). Concrete tiles are the usual covering on houses since the mid 20th century (judgement; no statistic found).
- **Traditional roofing by area (`gbr-49`, `gbr-18`, `gbr-38`):** gritstone and sandstone slates in the Pennines, Cumbria and the Welsh Marches; limestone slates in a belt from Dorset to the Cotswolds; pantiles on the east coasts of England and Scotland and around Bridgwater; thatch on about 60,000 buildings, mostly in the south.
- **Roof pitch:** about 50° for plain clay tiles and 30–40° for slate in Essex (`gbr-44`); 30–35° for Lake District slate (`gbr-45`); 45–55° for thatch (`gbr-38`). The English Housing Survey bands pitches as 16–39° and 40° or more (`gbr-5`).

### Housing types found everywhere

- **By-law terrace, 1850–1914.** Two storeys, two rooms deep with a rear projection, gabled slate roof running along the row, brick or local stone (`gbr-15`).
- **Inter-war semi, 1919–1939.** Two storeys, hipped tiled roof, often a two-storey bay; brick below and render or pebbledash above (`gbr-21`, `gbr-27`, photo `gbr-61` for a 1950s version).
- **Council housing, 1919–1980.** Cottage estates of semis and short terraces in brick or render; from the 1950s also walk-up flats, system-built concrete houses and tower blocks (`gbr-32`, `gbr-31`).
- **Bungalow.** Built in large numbers between the wars and in the 1960s, especially at the coast (`gbr-30`).
- **Estate housing since 1980.** Detached and semi-detached brick houses with concrete tiles; timber frame behind the brick is common (`gbr-28`).

### Non-domestic buildings

England and Wales only; no comparable figures were found for Scotland or Northern Ireland.

- **Counts, 2023 (`gbr-10`):** about 2.15 million rateable properties: retail 516,000, offices 436,000, industry 558,000, other 636,000. A rateable property is a unit, not a building.
- **Floorspace, 2023 (`gbr-10`):** industry 338 million m², retail 104 million m², offices 83 million m².
- **Size (`gbr-11`):** 92% of premises are smaller than 1,000 m², but large premises hold most of the floor area. Storage, industry, retail and offices together are 69% of floor area.
- **Age (`gbr-11`):** 24% of floor area was built before 1940 and 65% before 1991. Retail is older (33% before 1940). Offices and storage are newer (38% and 36% after 1991).
- **Sheds (`gbr-33`, `gbr-35`):** steel portal frames hold over 90% of the single-storey market. Spans are 20–60 m, roof slopes as low as 6°, walls and roofs are insulated profiled metal, and rooflights take 10–15% of the roof. Retail sheds have eaves at 5–6 m.
- **Offices (`gbr-34`):** 6–12 storeys in city centres, 2–4 in suburbs and business parks; floor-to-floor 3.6–4.2 m; curtain walling in city centres, brick outer walls in the suburbs.
- **Farm buildings (`gbr-52`):** factory-made sheds of standard width have been the normal farm building since the 1950s, in steel with asbestos-cement, later fibre-cement or steel sheet, and spaced timber boarding since the 1970s. Older buildings are mass-walled in local stone or brick; among listed farm buildings 67% are mass-walled and about a quarter timber-framed.

## Regions

`units` uses the four nation codes of ISO 3166-2:GB. England is one unit, so the five English style regions all carry `GB-ENG` and are told apart by the nine English regions named in the `note` column and below. Every part of the UK is in exactly one region.

| Region | Units and extent | Why it is distinct |
|---|---|---|
| `gbr-london` | GB-ENG: London | Yellow-brown stock brick and stucco terraces under slate; 56% of dwellings are flats. |
| `gbr-south-east-east` | GB-ENG: South East; East of England | Red and orange brick with clay tiles, plus tile-hanging, weatherboard, flint and colour-washed render. |
| `gbr-south-west` | GB-ENG: South West | Stone and painted render under slate; the most detached houses; cob and thatch in villages. |
| `gbr-midlands` | GB-ENG: East Midlands; West Midlands | The most uniformly red-brick stock; plain tile or slate roofs; few flats. |
| `gbr-northern-england` | GB-ENG: North East; North West; Yorkshire and the Humber | Red-brick and gritstone terraces under Welsh slate; the most semi-detached houses. |
| `gbr-wales` | GB-WLS | Oldest stock in the UK; stone and rendered valley terraces under slate; few flats. |
| `gbr-scotland` | GB-SCT | Sandstone and granite tenements; roughcast walls where England shows brick; 36% flats. |
| `gbr-northern-ireland` | GB-NIR | Newest stock; 21% bungalows; rendered rural houses and red-brick Belfast terraces; very few flats. |

Choices made:

- **The limestone belt is not a region.** The Jurassic limestone runs from Dorset through the Cotswolds, Northamptonshire and Rutland to Lincolnshire and Yorkshire (`gbr-19`). Its villages and small towns look very different from their brick neighbours. But it crosses four English regions, cannot be written in ISO units, and holds a small share of the buildings. Its Cotswold end is described under `gbr-south-west` and its eastern end under `gbr-midlands`.
- **Northern England is one region.** The brick lowlands and the stone Pennine towns differ to the eye, but both lie inside the same English regions. The stone share is given inside the rows.
- **The South East and East of England are joined.** Both are brick-and-tile country with local timber, flint and render traditions. The traditions differ county by county (tile-hanging is Wealden and "alien" to Essex, `gbr-43`), not region by region.
- **Aberdeen granite, west and east Scottish sandstone** are colour variants inside `gbr-scotland`, recorded in the colour lists.

All regions are Cfb (temperate oceanic). The Scottish Highlands and northern isles reach Cfc and colder classes, with few buildings.

## gbr-london

London region. About 3.7 million dwellings: 56% flats, 20% terraced, 18% semi-detached, 6% detached (`gbr-1`). Over half the homes predate 1945, and 65% of England's high-rise flats are here (`gbr-4`).

- **detached_house.** Mostly the inter-war semis of outer London.
  - Form: two storeys, hipped roof, two-storey bay, 6–8 m front.
  - Materials: brown or red brick below, pebbledash or painted render above; some mock timbering; clay or concrete tiles.
  - Colours: red-brown and brown brick, cream and grey render, red-brown and grey-brown tiles (judgement).
  - Windows: wide casements, landscape; originally timber or steel, now mostly white uPVC.
- **terrace_row.** Georgian and Victorian terraces, the commonest house of inner London.
  - Form: two storeys in the outer boroughs, three to five with a basement in the centre; flat fronts with a parapet hiding a valley roof, or eaves with a slate gable roof; a canted bay on later terraces.
  - Materials: London stock brick, a handmade brick coloured yellow by chalk in the clay, used in London and the South East until machine-made bricks took over in the early 20th century (`gbr-16`). Stucco on ground floors, window surrounds and whole fronts in the west. Red brick bands and arches after 1870.
  - Colours: yellow-brown to grey-brown brick. Soot blackened many fronts before the Clean Air Act 1956 (`gbr-16`). Photo `gbr-60` shows brown-yellow brick, red bands, white lintels and a parapet.
  - Windows: tall sashes, portrait, one or two per floor.
- **apartment.** Half the stock.
  - Kinds: converted terraces; red-brick mansion blocks of 1880–1914; council walk-up blocks of 1920–1970 in brick with access decks; concrete towers of 1955–1975, some since overclad (`gbr-31`); brick or panel-clad blocks since 2000 with balconies.
  - Roofs: flat on most blocks since 1950; slate or tile on older ones; mansards on mansion blocks.
  - Around 8% of Londoners lived in a tower block in 2017 (`gbr-31`).
- **shop_commercial.** Parades of two to four storeys with flats over the shop, in stock brick, red brick or stucco; shopfront across the ground floor. Fewer retail sheds than elsewhere.
- **office.** Stone and brick fronts of 1900–1960 in the City and West End; concrete and panel blocks of 1960–1990; glass curtain walls since. Towers cluster in the City and Canary Wharf.
- **industrial.** National pattern; smaller sites and more old brick units (judgement).
- **rural_farm.** Few. The row copies `gbr-south-east-east`.

## gbr-south-east-east

South East and East of England regions. Detached and semi-detached houses are 57% of dwellings, terraces 21%, flats 21% (`gbr-1`, weighted by approximate regional dwelling counts).

- **detached_house.**
  - Form: two storeys, gabled or hipped; bungalows common at the coast.
  - Materials: red and orange brick; plain clay tiles on older and concrete tiles on newer roofs.
  - Local signatures, each on a minority of houses:
    - tile-hanging on the upper floor in Kent, Sussex and Surrey (`gbr-47`);
    - weatherboard, black or white, in rural west Kent and on the Essex coast (`gbr-55`, `gbr-44`);
    - flint with brick dressings on the chalk of Hampshire, Sussex, Surrey and Kent and across East Anglia (`gbr-42`);
    - smooth render over timber frame, sometimes pink-washed, in Essex, Suffolk and Cambridgeshire, where historic settlements are mostly rendered (`gbr-43`, `gbr-47`);
    - white gault and Suffolk white brick in the north of Essex, Suffolk and Cambridgeshire, yellow stock brick towards London (`gbr-44`);
    - orange pantiles in Norfolk and along the east coast (`gbr-18`).
  - Roof pitch: steep, about 50° under plain tiles, 30–40° under slate (`gbr-44`).
- **terrace_row.** Victorian terraces in red brick, in yellow stock brick near London and the Thames estuary, in gault brick in Cambridgeshire, with slate roofs. Mathematical tiles imitate brick on Georgian fronts in Brighton and Lewes (`gbr-56`). Post-war and new-town terraces in brick with concrete tiles.
- **apartment.** National pattern. Seaside towns add rendered and stuccoed converted terraces.
- **shop_commercial.** Market-town high streets mix rendered timber frames, Georgian brick fronts and Victorian brick. Retail parks are pale metal sheds with a brick base (photo `gbr-67`).
- **office.** National pattern; mostly two to four storeys.
- **industrial.** National pattern.
- **rural_farm.** Timber-framed barns clad in black weatherboard, with half-hipped or hipped tiled roofs; brick and flint on the chalk; pantiled outbuildings in East Anglia (`gbr-44`, `gbr-52`). Timber framing is concentrated in the East of England and South East (`gbr-52`). Modern sheds as everywhere.

West Oxfordshire lies in the South East region but belongs in look to the limestone belt: coursed oolitic limestone walls, stone-slate, Welsh slate, clay-tile and thatch roofs, long low houses with steep roofs (`gbr-50`).

## gbr-south-west

South West region. 29.6% of dwellings are detached, the highest share in England; semi-detached 27.5%, terraced 22.1%, flats 19.9% (`gbr-1`).

- **detached_house.**
  - Post-war houses and bungalows: brick or painted render, concrete tiles or slate.
  - Older houses follow the stone (`gbr-47`, `gbr-52`):
    - honey to golden oolitic limestone in the Cotswolds, pearly Bath stone around Bath (`gbr-19`, `gbr-57`; photo `gbr-69`);
    - blue lias and brown limestone in Somerset;
    - red sandstone and cob under thatch in Devon (photo `gbr-63`: white limewashed cob, straw-coloured thatch);
    - granite and slate-stone in Cornwall, often under white or pale lime render.
  - Cob walls are about 0.6 m thick, with deep window reveals (`gbr-39`).
  - Roofs: slate across Devon and Cornwall, which once produced a fifth of British slate (`gbr-52`); limestone slates in the Cotswolds; thatch at 45–55° (`gbr-38`).
- **terrace_row.** Bath stone terraces in Bath and west Wiltshire; Pennant sandstone with brick or Bath-stone dressings in Bristol (judgement, by analogy with `gbr-53`); rendered and colour-washed terraces in Devon and Cornish towns; brick with pantiles around Bridgwater (`gbr-18`). Slate roofs west of Bristol.
- **apartment.** National pattern, plus converted stone and stucco terraces in Bath, Bristol, Cheltenham and the resorts.
- **shop_commercial.** High streets in render and stone under slate; retail sheds outside.
- **office.** National pattern; Bristol has the only large group of mid-rise offices.
- **industrial.** National pattern. Photo `gbr-66` shows a mid-century two-storey brick and panel trading estate in Bristol.
- **rural_farm.** Stone farmsteads throughout: unworked granite on the moors, sandstone rubble on Exmoor, coursed limestone in the Cotswolds. Cob in Devon and parts of Cornwall and Somerset; chalk cob, weatherboard, and banded brick and flint in Wiltshire and Dorset. Devon and Dorset have the most listed thatched buildings in the country. Welsh slate changed farm roofs widely and allowed lower pitches (`gbr-52`). Cornwall's own guide lists local stone, cob, china-clay brick, local slate and thatch (`gbr-48`).

## gbr-midlands

East Midlands and West Midlands regions. Detached and semi-detached houses are 64% of dwellings, terraces 21%, flats 15%, the fewest flats in England (`gbr-1`, weighted).

- **detached_house.** Semis and detached houses in red, orange and brown brick with concrete or clay tiles. The East Midlands has the largest detached share in England after the South West (32.5%).
  - South Warwickshire brick runs from pink-buff to deep red, with Flemish bond and buff headers; roofs are plain clay tile and Welsh slate (`gbr-51`).
  - Exceptions:
    - the limestone and ironstone belt, with orange-red and golden-brown ironstone villages, limestone, stone slates and thatch (`gbr-47`, `gbr-51`);
    - black-and-white timber frames with brick panels in Worcestershire, Herefordshire and Shropshire (`gbr-47`);
    - red pantiles in the east, and Swithland slate north of Leicester (`gbr-47`, `gbr-49`).
- **terrace_row.** Red-brick by-law terraces under Welsh slate in Birmingham, the Black Country, the Potteries, Leicester, Nottingham and Derby. Birmingham once had about 40,000 back-to-backs; one court survives as a museum (`gbr-22`). Post-war council terraces in brick with concrete tiles.
- **apartment.** National pattern.
- **shop_commercial.** National pattern; brick high streets.
- **office.** National pattern; Birmingham has the main group of mid- and high-rise offices.
- **industrial.** National pattern. Large distribution sheds line the motorways here (judgement; no statistic found).
- **rural_farm.** Red-brick farmsteads with tile or pantile roofs; stone in the limestone and ironstone belt; timber frame in the West Midlands (`gbr-52`).

## gbr-northern-england

North East, North West, and Yorkshire and the Humber. Semi-detached houses are the commonest dwelling in all three (36–39%); terraces are 26–28%; flats 15–17% (`gbr-1`).

- **detached_house.**
  - Inter-war and post-war semis in red or brown brick, often with a rendered upper floor and a hipped concrete-tile roof. Photo `gbr-61` shows a 1950s pair near Halifax: dark brown brick below, cream render above, grey-brown tiles, wide windows.
  - Stone houses in the Pennine towns and dales, in millstone grit and other sandstones (`gbr-40`, `gbr-47`).
  - Lake District: slate-stone walls or white and cream roughcast, green or blue-grey slate roofs at 30–35°, small windows taller than wide (`gbr-45`).
  - Orange pantiles in East Yorkshire and County Durham (`gbr-18`).
- **terrace_row.** The defining type.
  - Form: two storeys, sometimes with an attic dormer; straight onto the street or behind a small yard; gabled slate roof along the row.
  - Materials: red brick and Welsh slate. Hard, smooth red Accrington brick in Lancashire from 1887 (`gbr-41`). Millstone grit and sandstone in West Yorkshire and east Lancashire, with stone-flag roofs on the oldest (`gbr-40`, `gbr-49`).
  - Photo `gbr-62` shows a Leeds street: red-brick terraces, dark slate, dormers.
  - Variants: back-to-backs, still present in large numbers only in Leeds and Bradford (about 30,000 in Leeds in the late 1970s, `gbr-22`); Tyneside flats, pairs of flats with paired front doors inside a two-storey terrace, built 1870–1914 (`gbr-23`).
  - Terraces housed 71% of Leeds in 1914 (`gbr-15`).
- **apartment.** National pattern. Tyneside flats are two storeys and so fall under `terrace_row`.
- **shop_commercial.** Brick high streets; stone in West Yorkshire, east Lancashire, the Dales and Cumbria.
- **office.** National pattern, with Victorian stone commercial blocks in the centres of Manchester, Leeds, Liverpool and Newcastle.
- **industrial.** National pattern, plus more surviving brick and stone textile mills and north-light weaving sheds than elsewhere (judgement; no count found).
- **rural_farm.** Mass-walled stone farmsteads, almost the only traditional kind in the three northern regions (`gbr-52`). Stone-slate or slate roofs; brick and pantile in the lowlands. In the Lake District farmhouses were rendered and barns left as bare stone (`gbr-45`). Spaced "Yorkshire" boarding on modern sheds (`gbr-52`).

## gbr-wales

Wales. 1.34 million dwellings in 2017; 26% built before 1919, the oldest stock in the UK (`gbr-7`, `gbr-8`). Detached 28%, semi-detached 31%, terraced 26%, flats 14% (`gbr-1`).

- **detached_house.** Post-war houses in brick, pebbledash or painted render with concrete tiles or slate. Bungalows are 11.5% of dwellings (`gbr-8`). Older rural houses are rubble stone, often limewashed or rendered, under slate. Brick has been usual in the north-east and mid Wales since the 18th century; timber frames survive in Montgomeryshire, Denbighshire and Radnorshire (`gbr-26`, `gbr-53`).
- **terrace_row.** The defining type. 45% of all dwellings built before 1945 are terraced (`gbr-7`).
  - Form: two storeys, uniform rows stepped along steep valley sides, an overall slate roof, chimneys on the party walls (`gbr-53`, `gbr-54`).
  - Materials in the south Wales coalfield: local Pennant sandstone, roughly dressed, with brick window and door surrounds. After about 1850 brick became usual for the structure, but was normally faced in rubble stone or rendered. Yellow and blue bricks joined local red and brown (`gbr-53`).
  - Finish: lime render or limewash was the common historic covering; many fronts now carry cement render, dry-dash or paint (`gbr-53`).
  - North-west: quarrymen's terraces in local stone with slate dressings. North-east: red Ruabon brick, sometimes with dark brick patterns (`gbr-53`).
  - Photo `gbr-68` shows a cream-rendered two-storey terrace in Bridgend with a slate roof and small sashes.
- **apartment.** Few (11–14% of dwellings). Most flats were built after 1980; 30% of social housing is flats (`gbr-7`).
- **shop_commercial.** Valley and market-town high streets in render and stone under slate.
- **office.** National pattern; Cardiff, Swansea and Newport.
- **industrial.** National pattern.
- **rural_farm.** Stone farmhouses and long low ranges, often limewashed, under slate. Longhouses, with house and byre in one range, were common in mid and south Wales (`gbr-26`). No Welsh farm-building survey was opened.

## gbr-scotland

Scotland. 2.54 million occupied dwellings in 2023 (`gbr-6`). In 2017, flats were 36.3% of dwellings, detached houses 22.5%, terraced 21.7%, semi-detached 19.5% (`gbr-8`). 28% of Scots, and 56% of Edinburgh residents, live in flats (Census 2022, `gbr-13`).

- **detached_house.**
  - Detached houses are 48% of rural dwellings (`gbr-6`). About 280,000 detached houses date from after 1982 and 97,000 from before 1919 (`gbr-6`).
  - Walls: brick or block cavity finished in roughcast (harling) or dry-dash, white, cream or grey. Harling suits the wet climate and needs no paint (`gbr-17`). Facing brick is uncommon. Pre-1919 villas and cottages are sandstone; granite in Aberdeen and the north-east (`gbr-25`, `gbr-36`).
  - Roofs: slate on older houses; concrete tiles since the mid 20th century. No Scottish slate has been quarried since the 1960s (`gbr-59`). Pantiles on the east coast, in Fife, Lothian, Angus and Perthshire (`gbr-18`).
  - Inter-war "bungalow belts" ring Edinburgh (`gbr-36`).
  - Four-in-a-block flats (211,000, two-thirds built 1919–1965, `gbr-6`) are two storeys with a door for each flat (`gbr-37`). They look like semi-detached houses and are counted with this class in look, though the statistics count them as flats.
- **terrace_row.** The fewest traditional terraces in Great Britain, because workers were housed in tenements (`gbr-8`, `gbr-15`). 365,000 terraced houses date from 1945–1982 (`gbr-6`): council and new-town rows in roughcast with concrete tiles.
- **apartment.** The defining type.
  - Tenement flats are about 28% of urban dwellings (586,000). 186,000 predate 1919 and 204,000 postdate 1982 (`gbr-6`).
  - Pre-1919 tenements: three to five storeys, common stair ("close"), slate roof with chimney stacks, tall sash windows, often canted bays (`gbr-20`, `gbr-37`).
  - Stone: red and blonde sandstone in Glasgow, yellow and buff sandstone in Edinburgh, grey granite with a mica sparkle in Aberdeen (`gbr-20`, `gbr-25`, `gbr-36`). Photo `gbr-64` shows a three-storey buff sandstone block in Edinburgh with a canted bay and grey slate.
  - Inter-war and post-war tenement-style blocks of three and four storeys in roughcast or brick, on the peripheral estates (`gbr-36`, `gbr-37`).
  - Towers and slabs: 72,000 flats, 81% built 1945–1982 (`gbr-6`). Glasgow built 211 towers of 12 storeys or more; 124 stand (`gbr-37`).
- **shop_commercial.** High streets are the ground floors of tenements, or two-storey stone and harled buildings in small burghs. Retail parks are metal sheds.
- **office.** Stone-fronted commercial blocks in the centres of Edinburgh, Glasgow and Aberdeen; newer offices follow the national pattern.
- **industrial.** National pattern assumed.
- **rural_farm.** Stone steadings and farmhouses, often harled and limewashed, under slate; pantiles on the east coast. No Scottish farm-building survey was opened.

## gbr-northern-ireland

Northern Ireland. 780,000 dwellings in 2016: terraced 28.3%, semi-detached 23.0%, detached 21.0%, bungalows 21.0%, flats 6.7% (`gbr-8`). The 2021 census counts 38% of households in detached and 30% in semi-detached homes, and 10% in flats (`gbr-12`). Only 10.5% of dwellings predate 1919 and 40% postdate 1980 (`gbr-7`, `gbr-8`). 36% of dwellings are rural (`gbr-8`).

- **detached_house.**
  - Rural single houses and bungalows on large plots. The bungalow is the commonest house built in the Irish countryside (`gbr-30`).
  - Walls: rendered and painted, white or cream; roughcast remains usual in rural Ireland (`gbr-27`). Suburban semis in red or brown brick, often with a rendered upper floor (judgement).
  - Roofs: dark slate, fibre-cement slate or concrete tile (judgement).
  - The largest average dwellings in the UK, 105 m² (`gbr-8`).
- **terrace_row.** Red-brick two-storey terraces of 1880–1914 in Belfast, as popular in working-class districts as in Britain (`gbr-15`). Photo `gbr-65` shows a red-brick Belfast terrace with a slate roof, a ground-floor bay and neighbours painted cream. Post-war public-housing terraces in brick and render.
- **apartment.** Very few; mostly post-1980 blocks and a small number of towers (judgement).
- **shop_commercial.** Two- and three-storey rendered or brick main streets; retail sheds outside towns (judgement).
- **office.** National pattern; nearly all in Belfast.
- **industrial.** National pattern assumed.
- **rural_farm.** Traditional rural buildings are small and simple, of one or two storeys, built of local materials and extended in a line or raised; most survivors are of the 18th and 19th centuries (`gbr-46`). Harled walls are a tradition shared with Scotland (`gbr-17`).

## Measured evidence from our own sites

None. 3DGeo-Tiles has no built site in the United Kingdom. Roof-form shares from roofer and roof colours from an orthophoto would replace the judgement in every row; a first site in a brick-terrace city and one in Scotland would test the two strongest contrasts.

## Sources

Full details, licences and access dates are in [tables/GBR-sources.csv](tables/GBR-sources.csv). All were opened on 2026-12-23.

**Statistics**

- `gbr-1` ONS, housing in England and Wales, Census 2021, with regional dwelling-type data.
- `gbr-2` to `gbr-5` English Housing Survey: 2023–24 headline chapter, Energy Report 2014, Profile of English housing 2013, weather-resilience fact sheet 2024–25.
- `gbr-6` Scottish House Condition Survey 2023, key attributes.
- `gbr-7` Welsh Housing Conditions Survey 2017–18, headline report.
- `gbr-9`, `gbr-10` Valuation Office Agency: council tax and non-domestic rating stock.
- `gbr-11` Building Energy Efficiency Survey 2014–15.
- `gbr-12` CSO and NISRA joint census publication, housing.
- `gbr-13` City of Edinburgh Council, Census 2022 housing page.

**Literature**

- `gbr-8` BRE Trust, The Housing Stock of the United Kingdom (2020). It compiles the four national surveys and is the route to the Northern Ireland figures.
- `gbr-14` University of Strathclyde note on the Scottish stock.
- `gbr-33` to `gbr-35` SteelConstruction.info on industrial, office and retail buildings.
- `gbr-43` to `gbr-46`, `gbr-48`, `gbr-50`, `gbr-51` design guides: Essex, Lake District, Northern Ireland, Cornwall, West Oxfordshire, Stratford-on-Avon.
- `gbr-52` Historic Farmsteads, South West statement, with its national overview.
- `gbr-53`, `gbr-54` Cadw on Welsh industrial housing and the valleys.
- `gbr-47`, `gbr-49` a magazine guide to regional house styles and a review of a book on traditional roofing.
- `gbr-59` Historic Environment Scotland on stone and slate.
- `gbr-15` to `gbr-32`, `gbr-36` to `gbr-42`, `gbr-55` to `gbr-57` Wikipedia articles on house types and materials. They are tertiary sources, used for where and when, not for shares.

**Dataset**

- `gbr-58` Building Stones Database for England, description page only.

**Photographs (reference only, not copied)**

| Id | Subject | Author | Licence |
|---|---|---|---|
| `gbr-60` | Stock-brick terrace, Ada Road, London SE5 | Robin Webster | CC BY-SA 2.0 |
| `gbr-61` | 1950s semis, Northowram, West Yorkshire | Ruth Bourne | CC BY-SA 2.0 |
| `gbr-62` | Red-brick terraces, Autumn Avenue, Leeds | Betty Longbottom | CC BY-SA 2.0 |
| `gbr-63` | Cob and thatch, Dunsford, Devon | Pierre Terre | CC BY-SA 2.0 |
| `gbr-64` | Sandstone block, Strathearn Road, Edinburgh | Stephencdickson | CC BY-SA 4.0 |
| `gbr-65` | Brick terrace, Pims Avenue, Belfast | John Thompson | CC BY-SA 2.0 |
| `gbr-66` | Fishponds Trading Estate, Bristol | Roger Cornfoot | CC BY-SA 2.0 |
| `gbr-67` | Brighton Hill Retail Park, Basingstoke | Sebastian Ballard | CC BY-SA 2.0 |
| `gbr-68` | Rendered terrace, Elder Street, Bridgend | FruitMonkey | CC BY-SA 4.0 |
| `gbr-69` | Cotswold stone cottage, Chipping Campden | Jennifer Luther Thomas | CC BY-SA 2.0 |

Eight come from Geograph through Wikimedia Commons. All are share-alike: cite, do not ship. Ten photographs cannot give shares, and two of them (`gbr-64`, `gbr-69`) show better-than-ordinary buildings.

## Gaps

Not known, or not found:

- **Roof covering by region.** No statistic on slate, clay tile and concrete tile shares was found for any nation. The English Housing Survey records roof covering, but no published table was located. Every roof-material share is judgement.
- **Wall finish by region.** Only the England-wide figure of 2014 was found (`gbr-3`). Brick, render and stone shares by region are judgement.
- **Scottish wall and roof types.** The Scottish House Condition Survey tables on wall type and roof covering were not located; the 74% cavity figure comes second-hand (`gbr-14`).
- **Dwelling age by English region.** The Valuation Office Agency publishes build period by area as data tables; only the commentary was opened. Era shares for English regions other than London repeat the national pattern.
- **Buildings by class.** No count of non-domestic buildings by class and region. `stock_share` is empty for four classes.
- **Non-domestic stock in Scotland and Northern Ireland.** Nothing found.
- **Farm buildings.** Only the South West statement of the Historic Farmsteads series was read. Nothing was read for Wales, Scotland or Northern Ireland.
- **Windows, eaves, storey heights and footprints** are judgement in every row, apart from office and shed dimensions (`gbr-33` to `gbr-35`) and mean dwelling floor areas (`gbr-8`).
- **Colours** rest on ten photographs and on written descriptions. The South East, the Midlands and all non-domestic classes outside two photographs have no photograph behind them.
- **TABULA/EPISCOPE** typology for the UK was not found in a readable form and is not used.
- **Regional dwelling counts** used to weight the grouped English regions are the compiler's approximations, not taken from a source. Unweighted means differ by under two percentage points.

Fetches that failed (nothing from these is cited):

- Northern Ireland House Condition Survey 2016, main report and infographic summary, on the Housing Executive site: HTTP 403. Northern Ireland figures come through `gbr-7` and `gbr-8`.
- Historic England website (Building Stones of England county guides and the building-stones page): HTTP 403.
- South East farmsteads character statement (South Downs National Park copy): HTTP 403.
- Peak District National Park design guide: HTTP 403; its materials assessment page: HTTP 404.
- Aberdeen City Council materials guidance: TLS handshake failure.
- "Building on Tradition", the rural design guide for Northern Ireland: file too large to fetch.
- University College London page on English housing archetypes: HTTP 403.
- Scotland's Census 2022 housing page: the text returned stopped before the accommodation-type section.
- Wikipedia titles "Tile hanging", "Tenement (Scotland)" and "Four-in-a-block": no such pages.
- Wikimedia Commons search: "too busy" on every attempt; photographs were found through category listings instead, which limited the choice.

Opened but not used: a 2019 government report on common construction types (no shares in the part read), the Wikipedia articles "Stucco" and "Architecture of London" (nothing on ordinary housing in the part returned), and one Commons photograph of Treorchy that showed no buildings.

Corrections are welcome: open an issue titled `Building styles: GBR` with a source.
