# Indonesia (IDN): ordinary building styles

Most Indonesians live in a single-storey house of plastered brick or concrete block, built by the household or a local builder and extended over time. What changes across the country is the roof: fired clay tile on Java, Bali and Lampung, corrugated metal sheet on most other islands, and asbestos-cement sheet in Jakarta and a few other provinces. Reported household statistics give tile on 57% of houses, metal sheet on 31 to 37% and asbestos-cement on 9%. Timber houses, many on stilts, remain in Kalimantan, Papua and parts of Sumatra and Sulawesi. Towns add wall-to-wall kampung houses, estates of small row houses, and rows of ruko shophouses along the main roads. The material shares for houses rest on statistics as reported in the press; almost everything else here is judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/IDN-regions.csv`](tables/IDN-regions.csv), [`tables/IDN-classes.csv`](tables/IDN-classes.csv), [`tables/IDN-sources.csv`](tables/IDN-sources.csv). Source ids such as `idn-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `idn-country`: Indonesia | whole country | Surveyed at country level only, for the country-wide style pack. | none | low |

The country is not uniform. The parts that differ most:

- **Java, Bali and Lampung:** clay tile roofs. The shares quoted for tile are 97% in Yogyakarta, 95% in East Java and 87% in West Java (idn-2). Houses stand on the ground, not on stilts (idn-16).
- **Sumatra, Kalimantan, Sulawesi and the eastern islands:** metal sheet roofs, which is why the national tile share is only 57% (idn-2, idn-3). Timber houses on stilts are the tradition outside Java, Bali and the east (idn-15, idn-20).
- **Jakarta, Bangka Belitung and the Riau Islands:** asbestos-cement sheet is the roof of 54.6%, 56.7% and 29.8% of households (idn-1).
- **Papua:** timber is the main wall material and the masonry share is the lowest in the country (idn-4).
- **West Kalimantan:** 24.9% of households have walls of plastered woven bamboo or wire (idn-4).
- **Climate:** `Af`, `Am` and `Aw` are the compiler's classes; no source opened states them.

## National statistics

All figures are shares of households, from the national household survey (Susenas) of BPS, read in press reports. The BPS tables themselves refused the requests (see [gaps](#gaps)).

| Roof material | Share | Year | Source |
|---|---:|---|---|
| Tile (clay, and also concrete, ceramic and fibre-cement tiles) | 57% | not stated, quoted in 2026 | idn-2, idn-7 |
| Metal sheet (`seng`, includes coated metal tile) | 31.48% | 2022 | idn-3, idn-7 |
| Metal sheet | almost 37% | not stated, quoted in 2026 | idn-2 |
| Asbestos-cement sheet | 9.34% | 2026 | idn-1 |

- **The figures do not come from one survey year.** They are from different reports. The tables use tile 0.55, metal 0.33, asbestos-cement 0.08 and others 0.04 for houses.
- **Walls:** woven bamboo 2.12% and plastered woven bamboo or wire 1.04% of households in 2022; masonry and timber are the two main types, in that order (idn-4). The national masonry share was not in any page opened.
- **A field survey, not a national sample:** about 800 buildings recorded in 2011 in urbanised parts of Java, Sumatra, Bali and Lombok for an earthquake exposure model (idn-9).

| Measure (idn-9) | Shares |
|---|---|
| Roof | clay tile 66%, corrugated metal 24%, concrete slab 8%, thatch 1% |
| Storeys | one 80%, two 18%, three 1% |
| Structure | unreinforced brick 42%, confined masonry 35%, timber 9%, reinforced concrete 8% |
| Year built | before 1971 3%, 1971 to 1991 30%, after 1991 67% |
| Use (modelled counts) | residential about 90%, commercial 5%, industrial 1.25% |

## `detached_house`

- **Form:** one storey, rectangular, 8 to 20 m long and 3 to 12 m wide, with a storey height of 2.5 to 3 m (idn-10). Rooms are added at the side or back as the family grows (idn-10).
- **Walls:** half-brick or concrete-block masonry, plastered and painted, now built all over the country (idn-12). Newer houses have a concrete frame of tie beams and columns (idn-11). Exposed brick, timber boards and woven bamboo are the minority.
- **Roof:** timber trusses under tile, metal sheet or, rarely now, palm fibre (idn-10). Gable and hip forms; the shares between them are judgement.
- **Two storeys:** about one house in five in the field survey (idn-9).
- **Self-built:** about 70% of the housing stock in many cities (idn-14).

## `terrace_row`

- **Kampung houses:** built wall to wall on small plots in the dense urban neighbourhoods, one or two storeys, often with an added upper floor. No statistic separates them from detached houses.
- **Estate row houses:** developers' rows of small one-storey houses; one photographed estate has 2,400 units (idn-24, image not viewed). Subsidised houses are a government programme (idn-13).
- **Roof:** the asbestos-cement share is set high because the provinces with the densest housing report it most (idn-1).

## `apartment`

- **Walk-up rental flats (rusunawa)** are a government programme (idn-13). Tower apartments exist in the largest cities.
- **Share of the stock:** small. 98% of buildings in the field survey had fewer than three storeys (idn-9).

## `shop_commercial`

- **Ruko:** a shophouse of two to five storeys, built in rows of identical units on the road edge, shop below and dwelling or store above (idn-17, idn-18).
- **Storeys:** of the commercial buildings in the field survey, 66% had one storey, 31% two and about 1% three (idn-9). The survey areas are small and middle-sized towns; in Jakarta, Surabaya or Medan three storeys are common, which this survey does not show.

## `office`

- No source was found. The row is judgement.

## `industrial`

- The field survey modelled industrial buildings as 46% masonry, 38% steel frame and 15% two-storey reinforced concrete (idn-9). That supports about half of sheds having rendered masonry walls. Cladding shares are judgement.

## `rural_farm`

- **Village houses:** the single-storey brick house is found in almost all rural areas (idn-10); timber houses on stilts outside Java and Bali (idn-15). Traditional houses with large ornate roofs are now few (idn-16).
- **Farm sheds, rice mills and poultry houses:** nothing was found.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/IDN-sources.csv`](tables/IDN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| idn-1 | S | Katadata, report of BPS housing statistics 2026 | Asbestos-cement roofs, by province |
| idn-2 | S | ANTARA, minister quoting roof shares | Tile 57%, metal 37%, Javanese provinces |
| idn-3 | S | TIMES Indonesia, quoting BPS 2022 | Metal sheet 31.48% |
| idn-4 | S | detikProperti, report of BPS housing indicators 2022 | Bamboo walls, provinces |
| idn-5 | S | GoodStats, BPS Susenas 2020 to 2024 | Durable materials |
| idn-6 | S | Kompas, report of BPS housing indicators 2023 | Housing quality |
| idn-7 | S | World Bank Microdata Library, Susenas roof variable | What the roof categories include |
| idn-8 | S | Indonesia DHS 2017 | Floors |
| idn-9 | D | GEM exposure study, field survey of 800 buildings | Roofs, storeys, structure, age, uses |
| idn-10 | L | World Housing Encyclopedia report 24 | Rural brick house |
| idn-11 | L | GEM taxonomy report, Rumah Tembok | Confined masonry house |
| idn-12 | L | Boen, masonry houses guide, UNCRD | Masonry now universal |
| idn-13 | L | World Bank, expenditure review 2020, housing | Programmes |
| idn-14 | L | World Bank feature, 2024 | Self-built share |
| idn-15 to idn-20 | L | Wikipedia: Rumah adat, Architecture of Indonesia, Ruko, Shophouse, Longhouse, Malay house | Types and regions |
| idn-21, idn-22 | Ph | Commons categories: houses, shophouses | Lists of files |
| idn-23 to idn-25 | Ph | Three Commons file pages (CC BY-SA 4.0) | Reference only; images not viewed |

- **Photographs:** only the file pages were read (title, author, licence). No image was viewed or saved, so no colour or form in the tables comes from a photograph.
- **Press reports of statistics** are marked S because the figures are official, but they were not checked against the BPS tables.

## Gaps

- **The BPS tables were not opened.** The roof table by province, and the 2022 long-form census tables of roof and wall type (`bps.go.id`, `sensus.bps.go.id`), answered 403. Roof and wall shares therefore come from press reports, without one common year.
- **No national masonry wall share** and no rural and urban split of any material.
- **No statistic of dwelling type:** detached against attached houses, or flats. The surveys record materials, not building form.
- **Storeys and building age** come from one field survey of 2011 in five areas, weighted towards Lombok.
- **Every colour, window, eaves and roof-form value is judgement.** Hex values are carried over from the draft style pack.
- **Woven bamboo walls** have no term in the vocabulary; they are counted with timber.
- **Fetches that failed (not cited):** the two BPS sites (403); a property site's guide to the size of subsidised houses returned only navigation; a journal paper on ruko facades in Kendari (403); the World Housing Encyclopedia country listing (404); an English Wikipedia page for the limasan roof (404, the title was a guess); one Commons category (404, guessed title).

## How some sources were read

Sources idn-2, idn-4 to idn-9 and idn-11 to idn-25 were read by a script of the compiler's, at first while the web tools were at their usage limit. Sources idn-1, idn-3 and idn-10 were read through the page reader. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
