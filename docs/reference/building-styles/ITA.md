# Italy (ITA): ordinary building styles

Italy's ordinary buildings are masonry or concrete-frame, rendered and painted in warm colours (cream, yellow ochre, off-white, peach, some pink and red), with shuttered portrait windows and low roofs of clay tile. The 2011 census counted 12,187,698 residential buildings holding 31,208,161 dwellings; 57.2% of the buildings are of load-bearing masonry. Just over half of them are single-family houses, and the multi-family ones hold only 4.4 dwellings on average, so the small block of flats (the palazzina) and the two- to four-dwelling house are far commoner than the tall condominium. Two thirds of dwellings date from 1946 to 1990. The South and the islands hold 41% of residential buildings; there flat terrace roofs, white render and unfinished self-built houses are common. Shares of forms, materials and colours below are the compiler's estimates: Italy's census records the structure, age and storeys of buildings, not what they look like, and the tables with storeys and building types could not be reached.

**Status:** desk research by a software agent: the country on 25 December 2026, fourteen regions on 29 December 2026 ([regional packs](#regional-packs)). Not checked by a person. See the [method](README.md).

Data: [`tables/ITA-regions.csv`](tables/ITA-regions.csv), [`tables/ITA-classes.csv`](tables/ITA-classes.csv), [`tables/ITA-sources.csv`](tables/ITA-sources.csv). Source ids such as `ita-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `ita-country`: Italy | whole country | Rendered masonry and concrete-frame buildings in warm colours under low clay-tile roofs, with small multi-family buildings and balconied apartment blocks in the towns, flat terrace roofs in the South, and precast concrete sheds on the industrial estates. | none | low |
| `ita-piedmont-aosta`: Piemonte and Valle d'Aosta | IT-21;IT-23 | Rendered brick and stone houses of the Po plain and hills under clay coppi, an Alpine fringe of bare stone walls, timber upper floors and grey stone-slab (lose) roofs, and Turin's arcaded courtyard blocks; an old stock: 44% of residential buildings date from before 1946, against a quarter nationally. | none | medium |
| `ita-lombardy`: Lombardia | IT-25 | Italy's most built-up and industrial region: the dense post-war condominium belt of Milan and the Brianza in reinforced concrete and clinker-faced render, rendered brick towns and courtyard cascine of the plain under clay tiles, Alpine valleys of stone, timber and stone slab, and more productive buildings than any other region. | none | medium |
| `ita-liguria`: Liguria | IT-42 | Tall masonry houses and blocks packed on a steep coast, rendered and painted in Genoese pinks, reds and ochres with painted window frames, bands and false windows, under grey slate or clay-tile roofs; the smallest share of dwellings in one- and two-dwelling buildings of any Italian region (20.7%), 18% of residential buildings of four storeys or more (second to Trentino-Alto Adige), and a third of dwellings without residents. | none | medium |
| `ita-trentino-alto-adige`: Trentino-Alto Adige/Südtirol | IT-32 | Alpine houses of two to four storeys with broad, moderately pitched gables and wide eaves, timber upper floors, boarding and balconies over rendered masonry, scattered masi with large timber barns, and rendered blocks of flats in the valley towns; 43.8% of residential buildings have three floors, against 24.2% in Italy. | none | medium |
| `ita-veneto-friuli`: Veneto and Friuli-Venezia Giulia | IT-34;IT-36 | Rendered two-storey family houses in creams, ochres, pinks and Venetian reds under low hipped or gabled coppo roofs, spread thinly over the plain among some 92,000 industrial sheds; 79% of residential buildings hold one or two dwellings, against 75% for Italy, with Venetian villas and their farm wings, Friulian river-stone courtyard houses and Carnic timber houses. | none | medium |
| `ita-emilia-romagna`: Emilia-Romagna | IT-45 | Towns of red, orange and yellow render and bare brick under low hipped coppo roofs, with Bologna's porticoed streets; on the plain, farm courts of a separate house and a large brick stalla-fienile; a dense belt of precast concrete sheds, almost 80,000 industrial buildings by one count; more than half of households live in blocks of flats. | none | medium |
| `ita-tuscany-umbria`: Toscana and Umbria | IT-52;IT-55 | The oldest residential stock of central Italy (37% of residential buildings built before 1946, 69% in load-bearing masonry): ochre, earth and lime-white rendered towns and exposed-stone hill towns under low clay-tile roofs of embrici and coppi, with hipped sharecroppers' farmhouses (casa colonica, the Leopoldina with its dovecote tower) in the countryside. | none | medium |
| `ita-adriatic-centre`: Marche, Abruzzo and Molise | IT-57;IT-65;IT-67 | The Adriatic side of the central Apennines: exposed brick towns and brick farmhouses in the Marche hills, stone mountain villages in Abruzzo and Molise, rendered post-war houses of two or three floors on the coast, and the temporary and rebuilt housing of the 2009 and 2016 earthquakes. | none | medium |
| `ita-lazio`: Lazio | IT-62 | Rome dominates: two thirds of the region's dwellings are flats, in palazzine and tall intensive blocks of 1946-1990, rendered in warm ochres, yellows and reds or faced with brick, many under flat roof terraces; in the province, tuff (tufo) and peperino towns in the north and the Alban Hills, single-storey and unfinished houses, and the 1930s new towns and farmhouses of the Agro Pontino. | none | medium |
| `ita-campania`: Campania | IT-72 | The most apartment-heavy and concrete-framed region of the South: half of the residential buildings have more than one dwelling and 36% are reinforced concrete; flat terraces and low tiled roofs over render in the tuff yellows, Naples yellows, pinks and lime whites of the Neapolitan tradition, white vaulted houses on Capri and the Amalfi coast, and unfinished concrete-frame houses inland. | none | medium |
| `ita-apulia`: Puglia | IT-75 | Low, flat-roofed houses of white lime wash and pale limestone: 45% of residential buildings have a single floor (58% in Lecce province) and 61% hold one dwelling; trulli with stone-slab cones in the Murgia, masserie with terrace roofs, and Lecce stone in the Salento. | none | medium |
| `ita-calabria-basilicata`: Calabria and Basilicata | IT-77;IT-78 | Hill towns of stone under clay-tile roofs beside a large post-war stock of concrete frames with hollow-brick infill, many left unrendered or unfinished: 9.2% of Calabria's buildings were not in use (ruined or under construction) in 2011, with Valle d'Aosta and Abruzzo the highest shares in Italy; Matera's cave town. | none | medium |
| `ita-sicily`: Sicilia | IT-82 | The largest southern stock, and the most concrete outside Campania: 40% of residential buildings are reinforced concrete (51% in Palermo province); flat-roofed concrete cubes and post-war condominiums around Palermo and Catania, honey-coloured limestone baroque towns in the south-east, black lava stone around Etna, tiled hill towns inland. | none | medium |
| `ita-sardinia`: Sardegna | IT-88 | A masonry island of low single-family houses: 70% of residential buildings are load-bearing masonry and only 14% concrete, 67% hold one dwelling; village courtyard houses of stone and earth brick behind high walls under curved tiles, cream and ochre render in the towns, and resort villages on the coast. | none | medium |

The country survey's notes on the parts that differ most follow; since 29 December 2026 every region of Italy has a pack of its own (below), and `ita-country` serves only builds that name it.

- **The Alps** (Aosta, Trentino-Alto Adige, the mountain parts of Piedmont, Lombardy, Veneto and Friuli): broad gables, steeper roofs, wide eaves, timber balconies and barns. Small in numbers: Aosta and Trentino-Alto Adige together hold 254,156 residential buildings, 2.1% of Italy's (ita-3). Alto Adige has about 13,300 Alpine farm holdings (ita-22).
- **The Po plain:** brick, courtyard farms (ita-11), gallery-access workers' housing in Milan and Turin (ita-19), and the densest belt of precast industrial sheds (ita-10).
- **The centre** (Tuscany, Umbria, Marche, Lazio, Abruzzo): stone and brick hill towns of narrow row houses (ita-7, ita-8, ita-9).
- **The South and the islands:** 5,009,024 residential buildings, 41% of the total (ita-3). Dense rural towns (ita-2), flat roofs, white render, and the highest rates of building without a permit: over 40 new illegal dwellings for every 100 authorised, against about 15 nationally in 2022 (ita-2).
- **Climate:** `Csa` on the coasts and in the south, `Cfa` in the Po plain, `Cfb` and `Dfb` in the mountains. These are the compiler's; no source opened gives Köppen classes.

## National statistics

Buildings in use by kind of use, census 2011 (ita-3):

| Use | Buildings | Share | Survey class |
|---|---:|---:|---|
| Residential | 12,187,698 | 88.9% | `detached_house`, `terrace_row`, `apartment`, most of `rural_farm` |
| Productive | 287,039 | 2.1% | `industrial` |
| Commercial | 246,082 | 1.8% | `shop_commercial` |
| Offices and services sector | 60,462 | 0.4% | `office` |
| Tourist | 61,426 | 0.4% | – |
| Services | 178,356 | 1.3% | – |
| Other | 688,182 | 5.0% | – |
| **All in use** | **13,709,245** | **100%** | |

Residential buildings by macro-area (ita-3): North-West 22.5%, North-East 19.6%, Centre 16.8%, South 25.2%, islands 15.9%.

Dwellings in residential buildings by period of construction, census 2011 (ita-1):

| to 1945 | 1946–1970 | 1971–1990 | 1991–2000 | 2001–2005 | 2006–2011 |
|---:|---:|---:|---:|---:|---:|
| 20.7% | 33.0% | 31.0% | 7.4% | 4.3% | 3.6% |

- **Single-family against multi-family** (ita-6, census-based): 6,541,746 single-family buildings and 5,645,952 multi-family buildings with 24,596,532 dwellings, 4.4 a building.
- **2021** (ita-2): 13,004,136 residential buildings, a little under 80% in town and village centres, 5.8% in hamlets and 14.2% (over 1.8 million) among scattered houses. About 35.3 million dwellings: nearly one in ten from before 1919, 8.4% from 1919–1945, over 70% from the 1950s to 2000 (half of those from 1961–1980) and 11.4% since 2000. About 27% of dwellings were not occupied by residents.
- **Condition** (ita-2): over 17% of residential buildings were in mediocre or bad repair in 2011.
- **What is missing:** residential buildings by number of storeys, by type (detached, in a row) and by structure and period together. Istat publishes them, but its site did not answer (see [Gaps](#gaps)). `stock_share` is therefore empty for the three residential classes.

## `ita-country`: Italy

- **`detached_house`**
  - One to three storeys, usually two, of rendered clay-block or stone masonry or a rendered concrete frame; a low gabled or hipped roof of clay tile. The curved coppo is named as the commonest tile in Italy, and such tiles suit gentle slopes (ita-20).
  - Many "houses" hold two to four dwellings, one a floor: multi-family buildings are 46% of residential buildings and average 4.4 dwellings (ita-6).
  - In the South, flat-roofed concrete-frame houses, often built in stages by the family and left unrendered for years (ita-23, ita-2).
  - Colours: the Commons categories of house photographs by colour put white (17 files) and yellow (16) ahead of red, green, pink and orange (ita-26). This is what was photographed, not a share.
  - Roller blinds are the ordinary window closure of dwellings (ita-15); no share was found, so the shutters cell is empty.
- **`terrace_row`**
  - The old-town row of central Italy: fronts of 3–4 m, depths of 6–9 m, two to five storeys (three typical; up to six on the downhill side), about 3 m a storey; roughly squared stone or brick in lime mortar; a two-pitch tiled timber roof falling to the street and the back; no openings in the party walls; the ground floor a store, now often a garage (ita-7, ita-8).
  - The modern suburban row house: narrow front, deep plan, a garden behind; with a shop window it is a casa bottega (ita-17). Its share is judgement.
  - Low white rows with terrace roofs in southern and island towns: judgement, weighted by the South's 41% of buildings (ita-3).
- **`apartment`**
  - The palazzina: a multi-family building of four or five storeys with at least one flat a floor (ita-16). By count it is the main type (ita-6).
  - Condominium blocks of the boom years: a third of all dwellings date from 1946–1970 and another third from 1971–1990 (ita-1). One Commons file title describes a post-war block near Rome with stacked projecting balconies in horizontal bands (ita-28).
  - Public housing: the INA-Casa programme of 1949–1963 built about 355,000 dwellings in over 5,000 municipalities, with local materials and small firms (ita-18).
  - Older types: gallery-access blocks of up to three storeys round a courtyard in Milan and Turin (ita-19); masonry blocks of three to five storeys in the hill villages of Abruzzo (ita-9).
  - Flat against tiled roofs, facing brick and clinker tile against render, colours and balconies are judgement.
- **`shop_commercial`**
  - 1.8% of buildings in use (ita-3); shops under flats are counted as residential. Shop fronts close with roller shutters (ita-15). Nothing else was found; the row is mostly empty.
- **`office`**
  - 0.4% of buildings in use (ita-3). No source on their look was found.
- **`industrial`**
  - 2.1% of buildings in use by the census (ita-3). A wider count puts almost 80,000 industrial buildings in Emilia-Romagna alone, about 12% of Italy's (ita-10).
  - Most are single-storey precast concrete frames: columns fixed in the ground, main girders resting on them, roof elements across. Case buildings have columns of 7 and 9.5 m, girder spans of 15 to 24 m and a plan of 60 by 24 m; some have an office floor at one end (ita-10).
  - Walls are precast concrete panels about 200 mm thick, increasingly replaced by light sandwich panels; roofs are vaulted or double-T precast elements, or sawtooth (ita-10, ita-24). Steel sheds exist beside them (ita-24).
- **`rural_farm`**
  - **North:** the courtyard farm (cascina a corte) of the Lombard and Piedmontese plain: ranges of dwellings, byres, haylofts and stores round one or more yards, always masonry, mostly of the 1700s and 1800s (ita-11). Alpine farms in Alto Adige (ita-22).
  - **Centre:** sharecroppers' farmhouses; the two examples one page gives were painted red (ita-14).
  - **South:** the walled courtyard farm (masseria) in stone or brick, with the owner's floors above stores and workers' rooms, mostly founded in the 16th to 18th centuries (ita-12); dry-stone conical trulli in central Puglia, about 1,500 in Alberobello alone (ita-13); lava-stone domed dammusi with white-limed roofs on Pantelleria (ita-21).
  - Modern farm sheds were not found in any source; their share is judgement.

## Regional packs

Fourteen packs covering all twenty regions, surveyed on 29 December 2026. The Istat 2011 census was reached this time: its bulk tables of residential buildings by structure, period, floors and dwellings per building, by region and province, give the stock shares, storeys and eras of the residential rows in [`tables/ITA-classes.csv`](tables/ITA-classes.csv). The census records no finish, roof covering, roof form or colour, so those are the compiler's judgement from regional guidance and municipal colour plans (Sardinia's Alghero plan is the only one whose colour values were read). The detached/attached split of houses is judgement everywhere. Each pack copies the `ita-country` looks under regional ids in the region's palettes, reweights them and adds the region's own looks. No colour has yet been checked against photographs.

### `ita-piedmont-aosta`: Piemonte and Valle d'Aosta (IT-21;IT-23)

Rendered houses in pale ochres and creams under clay tile in the plain and hills, stone houses under stone-slab (lose) roofs in the Alps, Turin's arcaded nineteenth-century blocks and post-war condominiums, and brick courtyard farms (cascine).

Rendered brick and stone houses of the Po plain and hills under clay coppi, an Alpine fringe of bare stone walls, timber upper floors and grey stone-slab (lose) roofs, and Turin's arcaded courtyard blocks; an old stock: 44% of residential buildings date from before 1946, against a quarter nationally.

Example places: Torino, Aosta, Cuneo, Alessandria, Asti, Novara, Biella, Alba, Domodossola, Courmayeur, Ivrea, Saluzzo. Sources: ita-40, ita-41, ita-42, ita-43, ita-45, ita-46, ita-47, ita-48. Confidence: medium.

### `ita-lombardy`: Lombardia (IT-25)

Milan's balcony-access tenements (case di ringhiera) and tile-clad condominiums, rendered villette under clay tile across the plain, brick cascine and the precast sheds of the industrial belt.

Italy's most built-up and industrial region: the dense post-war condominium belt of Milan and the Brianza in reinforced concrete and clinker-faced render, rendered brick towns and courtyard cascine of the plain under clay tiles, Alpine valleys of stone, timber and stone slab, and more productive buildings than any other region.

Example places: Milano, Monza, Bergamo, Brescia, Como, Varese, Pavia, Cremona, Mantova, Sondrio, Lecco, Livigno. Sources: ita-40, ita-41, ita-42, ita-51, ita-48, ita-50, ita-52. Confidence: medium.

### `ita-liguria`: Liguria (IT-42)

Tall, narrow houses and blocks in Genoese pinks, reds, ochres and yellows, often with painted window surrounds, under slate (ardesia) or clay tile, stacked up steep coasts; stone terraced-hill farms inland.

Tall masonry houses and blocks packed on a steep coast, rendered and painted in Genoese pinks, reds and ochres with painted window frames, bands and false windows, under grey slate or clay-tile roofs; the smallest share of dwellings in one- and two-dwelling buildings of any Italian region (20.7%), 18% of residential buildings of four storeys or more (second to Trentino-Alto Adige), and a third of dwellings without residents.

Example places: Genova, La Spezia, Savona, Sanremo, Imperia, Chiavari, Rapallo, Camogli, Finale Ligure, Lavagna, Albenga. Sources: ita-40, ita-41, ita-42, ita-53, ita-54, ita-55, ita-56, ita-57, ita-58. Confidence: medium.

### `ita-trentino-alto-adige`: Trentino-Alto Adige/Südtirol (IT-32)

White and cream rendered Alpine houses of three storeys under broad low gables of tile, sheet or shingle, timber-clad upper floors on stone, and the masi: farmhouses with a timber barn over a stone byre.

Alpine houses of two to four storeys with broad, moderately pitched gables and wide eaves, timber upper floors, boarding and balconies over rendered masonry, scattered masi with large timber barns, and rendered blocks of flats in the valley towns; 43.8% of residential buildings have three floors, against 24.2% in Italy.

Example places: Bolzano/Bozen, Merano/Meran, Bressanone/Brixen, Brunico/Bruneck, Silandro/Schlanders, Ortisei/St. Ulrich, Trento, Rovereto, Pergine Valsugana, Cavalese, Primiero. Sources: ita-70, ita-71, ita-72, ita-73, ita-74, ita-75, ita-77, ita-22. Confidence: medium.

### `ita-veneto-friuli`: Veneto and Friuli-Venezia Giulia (IT-34;IT-36)

Ochre, cream and pink rendered houses under coppo tile across a low-rise plain of villette and industrial sheds, Venetian villas and their barns (barchesse), river-stone courtyard houses in Friuli and Alpine houses in Carnia.

Rendered two-storey family houses in creams, ochres, pinks and Venetian reds under low hipped or gabled coppo roofs, spread thinly over the plain among some 92,000 industrial sheds; 79% of residential buildings hold one or two dwellings, against 75% for Italy, with Venetian villas and their farm wings, Friulian river-stone courtyard houses and Carnic timber houses.

Example places: Venice, Padua, Verona, Vicenza, Treviso, Rovigo, Belluno, Castelfranco Veneto, Soave, Udine, Pordenone, Trieste, Gorizia, Tolmezzo. Sources: ita-70, ita-71, ita-72, ita-78, ita-79, ita-80, ita-81, ita-84, ita-85. Confidence: medium.

### `ita-emilia-romagna`: Emilia-Romagna (IT-45)

Bologna's red, orange and yellow porticoed streets, brick and rendered houses under hipped coppo roofs, and the paired farmhouse and barn of the plain.

Towns of red, orange and yellow render and bare brick under low hipped coppo roofs, with Bologna's porticoed streets; on the plain, farm courts of a separate house and a large brick stalla-fienile; a dense belt of precast concrete sheds, almost 80,000 industrial buildings by one count; more than half of households live in blocks of flats.

Example places: Bologna, Modena, Reggio Emilia, Parma, Piacenza, Ferrara, Ravenna, Forlì, Cesena, Rimini, Imola, Mirandola, Carpi. Sources: ita-70, ita-71, ita-72, ita-86, ita-87, ita-88, ita-10. Confidence: medium.

### `ita-tuscany-umbria`: Toscana and Umbria (IT-52;IT-55)

Earth and ochre render and bare stone under low hipped coppo-and-embrici roofs, hill towns in the colour of their own stone, and the stone casa colonica of the countryside.

The oldest residential stock of central Italy (37% of residential buildings built before 1946, 69% in load-bearing masonry): ochre, earth and lime-white rendered towns and exposed-stone hill towns under low clay-tile roofs of embrici and coppi, with hipped sharecroppers' farmhouses (casa colonica, the Leopoldina with its dovecote tower) in the countryside.

Example places: Florence, Prato, Pisa, Livorno, Lucca, Siena, Arezzo, Cortona, Pietrasanta, Perugia, Assisi, Gubbio, Orvieto, Todi, Terni. Sources: ita-100, ita-101, ita-102, ita-103, ita-104, ita-105, ita-106, ita-107, ita-14, ita-7. Confidence: medium.

### `ita-adriatic-centre`: Marche, Abruzzo and Molise (IT-57;IT-65;IT-67)

Brick hill towns and farmhouses in the Marche, pale limestone and travertine villages in the Abruzzo mountains, rendered houses under coppo along the coast, and the post-earthquake housing of L'Aquila and the 2016 crater.

The Adriatic side of the central Apennines: exposed brick towns and brick farmhouses in the Marche hills, stone mountain villages in Abruzzo and Molise, rendered post-war houses of two or three floors on the coast, and the temporary and rebuilt housing of the 2009 and 2016 earthquakes.

Example places: Ancona, Pesaro, Urbino, Macerata, Fermo, Ascoli Piceno, Camerino, L'Aquila, Pescara, Chieti, Teramo, Sulmona, Campobasso, Isernia. Sources: ita-100, ita-101, ita-113, ita-114, ita-115, ita-110, ita-111, ita-8, ita-9. Confidence: medium.

### `ita-lazio`: Lazio (IT-62)

Rome's warm ochres, reds and yellows, its palazzine and the brick-faced intensive blocks of the 1950s and 1960s with roof terraces, and tuff and peperino towns in the provinces.

Rome dominates: two thirds of the region's dwellings are flats, in palazzine and tall intensive blocks of 1946-1990, rendered in warm ochres, yellows and reds or faced with brick, many under flat roof terraces; in the province, tuff (tufo) and peperino towns in the north and the Alban Hills, single-storey and unfinished houses, and the 1930s new towns and farmhouses of the Agro Pontino.

Example places: Rome, Ostia, Fiumicino, Guidonia, Tivoli, Frascati, Marino, Viterbo, Civita Castellana, Rieti, Latina, Sabaudia, Frosinone, Cassino, Gaeta. Sources: ita-100, ita-101, ita-121, ita-120, ita-122, ita-123, ita-124, ita-16. Confidence: medium.

### `ita-campania`: Campania (IT-72)

Flat roof terraces over yellow, cream and pink render, Naples' tuff palazzi and dense post-war concrete blocks, the pastel vaulted houses of the Amalfi coast and Capri, and bare concrete-and-brick houses inland.

The most apartment-heavy and concrete-framed region of the South: half of the residential buildings have more than one dwelling and 36% are reinforced concrete; flat terraces and low tiled roofs over render in the tuff yellows, Naples yellows, pinks and lime whites of the Neapolitan tradition, white vaulted houses on Capri and the Amalfi coast, and unfinished concrete-frame houses inland.

Example places: Naples, Torre del Greco, Pozzuoli, Caserta, Salerno, Avellino, Benevento, Positano, Amalfi, Capri. Sources: ita-130, ita-131, ita-132, ita-133, ita-134, ita-135, ita-136. Confidence: medium.

### `ita-apulia`: Puglia (IT-75)

Whitewashed one-storey houses under flat terraces, honey-coloured Lecce stone, fortified farms (masserie) and post-war flat-roofed blocks. The conical trulli are not drawn.

Low, flat-roofed houses of white lime wash and pale limestone: 45% of residential buildings have a single floor (58% in Lecce province) and 61% hold one dwelling; trulli with stone-slab cones in the Murgia, masserie with terrace roofs, and Lecce stone in the Salento.

Example places: Bari, Lecce, Taranto, Brindisi, Foggia, Ostuni, Alberobello, Martina Franca, Altamura, Gallipoli. Sources: ita-130, ita-131, ita-132, ita-133, ita-142, ita-143. Confidence: medium.

### `ita-calabria-basilicata`: Calabria and Basilicata (IT-77;IT-78)

Stone hill towns under coppo, concrete-frame houses with bare hollow-brick infill, many unfinished, flat-roofed blocks on the coasts, and the tufa houses of Matera.

Hill towns of stone under clay-tile roofs beside a large post-war stock of concrete frames with hollow-brick infill, many left unrendered or unfinished: 9.2% of Calabria's buildings were not in use (ruined or under construction) in 2011, with Valle d'Aosta and Abruzzo the highest shares in Italy; Matera's cave town.

Example places: Reggio Calabria, Cosenza, Catanzaro, Crotone, Vibo Valentia, Gerace, Potenza, Matera, Tropea. Sources: ita-130, ita-131, ita-132, ita-133, ita-150, ita-151, ita-152. Confidence: medium.

### `ita-sicily`: Sicilia (IT-82)

Flat-roofed rendered cubes in cream and pale yellow, honey limestone baroque towns, black lava stone around Etna, concrete blocks of the post-war expansion and unfinished houses.

The largest southern stock, and the most concrete outside Campania: 40% of residential buildings are reinforced concrete (51% in Palermo province); flat-roofed concrete cubes and post-war condominiums around Palermo and Catania, honey-coloured limestone baroque towns in the south-east, black lava stone around Etna, tiled hill towns inland.

Example places: Palermo, Catania, Messina, Siracusa, Ragusa, Noto, Trapani, Agrigento, Enna, Pantelleria. Sources: ita-130, ita-131, ita-132, ita-133, ita-158, ita-159, ita-160. Confidence: medium.

### `ita-sardinia`: Sardegna (IT-88)

Cream, yellow and peach render (from Alghero's colour plan), village courtyard houses of stone and earth block (ladiri) under coppo, granite and basalt in the interior, and white resort villas on the coasts.

A masonry island of low single-family houses: 70% of residential buildings are load-bearing masonry and only 14% concrete, 67% hold one dwelling; village courtyard houses of stone and earth brick behind high walls under curved tiles, cream and ochre render in the towns, and resort villages on the coast.

Example places: Cagliari, Sassari, Alghero, Olbia, Nuoro, Oristano, Sanluri, Carbonia, Porto Cervo. Sources: ita-130, ita-131, ita-132, ita-133, ita-167, ita-168, ita-169. Confidence: medium.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/ITA-sources.csv`](tables/ITA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ita-1 | S | ANCE on Istat, the housing stock at the 2011 census | Buildings, dwellings, periods |
| ita-2 | S | Istat, note to the Chamber of Deputies, December 2025 | 2021 stock, masonry share, illegal building |
| ita-3 | S | Istat census 2011, buildings by use and region (Aosta yearbook table) | Stock shares, macro-areas |
| ita-4, ita-5 | S | Eurostat, Housing in Europe 2024 and 2025 | EU context only |
| ita-6 | L | EPISCOPE/TABULA country page, Politecnico di Torino | Single- and multi-family counts |
| ita-7, ita-8, ita-9 | L | World Housing Encyclopedia reports 28, 29, 206 | Old-town rows and blocks |
| ita-10 | L | Minghini and Tullini 2021 | Precast industrial sheds |
| ita-11 to ita-14, ita-21, ita-22 | L | Wikipedia (it): Cascina a corte, Masseria, Trullo, Casa colonica, Dammuso, Maso chiuso | Farm types |
| ita-15 to ita-20 | L | Wikipedia (it): Serranda, Palazzina, Casa a schiera, INA-Casa, Casa di ringhiera, Tegola | Shutters, building types, tile |
| ita-23, ita-24 | L | Wikipedia (it): Abusivismo edilizio, Capannone | Self-built houses, sheds |
| ita-25 to ita-28 | Ph | Commons categories: houses, houses by colour, rural houses, apartment buildings | Listings and counts only |
| ita-40 | S | Censimento della popolazione e delle abitazioni 2011: variabili censuarie per sezione di censimento (dati-cpa_2011, files R01-R20 and tracciato), building variables E1-E31 (Istat, 2016) | Residential buildings by load-bearing structure, period of construction (9 bins), storeys (1, 2, 3, 4+), dwellings per building and interni, summed here by region, province, commune and by section strata (houses, flats) |
| ita-41 | S | Edifici e abitazioni: nota sui dati definitivi del 15° Censimento generale della popolazione e delle abitazioni 2011 (Istat, 2014) | Prospetto 1: residential buildings by number of interni by region; Prospetto 2: dwellings by occupation by region |
| ita-42 | S | Annuario statistico italiano 2015, capitolo 18 Costruzioni (Tavole 18.1 and 18.2, census 2011) (Istat, 2015) | Buildings in use by kind of use (residential, productive, commercial, offices, tourist, services, other) and residential buildings by period (4 bins) by region; share unused |
| ita-43 | L | Losa (Wikipedia (it), contributors, 2026) | Stone-slab roofs: valleys where used (Aosta, Piedmont Alps, Valsesia, Valtellina, Valchiavenna, Liguria, Val Brembana), stones, laying, the Aosta obligation and its 2012 limit to historic centres |
| ita-44 | L | Rascard (Wikipedia (it), contributors, 2026) | Two-storey timber granary-houses on mushroom stones in the Ayas, Valtournenche and Lys valleys |
| ita-45 | L | Progettare nelle Terre Occitane: manuale per il recupero del patrimonio architettonico rurale e del paesaggio (annex 2 to the building code of Revello) (GAL Tradizione delle Terre Occitane; Comune di Revello, ) | Alpine houses of the Cuneo valleys: stone walls left bare or partly rendered with poor lime mortar; roofs of large or small lose, coppi near the plain, straw and shingles replaced by galvanised sheet from about 1900; balconies and loggias; cement and clay tiles named as intrusive |
| ita-46 | L | Lose addio per risparmiare: via l'obbligo di tetti tradizionali fuori dai centri (press clipping, regional press review) (Pellissier, C. (newspaper not named in the copy), in Regione Autonoma Valle d'Aosta, rassegna stampa energia, 2012) | Aosta: lose required only in historic centres and listed buildings after the change to regional law 11/1998 art. 37; 115,000 m2 of lose roofs subsidised in 2011 (5.4 million euro, 52.34 euro/m2); about 200 kg of slab per m2; tiles and sheet metal allowed elsewhere in grey or brown |
| ita-47 | L | Via Po (Wikipedia (it), contributors, 2026) | Turin arcades: Via Po 704 m long, 30 m wide with arcades added in 1720; joined to Piazza Castello, Via Roma and Via Pietro Micca as the longest arcade system |
| ita-48 | L | Cascina (Wikipedia (it), contributors, 2026) | Courtyard farm of Lombardy and Piedmont: plan types, parts, always masonry, mostly 1700-1800, 4-25 families, 144 cascine in the commune of Milan, conversions |
| ita-49 | L | Piano del colore e di riqualificazione delle facciate: relazione (Città di Borgo San Dalmazzo, 2024) | Piedmont colour plan practice: colours surveyed and coded in NCS with RAL equivalents for operators; facades foreign to the historic context to be painted in neutral greys or dove-grey (tortora); hinged shutters (persiane) among the coded elements |
| ita-50 | L | Piano del colore di Città Alta: documento unico (relazione, linee guida, specifiche tecniche) (Comune di Bergamo, 2019) | Bergamo upper town: local sandstone and calcarenite walls in grey-blue, ochre-yellow and greenish tones with white to pinkish Zandobbio stone; lime or silicate paints; hinged shutters; clinker and facing-brick claddings named as incongruous |
| ita-51 | L | Piano Paesaggistico Regionale: I paesaggi della Lombardia, ambiti e caratteri tipologici (volume 2, with images) (Regione Lombardia, 2010) | Landscape units: gallery (ballatoio, lobia) rural houses in the valleys, timber houses of Livigno and Trepalle, Valfurva timber houses, monumental cascine of the low plain, local stones and brick, coppi replaced by industrial roofing and brick by concrete in recent building |
| ita-52 | L | Quartiere Harar (Wikipedia (it), contributors, 2026) | Milan INA-Casa estate 1951-1955: nine five-storey slab blocks and twelve groups of two-storey houses, 942 flats |
| ita-53 | L | Il Piano del Colore per l'edilizia storica di Finale Ligure: il borgo storico di Finalmarina (Boero Bartolomeo S.p.A. for the Comune di Finale Ligure, 2021) | Ligurian painted facades: Genoese pink, Genoese red, wine reds, ochre yellow and pale yellow, with cold tones (light blue, light grey, light green); monochrome or two-tone fronts with white bands framing openings and a darker base; slate or black-stone portals |
| ita-54 | L | Ardesia (Wikipedia (it), contributors, 2026) | Ligurian slate: quarries in Val Fontanabuona, Recco and Valle Argentina; roofing use; colour iron-grey to blue, lead-black weathering to pale grey |
| ita-55 | L | Legge regionale 26 aprile 1985 n. 26: norme per il recupero dei valori tradizionali del paesaggio rurale ed urbano mediante l'impiego dell'ardesia negli interventi edilizi (Regione Liguria (text on edizionieuropee.it), 1985) | Regional grants per m2 for slate roofs and slate facade cladding, 50% more where slate is required |
| ita-56 | L | Centro storico di Genova (Wikipedia (it), contributors, 2026) | Genoa old town: 113 ha, about 23,000 residents in 2,305 building units (1999), grey slate roofs, 23.5% of buildings post-war |
| ita-57 | L | Biscione (Genova) (Wikipedia (it), contributors, 2026) | Genoa post-war hillside estates: Forte Quezzi INA-Casa 1956-1968, five blocks of 300-540 m on the contours, about 33 m high, 865 flats; Begato, CEP and Pra' estates |
| ita-58 | L | Piano del colore di Rapallo (summary sheet) (Boero Bartolomeo S.p.A. for the Comune di Rapallo, 2022) | Method only: facade colours surveyed visually against the NCS atlas, some checked with a spectrophotometer; the palette is printed in the maker's own codes, which were not converted |
| ita-70 | S | 15° Censimento della popolazione e delle abitazioni 2011: Edifici residenziali (dataflow DICA_EDIFICIRES, bulk download) (Istat (esploradati.istat.it), 2025) | Residential buildings in 2011 by load-bearing structure, period of construction, floors, dwellings in the building and their crosses, for Bolzano, Trento, Veneto, Friuli-Venezia Giulia, Emilia-Romagna and Italy |
| ita-71 | S | 15° Censimento della popolazione e delle abitazioni 2011: Famiglie in abitazione per caratteristiche dell'abitazione e dell'edificio (dataflow DICA_FAM_ABITED, bulk download) (Istat (esploradati.istat.it), 2025) | Private households in residential buildings by number of dwellings in the building and by period of construction: the stock_share cells and the apartment eras |
| ita-72 | S | Edifici e abitazioni: nuovi dati del 15° Censimento (nota, 11 agosto 2014) (Istat, 2014) | Dwellings by occupancy and residential buildings by number of dwellings, per region and autonomous province, 2011 |
| ita-73 | L | Maso (Wikipedia (it), contributors, 2026) | The maso: farm building of byre, hayloft and cart floor, separate or under one roof; timber in forested valleys, timber and masonry elsewhere; about 20,200 masi in Alto Adige, 13,300 of them closed |
| ita-74 | L | Vila (architettura) (Wikipedia (it), contributors, 2026) | Ladin hamlets of Val Badia and Gardena: majun barns with masonry lower floor and projecting timber upper floors, hay galleries round the barn, 79% of viles on steep slopes |
| ita-75 | L | Indirizzi e criteri generali per la disciplina degli interventi di recupero del patrimonio edilizio montano (Deliberazione della Giunta provinciale n. 611 del 22 marzo 2002) (Provincia autonoma di Trento, 2002) | Traditional mountain buildings of Trentino: roof coverings of larch shingles, porphyry or limestone slabs or galvanised sheet; lime renders; untreated timber |
| ita-76 | L | Manuale tipologico (relazione), settembre 1992 (Ufficio Tecnico Comprensoriale di Primiero (Gobber, Bettega, Gobber, Simoni, Meneguz; consultant A. Mioni), 1992) | Baite of Primiero: stone, timber or both; timber left to weather with unpigmented treatments; hay galleries (ballatoi) |
| ita-77 | L | Engadinerhaus (Wikipedia (de), contributors, 2026) | Stone house type of the Engadine, the Vinschgau and the Tyrolean Oberinntal: massive rendered stone walls with sgraffito, deep window reveals, three storeys |
| ita-78 | L | Il Veneto è pieno di capannoni inutili (Invernizzi, I., Il Post, 2022) | About 92,000 industrial sheds in Veneto, 11,000 empty, 32,000 in the provinces of Padua and Treviso, 41,300 ha; mostly built from the mid-1950s to the late 1980s, often standing alone beside the owner's house |
| ita-79 | L | Il piano del colore per l'edilizia storica di Soave (Progetto Colore, Città a Colori) (Boero Bartolomeo S.p.A. for the Comune di Soave (architects R. Molinarolo, F. Visonà), ) | Historic centre of Soave (Verona): 37 render tints found, mostly reds and yellows, some greenish and a few blue; 11 selected for the project street |
| ita-80 | L | Piano del colore (allegato C al regolamento edilizio) (Comune di Cavaion Veronese, ) | Veronese hill village: pre-1945 houses of local stone and brick with lime renders coloured with earths, oxides and crushed brick; post-1945 houses rendered, recently ETICS with synthetic paints; NCS-based palette of 25 tints in yellows, oxides, greens, earths and greys |
| ita-81 | L | Villa veneta (Wikipedia (it), contributors, 2026) | About 4,200 Venetian villas: 3,807 in Veneto and 436 in Friuli; patrician country houses with farm wings, 15th to 19th century |
| ita-82 | L | Barchessa (Wikipedia (it), contributors, 2026) | Arcaded farm wings beside Venetian villas, often surviving without the villa |
| ita-83 | L | Casone (architettura) (Wikipedia (it), contributors, 2026) | Thatched rectangular rural house of the Padua countryside and the lagoons, nearly all replaced in the 20th century |
| ita-84 | L | Carnia (Wikipedia (it), contributors, 2026) | Five rural house types of Carnia: blockbau on stone bases with galleries and shingle roofs, masonry houses with steep half-hipped roofs in beaver-tail tile, arcaded loggia houses |
| ita-85 | L | PRGC di Udine, appendice 4 alle norme: borghi rurali e zone B0 (variante 26) (Comune di Udine, ) | Friulian courtyard (corte) and rural house: river-stone walls, now often rendered, timber roofs and floors, galleries, passage (androne), dry-stone boundary walls; spread of detached villette |
| ita-86 | L | Bologna sta diventando più rossa (Il Post, 2022) | Bologna's facade colours in three families (red, yellow, orange) from a 1995 survey of 500 facades; the classic Bologna red between orange and salmon pink; colour table in the building code; lime-based historic finishes |
| ita-87 | L | Portici di Bologna (Wikipedia (it), contributors, 2026) | Porticoes: almost 40 km in the historic centre, 62 km in all; required on new houses from 1288, at least 2.66 m high, later 3.60 m |
| ita-88 | L | Paesaggi da ricostruire: linee guida per la tutela, valorizzazione, ricostruzione del paesaggio rurale nella bassa pianura emiliana (Regione Emilia-Romagna (ed. B. Marangoni), 2013) | Farm types of the Emilian plain after Gambi 1977 (single-body, Modenese and Bolognese separate-body courts, Reggiano porta morta); modern farm sheds as uniform volumes; coppo roofs advised on historic courts |
| ita-100 | S | 15° Censimento della popolazione e delle abitazioni 2011: Edifici residenziali (dataflow DICA_EDIFICIRES, bulk CSV) (Istat (IstatData / esploradati), 2011) | Residential buildings by region, province and large commune: structure (load-bearing masonry, reinforced concrete, other), period of construction, floors, dwellings per building, and their cross-tables; all shares and dwelling estimates in this survey are computed from it |
| ita-101 | S | Edifici e abitazioni: 15° Censimento della popolazione e delle abitazioni 2011 (statistical note of 11 August 2014) (Istat, 2014) | Residential buildings by number of dwellings and region (Prospetto 1); dwellings by occupancy and region (Prospetto 2), the denominators for dwelling shares |
| ita-102 | L | Piano del Colore e Restauro del Paesaggio Urbano (presentation) (Comune di Pietrasanta, 2020) | Colour ranges by area of a Tuscan municipality: historic centre (earths, yellow, orange and red ochres, pinks, lime whites), hill villages (exposed stone or stone and brick, low-saturation whites, ochres), 20th-century buildings (whites and greys), productive buildings; NCS notation |
| ita-103 | L | Piano del Colore e Restauro del Paesaggio Urbano: Quadro conoscitivo, relazione tecnica (R01) (Comune di Pietrasanta, 2020) | Colour survey method (colorimeter, NCS and ACC charts); historic palette of warm tones with almost no blue or green; walls of limestone and mixed stone and brick in hill villages; about 30% of surveyed buildings with non-conforming colours |
| ita-104 | L | Le “Leopoldine in Valdichiana”: studio per la conoscenza e il restauro di un patrimonio in stato di emergenza (master's thesis) (Vieri, L. (supervisor C. Tocci), Politecnico di Torino, 2022) | The Leopoldina farmhouse: isolated two-storey block, square or rectangular plan, central dovecote tower, brick masonry, hipped roof with tiles and coppi, outside stairs; periods of construction |
| ita-105 | L | Regolamento Edilizio (2025) (Comune di Firenze, 2025) | Traditional roof covering (embrici and coppi; Marseille tiles only on early-20th-century and industrial types); timber eaves with brick tiles; lime and fresco painting in the natural range of Florentine architecture; persiane alla fiorentina in green, grey or brown; shop grilles |
| ita-106 | L | Regolamento urbanistico, allegato A2: centro storico (norme per gli interventi) (Comune di Arezzo, ) | Historic-centre rules: coppi and traditional tiles, simple timber eave rafters, lime renders painted in traditional colours, timber windows, no roller shutters unless original; cotto and pietra serena for stairs |
| ita-107 | L | Colore, pietra e città: il colore delle pietre e il linguaggio dell'architettura a Perugia tra XV e XVI secolo (Funis, F., in AND (rivista di architetture, città e architetti), 2019) | Umbrian towns take the colour of the rock they stand on: Assisi pink, Gubbio white, Orvieto yellow-ochre tuff, Città di Castello blue-grey pietra serena, Todi white travertine, Terni light havana sponga stone, Perugia varied with white-and-pink banding |
| ita-110 | L | Abruzzo 2009 earthquake: housing solutions (Presidenza del Consiglio dei Ministri, Dipartimento della Protezione Civile, ) | C.A.S.E. project: 185 base-isolated buildings in 19 areas of L'Aquila, about 4,500 flats, delivered September 2009 to February 2010; about 1,900 timber MAP houses in the surrounding municipalities and about 1,400 modules in L'Aquila |
| ita-111 | S | Relazione di aggiornamento sui numeri dell'emergenza, sisma Centro Italia (22 August 2018) (Dipartimento della Protezione Civile, 2018) | SAE emergency homes after the 2016-2017 earthquakes: 3,587 delivered of 3,638 requested; 1,784 in the Marche, 815 in Lazio, 752 in Umbria, 236 in Abruzzo |
| ita-112 | L | Massone (architettura) (Wikipedia (it), contributors, 2026) | Earth houses (pinciara) of Abruzzo and the Marche, built until the early 1960s: walls about 80 cm at the base and 50 cm at the top, eaves over 50 cm, render rare, two-storey examples |
| ita-113 | L | Dimore primitive nelle Marche (Bollettino della Reale Società Geografica Italiana (author not legible in the extracted text), 1934) | Marche rural dwellings: brick farmhouses (case in cotto) with stables below and the dwelling above by an outside stair; earth houses (pagliare) with whitewashed walls, long eaves and tiled two-pitch roofs; map of their share of rural houses by commune. Year approximate, from dates in the text |
| ita-114 | L | Tesi di laurea on the historic centre of Urbino and its brick architecture (Seraghiti, C., Università di Bologna (AMS Laurea), ) | Stone and brick as the dominant building materials of the Marche, earth on the coast; brick as the material of most buildings in Urbino's centre, left exposed on load-bearing walls; stone in the rural buildings around. Only the first half of the file downloaded |
| ita-115 | L | Ascoli Piceno (Wikipedia (it), contributors, 2026) | Historic centre built mainly of travertine quarried nearby |
| ita-120 | L | Casa delle streghe (Wikipedia (it), contributors, 2026) | A 1952 Roman palazzina by Ridolfi and Frankl: reinforced concrete frame, four floors, rendered in the traditional colour of Roman palazzine (not named), patterned balcony parapets |
| ita-121 | L | Municipio Roma IV (Wikipedia (it), contributors, 2026) | Mostly post-war fabric; intensive building of the 1950s and 1960s near the centre with tall blocks and little green; older borgate of the 1930s and 1940s; INA-Casa estates in line, tower and row forms; later, less dense quarters of the 1962 public-housing plans |
| ita-122 | L | Peperino (Wikipedia (it), contributors, 2026) | Grey speckled volcanic stone (a welded tuff) quarried round Vitorchiano and Soriano nel Cimino (Viterbo) and Marino (Alban Hills); walls in Viterbo and its villages, later plinths, bands, paving, thresholds and stairs |
| ita-123 | L | Tufo (roccia) (Wikipedia (it), contributors, 2026) | Lazio tuffs and their colours (light grey Riano, grey Castelnuovo, red with black scoria Gallese, yellow Sacrofano and via Tiberina); building stone since the 7th century BC, still used in the Pontine new towns |
| ita-124 | L | Bonifica dell'Agro Pontino (Wikipedia (it), contributors, 2026) | Reclamation 1926-1937: about 4,000 farmhouses by one passage and 2,392 by the list of works, each with a stable, at the centre of the holdings; new towns (Littoria 1932, Sabaudia) in rationalist architecture. Only the first 100,000 characters of the page were read |
| ita-130 | S | 15° Censimento della popolazione e delle abitazioni 2011: Edifici residenziali (DICA_EDIFICIRES), bulk file with regions and provinces (Istat (esploradati data browser), 2011) | Residential buildings by load-bearing structure (masonry, reinforced concrete, other), by period of construction, structure by period, by number of floors, by number of dwellings, floors by dwellings, state of repair; region and province counts. Shares computed by the compiler |
| ita-131 | S | 15° Censimento della popolazione e delle abitazioni 2011: Edifici per stato d'uso e tipo di uso (DICA_EDIFICI1), bulk file (Istat (esploradati data browser), 2011) | Buildings in use by kind of use (residential, productive, commercial, office, tourist, services, other) and buildings not in use (ruined, derelict or under construction), by region |
| ita-132 | S | Censimento permanente della popolazione e delle abitazioni: abitazioni per epoca di costruzione e stato di occupazione, regioni e province (DF_DCSS_HUDW_2_PROV), 2021 (Istat (SDMX web service), 2021) | Dwellings in 2021 by period of construction, by region (the eras of the apartment rows) and dwelling totals |
| ita-133 | S | Edifici e abitazioni (nota, dati definitivi del 15° Censimento 2011) (Istat, 2014) | Residential buildings by number of units (interni) per region, buildings not in use by region; cross-check of the bulk tables |
| ita-134 | L | Torre del Greco: il Piano del Colore per il centro storico e le strutture di interesse storico-architettonico (Città a Colori) (Città di Torre del Greco with Boero Bartolomeo S.p.A., ) | Wall colour families of the Neapolitan building tradition (tuff yellows and ochres, Naples yellow and pinks, red ochre and Pozzuoli earth, grey Vesuvian stone, lime white); 20 of 28 wall tints warm; dark green or brown louvred shutters; building periods to 1870, 1870-1965, after 1965 |
| ita-135 | L | Il Piano del Colore per l'edilizia storica di Positano (Città a Colori) (Comune di Positano with Boero Bartolomeo S.p.A., ) | Amalfi-coast house types (short-front and long-front houses, mostly two storeys, palazzi, villas), post-1956 raising and infill; lime-based renders |
| ita-136 | L | Capri: una città e il suo centro storico, Progetto Colore (Città a Colori) (Città di Capri with Boero Bartolomeo S.p.A., ) | The cubic vaulted house as the first house form; facades rendered in pozzolana to the 1600s, then lime-washed white; varied colours along the harbour front |
| ita-137 | L | Scampia (Wikipedia (en), contributors, 2026) | Vele public housing blocks of 1962-1975 under Law 167; demolitions from 1997 |
| ita-142 | L | PPTR Puglia, elaborato 4.4.6: Linee guida per il recupero, la manutenzione ed il riuso dell'edilizia e dei beni rurali (Regione Puglia, Piano Paesaggistico Territoriale Regionale, ) | Rural building types by landscape area (trullo, casedda, lamia, pagliara, torre-masseria, masseria, casa colonica della Riforma); terrace roofs of tower-farms; white lime wash in central and southern Puglia; walls of limestone, tufo, carparo and pietra leccese, their colours and areas; standard block sizes |
| ita-143 | L | Ostuni (Wikipedia (en), contributors, 2026) | The 'white town': white-painted old town on a fortified hill |
| ita-150 | L | Paesaggi Reggini: Codice di pratica per il Centro Storico di Gerace (Soprintendenza Archeologia, Belle Arti e Paesaggio per la città metropolitana di Reggio Calabria e la provincia di Vibo Valentia, 2025) | Calabrian hill town: stone masonry in lime (earth mortars and earth renders in rural buildings), timber roofs of clay tiles, lime render carried to the ground, 'ncivata' render with inset tile shards, timber shutters mostly brown, stone-slab balconies on brackets |
| ita-151 | L | World Housing Encyclopedia report 30: Single-family reinforced concrete frame with masonry infill walls house, Italy (multifamily RC frame buildings of Potenza) (Leggeri, M.; Lacava, G.; Viola, E. (EERI/IAEE), 2002) | RC frame blocks with hollow clay-tile infill in Potenza: 4-10 storeys of 3.5-4 m, plan 20-50 m by 12 m, 10-30 dwellings, built before 1980 |
| ita-152 | L | Sassi di Matera (Wikipedia (it), contributors, 2026) | Cave and built dwellings in calcarenite, streets on roofs, about 15,000 people moved out 1952-1965 into new districts, restoration from 1986, UNESCO 1993 |
| ita-158 | L | Sack of Palermo (Wikipedia (en), contributors, 2026) | Post-war building boom in Palermo (1950s to mid-1980s, private peak 1957-1963): Art Nouveau villas replaced by concrete condominiums; over 4,000 licences in five years |
| ita-159 | L | Baglio (architettura) (Wikipedia (it), contributors, 2026) | Sicilian fortified courtyard farm: rubble stone in lime mortar, 0.5-1.5 m walls, dressed-stone corners and frames, few small openings, timber roofs with terracotta tiles; 16th-18th c., peasant bagli from the late 1800s |
| ita-160 | L | Sicilian Baroque (Wikipedia (en), contributors, 2026) | Black and grey lava stone in Catania and eastern Sicily; ordinary housing rebuilt simply after 1693 |
| ita-167 | L | Piano del Colore del centro storico di Alghero: relazione tecnica (Comune di Alghero, Settore Urbanistica, ) | NCS survey of the facade backgrounds of the sample streets, with the number of buildings per code and the plan's own RGB values (180 readings); sandstone (arenaria) fronts; renders and lime washes; historic white lime wash |
| ita-168 | L | Studio di coordinamento per i Piani Particolareggiati dei Centri Storici dell'Unione dei Comuni della Marmilla: caratteri costruttivi e degli elementi di dettaglio, abachi (Comune di Sanluri) (Unione dei Comuni della Marmilla; Università degli Studi di Cagliari, DICAAR, 2023) | Village courtyard houses: rubble walls in earth mortar, mud brick (ladiri) rare and on upper floors only, arched gateways, two-pitch and single-pitch roofs of curved tiles draining to the court, hip roofs only on palazzetti, eaves of projecting tile rows, internal shutters |
| ita-169 | L | Costa Smeralda (Wikipedia (en), contributors, 2026) | Resort coast developed from 1961 under a detailed plan; architects named |

- **Photographs:** none was viewed. The fetch tool returns a page's text, so only category listings, file names and counts were read. No image or file is copied anywhere.
- **Texts** are summarised in the compiler's words. Wikipedia pages are CC BY-SA 4.0; several carry notices that they lack sources.

## Gaps

- **No statistics on the look of buildings.** Italy's census records structure, age, storeys and state of repair, not wall finish, roof form or roof covering. Every material and colour share is judgement.
- **Storeys and building types:** not reached in the country survey; the regional surveys of 29 December 2026 reached the Istat 2011 bulk tables and use them (above). The census still does not split detached from attached houses, nor cross period with dwellings per building.
- **The TABULA typology** (typical walls, roofs and sizes by period) was not read: the Politecnico di Torino copy of the report refused the request (403) and the brochure is an encrypted file.
- **Refused or failed:** Springer (503, two papers on the national exposure model), the University of Bologna repository (403), the University of Genoa repository (expired certificate), Idealista (403), the Greenwich repository (403), the ministry's rural-architecture site (no such host). A regional digest of Istat building data and an arXiv paper came as files whose text could not be read.
- **Eurostat** gives the EU split between houses and flats but no figure for Italy on the pages read; its Statistics Explained service was closed until 4 January.
- **Shops and offices:** counts only. **Farms:** types from encyclopaedia pages, no counts, nothing on modern sheds.
- **Row houses:** the two reports describe hill towns of central Italy; rows elsewhere, and the modern suburban row, are judgement.
- **Hex colours** are the compiler's and were checked against no photograph.
