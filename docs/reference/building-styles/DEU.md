# Germany (DEU)

Part of the [regional building styles survey](README.md). Desk research by a software agent, December 2026. A person has not yet checked it.

Data: [`tables/DEU-regions.csv`](tables/DEU-regions.csv), [`tables/DEU-classes.csv`](tables/DEU-classes.csv), [`tables/DEU-sources.csv`](tables/DEU-sources.csv). Source ids such as `deu-5` refer to the sources file and to the table at the end of this page.

## Summary

Germany has about 20 million buildings with dwellings and about 2 million heated non-residential buildings. Four in five residential buildings are houses for one or two families, and nine in ten residential roofs are pitched. The street-level look changes mainly from north to south. In the north, walls are faced in red or dark clinker brick and roofs are steep. From the central uplands southwards, walls are rendered in white and pale colours, and in Alpine Bavaria roofs become shallow with wide eaves. Slate roofs and slate-hung walls mark the Rhenish Massif and the Thuringian and Saxon uplands. Half-timbered houses fill the old village and town cores between the Weser and the Main. The eastern Länder have the oldest stock and the panel-built estates of the GDR, and Berlin is a city of five-storey rendered tenements and large estates. The survey divides the country into seven regions. The national statistics behind it are good for dwelling type, building age, wall construction and flat against pitched roofs. Shares of roof forms, roof materials and all colours are the compiler's judgement.

## How to read this page

- **Statistics** are the census of 2022, the official building-completion statistics and the Saxon census sheet (`deu-1` to `deu-4`).
- **Surveys** by the Institut Wohnen und Umwelt (IWU) are representative samples: 7,364 residential buildings (`deu-5`) and about 5,100 non-residential buildings (`deu-7` to `deu-9`). The tables record them as `literature`, because they are not official statistics.
- **Colours** are hex values chosen by the compiler from written descriptions (red clinker, anthracite tile, white render). No photograph was measured. Treat every colour as `judgement`.
- **No 3DGeo-Tiles site is built in Germany**, so there is no `measured` evidence.
- Germany's Länder publish open LoD2 building models that record a roof type for each building. No published roof-type statistics derived from them were found, and no data was downloaded.

## National background

### Residential stock

| Fact | Value | Source |
|---|---|---|
| Buildings with dwellings, census 2022 | 19,957,268 | `deu-1` |
| Residential buildings, 2024 | 19.7 million: one-family 68%, two-family 14%, multi-family 18% | `deu-10` |
| Dwellings in multi-family houses, 2024 | 55% of all dwellings | `deu-10` |
| One- and two-family houses by form | detached 66.5%, semi-detached 17.1%, row 16.4% | `deu-6` |
| Multi-family houses by form | free-standing 40.8%, in a row or block 55.9%, other 3.3% | `deu-6` |
| Full storeys, one- and two-family houses | one 39%, two 56%, three or more 5% | `deu-6` |
| Full storeys, multi-family houses | one or two 41%, three or four 51%, five to nine 7%, ten or more 0.3% | `deu-6` |
| Roof type, all residential buildings | pitched 91.0%, flat 9.0% | `deu-5` |
| Built before 1979 | about 60% of residential buildings | `deu-10` |
| Built 2010–2024 | about 9% | `deu-10` |
| Mean floor area of a one-family house | about 155 m² | `deu-10` |

The census counts a house as "in a row" whether it is a row house or an apartment building in a closed block. Its building-type figures therefore cannot give the share of row houses on their own (`deu-1`, `deu-2`).

### Buildings with dwellings by Land, census 2022

| Land | Buildings | Region in this survey |
|---|---|---|
| Schleswig-Holstein | 866,852 | `deu-north` |
| Hamburg | 260,630 | `deu-north` |
| Lower Saxony | 2,366,185 | `deu-north` |
| Bremen | 144,040 | `deu-north` |
| Mecklenburg-Vorpommern | 419,400 | `deu-north` |
| North Rhine-Westphalia | 4,042,229 | `deu-rhine-ruhr` |
| Hesse | 1,443,324 | `deu-central-west` |
| Rhineland-Palatinate | 1,232,101 | `deu-central-west` |
| Saarland | 314,613 | `deu-central-west` |
| Baden-Württemberg | 2,566,980 | `deu-southwest` |
| Bavaria | 3,227,324 | `deu-bavaria` |
| Brandenburg | 712,675 | `deu-east` |
| Saxony | 861,100 | `deu-east` |
| Saxony-Anhalt | 593,737 | `deu-east` |
| Thuringia | 567,413 | `deu-east` |
| Berlin | 338,663 | `deu-berlin` |

Source: `deu-1`. The regions hold about 20% (North), 20% (Rhine-Ruhr), 15% (Central West), 13% (South-West), 16% (Bavaria), 14% (East) and 2% (Berlin) of these buildings.

### Wall construction of residential buildings

The IWU survey of 2010 is the only source found that splits wall construction by part of the country (`deu-5`). Its three parts do not match the regions here: "North" is Schleswig-Holstein, Hamburg, Lower Saxony, Bremen and North Rhine-Westphalia; "South" is Hesse, Rhineland-Palatinate, Baden-Württemberg, Bavaria and Saarland; "East" is the five eastern Länder and Berlin.

| Wall type (share of buildings) | Germany | North | South | East |
|---|---|---|---|---|
| Single-leaf masonry | 61.3% | 32.4% | 85.1% | 63.4% |
| Cavity (double-leaf) masonry | 29.9% | 61.2% | 6.5% | 21.5% |
| Half-timber | 3.1% | 2.4% | 2.9% | 4.9% |
| Timber prefabricated and other timber | 3.7% | 3.3% | 4.3% | 3.2% |
| Concrete panels | 1.9% | 0.7% | 1.0% | 6.7% |

- A follow-up telephone survey asked about the outer surface. In the North about 75% of cavity walls are faced in clinker or visible brick and 20% are rendered. In the South about 95% of single-leaf walls are rendered. Across Germany about 85% of single-leaf walls are rendered (`deu-5`).
- Half-timber is 4.4% of buildings built up to 1978 and under 1% of later ones. Timber construction is 1.5% of the old stock and 13% of buildings built from 2005 (`deu-5`).
- Concrete panels are under 1% of one- and two-family houses and 7.7% of multi-family houses (`deu-5`).
- Of 102,955 residential buildings completed in 2021, the main structural material was brick or clay block in 30%, aerated concrete in 21%, timber in 20%, sand-lime brick in 17% and reinforced concrete in 8% (`deu-3`). This is the structure behind the facade, not the visible surface.

### Eras

Counts of residential buildings built up to 2009, from the census of 2011 (`deu-6`):

| Built | Detached one- and two-family | Semi-detached and row | Multi-family (3–12 dwellings) |
|---|---|---|---|
| to 1918 | 13% | 13% | 16% |
| 1919–1948 | 11% | 14% | 13% |
| 1949–1978 | 39% | 34% | 45% |
| 1979–2009 | 37% | 40% | 26% |

- The typology describes each period (`deu-6`): local materials, half-timber and solid stone or brick before 1860; masonry with decorated street fronts in stucco, sandstone or clinker from 1860 to 1918; plain single- and double-leaf masonry between the wars; simple post-war masonry, often from rubble; concrete structures and the first high-rise estates from the late 1950s; prefabricated houses and sandwich panels in the 1970s.
- In the GDR, block and strip construction began in the early 1950s and large-series panel building dominated apartment building from the late 1950s (`deu-6`).

### Non-residential stock

The dataNWG survey found about 21 million non-residential structures, most of them garages, sheds and other outbuildings. About 1.98 million are heated or cooled buildings (`deu-7`). By main function (`deu-9`):

| Function | Buildings (thousands) | Built before 1979 |
|---|---|---|
| Production, workshop, storage and works buildings | 666 | 55% |
| Offices and administration | 307 | 62% |
| Hotels, hostels, restaurants | 270 | 75% |
| Trade (shops, retail) | 187 | 50% |
| Schools, nurseries | 154 | 56% |
| Culture and leisure | 141 | 65% |
| Sport | 78 | 65% |
| Technical (supply and disposal) | 70 | 24% |
| Health and care | 63 | 38% |
| Research and universities | 23 | about half |
| Transport | 22 | about 60% |

- **Roofs:** about 53% of these buildings have a pitched roof and 47% a flat one. The survey counts roofs up to 22 degrees as flat. Old buildings (to 1978) are 58% pitched; later ones are about 54% flat. Service buildings are 55% pitched and production buildings about 50% (`deu-8`).
- **Facades by area:** solid construction (masonry, concrete) is 87% for service buildings and 70% for production buildings. Lightweight construction (timber, metal) is 7% and 28%. Facade systems such as glass walls are 5.5% and 1.7% (`deu-8`).
- **Glazing:** about 647 of 1,888 million m² of facade are transparent, about one third (`deu-8`).
- **Size:** the mean gross floor area is about 1,770 m² per building (`deu-8`). Office space sits mostly in small and medium-sized buildings (`deu-7`).
- **New building:** of 13,235 non-farm commercial buildings completed in 2021, 30% were mainly reinforced concrete, 29% steel and 17% timber. Of 4,494 farm buildings, 35% were timber, 28% steel and 25% reinforced concrete (`deu-3`).

These figures are national. No source split non-residential buildings by Land. The shop, office and industrial rows are therefore the same pattern in every region, with only the brick-to-render balance and a few notes changed by judgement.

### Things common to all regions

- **Roof pitch and eaves run north to south.** Steep roofs with short overhangs are usual in the north, and shallower roofs with wide overhangs in the south (`deu-18`). Bavarian guidance separates shallow roofs (to about 30 degrees), which belong to the mountains and to stone-covered roofs, from steep roofs (from about 35 degrees) (`deu-14`).
- **Roof coverings follow the old local material.** Thatch belongs to the north, slate to the country between Moselle and Rhine and to the Sauerland, plain tiles (Biberschwanz) to the south and east, and wood shingles to the Alpine foothills and forest uplands (`deu-19`). German guidance speaks of about two dozen distinct "roof landscapes" (`deu-14`).
- **Windows** in the old stock are upright and set in a solid wall. Design rules in every region surveyed ask for upright formats (`deu-12`, `deu-13`, `deu-16`). Post-war houses and blocks have squarer windows.
- **Settlers' houses** of the 1920s to 1950s are found at the edge of towns everywhere: one and a half storeys, gable roof, large garden (`deu-36`).
- **About 2.4 million half-timbered buildings** survive. Many frames were clad in slate or boards, or rendered over, in the 18th and 19th centuries (`deu-22`).

## Regions

| Region | Länder | Why it is distinct | Confidence |
|---|---|---|---|
| `deu-north` North German coast and plain | DE-SH, DE-HH, DE-HB, DE-NI, DE-MV | Clinker brick walls, steep red or anthracite roofs, thatch on the coasts, brick-infilled hall houses | medium |
| `deu-rhine-ruhr` Rhineland, Ruhr and Westphalia | DE-NW | Mixed brick and render, post-war rebuilding, colliery housing, slate-hung houses in the uplands | medium |
| `deu-central-west` Hesse, Rhineland-Palatinate and Saarland | DE-HE, DE-RP, DE-SL | Rendered houses, half-timbered cores, slate in the Rhenish Massif, red sandstone | low |
| `deu-southwest` Baden-Württemberg | DE-BW | Rendered houses under clay tiles, many small apartment houses, Black Forest farmhouses | low |
| `deu-bavaria` Bavaria | DE-BY | White render; shallow wide-eaved roofs and timber balconies in the south, steep red roofs and sandstone in Franconia | low |
| `deu-east` Eastern Länder | DE-BB, DE-ST, DE-SN, DE-TH | Oldest stock, rendered Gründerzeit blocks, GDR panel estates, slate uplands, Umgebinde houses | medium |
| `deu-berlin` Berlin | DE-BE | Five-storey rendered tenements round courtyards and large estates; few houses | low |

Where a boundary cuts a Land, the Land sits in the region that holds most of its buildings:

- **Lower Saxony** is in the North. Its southern uplands (Harz foreland, Weser uplands) look like the half-timbered Central West.
- **Mecklenburg-Vorpommern** is in the North for its brick, thatch and hall houses. Its towns also have eastern panel estates.
- **North Rhine-Westphalia** is one region. The Münsterland looks like the North and the Sauerland like the slate uplands.
- **Bavaria** is one region. Franconia differs from the south and is described in the notes.
- **Brandenburg** is in the East. Its plain villages have more brick and fewer slate roofs than Saxony or Thuringia.

## North German coast and plain (`deu-north`)

Schleswig-Holstein, Hamburg, Bremen, Lower Saxony and Mecklenburg-Vorpommern. About 4.1 million buildings with dwellings. The defining fact is the brick-faced cavity wall: 61% of residential buildings in the survey's North have cavity walls, and three quarters of those show clinker or brick (`deu-5`). That survey region includes North Rhine-Westphalia, so the share in this region alone is probably higher.

### Detached house

- **Form:** one storey with a converted roof, or two storeys. Gable roofs dominate, with half-hips and hips on older and rural houses. Pitch is steep, about 35–50 degrees, with a short overhang (`deu-18`).
- **Walls:** red, red-brown and dark clinker facing brick; some yellow brick; white or pale render on perhaps a quarter. Window frames are white.
- **Roofs:** clay pantiles and concrete tiles in red, dark red and anthracite. Thatch survives on the coasts, islands and heaths. Germany has about 50,000 thatched roofs, and thatch needs a pitch over 45 degrees (`deu-25`).
- **Town rules:** the Heide by-law asks for red to red-brown pantiles or slate at 45–60 degrees, facing brick in red, brown or yellow or fine render, and upright openings (`deu-16`).
- **Eras:** national shares; no Land figures were obtained.

### Terrace or row house

- **Bremen house:** the city's own terraced type, built from the mid-19th century to the 1930s. Two or three storeys over a half-basement, deep rather than wide, stuccoed and painted fronts, and a roof of about 27 degrees that is hardly seen from the street (`deu-30`).
- **Post-war rows:** two storeys, brick-faced, gable roofs.
- **Evidence:** shares and colours are judgement.

### Apartment

- **1920s:** clinker blocks and estates in Hamburg, Hanover, Bremen and Oldenburg. Clinker colours run from brown through red to violet (`deu-26`).
- **Post-war:** three- to five-storey brick or rendered blocks with gable or flat roofs; large estates in Hamburg (Steilshoop, Mümmelmannsberg, Osdorfer Born), Bremen (Vahr, Tenever) and Kiel (Mettenhof) (`deu-23`).
- **Mecklenburg-Vorpommern:** GDR panel estates. About 70% of Rostock's dwellings are in large estates (`deu-37`).

### Shop or commercial

- Town-centre shop houses in brick or render with upright upper windows; retail sheds at the edges. National non-residential pattern, with the brick share raised by judgement.

### Office

- Clinker office blocks of the Kontorhaus type (Chilehaus, Sprinkenhof) are a Hamburg and Bremen speciality (`deu-26`). Otherwise the national pattern.

### Industrial

- National pattern: about half flat or low-pitched roofs, metal cladding on about a quarter of facade area, the rest brick, render and concrete (`deu-8`).

### Rural or farm

- **Low German hall house:** dwelling, byre and barn under one roof. Timber frame with brick infill, great door in the gable. Gable roofs in Westphalia, half-hips in Mecklenburg, both in Lower Saxony and Holstein. Bays are about 2.5 m; large houses reach 25 m and more in length (`deu-20`).
- **Gulf house:** the brick farm of the Frisian marshes. Red clay tiles on the dwelling end; tiles below and thatch above on the barn; half-hip gables (`deu-32`).
- **Later buildings:** brick byres and steel or timber sheds with fibre-cement and metal roofs. Their share is judgement.
- **Reference photographs:** `deu-39`, `deu-40`.

## Rhineland, Ruhr and Westphalia (`deu-rhine-ruhr`)

North Rhine-Westphalia, about 4.0 million buildings with dwellings, the most of any Land (`deu-1`). Three landscapes share it: the brick plain of the Münsterland and Lower Rhine, the Rhine-Ruhr conurbation, and the slate uplands of the Bergisches Land, Sauerland and Siegerland.

### Detached house

- **Walls:** brick and render in roughly equal parts by judgement; slate-hung timber houses in the uplands.
- **Bergisches Haus:** dark grey slate cladding, black frame with white infill where the frame shows, white window surrounds and green shutters (`deu-28`).
- **Roofs:** gable roofs in concrete and clay tile, more anthracite than in the North; slate in the uplands.

### Terrace or row house

- **Colliery housing:** company settlements from the 1840s. The typical house is two-storey on a cross plan with four dwellings, each with a garden (`deu-38`). Garden-city estates followed from about 1905.
- **Other rows:** narrow town houses in the Rhenish cities; post-war rows everywhere.

### Apartment

- The cities were heavily bombed, so plain rendered and brick blocks of the 1950s and 1960s set the tone. Clinker estates of the 1920s stand in the Ruhr and Düsseldorf (`deu-26`). Köln-Chorweiler is the large estate named in the sources (`deu-23`).

### Shop or commercial, office, industrial

- National pattern. Old Ruhr works are brick with steel-framed windows (judgement).

### Rural or farm

- Westphalian hall houses, nearly all with gable roofs, some with rubble stone walls (`deu-20`). Slate-hung farmhouses in the uplands (`deu-28`). Brick courtyard farms in the Rhineland (judgement).

## Hesse, Rhineland-Palatinate and Saarland (`deu-central-west`)

About 3.0 million buildings with dwellings. The first region, going south, where render takes over: in the survey's South 85% of residential walls are single-leaf masonry, and about 95% of those are rendered (`deu-5`).

### Detached house

- **Roofs:** gable roofs of 35–55 degrees are named as the usual village form in Hesse. Districts with slate roofs and districts with clay-tile roofs alternate (`deu-12`).
- **Walls:** render in white, cream and pale yellow; half-timbered, facing-brick and stone fronts in the older stock; slate and timber cladding by district (`deu-12`).
- **Slate:** the country between Moselle and Rhine is the main German slate district (`deu-19`).

### Terrace or row house

- Closed rows of half-timbered and rendered houses in the village and small-town cores; many frames are rendered over (`deu-22`). Suburban rows since the 1950s.

### Apartment

- Rendered post-war blocks. Pre-1918 blocks in the larger cities have sandstone or stuccoed fronts (judgement). Frankfurt's Nordweststadt is the large estate named in the sources (`deu-23`).

### Shop or commercial, office, industrial

- National pattern. Frankfurt has the country's one large group of glass office towers; they are a very small share of office buildings (judgement).

### Rural or farm

- **Middle German (Ern) house:** the type south of the hall-house boundary. Two storeys from the 15th century, half-timbered or stone, with living room, hall and byre in a row. Larger farms group house, barn and byre round a yard (`deu-35`).
- **Eifel and Hunsrück:** stone single-roof farmhouses (`deu-31`).

## Baden-Württemberg (`deu-southwest`)

About 2.6 million buildings with dwellings. 16% belong to owners' associations, the highest share of any Land, which points to many small apartment houses (`deu-1`).

### Detached house

- Rendered walls, gable roofs under red, brown and anthracite tiles. Pitch and overhang lie between the steep north and the shallow Alpine south (`deu-18`). Shares are judgement on top of the southern wall statistics (`deu-5`).

### Terrace or row house

- No source specific to this Land. The row copies the southern rendered pattern.

### Apartment

- Three- and four-storey rendered houses with pitched roofs, and post-war blocks. Large estates are named at Mannheim-Vogelstang, Pforzheim-Haidach and Heidelberg-Emmertsgrund (`deu-23`).

### Shop or commercial, office, industrial

- National pattern.

### Rural or farm

- **Black Forest house:** dwelling and byre under one very large hip or half-hip roof at about 45–50 degrees, drawn far down and projecting widely. Timber upper floors on a stone base. Roofs were shingled on the heights and thatched with straw in the valleys; tiles are now usual (`deu-21`).
- **Elsewhere:** rendered and half-timbered farms with gable roofs (Alemannic half-timber, `deu-22`).

## Bavaria (`deu-bavaria`)

About 3.2 million buildings with dwellings. Two looks share the Land.

- **South** (Upper Bavaria, Allgäu, Bavarian Forest): shallow gable roofs with wide eaves, white render, timber balconies, boarded gables and barn ends.
- **Franconia** (north): steep gable roofs of about 45 degrees and more with little overhang, natural red plain tiles, sandstone door and window surrounds, half-timber in the old cores. Rendered masonry now dominates the villages (`deu-13`).

### Detached house

- **Walls:** render, mostly white. Timber boarding on gables and upper floors in the south.
- **Roofs:** clay and concrete tiles in red, dark red and brown, with anthracite on newer houses. The pitch range in the table (22–48 degrees) spans both parts of the Land.
- **Evidence:** southern wall statistics (`deu-5`), pitch gradient (`deu-14`, `deu-18`), Franconian guide (`deu-13`). Shares and colours are judgement.

### Terrace or row house

- No source specific to this Land. The row copies the southern rendered pattern.

### Apartment

- Rendered blocks with pitched or flat roofs. Munich-Neuperlach (about 24,000 dwellings, 55,000 residents) and Nuremberg-Langwasser are the largest estates (`deu-23`, `deu-37`).

### Shop or commercial, office, industrial

- National pattern.

### Rural or farm

- **Alpine foreland:** long farms with the dwelling end rendered and the barn end boarded, under one shallow roof. Reference photographs: `deu-43`, `deu-44`.
- **Bavarian Forest (Waldlerhaus):** dwelling part in log construction, byre in masonry, a gallery across the gable, shingle roofs on the old examples (`deu-17`).
- **Altmühl Jura:** limestone houses with roofs of thin limestone slabs, at most about 30 degrees, small windows and almost no overhang (`deu-34`).
- **Franconia:** steep-roofed yards in sandstone, render and half-timber (`deu-13`).

## Eastern Länder (`deu-east`)

Brandenburg, Saxony-Anhalt, Saxony and Thuringia. About 2.7 million buildings with dwellings. The census sheet for Saxony gives the only Land-level figures used in this survey (`deu-2`).

| Saxony, census 2022 | Buildings | Dwellings |
|---|---|---|
| Built to 1949 | 51.6% | 46.5% |
| 1950–1969 | 8.4% | 12.8% |
| 1970–1989 | 12.5% | 19.3% |
| 1990–2009 | 21.3% | 17.1% |
| 2010 and later | 6.3% | 4.3% |
| One or two dwellings | 76.2% | 32.7% |
| Three to twelve dwellings | 21.6% | 50.4% |
| Thirteen or more dwellings | 2.2% | 16.9% |
| Free-standing | 64.3% | 45.8% |
| Semi-detached | 12.3% | 7.8% |
| In a row (row houses and closed blocks) | 18.6% | 39.9% |

### Detached house

- Half the buildings predate 1950, far more than in the west. Rendered masonry dominates; the survey's East has 63% single-leaf masonry, 22% cavity walls, 5% half-timber and 7% concrete panels (`deu-5`).
- Roofs are steep gables in plain tile and other clay tile, with slate in the Thuringian and Saxon uplands (`deu-15`).
- About a quarter of buildings date from after 1990 and look like western houses.

### Terrace or row house

- The census share "in a row" mixes row houses with closed apartment blocks. The row-house share is not known.

### Apartment

- **Gründerzeit blocks (1860–1918):** masonry with decorated street fronts in stucco, sandstone or clinker (`deu-6`); three to five storeys; mansard or gable roofs.
- **GDR blocks:** block-built from the 1950s, panel-built from the late 1950s. About 1.8–1.9 million panel dwellings were built (`deu-23`). The WBS 70 series alone gave about 645,000 dwellings: 5, 6 or 11 storeys, a 6 m grid, storeys of 2.80 m, depths of 10.8–15 m (`deu-24`).
- **Estates:** large estates hold about 22% of eastern dwellings against 3% in the west. Halle-Neustadt, Leipzig-Grünau and Chemnitz (Fritz Heckert) each have 20,000–40,000 dwellings (`deu-37`).
- **Today:** most panel blocks are insulated and rendered in pale colours. This is the compiler's knowledge and is not from an opened source.

### Shop or commercial, office, industrial

- National pattern. GDR-era precast halls are noted by judgement.

### Rural or farm

- Three- and four-sided farmyards of rendered, brick and half-timbered buildings (`deu-31`, `deu-35`).
- **Umgebinde house:** a log-built room inside a frame of timber posts and arches, with a timber-framed and often slate-hung upper floor. About 19,000 survive, more than 6,000 of them in Upper Lusatia (`deu-33`).
- The Saxon rural guide lists the regional materials: brick and render on the plain, ore-bearing stone and timber in the Ore Mountains, sandstone on the Elbe, slate for roofs and walls at the upland edge (`deu-15`).

## Berlin (`deu-berlin`)

338,663 buildings with dwellings. Only 62% are owned by private persons, against 85% nationally, and 26% by housing companies (`deu-1`). No Berlin statistics on building type or age were obtained; the Berlin stock report that was opened shows them only as charts.

### Detached house and terrace or row house

- Houses stand at the edge of the city: settlers' houses, villas, estates of the 1920s and post-1990 houses. Both rows are judgement and copy the eastern pattern.

### Apartment

- **Tenements (Mietskasernen):** built under the building rules of 1858 and the plan of 1862. Street fronts were stuccoed and divided by cornices; rear wings enclose three or four courtyards in sequence (`deu-29`). Five storeys is the usual height by the compiler's knowledge; the opened source does not state it.
- **Panel estates in the east:** Marzahn (about 58,000 dwellings) and Hellersdorf (about 42,000) are the largest in the country (`deu-37`). The first 11-storey WBS 70 was built in Lichtenberg (`deu-24`).
- **Estates in the west:** Märkisches Viertel (about 17,000 dwellings, some 40% of them panel-built) and Gropiusstadt (about 18,500) (`deu-23`, `deu-37`).
- **Reference photographs:** `deu-41`, `deu-42`.

### Shop or commercial, office, industrial

- National pattern. Most shops are the ground floors of tenements (judgement).

### Rural or farm

- Not applicable. The row is empty.

## Measured evidence from our own sites

None. No 3DGeo-Tiles site has been built in Germany. When one is, its roof-form shares and roof colours should replace the judgement in the matching region, and the open LoD2 roof types of that Land could be tabulated as a check.

## Sources

| Id | Kind | Source |
|---|---|---|
| `deu-1` | statistics | Thüringer Landesamt für Statistik (2025): census 2022 buildings with dwellings, table by Land |
| `deu-2` | statistics | Statistisches Landesamt Sachsen (2024): census 2022 data sheet, Freistaat Sachsen |
| `deu-3` | statistics | Destatis (2022): Bautätigkeit 2021, Fachserie 5 Reihe 1 |
| `deu-4` | statistics | Region Hannover (2025): census 2022 buildings, part I |
| `deu-5` | literature | IWU and Bremer Energie Institut (2010): Datenbasis Gebäudebestand, final report |
| `deu-6` | literature | IWU (2015): Deutsche Wohngebäudetypologie (TABULA/EPISCOPE) |
| `deu-7` | literature | IWU (2022): ENOB:dataNWG final report |
| `deu-8` | literature | IWU (2022): ENOB:dataNWG structural data report |
| `deu-9` | literature | IWU (2022): typology of non-residential buildings, working paper |
| `deu-10` | literature | dena (2026): Gebäudereport 2026, April update |
| `deu-11` | literature | BDEW (2026): census 2022 housing data visualised |
| `deu-12` | literature | Hessian ministry (2025): principles of regionally typical building |
| `deu-13` | literature | ALE Unterfranken (2019): Gut gebaut in Unterfranken |
| `deu-14` | literature | Bavarian ministry (2006): Leitlinien zum Bauen in der Dorferneuerung |
| `deu-15` | literature | K. Richter (2018): Gestaltungshinweise regionaltypisches ländliches Bauen, Saxony |
| `deu-16` | literature | Stadt Heide (1988): Gestaltungssatzung |
| `deu-17` | literature | Bayerisches Landesamt für Denkmalpflege (2017): Das Waldlerhaus |
| `deu-18` | literature | Baunetz Wissen: Dachneigung |
| `deu-19` | literature | Baunetz Wissen: Historische Dachdeckungen |
| `deu-20` to `deu-38` | literature | German Wikipedia articles: Hallenhaus, Schwarzwaldhaus, Fachwerkhaus, Plattenbau, WBS 70, Reetdach, Backsteinexpressionismus, Schieferdeckung, Bergisches Haus, Mietskaserne, Bremer Haus, Bauernhaus, Gulfhaus, Umgebindehaus, Jurahaus, Ernhaus, Siedlungshaus, Großwohnsiedlung, Zechensiedlung |
| `deu-39` to `deu-44` | photo | Wikimedia Commons: three categories and one file page from each (thatch in Schleswig-Holstein, panel building in Berlin, farmhouses in Upper Bavaria) |

Full titles, URLs, authors, licences and access dates are in [`tables/DEU-sources.csv`](tables/DEU-sources.csv).

- Wikipedia text is CC BY-SA 4.0. It is cited as reference and summarised, never copied.
- The Commons photographs are linked, not copied. Their licences are share-alike or attribution licences and are recorded per file.
- Most official reports state no licence. They are cited as sources of facts only.

## Gaps

### Evidence that was sought and not obtained

- **Census 2022 by Land.** The census database lists tables of buildings by type and year of construction (3000G series), but its data service refused guest access. The survey has Land figures for Saxony only. Building type and age for the other fifteen Länder are missing.
- **Row houses.** The census type "in a row" includes closed apartment blocks. No source separates row houses by Land.
- **Roof forms.** Only flat against pitched is known (91% pitched for residential, 53% for non-residential). The split between gable, hip, half-hip and mansard is judgement in every row.
- **LoD2 roof types.** No published statistics derived from the Länder LoD2 models were found.
- **Roof materials.** No statistic on the stock by roof covering was found, nationally or by region. Clay against concrete tile, and the shares of slate and thatch, are judgement.
- **Colours.** No measured colours. All hex values are judgement from descriptions.
- **Shutters and balconies.** No statistic was found. Both columns are empty in every row. Roller shutters are common on German houses and loggias on post-war blocks, but no share can be given.
- **Footprints.** Given only for houses (derived from mean floor area) and farm buildings (from described dimensions).
- **Stock shares.** Given only for apartments in the East. The split of buildings between classes by region needs the census tables above.
- **Non-residential buildings by region.** The only survey is national. Regional differences in shops, offices and industrial buildings are judgement.
- **Farm buildings.** Sources describe the historic types. The share of modern sheds and the ages of farm buildings are unknown.

### Fetches that failed

- Wikimedia Commons: the API returned "too many requests" from the workstation, and several guessed category addresses did not exist. Only three categories and three file pages were read, and no image was inspected.
- The German Wikipedia article "Einfirsthof" was opened but says nothing about Bavaria. The Upper Bavarian farmhouse is therefore described from the Bavarian guidance and the pitch gradient alone.
- The Berlin stock report (Statistischer Bericht F I 1) and the BDEW slides show their Land-level figures as charts whose values could not be read. The Berlin report is not cited.
- A Lower Saxony download turned out to be a census data-format description, not results. It is not cited.
- A steel-construction guide on roof and wall systems could not be downloaded. Industrial cladding types are judgement.
- The first web address tried for the BDEW slides returned "not found"; a second copy was read.

### Judgement calls to review

- **Mecklenburg-Vorpommern** in the North, not the East.
- **Franconia** kept inside Bavaria.
- **Brick share in the North** set above the survey's 61% cavity-wall figure, and North Rhine-Westphalia's set below it, because the survey pools the two.
- **`tile_hung`** is used for slate-hung walls, because the vocabulary has no slate cladding.
- **Renovated panel blocks** are recorded as `render` where insulated and as `precast_panel` where the panels still show; the split is judgement.
