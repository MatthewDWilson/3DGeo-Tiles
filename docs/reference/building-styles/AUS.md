# Australia (AUS): regional building styles

Desk research, December 2026. Not yet checked by a person. Method and column definitions: [README](README.md). Data: [`tables/AUS-regions.csv`](tables/AUS-regions.csv), [`tables/AUS-classes.csv`](tables/AUS-classes.csv), [`tables/AUS-sources.csv`](tables/AUS-sources.csv). Source ids such as `aus-11` refer to the sources file.

## Summary

Australia is a country of single-storey detached houses: 72% of occupied dwellings in 2021 were separate houses, 13% attached houses and 14% flats (aus-2 to aus-9). The ordinary house is brick, mostly brick veneer on a timber frame, under a hipped roof of concrete or terracotta tile or, increasingly, coloured corrugated steel. In 1999 separate houses were 66% brick (43% veneer, 23% double brick), 17% timber and 10% fibro, with 62% tile and 35% metal roofs (aus-11). The regions differ in what replaces or joins the brick-and-tile norm: timber on stumps under iron in Queensland, double brick in Western Australia, stone in South Australia, weatherboard and red-painted iron in Tasmania, fibro and sandstone in New South Wales, cream brick and parapeted terraces in Victoria, cyclone-code concrete block in the tropical north, and corrugated iron in the arid interior. There is no built 3DGeo-Tiles site in Australia, so nothing here is `measured`. The dwelling-type shares and the wall-material figures quoted in the text are official statistics; most roof shares, all colours and all non-residential rows are judgement.

## National evidence

These figures sit behind every region.

### Dwelling structure, 2021 census

Share of occupied private dwellings (aus-2 to aus-9).

| State or territory | Separate house | Semi-detached, row, terrace, townhouse | Flat or apartment | Other |
|---|---|---|---|---|
| New South Wales | 65.6% | 11.7% | 21.7% | 0.7% |
| Victoria | 73.4% | 13.9% | 12.1% | 0.4% |
| Queensland | 74.8% | 11.7% | 12.5% | 0.7% |
| South Australia | 78.0% | 14.6% | 6.8% | 0.4% |
| Western Australia | 79.7% | 13.0% | 6.5% | 0.6% |
| Tasmania | 87.7% | 6.1% | 5.3% | 0.6% |
| Northern Territory | 66.8% | 12.7% | 17.9% | 1.7% |
| Australian Capital Territory | 63.2% | 17.2% | 19.4% | 0.1% |
| Australia | 72.3% | 12.6% | 14.2% | 0.6% |

- Counting all private dwellings, occupied or not, the national shares are 70% houses, 13% townhouses and 16% apartments (aus-1).
- Apartments in blocks of four storeys or more grew 50.9% between 2016 and 2021 (aus-16).
- `stock_share` in the classes file turns these dwelling shares into rough building shares. It counts one building per house or attached house and ten flats per block, and leaves 10% for non-residential buildings. The last two numbers are judgement.

### Wall and roof material by dwelling type, 1999

Australian Housing Survey 1999, table 8, shares worked out from the published counts (aus-11).

| Material | Separate house | Semi-detached | Flat | All dwellings |
|---|---|---|---|---|
| Walls: brick veneer | 42.8% | 48.1% | 23.0% | 40.9% |
| Walls: double brick | 23.3% | 45.3% | 66.4% | 29.9% |
| Walls: timber | 16.6% | 2.2% | 2.1% | 13.7% |
| Walls: fibro (asbestos cement) | 10.4% | 1.4% | 2.3% | 8.7% |
| Walls: steel or aluminium | 2.2% | – | 0.6% | 2.2% |
| Walls: stone | 1.3% | 0.8% | 0.7% | 1.2% |
| Walls: concrete | 1.1% | 1.1% | 3.4% | 1.3% |
| Roof: tiles | 62.3% | 71.6% | 60.8% | 62.6% |
| Roof: metal sheeting | 34.8% | 25.4% | 20.6% | 32.7% |
| Roof: fibro | 2.0% | 0.6% | 3.7% | 2.1% |
| Roof: slate | 0.3% | 0.8% | 0.5% | 0.4% |

- The survey does not split tiles into clay and concrete. That split is judgement everywhere in this survey.
- The survey has no state table for materials. State figures come from the next two sources.

### Wall material by state

- **2008, all dwellings:** brick veneer 45%, double brick 24%, timber 13%, fibro 8% nationally. Brick veneer was highest in the ACT (74%) and Victoria (61%). Timber was highest in Tasmania (27%) and Queensland (23–24%). Fibro was highest in New South Wales (11%) and Queensland (9%) (aus-10).
- **1993–94, new dwellings:** double brick 87% in Western Australia, 66% in the Northern Territory, 13% in New South Wales, 1% in Victoria and the ACT. Single-skin brick (veneer) 97% in the ACT, 88% in South Australia, 86% in Victoria. Timber 14% in Tasmania (aus-12).
- **History:** timber was 55% of dwellings in 1911 and brick 25%. Brick passed timber in 1966 and reached 65% in 1994. Fibro peaked at 16% in 1961 (aus-12).
- **New dwellings now:** the commonest house roof is metal in every state and territory. The commonest house wall is brick veneer everywhere except Western Australia (cavity masonry) and the Northern Territory (concrete block). These are labels from NatHERS certificates, not shares (aus-14).

### Age of the stock

- In 1999, 57% of dwellings were 20 or more years old. Tasmania had the most dwellings over 50 years old (23%) and the Northern Territory the most under five (13%) (aus-11).
- The `eras` cells on the house rows scale the 1999 age bands by state to the 2021 dwelling count. They ignore demolitions and so overstate the oldest band a little.
- The average new dwelling grew from 155.6 m² to 199.5 m² in the fifteen or so years before 2003 (aus-13).

### What is judgement throughout

- Roof forms. No source gives shares. Hipped roofs dominate post-war suburbs in every photograph and description read.
- Roof and wall colours. Hex values are the compiler's reading of ten Wikimedia Commons photographs (aus-44 to aus-53) and of colour names in two heritage guides (aus-35, aus-37). They are not measured.
- Window ratios, window rhythm, eaves, storey heights and footprints.
- Veranda and balcony shares.
- Shutters: left empty. No evidence was found.
- Every share in the shop, office, industrial and farm rows.

## Regions

| Region | Units | Climate | Why it is distinct | Confidence |
|---|---|---|---|---|
| `aus-new-south-wales` | AU-NSW, AU-ACT | Cfa, Cfb | Brick and tile, the largest fibro stock, sandstone and stucco terraces, the most apartments | medium |
| `aus-victoria` | AU-VIC | Cfb, Csb, BSk | Brick veneer and weatherboard, cream brick, parapeted polychrome terraces | medium |
| `aus-queensland` | AU-QLD | Cfa, Cwa, Aw, Am, BSh, BWh | Timber houses on stumps with verandas and metal roofs | medium |
| `aus-south-australia` | AU-SA | Csa, Csb, BSh, BSk, BWh | Stone villas under iron, almost no apartments | medium |
| `aus-western-australia` | AU-WA | Csa, Csb, BSh, BWh, Aw | Double brick, hipped roofs, limestone | medium |
| `aus-tasmania` | AU-TAS | Cfb, Csb | Weatherboard, red-painted iron roofs, Georgian brick and sandstone | medium |
| `aus-tropical-north` | AU-NT | Aw, BSh, BWh | Post-1974 cyclone-code block and metal, older elevated fibro houses | low |
| `aus-arid-interior` | none listed | BWh, BSh, BSk | Corrugated iron and fibro in small inland towns, dugouts | low |

Notes on the boundaries:

- **State lines are a compromise.** The real boundaries follow climate. Under the README rule each state is listed with the region that holds most of its buildings.
- **`aus-tropical-north`** also describes far north Queensland (Townsville, Cairns) and the Kimberley and Pilbara in Western Australia. Those places are listed with their states.
- **`aus-arid-interior`** is the dry inland part of five states and territories. None of them has most of its buildings there, so the region has no unit. It is kept because a site at Broken Hill, Alice Springs or Kalgoorlie would look wrong with any coastal style.
- **The ACT is merged with New South Wales.** Canberra is newer and more uniformly brick veneer than Sydney, but a Canberra street reads as a New South Wales brick-and-tile suburb.
- **Northern New South Wales** (the coast north of about Grafton) has Queensland-style timber houses (aus-18). It stays with its state.
- Climate classes are from aus-34. That source gives no class for Canberra; Cfb is the compiler's addition.

## aus-new-south-wales: New South Wales and the ACT

Sydney, Newcastle, Wollongong, Canberra. The most urban region: 21.7% of New South Wales dwellings are flats (aus-2).

### detached_house

- **Form:** single storey, hipped or hip-and-gable roof at 18–35°, eaves of 0.3–0.6 m. Two-storey houses are common only in post-1990 estates.
- **Eras that look different:**
  - Federation (1890–1915): dark red or brown face brick, steep terracotta tile or slate roof, timber veranda, white trim (aus-20, aus-38).
  - Inter-war bungalow (1915–1940): face brick with roughcast, low gables in tile or iron, then cream or straw-coloured brick under medium-pitched terracotta tile (aus-38).
  - Post-war (1945–1970): fibro on a timber frame with cover battens over the joints, or red-brown brick veneer under tile (aus-21, aus-11).
  - Project homes since 1970: brick veneer, concrete tile, then coloured metal roofs.
- **Walls:** brick about two thirds. Fibro was 11% of dwellings in 2008, the highest of any state (aus-10). Weatherboard is commonest in older inland and coastal towns.
- **Roofs:** tile is still the majority; metal is the commonest roof on new houses (aus-14).
- **Canberra:** government-built houses of two or three bedrooms, 80–130 m², in unpainted brick veneer on a few repeated plans. Early post-war types include weatherboard, fibro and precast concrete (aus-30). Brick veneer was 74% of ACT dwellings in 2008 (aus-10).
- **Colours (judgement):** red and brown brick, cream brick, white and cream paint on fibro and weatherboard; terracotta, charcoal and grey roofs.

### terrace_row

- **Old terraces:** inner Sydney, 1840s–1900s. Two or three storeys, brick with painted stucco, some in sandstone. Pitched roofs visible from the street, often with dormers; parapets are less common than in Melbourne. Cast-iron balconies, often over the footpath (aus-19, aus-28).
- **The majority by count:** post-1970 brick townhouses and villa units, one or two storeys, tile or metal roofs.
- **Photograph:** stuccoed terraces painted cream and pink with dark iron balconies at Potts Point (aus-46).
- Nationally in 1999 attached houses were 45% double brick and 48% brick veneer, with 72% tile roofs (aus-11).

### apartment

- **The commonest block:** the three-storey brick walk-up of the 1960s and 1970s, with a narrow footprint and a tiled hip roof or a flat roof. Campsie alone has hundreds (aus-42).
- **Since about 1990:** concrete-framed blocks of 4–30 storeys and more with rendered, panel and glass walls and flat roofs. Concrete panel is the commonest wall of new New South Wales apartments (aus-14).
- Nationally in 1999 flats were 66% double brick with 61% tile roofs (aus-11).

### shop_commercial, office, industrial, rural_farm

- **Shops:** one- and two-storey high-street rows with a parapet and a cantilevered awning over the footpath, in brick or render; shopping centres and retail sheds in concrete panel since the 1970s. Judgement.
- **Offices:** glass and precast towers in central Sydney, Parramatta and North Sydney; brick and concrete low-rise elsewhere. Height limits of about 45 m lasted until the late 1950s (aus-29). Sandstone public buildings give central Sydney its warm yellow-brown stone (aus-28).
- **Industrial:** steel portal sheds in profiled metal, tilt-up concrete panel units (aus-32), older brick factories with sawtooth roofs.
- **Farm:** weatherboard, fibro or brick homesteads with verandas; corrugated-steel machinery and shearing sheds (aus-22, aus-54).

## aus-victoria: Victoria

Melbourne, Geelong, Ballarat, Bendigo.

### detached_house

- **Walls:** brick veneer was 61% of dwellings in 2008 (aus-10) and 86% of new dwellings in 1993–94, with double brick only 1% (aus-12). Weatherboard is the second material, common in every era up to the 1960s (aus-35).
- **Eras that look different** (aus-35):
  - Victorian (1840–1901): hipped roof in slate or corrugated iron, face or rendered brick or square-edged weatherboard, front veranda with cast iron.
  - Queen Anne and Edwardian (1895–1915): steep terracotta tile roof with a street-facing gable, red brick, cream-painted weatherboard.
  - Bungalow and inter-war (1910–1939): gabled roofs in terracotta tile or red- or green-painted iron; red brick, render, roughcast or weatherboard; porches replace verandas.
  - Post-war (1945–1965): the triple-fronted brick veneer, single storey, with large mass-produced windows; weatherboards painted cream or ivory.
- **Cream brick** veneer is a post-war type (aus-17); that it marks Melbourne's middle suburbs is judgement.
- **Roofs:** concrete and terracotta tile in the majority, metal on Victorian-era houses and on new ones (aus-14).
- **Colours:** the guide names cream, buff, brown, deep red and deep green for pre-war paint, and white, off-white and cream with bright feature walls after 1945 (aus-35). Hex values are the compiler's judgement.

### terrace_row

- **Old terraces:** inner Melbourne, 1850s–1890s. One or two storeys behind a small front yard and iron fence. A decorated parapet hides the iron roof. Polychrome brick in brown, red and cream, or render; cast-iron lace in matching sets (aus-19, aus-31).
- **Photographs:** two-storey Fitzroy and Abbotsford terraces with brown and cream patterned brick, cream or grey rendered parapets and green or cream ironwork (aus-47, aus-51).
- **The majority by count:** post-1970 brick units and townhouses.

### apartment

- 1960s–1970s walk-up flats in cream and brown brick with flat or low hipped roofs; concrete towers in and around central Melbourne since 2000. Melbourne has the most skyscrapers of any Australian city (aus-29). Shares are judgement.

### shop_commercial, office, industrial, rural_farm

- **Shops:** Victorian two-storey shop rows in polychrome or rendered brick with parapets and post verandas or awnings (aus-31); otherwise the national pattern.
- **Offices, industrial:** national pattern. Polychrome brick also appears on older factories and breweries (aus-31).
- **Farm:** weatherboard and brick farmhouses, some bluestone in the Western District; corrugated-steel sheds. Judgement.

## aus-queensland: Queensland

Brisbane, the Gold and Sunshine Coasts, Toowoomba, Townsville, Cairns.

### detached_house

- **The Queenslander:** a timber-framed, timber-clad house raised on stumps, with verandas on one to three sides and a steep corrugated-iron roof, gabled, hipped or pyramid. Built from the 1840s to the Second World War; catalogue designs were common from the 1900s to the 1930s (aus-18).
- **High-set and low-set:** many houses stand a full storey above the ground. The under-storey is open, battened or built in later, so a one-storey house reads as two (aus-18).
- **Post-war (1945–1960):** low-set houses in narrow chamferboard or fibro under corrugated iron, or brick under tile; verandas shrink to a small porch (aus-37, aus-18).
- **Since the 1960s:** low-set brick veneer on a slab, the same as the southern states, usually under a metal roof (aus-18, aus-14).
- **Walls:** timber 23–24% and fibro 9% of dwellings in 2008 (aus-10). In Brisbane the protected "timber and tin" character stock is the pre-1947 housing (aus-43).
- **Colours:** the Toowoomba guide names warm stone, pale apricot and tobacco red walls with Indian red roofs and deep green trim before 1940, and pale blue with lemon after 1945; iron roofs were left silver or painted red or green (aus-37).
- **Photographs:** a high-set white weatherboard house with a front gable and picket fence (aus-44); a low-set house with a dark red corrugated hip roof, full-width veranda and cream walls (aus-45).
- Roof-material shares are judgement. No state roof statistics were found.

### terrace_row

- Terraces barely exist. An 1885 Act set a minimum frontage of about 10 m and ended them (aus-19). The class is post-1970 townhouses and duplexes in brick and render under metal or tile.

### apartment

- Brick walk-ups in Brisbane; rendered concrete towers on the Gold Coast with deep balconies. Concrete panel is the commonest wall and concrete the commonest roof of new apartments (aus-14). Shares are judgement.

### shop_commercial, office, industrial, rural_farm

- **Shops and hotels:** older ones are timber with deep verandas over the footpath; otherwise the national pattern. Judgement.
- **Farm:** timber homesteads on stumps with verandas, corrugated-steel sheds. Judgement.
- **North of about Mackay:** cyclone-rated concrete block houses as in `aus-tropical-north`. Judgement; no source was read for north Queensland.

## aus-south-australia: South Australia

Adelaide, Mount Gambier, the Barossa towns.

### detached_house

- **Stone:** from the 1830s to the 1920s Adelaide built in local sandstone, limestone and bluestone, often with brick or rendered trim around openings (aus-36). Stone was only 1.3% of separate houses nationally in 1999 (aus-11); most of that is here. The 10% share for this region is judgement.
- **Form of the stone villa:** single storey, hipped corrugated-iron roof, a veranda across the front with iron or timber posts.
- **Federation and inter-war:** red brick with stone or render detail, terracotta tile or iron; low-pitched bungalows with wide eaves and big verandas (aus-36, aus-17).
- **Post-war:** brick, and the semi-detached cottages of the South Australian Housing Trust (aus-17). Brick veneer was 88% of new dwellings in 1993–94 (aus-12).
- **Photographs:** a two-storey villa in grey-brown stone with red brick quoins, red corrugated roof and a two-level iron veranda (aus-52); post-war houses in orange-cream brick with low hipped roofs in green and brown tile (aus-49).

### terrace_row

- 14.6% of dwellings, the highest state share after the ACT (aus-5): row cottages in stone and brick, Housing Trust pairs, later home units.
- Adelaide terraces rarely have Melbourne-style parapets, and party walls often do not show, so a row reads as one large house. Ironwork is lighter (aus-19).

### apartment

- Only 6.8% of dwellings (aus-5). Brick walk-ups and a few recent towers in central Adelaide and Glenelg. Judgement.

### shop_commercial, office, industrial, rural_farm

- **Shops:** stone shopfront rows with post verandas in the older suburbs and country towns; otherwise the national pattern. Judgement.
- **Farm:** stone farmhouses and outbuildings in the settled districts, corrugated-steel sheds. Judgement.

## aus-western-australia: Western Australia

Perth, Fremantle, Mandurah, Bunbury, Albany.

### detached_house

- **Double brick:** two leaves of brick with a cavity and no timber frame. It was 87% of new dwellings in 1993–94 (aus-12), is still the commonest wall of new houses (aus-14), and an industry report calls its dominance unique to Perth (aus-41).
- **Form:** single storey, hipped roof, on a sand pad. 79.7% of dwellings are separate houses (aus-6).
- **Eras** (aus-39):
  - Weatherboard cottages (to about 1915): timber walls, hipped corrugated-iron roof, full-width veranda.
  - Federation (1890–1915): brick with roughcast and stucco, terracotta tile, wide verandas; limestone footings and walls around Fremantle (judgement for the limestone).
  - Inter-war (1915–1940): brick, often rendered, in light tones; low gabled or hipped roofs in Marseilles tile or iron.
  - Post-war and ranch (1945–1980): brick with tiled roofs and extended eaves.
- **New estates:** rendered or face brick, light grey and off-white metal roofs or terracotta-coloured tile (aus-48, aus-53).
- **Outside Perth:** framed houses clad in fibro or weatherboard are commoner. Judgement.

### terrace_row

- A few stuccoed terraces from the 1890s–1900s gold boom with high parapets (aus-19). The class is mostly post-1970 villas, duplexes and townhouses in double brick.

### apartment

- Only 6.5% of dwellings (aus-6). Cavity masonry is the commonest wall of new apartments too (aus-14). Brick walk-ups and concrete towers along the river and coast. Judgement.

### shop_commercial, office, industrial, rural_farm

- National pattern. Farmhouses in the wheatbelt are brick and fibro. Judgement.

## aus-tasmania: Tasmania

Hobart, Launceston, Devonport, Burnie.

### detached_house

- **Walls:** timber was 27% of dwellings in 2008, down from 30% in 2005, the highest of any state (aus-10). Timber was still 14% of new dwellings in 1993–94 (aus-12).
- **Stock:** 87.7% of dwellings are separate houses (aus-7), and the stock is old: 23% of dwellings were over 50 years old in 1999 (aus-11).
- **Form:** single storey, hipped or gabled corrugated-iron roof, weatherboard or brick walls, brick chimneys. The pitch is a little steeper than on the mainland (judgement).
- **Old towns:** Georgian brick and sandstone cottages and houses from the 1820s–1840s (aus-17, aus-40).
- **Photograph:** a conjoined brick cottage in Battery Point, painted, with a red-painted iron roof, a dormer and white external shutters (aus-50).
- Roof shares are judgement. Metal is the commonest roof of new houses (aus-14).

### terrace_row

- Only 6.1% of dwellings (aus-7). Early attached brick cottages under one roof in Battery Point; a few Melbourne-style terraces in Launceston (aus-19); later brick units.

### apartment

- Only 5.3% of dwellings (aus-7); few blocks reach three storeys. Fibre cement is the commonest wall of new apartments (aus-14).

### shop_commercial, office, industrial, rural_farm

- **Shops:** main streets of Georgian and Victorian brick and sandstone; otherwise the national pattern. Judgement.
- **Farm:** timber, sandstone and brick farm buildings, corrugated-iron roofs. Judgement.

## aus-tropical-north: Northern Territory and the tropical north

Darwin, Palmerston, Katherine. Evidence is thin; confidence is low.

### detached_house

- **Almost nothing is older than 1975.** Cyclone Tracy destroyed about 80% of Darwin's houses in December 1974. The city was rebuilt to a new code, with 3,000 new homes in the northern suburbs within about a year, and housed nearly its earlier population by 1978 (aus-27).
- **Walls now:** concrete block is the commonest wall of new houses (aus-14). In 1993–94, 66% of new dwellings were recorded as double brick, which here means masonry (aus-12).
- **Roofs:** metal (aus-14). Tile is rare (judgement).
- **Older type:** light framed houses clad in fibro, raised on piers, with banks of louvre windows. A pre-war fibro house in Darwin is the lead photograph of aus-21. How many survive is not known.
- **Form (judgement):** low-pitched hipped or gabled roofs with wide eaves, single storey at ground level or one storey raised over an open under-storey.

### terrace_row and apartment

- 12.7% of dwellings are attached and 17.9% are flats (aus-8), high shares for a small city. Block and concrete walls, metal or slab roofs, open-air stairs and balconies. Judgement.

### shop_commercial, office, industrial, rural_farm

- Mostly post-1974 block, concrete and metal. Pastoral station buildings in steel and fibro. Judgement.

## aus-arid-interior: the arid interior

Broken Hill, Alice Springs, Kalgoorlie, Mount Isa, Coober Pedy. Evidence is very thin; most cells are empty.

- **Climate:** hot desert and semi-arid: BWh at Alice Springs and Coober Pedy, BSk at Broken Hill (aus-24, aus-25, aus-26).
- **Houses:** light framed houses clad and roofed in corrugated iron, later fibro, then brick veneer and block. This is the compiler's judgement, supported only by the general account of corrugated iron in Australian building (aus-22).
- **Main streets:** one- and two-storey shops and hotels with corrugated-iron balconies and awnings over the footpath are characteristic of Broken Hill (aus-24).
- **Dugouts:** many Coober Pedy residents live in homes excavated into the hillsides, with little or nothing above ground (aus-26).
- **Stations:** homesteads with outbuildings (aus-54), shearing sheds with raised slatted floors and ramps (aus-33), in corrugated steel (judgement).
- **Terraces, apartments, offices:** no evidence found; rare.

## Measured evidence from our own sites

None. There is no built 3DGeo-Tiles site in Australia.

## Sources

Fifty-four sources are listed in [`tables/AUS-sources.csv`](tables/AUS-sources.csv). All were opened on 23 December 2026.

- **Statistics (13):** the 2021 census housing release and the eight state and territory QuickStats pages (aus-1 to aus-9); the 2008 household survey page on outside wall material (aus-10); the Australian Housing Survey 1999 (aus-11); Australian Social Trends 1995 (aus-12); Year Book Australia 2003 (aus-13).
- **Datasets (2):** the CSIRO Australian Housing Data portal (aus-14, aus-15), built on NatHERS energy-rating certificates for new dwellings.
- **Literature (29):** heritage and style guides from the Heritage Council of Victoria, the City of Adelaide, Toowoomba Regional Council, Inner West Council, the City of Cockburn, Heritage Tasmania and Brisbane City Council (aus-35 to aus-40, aus-43); an AHURI brief (aus-16); an industry report on Perth construction (aus-41); an article on Sydney walk-up flats (aus-42); and Wikipedia articles (aus-17 to aus-34, aus-54).
- **Photographs (10):** Wikimedia Commons files (aus-44 to aus-53), each with page URL, author and licence. They were viewed as small previews to read form and colour. None is copied into the repository.

Three PDF sources (aus-11, aus-35, aus-41) were read by extracting their text; tables in aus-11 were recomputed from the published counts.

Wikipedia is a weak source for shares. It is used here for descriptions of types and for dates, not for numbers, except the Cyclone Tracy figures.

## Gaps

What is not known:

- **Roof material by state.** No official state table of roof material was found. Every regional roof share is judgement, anchored on the 1999 national figures and on the commonest roof of new houses.
- **Wall material by state, in full.** Only the highest values per material were readable for 2008. The full state table (ABS 4602.0.55.001, tables 2.9 and 2.10) was not reached: the downloads page returned an error.
- **Clay against concrete tile.** No source separates them.
- **Roof forms.** No statistics anywhere.
- **Colours.** Ten photographs and two guides. No measurement.
- **Shutters.** Left empty. Roller shutters are said to be common in Adelaide and Perth, but no source was read.
- **Non-residential classes.** Shops, offices, industrial and farm rows are judgement with a little literature. No building register or typology study was found.
- **Tropical north.** Nothing specific to Darwin housing design could be opened. The account rests on the cyclone history, the new-dwelling labels and one statistic from 1993–94. North Queensland and the Kimberley were not researched separately.
- **Arid interior.** Three town articles. No housing statistics for the inland towns were extracted.
- **Apartments.** The census class includes one- and two-storey blocks, but the survey class starts at three storeys. The census has storey bands that would fix this; that table was not opened.
- **Building counts.** The census counts dwellings, not buildings. `stock_share` rests on two assumed numbers.
- **Era shares.** Built from a 1999 survey and a 2021 count; demolitions are ignored.

Fetches that failed and are not cited:

- ABS: the 4602.0.55.001 downloads page (HTTP 502); the state table "Dwelling structure by state and territory" (a spreadsheet, not opened).
- CSIRO Australian Housing Data: the walls and roofs dashboards opened, but their charts are drawn by script and no numbers came through.
- Geoscience Australia NEXIS (building exposure with wall and roof types): the agency page returned 404 and the data.gov.au page 403. This dataset is the most likely source of wall and roof shares by state and should be tried again.
- YourHome (Australian Government guide to construction systems): 403.
- PlanSA "Style Identification Advisory Guidelines" (South Australian house styles): 403.
- Heritage Council of Victoria web pages for single periods: 404; the PDF guide was used instead.
- University of Tasmania "Companion to Tasmanian History" (shelter and architecture entries): 403.
- City of Subiaco architectural style guide: 404. Townsville heritage character guide: 403.
- Darwin: NT Independent article on elevated houses (503, twice); CSIRO Darwin Living Lab page (403); National Archives page on the Darwin Reconstruction Commission (403); an inkl article (403); an Architecture & Design article (opened, body text missing).
- Master Builders WA page on brick (404). Allhomes article on Canberra red brick houses (404).
- C. Pickett, "The 'six-pack': the past and present of walk-up flats" (Australia ICOMOS, 2009): the PDF opened but its text could not be extracted.
- State Library of Queensland "Architectural styles": opened, but it holds no style descriptions.
- Wikimedia Commons API: rate-limited (429). Category pages and file pages were read through the web instead, and only ten photographs were viewed.
