# Mexico (MEX): ordinary building styles

Mexico builds in masonry under a flat concrete slab. The 2025 intercensal survey counts 39.7 million occupied dwellings: 93% have walls of brick, block, stone or concrete and 81% a roof of concrete slab. Nine dwellings in ten are houses, most of one or two storeys, and many were built by or for the family that lives in them and extended over the years. Flats are 6% of dwellings nationally and 31% in Mexico City. The walls are confined masonry: concrete block or fired brick between concrete posts and beams, then rendered and painted, or left bare. Where the slab gives way, in the south and in the countryside, the roof is metal or fibre-cement sheet. Wall and roof material, age and floor area below are statistics; roof forms, the rendered share, storeys and every colour are the compiler's estimates.

**Status:** desk research by a software agent: the country on 25 December 2026, seven regions on 29 December 2026 ([regional packs](#regional-packs)). Not checked by a person. See the [method](README.md).

Data: [`tables/MEX-regions.csv`](tables/MEX-regions.csv), [`tables/MEX-classes.csv`](tables/MEX-classes.csv), [`tables/MEX-sources.csv`](tables/MEX-sources.csv). Source ids such as `mex-1` refer to the last file and to the [sources](#sources) list.

## Region

The country survey treated the whole country as one region, `mex-country`. Since 29 December 2026 every state has a regional pack ([below](#regional-packs)), and `mex-country` serves only builds that name it. The country survey's notes on the parts that differ most:

- **The south (Chiapas, Tabasco, Oaxaca).** A slab roofs only 38.5%, 40.9% and 55.6% of dwellings there, against 96–98% in the three highest states (Aguascalientes, Sinaloa and Tlaxcala, as the chart reads). Self-building of owned dwellings is highest in the same three states (mex-1).
- **Mexico City.** Flats in buildings are 30.9% of dwellings; the next state has 11.8% (mex-1). Half of the country's 50 tallest buildings are there (mex-12).
- **The north (Coahuila, Nuevo León, Chihuahua).** Bought houses are 46–58% of owned dwellings, against 34.9% nationally (mex-1); only 31.6% of owned dwellings in Nuevo León were built by the household in 2020 (mex-3). Export assembly plants cluster at the border (mex-14).
- **Town against country.** In cities of 100,000 or more, 92.0% of dwellings have a slab and 97.5% masonry walls; in localities under 2,500 people, 54.1% and 81.1% (mex-1).
- **Local traditions** named in the literature: the oval palm-roofed Maya house of Yucatán, raised timber houses at Chetumal, log houses in Michoacán, exposed brick and metal roofs in Sonora (mex-8).

## National statistics

Occupied private dwellings (mex-1 for 2020 and 2025; mex-2 for 2026; mex-3).

| Walls | 2020 | 2025 | Cities of 100,000+ | Under 2,500 people |
|---|---:|---:|---:|---:|
| Brick, block, stone, concrete | 91.6% | 93.3% | 97.5% | 81.1% |
| Wood or adobe | 7.1% | 5.6% | 2.0% | 16.4% |
| Sheet, cane, palm, wattle and daub | 0.9% | 0.7% | 0.5% (all other) | 2.3% (all other) |
| Waste or cardboard sheet | 0.4% | 0.3% | | |

| Roof | 2020 | 2025 | Cities of 100,000+ | Under 2,500 people |
|---|---:|---:|---:|---:|
| Concrete slab, or joists and blocks | 78.6% | 81.1% | 92.0% | 54.1% |
| Metal, asbestos or fibre-cement sheet | 16.4% | 14.9% | 5.1% | 38.6% |
| Palm, straw, wood or shingle | 2.3% | 2.0% | 2.9% (all other) | 7.1% (all other) |
| Earth on beams, or tile | 1.7% | 1.4% | | |
| Waste or cardboard sheet | 0.9% | 0.5% | | |

| Class of dwelling, 2026 (mex-2) | Share | | Age of dwelling, 2026 (mex-2) | Share |
|---|---:|---|---|---:|
| Single house on its lot | 71.6% | | 5 years or less | 5.1% |
| House sharing its lot with others | 15.6% | | 6 to 10 years | 12.0% |
| House in a horizontal condominium | 4.4% | | 11 to 20 years | 27.5% |
| Duplex, or flat in a condominium | 6.8% | | 21 to 30 years | 23.2% |
| Other (tenement room, roof room, non-dwelling) | 1.6% | | 31 to 50 years | 24.4% |
| | | | 51 years or more | 7.7% |

- **Flats:** 5.9% of dwellings are flats in a building in 2025: 9.5% in cities of 100,000 or more and 0.4% in rural localities (mex-1).
- **Floor area, 2026:** 6.8% of dwellings have up to 30 m², 9.6% 31–45 m², 8.9% 46–55 m², 18.3% 56–75 m², 22.2% 76–100 m², 16.6% 101–150 m², 9.4% 151–200 m² and 8.3% more (mex-2).
- **How owned dwellings were got, 2025:** 34.9% bought, 29.8% commissioned, 23.5% self-built, 9.7% inherited. In cities of 100,000 or more 56.0% were bought; in rural localities 6.7% (mex-1).
- **Unfinished:** 58.2% of owned dwellings need an extension or a further building on the lot (mex-2).
- **All buildings:** an exposure model counts 18.5 million residential, 4.7 million commercial and 0.7 million industrial buildings (mex-5).
- **Not in the statistics:** storeys, roof form, whether a wall is rendered, and any split between detached and row houses.

## The common pattern

- **Structure:** confined masonry, in use since the 1940s and called the most popular construction in the country; houses of up to two storeys are usually built without an engineer (mex-7). In the centre, courses of cheap concrete block alternate with fired brick, under cast slabs 10–12 cm thick, for houses and blocks of up to three storeys (mex-6).
- **Change of material:** concrete block and reinforced concrete have replaced adobe, stone and palm in private houses (mex-8). Adobe took most of the damage in the earthquakes of 1999 and 2003 (mex-7).
- **Colour:** Commons files house photographs under "blue houses" and "red houses" (mex-17), and one is described as colourful houses in Zacatecas (mex-18). No image was viewed, so the hex values in the tables are judgement.

## `detached_house`

- The house on its own lot, or sharing a lot with other houses: 87% of dwellings (mex-2).
- One or two storeys of block or brick under a slab, extended in stages. A quarter of dwellings have at most 55 m² and four in ten have 56–100 m² (mex-2).
- Whole cities were built plot by plot: Nezahualcóyotl grew from 2,000 people in 1949 to over a million, with services arriving later (mex-13).
- Sheet-roofed houses are 15% nationally and the majority in Chiapas and Tabasco (mex-1). Wood or adobe walls are 5.6%.
- The table's split of masonry into render (0.62), bare block (0.22) and brick (0.09) is judgement. Tile is entered at 0.02 because tile and earth roofs together are 1.4% (mex-1).

## `terrace_row`

- Developer-built estates of small houses in rows, bought with credit from the housing fund founded in 1972, which has granted over 12 million credits (mex-10). No source opened gives their dimensions.
- Self-built houses filling their lots wall to wall; the statistics count these as houses.
- Old street-front houses and courtyard tenements (vecindades: mostly one storey, rooms along a court, 19th century) in the centres (mex-9, mex-16). Dwellings over 50 years old are only 7.7% of the stock (mex-2).

## `apartment`

- Few nationally (5.9%), concentrated in Mexico City (mex-1).
- Confined-masonry blocks of four or five storeys are usual and six not uncommon (mex-7). The first high-density estate dates from 1947–49 (mex-8). Tlatelolco (1960–64) has 102 blocks of 4, 8 and 14 storeys and towers of 20, with 11,916 flats (mex-11).
- No source describes a large-panel precast block. Facade materials were not found; the shares are judgement.

## `shop_commercial`, `office`, `industrial`

- **Shops:** a fifth of all buildings are commercial (mex-5). Nothing was found on their form.
- **Offices:** only towers are documented: 47 over 150 m and 13 over 200 m, the tallest of 64 floors in Monterrey (2020), most completed 2015–2022 (mex-12). The list does not separate flats from offices.
- **Industry:** over 3,000 export assembly plants, most near the border (mex-14). No description of the buildings was found.

## `rural_farm`

- Rural dwellings are block or brick (81%) under slab (54%) or sheet (39%); wood or adobe walls are 16% (mex-1).
- Palm, cantera stone and adobe are the named local materials (mex-8). Haciendas are documented as estates, not as buildings (mex-15).
- No source covers barns, stores or shelters. One photograph page of a rural house was read (mex-19).

## Regional packs

Seven packs covering all 32 states, surveyed on 29 December 2026. Each regional survey tabulated INEGI's 2020 census long-form microdata (the per-state `Censo2020_CA_<state>_csv.zip` files, weighted by the sample factor) for dwelling class and the ten census classes of wall and roof material, by state, municipality and locality size; most also used the 2025 intercensal state presentations, and some ENVI 2020 for dwelling age and DENUE or the 2024 economic census for businesses. So the residential stock shares and the wall and roof materials in [`tables/MEX-classes.csv`](tables/MEX-classes.csv) are statistics, except where a row says otherwise. **The split between detached and row houses is judgement everywhere:** the census does not record shared side walls, and codes developer row houses on their own lots as single houses. The north counts those estates as row houses; Yucatán counts them as detached. Storeys, roof forms, wall finish (render against bare block) and almost all colours are judgement; numeric colours were found only for Xochitepec (six hex codes) and as shares of colour families in a study of San Andrés Tuxtla.

The packs are generated from these tables: the house, row-house, flat and farm look weights follow each region's census shares of sheet roofs, bare block, adobe, tile and palm, and the wall and roof palettes are the survey's colour lists. Each pack copies the `mex-country` looks under regional ids and adds the region's own looks. No colour has yet been checked against photographs.

| Region | States | Why it is one region | Confidence |
|---|---|---|---|
| `mex-west-bajio`: West and Bajío | MX-JAL, MX-NAY, MX-COL, MX-MIC, MX-GUA, MX-AGU, MX-QUE, MX-ZAC, MX-SLP | Flat concrete slabs on 87% of dwellings (79% nationally), over rendered and brightly painted or bare brick and block houses built wall to wall; colonial centres of rendered masonry and pink or green cantera under mostly flat roofs, and pitched clay-tile or shingle roofs with deep eaves only in the Michoacán and Jalisco highlands and the hill towns, where earth, wood and sheet roofs also survive. | medium |
| `mex-valley-of-mexico`: Valley of Mexico (Mexico City and the State of Mexico) | MX-CMX, MX-MEX | The largest urban mass in the country: 8.25 million dwellings in 2025, 93% of them under a concrete slab and 98% with masonry walls, with flats in buildings at 31% of Mexico City's dwellings against 6% nationally; around them a belt of self-built two- and three-storey block and brick houses and of developer estates of small two-storey row houses. | medium |
| `mex-centre`: Central highlands east: Puebla, Tlaxcala, Hidalgo and Morelos | MX-PUE, MX-TLA, MX-HID, MX-MOR | Highland towns and villages of block and brick under flat concrete slabs (82% of dwellings), with lime-rendered or brick-and-tile colonial centres in Puebla, Tlaxcala and the Pueblos Magicos, and sheet or clay-tile roofs over wood or adobe walls in the Sierra Norte de Puebla and the Hidalgo sierra and Huasteca. | medium |
| `mex-gulf`: Gulf coast: Veracruz and Tabasco | MX-VER, MX-TAB | Sheet roofs cover 43% of dwellings (56% in Tabasco), against 15% nationally: grey galvanised and asbestos-cement sheet over one-storey block houses beside the flat concrete slab of the towns, with timber-walled houses in the countryside and arcaded tile-roofed portal houses in the old river and port towns. | medium |
| `mex-south-pacific`: South Pacific: Guerrero, Oaxaca and Chiapas | MX-GRO, MX-OAX, MX-CHP | Only half the dwellings have a concrete slab roof (50% in 2025 against 81% nationally) and 45% a metal or fibre-cement sheet roof; one in seven has adobe or timber walls, and clay tile still covered 5.5% of dwellings in 2020, mostly over adobe in highland and Mixteca towns. | medium |
| `mex-yucatan`: Península de Yucatán (Yucatán, Campeche, Quintana Roo) | MX-YUC, MX-CAM, MX-ROO | Flat roofs behind parapets on rendered block houses painted in strong colours, with the oval palm-thatched casa maya still standing in villages and backyards, sheet roofs on more than a third of Campeche's dwellings, and the fastest-growing stock in Mexico on the Caribbean coast. | medium |
| `mex-north`: Northern Mexico (border and Pacific north) | MX-BCN, MX-BCS, MX-SON, MX-CHH, MX-COA, MX-NLE, MX-TAM, MX-SIN, MX-DUR | One- and two-storey houses of concrete block or brick under a flat slab behind a straight parapet, in large developer estates of identical row houses beside self-built colonias; sheet-metal roofs are common in Sonora and Chihuahua, wood-joist roofs in Baja California and Ciudad Juarez, adobe and earth roofs survive in Durango and Chihuahua, and maquiladora parks of large flat-roofed sheds line the border cities. | medium |

### `mex-west-bajio`: West and Bajío

Colonial courtyard towns of rendered and painted stone (Guanajuato, Querétaro, Zacatecas, San Miguel), Guadalajara's flat-roofed suburbs and estates, white houses under red tile in the hill towns, and the Purépecha timber houses (trojes) of the Michoacán highland.

Example places: Guadalajara, Zapopan, Tlajomulco, León, Querétaro, San Luis Potosí, Aguascalientes, Morelia, Guanajuato, San Miguel de Allende, Zacatecas, Tepic, Colima, Pátzcuaro, Paracho, Cherán, Mascota, Puerto Vallarta. Sources: mex-60, mex-61, mex-62, mex-63, mex-64, mex-65, mex-66, mex-68, mex-71, mex-72, mex-73, mex-1. Confidence: medium.

Nine whole ISO units. 8,019,720 occupied private dwellings in 2020 (census sample microdata, weighted; mex-60), of which Jalisco 29%, Guanajuato 20%, Michoacán 16%. Walls of brick, block, stone or concrete 92.8%, adobe 5.3%, wood 1.1%; roofs of concrete slab 86.7%, metal, tar-paper or waste sheet 6.4%, asbestos or fibre-cement sheet 4.1%, clay tile 1.7% (mex-60). Tile reaches 8% in Pátzcuaro and 10% of rural Michoacán dwellings; adobe walls 49% of rural Zacatecas dwellings; wood walls 9-24% in the Meseta Purépecha municipalities (Paracho, Nahuatzen, Charapan, Cherán). The Huasteca of San Luis Potosí (palm roofs on 5.7% of rural dwellings, cane walls) belongs to the Gulf look but stays here with its unit. Climate classes are the compiler's reading, not from a source.

### `mex-valley-of-mexico`: Valley of Mexico (Mexico City and the State of Mexico)

Dense self-built houses of two and three storeys in block and brick, many left unfinished on top, huge estates of small row houses, flats in a third of Mexico City's dwellings, the tezontle and chiluca of the historic centre, and the towers of Reforma and Santa Fe.

Example places: Mexico City (Cuauhtemoc, Iztapalapa, Gustavo A. Madero, Coyoacan, Santa Fe), Ecatepec, Nezahualcoyotl, Naucalpan, Chimalhuacan, Ixtapaluca, Tecamac, Toluca, Amecameca, Axapusco. Sources: mex-80, mex-81, mex-91, mex-92, mex-82, mex-1, mex-83, mex-87. Confidence: medium.

Two whole ISO units: MX-CMX (3,022,557 occupied private dwellings in 2025) and MX-MEX (5,232,428), together 8,254,985, 20.8% of the country's 39.7 million (mex-80, mex-81, mex-1). Wall and roof shares are dwelling-weighted means of the two 2025 state figures. The State of Mexico includes the Toluca valley and a rural north and south (Axapusco, Amecameca) beside the metropolitan belt; dwelling class and the finer roof classes come from the 2020 census long-form microdata (mex-91, mex-92): flats 31.6% in Mexico City and 6.0% in the State of Mexico, 15.6% of the region; clay tile on 0.04% and 1.3% of dwellings. Climate classes are the compiler's reading, not from a source opened.

### `mex-centre`: Central highlands east: Puebla, Tlaxcala, Hidalgo and Morelos

Flat-roofed houses of block and brick on shared family lots, Puebla's red brick and talavera fronts, adobe and tile in the sierras, and the steep metal roofs of the mining town of Real del Monte.

Example places: Puebla, Tlaxcala, Pachuca, Cuernavaca, San Pedro Cholula, Tehuacan, Atlixco, Huamantla, Tulancingo, Tizayuca, Cuautla, Tepoztlan, Mineral del Monte, Huichapan, Tlaxco, Zacatlan. Sources: mex-100, mex-101, mex-102, mex-103, mex-104, mex-105, mex-106, mex-107, mex-108, mex-109, mex-6. Confidence: medium.

Whole units MX-PUE, MX-TLA, MX-HID and MX-MOR: 3,453,405 occupied private dwellings in the 2020 census long-form sample, weighted (Puebla 1,698,359; Hidalgo 852,532; Morelos 561,530; Tlaxcala 340,984; mex-100). Houses on their own or a shared lot 93.1%, flats in buildings 4.2% (13.5% in Puebla municipality). Walls of brick, block, stone or concrete 94.0%, adobe 2.5%, wood 2.2%; roofs of concrete slab 82.2%, metal sheet 9.4%, asbestos or fibre-cement sheet 5.1%, cardboard sheet 1.3%, clay tile 1.1%. Two belts stay in words: the northern sierras (Sierra Norte de Puebla, Hidalgo sierra and Huasteca), where sheet roofs reach 50-67% and wood walls 15-47% of dwellings in some municipalities, and clay tile up to 25% (Tetela de Ocampo); and the old mining town of Mineral del Monte (Real del Monte), with 47% metal-sheet roofs and 23% adobe walls, pitched and often red. Pachuca itself is 97% slab. Tlaxcala is the most slab-roofed state (93.6%). Climate classes are the compiler's reading.

### `mex-gulf`: Gulf coast: Veracruz and Tabasco

Hot, wet lowlands where two houses in five have a metal or asbestos sheet roof, timber houses in the villages, bright painted render in the towns, slab-roofed hill cities (Xalapa, Orizaba) and the tiled colonnaded streets of Tlacotalpan.

Example places: Veracruz, Boca del Rio, Xalapa, Coatzacoalcos, Minatitlan, Poza Rica, Cordoba, Orizaba, Tuxpan, Papantla, Tlacotalpan, San Andres Tuxtla, Coatepec, Villahermosa (Centro), Cardenas, Comalcalco, Paraiso, Teapa, Tapijulapa. Sources: mex-120, mex-121, mex-122, mex-123, mex-124, mex-126, mex-127, mex-128, mex-129, mex-130, mex-131, mex-132, mex-133, mex-1. Confidence: medium.

Whole units MX-VER and MX-TAB: 3,310,061 occupied private dwellings in 2025 (Veracruz 2,537,513, Tabasco 772,548; mex-123, mex-124), 8.3% of Mexico's 39.7 million (mex-1). 2025 roofs: concrete slab 58.8% in Veracruz and 40.9% in Tabasco (54.6% together), metal, asbestos or fibre-cement sheet 39.7% and 55.8% (43.5%); walls of brick, block or concrete 91.9% and 93.2%, wood or adobe 5.3% and 3.4%. 2020 census microdata (mex-120, mex-121): 36% of dwellings in localities under 2,500 people; sheet roofs split 37% metal and 9% asbestos-cement; clay tile under 1% (2.0% in Tabasco), so the tile-roofed hill towns (Xalapa 0.2%, Orizaba 0.8%, Coatepec 2.9%) and portal towns (Tlacotalpan 10.3%) are local looks, not the region's. Flats are 2.6% of dwellings (8% in the municipalities of Veracruz, Xalapa and Coatzacoalcos). The highland belt (Xalapa, Orizaba, Cordoba; Cfa/Cwa/Cfb) is slab-roofed like central Mexico (Xalapa 89.5%, Orizaba 88.1% slab) and could be split off if the pack needs it; the Huasteca in the north of Veracruz is kept here. Climate classes are the compiler's own.

### `mex-south-pacific`: South Pacific: Guerrero, Oaxaca and Chiapas

Mexico's poorest housing: half the houses under sheet roofs, adobe and plank walls in the villages, tile-roofed adobe towns in the highlands (Oaxaca, San Cristóbal, Taxco), and Acapulco's concrete resort blocks.

Example places: Acapulco, Tuxtla Gutierrez, Oaxaca de Juarez, Tapachula, Chilpancingo, San Cristobal de las Casas, Iguala, Juchitan, Salina Cruz, Comitan, Taxco, Zihuatanejo, Tlapa, Huajuapan. Sources: mex-140, mex-141, mex-142, mex-143, mex-144, mex-145, mex-146, mex-147, mex-148, mex-149, mex-150, mex-151, mex-153, mex-154, mex-155. Confidence: medium.

Whole ISO units MX-GRO, MX-OAX and MX-CHP: 3,768,578 occupied private dwellings in 2025 (Chiapas 1,529,162, Oaxaca 1,242,903, Guerrero 996,513; mex-144), 9.5% of the country's 39.6 million. 45% of dwellings stood in localities under 2,500 people in 2020 and 25% in the 18 localities of 50,000 or more in 2025 (mex-140 to mex-142, mex-144). Slab against sheet changes most between town and country (80% slab in localities of 50,000+, 40% elsewhere, 2025) and between states (Guerrero 61%, Oaxaca 56%, Chiapas 38%). Tile is commonest in Guerrero (10.6% of dwellings in 2020). Highland towns (Oaxaca, San Cristobal, Taxco) keep tile-roofed colonial centres but their municipalities are 70-80% slab. Acapulco is the only city with many flats (9.8% of dwellings, 18 towers over 100 m). Climate classes are the compiler's reading, not from a source opened.

### `mex-yucatan`: Península de Yucatán (Yucatán, Campeche, Quintana Roo)

Flat-roofed one-storey houses of block and slab, painted colonial row fronts with parapets in Mérida and Campeche, the oval palm-roofed Maya house in the villages, and the resort and condominium blocks of Cancún and the Riviera Maya.

Example places: Mérida, Kanasín, Umán, Valladolid, Izamal, Tizimín, Progreso, Campeche, Ciudad del Carmen, Champotón, Cancún, Playa del Carmen, Tulum, Chetumal, Cozumel, Felipe Carrillo Puerto. Sources: mex-175, mex-176, mex-177, mex-178, mex-160, mex-161, mex-162, mex-163, mex-164, mex-165, mex-166, mex-167, mex-168, mex-169, mex-1. Confidence: medium.

Whole ISO units MX-YUC, MX-CAM and MX-ROO: 1,773,656 occupied private dwellings in 2025 (Yucatán 775,331, Campeche 292,655, Quintana Roo 705,670), 4.47% of Mexico's 39.7 million (mex-160 to mex-162, mex-1). Weighted by dwellings, 95.2% have masonry walls and 87.8% a concrete slab roof; sheet roofs are 10.0% (36.7% in Campeche). The stock more than doubled since 2000 (743,625 occupied dwellings): Quintana Roo grew 5.5% a year in 2000-2010 (mex-165). 20.1% of private dwellings were empty or seasonal in 2020 (mex-163 to mex-165). The seven largest municipalities (Mérida, Kanasín, Benito Juárez/Cancún, Solidaridad/Playa del Carmen, Othón P. Blanco/Chetumal, Campeche, Carmen) hold 65% of dwellings. 2020 census long-form microdata (mex-175 to mex-177): 90.7% of dwellings are houses (79.4% single on their lot, 11.3% sharing a lot), 4.6% duplexes, vecindades and roof rooms, 4.35% flats (10.4% in Quintana Roo, 16.9% in Cancún). Climate classes are the compiler's reading.

### `mex-north`: Northern Mexico (border and Pacific north)

Flat-roofed one-storey houses of block and brick under concrete slabs, vast developer estates of small row houses, exposed brick and sheet roofs in Sonora and Chihuahua, timber-framed houses under shingles in Baja California, and export-plant sheds.

Example places: Monterrey, Tijuana, Ciudad Juarez, Mexicali, Chihuahua, Hermosillo, Saltillo, Torreon, Culiacan, Reynosa, Matamoros, Nuevo Laredo, Durango, Mazatlan, La Paz, Los Cabos, Ensenada, Nogales, Alamos. Sources: mex-40, mex-41, mex-42, mex-43, mex-44, mex-45, mex-46, mex-47, mex-48, mex-59, mex-180, mex-181, mex-182, mex-183, mex-184, mex-185, mex-186, mex-187, mex-1, mex-8, mex-50, mex-55, mex-57. Confidence: medium.

Nine whole states: 9,495,204 occupied private dwellings in 2025, 23.9% of Mexico's 39.7 million (mex-40 to mex-48, mex-1), up 2.5% a year since 2020. Dwelling-weighted 2025 shares: walls 91.4% brick, block, stone or concrete and 7.9% wood or adobe; roofs 81.9% slab, 9.4% metal or fibre-cement sheet, 7.2% palm, straw, wood or shingle (almost all of it Baja California's 34.9%), 1.1% earth-on-beams or tile. The region is not uniform: Nuevo Leon and Sinaloa are 96% slab, Baja California 59%, Chihuahua 66%; Durango has 20.8% wood or adobe walls. Sinaloa and Durango are included for their slab-and-block stock; the Sierra Madre Occidental (Chihuahua, Durango) has timber and adobe houses under pitched metal or shingle roofs that the shares only partly show. Bought houses are 69.4% of owned dwellings in Nuevo Leon and 58.3% in Coahuila, against 34.9% nationally (mex-1). The 2020 census long-form microdata (mex-59, mex-180 to mex-187) give the dwelling classes: 85.2% single houses on their lot, 10.2% houses sharing a lot, 1.9% duplex to quadruplex, 1.7% flats, 0.8% vecindad; bought houses are 53.7% of owned dwellings (70.3% in metro Monterrey). They also split Baja California's wood roofs: wood-joist roofs are 27-34% in Tijuana, Mexicali and Ciudad Juarez on mostly masonry walls. Climate classes are the compiler's reading.

## Sources

20 sources: 4 statistics (mex-1 to mex-4), 1 dataset (mex-5), 11 literature (mex-6 to mex-16) and 4 photograph pages (mex-17 to mex-20). The strongest are INEGI's 2025 intercensal survey (mex-1) and 2026 housing survey (mex-2). Full list with URLs and licences: [`tables/MEX-sources.csv`](tables/MEX-sources.csv).

The regional surveys added 120 sources (mex-40 to mex-187: 60 literature, 54 statistics, 6 dataset), listed with the others in the same file.

## Gaps

- **No statistics** (country survey) on storeys, roof form, wall finish, or on any non-residential class. State tables of materials were not opened; only the charted extremes are used, and the order of some state labels in the charts was hard to read.
- **The 2020 census presentation** (mex-4) gave only its introduction as text; census values are those quoted in mex-1.
- **Photographs:** file pages were read but no image was viewed, so colours are unchecked.
- **Pages that failed:** the World Housing Encyclopedia's Mexico index and its report on concrete multi-storey buildings, the English Wikipedia page on housing in Mexico, the Spanish Wikipedia page on the Maya house, a 2000 census table and a state copy of the 2020 housing survey.
- **Not surveyed:** developer house dimensions, the bare-block share, industrial parks, farm buildings, and regional colour.
