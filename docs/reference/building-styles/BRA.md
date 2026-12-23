# Brazil (BRA)

Desk research by a software agent, 23 December 2026. Not yet checked by a person. Method and column definitions: [README](README.md). Data: [`tables/BRA-regions.csv`](tables/BRA-regions.csv), [`tables/BRA-classes.csv`](tables/BRA-classes.csv), [`tables/BRA-sources.csv`](tables/BRA-sources.csv). Source ids such as `bra-3` refer to the sources file.

## Summary

Brazil's ordinary building is a small masonry house of one or two storeys: hollow clay block on a light concrete frame, rendered and painted, under clay tiles or fibre-cement sheet. About 83% of dwellings are houses and 17% flats (2025). Nine dwellings in ten have rendered masonry walls. What changes from region to region is the roof and the exceptions to masonry. In the Southeast three dwellings in four have a concrete slab, and one in four has nothing above the slab, so flat grey roofs are common. In the North and Northeast most roofs are tiles or sheets on timber with no slab. Timber walls are common only in the Amazon (19% of dwellings) and the South (12%). A large share of the stock is self-built, in stages, often left unrendered on the sides; 8% of Brazilians lived in favelas in 2022, and over a third in Amazonas. The survey uses six regions. Wall, roof-structure and dwelling-type shares rest on official statistics by state. Roof forms, the split between clay tile and fibre cement, colours, windows and storey heights are the compiler's judgement, helped by a dozen photographs. Brazil is the project's main case of sites without LiDAR, so the storeys, footprints and roof forms here matter more than elsewhere, and they are the weakest part of the page: read the [gaps](#gaps) first.

## How to read this page

- **Shares** in the class tables are of buildings in that class and region. Where a number comes from statistics, the text says which survey and year. Everything else is an estimate.
- **Statistics are for dwellings, not buildings, and not by class.** The household survey (PNAD Contínua) gives wall and roof material for all dwellings in a state. A flat in a tower counts once per flat. The page says where this matters.
- **"Tile" in the statistics means any tile or sheet.** PNAD's roof classes are *tile without slab*, *tile over slab*, *slab only* and *other*. Clay tile, fibre-cement sheet and metal sheet are all "tile". The split between them in this survey is judgement.
- **Formal and informal.** Where both are common they are described separately. In the tables, self-built wall-to-wall houses sit mostly under `terrace_row`, and free-standing houses, formal or not, under `detached_house`.
- **Vocabulary.** Unrendered hollow clay block is `brick`. Corrugated fibre-cement sheet is `fibre_cement`. A bare concrete roof slab is `concrete_slab` with roof form `flat`. Earth walls (wattle and daub, rammed earth, adobe) are `adobe`. Glazed-tile and ceramic-tile facades are `tile_hung`, for want of a closer term.
- **Colours** are hex values read by the compiler from photographs and descriptions. None is measured.

## National background

### Dwellings by type, wall and roof, 2025

PNAD Contínua, share of dwellings, percent (`bra-1`, `bra-2`, `bra-3`). Region rows are IBGE's official regions; this survey's regions differ only in moving Tocantins and separating the Federal District.

| Area | House | Flat | Masonry or earth, rendered | Masonry or earth, unrendered | Dressed timber | Tile, no slab | Tile over slab | Slab only | Other roof |
|---|---|---|---|---|---|---|---|---|---|
| **Brazil** | 82.7 | 17.1 | 89.7 | 6.5 | 3.4 | 48.9 | 32.7 | 15.6 | 2.7 |
| **North** | 91.0 | 8.7 | 71.5 | 9.9 | 17.1 | 77.8 | 9.3 | 4.1 | 8.8 |
| Rondônia | 91.9 | 8.0 | 69.9 | 4.4 | 24.0 | 90.8 | 4.9 | 1.5 | 2.7 |
| Acre | 91.4 | 8.5 | 56.3 | 6.8 | 33.8 | 71.8 | 3.2 | 0.4 | 24.6 |
| Amazonas | 83.1 | 16.8 | 71.0 | 8.7 | 19.2 | 49.7 | 13.1 | 10.0 | 27.2 |
| Roraima | 85.5 | 14.4 | 82.8 | 10.3 | 6.0 | 91.9 | 6.0 | 0.9 | 1.1 |
| Pará | 94.3 | 5.3 | 70.0 | 11.7 | 16.7 | 85.4 | 9.0 | 3.3 | 2.4 |
| Amapá | 85.6 | 14.1 | 66.2 | 11.7 | 20.9 | 83.2 | 8.9 | 4.9 | 3.0 |
| Tocantins | 96.0 | 3.8 | 87.9 | 10.6 | 0.6 | 85.5 | 11.8 | 0.4 | 2.4 |
| **Northeast** | 88.7 | 11.1 | 91.2 | 8.2 | 0.2 | 71.1 | 17.0 | 10.4 | 1.4 |
| Maranhão | 94.5 | 4.9 | 82.7 | 15.6 | 1.0 | 86.9 | 9.7 | 1.3 | 2.1 |
| Piauí | 95.6 | 4.4 | 82.8 | 16.7 | 0.0 | 91.6 | 5.4 | 2.0 | 1.0 |
| Ceará | 87.8 | 12.1 | 93.2 | 6.6 | 0.1 | 70.8 | 21.7 | 6.9 | 0.5 |
| Rio Grande do Norte | 86.0 | 13.9 | 95.4 | 4.6 | 0.0 | 71.1 | 17.3 | 9.7 | 1.8 |
| Paraíba | 83.3 | 16.3 | 96.4 | 3.5 | 0.0 | 71.2 | 17.8 | 10.0 | 1.0 |
| Pernambuco | 85.1 | 14.7 | 93.7 | 6.1 | 0.0 | 61.5 | 21.1 | 16.0 | 1.3 |
| Alagoas | 91.6 | 8.4 | 93.8 | 6.0 | 0.0 | 78.0 | 11.6 | 9.6 | 0.8 |
| Sergipe | 86.6 | 13.3 | 87.9 | 12.1 | 0.0 | 73.8 | 14.8 | 10.8 | 0.5 |
| Bahia | 89.6 | 10.3 | 91.4 | 7.6 | 0.2 | 64.9 | 18.1 | 14.9 | 2.1 |
| **Southeast** | 77.5 | 22.3 | 94.2 | 5.5 | 0.2 | 25.8 | 49.1 | 24.1 | 1.0 |
| Minas Gerais | 83.8 | 16.1 | 94.0 | 5.8 | 0.0 | 32.0 | 47.4 | 19.5 | 1.1 |
| Espírito Santo | 80.4 | 19.3 | 94.1 | 5.7 | 0.1 | 36.3 | 38.3 | 24.4 | 1.0 |
| Rio de Janeiro | 72.4 | 27.2 | 94.7 | 5.1 | 0.1 | 19.3 | 44.9 | 35.0 | 0.8 |
| São Paulo | 76.3 | 23.6 | 94.1 | 5.5 | 0.2 | 24.4 | 52.6 | 22.0 | 0.9 |
| **South** | 81.4 | 18.5 | 81.1 | 5.6 | 12.2 | 55.3 | 26.9 | 10.8 | 7.0 |
| Paraná | 83.5 | 16.4 | 83.6 | 6.0 | 9.4 | 56.7 | 30.6 | 8.7 | 3.9 |
| Santa Catarina | 79.8 | 20.0 | 78.9 | 5.1 | 14.7 | 51.1 | 33.6 | 8.0 | 7.3 |
| Rio Grande do Sul | 80.4 | 19.4 | 80.2 | 5.5 | 13.4 | 56.7 | 18.7 | 14.7 | 10.0 |
| **Centre-West** | 85.4 | 14.1 | 93.4 | 4.4 | 1.9 | 61.2 | 28.9 | 7.4 | 2.5 |
| Mato Grosso do Sul | 95.1 | 4.6 | 91.2 | 6.2 | 2.4 | 70.8 | 25.9 | 1.4 | 1.9 |
| Mato Grosso | 93.3 | 6.3 | 86.8 | 5.9 | 6.9 | 74.9 | 18.8 | 1.1 | 5.1 |
| Goiás | 87.1 | 12.2 | 96.1 | 3.7 | 0.0 | 61.4 | 33.7 | 3.6 | 1.2 |
| Federal District | 61.3 | 38.5 | 97.0 | 2.8 | 0.1 | 33.7 | 32.5 | 30.8 | 3.0 |

Notes on the table:

- "Rendered" is the *predominant* finish of the outer walls. Street fronts are finished first; side and rear walls of self-built houses often stay bare for years, so streets show more bare block than 6.5% suggests from above or from the side.
- PNAD lumps earth walls with masonry. The 2022 census found unrendered earth walls housing 0.6% of people, and timber 4.1% (`bra-5`).
- "Slab only" includes many flats, whose roof is the block's slab. For houses alone the flat-slab share is lower: the compiler takes about 0.20 in the Southeast and 0.05–0.12 elsewhere.
- "Other roof" is high in Amazonas, Acre and Rio Grande do Sul. The survey does not say what it is. Metal sheet is the compiler's reading; this is not confirmed.

### Favelas and self-building

- In 2022 the census counted 16.4 million people, 8.1% of the population, in 12,348 favelas and urban communities. Amazonas had 34.7% of its people there, Amapá 24.4%, Pará 18.8%. In the Belém urban area 55.8% of dwellings were in favelas, in Manaus 53.9% (`bra-6`).
- Favela dwellings are houses: 93.3% houses, 2.8% flats (`bra-6`).
- The 2010 census surveyed the built form of favelas (`bra-7`). Share of favela dwellings by number of storeys:

| Area | 1 storey | 2 storeys | 3 or more |
|---|---|---|---|
| Brazil | 64.6 | 30.2 | 5.2 |
| North | 97.0 | 2.8 | 0.2 |
| Northeast | 70.9 | 25.1 | 4.0 |
| Southeast | 47.4 | 44.5 | 8.1 |
| South | 92.3 | 7.7 | – |
| Centre-West | 100.0 | – | – |
| São Paulo city | 30.5 | 65.3 | 4.2 |

- The same survey: 73% of favela dwellings stood with no gap between buildings (Northeast over 82%, Southeast about 76%, South about 35%, Centre-West about 9%). Half were on flat ground; 21% on steep slopes (North 2%, Northeast and Southeast 25%).
- In São Paulo city favelas 96% of houses were masonry, and 26% of the masonry ones unrendered (`bra-7`).
- These figures are from 2010. Favelas have grown upwards since: a study of one São Paulo favela records self-built growth to four floors between 2014 and 2019, with shops on the ground floor and rented units above (`bra-13`). Photographs of Rocinha in Rio de Janeiro show three to five storeys (`bra-36`).
- Self-building is not confined to favelas. Most houses in the legal peripheries are also built by their owners in stages. No statistic for this share was found.

### Things common to all regions

- **Lots.** Federal law sets a minimum urban lot of 125 m² with a 5 m front (`bra-9`). Ordinary lots are narrow and deep. Social-housing houses of 36–38 m² stand on 200 m² lots in one São Paulo state estate (`bra-11`). Houses are built up to the side boundaries on narrow lots, behind a front wall and gate.
- **House size.** Social-housing houses are 36–54 m² (`bra-10`, `bra-11`, `bra-15`). The GEM exposure model uses 80–125 m² of floor area for one- and two-storey houses (`bra-8`). The survey takes footprints of 35–150 m².
- **Structure.** Hollow clay block with small concrete columns and beams, a concrete slab, and clay tiles at about 35% slope is the specification of a typical programme house (`bra-10`). GEM classes 59% of urban residential buildings as unreinforced masonry and 34% as confined or reinforced masonry (`bra-8`). The slab is what lets a house grow a second floor.
- **Storeys.** GEM models urban residential buildings as 38% one-storey, 56% two-storey, 5% three-storey and about 1% of four or more (`bra-8`). This is a model built from census dwelling types and expert judgement, not a count. The favela survey above points to more single-storey buildings than that outside the Southeast. This survey gives one storey as the commonest house height everywhere, with two storeys close behind in the Southeast.
- **Roof pitch.** Roman clay tiles need a slope of 30–45%, that is 17–24° (`bra-24`). Fibre-cement sheet is laid much flatter; the 5–15° used here is judgement.
- **Parapets.** Many street fronts, of houses and shops alike, end in a parapet (platibanda) that hides a low sheet or tile roof. From the street the building reads as flat-roofed. The survey records the real roof.
- **Windows.** Small, about as wide as high, steel or aluminium sliding sashes, one or two to a front, behind grilles. Colonial and timber houses have upright windows with board shutters. This is judgement from photographs; no source quantifies it, and the `shutters` column is left empty.
- **Storey height.** 2.8 m floor to floor for houses and 2.9 m for flats is the compiler's judgement. No building code or survey was opened that states it.
- **Eras.** Not filled. Brazil's towns grew mostly after 1950, but no statistic on building age was found.
- **Flats.** By count most blocks are walk-ups of three to five storeys. Towers shape the skyline of every large city. A São Paulo study treats four floors and up as vertical housing and counts 279,832 flats launched there in 1998–2008 (`bra-14`).
- **Shops.** GEM models commercial buildings as 43% one-storey, 45% two-storey, 5% three-storey, with about 110 m² per floor (`bra-8`).
- **Industry.** GEM models 1.3 million industrial buildings, all of one or two storeys, with 150–320 m² of floor area: mostly small workshops (`bra-8`).

## Regions

| Region | Units | Climate | Distinct because | Confidence |
|---|---|---|---|---|
| `bra-amazon-north` | BR-AC; BR-AM; BR-AP; BR-PA; BR-RO; BR-RR | Af, Am, Aw | A fifth of dwellings timber, many on stilts; sheet roofs; almost no slabs | medium |
| `bra-northeast` | BR-MA; BR-PI; BR-CE; BR-RN; BR-PB; BR-PE; BR-AL; BR-SE; BR-BA | As, Aw, BSh, Af, Am | Rendered masonry under clay tiles without slab; strong colours; parapet fronts; colonial rows | medium |
| `bra-southeast` | BR-SP; BR-RJ; BR-MG; BR-ES | Aw, Cwa, Cwb, Cfa, Am | Slab roofs on three dwellings in four; dense self-built districts of two to four storeys; most towers | medium |
| `bra-south` | BR-PR; BR-SC; BR-RS | Cfa, Cfb | One dwelling in eight timber board-and-batten; steeper, more often hipped roofs; settler building | medium |
| `bra-centre-west` | BR-GO; BR-MT; BR-MS; BR-TO | Aw, Am | Single-storey rendered houses on wide lots in young grid towns; few slabs; large farm sheds | low |
| `bra-federal-district` | BR-DF | Aw | Planned modernist capital: slab blocks on columns, highest flat share in Brazil | medium |

Choices made:

- **Tocantins goes with the Centre-West.** IBGE places it in the North, but its dwellings are 0.6% timber and 96% houses, like Goiás and unlike the Amazon states.
- **The Northeast is one region.** The humid coast and the semi-arid sertão differ in density, age and height, but the line between them cuts every state, and wall and roof materials are much the same. The page describes both.
- **Maranhão and Piauí stay in the Northeast.** They have the most unrendered walls (16–17%) and the fewest slabs. They could form a "Mid-North" region if a person who knows them finds the look distinct.
- **The Federal District is its own region** because the Plano Piloto looks like nowhere else. Its satellite towns, where most people live, are closer to the Centre-West.
- **Minas Gerais and Espírito Santo stay with São Paulo and Rio de Janeiro.** All four have slabs on 64–81% of dwellings.
- **Climate classes** are from the compiler's knowledge of the Köppen map. The source map paper could not be opened (see gaps), and the climate page that was opened gives no codes (`bra-28`).

## Amazon North (`bra-amazon-north`)

Hot and wet all year. Towns stand on rivers. Masonry is now the majority even here, but timber is everywhere: 34% of dwellings in Acre, 24% in Rondônia, 21% in Amapá, 19% in Amazonas, 17% in Pará. Only 5% of dwellings have a bare slab roof. Half or more of urban dwellings in Belém and Manaus are in areas the census calls favelas; these are flat (83% of favela dwellings on level ground) and low (97% single-storey in 2010) (`bra-2`, `bra-3`, `bra-6`, `bra-7`).

### Detached house

- **Formal:** single-storey rendered block house on its own lot, gable or hipped roof of fibre-cement sheet or clay tile, deep eaves, a veranda. Painted white, cream or pastel.
- **Informal and traditional:** timber house of sawn boards, on short stilts on dry land or tall stilts over water, with a gable or single-pitch roof of fibre-cement or metal sheet. Unpainted grey-brown, or painted blue, green, pink or lilac (`bra-33`, `bra-34`, `bra-35`).
- **Mix:** walls about 0.68 rendered masonry, 0.21 timber, 0.11 bare block, from the statistics. Roofs about half fibre cement, a quarter clay tile, a fifth metal: judgement.
- **Size:** one storey, 35–120 m².

### Terrace or row house

- Rows of timber stilt houses joined by plank walkways along creeks and floodplains (baixadas) in Belém, Manaus, Macapá, Altamira and Afuá, a town built wholly on stilts (`bra-18`, `bra-32`, `bra-33`).
- Wall-to-wall block houses in the drier self-built districts, mostly one storey, some two.
- Resettlement schemes replaced some stilt districts with two-storey masonry row houses, as at Vila da Barca in Belém (`bra-18`, `bra-19`).
- All shares are judgement.

### Apartment

- 9% of dwellings (Amazonas 17%, Pará 5%). Rendered concrete-frame towers in Manaus and Belém; walk-up social-housing blocks at the edges. The largest estate of the federal housing programme is in Manaus (`bra-31`).
- Form copies the national pattern.

### Shop or commercial

- One- and two-storey rendered buildings with open fronts and roller doors, sheet roofs behind a parapet. In river towns, timber shops on the boardwalks (`bra-32`).
- Copies the national pattern.

### Office

- No regional evidence. Copies the national pattern.

### Industrial

- No regional evidence. Sawmills, river port sheds and the Manaus industrial district are expected; none was documented. Copies the national pattern.

### Rural or farm

- The riverside (ribeirinho) house: timber boards, on stilts above flood level or floating on logs, a veranda facing the river, a steep gable roof once of palm thatch and now mostly of fibre-cement or metal sheet (`bra-18`, `bra-20`, `bra-35`).
- Indigenous communal houses (oca, maloca) of timber and palm thatch remain in use in the region (`bra-29`). They are not in the table.
- Shares are judgement from two photographs and descriptions.

## Northeast (`bra-northeast`)

The oldest settled part of Brazil. A humid coast with colonial ports and tower-lined beaches; a dry interior (sertão) of small towns and scattered farms. Walls are rendered masonry almost everywhere (91%), timber is absent, and 71% of dwellings have tiles on timber with no slab (`bra-2`, `bra-3`).

### Detached house

- **Formal:** single-storey rendered house, two-pitch clay-tile roof with the ridge parallel to the street, often a parapet front. Painted in strong colours: yellow, blue, green, pink, with white trim.
- **Informal:** the same house built in stages, clay block left bare on the sides. Bare walls are commonest in Piauí (17%) and Maranhão (16%).
- **Sertão fronts:** in small Bahia towns, parapet fronts are now often clad entirely in ceramic floor or wall tiles, plain or patterned, where they used to be painted with moulded relief (`bra-25`).
- **Mix:** roofs about 0.70 clay tile; slab-only roofs reach 15–16% of dwellings in Bahia and Pernambuco, mostly in the big cities.
- **Size:** one storey, 40–130 m².

### Terrace or row house

- **Colonial and 19th-century rows** in São Luís, Olinda, Salvador and Recife: houses flush with the street on narrow lots, one to three storeys, thick earth or stone walls, rendered and limewashed or faced with glazed tiles, upright shuttered openings, clay-tile roofs with the ridge along the street. São Luís has about 4,000 such properties; its small types are the door-and-window house and the "half house" with a side door and two windows (`bra-22`, `bra-23`, `bra-39`).
- **Interior towns:** rows of single-storey door-and-window houses with parapet fronts.
- **Hillside self-built districts** of Salvador and Recife: wall-to-wall block houses, 71% single-storey and 25% two-storey in 2010; a quarter on steep slopes (`bra-7`). In 2010, 26% of Salvador's people and 23% of Recife's lived in favelas (`bra-26`).
- The mix between the three is judgement.

### Apartment

- 11% of dwellings (Paraíba 16%, Pernambuco 15%). Slim towers along the seafronts; the Recife skyline shows behind Olinda's roofs in `bra-39`.
- Form copies the national pattern.

### Shop or commercial

- Copies the national pattern. In old centres, shops occupy the ground floors of colonial townhouses (`bra-22`).

### Office

- No regional evidence. Copies the national pattern.

### Industrial

- No regional evidence. Copies the national pattern.

### Rural or farm

- Small single-storey house, two-pitch clay-tile roof with wide eaves, a front veranda, whitewashed or coloured render.
- Wattle and daub (taipa de mão) on a pole frame was the house of the sertão. A photograph from Pernambuco shows bare earth walls, a clay-tile gable roof, a board door and a board shutter (`bra-40`). It is now rare: unrendered earth walls housed 0.6% of Brazilians in 2022 (`bra-5`).
- Shares are judgement.

## Southeast (`bra-southeast`)

Over 40% of Brazil's dwellings. São Paulo, Rio de Janeiro and Belo Horizonte, their vast peripheries, and the interior towns of São Paulo and Minas Gerais. The mark of the region is the concrete slab: 49% of dwellings have tiles over a slab and 24% a slab alone (35% in Rio de Janeiro state). Flats are 22% of dwellings (`bra-1`, `bra-3`).

### Detached house

- **Formal:** one- or two-storey rendered house filling a narrow lot behind a wall and gate. Clay-tile or concrete-tile roof, gabled or hipped, over a slab; newer houses hide a sheet roof behind a parapet. White, cream, beige, grey.
- **Informal:** the same lot, built in stages. Ground floor first, a slab left bare with reinforcing bars standing for the next floor, a sheet roof on the top floor when it comes. Side walls stay bare block.
- **Programme housing:** single-storey houses of 36–48 m², clay block, slab and clay tiles at 35% slope, in large estates at town edges (`bra-10`, `bra-11`). In the interior of São Paulo state, programme housing for the poorest was mostly houses (8,279 units against 1,140 flats in one region) (`bra-11`).
- **Mix:** roofs about 0.45 clay tile, 0.25 fibre cement, 0.20 bare slab. One storey is taken as commonest, with two nearly as common.
- **Size:** 40–150 m² footprint.

### Terrace or row house

- **Informal, the larger part:** favelas and dense peripheries. Houses built wall to wall (76% with no gap in 2010), hollow clay block on a concrete frame, two storeys commonest in São Paulo (65%), rising to three to five in the largest favelas. Roofs are bare slabs with water tanks or grey sheet; clay tile is rare (`bra-7`, `bra-13`, `bra-36`, `bra-37`). Street fronts are rendered and painted more often than sides; a quarter of masonry houses in São Paulo favelas were unrendered.
- **Hillsides:** a quarter of Southeast favela dwellings are on steep slopes. Buildings step down the hill and show more storeys on the low side (`bra-7`, `bra-36`).
- **Formal:** twinned houses (casas geminadas), rows of two-storey houses (sobrados) on 5 m fronts, and older workers' rows (vilas). Houses in a row or condominium (casa de vila ou em condomínio) were 5.9% in Rio de Janeiro state in the 2022 census, the most in Brazil; the report does not say whether of people or of dwellings (`bra-4`).
- **Mix:** flat 0.40, gable 0.35, single pitch 0.20; walls 0.78 rendered, 0.22 bare block: judgement anchored on the figures above.

### Apartment

- **Formal:** rendered or tile-clad concrete-frame towers of 10 to 30 storeys, with balconies on most built since about 1980 (judgement); older blocks of 4 to 12 storeys in the centres. Santos had 63% of its people in flats in 2022 (`bra-4`).
- **Social housing:** walk-up blocks of four or five storeys, plain rendered, in repeated rows.
- **Informal:** self-built buildings of three to five storeys with a flat on each floor are flats in all but name (`bra-13`).
- Commonest height by count is taken as four storeys; this is judgement supported by GEM's class counts (`bra-8`).

### Shop or commercial

- One- to three-storey buildings on the lot line, shop below and dwelling above, roller doors, signs covering the upper wall. In favelas the ground floors of main streets are shops (`bra-13`).
- Copies the national pattern.

### Office

- The country's main office districts are here (central São Paulo and Rio de Janeiro), but no source on their form was opened. Copies the national pattern.

### Industrial

- No regional evidence. Copies the national pattern.

### Rural or farm

- Whitewashed masonry farmhouses under clay tiles, in the colonial tradition of two-pitch and four-pitch tiled roofs (`bra-23`). Sheds of fibre cement and metal.
- Judgement; no source on present-day farm buildings was opened.

## South (`bra-south`)

Subtropical, with cool winters and frost on the plateau. Settled in the 19th and early 20th centuries by German, Italian, Polish and other European colonists, on forest land rich in araucaria pine. Timber is 12% of dwellings (Santa Catarina 15%), and was 27% of Santa Catarina's in 2010 (`bra-2`, `bra-15`). Self-built districts are lower and looser than elsewhere: 92% single-storey, two thirds with space between buildings (`bra-7`).

### Detached house

- **Masonry, the majority:** rendered block house of one or two storeys on a wider lot than in the Southeast, with a front garden. Clay-tile roof, hipped more often than further north, steeper.
- **Timber:** vertical boards with cover battens over the joints, a system of Slavic origin and the popular house of the South, built of pine. Also horizontal tongue-and-groove boards in better houses and prefabricated kits. One storey, on a low masonry base, clay-tile or fibre-cement roof (`bra-15`, `bra-16`). Two photographs from Paraná show turquoise-painted board-and-batten houses with hipped clay-tile roofs, white sash windows and brown board shutters (`bra-41`, `bra-42`).
- **Half-timbered (enxaimel):** timber frame with brick infill, left bare in Santa Catarina and often rendered in Rio Grande do Sul, under a steep two-pitch roof. Concentrated in the Itajaí valley (Blumenau, Pomerode, Joinville) and the old German colonies of Rio Grande do Sul, mostly rural. A small heritage share. Concrete imitations dress tourist town centres (`bra-17`).
- **Mix:** walls 0.78 rendered, 0.15 timber, 0.07 bare block; roofs about half clay tile.
- **Size:** 45–150 m²; public timber houses in Santa Catarina were 36–54 m² (`bra-15`).

### Terrace or row house

- Twinned houses and rows of two-storey houses in the cities; small timber and masonry houses close together in the self-built districts.
- Italian-settler town houses of the hills of Rio Grande do Sul: two storeys of timber boards over a masonry or stone base, steep gable to the street, upright windows, carved bargeboards (`bra-38`).
- Shares are judgement.

### Apartment

- 18% of dwellings. Towers in Curitiba, Porto Alegre and the coastal resorts. Balneário Camboriú had 57% of its people in flats in 2022 and has some of the tallest residential towers in Brazil (`bra-4`, `bra-30`). It is an outlier and should not set the regional style.
- Form copies the national pattern.

### Shop or commercial

- Copies the national pattern. Older main streets keep two-storey timber or brick buildings with the shop below (`bra-38`).

### Office

- No regional evidence. Copies the national pattern.

### Industrial

- No regional evidence. Copies the national pattern.

### Rural or farm

- Colonist farmsteads: a timber or brick house, a timber barn, small outbuildings. Roofs steeper than elsewhere in Brazil, clay tile or metal sheet.
- German valleys: half-timbered houses with brick infill. Italian hills: timber upper floors over a stone cellar (`bra-17`, `bra-38`).
- 91% of Brazil's timber-house producers are in the South and Southeast (`bra-16`).
- Shares are judgement.

## Centre-West and Tocantins (`bra-centre-west`)

The cerrado plateau and the Pantanal, with the Amazon frontier in northern Mato Grosso. Towns are young and laid out on grids. Houses are 91% of dwellings; walls are 92% rendered masonry; slab-only roofs are 2%. This is the least documented region in this survey: nothing beyond the statistics was found (`bra-1`, `bra-2`, `bra-3`).

### Detached house

- Single-storey rendered house on a wide lot, hipped or gabled roof of clay tile or fibre cement, veranda or carport in front.
- Timber houses reach 7% of dwellings in Mato Grosso, on the Amazon frontier.
- Formal and informal houses differ in finish more than in form. The one figure on informal areas: all surveyed favela dwellings were single-storey in 2010, and nine in ten stood apart from their neighbours (`bra-7`).
- **Size:** 45–150 m².

### Terrace or row house

- Twinned programme houses and short rows. No dense multi-storey self-built fabric.
- Shares are judgement.

### Apartment

- 9% of dwellings (Goiás 12%). Towers in Goiânia and Cuiabá.
- Form copies the national pattern.

### Shop or commercial

- Copies the national pattern.

### Office

- No regional evidence. Copies the national pattern.

### Industrial

- No regional evidence. Grain stores and agro-industrial sheds are expected along the main roads; none was documented. Copies the national pattern.

### Rural or farm

- Masonry farmhouses, and large metal-clad sheds and silos on the grain and cattle farms. Judgement only.

## Federal District (`bra-federal-district`)

Brasília, built from the late 1950s. Flats are 38.5% of dwellings, the highest of any state, and houses 61%. Slab-only roofs cover 31% of dwellings (`bra-1`, `bra-3`). Most residents live outside the planned core, in satellite towns; Sol Nascente was Brazil's second most populous favela in 2022 (`bra-6`).

### Detached house

- Large single-storey and two-storey houses on the lake shores; small rendered houses on planned lots in the satellite towns, with sheet or tile roofs and many slab roofs awaiting a second floor.
- Shares are judgement around the statistics.

### Terrace or row house

- Rows of houses in the planned low-rise blocks of the Plano Piloto, and wall-to-wall self-built houses in the satellite towns.
- No survey of storeys was found for the Federal District.

### Apartment

- **Plano Piloto superblocks:** each superblock is about 280 m square with a 20 m planted border and one road entrance. In the 100, 200 and 300 series the blocks have six floors over a ground floor left open on columns, so seven levels; in the 400 series, three floors over the columns. Perforated-block screens shade the facades (`bra-21`).
- The blocks are long slabs with flat roofs. Their length, depth and facade materials were not found in a source; the footprint range of 300–1,100 m² is judgement.
- **Newer districts** such as Águas Claras have towers of 15 to 30 storeys (judgement; no source opened).
- For a no-LiDAR site in the Plano Piloto, use seven levels (about 21 m) for superblock slabs in the 100–300 series and four levels in the 400 series.

### Shop or commercial

- Low commercial strips between the superblocks, and ordinary shop-houses in the satellite towns. Copies the national pattern.

### Office

- Government and office slabs along the central axis and in the commercial sectors: flat-roofed concrete and glass. No source on their height was opened; storeys are left empty.

### Industrial

- Little industry. Copies the national pattern.

### Rural or farm

- A small rural fringe. Copies `bra-centre-west`.

## Measured evidence from our own sites

- **Tapajós (Pará)** is the only built 3DGeo-Tiles site in Brazil, in `bra-amazon-north`. It is forest with very few buildings, and it has no LiDAR-reconstructed roofs. It gives **no measured building evidence**: no roof-form counts and no roof colours (`bra-43`).
- No row in `tables/BRA-classes.csv` is `measured`.
- Brazil is the project's main case of sites without LiDAR. Until a Brazilian town is built with roofs, heights and roof forms for Brazilian sites come from this page.

### Starting values for sites without LiDAR

These are the compiler's reading of the evidence above, for use as defaults. They are estimates.

| Class | Storeys | Height to eaves | Footprint | Roof |
|---|---|---|---|---|
| House, North, Northeast, South, Centre-West | 1 | 3 m | 35–130 m² | Gable or hip, 15–25° (South to 35°) |
| House, Southeast and Federal District | 1 or 2, about equal | 3–6 m | 40–150 m² | Gable or hip over slab; one in five flat |
| Self-built row, Southeast | 2 (1–4) | 6 m | 35–110 m² | Flat slab or low sheet |
| Stilt house, Amazon | 1, floor raised 1–3 m | 3 m above floor | 30–90 m² | Gable or single pitch, sheet |
| Walk-up flats | 4 | 12 m | 150–300 m² | Flat or low hip behind parapet |
| Tower flats | 10–30 | 2.9 m per floor | 300–600 m² | Flat |
| Brasília superblock slab | 7 levels (6 over columns) | 21 m | 300–1,100 m² | Flat |
| Shop | 1–2 | 4–7 m | 50–300 m² | Parapet front, low sheet roof |
| Workshop or shed | 1 | not known | 150–3,000 m² | Low gable, metal or fibre cement |

## Sources

All 43 sources are in [`tables/BRA-sources.csv`](tables/BRA-sources.csv) with URL, licence and access date. In groups:

- **Official statistics.** IBGE PNAD Contínua 2025 by state: dwelling type (`bra-1`), wall material (`bra-2`), roof material (`bra-3`), read from the SIDRA service. Census 2022 results as reported by the federal news agency: dwelling types (`bra-4`), wall materials (`bra-5`), favelas (`bra-6`).
- **Literature with statistics.** Pasternak and D'Ottaviano on the 2010 census survey of favela form (`bra-7`).
- **Dataset.** GEM Global Exposure Model for Brazil, v2026.0.0 (`bra-8`): CC BY-NC-SA, cited as reference only. Its residential classes are modelled from census dwelling type and wall material, not surveyed.
- **Law.** Federal land-subdivision law (`bra-9`).
- **Housing studies.** Programme houses and estates (`bra-10`, `bra-11`, `bra-12`); self-built vertical growth (`bra-13`); vertical housing in São Paulo (`bra-14`).
- **Regional building.** Timber in Santa Catarina and Brazil (`bra-15`, `bra-16`); half-timbering (`bra-17`); stilt houses and Amazon housing (`bra-18`, `bra-19`, `bra-20`); Brasília superblocks (`bra-21`); São Luís (`bra-22`); colonial building (`bra-23`); tiles (`bra-24`); sertão house fronts (`bra-25`).
- **General pages.** Favelas (`bra-26`, `bra-27`), climate (`bra-28`), architecture (`bra-29`), Balneário Camboriú (`bra-30`), the federal housing programme (`bra-31`).
- **Photographs, reference only, none copied.** Amazon: `bra-32` to `bra-35`. Rio de Janeiro: `bra-36`, `bra-37`. South: `bra-38`, `bra-41`, `bra-42`. Northeast: `bra-39`, `bra-40`. All are on Wikimedia Commons under CC BY or CC BY-SA licences; authors and licences are in the sources file.
- **Product.** The Tapajós site (`bra-43`).

Several of the general pages are Wikipedia articles. They are weak sources, used for description and never for shares. The Portuguese page on half-timbering carries a warning that it is poorly sourced.

## Gaps

What is not known, and what failed.

**No evidence found**

- **Roof forms.** No statistic or study gives shares of gable, hip, single-pitch and flat roofs anywhere in Brazil. Every `roof_forms` cell is judgement, anchored only on the slab-only share from PNAD.
- **Clay tile against fibre cement against metal.** PNAD calls them all "tile". Earlier surveys separated zinc sheet, and a utility survey of households may record roof type; neither was found in a readable form. Every `roof_materials` split is judgement.
- **Storeys of ordinary houses outside favelas.** The only counts are for favelas in 2010. GEM's storey shares are modelled.
- **Storey height.** No code or survey was opened. 2.8 m and 2.9 m are judgement. Industrial and office heights are left empty.
- **Building age.** `eras` is empty in every row.
- **Offices and industry.** Nothing beyond GEM's modelled counts. Retail sheds and shopping centres are not covered.
- **Farm buildings.** Nothing on barns and sheds in any region.
- **The Centre-West.** No regional literature at all.
- **Colours.** All from about a dozen photographs and from descriptions. There is no usable photograph for the Centre-West, for Brasília's blocks from outside, for the São Paulo periphery or for any apartment tower. The two Brasília photographs opened showed only tile panels and a detail.
- **Shutters, balconies on houses.** Left empty.
- **What "other roof" is** in Amazonas (27%), Acre (25%) and Rio Grande do Sul (10%).
- **Stock shares by class** are a rough split built from GEM's national counts of residential, commercial and industrial buildings. The split between detached and row houses is a guess: Brazilian statistics call both "house".

**Fetches that failed (not cited)**

- IBGE news agency pages on PNAD housing and on the 2010 favela survey: refused (HTTP 403). The SIDRA service was used instead.
- UNESCO World Heritage pages for Brasília, São Luís and Olinda: refused (403).
- The Köppen climate map paper for Brazil (Alvares and others, 2013), on a journal index: refused (403). Climate classes are therefore uncited.
- IPHAN's conservation manual for the immigration region of Santa Catarina: only the file's cover data could be read.
- The national energy-use household survey report (2019): opened, but it holds no data on roofs or walls.
- A federal forest-service booklet on timber social housing: too large to fetch. A study of vernacular houses of the sertão on a Portuguese university repository: timed out. A guide to the building performance standard (for ceiling heights): refused. A study of social housing in the Amazon on SciELO: timed out. A thesis record on araucaria timber houses in Paraná: certificate error. A newspaper piece on Paraná timber houses: refused.
- Wikipedia pages for self-building, the bioclimatic zoning standard, and the English page on superblocks do not exist under the names tried. The bioclimatic zones of the Brazilian standard were not consulted.
- Wikimedia Commons search was rate-limited or too busy for the whole session. Photographs were found only through category listings, which is why coverage is uneven.
- Two sources were read only in part: the article on sertão house fronts (`bra-25`) through a rough text extraction that lost its title, and three long Wikipedia pages cut at 100,000 characters.

**To check by a person**

- Whether one storey or two is the commoner house height in São Paulo and Rio de Janeiro peripheries today.
- Whether Maranhão and Piauí, or the sertão, deserve their own region.
- The licence of the federal news agency pages (`bra-4` to `bra-6`), which the pages as read did not state.
- The exact title of `bra-25`.
