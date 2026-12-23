# Spain (ESP): regional building styles

**Status:** desk research by a software agent, 23 December 2026. A person has not checked it. 3DGeo-Tiles has no built site in Spain, so nothing here is `measured`. Method and column definitions: [README](README.md).

## Summary

Spain is a country of apartment blocks standing in a countryside of row houses. In 2024, 65% of the population lived in flats, the highest share in the European Union (esp-6). Yet by count of buildings the flats are a minority: in the 2011 building census 79% of the 9.73 million residential buildings held a single dwelling, and 80% had one or two storeys (esp-1, esp-2, esp-3). The two facts fit together because the blocks are large. Buildings of three or more storeys are 20% of residential buildings but hold 65% of the census units. Most of the stock is young: 36% of units are in buildings from 1961–1980, the years of the great building boom, and only 10% predate 1941 (esp-1).

The look changes across the country for three reasons: rain (the green Atlantic north against the dry centre, south and east), the local wall material (granite, limestone, earth, brick), and the finish (bare stone, bare brick, ochre render or whitewash). The survey uses eight regions. The apartment class matters most everywhere for population, and the terrace class (the village and town row house) matters most for building count in the centre and south.

Three sources carry the numbers: the 2011 building census by autonomous community (storeys, construction period, units per building; esp-1, esp-2, esp-3), the 2020 household figures on dwelling type (esp-4, esp-5), and Eurostat (esp-6). Everything about roofs, walls and colours is literature, ten reference photographs, or the compiler's judgement, and the rows say which.

## How to read this page

- `tables/ESP-regions.csv`, `tables/ESP-classes.csv` and `tables/ESP-sources.csv` hold the tables. This page explains them.
- Source ids (`esp-n`) refer to `tables/ESP-sources.csv`.
- **Statistics** behind a cell: `stock_share` of the three housing classes, `storeys` and `eras`. They come from the 2011 census, aggregated from communities to regions by the compiler.
- **Judgement** behind a cell: every share of roof form, roof material, wall material and colour, unless the text names a source. No Spanish statistic records roof or wall material.
- **Colours** are hex values read by the compiler from the ten photographs listed under Sources and from descriptions. They are `photos` or `judgement` evidence, never measurements.
- Census eras stop at 2011. Building since then has been slow by Spanish standards, but the newest stock is missing.

## Regions

| Region id | Units (ISO 3166-2) | Climate (Köppen) | Why it is distinct |
|---|---|---|---|
| `esp-galicia` | ES-GA | Cfb, Csb, Csa | Granite walls, white glazed galleries, slate or tile roofs, scattered detached houses. |
| `esp-cantabrian-north` | ES-AS, ES-CB, ES-PV, ES-NC | Cfb, Cfa, BSk | Big stone farmhouses with deep eaves and timber balconies under red tile; the tallest, densest apartment towns. |
| `esp-interior-north` | ES-CL, ES-AR, ES-RI | Csb, BSk, Csa, Cfb, Dfb | Earth-coloured villages of adobe, brick and stone under curved tile; brick apartment blocks. |
| `esp-interior-south` | ES-CM, ES-EX | Csa, BSk | Low whitewashed village rows of one and two storeys; fewest apartment buildings. |
| `esp-madrid` | ES-MD | BSk, Csa | Exposed red-brick apartment blocks; brick terraced suburbs; granite and slate in the sierra. |
| `esp-mediterranean` | ES-CT, ES-VC, ES-MC, ES-IB | Csa, BSk, BSh, Cfa | Flat-roofed rendered and brick blocks with long balconies and awnings; ochre and white town houses. |
| `esp-andalusia` | ES-AN, ES-CE, ES-ML | Csa, BSh, BSk, BWh, BWk | Whitewash almost everywhere, iron grilles, tile in the west and flat terrace roofs in the east. |
| `esp-canaries` | ES-CN | BWh, BSh, BSk, Csb, Csa | Flat-roofed houses of painted rendered block, strong colours, basalt and pine balconies in old towns. |

Climate classes are from esp-10. Every autonomous community and both autonomous cities are in exactly one region.

### Why these regions and not others

- **The Atlantic north is two regions.** Both are wet and green. Galicia is granite, galleries and slate, with detached houses scattered over the land. The Cantabrian coast, the Basque Country and Navarre are limestone and sandstone, red tile and timber balconies, with people packed into tall valley towns. The typology used for Spain's energy studies also separates an Atlantic zone from the continental and Mediterranean ones (esp-9).
- **The Pyrenees are not a region.** They have steep slate and stone-slab roofs and stone walls (esp-14 for the Catalan side). But the range cuts Navarre, Aragon and Catalonia, and each of those communities has most of its buildings elsewhere. Under the README rule each stays in the region that holds most of its buildings. The Pyrenean look is noted under the three regions.
- **The interior is two regions.** North of the Sistema Central, villages are the colour of the ground: earth walls, brick and stone left bare or rendered in ochre. South of it they are whitewashed and lower. The census agrees on the heights: 36% of buildings in the south have one storey against 26% in the north, and the north has a much larger share of pre-1941 houses (28% against 16% of single-dwelling buildings).
- **Madrid stands alone.** It is one community and almost one city. Its red brick is the reason.
- **The Balearics stay with the Mediterranean coast.** Bare sandstone and green louvred shutters on Mallorca (esp-45) and flat white farmhouses on Ibiza (esp-26) are local detail on the same pattern of tile, render and flat-roofed blocks.
- **Ceuta and Melilla go with Andalusia** on judgement: same climate and render. They are dense apartment cities, not white villages.
- **Cut units.** Navarre (Basque north, Ebro south), Castilla y León (Cantabrian slope in the north), Catalonia (Pyrenees, inland plain), Castilla-La Mancha (slate villages of north Guadalajara) and Murcia (shades into Almería) all hold a minority area that looks like a neighbour. The notes in `ESP-regions.csv` say so.

## The census picture by region

All figures are from the 2011 building census (esp-1, esp-2), aggregated by the compiler. "Units" are the census *inmuebles*: dwellings plus premises.

| Region | Residential buildings | One unit | 5+ units | 1 storey | 2 storeys | 3+ storeys | Units in 3+ storey buildings | Buildings pre-1941 |
|---|---|---|---|---|---|---|---|---|
| Spain | 9,730,999 | 79% | 11% | 29% | 51% | 20% | 65% | 16% |
| `esp-galicia` | 792,706 | 83% | 8% | 28% | 55% | 16% | 57% | 23% |
| `esp-cantabrian-north` | 596,261 | 69% | 21% | 15% | 51% | 34% | 81% | 30% |
| `esp-interior-north` | 1,253,842 | 85% | 8% | 26% | 55% | 20% | 60% | 26% |
| `esp-interior-south` | 1,211,579 | 87% | 4% | 36% | 54% | 10% | 36% | 16% |
| `esp-madrid` | 559,301 | 68% | 24% | 22% | 42% | 36% | 85% | 5% |
| `esp-mediterranean` | 2,860,677 | 74% | 13% | 30% | 45% | 25% | 69% | 16% |
| `esp-andalusia` | 2,031,369 | 83% | 7% | 28% | 58% | 14% | 54% | 10% |
| `esp-canaries` | 425,264 | 76% | 9% | 42% | 44% | 14% | 53% | 10% |

Share of main dwellings that were single-family houses in 2020, by community (esp-5): Extremadura 58%, Castilla-La Mancha 54%, Andalusia 46%, Murcia 43%, Galicia 43%, Cantabria 42%, Canaries 41%, Balearics 38%, Castilla y León 37%, Navarre 33%, Aragon 29%, Valencian Community 28%, Catalonia 22%, Asturias 20%, Ceuta 19%, La Rioja 18%, Melilla 15%, Madrid 14%, Basque Country 8%. Spain: 32%, made up of 14% detached and 18% attached or semi-detached (esp-4).

How `stock_share` was set:

- Buildings with one unit, plus half of those with 2–4 units, are counted as houses. Buildings with five or more units, plus the other half of the 2–4 group, are counted as apartments.
- The split of houses into detached and row is the compiler's judgement, region by region. The only statistic is national and counts dwellings, not buildings (esp-4).
- The share is of **residential** buildings. The census did not count buildings without a dwelling, so the four non-residential classes have no `stock_share`.

## What is the same everywhere

These points hold in every region and are not repeated in each section.

- **Apartment blocks.** Reinforced-concrete frame, brick infill walls either left as facing brick or rendered, flat or low-pitched roof. The 1961–1980 boom gave 32–42% of the buildings with five or more units in every region (esp-2). Blocks of that time are plain: repeated windows, a balcony or small terrace per flat, the ground floor given to shops.
- **Shops sit under flats.** The ground floor of a town block is normally shops, bars and garages. In this survey those belong to the apartment class. The `shop_commercial` class is only free-standing supermarkets, retail sheds and shopping centres at town edges. This is judgement; no source counted them.
- **Roller blinds.** External roller blinds in a box over the window are near-universal on post-1960 housing (esp-24 for the device; the share is judgement). The `shutters` column is high for that reason. Older houses have timber shutters or louvred blinds instead.
- **Awnings and enclosed balconies.** Canvas awnings over balconies, and balconies glazed in later by the owners, are common on blocks. Judgement.
- **Lifts and heights.** 3.4 million dwellings are in buildings of more than four storeys without a lift (esp-8): walk-up blocks of five storeys are a large type.
- **Eras.** About 60% of dwellings predate the first thermal regulation (esp-8); the present code dates from 2006 (esp-35). Spain's strategy for renovating the stock groups housing by type and age: single-family before 1940, 1941–2007 and after; multi-family before 1940, 1941–1960, 1961–1980, 1981–2007 and after (esp-7). The eras in the table follow the same breaks where the census allows.
- **Offices.** Flat roofs, curtain walling or ribbon windows, with older brick and stone-clad blocks in city centres. One national pattern is copied to every region, with taller limits for Madrid and the Mediterranean cities. All judgement.
- **Industrial sheds.** Steel or precast-concrete frames (esp-23). One photograph of an estate in Córdoba shows the usual unit: white precast panels to door height, grey profiled metal sheet above, a low gable hidden behind a stepped front, one large door (esp-38). Older sheds have fibre-cement roofs. One national pattern is copied to every region.

## `esp-galicia`: Galicia

Wet, green, granite. Settlement is scattered: thousands of hamlets and single houses, not compact villages (esp-21). 83% of residential buildings hold one dwelling.

- **Detached house** (66% of residential buildings, split by judgement).
  - Older houses: granite rubble or ashlar, two storeys, a timber balcony or gallery on the sunny side, roof of clay tile in the west and south or slate in Lugo and the north.
  - Post-1960 houses: rendered concrete block or hollow brick, often two storeys over a garage. A share stay unrendered for years, with bare brick or block and fibre-cement roofs (esp-21).
  - Colours: white and cream render, grey granite, bare red-brown brick. Roofs terracotta or dark grey slate.
  - A quarter of single-dwelling buildings predate 1941, more than in any region but the Cantabrian north and the interior north.
- **Terrace row** (22%).
  - Town and village rows, two or three storeys, narrow fronts.
  - Santiago: bare granite ashlar fronts over arcades, iron balconies, white joinery (photograph esp-42).
  - The coast towns: the upper floors carry a full-width gallery of white-painted timber and glass (esp-25).
- **Apartment** (12% of buildings, but 57% of units are in buildings of three or more storeys).
  - 3–10 storeys, five the usual height above three.
  - The A Coruña seafront shows the regional mark at full size: five to seven storeys of white glazed galleries over a stone arcade, built 1870–1884 (esp-25, photograph esp-41). Later blocks repeat the stacked glazed gallery in aluminium.
  - Walls: render, granite cladding, some facing brick. Roofs: pitched in slate or tile judged commoner than flat, because of the rain. No statistic.
  - Newer than elsewhere: 23% of buildings with five or more units date from 2002–2011.
- **Shop and commercial; office.** National pattern.
- **Industrial.** National pattern.
- **Rural and farm.**
  - Granite farmhouse with byre below and dwelling above; outbuildings of the same stone.
  - The raised granary (hórreo) stands beside almost every old farmhouse: about 100,000 in Galicia, long and narrow, of granite and timber under a two-slope roof (esp-17, esp-12).
  - Country manors (pazos) with dovecotes are the grand end of the same tradition (esp-34).
  - Recent byres and stores: concrete block under fibre cement.

## `esp-cantabrian-north`: Cantabrian north and Basque-Navarrese country

Asturias, Cantabria, the Basque Country and Navarre. Oceanic climate on the coast; the south of Navarre and Álava is dry Ebro country (esp-10).

- **Detached house** (48%).
  - The model is the farmhouse: a broad stone block of two or three floors under one low tiled roof with deep eaves, and a timber balcony facing the sun (esp-13, esp-15, esp-22).
  - 20th-century villas copy it: white render, stone corners, dark timber, red tile.
  - Western Asturias uses slate (esp-22).
  - 36% of single-dwelling buildings predate 1941, the oldest house stock in Spain.
- **Terrace row** (26%).
  - Old-town and village rows of two to four storeys with timber balconies, later glazed bay windows. Render and stone, red tile.
- **Apartment** (26% of buildings; 81% of units are in buildings of three or more storeys).
  - The Basque Country is the extreme case in Spain: only 8% of main dwellings are single-family houses (esp-5), 43% of census units are in buildings of 6–9 storeys, and only 48% of residential buildings hold one unit (esp-1, esp-2).
  - 3–14 storeys; six to nine is common.
  - Walls: facing brick and render in roughly equal parts, by judgement. Recent blocks have coloured panel fronts (photograph esp-40, a weak reference).
  - Roofs: tiled hips and gables are judged as common as flat roofs.
- **Shop and commercial; office; industrial.** National pattern. The Bilbao estuary and the Asturian valleys have old heavy-industry sheds in brick with sawtooth roofs; no source was opened for them.
- **Rural and farm.**
  - **Caserío (baserri):** Basque Country and north Navarre. Stone walls, three floors (byre and kitchen, bedrooms, loft), gently sloping roof once of wood shingle and now of tile, large eaves on the front, often a hip on the north end. Old half-timbered fronts were stained red with white infill (esp-13). The museum farmhouse in the photograph has a dark boarded timber front and a roof pitch near 20° (esp-39); boarded fronts are rare today.
  - **Casa montañesa:** Cantabria, east Asturias, north Castilla y León. Rubble walls with dressed corners, two floors, a timber balcony set between projecting side walls, dark brown timber (esp-15).
  - **Asturian houses:** stone, two floors, an upper timber gallery, two-slope roof of tile or slate (esp-22). About 30,000 granaries, the square ones with pyramid roofs (esp-17).

## `esp-interior-north`: northern Meseta and Ebro valley

Castilla y León, Aragon and La Rioja: high plains with cold winters, the dry Ebro basin, and mountains on three sides.

- **Detached house** (26%).
  - Mostly houses on village edges and post-1980 chalets in brick or render. Looks are judgement.
- **Terrace row** (62%).
  - The village house in a row, one to three storeys, small windows, curved clay tile.
  - Plains (Tierra de Campos, the Duero lands): adobe and rammed earth, bare or mud-rendered, with brick trim (esp-30, esp-12).
  - Mountains and the west: stone. The Sierra de Ayllón villages, shared with Guadalajara and Madrid, are slate-walled and slate-roofed, dark grey to near-black (esp-20).
  - Aragon: brick and stone; many three-storey houses (24% of residential buildings have three storeys, the highest share of any community; esp-1).
  - One photograph (esp-43): a two-storey village house in Valladolid province, worn ochre render over stone, hipped roof of pale curved tile, three balcony doors with roller blinds.
  - 28% of single-dwelling buildings predate 1941.
- **Apartment** (12% of buildings; 60% of units are in buildings of three or more storeys).
  - Facing brick in reds, browns and buffs is judged the usual wall in Zaragoza, Valladolid, Burgos and Logroño. No statistic.
  - 3–12 storeys; three and four are the common heights.
- **Shop and commercial; office; industrial.** National pattern.
- **Rural and farm.**
  - Earth-walled yards and barns; round and square dovecotes are the mark of Tierra de Campos (esp-30, esp-12).
  - Stone byres and summer huts (bordas) in the Pyrenees; herders' buildings in the Cantabrian and Iberian ranges (esp-11).
  - Large modern steel sheds for grain and livestock.

## `esp-interior-south`: La Mancha and Extremadura

The emptiest and lowest-built part of Spain. 87% of residential buildings hold one dwelling; over half of main dwellings are single-family houses (esp-5).

- **Detached house** (18%).
  - Houses on plots at town edges, one storey common. Whitewashed render, clay tile. Judgement.
- **Terrace row** (74%).
  - Whitewashed rows of one and two storeys on wide streets, with few and small windows behind iron grilles, and a large door to a yard.
  - Walls underneath are rammed earth, brick or stone; what shows is lime wash. The compact whitewashed village is noted for Albacete (esp-12).
  - 36% of residential buildings have one storey.
  - Exceptions: slate villages in north Guadalajara (esp-20) and stone villages in the hills of north Cáceres.
- **Apartment** (8% of buildings; 36% of units are in buildings of three or more storeys).
  - The smallest blocks in Spain: 72% of buildings of three or more storeys have exactly three.
  - Render and facing brick in about equal parts, by judgement.
  - The youngest: a quarter of buildings with five or more units date from 2002–2011.
- **Shop and commercial; office; industrial.** National pattern.
- **Rural and farm.**
  - Whitewashed farmsteads round a yard; the word cortijo is also used in Extremadura (esp-16).
  - Windmills and stone field shelters in La Mancha (esp-11, esp-12).
  - Modern sheds as elsewhere.

## `esp-madrid`: Madrid

One community, almost one city. 85% of census units are in buildings of three or more storeys, and only 14% of main dwellings are single-family houses (esp-1, esp-5). Only 5% of residential buildings predate 1941.

- **Apartment** (28% of buildings).
  - **Facing brick** is the mark of the city: red, brown and buff brick on blocks from the 1950s to today. The public estates of 1956–1966 were built in brick because it was sturdy and cheap to keep (esp-28). A 1989 photograph of Moratalaz shows a long seven-storey red-brick block beside grey-green slabs (esp-36). The 0.65 brick share is judgement.
  - Heights: five storeys is the commonest above three; 10% of census units are in buildings of ten or more storeys, the highest share of any community (esp-1). The 19th-century extension was allowed three storeys in 1860, four in 1864 and five plus an attic from 1867 (esp-32).
  - Old centre: courtyard tenements with access galleries from the 17th–19th centuries (esp-18); rendered fronts with iron balconies.
  - Estates: slab blocks, H-plan blocks and towers of 1961–1980 (42% of buildings with five or more units).
  - Roofs: flat on most post-1960 blocks; tiled on the older centre. Judgement.
- **Terrace row** (40%).
  - Rows of brick houses (chalets adosados) of two storeys plus attic, built 1981–2001 round every suburban town: 46% of single-dwelling buildings date from those years.
  - Older: village rows, and the one- and two-storey houses inside the 1950s estates (esp-28).
- **Detached house** (32%).
  - Suburban villas and the granite houses of the Sierra de Guadarrama, the latter often under slate. Judgement.
- **Shop and commercial.** National pattern; large shopping centres ring the city.
- **Office.** The largest office stock in Spain and its only towers above 200 m. Glass curtain walls; brick and stone-clad blocks of the 1950s–1970s in the centre. Judgement.
- **Industrial.** National pattern, in large estates along the radial motorways.
- **Rural and farm.** A small class. Granite in the sierra, slate in the north-east corner (esp-20), rendered brick on the southern plain.

## `esp-mediterranean`: Mediterranean coast and Balearic Islands

Catalonia, the Valencian Community, Murcia and the Balearics. The largest region: 2.86 million residential buildings, and 37% of all Spanish residential buildings of three or more storeys.

- **Apartment** (19% of buildings; 69% of units are in buildings of three or more storeys).
  - Flat roofs used as terraces are judged the norm (0.70). The older ones are paved in red ceramic. The CSV records them as `concrete_slab` because the vocabulary has no word for a paved terrace.
  - Walls: render in creams, ochres, whites and pinks; facing brick is common in Catalonia. By judgement.
  - Long balconies or terraces on nearly every block, with awnings.
  - Barcelona's 19th-century extension: square blocks with chamfered corners, built up on all four sides (esp-19).
  - The coast from the Costa Brava to Murcia has tall tourist blocks; the census shows 7–8% of units in buildings of ten or more storeys in Catalonia and Valencia.
  - 41% of buildings with five or more units date from 1961–1980.
- **Terrace row** (45%).
  - Narrow town and village houses of two or three storeys, balcony doors above the ground floor, louvred shutters or roller blinds, tiled roof with the ridge along the street.
  - Mallorca: bare honey-coloured rubble stone with dressed surrounds, green and dark louvred shutters, tile eaves (photograph esp-45).
- **Detached house** (36%).
  - Villas in the estates along the coast, and houses round the towns: white or ochre render, clay tile, some flat roofs.
  - Ibiza: flat-roofed white cubic houses (esp-26).
- **Shop and commercial; office; industrial.** National pattern. Barcelona and València have tall offices.
- **Rural and farm.**
  - **Masía:** the Catalan farmhouse, also found in Valencia and Aragon. Stone or adobe walls, two or three floors, tiled roof with beams across the front so that the gable faces south; slate in the Pyrenees (esp-14).
  - **Ibiza farmhouse:** thick whitewashed walls, flat roofs, cubic rooms added over time, little ornament (esp-26).
  - **Barraca:** the reed-and-clay house of the Valencia lagoon and the Ebro delta (esp-12); few remain.

## `esp-andalusia`: Andalusia, Ceuta and Melilla

The second-largest region by buildings. Hot summers; the south-east is the driest part of Europe (esp-10).

- **Terrace row** (70%).
  - The whitewashed row house of one to three storeys is the regional type. Walls are rendered and limewashed inside and out, a habit that spread with the plagues from the 14th century (esp-27).
  - Windows are few, tall and barred with iron grilles; the upper floor has balcony doors with iron balconies (photograph esp-44, Arcos de la Frontera).
  - Roofs: red or brown clay tile in the hill towns of Cádiz and Málaga (esp-27) and the west. Flat roofs in the east: clay terraces on timber beams in the Alpujarra (esp-31), slab terraces in Almería and along the coast. The 0.30 flat share is judgement.
  - Colour: white, with a painted dado or trim in yellow ochre in the lower Guadalquivir (judgement).
  - Younger than the north: only 11% of single-dwelling buildings predate 1941.
- **Detached house** (18%).
  - Coastal villas and houses at town edges; white render, tile or flat roof.
- **Apartment** (12% of buildings; 54% of units are in buildings of three or more storeys).
  - Lower than in the north and east: 63% of buildings of three or more storeys have exactly three.
  - White and cream render, facing brick in Sevilla and Córdoba by judgement, flat terrace roofs, terraces with awnings.
  - Tenements round a galleried courtyard, like Madrid's, exist in Cádiz, Granada, Málaga and Sevilla (esp-18).
- **Shop and commercial; office.** National pattern.
- **Industrial.** The national pattern was set from this region's photograph (esp-38).
- **Rural and farm.**
  - **Cortijo:** ranges round a large yard on the estates of Jaén, Córdoba and Sevilla, with pitched tiled roofs; a single block with flat terrace roofs in the eastern mountains and Almería. Walls of stone, rammed earth or adobe, rendered and whitewashed (esp-16).
  - **Cave houses** at Guadix (esp-33) are outside the table.

## `esp-canaries`: Canary Islands

Subtropical, dry on the coasts. The lowest stock in Spain: 42% of residential buildings have one storey and 44% two.

- **Terrace row** (54%).
  - Attached houses of rendered concrete block with flat concrete roofs, many self-built and extended upward floor by floor. This is judgement supported by one photograph of Las Palmas, which shows hillsides of flat-roofed cubic houses in white, cream, yellow, ochre, pink and blue (esp-37).
  - Roof terraces are grey concrete, white, or painted red-brown (esp-37).
  - Roller blinds are judged less common than on the mainland.
- **Detached house** (29%).
  - The same construction on its own plot; older and rural houses have low tiled roofs and walls of dark basalt with white lime render.
- **Apartment** (17% of buildings; 53% of units are in buildings of three or more storeys).
  - Low: 62% of buildings of three or more storeys have exactly three.
  - Painted render, flat roofs, open terraces. Over a third of buildings with five or more units date from 1981–2001, the tourism years.
- **Shop and commercial; office; industrial.** National pattern, flat roofs assumed.
- **Rural and farm.**
  - Old farmhouses are an architecture of timber as much as stone: Canary pine for balconies, galleries, doors and roof frames (esp-29). Walls are basalt rubble and lime.
  - Recent farm buildings are concrete block.

## Measured evidence from our own sites

None. 3DGeo-Tiles has built no site in Spain. When one is built, roof-form shares and roof colours from `scripts/catalogue/building_stats.py` should replace the judgement in that region's rows.

## Sources

Full details, licences and access dates are in `tables/ESP-sources.csv`. All were opened on 23 December 2026.

**Statistics**

- esp-1, esp-2, esp-3: INE, 2011 building census: storeys, construction period and units per building, by community and nationally. Downloaded as tables and aggregated to the regions.
- esp-4, esp-5: INE, main dwellings by type of building, 2020, nationally and by community.
- esp-6: Eurostat, *Housing in Europe*, 2025 edition.

**Literature**

- esp-7: Ministerio de Fomento and Instituto Juan de Herrera, analysis of the residential stock in the 2011 census (executive summary).
- esp-8: MITMA presentation of the 2020 renovation strategy (ERESEE).
- esp-9: TABULA/EPISCOPE typology page for Spain (Instituto Valenciano de la Edificación).
- esp-10: climate classes.
- esp-11 to esp-23, esp-27, esp-28, esp-30 to esp-35: Wikipedia articles in Spanish and English on vernacular types, city extensions, public housing and sheds. They are tertiary sources; each is used only for the plain facts listed in the sources table.
- esp-24: roller blinds.
- esp-25: newspaper history of the A Coruña galleries.
- esp-26: newspaper guide to the Ibiza farmhouse.
- esp-29: Universidad de La Laguna on Canarian carpentry.

**Photographs (reference only; none is copied into the repository)**

| Id | Shows | Author | Licence |
|---|---|---|---|
| esp-36 | Moratalaz, Madrid, 1989: red-brick block and slab blocks | LBM1948 | CC BY-SA 4.0 |
| esp-37 | Las Palmas de Gran Canaria from the cathedral roof | Carlos Teixidor Cadenas | CC BY-SA 4.0 |
| esp-38 | Industrial sheds, Las Quemadas estate, Córdoba | CFA1877 | CC BY-SA 4.0 |
| esp-39 | Igartubeiti farmhouse, Ezkio, Gipuzkoa | Txo | CC BY-SA 4.0 |
| esp-40 | Apartment blocks, Barakaldo, Bizkaia | Zarateman | CC0 |
| esp-41 | Avenida de la Marina, A Coruña | Jl FilpoC | CC BY-SA 4.0 |
| esp-42 | Rúa Nova, Santiago de Compostela | Luis Miguel Bugallo Sánchez | CC BY-SA 4.0 |
| esp-43 | Village house, Urueña, Valladolid | David Perez | CC BY 4.0 |
| esp-44 | Street in Arcos de la Frontera, Cádiz | Diego Delso | CC BY-SA 4.0 |
| esp-45 | Street in Valldemossa, Mallorca | Abrget47j | CC BY-SA 3.0 |

The photographs were found through the Wikimedia Commons search interface and viewed at reduced size. Author and licence are as the Commons file pages give them. Share-alike material is cited as reference and never shipped.

## Gaps

**What is not known**

- **Roof form and roof material have no statistic.** No Spanish census or register records them. Every flat/pitched share in the table is judgement. This is the weakest part of the page, and it matters most for apartments, where the flat share ranges from 0.25 (Galicia) to 0.92 (Canaries) on the compiler's word alone.
- **Wall material has no statistic.** The brick share in Madrid, the render share on the Mediterranean and the granite share in Galicia are judgement backed by one or two photographs each.
- **Detached against row houses by region.** The census counts single-dwelling buildings but not whether they are attached. The split is judgement; only the national figure for dwellings is known (esp-4).
- **Non-residential stock.** The census leaves out buildings without a dwelling. The Catastro counts properties by use, but its statistics pages did not answer (see below). The shop, office and industrial rows have no `stock_share` and copy one national pattern.
- **Colours.** Read from ten photographs and from descriptions. Three regions (interior south, Madrid houses, Mediterranean apartments) have no photograph behind their colours at all.
- **Stock after 2011.** The building census of 2011 is the last that counted storeys and periods by building in published tables that were found.
- **Units, not dwellings.** The census "inmuebles" include shops and offices inside residential buildings, so the "units in 3+ storey buildings" column slightly overstates flats.
- **Sub-areas inside regions** (the Pyrenees, the Cantabrian slope of Castilla y León, the Ebro part of Navarre, inland Catalonia, eastern against western Andalusia, eastern against western Canary islands) are described in words but have no rows of their own.
- **Window-to-wall ratios, eaves, storey heights and footprints** are the compiler's estimates throughout.

**Sources that could not be used**

- **TABULA Spain report and brochure** (Instituto Valenciano de la Edificación): the report PDF is encrypted and could not be read by the tools available. Only the country web page is cited (esp-9). The period-by-period wall and roof constructions in the report would improve the apartment rows.
- **ERESEE 2020 main document and the MITMA study that segments the stock into clusters:** the main document was too large to fetch; the cluster study was not found at a working address. Only a presentation is cited (esp-8), and only for headline figures.
- **Fomento/Instituto Juan de Herrera analysis (esp-7):** the text came through only in part, so its community tables are not used.
- **Catastro statistics** (properties by use, storeys and age): the site did not answer on three tries.
- **INE 2021 census:** the press note could not be read, and no 2021 table of buildings by storeys was found.
- **Carlos Flores and Luis Feduchi** on Spanish popular architecture: not available online; not cited. The vernacular notes rest on Wikipedia summaries instead.
- **Journal papers** on 1960s–70s facade construction and on housing estates (Informes de la Construcción; a European architectural history journal; a Granada repository thesis on Canarian housing): fetches failed on certificate errors or bot blocks. Not cited.
- **Wikipedia pages that do not exist under the names tried:** Spanish popular architecture as a whole, Galician, Castilian, Manchegan and Canarian vernacular, the Valencian barraca, the Canarian balcony. Nothing is cited for them.
- **Wikimedia Commons** rate-limited the searches. No photograph was found for Zaragoza, Barcelona, València, Sevilla, La Mancha or a row of modern terraced houses.

**What would improve the page most**

1. A built 3DGeo-Tiles site in two or three regions, to measure roof forms and roof colours.
2. The Catastro building data (use, floors, year) by province, for the non-residential classes.
3. The readable TABULA report, for wall and roof constructions by period.
4. A person who knows Spanish towns to check the brick, render and flat-roof shares.
