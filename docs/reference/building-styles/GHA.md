# Ghana (GHA): ordinary building styles

Ghana's 2021 census counted both dwellings and structures, so the ordinary building is well described. Of 10.0 million dwelling units, 63.3% are detached houses, 20.9% rooms in compound houses, 8.0% semi-detached and 3.1% flats; 64.1% have outer walls of cement block or concrete and 29.6% of mud brick or earth; 82.1% are roofed in metal sheet and 8.8% in slate or asbestos sheet (gha-1). Nearly everything is one storey: of 7.8 million conventional detached and semi-detached structures, 95.8% have a ground floor only (gha-2). The compound house, rooms round a shared courtyard, held 44.5% of dwellings in 2000 and is hardly built any more (gha-3). A fifth of all structures are not buildings in the usual sense but metal containers, kiosks and wooden structures, most of them shops (gha-2). Roof forms, every colour, windows and the office and industrial classes rest on the compiler's judgement or are left empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/GHA-regions.csv`](tables/GHA-regions.csv), [`tables/GHA-classes.csv`](tables/GHA-classes.csv), [`tables/GHA-sources.csv`](tables/GHA-sources.csv). Source ids such as `gha-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `gha-country`: Ghana | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most (dwelling units, 2021; gha-1, shares computed by the compiler from the regional counts):

- **Greater Accra:** 85% cement walls and 2% mud; 24% slate or asbestos roofs (Central 21%, Western 12%, under 2% in most other regions); 10% wooden dwellings; 27% compound units and 4% kiosks.
- **The five northern regions:** mud walls 55% (Northern), 56% (Savannah), 59% (Upper West), 64% (Upper East) and 85% (North East); thatch on 21% of roofs in Savannah, 11% in North East and 10% in Northern; compound units about 40% in Northern and North East. Mud roofs are now rare, 5% in Upper East.
- **Oti and Western North:** 75% and 60% mud walls under metal sheet (90% and 95%).
- **Ashanti:** 73% cement walls and 92% metal sheet; Kumasi's tenement sector of multi-storey compound houses (gha-4).

Climate classes are the compiler's; no source opened states them.

## National statistics

Dwelling units, 2021 census (gha-1; 10,006,420 units, 5,849,554 urban):

| Type of dwelling | Urban | Rural | Total |
|---|---:|---:|---:|
| Separate house (detached) | 53.8% | 76.6% | 63.3% |
| Compound house (rooms) | 27.1% | 12.2% | 20.9% |
| Semi-detached house | 8.5% | 7.2% | 8.0% |
| Flat or apartment | 4.6% | 1.0% | 3.1% |
| Wooden structure | 2.4% | 0.7% | 1.7% |
| Uncompleted building | 1.4% | 1.0% | 1.2% |
| Kiosk or metal container | 1.6% | 0.2% | 1.0% |
| Huts or buildings in one compound | 0.2% | 0.9% | 0.5% |

| Outer wall | Urban | Rural | Total |
|---|---:|---:|---:|
| Cement blocks or concrete | 82.5% | 38.3% | 64.1% |
| Mud bricks or earth | 10.6% | 56.4% | 29.6% |
| Wood | 4.5% | 1.5% | 3.2% |
| Landcrete | 0.9% | 1.6% | 1.2% |
| Metal sheet, slate or asbestos | 0.8% | 0.5% | 0.6% |
| Burnt bricks | 0.4% | 0.6% | 0.5% |

| Roof | Urban | Rural | Total |
|---|---:|---:|---:|
| Metal sheet | 80.3% | 84.7% | 82.1% |
| Slate or asbestos | 12.8% | 3.2% | 8.8% |
| Cement or concrete | 4.9% | 1.4% | 3.4% |
| Thatch, palm leaves or raffia | 0.4% | 6.8% | 3.1% |
| Mud, mud bricks or earth | 0.3% | 2.4% | 1.2% |
| Roofing tiles | 0.6% | 0.1% | 0.4% |

Structures, 2021 census (gha-2; 9,834,175 by type):

| Type of structure | Urban | Rural | Total |
|---|---:|---:|---:|
| Detached, ground floor only | 64.3% | 84.4% | 73.9% |
| Detached, one upper floor | 4.4% | 0.7% | 2.6% |
| Detached, two upper floors | 0.6% | 0.1% | 0.3% |
| Detached, three or more upper floors | 0.2% | 0.0% | 0.1% |
| Semi-detached, all heights | 2.8% | 1.7% | 2.3% |
| Terrace | 0.1% | 0.1% | 0.1% |
| Wooden structure | 10.2% | 9.1% | 9.7% |
| Metal container | 13.0% | 2.4% | 8.0% |
| Kiosk | 4.1% | 1.3% | 2.8% |

- **Completion (gha-2):** of 10.7 million structures 80.2% are fully completed and 10.0% roofed but not completed; of 5.9 million structures in a second table, which the compiler reads as those in residential use (its heading could not be read), 85.5% and 12.1%.
- **Over time (gha-3):** compound houses 44.5% of dwellings in 2000, 51.5% in 2010 and 20.9% in 2021; detached houses 25.3% in 2000 and 63.3% in 2021.
- **Rooms (gha-1):** 48.3% of occupied dwelling units have one room and 24.0% two.

## `detached_house`

- **Compound house:** single-room or chamber-and-hall units round an open courtyard, shared kitchen and bathrooms on one side, 8 to 15 households; usually one storey, sometimes more (gha-3, gha-5). In 2005-06 over half of urban households lived in one (gha-4). New ones are rare except in Tamale (gha-3, gha-4); old ones are being converted to self-contained units (gha-5).
- **Detached house:** sandcrete block, rendered and usually painted, under corrugated metal or, in Accra, asbestos sheet; modern coloured metal sheet on new houses (gha-4). In one high-income Accra suburb 97% of 30 houses had cement-block walls, 93% corrugated sheet roofs, 77% sliding glass windows and 23% louvres, all behind fence walls (gha-6).
- **Mud house:** 29.6% of dwellings, 56.4% in the country; coursed mud (atakpame), wattle and daub or sun-dried block, which cement render does not bond to well (gha-1, gha-4).
- **Unfinished houses:** about 12% of structures in residential use are roofed but not completed (gha-2); the table counts these as bare block.

Roof forms (gable 0.50, hip 0.35), pitch and colours are judgement; no photograph could be viewed.

## `terrace_row`

Semi-detached houses are 8.0% of dwellings; nine in ten semi-detached structures have a ground floor only, and terraces are 0.1% of structures (gha-1, gha-2). Materials are the national shares shifted towards the urban ones; forms and colours are empty.

## `apartment`

Flats are 3.1% of dwellings, 4.6% in towns and about 5% in Greater Accra, Ashanti and Western (gha-1). Only 45,539 detached structures have two or more upper floors, and 259,625 have one (gha-2). Kumasi has multi-storey compound houses (gha-4) and Accra modern apartment blocks (gha-14). Forms, colours and windows are empty.

## `shop_commercial`, `office`, `industrial`

- **Shops:** 785,986 metal containers, 273,372 kiosks and 950,057 wooden structures; about 14% are lived in, so most are shops and stores (gha-2). They stand on pavements, road edges and at market entrances, singly and in rows (gha-10, gha-11). Block-built shops are not counted by any source; one photograph page shows shops under dwellings (gha-19).
- **Offices and industry:** empty. Accra has towers and apartment blocks (gha-14); Tema has the port, refinery and factories (gha-13); the exposure model has 0.2 million commercial and 0.1 million industrial buildings (gha-7).

## `rural_farm`

Village houses stand for farm buildings. Rural dwellings: 56.4% mud walls, 38.3% cement; 84.7% metal sheet roofs, 6.8% thatch, 2.4% mud (gha-1). The old Asante courtyard house was of timber, bamboo and mud plaster (gha-12). Pitches and poultry houses as in the FAO manuals (gha-15, gha-16).

## Sources

21 sources: 2 statistics (two census volumes), 2 datasets, 12 literature, 5 photograph pages. Full list: [`tables/GHA-sources.csv`](tables/GHA-sources.csv).

| Ids | What |
|---|---|
| gha-1, gha-2 | 2021 census, volumes 3K (housing) and 3N (structures), Ghana Statistical Service |
| gha-3 to gha-6 | Compound housing brief, UN-Habitat housing profile, Kumasi study, Accra self-build survey |
| gha-7, gha-8 | Global Exposure Model: building counts (CC BY-NC-SA, reference only) |
| gha-9 to gha-16 | Sandcrete, containers in Accra (two), Asante buildings, Tema, Accra, two FAO manuals |
| gha-17 to gha-21 | Wikimedia Commons: one category and four photograph pages (captions only) |

## Gaps

- **No photograph could be viewed.** Every colour, the roof forms, pitches, windows and eaves are judgement or empty.
- **Non-residential buildings:** the census gives the use of structures only in figures that could not be read; shops in block buildings, offices, industry and farm buildings have no source.
- **Construction year:** not in the census volumes read.
- **Refused or failed:** the 2010 census housing monograph (redirected away), the 2024 UN-Habitat profile (no answer), a news page on the census (404), a journal article on kiosks (503), the page of tallest buildings (404).
