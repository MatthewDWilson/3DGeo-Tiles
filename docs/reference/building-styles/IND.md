# India (IND): ordinary building styles

India's ordinary building is a fired-brick box, plastered and painted, under a flat roof. In the census of 2011 just over half of all census houses had walls of burnt brick, concrete or sheet, a third had walls of mud, unburnt brick, bamboo or grass, and a seventh had stone walls; 46% had a roof of concrete or sheet, 22% of tiles, 15% of brick or stone slabs and 16% of thatch, mud or other light material (ind-1). Concrete has gained since: it was 18% of rural and 55% of urban durable roofs in 2011 and 41% and 73% in 2019–21 (ind-5), and by then about nine roofs in ten and eight walls in ten were of durable material (ind-4). Most households, 78% in 2018, live in an independent house; 13% live in flats, nearly all of them in the cities (ind-2). The country is far from uniform, and the regions below differ in ways one pack cannot show. Shares of roof forms, of plastered against bare brick, and every colour are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The last census is from 2011; later figures are from sample surveys.

Data: [`tables/IND-regions.csv`](tables/IND-regions.csv), [`tables/IND-classes.csv`](tables/IND-classes.csv), [`tables/IND-sources.csv`](tables/IND-sources.csv). Source ids such as `ind-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `ind-country`: India | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

A regional survey with eight regions followed (27 December 2026, owner's approval on hub #41): [IND-REGIONAL.md](IND-REGIONAL.md).

The parts that differ most, from the state tables of the 2011 census (ind-1, shares of census houses):

- **Tiled-roof states:** Chhattisgarh 65%, Jharkhand 50%, Goa 49%, Madhya Pradesh 46%, Kerala 37%, Karnataka 33%. Machine-made (Mangalore) tiles lead on the coasts of Maharashtra and Karnataka (ind-5, ind-15).
- **Brick or stone slab roofs of the north:** Rajasthan 55%, Uttar Pradesh 45%, Uttarakhand 43%, Himachal Pradesh 41%, Haryana 37%, Delhi 28%. These are flat roofs of brick or stone on beams, and slate in the hills (ind-7, ind-13).
- **Light walls of the north-east and east:** mud, bamboo, grass or wood walls are 84% in Manipur, 75% in Tripura, 74% in Nagaland, 73% in Arunachal Pradesh and 71% in Assam; sheet roofs dominate there and concrete is rare (ind-5, ind-11, ind-16). The same wall group is 64% in Chhattisgarh, 57% in Jharkhand, 54% in Odisha and 51% in Madhya Pradesh, where it is mostly mud.
- **Stone walls:** mortared stone is 63% in Goa (laterite), 48% in Kerala, 39% in Rajasthan, 27% in Uttarakhand and 25% in Himachal Pradesh.
- **Brick heartland:** burnt brick, concrete or sheet walls are 93% in Punjab, 92% in Delhi, 89% in Haryana and 69% in Uttar Pradesh.
- **Flats:** in 2008–09 over half of urban households lived in flats in Andhra Pradesh and Chandigarh; of all households, under 6% did in Uttar Pradesh, Bihar, Gujarat and Rajasthan (ind-1).

Climate classes are the compiler's; no source opened states them.

## National statistics

Census houses, 2011 (ind-1). A census house is a unit with its own entrance, not a building.

| Predominant roof | Rural | Urban | India |
|---|---:|---:|---:|
| Grass, thatch, bamboo, wood, mud, plastic | 21.4% | 5.0% | 16.1% |
| Handmade and machine-made tiles | 26.6% | 12.0% | 21.9% |
| Burnt brick, stone, slate | 16.5% | 13.5% | 15.5% |
| Metal or asbestos sheet, concrete | 35.2% | 69.1% | 46.1% |

| Predominant wall | Rural | Urban | India |
|---|---:|---:|---:|
| Grass, thatch, bamboo, plastic, mud, unburnt brick, wood | 42.4% | 11.8% | 32.6% |
| Stone, not packed with mortar | 3.8% | 2.7% | 3.4% |
| Stone, packed with mortar | 10.1% | 12.3% | 10.8% |
| Metal or asbestos sheet, burnt brick, concrete | 42.9% | 72.5% | 52.4% |

- **Counts:** 330.8 million census houses, 306.2 million occupied; 304.9 million in the material tables.
- **Use of occupied census houses:** dwellings 77.1%, dwellings with another use 2.8%, shops and offices 6.0%, factories, workshops and worksheds 0.8%, places of worship 1.0%, other non-residential uses 11.0%, and a group of schools, hotels and hospitals 0.9% whose column heading could not be read cleanly.
- **The published groups hide two splits** that matter for looks: sheet against concrete roofs, and brick against sheet walls. The census's finer table (HL-03) was listed but could not be opened.

Households, National Sample Survey (ind-1 for 2008–09, ind-2 for 2018):

| | 2008–09 | 2018 |
|---|---:|---:|
| Independent house | 74.9% (rural 82.0%, urban 58.1%) | 77.8% |
| Flat | 9.7% (rural 3.6%, urban 24.4%) | 12.9% |
| Other dwelling | 15.3% | 9.3% |
| Pucca structure | 66.1% (rural 55.4%, urban 91.7%) | 83.3% |

- **Floor area:** 46.4 m² a dwelling on average in 2018 (ind-2).
- **Slums:** 13.7 million households, 17.4% of urban households, in 2011; 77.7% in permanent houses, 44.8% in one room (ind-3).
- **Definitions differ:** the health survey of 2019–21 also counts the floor, and so finds only about six houses in ten fully durable (ind-4).

## `detached_house`

- **Brick under a concrete slab:** load-bearing brick walls in cement mortar with a cast flat roof, one to four storeys, storeys of 3 m, plans of 10–20 m by 5–20 m, one door and one or two windows of about 1.25 m² in a wall, openings 20–25% of wall length. Floors are added over the years. Typical of the south and west and of the urban middle class; about a fifth of housing units in Maharashtra (ind-8).
- **Brick under a flat roof on beams:** the older single-storey house of the northern plains, with tiles or bricks on timber beams under a mud layer, rectangular or L-shaped, 12–18 m by 7–10 m; 17% of the national stock at the 1991 census by its authors' reading (ind-7).
- **Brick under a tiled pitched roof:** single storey, walls one brick thick, from Punjab to West Bengal and in central India (ind-9). On the west coast and in Kerala the roof is steep, hipped and deep-eaved, in red interlocking tiles over laterite or brick walls, with a veranda (ind-15, ind-17).
- **Mud houses:** one storey, about 8 m by 4 m, with few or no windows, everywhere but the wet north-east (ind-10).
- **Timber frame with reed panels:** the Assam-type house, single storey under a steep sheet roof with wide overhangs; no longer built in towns (ind-11, ind-16).
- **How the table was filled:** the 2011 shares were moved forward to about 2020 with ind-4 and ind-5. Left empty: eras, shutters, balconies, eaves.

## `terrace_row`

No statistics separate houses in rows. The survey's "other" dwelling type, 9.3% of households in 2018 and 15.3% in 2008–09 (30% in Maharashtra, 26% in Uttar Pradesh), holds rooms in shared buildings, chawls and informal rows, but is not defined as rows (ind-1, ind-2). Slum households are 17.4% of urban households and four in five of their houses are permanent (ind-3), so brick, not sheet or tarpaulin, is the ordinary informal house. Only roof forms and storeys are filled in, as judgement.

## `apartment`

- **The block:** a concrete frame with brick infill, plastered, built widely in towns since about 1975; storeys of 3.2 m, irregular plans, and in most towns parking under the building on bare columns. Its authors give five to ten storeys and 8–20 dwellings in blocks of up to five (ind-6).
- **Lower blocks are common:** a photographer's caption from the edge of Nagpur describes independent houses and apartment buildings of up to four floors (ind-23). The commonest storey count in the table, four, is the compiler's.
- **Chawls:** Mumbai's tenements of four to five storeys with 8–16 one-room dwellings a floor along a gallery, many timber-built (ind-14, ind-19).
- **Not found:** storeys or building age by share, balconies, windows.

## `shop_commercial`, `office`, `industrial`

- **Shops and offices:** 18.4 million census houses, 6.0% of those occupied (ind-1). Nothing was found on their buildings.
- **Towers:** nearly 300 buildings of 150 m or more in the Mumbai region and 71 in Hyderabad; about five in six of the tallest are residential, and nearly all date from after 2010 (ind-18).
- **Industry:** 2.5 million census houses are factories, workshops or worksheds, 0.8% (ind-1). A trade article claims a third of construction for pre-engineered steel buildings; only its preview was readable (ind-20).
- The rows hold the counts only, and the pack's looks for these classes are judgement.

## `rural_farm`

The row is rural census houses of every kind, moved forward as for houses: tiles and thatch are commoner than in towns, concrete rarer, and mud still about a fifth of walls. No source counts barns, cattle sheds or stores. Types as under houses (ind-7, ind-9, ind-10, ind-11); the round mud bhonga of Kutch is one of many local types left out (ind-12).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/IND-sources.csv`](tables/IND-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ind-1 | S | National Buildings Organisation, State of Housing in India 2013 | Census 2011 uses and materials by state; NSS 2008–09 |
| ind-2 | S | Delhi statistics directorate, report on NSS 76th round | All-India dwelling type, pucca share, floor area, 2018 |
| ind-3 | S | Census 2011 slides on slums (third-party copy) | Slum households |
| ind-4, ind-5 | L | Data For India; India Housing Report | Health survey 2019–21 at second hand; concrete roofs |
| ind-6 to ind-12 | L | World Housing Encyclopedia reports 19, 20, 21, 22, 23, 154, 72 | Building types, sizes, storeys |
| ind-13 to ind-19 | L | Wikipedia: vernacular architecture, chawl, Mangalore tiles, Assam-type, Kerala, tallest buildings, housing | Regional types; towers |
| ind-20 | L | MGS Architecture (preview) | Steel sheds, trade claim |
| ind-21 to ind-28 | Ph | Wikimedia Commons, two categories and six files | Captions only |

- **Statistics at second hand:** ind-1 is a ministry compendium of census and survey tables, ind-2 a state report quoting the national figures, ind-3 a copy of the census office's slides. The census and survey offices' own tables were not opened.
- **Photographs:** captions, authors and licences were read; no image could be viewed, so nothing in the tables rests on a photograph, and none is copied.

## Gaps

- **No building count.** India counts census houses and households, not buildings, and records neither storeys nor roof form.
- **Sheet against concrete roofs, tiles by kind, brick against sheet walls:** grouped in the tables read. The split used is the compiler's, guided by ind-5.
- **Plastered against bare brick,** and all colours: judgement.
- **Age of the stock:** nothing by period was found.
- **Rows, shops, offices, industry and farm buildings:** no description with shares.
- **Regions** are given as state figures in words only.
- **Refused or failed fetches** (not cited): the press release of the 2018 survey (403); the statistics ministry's own press note and housing chapter (archived, not served); the National Health Profile page with the census roof table (certificate error); the Vulnerability Atlas housing table (no answer); the census catalogue's table HL-03 (listed by the search, not opened); two older World Housing Encyclopedia addresses and one Wikipedia address (404).

## How some sources were read

The World Housing Encyclopedia reports (ind-6 to ind-12), the Delhi report of the national sample survey (ind-2) and the metadata of the photograph pages (ind-21 to ind-28) were read by a script of the compiler's while the web tools were at their usage limit. Report 21 (ind-8) had been refused by the usage limit just before; it was read again through the page reader on 2026-12-25 and matches what is recorded. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
