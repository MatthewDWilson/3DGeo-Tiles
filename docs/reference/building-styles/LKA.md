# Sri Lanka (LKA): ordinary building styles

Sri Lanka is a country of single-storey houses. The 2024 census counted 6.03 million occupied housing units: 95.7% are single houses and 82% are single houses of one storey. Walls are masonry almost everywhere, brick and cement block in equal parts, normally plastered and painted. More than half the roofs are corrugated asbestos-cement sheet and a third are clay tile; concrete slabs matter only in Colombo. Attached housing is small and of two different kinds: plantation line rooms in the hill country and row houses and flats in Colombo. Towers are a Colombo matter. The material and storey shares below rest on the census; roof forms, colours, windows and all non-residential classes are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/LKA-regions.csv`](tables/LKA-regions.csv), [`tables/LKA-classes.csv`](tables/LKA-classes.csv), [`tables/LKA-sources.csv`](tables/LKA-sources.csv). Source ids such as `lka-2` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `lka-country`: Sri Lanka | whole country | One-storey plastered masonry houses under asbestos-cement sheet or clay tile. | none | medium |

This is a country-level survey with one region. The parts that differ most, and that a later split would separate (all figures lka-2):

- **Colombo district** (10.8% of housing units): only 54% of units are one-storey houses, 28% are two-storey houses, 4% are attached at ground level and 9% are on upper floors. Roofs are 73% asbestos sheet, 20% concrete and 6% tile; walls are 71% cement block.
- **Estate hill country**, most clearly Nuwara Eliya district: 27% of units are attached at ground level, which is line rooms; 27% of roofs are metal or zinc-aluminium sheet; 15% of walls are stone. Badulla has 14% metal roofs and 14% pressed-soil-brick walls.
- **North and east:** tile roofs lead (Mannar 87%, Batticaloa 79%, Mullaitivu 72%, Jaffna 54%); Jaffna's walls are 95% cement block and Batticaloa's 77% brick; in Jaffna and Batticaloa over 92% of units are one-storey houses.
- **North-west coast and south:** tile leads in Puttalam (78%), Kurunegala (60%) and Hambantota (57%).
- **Dry-zone interior:** asbestos sheet leads in Polonnaruwa (75%) and Anuradhapura (68%).

## National statistics

Occupied housing units by structure, census of 2024 (lka-1, lka-2). "Attached" units are counted by the floor they are on.

| Structure | Sri Lanka | Colombo | Nuwara Eliya | Jaffna | Survey class |
|---|---:|---:|---:|---:|---|
| Single house, one storey | 82.21% | 54.42% | 62.16% | 93.86% | `detached_house` |
| Single house, two storeys | 12.46% | 28.41% | 6.73% | 5.51% | `detached_house` |
| Single house, more than two storeys | 0.99% | 3.70% | 1.24% | 0.26% | `detached_house` |
| Attached, first (ground) floor | 2.73% | 4.19% | 26.62% | 0.14% | `terrace_row`, `apartment` |
| Attached, second floor | 0.83% | 3.71% | 1.93% | 0.11% | `apartment` |
| Attached, third or fourth floor | 0.42% | 2.53% | 1.30% | 0.05% | `apartment` |
| Attached, fifth to tenth floor | 0.21% | 1.82% | 0.00% | 0.00% | `apartment` |
| Attached, eleventh floor or above | 0.13% | 1.19% | 0.00% | 0.00% | `apartment` |

Principal materials, all occupied housing units (lka-2):

| Walls | Share | Roofs | Share |
|---|---:|---|---:|
| Cement blocks | 46.89% | Asbestos sheet | 53.22% |
| Bricks | 46.43% | Tiles | 33.70% |
| Pressed soil bricks | 1.84% | Concrete | 7.31% |
| Granite or cube stones | 1.59% | Metal sheets | 2.72% |
| Mud or wattle (warichchi) | 1.16% | Zinc-aluminium sheet | 1.42% |
| Cabook (laterite) | 1.14% | Cadjan, palmyrah or straw | 1.47% |
| Planks, metal sheet, cadjan, other | 0.95% | Other | 0.16% |

- **Trend:** the 2012 census found 53% brick and 34% cement-block houses (lka-5), so block has overtaken brick in twelve years.
- **Non-housing buildings:** in 2001, 9–15% of building units in each district were not housing, 14.7% in Colombo (lka-3). Nothing later was found, so `stock_share` is empty in every row.
- **What the census does not say:** roof form, whether walls are plastered, colours, year of construction, and what kind of attached unit (row house, line room, annex or flat) a ground-floor unit is.

## `lka-country`: the classes

- **`detached_house`**
  - **Form:** one storey in 86% of single houses and two in 13% (lka-2). The usual construction is a rubble foundation, brick or block walls and a timber roof under cement-fibre sheet, metal sheet or clay tile (lka-5); masonry walls and concrete floors are near universal, roofs vary most (lka-6).
  - **Roofs:** asbestos-cement sheet leads tile by 53% to 34% nationally, but tile leads in 11 of the 25 districts (lka-2). Scheme houses built after the 2004 tsunami mostly have clay tiles on timber, and verandas for shade (lka-13).
  - **Older houses:** the colonial bungalow and the manor house (walauwa), buildings linked by verandas round an inner court (lka-9); low Dutch-period houses with gables and verandas in Galle Fort (lka-15, lka-21); the Jaffna courtyard house of limestone rubble with its roof sloping inward and raised platforms on the street (lka-16, lka-17).
  - **Architect-designed houses** follow the courtyard house that replaced the bungalow as a model (lka-14). Their share is small and is judgement.
  - **Size:** the roadmap's reference house is 70 m² (lka-5).
  - **Colours** are judgement: white and cream paint, some pastel colours, grey sheet and red-brown tile. No photograph was viewed.
- **`terrace_row`**
  - **Line rooms:** rows of single rooms of about 3 m by 3 m, one wall between neighbours, under corrugated iron, built in the British period and little changed (lka-10). They are in the estate districts (lka-19). Nuwara Eliya alone holds about three in ten of the country's ground-level attached units (lka-2).
  - **Town rows:** Colombo's settlements held 87,119 families in 1,360 places in 2023, on a small part of the city's land (lka-11); many were upgraded in place since the 1980s (lka-12).
- **`apartment`**
  - Only 1.6% of housing units are above the ground floor, and half of those are on a second floor (lka-2). Low walk-up blocks are therefore the common apartment building.
  - **Rehousing blocks:** 27 high-rise projects completed in Colombo since 2013, with flats of about 51 m² (lka-11); one complex houses 5,000 people (lka-12).
  - **Towers:** 27 of the 43 buildings of 100 m or more are residential, nearly all in Colombo and from 2010 on (lka-8).
- **`shop_commercial`**
  - No source opened describes ordinary shops. The row is nearly empty.
- **`office`**
  - Colonial commercial buildings in Colombo Fort (lka-7); 13 commercial buildings of 100 m or more, the oldest from the 1980s and 1990s (lka-8). Ordinary mid-rise offices were not found in any source.
- **`industrial`**
  - Twelve export processing zones and one industrial park since 1978, most in Gampaha and Kurunegala districts, garments first among the industries (lka-18). Tea factories stand in the estate districts (lka-19). No building description was opened.
- **`rural_farm`**
  - The farm house is the single-storey house above. Tile or asbestos sheet leads by district (see the region notes); mud walls are 1.2% nationally and 3.9% in Monaragala (lka-2).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LKA-sources.csv`](tables/LKA-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| lka-1 | S | DCS, census 2024 press release | Housing units, single against attached |
| lka-2 | S | DCS, census 2024 preliminary report III | Structure, walls, roofs by district |
| lka-3 | S | DCS, Statistical Abstract 2024, table 2.17 | Non-housing units, 2001 |
| lka-4 | S | DCS, housing tables index (2001) | Which tables exist |
| lka-5 | L | Sustainable Housing and Construction Roadmap | Usual construction, 2012 wall shares |
| lka-6 | L | Silva and others (abstract) | Masonry walls, varied roofs |
| lka-7 | L | Wikipedia, Architecture of Sri Lanka | Colonial and modern building |
| lka-8 | L | Wikipedia, tallest buildings | Towers by use and decade |
| lka-9 | L | Wikipedia, Walauwa | Manor house plan |
| lka-10 | L | Daily Mirror, line rooms | Line-room size and roofs |
| lka-11 | L | The Morning, rehousing programme | Rehousing blocks, settlements |
| lka-12 | L | UCL DPU blog | Upgraded settlements, high-rise complexes |
| lka-13 | L | Coorey and others, post-tsunami housing | Scheme houses |
| lka-14 | L | Wikipedia, Geoffrey Bawa | Courtyard house as model |
| lka-15 | L | Wikipedia, Galle Fort | Dutch-period houses |
| lka-16 | L | Mayooranathan, Jaffna courtyard houses | Jaffna house form and materials |
| lka-17 | L | Peradeniya, Jaffna housing study (abstract) | Jaffna house groups |
| lka-18 | L | Wikipedia, Board of Investment | Export processing zones |
| lka-19 | L | Wikipedia, Tea production | Estate districts |
| lka-20 | Ph | Commons category, Houses in Sri Lanka | Where house photographs are |
| lka-21 | Ph | Houses in Galle; Philip Nalangan; CC BY 4.0 | Reference, image not viewed |
| lka-22 | Ph | Commons category, Buildings in Colombo | Where town photographs are |

- **Photographs:** none is copied. Only file and category pages could be read, not the images, so no colour or form in this survey comes from a photograph.

## Gaps

- **Roof form, plaster and every colour** are judgement. The census gives materials and storeys only.
- **Line rooms are not named in the 2024 tables.** Their share of attached units is the compiler's arithmetic from the district figures.
- **No building age.** Era cells are empty.
- **Shops, offices, factories and farm sheds:** no statistics and no description in any source opened. Those rows are nearly empty.
- **Sector figures (urban, rural, estate)** were not found for 2024; districts stand in for them.
- **Fetches that failed** (not cited):
  - The 2001 census housing tables and the 2019 household income and expenditure report on the statistics office's site (pages loaded empty); the 2016 demographic and health survey report (over the fetch size limit).
  - A UN-Habitat page on plantation housing (redirect not followed), a medical-journal review of asbestos roofing (browser check) and a newspaper archive page on asbestos roofs (403).
  - A Commons photograph of post-tsunami houses (404). The full text of the two abstracts cited was not opened.
