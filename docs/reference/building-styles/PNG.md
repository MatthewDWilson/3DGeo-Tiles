# Papua New Guinea (PNG): ordinary building styles

Papua New Guinea is a country of villages: about 86% of people live outside the towns. The ordinary building is a small house with walls of woven bamboo, cane or sago stem, under kunai grass, sago leaf or, now more often, roofing iron. In the towns the ordinary house is a light frame clad in plywood or fibre-cement sheet, standing on posts ("high-set") or on the ground ("low-set"), with a low corrugated iron roof; around it are self-built settlements, where up to half of townspeople live. Masonry is rare. The figures below come from two phone surveys of 2021, which lean towards better-off households; the official household survey report could not be fetched. Confidence is low throughout.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/PNG-regions.csv`](tables/PNG-regions.csv), [`tables/PNG-classes.csv`](tables/PNG-classes.csv), [`tables/PNG-sources.csv`](tables/PNG-sources.csv). Source ids such as `png-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `png-country`: Papua New Guinea | whole country | Treated as one at this stage. It is not uniform: see below. | none | low |

The survey is at country level. The parts that differ most, and would be the first regions in a split:

- **Port Moresby:** fenced compounds, apartment blocks by the sea, the only office towers, and settlements holding half or more of the city (png-13, png-15, png-20). Dry savanna climate, `Aw`.
- **The highlands:** low houses, round or oval, some dug into the ground for warmth, under kunai grass (png-15, png-19). Cool, `Cfb` at Mount Hagen (png-22).
- **Coastal and island lowlands:** houses on posts, some over the sea, under sago leaf (png-15, png-19). Wet, `Af` at Lae (png-21).
- **Lae and the other towns:** sheet-clad houses as in the capital; Lae has the port and the industry (png-21).

## National statistics

Main material of walls and roof, two phone surveys of 2021. These are unweighted counts of the households reached, not population estimates.

| Walls | Phone survey round 2 (png-1), n 1,804 | Energy survey (png-5), n 1,872 |
|---|---:|---:|
| Bamboo or palm, woven | 38.9% | 29.5% |
| Cane, palm or trunks | 17.7% | 18.2% |
| Plywood | 22.2% | 31.7% |
| Metal or tin sheet | 6.3% | 6.5% |
| Wood planks | 5.9% | 4.1% |
| Fibro (fibre-cement sheet) | 4.7% | 5.3% |
| Brick, cement block or cement | 1.7% | 3.0% |
| Other, reused wood, cardboard | 2.6% | 1.8% |

| Roof | png-2 | png-6 |
|---|---:|---:|
| Metal | 59.5% | 67.0% |
| Thatch or palm leaf | 36.0% | 25.5% |
| Other and wood | 4.5% | 7.5% |

- **Bias:** both samples are of phone owners; the energy survey was reweighted afterwards because such samples lean to better-off households (png-7). The true share of woven walls and thatch is probably higher than shown.
- **The words used:** people who answered "other" named pitpit or cane blinds, sago stem, limbum, weatherboard, hardiplank and offcut timber for walls, and roofing iron, kunai grass and sago leaf for roofs (png-3, png-4).
- **Floors, 2016-18 household survey:** finished floors in 15% of homes (50% urban, 11% rural); rudimentary floors of planks, palm or bamboo in 65%; earth floors in 19%. The share of finished floors in towns fell from 66% in 1996 (png-11, png-12).
- **Dwelling types** in the official expenditure survey: traditional house, semi-permanent, permanent house, flat or duplex, room, staff quarters, makeshift (png-8). No counts were found.
- **The 2022 survey** names metal, thatch and palm as the commonest roofs and palm or bamboo, cane and planks as the commonest walls; its values are in charts that could not be read (png-10).
- **People:** 7.28 million and about 1.4 million households in 2011 (png-9); about 14% urban (png-23). Researchers treat the 2011 census as unreliable (png-12).

## `detached_house`

- **Village and bush-material houses:** a pole frame with woven walls and a steep thatched roof; on posts along the coast and in swamps, low and round or oval in the highlands (png-15, png-19, png-25). Iron now covers many of them: metal roofs outnumber thatch about two to one in the samples.
- **Town houses:** light timber or steel frames clad in sheet, sold as kits, high-set or low-set, with one to four bedrooms (png-17). Among buyers on a property portal 42% want a high-set house and 16% a low-set one; most want three or four bedrooms on a plot of 300 to 500 m² (png-16). A high-set house's open under-storey is often closed in later (png-17).
- **Masonry:** 2% to 3% of walls in the samples, although about a third of houses offered for sale are brick or concrete (png-16): the market is a small part of the stock.
- **Settlements:** improvised houses, over half of Port Moresby by one account and up to half of all townspeople by another (png-13, png-15). One photograph of a settlement is filed under corrugated iron buildings (png-29).
- **Security:** fences, gates and steel doors are usual on town houses (png-20).

## `terrace_row`

- Duplexes and flats are an official dwelling type (png-8). A new estate near the capital sells two-storey duplexes and townhouses (png-18). No count or description was found.

## `apartment`

- Port Moresby has apartment blocks overlooking the sea and newer apartment buildings north of downtown (png-15, png-20); one tower mixes offices and apartments (png-30).
- Two renters in five look for an apartment, against 4% of buyers (png-16). Heights and finishes are judgement.

## `shop_commercial`

- Shopping centres and malls in the capital; a suburb's older shop buildings stand empty (png-20, png-31). The trade store of the small towns is not described in any source read.

## `office`

- Office towers stand in downtown Port Moresby and Waigani. The tallest has 23 storeys, seven of them parking and eleven offices (png-26, png-27).

## `industrial`

- Lae is the largest cargo port and the industrial town: cement, brewing, steel, food (png-21). Nothing describes the sheds.

## `rural_farm`

- The same village houses, by region as above, and the row for most of the country's buildings. Walls and roofs are of garden and forest materials, or roofing iron where there is cash (png-3, png-4).
- Nearly 40% of people are subsistence farmers (png-23). Plantation sheds and labour quarters were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/PNG-sources.csv`](tables/PNG-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| png-1 to png-4 | S | World Bank phone survey 2020-21, wall and roof variables | Material shares; local names |
| png-5 to png-7 | S | World Bank energy survey 2021 | Material shares; sample bias |
| png-8 | S | Expenditure survey 2009-10, dwelling type | Official types |
| png-9 | S | Census 2011, final figures | Population, households |
| png-10 | S | Socio-demographic survey 2022, infographic | Commonest materials named |
| png-11, png-12 | L | Pandey and Howes 2022, chapter and slides | Floors 1996 to 2018 |
| png-13 | L | Rooney 2017 | Suburbs, settlements |
| png-14 | L | UN-Habitat, national urban profile 2012 | Housing deficit |
| png-15 | L | Department of Foreign Affairs, Housing | Village forms, the capital |
| png-16 to png-18 | L | Property and business press | High-set and low-set, kits, estates |
| png-19 to png-25 | L | Wikipedia (six pages); Meer | Traditional forms, towns, climate |
| png-26, png-27 | L | The National; Hausples | Towers |
| png-28 to png-31 | Ph | Commons: one category, three description pages | Reference only |

- **Photographs:** no image was viewed. The tool used returns a page's text, so only file lists and description pages were read. Colours in the tables are judgement.
- **Texts** are summarised in the compiler's words. Nothing was copied or saved.

## Gaps

- **No weighted national table** of wall and roof material was reached. The 2016-18 household survey report has one.
- **No split** by region or by town and country; the highlands, coast and capital are described in words only.
- **Everything visual:** colours, roof forms and pitches, windows and sizes rest on no source.
- **Vocabulary:** woven bamboo, cane and sago-stem walls have no term; they are entered as `timber_frame_infill`.
- **Non-residential classes** rest on a few sentences each; plantations on none.
- **Fetches that failed** (not cited):
  - The 2016-18 household survey report on its publisher's site and on a regional library (both 403).
  - The expenditure survey summary tables (500); the exposure summary in a global risk model (404); the catastrophe-risk brochure (403).
  - A conference paper on house classes in Papua New Guinea (connection dropped three times); a thesis on traditional architecture in the towns (403); a paper on settlement land (connection reset).
  - A settlement household survey (the file's text could not be read); the 2022 survey's chart values.
  - Wikipedia "Haus tambaran" and Commons "Houses in Papua New Guinea" (404; the names were guesses); a development bank feature on oil palm smallholders (404).
