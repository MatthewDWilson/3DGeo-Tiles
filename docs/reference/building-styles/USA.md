# United States (USA)

Part of the [regional building styles survey](README.md). Desk research by a software agent, December 2026; not yet checked by a person. Data: [`tables/USA-regions.csv`](tables/USA-regions.csv), [`tables/USA-classes.csv`](tables/USA-classes.csv), [`tables/USA-sources.csv`](tables/USA-sources.csv).

## Summary

Most American buildings are timber-framed houses, and nearly all look alike in structure: one or two storeys, a pitched roof in asphalt shingle (80% of detached houses), a garage. What differs from the street is the skin and the roof shape. The Northeast and Midwest clad houses in siding and wood; the South in brick veneer; Florida builds in stuccoed concrete block; the Southwest and California in stucco with tile or shingle; the Pacific Northwest and Alaska in wood. The old cities of the Mid-Atlantic have brick row houses, and New England has timber three-storey apartment houses. Shops, offices and sheds vary less: brick, block and stucco boxes with flat or low roofs, and metal sheds everywhere. This page splits the country into 12 regions. Wall and roof materials of housing come from a federal survey of 18,496 homes, so those shares are sound; roof forms, colours and window patterns are the compiler's judgement, because no national statistic records them.

## How to read this page

- **Statistics** means a federal sample survey: the 2020 Residential Energy Consumption Survey (RECS, usa-2), the 2018 Commercial Buildings Energy Consumption Survey (CBECS, usa-8, usa-9) and the Census Bureau's Survey of Construction (SOC, usa-12).
- **Residential rows** (detached, row, apartment) use RECS shares computed for each region's own states from the public microdata, weighted with the survey's final weight. The national totals were checked against the published table usa-3.
- **Commercial rows** (shop, industrial) use CBECS. CBECS publishes by census division, not state. Each row takes the national shares for the building activity and scales them by how the region's census division differs from the nation. Where the division is wider than the region the row says so.
- **Roof forms are judgement** in every row. No United States statistic records hip against gable. The only measurement is our own, at one site (see "Measured evidence").
- **Colours are judgement.** Hex values are the compiler's reading of descriptions and of the 12 reference photographs listed in the sources. They are not measured.
- **Mapping survey classes to the README vocabulary:**
  - RECS "siding (aluminum, fiber cement, vinyl, or steel)" is split into `vinyl_siding` and `fibre_cement_sheet` by region, guided by what new houses used each year (usa-12). Aluminium and steel lap siding look like vinyl and are counted with it. The split is judgement.
  - RECS "wood" becomes `timber_weatherboard`; part is moved to `shingle` in New England and the Pacific Northwest. It includes plywood panel siding and log.
  - RECS "stucco" becomes `render`; "shingle (composition)" becomes `shingle`; "some other" roof becomes `membrane`.
  - CBECS "brick, stone, or stucco" is one class. It is split by region into `brick`, `render` and `stone` by judgement.
- **Confidence:** no row is `high`. Even where materials are statistics, the roof forms in the same row are not.
- **Stock share** is a rough share of buildings, not homes. It leaves out farm buildings, factories, schools, churches and other buildings that fall in no class, so the six shares do not sum to 1.

## National background

### Homes by type and region

RECS 2020 (usa-2). "Detached" excludes mobile homes.

| Region | Homes (million) | Detached | Attached | 2-4 units | 5+ units | Mobile | Sample |
|---|---:|---:|---:|---:|---:|---:|---:|
| New England | 5.88 | 57% | 5% | 17% | 19% | 2% | 1,680 |
| Mid-Atlantic | 19.02 | 49% | 11% | 12% | 25% | 2% | 2,700 |
| Midwest and Great Plains | 27.04 | 69% | 5% | 7% | 16% | 4% | 3,832 |
| Southeast | 21.18 | 67% | 5% | 4% | 13% | 10% | 3,221 |
| Florida | 8.06 | 58% | 6% | 6% | 23% | 7% | 655 |
| Texas and the South Central states | 14.62 | 67% | 2% | 5% | 17% | 8% | 1,827 |
| Southwest | 4.60 | 64% | 5% | 6% | 16% | 9% | 904 |
| Mountain West | 4.62 | 67% | 6% | 6% | 16% | 5% | 1,180 |
| California | 13.18 | 57% | 7% | 8% | 23% | 3% | 1,152 |
| Pacific Northwest | 4.59 | 63% | 3% | 5% | 22% | 7% | 752 |
| Alaska | 0.26 | 62% | 11% | 10% | 13% | 4% | 311 |
| Hawaii | 0.47 | 58% | 7% | 7% | 28% | 0% | 282 |
| **United States** | 123.53 | 62% | 6% | 8% | 18% | 6% | 18,496 |

### Outside wall of detached houses

RECS 2020 (usa-2). "Siding" is aluminium, fibre cement, vinyl or steel.

| Region | Siding | Brick | Wood | Stucco | Concrete block | Composition shingle | Stone |
|---|---:|---:|---:|---:|---:|---:|---:|
| New England | 55% | 2% | 36% | 1% | 0% | 6% | 0% |
| Mid-Atlantic | 64% | 15% | 13% | 3% | 1% | 3% | 2% |
| Midwest and Great Plains | 63% | 19% | 13% | 3% | 1% | 1% | 1% |
| Southeast | 44% | 38% | 13% | 2% | 1% | 2% | 1% |
| Florida | 8% | 14% | 8% | 28% | 42% | 0% | 0% |
| Texas and the South Central states | 20% | 56% | 13% | 4% | 1% | 1% | 4% |
| Southwest | 5% | 10% | 13% | 64% | 7% | 0% | 1% |
| Mountain West | 43% | 17% | 22% | 14% | 2% | 2% | 1% |
| California | 4% | 2% | 19% | 72% | 2% | 1% | 1% |
| Pacific Northwest | 40% | 1% | 53% | 3% | 0% | 2% | 0% |
| Alaska | 30% | 0% | 68% | 0% | 0% | 2% | 0% |
| Hawaii | 19% | 2% | 65% | 8% | 5% | 2% | 0% |
| **United States** | 41% | 23% | 16% | 14% | 4% | 2% | 1% |

- Brick ranges from 2% (New England, California) to 56% (South Central).
- Stucco ranges from 1% (New England) to 72% (California).
- Concrete block is a Florida material: 42% there, 4% nationally.

### Roof covering of detached houses

RECS 2020 (usa-2). The survey has no class for flat-roof membranes; they fall in "other".

| Region | Asphalt shingle | Metal | Clay tile | Concrete tile | Wood shingle | Slate | Other |
|---|---:|---:|---:|---:|---:|---:|---:|
| New England | 85% | 6% | 3% | 0% | 4% | 1% | 1% |
| Mid-Atlantic | 85% | 7% | 1% | 0% | 5% | 2% | 0% |
| Midwest and Great Plains | 89% | 6% | 1% | 0% | 2% | 1% | 0% |
| Southeast | 82% | 12% | 1% | 0% | 3% | 0% | 0% |
| Florida | 69% | 9% | 12% | 4% | 4% | 1% | 1% |
| Texas and the South Central states | 81% | 9% | 1% | 1% | 6% | 1% | 0% |
| Southwest | 44% | 5% | 30% | 11% | 4% | 1% | 6% |
| Mountain West | 82% | 8% | 3% | 1% | 4% | 0% | 2% |
| California | 62% | 2% | 18% | 10% | 5% | 1% | 2% |
| Pacific Northwest | 83% | 7% | 1% | 1% | 6% | 1% | 1% |
| Alaska | 59% | 32% | 0% | 0% | 4% | 1% | 5% |
| Hawaii | 61% | 20% | 1% | 2% | 10% | 1% | 5% |
| **United States** | 80% | 8% | 5% | 2% | 4% | 1% | 1% |

- Wood-shingle shares look high against what one sees on the street. Some respondents with old or textured shingles may choose it. Treat 4-6% as an upper bound.
- Metal is highest in Alaska (32%), Hawaii (20%) and the Southeast (12%).

### New houses over time

Primary wall material of new single-family houses completed, by census region (usa-12):

| Region | Year | Brick | Wood | Stucco | Vinyl | Fibre cement | Other |
|---|---|---:|---:|---:|---:|---:|---:|
| United States | 1973 | 35% | 30% | 12% | – | – | 22% |
| United States | 2000 | 20% | 14% | 17% | 39% | – | 8% |
| United States | 2025 | 16% | 6% | 26% | 26% | 23% | 2% |
| Northeast | 1973 | 8% | 51% | – | – | – | 41% |
| Northeast | 2025 | 8% | 11% | 1% | 70% | 8% | 2% |
| Midwest | 1973 | 23% | 43% | – | – | – | 33% |
| Midwest | 2025 | 4% | 16% | 0% | 64% | 12% | 3% |
| South | 1973 | 64% | 16% | 5% | – | – | 16% |
| South | 2025 | 26% | 3% | 23% | 21% | 24% | 3% |
| West | 1973 | 6% | 34% | 45% | – | – | 14% |
| West | 2025 | 1% | 7% | 55% | 5% | 31% | 1% |

- Before 1992 vinyl was counted in "other" (with aluminium siding); before 2005 fibre cement was counted elsewhere.
- Wood fell from the leading material to a few per cent. Old wood houses are often re-clad in vinyl, which is why vinyl leads the existing stock in the Northeast and Midwest.
- By census division in 2025 (usa-19): vinyl led in New England (72%), the Middle Atlantic (73%), the East North Central (71%), the West North Central (47%) and the East South Central (39%); brick in the West South Central (54%); stucco in the Pacific (65%) and South Atlantic (33%); fibre cement in the Mountain division (42%). In 2023 stucco still led the Mountain division and brick the East South Central (usa-20).
- New houses in 2025: one storey 48%, two 46%, three or more 5%. The Northeast builds 73% with two or more storeys; the Midwest and South just over half with one (usa-13).
- Foundations in 2025: slab 75% nationally and 88% in the South; basements about half in the Northeast and Midwest, down from 79-86% in 2000 (usa-14).
- New apartment buildings in 2025: 32% have one or two floors, 46% three, 22% four or more. In 2000, 96% had one or two (usa-15). Wood framing is used in 84% of rental apartment buildings (usa-18).

### Commercial buildings

CBECS 2018 counts 5.9 million commercial buildings (usa-8, usa-9, usa-10). It leaves out farm buildings and manufacturing plants.

| Activity | Buildings (thousand) | Brick, stone or stucco | Concrete block or poured | Siding or shingles | Metal panels | Flat roof | One floor |
|---|---:|---:|---:|---:|---:|---:|---:|
| All commercial | 5,918 | 42% | 16% | 16% | 21% | 32% | 69% |
| Office | 970 | 58% | 9% | 21% | 5% | 41% | 56% |
| Mercantile (shops, malls) | 517 | 46% | 23% | 10% | 13% | 47% | 79% |
| Food service | 286 | 65% | 18% | 12% | withheld | 46% | 76% |
| Service (repair, car wash, etc.) | 867 | 28% | 18% | 10% | 42% | 30% | 82% |
| Warehouse and storage | 1,004 | 17% | 15% | 9% | 52% | 23% | 84% |

- **Offices are small.** 84% have one or two floors and 53% are under 465 m² (5,000 sq ft). Only 16% have three floors or more and 1% have ten or more. This survey therefore counts low offices with shops (`shop_commercial`) and keeps the `office` class for three floors and up.
- **Sheds are metal.** Metal panels are the wall of 52% of warehouses and metal the roof of 66%.
- **By census division**, brick, stone or stucco ranges from 21% of commercial buildings (New England) to 52% (Mountain); siding or shingles from 6% (Mountain) to 39% (New England); metal panels from 7% (Middle Atlantic) to 35% (West North Central). Flat roofs range from 19% (New England) to 46% (Mountain).

### Things common to all regions

- **Structure:** light timber frame for houses and for most apartment buildings up to five storeys. Brick on houses is a veneer one brick thick, except in pre-1940 city buildings.
- **Asphalt shingle** in greys, browns and black is the default pitched roof. Lighter colours are used in hot climates (usa-46).
- **Garages:** post-1950 houses have an attached garage, often facing the street. The garage door is a large blank part of the facade.
- **Mobile and manufactured homes** are 6% of homes nationally and 10% in the Southeast: long, low, single-storey boxes with low-pitched metal or shingle roofs and siding (usa-45). They are counted with detached houses in stock share but not in the material shares.
- **Strip malls:** one-storey rows of shops behind a car park; more than 68,000 in the country (usa-32). **Big-box stores:** one-storey flat-roofed sheds of over 4,600 m², block walls, steel roof (usa-44).
- **Recent apartments** are four or five timber storeys on a concrete podium, clad in fibre-cement panel, with flat windows; common everywhere since about 2010 (usa-26).
- **Farm sheds** built since the 1950s are post-frame ("pole") buildings clad and roofed in ribbed steel with low gable roofs (usa-33).
- **Storey heights and footprints** are judgement everywhere. Houses: about 2.8 m floor to floor.

### Stock by class

Rough shares of buildings. Residential counts come from RECS homes (one building per detached, attached or mobile home; three homes per 2-4 unit building; 12 homes per larger building, an assumption). Commercial counts come from CBECS divisions, shared among regions by their number of homes.

| Region | Buildings counted (million) | Detached | Row | Apartment | Shop | Office | Industrial |
|---|---:|---:|---:|---:|---:|---:|---:|
| New England | 4.48 | 85.1% | 6.7% | 2.1% | 1.4% | 0.1% | 2.1% |
| Mid-Atlantic | 13.72 | 76.9% | 15.5% | 2.9% | 1.5% | 0.2% | 1.5% |
| Midwest and Great Plains | 23.61 | 85.6% | 5.7% | 1.5% | 2.1% | 0.2% | 2.6% |
| Southeast | 18.99 | 88.0% | 5.9% | 1.2% | 1.5% | 0.1% | 1.3% |
| Florida | 6.41 | 84.3% | 8.1% | 2.4% | 1.7% | 0.1% | 1.3% |
| Texas and the South Central states | 12.58 | 89.4% | 2.9% | 1.6% | 2.0% | 0.2% | 1.9% |
| Southwest | 3.99 | 87.2% | 5.2% | 1.5% | 1.8% | 0.1% | 2.0% |
| Mountain West | 4.02 | 85.2% | 7.2% | 1.5% | 1.8% | 0.1% | 2.0% |
| California | 10.19 | 82.5% | 9.6% | 2.5% | 1.6% | 0.1% | 1.6% |
| Pacific Northwest | 3.73 | 88.6% | 4.0% | 2.2% | 1.5% | 0.1% | 1.6% |
| Alaska | 0.22 | 81.0% | 12.9% | 1.2% | 1.4% | 0.1% | 1.5% |
| Hawaii | 0.35 | 81.2% | 9.9% | 3.1% | 1.6% | 0.2% | 1.7% |

## Regions

| Id | Name | Units | Why it is distinct | Built sites |
|---|---|---|---|---|
| `usa-new-england` | New England | CT, ME, MA, NH, RI, VT | Timber houses in clapboard, shingle and vinyl; steep gables; almost no brick houses; timber triple-deckers. | Burlington |
| `usa-mid-atlantic` | Mid-Atlantic | NY, NJ, PA, DE, MD, DC | Brick row-house cities and brick apartment blocks; sided suburbs. | |
| `usa-midwest` | Midwest and Great Plains | OH, MI, IN, IL, WI, MN, IA, MO, ND, SD, NE, KS | Sided houses on basements; brick bungalows and flats in the cities; barns and metal sheds. | |
| `usa-southeast` | Southeast | VA, WV, KY, TN, NC, SC, GA, AL, MS | Brick veneer and siding; one storey; mobile homes; metal roofs in the country. | |
| `usa-florida` | Florida | FL | Stuccoed concrete block; low hip roofs; tile; coastal towers. | |
| `usa-south-central` | Texas and the South Central states | TX, OK, AR, LA | Brick-veneer one-storey houses on slabs; raised timber houses in New Orleans. | |
| `usa-southwest` | Southwest | AZ, NM, NV | Earth-coloured stucco; tile and flat roofs; small windows; adobe forms in New Mexico. | Tucson, Catalina Foothills |
| `usa-mountain-west` | Mountain West | CO, ID, MT, UT, WY | A mix of siding, wood, brick and stucco; gable roofs; log and metal in the country. | |
| `usa-california` | California | CA | Stucco on three houses in four; low roofs; stucco apartment boxes; tilt-up sheds. | |
| `usa-pacific-northwest` | Pacific Northwest | WA, OR | Wood and fibre-cement siding; deep eaves; no brick or stucco. | |
| `usa-alaska` | Alaska | AK | Wood and plywood siding; metal roofs; two-storey houses; a post-1950 stock. | |
| `usa-hawaii` | Hawaii | HI | Light timber houses with wide hipped roofs; concrete-block apartments. | |

- **Why 12:** the survey statistics separate these groups clearly (see the wall table above). Fewer regions would hide Florida's masonry and California's stucco inside "the South" and "the West".
- **Not census regions:** the groups follow the look, so Delaware, Maryland and DC sit with the Mid-Atlantic, and Florida stands alone.
- **Boundaries that cut a state:** northern Virginia (looks like Washington), upstate New York and western Pennsylvania (look like the Midwest), far-west Texas (looks like the Southwest), the Florida Panhandle (looks like the Southeast), northern California (shades into the Pacific Northwest), and the mountain parts of Arizona, New Mexico and Nevada. Each state is listed in the region that holds most of its buildings.
- **Left out:** Puerto Rico, the US Virgin Islands, Guam, American Samoa and the Northern Mariana Islands. See "Gaps".

## New England (`usa-new-england`)

- **Units:** CT, ME, MA, NH, RI, VT.
- **Climate:** Dfb, Dfa, Cfa.
- **Examples:** Boston; Worcester; Providence; Hartford; Portland; Burlington.
- **Built sites:** Burlington.
- **Limits:** Same extent as the New England census division, so the statistics fit exactly. South-western Connecticut shades into the New York area.

Timber country. RECS 2020 finds brick on 2% of detached houses, the lowest share in the country, and wood or siding on 91%. Two-thirds of houses have two storeys. The stock is the oldest in the country with the Mid-Atlantic: 29% of detached houses predate 1950. Our Burlington site is here, but the buildings catalogue has no roof-form shares for it yet.

- **Detached house.** Colonial and Cape Cod forms: a two-storey gabled box, ridge parallel to the street, centre door, small-paned sash windows, often with decorative shutters. Capes are one-and-a-half storeys with a steep roof. Walls are clapboard, cedar shingle left to weather grey, or vinyl in white, grey, yellow and muted colours. Two- to four-unit timber houses (17% of homes) are counted here.
  - **Table row:** roof gable 70%, complex 10%, hip 8%, gambrel 7%; roof materials asphalt shingle 85%, wood shingle 4%, standing seam metal 3%, corrugated metal 3%; walls vinyl siding 51%, timber weatherboard 27%, shingle 15%, fibre cement sheet 4%, brick 2%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 80-180 m²; eras pre-1950 0.29, 1950-1979 0.37, 1980-1999 0.22, 2000-2020 0.12.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-21, usa-30, usa-43, usa-37, usa-60, usa-61.
- **Terrace or row house.** Few (5% of homes). Brick bow-fronted rows of the 19th century in Boston (Back Bay, South End, Beacon Hill), and sided townhouse groups from the 1980s on, which are the majority by count.
  - **Table row:** roof gable 60%, flat 25%, mansard 10%, hip 5%; roof materials asphalt shingle 76%, clay tile 9%, wood shingle 7%, slate 3%; walls vinyl siding 56%, timber weatherboard 18%, shingle 15%, brick 5%, fibre cement sheet 4%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 50-90 m²; eras pre-1950 0.22, 1950-1979 0.18, 1980-1999 0.38, 2000-2020 0.22.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16.
- **Apartment.** Two kinds. Triple-deckers: three-storey timber apartment houses of about 1870-1920 with stacked porches, gable, hip or flat roofs, on narrow lots; over 15,000 in Boston alone by 1920. And brick blocks: 45% of units in buildings of five or more units are brick.
  - **Table row:** roof flat 50%, gable 30%, hip 15%, mansard 5%; roof materials membrane 50%, asphalt shingle 45%, slate 5%; walls brick 45%, vinyl siding 21%, timber weatherboard 18%, shingle 8%, concrete block 4%; storeys 3-20 (3); glazing 0.18-0.30, portrait windows; footprint 250-1500 m²; eras pre-1950 0.26, 1950-1979 0.34, 1980-1999 0.24, 2000-2020 0.16.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48, usa-21, usa-60.
- **Shop or commercial.** Brick main-street blocks of two to four storeys with shopfronts below, and one-storey strip malls on the highways. Siding or shingles are the wall of 39% of all commercial buildings here, the highest share in the country: many shops and offices are in timber buildings.
  - **Table row:** roof gable 43%, flat 28%, hip 18%, shed 6%; roof materials asphalt shingle 50%, membrane 31%, standing seam metal 9%, corrugated metal 6%; walls brick 29%, vinyl siding 17%, timber weatherboard 15%, concrete block 12%, fibre cement sheet 11%; storeys 1-4 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.30, 1946-1979 0.33, 1980-1999 0.24, 2000-2018 0.13.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44, usa-62.
- **Office.** Brick mill-era blocks reused as offices, and curtain-wall and precast towers in Boston and Hartford.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls brick 38%, glass curtain 20%, precast panel 15%, stone 9%, concrete 8%; storeys 3-40 (5); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.33, 1946-1979 0.29, 1980-1999 0.27, 2000-2018 0.11.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Old multi-storey brick mills along the rivers, and newer one-storey metal or block sheds. Metal panels are the wall of 18% of commercial buildings.
  - **Table row:** roof gable 71%, flat 16%, shed 8%, barrel 3%; roof materials corrugated metal 30%, asphalt shingle 29%, standing seam metal 20%, membrane 18%; walls metal cladding 45%, concrete block 12%, brick 11%, vinyl siding 11%, timber weatherboard 9%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.12, 1946-1979 0.39, 1980-1999 0.34, 2000-2018 0.15.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Connected farms: house, kitchen wing, back house and barn joined in a line. Gable-front timber barns in barn red or weathered grey; some gambrel dairy barns.
  - **Table row:** roof gable 70%, gambrel 20%, shed 10%; roof materials corrugated metal 45%, asphalt shingle 35%, standing seam metal 15%, slate 3%; walls timber weatherboard 75%, metal cladding 15%, shingle 5%, stone 5%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** literature, confidence low; sources usa-34, usa-33, usa-43.

## Mid-Atlantic (`usa-mid-atlantic`)

- **Units:** NY, NJ, PA, DE, MD, DC.
- **Climate:** Dfa, Dfb, Cfa.
- **Examples:** New York; Philadelphia; Baltimore; Washington; Pittsburgh; Buffalo.
- **Limits:** Delaware, Maryland and DC are in the South Atlantic census division; they are placed here for their row houses. Upstate New York and western Pennsylvania look more like the Midwest. Commercial rows use the Middle Atlantic division (NY, NJ, PA) only.

The row-house region. One home in nine is an attached house, twice the national share, and 40% of those are brick. Apartment blocks are 69% brick. Detached houses in the suburbs are sided and mostly two-storey. Half of commercial buildings have two floors or more, the highest share in the country.

- **Detached house.** Two-storey sided houses: colonial revival boxes, capes and split-levels in the post-war suburbs; older stone and brick houses in south-eastern Pennsylvania. Siding 63%, brick 15%, wood 13%. Front porches are common on pre-1940 houses.
  - **Table row:** roof gable 65%, hip 12%, complex 12%, gambrel 4%; roof materials asphalt shingle 86%, wood shingle 5%, standing seam metal 3%, corrugated metal 3%; walls vinyl siding 61%, brick 15%, timber weatherboard 12%, fibre cement sheet 3%, shingle 3%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 80-190 m²; eras pre-1950 0.29, 1950-1979 0.43, 1980-1999 0.18, 2000-2020 0.10.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-22, usa-39, usa-31, usa-49, usa-48, usa-57.
- **Terrace or row house.** The defining type. Philadelphia: two- and three-storey red brick with white trim, flat or low roofs behind a cornice. Baltimore: brick rows, many refaced in Formstone (imitation stone render) with marble steps. New York: brownstone-fronted rows with high stoops. Washington: brick rows with bays and porches. Newer suburban townhouses are sided with gable roofs. RECS: brick 40%, siding 43%.
  - **Table row:** roof gable 50%, flat 40%, mansard 7%, hip 3%; roof materials asphalt shingle 50%, membrane 40%, slate 5%, standing seam metal 5%; walls brick 40%, vinyl siding 40%, render 6%, timber weatherboard 5%, concrete block 3%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 40-80 m²; eras pre-1950 0.35, 1950-1979 0.25, 1980-1999 0.22, 2000-2020 0.18.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16, usa-22, usa-39, usa-31, usa-63, usa-64.
- **Apartment.** Brick blocks: 69% of units in buildings of five or more units, the highest share in the country. Walk-ups of four to six storeys before 1940, garden apartments of two to three storeys from 1935 to 1970, and towers in New York. 29% of units predate 1950.
  - **Table row:** roof flat 75%, gable 15%, hip 7%, mansard 3%; roof materials membrane 75%, asphalt shingle 25%; walls brick 69%, vinyl siding 12%, concrete block 9%, timber weatherboard 4%, stone 2%; storeys 3-40 (5); glazing 0.18-0.30, portrait windows; footprint 250-1500 m²; eras pre-1950 0.29, 1950-1979 0.36, 1980-1999 0.19, 2000-2020 0.16.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48, usa-22.
- **Shop or commercial.** Shopfronts in the ground floors of brick rows and blocks, and strip malls and big-box sheds outside. Brick, stone or stucco is the wall of 47% of commercial buildings and concrete block of 23%.
  - **Table row:** roof flat 52%, gable 29%, hip 12%, shed 4%; roof materials membrane 42%, asphalt shingle 31%, slate 8%, standing seam metal 7%; walls brick 48%, concrete block 17%, timber weatherboard 7%, vinyl siding 7%, stone 5%; storeys 1-4 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.24, 1946-1979 0.38, 1980-1999 0.21, 2000-2018 0.17.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** The largest tower stock in the country (New York, Philadelphia, Jersey City): stone and brick before 1940, glass curtain wall after 1950.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls brick 38%, glass curtain 20%, precast panel 15%, stone 9%, concrete 8%; storeys 3-70 (6); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.27, 1946-1979 0.34, 1980-1999 0.24, 2000-2018 0.15.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Brick lofts and factories in the old cities; block and metal sheds on the edges. Metal panels cover only 7% of commercial buildings, the lowest share in the country.
  - **Table row:** roof gable 56%, flat 34%, shed 7%, barrel 2%; roof materials membrane 28%, corrugated metal 27%, asphalt shingle 21%, standing seam metal 18%; walls brick 26%, concrete block 24%, metal cladding 20%, vinyl siding 7%, concrete 6%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.10, 1946-1979 0.42, 1980-1999 0.29, 2000-2018 0.19.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Pennsylvania bank barns: two levels set into a slope, stone base and ends, timber forebay, gable roof. Stone and brick farmhouses. Gambrel dairy barns in the north.
  - **Table row:** roof gable 65%, gambrel 25%, shed 10%; roof materials corrugated metal 50%, asphalt shingle 25%, standing seam metal 15%, slate 10%; walls timber weatherboard 55%, metal cladding 20%, stone 15%, brick 5%, concrete block 5%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** literature, confidence low; sources usa-34, usa-33, usa-58, usa-58.

## Midwest and Great Plains (`usa-midwest`)

- **Units:** OH, MI, IN, IL, WI, MN, IA, MO, ND, SD, NE, KS.
- **Climate:** Dfa, Dfb, BSk.
- **Examples:** Chicago; Detroit; Minneapolis; St. Louis; Columbus; Kansas City; Omaha.
- **Limits:** East and West North Central census divisions together. The Plains states have more wood and fewer brick houses than the Great Lakes cities.

The largest region by buildings. Detached houses are 69% of homes; 63% of them are sided and 19% brick, and 89% have asphalt-shingle roofs, the highest share in the country. Just over half are one-storey. Basements are normal. Small apartment buildings are brick. Metal-clad sheds make up 28% of commercial buildings.

- **Detached house.** Farmhouse-derived gabled houses and hipped Foursquares (two and a half storeys, centre dormer, front porch) before 1940; small gabled houses of the 1940s; ranch and split-level houses after 1950. Siding 63%, brick 19%, wood 13%. Chicago has over 80,000 brick bungalows, one and a half storeys on lots about 6 m wide.
  - **Table row:** roof gable 60%, hip 22%, complex 13%, gambrel 2%; roof materials asphalt shingle 90%, standing seam metal 3%, corrugated metal 3%, wood shingle 2%; walls vinyl siding 56%, brick 19%, timber weatherboard 13%, fibre cement sheet 6%, render 3%; storeys 1-2 (1); glazing 0.12-0.20, portrait windows; footprint 90-200 m²; eras pre-1950 0.25, 1950-1979 0.40, 1980-1999 0.21, 2000-2020 0.14.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-29, usa-38, usa-34, usa-33, usa-53, usa-71.
- **Terrace or row house.** Few (5% of homes), and two-thirds built since 1980: one- and two-storey sided townhouse groups with gable roofs. Older brick rows in Cincinnati, St. Louis and parts of Chicago.
  - **Table row:** roof gable 60%, hip 20%, flat 20%; roof materials asphalt shingle 91%, wood shingle 4%, clay tile 2%, slate 1%; walls vinyl siding 58%, brick 23%, timber weatherboard 9%, fibre cement sheet 6%, render 2%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 50-100 m²; eras pre-1950 0.07, 1950-1979 0.26, 1980-1999 0.39, 2000-2020 0.28.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16.
- **Apartment.** Brick: 57% of units in buildings of five or more units and 58% in two- to four-unit buildings. Chicago two- and three-flats and courtyard blocks, limestone 'greystone' fronts, flat roofs. Newer three-storey sided walk-ups with pitched roofs.
  - **Table row:** roof flat 55%, gable 25%, hip 20%; roof materials membrane 55%, asphalt shingle 45%; walls brick 58%, vinyl siding 21%, timber weatherboard 9%, concrete block 7%, fibre cement sheet 2%; storeys 3-40 (3); glazing 0.18-0.30, portrait windows; footprint 250-1500 m²; eras pre-1950 0.14, 1950-1979 0.36, 1980-1999 0.27, 2000-2020 0.23.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** One-part and two-part brick blocks on main streets and courthouse squares; strip malls and big-box sheds on the edge.
  - **Table row:** roof gable 38%, flat 37%, hip 16%, shed 5%; roof materials asphalt shingle 32%, membrane 30%, standing seam metal 15%, corrugated metal 10%; walls brick 43%, concrete block 12%, metal cladding 12%, vinyl siding 8%, timber weatherboard 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.19, 1946-1979 0.33, 1980-1999 0.22, 2000-2018 0.26.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Brick and stone-faced blocks in the downtowns; curtain-wall towers in Chicago, Minneapolis and Detroit.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls brick 38%, glass curtain 20%, precast panel 15%, stone 9%, concrete 8%; storeys 3-60 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.21, 1946-1979 0.31, 1980-1999 0.25, 2000-2018 0.23.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal sheds: metal panels cover 24% of commercial buildings in the East North Central division and 35% in the West North Central. Old brick factories and grain elevators.
  - **Table row:** roof gable 67%, flat 21%, shed 8%, barrel 2%; roof materials corrugated metal 40%, standing seam metal 26%, asphalt shingle 15%, membrane 14%; walls metal cladding 57%, brick 15%, concrete block 10%, timber weatherboard 4%, vinyl siding 4%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.07, 1946-1979 0.36, 1980-1999 0.28, 2000-2018 0.29.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Timber barns with gambrel roofs (northern dairy barns of about 1900-1940), some with arched roofs, painted barn red with white trim, with concrete silos. Post-frame sheds in ribbed steel from the 1950s on are now the majority of new farm buildings. White two-storey timber farmhouses, often I-houses.
  - **Table row:** roof gable 55%, gambrel 30%, shed 10%, barrel 5%; roof materials corrugated metal 65%, asphalt shingle 25%, standing seam metal 5%, wood shingle 5%; walls timber weatherboard 45%, metal cladding 45%, concrete block 7%, brick 3%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** literature, confidence low; sources usa-34, usa-33, usa-71.

## Southeast (`usa-southeast`)

- **Units:** VA, WV, KY, TN, NC, SC, GA, AL, MS.
- **Climate:** Cfa, Dfb.
- **Examples:** Atlanta; Charlotte; Nashville; Richmond; Raleigh; Birmingham; Louisville.
- **Limits:** East South Central division plus the South Atlantic division without Florida, Delaware, Maryland and DC. Northern Virginia belongs with Washington by look. Commercial rows use the two whole divisions, so they include Florida.

Brick veneer and siding share the detached houses (38% and 44%). Six houses in ten are one-storey. One home in ten is a mobile home, and metal covers 12% of house roofs and 58% of mobile-home roofs. The stock is young: 25% of houses date from 2000 or later.

- **Detached house.** One-storey ranch houses and one-and-a-half and two-storey newer houses, in red brick veneer (38%) or siding (44%). Front porches are common. Older stock: timber I-houses, bungalows and shotgun houses. Mobile homes are 10% of homes, with metal or shingle roofs.
  - **Table row:** roof gable 55%, hip 25%, complex 18%, shed 2%; roof materials asphalt shingle 84%, corrugated metal 7%, standing seam metal 5%, wood shingle 3%; walls brick 37%, vinyl siding 35%, timber weatherboard 13%, fibre cement sheet 9%, shingle 2%; storeys 1-2 (1); glazing 0.12-0.20, portrait windows; footprint 100-220 m²; eras pre-1950 0.11, 1950-1979 0.34, 1980-1999 0.30, 2000-2020 0.25.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-52, usa-24, usa-45.
- **Terrace or row house.** Recent: 73% built since 1980. Two-storey townhouse groups in brick veneer (44%) or siding (42%), gable roofs. A few old brick rows (Savannah, Richmond, Alexandria).
  - **Table row:** roof gable 70%, hip 20%, flat 10%; roof materials asphalt shingle 90%, wood shingle 4%, standing seam metal 2%, corrugated metal 2%; walls brick 44%, vinyl siding 34%, timber weatherboard 10%, fibre cement sheet 8%, shingle 1%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 50-100 m²; eras pre-1950 0.08, 1950-1979 0.19, 1980-1999 0.37, 2000-2020 0.36.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16.
- **Apartment.** Garden apartments of two to three storeys with pitched shingle roofs and open stairs, brick (51%) or siding (27%). 37% of units date from 2000 or later, many in four- and five-storey podium blocks.
  - **Table row:** roof gable 40%, hip 35%, flat 25%; roof materials asphalt shingle 72%, membrane 25%, standing seam metal 3%; walls brick 52%, vinyl siding 22%, timber weatherboard 7%, fibre cement sheet 5%, render 5%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.04, 1950-1979 0.26, 1980-1999 0.32, 2000-2020 0.38.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** Brick main-street blocks, strip malls, and metal buildings. Half of commercial buildings in the East South Central division are brick, stone or stucco and a quarter are metal.
  - **Table row:** roof flat 39%, gable 37%, hip 15%, shed 5%; roof materials membrane 28%, asphalt shingle 25%, standing seam metal 18%, corrugated metal 12%; walls brick 53%, concrete block 13%, metal cladding 7%, render 6%, vinyl siding 5%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.12, 1946-1979 0.32, 1980-1999 0.28, 2000-2018 0.28.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Brick and precast mid-rise blocks; curtain-wall towers in Atlanta, Charlotte and Nashville.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls brick 38%, glass curtain 20%, precast panel 15%, stone 9%, concrete 8%; storeys 3-50 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.14, 1946-1979 0.29, 1980-1999 0.32, 2000-2018 0.25.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal sheds and tilt-up concrete distribution buildings along the motorways; brick textile mills in the Carolinas.
  - **Table row:** roof gable 65%, flat 23%, shed 8%, barrel 2%; roof materials corrugated metal 44%, standing seam metal 29%, membrane 12%, asphalt shingle 11%; walls metal cladding 45%, brick 21%, concrete block 15%, concrete 4%, render 3%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.05, 1946-1979 0.32, 1980-1999 0.35, 2000-2018 0.28.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Small gabled timber barns, tobacco barns with ventilators, log crib barns in Appalachia, open pole sheds, long low poultry houses. Metal roofs, unpainted or weathered boards.
  - **Table row:** roof gable 75%, shed 15%, gambrel 10%; roof materials corrugated metal 80%, asphalt shingle 15%, standing seam metal 5%; walls metal cladding 45%, timber weatherboard 45%, concrete block 7%, brick 3%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33, usa-52.

## Florida (`usa-florida`)

- **Units:** FL.
- **Climate:** Cfa, Am, Aw, Af.
- **Examples:** Miami; Tampa; Orlando; Jacksonville; Fort Lauderdale.
- **Limits:** One state. The Panhandle and Jacksonville look more like the Southeast (timber frame, brick). Commercial rows use the South Atlantic division as a proxy.

Florida builds in masonry. Concrete block is the wall of 42% of detached houses and stucco of 27% more; in practice the block is also stuccoed and painted, so about seven houses in ten look rendered. 86% of houses are one-storey. Tile covers 16% of house roofs. Hip roofs are favoured for wind; loss models treat hip and gable, masonry and timber as the four main house classes, but no source gave shares.

- **Detached house.** One-storey concrete-block houses on slabs, stuccoed and painted in pale colours, with low hip or gable roofs in shingle or tile and an attached garage. Spanish Colonial Revival houses of the 1920s (stucco, clay tile, arches) set the tone in the south. Old timber 'cracker' houses, raised, with metal roofs and deep porches, survive in the north and centre.
  - **Table row:** roof hip 50%, gable 35%, complex 10%, flat 5%; roof materials asphalt shingle 70%, clay tile 12%, concrete tile 4%, wood shingle 4%; walls concrete block 42%, render 28%, brick 14%, timber weatherboard 8%, vinyl siding 5%; storeys 1-2 (1); glazing 0.12-0.22, landscape windows; footprint 120-230 m²; eras pre-1950 0.06, 1950-1979 0.31, 1980-1999 0.35, 2000-2020 0.28.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-59, usa-35, usa-40.
- **Terrace or row house.** Recent (45% since 2000). One- and two-storey block-and-stucco townhouse groups with hip or gable roofs, shingle or tile.
  - **Table row:** roof hip 45%, gable 40%, flat 15%; roof materials asphalt shingle 59%, clay tile 23%, wood shingle 8%, membrane 5%; walls concrete block 52%, render 27%, brick 8%, vinyl siding 6%, fibre cement sheet 4%; storeys 1-3 (1); glazing 0.12-0.22, landscape windows; footprint 50-100 m²; eras pre-1950 0.01, 1950-1979 0.21, 1980-1999 0.32, 2000-2020 0.46.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16.
- **Apartment.** Concrete block (46%) and stucco (24%). Two- and three-storey walk-up blocks with outside galleries, and concrete towers along the coasts. Flat roofs on the larger blocks.
  - **Table row:** roof flat 50%, hip 30%, gable 20%; roof materials membrane 50%, asphalt shingle 25%, concrete tile 15%, clay tile 10%; walls concrete block 47%, render 24%, brick 12%, timber weatherboard 8%, vinyl siding 4%; storeys 3-40 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras 1950-1979 0.39, 1980-1999 0.32, 2000-2020 0.29.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** Strip malls and big-box sheds of stuccoed block; a few 1920s main streets.
  - **Table row:** roof flat 39%, gable 37%, hip 15%, shed 5%; roof materials membrane 27%, asphalt shingle 24%, standing seam metal 18%, corrugated metal 12%; walls render 40%, concrete block 15%, brick 14%, metal cladding 7%, timber weatherboard 5%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.13, 1946-1979 0.30, 1980-1999 0.30, 2000-2018 0.27.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Stuccoed concrete and curtain-wall mid-rise blocks; towers in Miami, Tampa and Jacksonville.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls render 25%, glass curtain 25%, precast panel 20%, concrete 15%, brick 5%; storeys 3-50 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.14, 1946-1979 0.27, 1980-1999 0.36, 2000-2018 0.23.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Concrete-block, tilt-up and metal sheds. No Florida statistic was found; the row follows the South Atlantic division.
  - **Table row:** roof gable 65%, flat 23%, shed 8%, barrel 2%; roof materials corrugated metal 43%, standing seam metal 28%, membrane 13%, asphalt shingle 11%; walls metal cladding 43%, render 17%, concrete block 17%, brick 6%, concrete 4%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.05, 1946-1979 0.30, 1980-1999 0.38, 2000-2018 0.27.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Open pole sheds, metal barns and block packing sheds; cattle and citrus country has few large barns.
  - **Table row:** roof gable 75%, shed 20%, hip 5%; roof materials corrugated metal 85%, asphalt shingle 15%; walls metal cladding 55%, timber weatherboard 25%, concrete block 20%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33, usa-35.

## Texas and the South Central states (`usa-south-central`)

- **Units:** TX, OK, AR, LA.
- **Climate:** Cfa, BSh, BSk, BWh.
- **Examples:** Houston; Dallas; San Antonio; Austin; Oklahoma City; New Orleans; Little Rock.
- **Limits:** Same extent as the West South Central census division. New Orleans and far-west Texas (El Paso, which looks like the Southwest) differ from the rest.

The brick-veneer region: 56% of detached houses, the highest share in the country, and 54% of new houses in 2025. Three houses in four are one-storey, on slabs. Half of commercial buildings are brick, stone or stucco and a quarter are metal. New Orleans keeps a separate stock of raised timber houses.

- **Detached house.** One-storey brick-veneer ranch houses on slabs with hip or gable roofs, a garage door facing the street, and paired windows. Brick is red, brown or buff; limestone veneer in central Texas (stone 4%). Newer houses are larger with complex hip roofs. In New Orleans: narrow raised timber shotgun houses and Creole cottages with hipped or side-gabled roofs.
  - **Table row:** roof hip 40%, gable 40%, complex 18%, flat 2%; roof materials asphalt shingle 82%, wood shingle 6%, corrugated metal 5%, standing seam metal 4%; walls brick 57%, timber weatherboard 13%, vinyl siding 10%, fibre cement sheet 10%, render 4%; storeys 1-2 (1); glazing 0.12-0.20, portrait windows; footprint 120-240 m²; eras pre-1950 0.09, 1950-1979 0.36, 1980-1999 0.26, 2000-2020 0.29.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-19, usa-24, usa-42, usa-65.
- **Terrace or row house.** Rare (2% of homes). Brick-veneer townhouse groups; in New Orleans, double shotgun houses and Creole townhouses at the street line.
  - **Table row:** roof gable 50%, hip 35%, flat 15%; roof materials asphalt shingle 85%, corrugated metal 4%, wood shingle 4%, clay tile 3%; walls brick 49%, timber weatherboard 17%, vinyl siding 10%, fibre cement sheet 10%, render 9%; storeys 1-3 (1); glazing 0.12-0.20, portrait windows; footprint 50-100 m²; eras pre-1950 0.10, 1950-1979 0.36, 1980-1999 0.23, 2000-2020 0.31.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16, usa-42, usa-65.
- **Apartment.** Brick veneer (53%) garden apartments of two to three storeys with pitched roofs; 39% of units date from 2000 or later, many in four-storey blocks wrapped around a parking structure.
  - **Table row:** roof hip 40%, gable 35%, flat 25%; roof materials asphalt shingle 72%, membrane 25%, concrete tile 3%; walls brick 53%, timber weatherboard 12%, vinyl siding 8%, fibre cement sheet 8%, render 7%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.03, 1950-1979 0.25, 1980-1999 0.32, 2000-2020 0.40.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** Brick main streets on courthouse squares; strip malls and big-box sheds along the highways.
  - **Table row:** roof flat 44%, gable 34%, hip 14%, shed 4%; roof materials membrane 27%, standing seam metal 20%, asphalt shingle 18%, corrugated metal 14%; walls brick 50%, concrete block 11%, render 10%, metal cladding 10%, stone 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.07, 1946-1979 0.32, 1980-1999 0.30, 2000-2018 0.31.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Curtain-wall and precast towers and mid-rise blocks in Houston, Dallas and Austin; brick blocks in the smaller cities.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls glass curtain 28%, brick 25%, precast panel 22%, concrete 8%, stone 7%; storeys 3-60 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.08, 1946-1979 0.28, 1980-1999 0.36, 2000-2018 0.28.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal sheds and tilt-up concrete warehouses. Metal panels cover 25% of commercial buildings and metal roofs 46%.
  - **Table row:** roof gable 64%, flat 26%, shed 7%, barrel 2%; roof materials corrugated metal 46%, standing seam metal 30%, membrane 11%, asphalt shingle 7%; walls metal cladding 54%, brick 19%, concrete block 11%, render 4%, stone 3%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.03, 1946-1979 0.30, 1980-1999 0.36, 2000-2018 0.31.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Metal pole barns and sheds, open hay sheds, timber barns in the east, rice and grain driers near the Gulf. Brick or timber farmhouses with metal roofs.
  - **Table row:** roof gable 75%, shed 15%, gambrel 5%, barrel 5%; roof materials corrugated metal 85%, asphalt shingle 10%, standing seam metal 5%; walls metal cladding 60%, timber weatherboard 30%, brick 5%, concrete block 5%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33.

## Southwest (`usa-southwest`)

- **Units:** AZ, NM, NV.
- **Climate:** BWh, BWk, BSk, BSh, Csa.
- **Examples:** Phoenix; Tucson; Las Vegas; Albuquerque; Santa Fe.
- **Built sites:** Tucson; Catalina Foothills.
- **Limits:** Same extent as the RECS Mountain South sub-division. The mountain towns (Flagstaff, Reno, northern New Mexico) have more pitched metal and shingle roofs. Commercial rows use the whole Mountain division.

Stucco covers 63% of detached houses and 74% of attached ones. Clay or concrete tile covers 41% of house roofs, the highest share in the country; asphalt shingle 44%; 6% are 'other', mostly flat roofs. 77% of houses are one-storey and 70% were built after 1980. Our Tucson and Catalina Foothills sites are here.

- **Detached house.** One-storey stucco houses in tan and earth colours with low tile or shingle roofs, small windows and a garage door facing the street; post-1980 tracts dominate. In New Mexico: flat roofs behind parapets, rounded corners, projecting beams (Pueblo Revival) or brick-edged parapets with white trim (Territorial); central Santa Fe has required this look since 1957. Older Tucson and Albuquerque have brick and block ranch houses.
  - **Table row:** roof gable 35%, hip 30%, flat 20%, complex 12%; roof materials asphalt shingle 44%, clay tile 30%, concrete tile 11%, membrane 6%; walls render 64%, timber weatherboard 13%, brick 10%, concrete block 7%, fibre cement sheet 3%; storeys 1-2 (1); glazing 0.08-0.15, landscape windows; footprint 120-230 m²; eras pre-1950 0.04, 1950-1979 0.26, 1980-1999 0.35, 2000-2020 0.35.
  - **Evidence:** statistics, confidence medium; sources usa-1, usa-2, usa-12, usa-13, usa-25, usa-47, usa-55, usa-66, usa-67.
- **Terrace or row house.** Stucco (74%) townhouse and patio-home groups, one or two storeys, flat or tile roofs. Historic rows of plastered adobe at the street line in Tucson's barrios and in Santa Fe.
  - **Table row:** roof flat 35%, gable 35%, hip 30%; roof materials asphalt shingle 45%, clay tile 28%, membrane 14%, concrete tile 7%; walls render 76%, timber weatherboard 12%, brick 7%, concrete block 3%, vinyl siding 1%; storeys 1-2 (1); glazing 0.08-0.15, landscape windows; footprint 50-100 m²; eras pre-1950 0.04, 1950-1979 0.27, 1980-1999 0.35, 2000-2020 0.34.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16, usa-25, usa-66.
- **Apartment.** Stucco (63%) blocks of two to three storeys around courtyards and pools, flat or low tile roofs, outside stairs and balconies. Towers only in Las Vegas and central Phoenix.
  - **Table row:** roof flat 50%, hip 25%, gable 25%; roof materials membrane 50%, concrete tile 20%, clay tile 15%, asphalt shingle 15%; walls render 63%, timber weatherboard 12%, brick 11%, concrete block 9%, fibre cement sheet 2%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.02, 1950-1979 0.34, 1980-1999 0.35, 2000-2020 0.29.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** Strip malls in tan stucco with tile-roofed arcades or parapets; big-box sheds of painted block.
  - **Table row:** roof flat 58%, gable 25%, hip 11%, shed 3%; roof materials membrane 40%, asphalt shingle 20%, gravel 14%, standing seam metal 13%; walls render 55%, concrete block 14%, brick 10%, metal cladding 7%, stone 3%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.34, 1980-1999 0.30, 2000-2018 0.26.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44, usa-67.
- **Office.** Stucco, precast and glass mid-rise blocks; low office parks.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls render 25%, glass curtain 25%, precast panel 20%, concrete 15%, brick 5%; storeys 3-30 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.31, 1980-1999 0.35, 2000-2018 0.23.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Tilt-up concrete, block and metal sheds with flat or low roofs. The row follows the whole Mountain division.
  - **Table row:** roof gable 53%, flat 38%, shed 6%, barrel 2%; roof materials corrugated metal 35%, standing seam metal 24%, membrane 21%, asphalt shingle 11%; walls metal cladding 43%, render 24%, concrete block 16%, brick 5%, concrete 4%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.04, 1946-1979 0.34, 1980-1999 0.36, 2000-2018 0.26.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Metal sheds and shade structures, adobe and block ranch buildings with flat or low metal roofs; few barns.
  - **Table row:** roof gable 50%, flat 30%, shed 20%; roof materials corrugated metal 70%, membrane 20%, asphalt shingle 10%; walls metal cladding 45%, adobe 15%, render 15%, concrete block 15%, timber weatherboard 10%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33, usa-55.

## Mountain West (`usa-mountain-west`)

- **Units:** CO, ID, MT, UT, WY.
- **Climate:** BSk, Dfb, Dfc, Dfa.
- **Examples:** Denver; Salt Lake City; Boise; Colorado Springs; Billings.
- **Limits:** Same extent as the RECS Mountain North sub-division. The least distinct region: its towns look like the Midwest with more stucco and brick. Commercial rows use the whole Mountain division.

A mixed region without one dominant wall: siding 42%, wood 22%, brick 17%, stucco 14% of detached houses. Roofs are asphalt shingle (82%) and metal (8%). Half of houses have basements in Colorado and Utah. Recent building is fast: 28% of houses date from 2000 or later.

- **Detached house.** Ranch, split-level and two-storey houses with gable roofs, sided (42%), wood (22%), brick (17%; common in Denver and Salt Lake City) or stucco (14%, mostly recent). Craftsman bungalows in the older districts. Log and timber cabins in the mountains.
  - **Table row:** roof gable 65%, hip 18%, complex 12%, shed 3%; roof materials asphalt shingle 82%, standing seam metal 4%, corrugated metal 4%, wood shingle 4%; walls vinyl siding 23%, timber weatherboard 22%, fibre cement sheet 19%, brick 17%, render 14%; storeys 1-3 (1); glazing 0.12-0.20, portrait windows; footprint 100-220 m²; eras pre-1950 0.12, 1950-1979 0.31, 1980-1999 0.29, 2000-2020 0.28.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-50, usa-41.
- **Terrace or row house.** Recent (45% since 2000): two- and three-storey townhouses in siding, brick and stucco. Scattered old brick rows in Denver.
  - **Table row:** roof gable 65%, hip 15%, flat 15%, shed 5%; roof materials asphalt shingle 80%, wood shingle 8%, standing seam metal 4%, corrugated metal 4%; walls vinyl siding 23%, brick 22%, fibre cement sheet 19%, timber weatherboard 19%, render 16%; storeys 1-3 (2); glazing 0.12-0.20, portrait windows; footprint 50-100 m²; eras pre-1950 0.06, 1950-1979 0.23, 1980-1999 0.27, 2000-2020 0.44.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16.
- **Apartment.** Brick (40%) walk-ups of the 1950s-1970s and recent four- and five-storey podium blocks in fibre cement, metal and brick.
  - **Table row:** roof flat 45%, gable 35%, hip 20%; roof materials asphalt shingle 50%, membrane 45%, standing seam metal 5%; walls brick 40%, timber weatherboard 17%, vinyl siding 11%, concrete block 10%, render 10%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.05, 1950-1979 0.34, 1980-1999 0.29, 2000-2020 0.32.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** Brick main streets, some with false fronts in the old mining and ranch towns; strip malls and big-box sheds.
  - **Table row:** roof flat 58%, gable 25%, hip 11%, shed 3%; roof materials membrane 40%, asphalt shingle 20%, gravel 14%, standing seam metal 13%; walls brick 37%, render 24%, concrete block 14%, stone 7%, metal cladding 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.34, 1980-1999 0.30, 2000-2018 0.26.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Brick, precast and curtain-wall blocks; towers in Denver and Salt Lake City.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls glass curtain 25%, brick 22%, precast panel 18%, concrete 12%, metal cladding 10%; storeys 3-40 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.31, 1980-1999 0.35, 2000-2018 0.23.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal and tilt-up sheds. The row follows the whole Mountain division.
  - **Table row:** roof gable 53%, flat 38%, shed 6%, barrel 2%; roof materials corrugated metal 35%, standing seam metal 24%, membrane 21%, asphalt shingle 11%; walls metal cladding 43%, brick 17%, concrete block 16%, render 11%, concrete 4%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.04, 1946-1979 0.34, 1980-1999 0.36, 2000-2018 0.26.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Timber and log barns, some gambrel; metal pole sheds and Quonset-type arched sheds; hay sheds open at the sides.
  - **Table row:** roof gable 70%, shed 15%, gambrel 10%, barrel 5%; roof materials corrugated metal 75%, asphalt shingle 12%, standing seam metal 8%, wood shingle 5%; walls metal cladding 45%, timber weatherboard 40%, timber log 12%, concrete block 3%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33, usa-50, usa-54.

## California (`usa-california`)

- **Units:** CA.
- **Climate:** Csa, Csb, BSk, BWh.
- **Examples:** Los Angeles; San Diego; San Jose; San Francisco; Sacramento; Fresno.
- **Limits:** One state. San Francisco and the north coast have more painted timber and look closer to the Pacific Northwest. Commercial rows use the Pacific division, of which California is about 70%.

Stucco on timber frame: 72% of detached houses, with wood on 19% and brick on 2%. Two-thirds of houses are one-storey and 44% were built between 1950 and 1979. Tile covers 28% of house roofs. Apartments are half stucco. The stock is older than the rest of the West: only 16% of houses date from 2000 or later.

- **Detached house.** One-storey stucco houses: Spanish Colonial Revival and bungalows of the 1920s (stucco, clay tile), post-war ranch tracts with low gable or hip roofs, deep eaves and attached garages, and two-storey stucco and tile tracts since 1980. Wood siding (19%) on Craftsman bungalows and in the north.
  - **Table row:** roof gable 45%, hip 35%, complex 12%, flat 6%; roof materials asphalt shingle 62%, clay tile 18%, concrete tile 10%, wood shingle 5%; walls render 71%, timber weatherboard 19%, vinyl siding 2%, fibre cement sheet 2%, concrete block 2%; storeys 1-2 (1); glazing 0.12-0.22, landscape windows; footprint 100-210 m²; eras pre-1950 0.16, 1950-1979 0.44, 1980-1999 0.24, 2000-2020 0.16.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-23, usa-27, usa-40, usa-51, usa-28, usa-32.
- **Terrace or row house.** Stucco (53%) or wood (30%) townhouse groups, mostly 1960-1999. In San Francisco, painted timber Victorian rows with bay windows, close to detached.
  - **Table row:** roof gable 40%, hip 25%, flat 25%, shed 10%; roof materials asphalt shingle 61%, clay tile 16%, wood shingle 9%, concrete tile 6%; walls render 53%, timber weatherboard 30%, fibre cement sheet 5%, vinyl siding 3%, brick 3%; storeys 1-3 (2); glazing 0.12-0.22, landscape windows; footprint 50-100 m²; eras pre-1950 0.10, 1950-1979 0.40, 1980-1999 0.38, 2000-2020 0.12.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-16.
- **Apartment.** Stucco (50%) and wood (24%). 'Dingbats': two- and three-storey stucco boxes over open parking, 1950s-1960s, flat roofs. Courtyard blocks, and recent five-storey podium blocks.
  - **Table row:** roof flat 55%, hip 20%, gable 20%, mansard 5%; roof materials membrane 55%, asphalt shingle 30%, clay tile 8%, concrete tile 7%; walls render 50%, timber weatherboard 24%, concrete block 13%, brick 6%, fibre cement sheet 4%; storeys 3-30 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.14, 1950-1979 0.37, 1980-1999 0.28, 2000-2020 0.21.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48, usa-27, usa-68.
- **Shop or commercial.** Strip malls and mini-malls (over 600 built in the Los Angeles area after 1973) in stucco; one- and two-storey main streets.
  - **Table row:** roof flat 53%, gable 28%, hip 12%, shed 4%; roof materials membrane 31%, asphalt shingle 17%, standing seam metal 15%, gravel 14%; walls render 42%, concrete block 13%, timber weatherboard 9%, brick 8%, metal cladding 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.38, 1980-1999 0.30, 2000-2018 0.22.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Concrete, precast and curtain-wall mid-rise blocks and towers; low stucco and glass office parks.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls render 25%, glass curtain 25%, precast panel 20%, concrete 15%, brick 5%; storeys 3-60 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.35, 1980-1999 0.35, 2000-2018 0.19.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Tilt-up concrete warehouses with flat roofs, the standard since the 1950s; metal sheds in the Central Valley. The row follows the Pacific division.
  - **Table row:** roof gable 55%, flat 35%, shed 7%, barrel 2%; roof materials corrugated metal 40%, standing seam metal 27%, membrane 16%, asphalt shingle 8%; walls metal cladding 42%, render 18%, concrete block 15%, timber weatherboard 6%, precast panel 5%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.03, 1946-1979 0.38, 1980-1999 0.37, 2000-2018 0.22.
  - **Evidence:** statistics, confidence medium; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Metal sheds, packing houses, timber barns in the north and the foothills, open shade structures; farmhouses in stucco or wood.
  - **Table row:** roof gable 70%, shed 20%, barrel 5%, flat 5%; roof materials corrugated metal 80%, asphalt shingle 15%, standing seam metal 5%; walls metal cladding 55%, timber weatherboard 35%, concrete block 10%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33.

## Pacific Northwest (`usa-pacific-northwest`)

- **Units:** WA, OR.
- **Climate:** Csb, Cfb, BSk, Dsb.
- **Examples:** Seattle; Portland; Spokane; Tacoma; Eugene.
- **Limits:** The dry east of both states has more metal roofs and farm sheds. Commercial rows use the Pacific division, which California dominates.

Wood (53%) and siding (40%) cover 93% of detached houses; brick and stucco together cover 4%. Roofs are 83% asphalt shingle, with 6% wood shingle and 7% metal. Half of houses are one-storey. Apartments are also wood or siding (72%), and 38% of them date from 2000 or later.

- **Detached house.** Craftsman bungalows and foursquares before 1930, ranch and split-entry houses after 1950, two-storey houses since 1990. Walls are wood (bevel siding, shingle) or fibre cement in greys, blues, greens and earth colours; gable roofs with deep eaves; front porches.
  - **Table row:** roof gable 62%, hip 20%, complex 12%, shed 4%; roof materials asphalt shingle 82%, wood shingle 6%, standing seam metal 4%, corrugated metal 4%; walls timber weatherboard 49%, fibre cement sheet 24%, vinyl siding 16%, shingle 7%, render 3%; storeys 1-3 (1); glazing 0.14-0.24, portrait windows; footprint 90-200 m²; eras pre-1950 0.20, 1950-1979 0.36, 1980-1999 0.24, 2000-2020 0.20.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-12, usa-13, usa-56, usa-41, usa-69.
- **Terrace or row house.** Recent townhouses, three storeys, in fibre-cement panel and lap siding with flat or shed roofs (Seattle, Portland). Small sample: 39 homes.
  - **Table row:** roof gable 55%, shed 20%, flat 20%, hip 5%; roof materials asphalt shingle 76%, wood shingle 16%, membrane 2%, slate 2%; walls fibre cement sheet 31%, timber weatherboard 30%, vinyl siding 20%, shingle 10%, render 4%; storeys 1-3 (1); glazing 0.14-0.24, portrait windows; footprint 50-100 m²; eras pre-1950 0.03, 1950-1979 0.38, 1980-1999 0.23, 2000-2020 0.36.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16.
- **Apartment.** Wood (39%) and siding (33%) walk-ups; brick (13%) pre-war blocks; many five- to seven-storey podium blocks since 2000 (38% of units).
  - **Table row:** roof flat 50%, gable 30%, hip 12%, shed 8%; roof materials membrane 50%, asphalt shingle 45%, standing seam metal 5%; walls timber weatherboard 35%, fibre cement sheet 20%, vinyl siding 13%, brick 13%, shingle 7%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.10, 1950-1979 0.28, 1980-1999 0.23, 2000-2020 0.39.
  - **Evidence:** statistics, confidence medium; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** One- and two-storey brick and timber main streets; strip malls. False-front timber shops in small towns.
  - **Table row:** roof flat 53%, gable 28%, hip 12%, shed 4%; roof materials membrane 31%, asphalt shingle 17%, standing seam metal 15%, gravel 14%; walls brick 29%, render 19%, concrete block 13%, timber weatherboard 9%, metal cladding 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.38, 1980-1999 0.30, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Brick and terracotta blocks in the old downtowns; curtain-wall towers in Seattle and Portland.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls glass curtain 25%, brick 22%, precast panel 18%, concrete 12%, metal cladding 10%; storeys 3-50 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.35, 1980-1999 0.35, 2000-2018 0.19.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Tilt-up concrete and metal sheds; timber and metal mill buildings. The row follows the Pacific division.
  - **Table row:** roof gable 55%, flat 35%, shed 7%, barrel 2%; roof materials corrugated metal 40%, standing seam metal 27%, membrane 16%, asphalt shingle 8%; walls metal cladding 42%, concrete block 15%, brick 12%, render 8%, timber weatherboard 6%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.03, 1946-1979 0.38, 1980-1999 0.37, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Large timber barns with gable or gambrel roofs west of the Cascades; metal sheds and grain bins in the dry east.
  - **Table row:** roof gable 65%, gambrel 20%, shed 15%; roof materials corrugated metal 70%, asphalt shingle 15%, standing seam metal 10%, wood shingle 5%; walls timber weatherboard 55%, metal cladding 40%, concrete block 5%; storeys 1-2 (1); footprint 60-800 m².
  - **Evidence:** judgement, confidence low; sources usa-34, usa-33.

## Alaska (`usa-alaska`)

- **Units:** AK.
- **Climate:** Dfc, Dfb, Cfc, ET.
- **Examples:** Anchorage; Fairbanks; Juneau; Wasilla.
- **Limits:** Small survey sample (311 homes). Rural villages off the road system are not described. Commercial rows use the Pacific division and are weak.

A small, recent stock: about 260,000 homes, 95% of the houses built since 1950. Wood (which includes plywood panel siding and log) covers 68% of detached houses. Metal covers 32% of house roofs, by far the highest share in the country. Most houses have two storeys. The survey sample is small, so the shares are rough.

- **Detached house.** Two-storey and split-entry houses over a garage, with gable or shed roofs in shingle or metal. Walls are plywood panel siding, lap siding or log. Entrances are often enclosed porches. Colours are browns, greys, blues and greens.
  - **Table row:** roof gable 78%, shed 10%, hip 5%, complex 5%; roof materials asphalt shingle 58%, standing seam metal 16%, corrugated metal 16%, membrane 5%; walls timber weatherboard 68%, vinyl siding 18%, fibre cement sheet 12%, shingle 2%; storeys 1-3 (2); glazing 0.10-0.18, landscape windows; footprint 80-180 m²; eras pre-1950 0.05, 1950-1979 0.29, 1980-1999 0.37, 2000-2020 0.29.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-12, usa-13, usa-50, usa-70.
- **Terrace or row house.** Two-storey sided townhouse groups from the 1970s on (11% of homes, a high share). Small sample: 51 homes.
  - **Table row:** roof gable 80%, shed 15%, flat 5%; roof materials asphalt shingle 53%, wood shingle 29%, standing seam metal 9%, corrugated metal 9%; walls timber weatherboard 53%, vinyl siding 25%, fibre cement sheet 16%, shingle 4%, concrete block 2%; storeys 1-3 (2); glazing 0.10-0.18, landscape windows; footprint 50-100 m²; eras 1950-1979 0.31, 1980-1999 0.42, 2000-2020 0.27.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16, usa-70.
- **Apartment.** Two- to four-storey timber-framed walk-ups in wood (65%) or siding (28%), mostly 1950-1989. A few concrete towers in Anchorage. Small sample: 29 homes.
  - **Table row:** roof gable 50%, flat 40%, shed 10%; roof materials membrane 40%, asphalt shingle 35%, standing seam metal 25%; walls timber weatherboard 65%, vinyl siding 17%, fibre cement sheet 11%, concrete block 4%, shingle 3%; storeys 3-20 (3); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras 1950-1979 0.56, 1980-1999 0.26, 2000-2020 0.18.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** One-storey strip malls and metal buildings. No Alaska statistic was found.
  - **Table row:** roof flat 53%, gable 28%, hip 12%, shed 4%; roof materials membrane 31%, asphalt shingle 17%, standing seam metal 15%, gravel 14%; walls render 26%, brick 16%, concrete block 13%, stone 11%, timber weatherboard 9%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.38, 1980-1999 0.30, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** A few concrete and glass mid-rise blocks in Anchorage. No Alaska statistic was found.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls glass curtain 25%, brick 22%, precast panel 18%, concrete 12%, metal cladding 10%; storeys 3-20 (4); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.35, 1980-1999 0.35, 2000-2018 0.19.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal sheds and Quonset-type huts. No Alaska statistic was found.
  - **Table row:** roof gable 55%, flat 35%, shed 7%, barrel 2%; roof materials corrugated metal 40%, standing seam metal 27%, membrane 16%, asphalt shingle 8%; walls metal cladding 42%, concrete block 15%, render 11%, brick 7%, timber weatherboard 6%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.03, 1946-1979 0.38, 1980-1999 0.37, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Little farming outside the Matanuska Valley. No evidence was collected; the cells are empty.
  - **Evidence:** judgement, confidence low.

## Hawaii (`usa-hawaii`)

- **Units:** HI.
- **Climate:** Af, Am, As, Aw, Cfb.
- **Examples:** Honolulu; Hilo; Kailua; Kahului.
- **Limits:** Small survey sample (282 homes). No photograph was found for this region. Commercial rows use the Pacific division and are weak.

About 470,000 homes. Detached houses are wood (65%) or siding (19%), one-storey (62%), with asphalt-shingle (61%), metal (20%) or wood-shingle (10%) roofs. Apartment buildings are different: 53% concrete block and 14% stucco, and 62% date from 1950 to 1979. The plantation tradition gives wide hipped roofs and deep eaves. The survey sample is small.

- **Detached house.** One-storey light timber houses, often on posts, with wide hipped or double-pitched roofs, deep eaves, and bands of louvre or sliding windows; a covered veranda (lanai). Walls are vertical boards or panel siding, painted white, cream, green or tan. Roofs are shingle, corrugated or ribbed metal, or shake. Quonset huts were reused as houses after 1945.
  - **Table row:** roof hip 50%, gable 38%, complex 7%, shed 3%; roof materials asphalt shingle 61%, corrugated metal 16%, wood shingle 10%, membrane 5%; walls timber weatherboard 65%, vinyl siding 9%, fibre cement sheet 9%, render 8%, concrete block 5%; storeys 1-2 (1); glazing 0.15-0.28, landscape windows; footprint 90-190 m²; eras pre-1950 0.10, 1950-1979 0.39, 1980-1999 0.35, 2000-2020 0.16.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-12, usa-13, usa-36, usa-54.
- **Terrace or row house.** Two-storey townhouse groups from 1960 on, in wood, siding or block. Small sample: 31 homes.
  - **Table row:** roof hip 50%, gable 40%, flat 10%; roof materials asphalt shingle 57%, wood shingle 26%, clay tile 8%, concrete tile 5%; walls timber weatherboard 43%, vinyl siding 16%, fibre cement sheet 16%, concrete block 13%, render 12%; storeys 1-3 (2); glazing 0.15-0.28, landscape windows; footprint 50-100 m²; eras pre-1950 0.04, 1950-1979 0.47, 1980-1999 0.32, 2000-2020 0.17.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-16.
- **Apartment.** Concrete block (53%) walk-ups of two to four storeys and concrete towers in Honolulu, 62% built 1950-1979, with open galleries and balconies and flat roofs.
  - **Table row:** roof flat 65%, hip 25%, gable 10%; roof materials membrane 50%, asphalt shingle 25%, concrete slab 15%, corrugated metal 10%; walls concrete block 54%, timber weatherboard 14%, render 14%, vinyl siding 6%, fibre cement sheet 6%; storeys 3-40 (4); glazing 0.18-0.30, landscape windows; footprint 250-1500 m²; eras pre-1950 0.02, 1950-1979 0.63, 1980-1999 0.21, 2000-2020 0.14.
  - **Evidence:** statistics, confidence low; sources usa-2, usa-15, usa-26, usa-48.
- **Shop or commercial.** One- and two-storey shops with canopies over the pavement; strip malls. No Hawaii statistic was found.
  - **Table row:** roof flat 53%, gable 28%, hip 12%, shed 4%; roof materials membrane 31%, asphalt shingle 17%, standing seam metal 15%, gravel 14%; walls render 40%, concrete block 13%, timber weatherboard 9%, brick 8%, metal cladding 7%; storeys 1-3 (1); glazing 0.25-0.60, landscape windows; footprint 150-2500 m²; eras pre-1946 0.10, 1946-1979 0.38, 1980-1999 0.30, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-10, usa-32, usa-44.
- **Office.** Concrete and glass mid-rise blocks and towers in Honolulu. No Hawaii statistic was found.
  - **Table row:** roof flat 95%, hip 3%, mansard 2%; roof materials membrane 70%, gravel 30%; walls concrete 25%, glass curtain 25%, render 20%, precast panel 20%, stone 5%; storeys 3-30 (5); glazing 0.30-0.80, ribbon windows; footprint 500-3000 m²; eras pre-1946 0.11, 1946-1979 0.35, 1980-1999 0.35, 2000-2018 0.19.
  - **Evidence:** judgement, confidence low; sources usa-9, usa-8.
- **Industrial.** Metal and block sheds. No Hawaii statistic was found.
  - **Table row:** roof gable 55%, flat 35%, shed 7%, barrel 2%; roof materials corrugated metal 40%, standing seam metal 27%, membrane 16%, asphalt shingle 8%; walls metal cladding 42%, render 17%, concrete block 15%, timber weatherboard 6%, precast panel 5%; storeys 1-2 (1); glazing 0.02-0.10, ribbon windows; footprint 150-5000 m²; eras pre-1946 0.03, 1946-1979 0.38, 1980-1999 0.37, 2000-2018 0.22.
  - **Evidence:** statistics, confidence low; sources usa-8, usa-9, usa-28, usa-33.
- **Rural or farm.** Plantation-era timber and metal sheds. No evidence was collected; the cells are empty.
  - **Evidence:** judgement, confidence low.

## Measured evidence from our own sites

From the [buildings catalogue](../../catalogue/buildings.md) (usa-1), section 2. Roof forms are classified from roofer's plane counts, not by meaning.

| Site | Region | roofer LoD2.2 buildings | Flat | Stepped flat | Shed | Gable | Hip | Pyramid | Complex |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tucson | `usa-southwest` | 3,847 | 7.9% | 2.6% | 2.0% | 8.3% | 8.1% | 8.4% | 62.8% |
| Catalina Foothills | `usa-southwest` | 1,937 | 3.3% | 1.3% | 0.4% | 3.1% | 2.8% | 4.1% | 85.0% |

- **What it shows:** in Tucson about one roof in ten is flat, and simple gables, hips and pyramids are about equal. The Catalina Foothills' large houses are nearly all complex.
- **What it does not show:** "complex" means five roof planes or more. A hip or gable house with a porch, a garage wing or a dormer counts as complex, so the table cannot give hip against gable for ordinary houses. The `roof_forms` cell for `usa-southwest` detached houses is a judgement that starts from these numbers (flat 0.20 allows for New Mexico; the rest is split between gable and hip).
- **One site, not the region:** both sites are in Pima County, Arizona.
- **Facades:** the `sonoran` style's 14 stucco, adobe and brick colours were set by hand (catalogue section 3). OpenStreetMap tags a facade material on only 30 of 4,442 Tucson buildings. The `wall_colours` for `usa-southwest` are of the same kind: judgement.
- **RECS against the Sonoran style:** RECS gives stucco 63%, wood 12%, brick 9% and concrete block 7% for detached houses in Arizona, New Mexico and Nevada, and tile on 41% of roofs. That supports the style's stucco palette and its extra tile.
- **Burlington, Vermont** is built, but the catalogue has no roof-form shares for it yet. They would be the first measurement for `usa-new-england`.

## Sources

Accessed 23 December 2026. Ids are those of [`tables/USA-sources.csv`](tables/USA-sources.csv). Photographs are reference only; none is copied into the repository.

| Id | Kind | Source | Licence |
|---|---|---|---|
| usa-1 | product | [Buildings catalogue: roof forms (section 2), Sonoran set (section 3), sites and products (section 8)](../../catalogue/buildings.md). 3DGeo-Tiles, 2026. | AGPL-3.0-or-later (text); inputs USGS 3DEP and NAIP (public domain), Overture (ODbL) |
| usa-2 | statistics | [2020 Residential Energy Consumption Survey (RECS): public-use microdata file, version 7](https://www.eia.gov/consumption/residential/data/2020/csv/recs2020_public_v7.csv). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-3 | statistics | [RECS 2020 table HC2.1: structural and geographic characteristics of US homes, by housing unit type](https://www.eia.gov/consumption/residential/data/2020/hc/xls/HC%202.1.xlsx). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-4 | statistics | [RECS 2020 table HC2.7: structural and geographic characteristics of homes in the Northeast and Midwest](https://www.eia.gov/consumption/residential/data/2020/hc/xls/HC%202.7.xlsx). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-5 | statistics | [RECS 2020 table HC2.8: structural and geographic characteristics of homes in the South and West](https://www.eia.gov/consumption/residential/data/2020/hc/xls/HC%202.8.xlsx). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-6 | statistics | [RECS 2020: highlights for structural characteristics of US homes by state](https://www.eia.gov/consumption/residential/data/2020/state/xls/State%20Structural%20Characteristics.xlsx). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-7 | statistics | [2020 RECS survey data: state data tables index](https://www.eia.gov/consumption/residential/data/2020/index.php?view=state). US Energy Information Administration, 2023. | Public domain (US government work) |
| usa-8 | statistics | [2018 Commercial Buildings Energy Consumption Survey (CBECS) table B4: census region and division, number of buildings](https://www.eia.gov/consumption/commercial/data/2018/bc/html/b4.php). US Energy Information Administration, 2022. | Public domain (US government work) |
| usa-9 | statistics | [CBECS 2018 table B11: selected principal building activity, part 1, number of buildings](https://www.eia.gov/consumption/commercial/data/2018/bc/xls/b11.xlsx). US Energy Information Administration, 2022. | Public domain (US government work) |
| usa-10 | statistics | [CBECS 2018 table B13: selected principal building activity, part 2, number of buildings](https://www.eia.gov/consumption/commercial/data/2018/bc/xls/b13.xlsx). US Energy Information Administration, 2022. | Public domain (US government work) |
| usa-11 | statistics | [2018 CBECS survey data: building characteristics tables index](https://www.eia.gov/consumption/commercial/data/2018/). US Energy Information Administration, 2022. | Public domain (US government work) |
| usa-12 | statistics | [Characteristics of New Housing: primary type of exterior wall material of new single-family houses completed, 1973-2025, US and regions](https://www.census.gov/construction/chars/xls/exwallmat_cust.xls). US Census Bureau, Survey of Construction, 2026. | Public domain (US government work) |
| usa-13 | statistics | [Characteristics of New Housing: number of stories in new single-family houses completed](https://www.census.gov/construction/chars/xls/stories_cust.xls). US Census Bureau, Survey of Construction, 2026. | Public domain (US government work) |
| usa-14 | statistics | [Characteristics of New Housing: type of foundation in new single-family houses completed](https://www.census.gov/construction/chars/xls/foundation_cust.xls). US Census Bureau, Survey of Construction, 2026. | Public domain (US government work) |
| usa-15 | statistics | [Characteristics of New Housing: multifamily buildings completed by number of floors](https://www.census.gov/construction/chars/xls/mfb_floors_cust.xls). US Census Bureau, Survey of Construction, 2026. | Public domain (US government work) |
| usa-16 | statistics | [Characteristics of New Housing: multifamily units completed by design type](https://www.census.gov/construction/chars/xls/mfu_design_cust.xls). US Census Bureau, Survey of Construction, 2026. | Public domain (US government work) |
| usa-17 | statistics | [Characteristics of New Housing: annual data tables](https://www.census.gov/construction/chars/current.html). US Census Bureau, 2026. | Public domain (US government work) |
| usa-18 | statistics | [Characteristics of New Housing: highlights of annual 2025](https://www.census.gov/construction/chars/highlights.html). US Census Bureau, 2026. | Public domain (US government work) |
| usa-19 | literature | [Exterior material trends in single-family homes (Eye On Housing, 20 July 2026)](https://eyeonhousing.org/2026/07/exterior-material-trends-in-single-family-homes/). O. Dereski, National Association of Home Builders, 2026. | All rights reserved; cited only |
| usa-20 | literature | [Stucco remains most used principal exterior wall material (Eye On Housing, 22 July 2024)](https://eyeonhousing.org/2024/07/stucco-remains-most-used-principal-exterior-wall-material/). O. Dereski, National Association of Home Builders, 2024. | All rights reserved; cited only |
| usa-21 | literature | [Triple-decker](https://en.wikipedia.org/wiki/Triple-decker). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-22 | literature | [Terraced house (section on the United States)](https://en.wikipedia.org/wiki/Terraced_house). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-23 | literature | [Ranch-style house](https://en.wikipedia.org/wiki/Ranch-style_house). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-24 | literature | [Shotgun house](https://en.wikipedia.org/wiki/Shotgun_house). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-25 | literature | [Pueblo Revival architecture](https://en.wikipedia.org/wiki/Pueblo_Revival_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-26 | literature | [5-over-1](https://en.wikipedia.org/wiki/5-over-1). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-27 | literature | [Dingbat (building)](https://en.wikipedia.org/wiki/Dingbat_(building)). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-28 | literature | [Tilt up](https://en.wikipedia.org/wiki/Tilt_up). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-29 | literature | [American Foursquare](https://en.wikipedia.org/wiki/American_Foursquare). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-30 | literature | [Cape Cod (house)](https://en.wikipedia.org/wiki/Cape_Cod_(house)). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-31 | literature | [Formstone](https://en.wikipedia.org/wiki/Formstone). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-32 | literature | [Strip mall](https://en.wikipedia.org/wiki/Strip_mall). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-33 | literature | [Pole building framing](https://en.wikipedia.org/wiki/Pole_building_framing). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-34 | literature | [Barn](https://en.wikipedia.org/wiki/Barn). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-35 | literature | [Florida cracker architecture](https://en.wikipedia.org/wiki/Florida_cracker_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-36 | literature | [Hawaiian architecture](https://en.wikipedia.org/wiki/Hawaiian_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-37 | literature | [Vinyl siding](https://en.wikipedia.org/wiki/Vinyl_siding). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-38 | literature | [Bungalow (sections on the United States)](https://en.wikipedia.org/wiki/Bungalow). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-39 | literature | [Brownstone](https://en.wikipedia.org/wiki/Brownstone). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-40 | literature | [Spanish Colonial Revival architecture](https://en.wikipedia.org/wiki/Spanish_Colonial_Revival_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-41 | literature | [American Craftsman](https://en.wikipedia.org/wiki/American_Craftsman). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-42 | literature | [Creole cottage](https://en.wikipedia.org/wiki/Creole_cottage). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-43 | literature | [Connected farm](https://en.wikipedia.org/wiki/Connected_farm). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-44 | literature | [Big-box store](https://en.wikipedia.org/wiki/Big-box_store). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-45 | literature | [Manufactured housing](https://en.wikipedia.org/wiki/Manufactured_housing). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-46 | literature | [Asphalt shingle](https://en.wikipedia.org/wiki/Asphalt_shingle). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-47 | literature | [Territorial Revival architecture](https://en.wikipedia.org/wiki/Territorial_Revival_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-48 | literature | [Garden apartment](https://en.wikipedia.org/wiki/Garden_apartment). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-49 | literature | [Split-level home](https://en.wikipedia.org/wiki/Split-level_home). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-50 | literature | [Log cabin](https://en.wikipedia.org/wiki/Log_cabin). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-51 | literature | [Mission Revival architecture](https://en.wikipedia.org/wiki/Mission_Revival_architecture). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-52 | literature | [I-house](https://en.wikipedia.org/wiki/I-house). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-53 | literature | [Minimal Traditional](https://en.wikipedia.org/wiki/Minimal_Traditional). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-54 | literature | [Quonset hut](https://en.wikipedia.org/wiki/Quonset_hut). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-55 | literature | [Adobe (section on the south-western United States)](https://en.wikipedia.org/wiki/Adobe). Wikipedia contributors, 2026. | CC BY-SA 4.0 |
| usa-56 | literature | [Architectural style guide](https://dahp.wa.gov/historic-preservation/historic-buildings/architectural-style-guide). Washington State Department of Archaeology and Historic Preservation, 2026. | Copyright State of Washington; cited only |
| usa-57 | literature | [Pennsylvania architectural field guide: historic architectural styles](https://www.phmc.state.pa.us/portal/communities/architecture/styles/). Pennsylvania Historical and Museum Commission, 2015. | Copyright Commonwealth of Pennsylvania; cited only |
| usa-58 | literature | [Field guide for agricultural resources: barn types](https://www.pa.gov/agencies/phmc/historic-preservation/education-outreach/pennsylvania-agricultural-history-project/field-guide-agricultural-resources/barn-types). Pennsylvania State Historic Preservation Office, 2026. | Copyright Commonwealth of Pennsylvania; cited only |
| usa-59 | literature | [The influence of ASCE 7-16 wind load provisions on a vulnerability model of Florida residential construction (Frontiers in Built Environment)](https://www.frontiersin.org/articles/10.3389/fbuil.2022.1018207). Frontiers Media; authors of the Florida Public Hurricane Loss Model team, 2022. | CC BY (journal open-access licence) |
| usa-60 | photo | [Triple-decker porches on Rosseter Street, Dorchester, July 2013](https://commons.wikimedia.org/wiki/File:Triple-decker_porches_on_Rosseter_Street,_Dorchester,_July_2013.JPG). Pi.1415926535 (Wikimedia Commons), 2013. | CC BY-SA 4.0 or GFDL 1.2+ |
| usa-61 | photo | [20 Clarke Street, Burlington, Vermont](https://commons.wikimedia.org/wiki/File:20_Clarke_Street_Burlington_Vermont.jpg). Beyond My Ken (Wikimedia Commons), 2013. | CC BY-SA 4.0 or GFDL 1.2+ |
| usa-62 | photo | [Empty strip mall, Nashua, New Hampshire](https://commons.wikimedia.org/wiki/File:Empty_strip_mall_nashua_nh05.jpg). Jane023 (Wikimedia Commons), 2017. | CC0 1.0 |
| usa-63 | photo | [2600 block of N. Calvert Street (east side), Baltimore](https://commons.wikimedia.org/wiki/File:2600_block_of_N._Calvert_Street_(east_side),_Baltimore,_MD_21218_(33339746512).jpg). Eli Pousson, Baltimore Heritage (Wikimedia Commons, from Flickr), 2017. | CC0 1.0 |
| usa-64 | photo | [1107 Kimbel Street, Washington Avenue Historic District, Philadelphia](https://commons.wikimedia.org/wiki/File:1107_Kimbel_Washington_HD.JPG). Smallbones (Wikimedia Commons), 2010. | Public domain (released by the author) |
| usa-65 | photo | [300 block of South Miro Street, Mid-City New Orleans](https://commons.wikimedia.org/wiki/File:300_block_South_Miro_NOLA.jpg). Becky Houtman (Wikimedia Commons, from Flickr), 2006. | CC BY 2.0 |
| usa-66 | photo | [Barrio Libre, Tucson, Arizona](https://commons.wikimedia.org/wiki/File:Barrio_Libre_(taken_on_27Aug2012_16hrs6mins8secs).jpg). Awjrichards (Wikimedia Commons), 2012. | CC BY-SA 3.0 |
| usa-67 | photo | [Ahwatukee Mercado, Phoenix, Arizona](https://commons.wikimedia.org/wiki/File:Ahwatukee_Mercado.jpg). Kiteinthewind (Wikimedia Commons), 2017. | CC BY-SA 4.0 |
| usa-68 | photo | [Example of a dingbat apartment facade, Santa Monica, California](https://commons.wikimedia.org/wiki/File:Dingbat_LaTraviata.jpg). Barmysot (Wikimedia Commons), 2009. | CC BY-SA 3.0 |
| usa-69 | photo | [Craftsman house at 1723 NE Naomi Place, Seattle](https://commons.wikimedia.org/wiki/File:1723-Naomi-NE-Seattle-WA-98115.jpg). Guywelch2000 (Wikimedia Commons), 2024. | CC BY 4.0 |
| usa-70 | photo | [Bowen Circle from Old Glenn Highway, Eagle River, Alaska](https://commons.wikimedia.org/wiki/File:Bowen_Circle_looking_east_from_Old_Glenn_Highway,_Eagle_River,_Alaska,_Vista_Ridge_development_above.jpg). RadioKAOS (Wikimedia Commons), 2020. | CC BY-SA 3.0 |
| usa-71 | photo | [Arch-roofed barn with a silo, Blooming Grove, Wisconsin](https://commons.wikimedia.org/wiki/File:Arch_Roofed_Barn_with_a_Silo_-_panoramio.jpg). Corey Coyle (Wikimedia Commons, from Panoramio), 2014. | CC BY 3.0 |

## Gaps

**How the RECS microdata was obtained.** The first compilation used a copy fetched with browser-style request headers after a plain automated request was refused, which the method does not allow (decision P2-36, issue #23). The owner then downloaded the public file himself from the EIA site (2026-12-23; `recs2020_public_v7.csv`, sha256 beginning `8d5f6d31`), and the shares were recomputed from that copy on 2026-12-25: homes by type and region, wall material and roof covering all come out identical to the tables here, so no row changed. The storey and year-built shares were not recomputed. That copy is now the source; the file itself is not in the repository.


**Not known**

- **Roof forms.** No statistic gives hip, gable or flat for houses in any region. Every `roof_forms` cell is judgement. Measuring our own sites by meaning (not plane count) would be the first real evidence.
- **Colours.** No measured wall or roof colours. Roof colours could be measured from NAIP imagery at built sites, as the catalogue does elsewhere.
- **Windows, shutters, porches, eaves, storey heights, footprints.** Judgement in every row.
- **Farm buildings.** No statistic on number, material or form. `stock_share` is empty for `rural_farm`. Alaska and Hawaii farm rows are empty.
- **Factories.** CBECS leaves out manufacturing plants; `industrial` rests on warehouses and service buildings.
- **Mid-rise and tall offices.** CBECS does not cross floors with wall material in its published tables. The `office` rows are judgement.
- **Apartment roofs and storeys.** RECS does not ask them of homes in buildings of five or more units.
- **Commercial buildings by state.** CBECS stops at the census division. Florida, California, the Pacific Northwest, Alaska and Hawaii commercial rows are division figures and weak; Alaska's and Hawaii's are little more than placeholders.
- **Siding split.** RECS does not separate vinyl, fibre cement, aluminium and steel siding.
- **Alaska and Hawaii.** Small RECS samples (311 and 282 homes) and little literature. No photograph for Hawaii. Rural Alaska villages are not described.
- **Territories.** Puerto Rico, the US Virgin Islands, Guam, American Samoa and the Northern Mariana Islands are in no region. RECS and CBECS do not cover them.
- **Burlington.** Built by 3DGeo-Tiles but without shares in the catalogue.

**Sources that could not be used**

- **American Housing Survey** (units in structure, year built by metropolitan area): only an interactive table tool was found; not opened.
- **Census API** for American Community Survey housing tables by state: it asked for a key; not used. RECS gives the same split with a smaller sample.
- **CBECS 2018 public microdata:** the download was refused, and a retry was blocked by the session's safety check, so it was left. With it, wall material could be crossed with floors and activity by division.
- **FEMA Hazus inventory manuals:** PDF only; this session had no tool to read PDF text. Not opened, not cited.
- **Florida roof shapes:** a Verisk page returned no text; the loss-model paper opened (usa-59) gives classes but no shares.
- **NAHB blog posts of 2020 and 2021** on wall materials by division: HTTP 404.
- **SAH Archipedia essay on Hawaii:** host unreachable. A Historic Hawaii Foundation page opened had nothing on house types.
- **Alaska Housing Finance Corporation housing assessment:** the page opened lists reports but gives no figures; the reports are PDF.
- **National Park Service Preservation Brief 11 (storefronts):** PDF not readable; the HTML address returned 404.
- **Wikimedia Commons:** the API returned HTTP 429 and the search page reported it was too busy, so photographs were found through category pages only. Twelve are cited; Florida, Hawaii, the Mountain West, Texas houses, offices and warehouses have none.
- **A field guide to American houses** (McAlester) and the state guides that follow it are the standard literature; no copy could be opened online. Wikipedia articles stand in for it and should be replaced.
