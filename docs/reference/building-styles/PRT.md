# Portugal (PRT): ordinary building styles

Portugal is a country of low houses. The 2011 census counted 3,544,389 buildings: 55% detached, 15% semi-detached, 21% in rows and only 8% built for three or more dwellings; 85% have one or two floors. Walls are rendered on 84% of buildings, stone-faced on 12% (20% in the north) and faced in ceramic tile on 4% (21% of buildings with five or more floors). Roofs are pitched and tiled on 93%; terraces are 3% nationally and 14% in the Algarve. Half the stock is in reinforced concrete and half dates from after 1980. The census records these things for every building, which makes the material and storey shares here statistics; colours, the split between gable and hip roofs, windows and everything about shops, offices, sheds and farms are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/PRT-regions.csv`](tables/PRT-regions.csv), [`tables/PRT-classes.csv`](tables/PRT-classes.csv), [`tables/PRT-sources.csv`](tables/PRT-sources.csv). Source ids such as `prt-2` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `prt-country`: Portugal | whole country | One- and two-storey rendered houses, white or pale, under red tile; granite in the north; long single-storey whitewashed rows in the south; rendered or tile-faced blocks round Lisbon and Porto. | none | medium |

This survey is at country level by its brief. The census shows how the NUTS II regions differ (prt-2):

| Region | Buildings | One floor | Stone-faced | Tile-faced | Terrace or mixed roof | In a row | Three or more dwellings | Concrete structure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Norte | 1,209,911 | 28.7% | 20.3% | 6.2% | 3.9% | 14.3% | 6.6% | 49.4% |
| Centro | 1,111,952 | 39.7% | 10.5% | 3.0% | 1.7% | 19.3% | 4.3% | 42.5% |
| Lisboa | 448,957 | 35.4% | 2.6% | 2.8% | 6.0% | 16.9% | 26.2% | 65.3% |
| Alentejo | 383,866 | 71.3% | 3.1% | 1.8% | 2.9% | 45.0% | 3.5% | 31.9% |
| Algarve | 198,924 | 51.4% | 3.3% | 2.4% | 27.8% | 31.7% | 9.8% | 57.4% |
| Azores | 98,818 | 42.9% | 12.7% | 0.6% | 2.5% | 27.0% | 1.8% | 52.6% |
| Madeira | 91,961 | 33.0% | 6.4% | 0.2% | 18.5% | – | – | 75.8% |
| **Portugal** | **3,544,389** | **39.4%** | **11.6%** | **3.8%** | **5.1%** | **20.6%** | **8.0%** | **48.6%** |

- **The parts that differ most:** the north (two-storey houses, stone), the Alentejo (single-storey rows, the oldest stock, earth and loose-stone walls on 10.6% of buildings), the Algarve (roof terraces), Lisbon (flats, tall blocks: 4.3% of its buildings have seven floors or more) and the islands. Each would be a region in a fuller survey. The Madeira row and three-or-more figures were not read.
- **Climate:** `Csb` in the north and on the west coast, `Csa` in the south and interior. These are the compiler's; no source opened gives Köppen classes.

## National statistics

All from the 2011 census (prt-2) unless marked. The census form asks, for each building, its type, floors, period, main exterior cladding, structure and roof (prt-3).

| Building type | Buildings | Share | Survey class |
|---|---:|---:|---|
| One or two dwellings, detached | 1,946,604 | 54.9% | `detached_house` |
| One or two dwellings, semi-detached | 542,393 | 15.3% | `detached_house` |
| One or two dwellings, in a row | 730,794 | 20.6% | `terrace_row` |
| Three or more dwellings | 283,879 | 8.0% | `apartment` |
| Other | 40,719 | 1.1% | – |

| Floors | 1 | 2 | 3 | 4 | 5 | 6 | 7 or more |
|---|---:|---:|---:|---:|---:|---:|---:|
| All buildings | 39.4% | 45.5% | 9.5% | 2.7% | 1.3% | 0.6% | 1.0% |
| One dwelling | 44.1% | 47.2% | 8.0% | 0.6% | 0.1% | – | – |
| Three or more dwellings | 2.7% | 12.4% | 22.8% | 26.4% | 15.5% | 7.9% | 12.2% |

| By floors | Render or marmorite | Stone | Ceramic tile | Tiled pitched roof | Terrace | Mixed roof |
|---|---:|---:|---:|---:|---:|---:|
| 1–2 floors | 84.1% | 12.6% | 2.6% | 94.8% | 1.8% | 1.7% |
| 3–4 floors | 85.7% | 6.3% | 7.5% | 88.4% | 6.4% | 3.4% |
| 5 or more floors | 74.3% | 3.3% | 21.4% | 64.3% | 23.6% | 8.2% |

| Period | to 1918 | 1919–45 | 1946–60 | 1961–70 | 1971–80 | 1981–90 | 1991–2000 | 2001–11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All buildings | 5.8% | 8.6% | 10.9% | 11.5% | 16.6% | 16.3% | 15.8% | 14.4% |
| Stone-faced share | 36.1% | 25.7% | 16.7% | 10.9% | 6.4% | 5.1% | 6.5% | 9.0% |
| Terrace-roof share | 0.3% | 1.5% | 1.9% | 2.0% | 2.2% | 2.6% | 3.8% | 7.0% |

- **Structure:** reinforced concrete 48.6%, masonry walls with a concrete slab 31.7%, masonry without a slab 13.6%, adobe or loose stone 5.3%, other 0.8%.
- **Tall buildings are recent:** of buildings with five or more floors, 4.4% date from before 1946, 14.6% from 1946–1970, 33.7% from 1971–1990 and 47.3% from 1991–2011.
- **2021** (prt-4, prt-5, prt-6): 3,573,416 residential buildings, 86.7% with one dwelling; 49.8% built after 1980; only 110,784 (3.1%) built in 2011–2021. The 2021 tables by material were not reached.

## `prt-country`: Portugal

- **`detached_house`**
  - One or two floors in equal numbers; rendered and painted; a tiled pitched roof (statistics above). Three-floor houses are 8%.
  - Houses of the 1930s to 1950s and the many later ones that copy them: red tile with projecting eaves, pale walls, stone surrounds and plinths, green wooden shutters, iron balconies, a covered porch (prt-19).
  - Stone-faced houses are a northern and an old type: 36% of buildings from before 1919, 5% of those of the 1980s, rising again to 9% after 2000 (prt-2), when stone returns as a facing.
  - Tile-faced houses are few: 2.6% of low buildings. The census records the main cladding, so a house with a tiled front and rendered sides may be counted as rendered.
  - Flat roofs: under 4% nationally, 28% in the Algarve, where the roof terrace replaces the roof (prt-20), and rising in new building (9.1% of buildings of 2006–2011).
  - Emigrants' houses are part of village building north of the Tagus (prt-14); no count and no description was reached.
  - Colours are judgement. Commons photographs filed by colour are led by yellow (69), red (38), pink (30), blue (27), white (25) and green (24) (prt-24): what photographers pick, not shares of the stock.
- **`terrace_row`**
  - A fifth of all buildings, and 45% of those in the Alentejo, where 71% of buildings have one floor: the single-storey whitewashed row with yellow or blue bands round the openings (prt-2, prt-13).
  - Town houses of two and three floors in the north and centre; fronts wholly covered in patterned stamped tile from the nineteenth century, made in Lisbon, Porto and Gaia (prt-15).
- **`apartment`**
  - 8% of buildings, a quarter of those in the Lisbon region. Mostly three to five floors; one in eight has seven or more.
  - Rendered on three in four; ceramic tile on one in five of the taller ones; pitched tiled roofs on two in three even at five floors and above.
  - Old Lisbon blocks: four or five storeys of 3.5–4 m, plain regular fronts, balconies at the first floor, shops below, tiled roofs, party walls rising above the roof (prt-10, prt-16). They are few in the national count: 4% of tall buildings predate 1946.
  - Concrete-frame blocks of Lisbon: upper storeys of 2.93 m on average and a taller ground storey of 3.69 m; blocks of about 1958–1983 often have no infill walls on the ground storey (prt-11).
- **`shop_commercial`**, **`office`**
  - No evidence beyond shops under flats (prt-16). The office row is empty.
- **`industrial`**
  - Units are precast concrete, steel or mixed. Precast concrete is very common on industrial estates; the usual form is one storey, columns fixed at the base, variable-depth beams spanning up to 45 m (prt-12). Cladding and colour were not found.
- **`rural_farm`**
  - **North:** two-storey granite houses, animals and wine below, living rooms above, beside raised stone maize stores; in Trás-os-Montes an outside stair to a covered gallery and roofs of channel tile, schist or thatch (prt-13, prt-22).
  - **Centre:** schist houses in the hills, 27 villages now promoted as such (prt-21); painted timber fishermen's stores on the coast, now mostly rebuilt in masonry (prt-13).
  - **South:** single-storey whitewashed houses with coloured bands in the Alentejo; whitewashed houses with terraces, coloured parapets and decorated chimneys in the Algarve (prt-13, prt-20); earth walls under whitewash (prt-17).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/PRT-sources.csv`](tables/PRT-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| prt-1, prt-2 | S | INE, Censos 2011 final results and building tables | Every census figure above |
| prt-3 | S | INE, 2011 building questionnaire (UN copy) | Categories |
| prt-4, prt-5, prt-6 | S | Observador, Diário de Notícias, Barlavento on INE's 2021 results | 2021 totals and periods |
| prt-7 | L | INE and LNEC seminar programme, 2024 | The 2011–2021 study exists |
| prt-8, prt-9 | S | Eurostat, Housing in Europe 2024 and 2025 | EU context only |
| prt-10 | L | World Housing Encyclopedia report 92 | Old Lisbon blocks |
| prt-11 | L | Xavier and others 2022 | Lisbon concrete blocks |
| prt-12 | L | Batalha and others 2019 | Industrial units |
| prt-13 | L | E-Konomista, typical Portuguese houses | Regional house types |
| prt-14 | L | Observatório da Emigração, interview with Ana Saraiva | Emigrants' houses |
| prt-15 to prt-22 | L | Wikipedia: Azulejo, Pombaline style, Architecture of Portugal, Housing in Portugal, Estilo Português Suave, Açoteia, Aldeias do Xisto, Espigueiro | Tile fronts, types, details |
| prt-23 to prt-26 | Ph | Commons categories: houses, houses by colour, traditional houses, apartment buildings | Listings and counts only |

- **Photographs:** none was viewed; only category listings, file names and counts were read. No image or file is copied anywhere. **Census tables** were read from INE's CSV archive in memory and summed by the compiler; percentages above are the compiler's arithmetic on INE's counts.

## Gaps

- **The census is of 2011.** The 2021 results by cladding, structure and roof, and the INE/LNEC study of 2011–2021 (prt-7), were not reached; press reports give 2021 totals only.
- **Not recorded:** gable against hip, clay against concrete tile, any colour. Only the main cladding is recorded, so tiled fronts on rendered houses are probably undercounted. Floors and materials by building type (detached, row) are not in the tables read; rows are described from where they are.
- **Shops, offices and industrial buildings:** no counts; one conference paper on industrial units.
- **Emigrants' houses:** the interview file could be read for its first pages only; the theses that describe them sit behind a bot check.
- **Refused or failed:** the open-access repositories of Castelo Branco and Universidade Nova (bot check), Portugal Resident (403), Idealista (403), Springer (503, the 2024 exposure model), a Coimbra journal (connection reset), the Algarve commission's book on the popular house (a file with no readable text), Eurostat Statistics Explained (closed until 4 January), three Wikipedia titles that do not exist.
- **Hex colours** are the compiler's and were checked against no photograph.
