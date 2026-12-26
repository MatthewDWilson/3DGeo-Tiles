# Oman (OMN): ordinary building styles

Oman's ordinary buildings are low, flat-roofed and white. The 2020 electronic census counted 755,722 buildings: 541,259 villas and Arabian houses, 46,020 twin villas, 52,584 multi-storey buildings and 115,859 "installations" (omn-1). The villa on a 600 m2 government plot, two floors at most and set back from every boundary, is the standard home (omn-3); the Arabian house, a plainer and older single-household house, is the other large group. Flats are common only in Muscat, where they are 42.6% of units (omn-2). Muscat Municipality controls colours: white and its shades need no approval, a few light greys, beiges and browns are allowed on inner streets, and everything else needs a permit (omn-4, omn-5); the same permit rule exists outside the capital (omn-7). Shares of materials and colours below are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `omn-country`.

Data: [`tables/OMN-regions.csv`](tables/OMN-regions.csv), [`tables/OMN-classes.csv`](tables/OMN-classes.csv), [`tables/OMN-sources.csv`](tables/OMN-sources.csv). Source ids such as `omn-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Muscat:** 412,033 units; 42.6% in apartment buildings and 32.1% villas (omn-2). Seeb has 165,125 units in 68,455 buildings, Bawshar 106,018 in 29,888 and Muttrah 77,110 in 20,616, so Muttrah and Bawshar are the densest. Arabian houses are about 22% in Muttrah, the oldest part (omn-3).
- **Batinah coast and the interior:** the villa regions; Muscat has 132,331 villas, North Batinah 111,925, Dakhiliyah 84,861 and South Batinah 80,194 (omn-1). Over 1,000 old mud-built quarters (harats) stand in the oases, most of them empty or let to workers (omn-11).
- **Dhofar:** the monsoon coast round Salalah (omn-14). No source opened describes its houses.
- **Musandam and the Hajar villages:** stone houses on terraces (photographs listed in omn-15, not viewed).

## Statistics

Buildings and units, E-Census 2020, as reported by the press (omn-1, omn-2):

| Count | Buildings | Share | Survey class |
|---|---:|---:|---|
| Villas and Arabian houses | 541,259 | 71.6% | `detached_house` |
| Twin villas | 46,020 | 6.1% | `terrace_row` |
| Multi-storey buildings | 52,584 | 7.0% | `apartment` (with shops under) |
| Installations | 115,859 | 15.3% | not explained |
| All buildings | 755,722 | 100% | |

- **Units:** 969,024 residential units, of them 335,725 flats (omn-1). The same article gives 633,299 Arabian houses and other unit figures that do not add up; it is the only source opened.
- **Ownership:** 91% of families own their home, and 40% of the residential plots owned in Muscat are not built on (omn-12).
- **Permits:** 92% of 2009 building permits were for single villas (omn-3, citing another study).
- **Not counted anywhere opened:** wall or roof material, storeys, building age.

## Building classes

- **`detached_house`**
  - **Villa:** a 600 m2 plot (20 by 30 m), 5 m front and 3 m side setbacks, 40% plot cover, two floors and 8 m at most (omn-3). About 480 m2 of floor on a plot. Seven in ten Omanis surveyed in Muscat live in one, and three quarters want one (omn-3).
  - **Arabian house:** the census's word for the older single-household house, often one floor round a yard. Its share of houses is large but cannot be read cleanly from the press report (omn-1).
  - **Colour:** white and off-white, with light beige and grey; Omani building traditionally uses light browns from the land (omn-4, omn-5, omn-6). Low white buildings are the typical look of Muscat (omn-8).
  - **Mud-brick houses** of the harats: mostly abandoned since the 1970s (omn-11).
- **`terrace_row`**
  - Twin villas: two houses on one standard plot, allowed from about 2009 and commonest in Bawshar (omn-3); 6.1% of buildings (omn-1).
- **`apartment`**
  - Mostly in Muscat (omn-2). The capital's code limits buildings to eight floors (omn-3); new apartment projects reach 10 to 12 floors and the tallest buildings 12 to 14 (omn-9). The white request of 2024 was aimed at apartment owners (omn-6).
- **`shop_commercial`**
  - Not described. Shops under flats are counted among multi-storey buildings.
- **`office`**
  - Few tall buildings; the tallest listed is a 53 m hotel (omn-10). Mid-rise offices not described.
- **`industrial`**, **`rural_farm`**
  - Not described. Dates are the main crop and the Batinah the main farming area (omn-13).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/OMN-sources.csv`](tables/OMN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| omn-1 | S | Oman Observer, from the E-Census 2020, 77,233 flats vacant in Muscat Governorate (2021) | E-Census 2020: 755,722 buildings, of them 541,259 villas and Arabian houses, 52,584 multi-storey buildings, 46,020 twin villas and 115,859 installations |
| omn-2 | S | Times of Oman, from the E-Census 2020, More than 75,000 housing units lie vacant in Muscat (2021) | Muscat Governorate: 412,033 units, 42.6% in apartment buildings and about 32.1% villas |
| omn-3 | L | W. Scholz, Sustainability 13(22) 12751, Appropriate Housing Typologies, Effective Land Management and the Question of Density in Muscat, Oman (2021) | Standard plot of 600 m2 (20 x 30 m), setbacks 5 m front and 3 m sides, 40% plot cover, villas two floors and 8 m at most, eight floors as the capital's height limit |
| omn-4 | L | Times of Oman, Muscat residents urged to use white shades on buildings (2024) | Muscat Municipality asks for white and its shades on outer walls, projections and fences (a request, not a rule) |
| omn-5 | L | Oman Observer (Z. al Nassri), Colours of buildings (2017) | Muscat Municipality controls building colours: white and its shades need no approval |
| omn-6 | L | Oman Observer, Muscat Municipality calls for light shades on buildings (2024) | The white request is aimed at apartment owners |
| omn-7 | L | Times of Oman, OMR 100 fine for painting exteriors without permit (2021) | South Al Batinah: painting or cladding outer walls, frames and fences needs a permit |
| omn-8 | L | Wikipedia, Muscat (2026) | Low white buildings as the city's typical feature |
| omn-9 | L | Oman Observer, Short yet smart are Omani buildings (2017) | Tallest buildings about 12 to 14 floors |
| omn-10 | L | Council on Tall Buildings and Urban Habitat, Oman (2026) | Tallest listed building: Sheraton Oman Hotel, 53 m |
| omn-11 | L | Oman Observer, Concerns over unhygienic living conditions in ancient harats (2023) | Over 1,000 old mud-built quarters (harats) |
| omn-12 | S | Times of Oman, carried by Zawya, More than 90% of families in Oman have their own houses (2021) | Ministry of Housing figures: 91% of families own their home |
| omn-13 | L | Wikipedia, Agriculture in Oman (2026) | Dates 45% of cultivated area (1989-90) |
| omn-14 | L | Wikipedia, Salalah (2026) | Climate class BWh with the summer monsoon (khareef) |
| omn-15 | Ph | Wikimedia Commons, various authors, Category (2026) | Where house photographs are: 11 files (mountain villages, Bahla, a Taqah house) and 2 subcategories, listed by name only |
| omn-16 | Ph | Wikimedia Commons, various authors, Category (2026) | Where street photographs of Muscat and Muttrah are: 10 files and 4 subcategories, listed by name only |

- **Photographs:** none could be viewed; the fetch tool returns text only. Two Commons categories are cited as places to look.
- **Texts:** all are summarised in the compiler's words.

## Gaps

- **No official table was opened.** The census figures come from two press reports (omn-1, omn-2); the statistics centre's 2010 census PDF and its 2016 poll page returned 404, and the e-census report on the UN site has no housing table.
- **Villa against Arabian house:** the census separates them but the report opened pools them by building.
- **No statistics on materials, roofs, storeys or age,** and none on shops, offices, sheds or farm buildings.
- **Hex colours** are the compiler's reading of the colour rules, not of photographs.
- **Fetches that failed** (not cited): two papers on Omani housing and on vernacular settlements (Springer, 503); the statistics centre (404, twice); the Duqm architectural guidelines (too large); the Wikipedia pages on Omani architecture and tallest buildings (404); UN-Habitat's Oman page (no content).
