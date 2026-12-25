# New Zealand (NZL): building styles

**Status:** desk research by a software agent, 23 December 2026. A person has not checked it. Method and vocabulary: [README](README.md). Data: [`tables/NZL-regions.csv`](tables/NZL-regions.csv), [`tables/NZL-classes.csv`](tables/NZL-classes.csv), [`tables/NZL-sources.csv`](tables/NZL-sources.csv). Source ids in square brackets, such as [nzl-9], refer to the sources file.

## Summary

New Zealand's ordinary building is a single-storey, timber-framed, detached house. In 2023, 78.8% of households lived in a separate house, and almost three-quarters of separate houses had one storey [nzl-3][nzl-4]. Walls are timber weatherboard (on about 39% of houses), brick veneer (33%) or fibre-cement board (21%); roofs are profiled steel (about 55%), concrete tile (18%) or pressed metal tile (17%) [nzl-8][nzl-9]. The stock is young: about four in five homes date from 1960 or later and 37% from 2000 or later [nzl-3]. Town centres are low, with parapets to the street and verandahs over the footpath; industrial and farm buildings are steel-clad sheds [nzl-14][nzl-22]. The look differs between regions mainly in three ways: how many joined dwellings and upper storeys there are (Auckland and Wellington), how much brick and stone there is (Canterbury, Otago and Southland), and how old the stock is (the West Coast). The survey finds six regions. Statistics on materials exist only for the country as a whole and for greater Christchurch, so most regional material shares are judgement and are marked so.

## Regions

| Region | Units (ISO 3166-2) | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `nzl-auckland` | NZ-AUK | Most joined dwellings (27.9%) and two-storey houses; timber villa and bungalow inner suburbs; plaster-clad housing of 1988–2004; most of the country's apartments and towers | Auckland | medium |
| `nzl-provincial-north` | NZ-NTL, NZ-WKO, NZ-BOP, NZ-GIS, NZ-HKB, NZ-TKI, NZ-MWT, NZ-NSN, NZ-TAS, NZ-MBH, NZ-CIT | The national pattern: single-storey weatherboard and brick-veneer houses, metal and tile roofs, low main streets | Northland rural | medium |
| `nzl-wellington` | NZ-WGN | Steep sites, timber houses of two storeys, joined dwellings 26.6% (about two in five in Wellington City) | Porirua | low |
| `nzl-canterbury` | NZ-CAN | Flat suburbs of single-storey brick veneer (about half of houses); 46.3% of homes built since 2000; city centre rebuilt after 2011 | Kaiapoi, Christchurch | medium |
| `nzl-otago-southland` | NZ-OTA, NZ-STL | More brick, roughcast and stone; Victorian brick villas and terraces in Dunedin; limestone and bluestone town centres; older stock | – | low |
| `nzl-west-coast` | NZ-WTC | Oldest stock (34.5% built before 1950), smallest new houses, 87.7% separate houses, timber and corrugated steel | Franz Josef | low |

How the regions were decided:

- **Dwelling type and age are statistics.** Share of households in joined dwellings in 2023: Auckland 27.9%, Wellington 26.6%, Nelson 20.0%, Canterbury 19.1%, Hawke's Bay 17.1%, Otago 16.5%, Bay of Plenty 16.2%, Waikato 15.2%, Gisborne 13.9%, Manawatū-Whanganui 13.2%, Marlborough 12.7%, Taranaki 12.6%, Northland 11.7%, Tasman 9.9%, Southland 9.4%, West Coast 8.9% [nzl-4]. Auckland and Wellington stand apart.
- **Age:** Canterbury has the newest stock (46.3% from 2000 on), then Tasman (43.2%) and Auckland (42.4%). The West Coast (34.5%), Gisborne (24.7%) and Otago (23.2%) have the most pre-1950 housing [nzl-3].
- **Materials:** only greater Christchurch has its own survey (314 houses), which shows much more brick veneer than the national surveys [nzl-13]. Dunedin's brick is documented in words, not numbers [nzl-25][nzl-28]. Wellington's preference for timber was noted in the 1916 census [nzl-18].
- **Everything else** is kept in one region, `nzl-provincial-north`, because no source shows a visible difference. It joins the North Island outside Auckland and Wellington to the top of the South Island. Gisborne's older stock and Tasman's newer stock are differences of age, not of look.
- **Boundaries that cut a unit:** the Wairarapa and the Kapiti Coast (in NZ-WGN) look like the provincial pattern. Queenstown and Wanaka (in NZ-OTA) are mostly recent and unlike Dunedin. Each stays with the unit that holds most of the buildings.
- **Rural buildings** look much the same everywhere and are a class, not a region.

## House eras (all regions)

The eras below are used in every region section. Dates follow Beacon Pathway's typology [nzl-19][nzl-20]; counts are dwellings in 2006 out of 1.61 million [nzl-19]. The counts were read from a table whose column headings were damaged in text extraction, so the split between the later groups is uncertain.

| Era | Dwellings (2006) | Look |
|---|---:|---|
| Villa, 1880–1920 | 86,000 | Weatherboard; sash windows, portrait; stud about 3.7 m; verandah to the street; hip roof with a gabled bay; corrugated iron [nzl-22][nzl-31] |
| Bungalow, 1920–1936 | 113,000 | Weatherboard, some brick; lower gabled roof; porch; casement windows in groups [nzl-22][nzl-32][nzl-38] |
| Art Deco, 1925–1940 | 18,000 | Stucco; flat or low roof behind a parapet [nzl-19][nzl-38] |
| State and mass housing, 1940s–1960s | 479,000 | Square or L plan; hip or gable roof of about 30°; tile, or sheet steel; weatherboard, then brick veneer and stucco; timber casements; 82–98 m² [nzl-19][nzl-30] |
| Multi-units, 1960s–1970s | 133,000 (plus 34,000 earlier) | Rows of single-storey flats; some two-storey blocks [nzl-19] |
| 1970s and 1980s houses | 333,000 | Rectangular or L plan; low-pitch gable; brick veneer, fibre-cement or weatherboard; aluminium windows [nzl-7][nzl-19] |
| 1990 to 2006 | 313,000 houses; 96,000 multi-units of the 1980s to 2000s | Larger houses; plaster-clad 'Mediterranean' style with small or no eaves from 1988 to 2004; then brick and weatherboard again [nzl-19][nzl-35] |

- In a sample of 28 houses of the 1940s to 1960s, 12 had hip roofs and 16 gable roofs; cladding moved from weatherboard and stucco (1940s) to clay brick (1950s) and concrete brick (1960s) [nzl-19].
- Census history: wood was the wall of 92.2% of dwellings in 1916 and 45.8% in 1981; brick reached 19.4% in 1971. Iron roofs fell from 70% (1961) to 61% (1971); tiles rose from 21% to 32% (1981), of which pressed metal tiles were 11.3% [nzl-18]. The census stopped asking after 1981.
- New detached houses, 2010–2023: sheet-metal roofs rose from 54% to 72%, tiles fell from 39% to 28%. Walls in 2023: weatherboard profiles 38% (just under half of them timber), brick 30%, other (metal, fibre-cement sheet, plaster systems, aerated concrete) 32% [nzl-11].
- Windows: aluminium frames are the main type in 68% of houses and timber in 32% [nzl-8].
- Average new-house floor area was 181–188 m² in 2023, down from about 215 m² in 2010 [nzl-11].

## nzl-provincial-north: provincial North Island and upper South Island

Northland, Waikato, Bay of Plenty, Gisborne, Hawke's Bay, Taranaki, Manawatū-Whanganui, Nelson, Tasman, Marlborough and the Chatham Islands. This region carries the national pattern. Its rows in the classes file are the base that other regions copy where they have no evidence of their own.

### detached_house
- **Form:** one storey (61% of all surveyed dwellings were single-storey stand-alone houses, 23% stand-alone with an upper storey) [nzl-9]. Hip and gable roofs in about equal numbers (judgement; see the measured table below). Pitch 15–35°.
- **Roof:** painted steel 29%, coil-coated steel 26%, concrete tile 18%, metal tile 17%, other about 10% [nzl-9]. The classes file splits the last 10% by judgement.
- **Walls:** timber weatherboard 39%, brick 33%, fibre-cement weatherboard 21% (2018–19; a house can have more than one) [nzl-8]. In 2010–11: weatherboard 49%, masonry veneer 33%, fibre-cement plank 16%, stucco 12% [nzl-7].
- **Colours (judgement, not read from photographs):** walls white and cream paint, red-brown and buff brick, greys on newer houses. Roofs mid and dark grey, unpainted light grey, red oxide, green, brown tile.
- **Windows:** landscape groups of casements or aluminium sliders; portrait sashes on villas. Glazing about 15–30% of the street wall (judgement). No shutters.
- **Verandahs:** on villas and many bungalows; about a quarter of houses (judgement).
- **Size:** floor area under 100 m² 22%, 100–150 m² 37%, over 150 m² 41% [nzl-9].
- **Eras:** before 1940 about 10%, 1940–1959 10%, 1960–1999 43%, 2000 on 37% [nzl-3][nzl-19].
- **Baches:** small holiday houses of fibre-cement sheet and corrugated iron on the coasts, mostly from the 1950s on; about 1–3% of dwellings [nzl-19][nzl-34].

### terrace_row
- Joined dwellings are 10–20% of households in these units [nzl-4].
- Two kinds: rows of single-storey flats from the 1960s and 1970s, and two-storey townhouses since about 2000. In 2006, joined dwellings in one-storey buildings outnumbered those in two- or three-storey buildings by 10.3% to 5.6% of all dwellings [nzl-19].
- Materials are judgement: brick veneer and fibre-cement on the older flats; mixed claddings on the newer ones.

### apartment
- Rare. Three-storey state 'star flats' of 12 units from the 1960s, and a few recent blocks in Hamilton, Tauranga and Mount Maunganui [nzl-30]. The Bay of Plenty had 525 dwellings in four- to six-storey buildings in 2023 [nzl-3].
- Concrete or rendered walls, flat roofs, balconies. All shares are judgement.

### shop_commercial
- **Main streets:** one and two storeys; a parapet hides a low shed or gable roof of corrugated steel; a verandah covers the footpath; plastered brick or concrete walls; glazed shopfronts 4–6 m wide (described for Auckland's older centres in [nzl-22]; assumed alike here).
- **Napier and Hastings:** town centres rebuilt in rendered Art Deco and Spanish Mission styles after the 1931 earthquake [nzl-36].
- **Retail sheds and supermarkets:** as industrial, with a glazed front.
- New non-residential roofs are sheet metal in 61–91% of cases a year [nzl-14][nzl-16].

### office
- Small stock: two to eight storeys in Hamilton, Tauranga, Palmerston North, Napier, New Plymouth and Nelson. Concrete and glass blocks from the 1950s on [nzl-29]. All shares are judgement.

### industrial
- **Form:** steel portal-frame sheds with low-pitch gable roofs. Steel frames were 44–73% of new non-residential buildings a year from 2009 to 2023, concrete frames 5–32% [nzl-15][nzl-16].
- **Roof:** sheet metal 76% in 2023, the rest membrane, insulated panel and plastic film [nzl-15].
- **Walls:** steel and other metals 40–60% a year, tilt-slab or precast concrete 16–45%, timber 2–6%, other (glazing, fibre-cement, aerated concrete) 9–32% [nzl-14][nzl-15][nzl-16].
- These are surveys of new buildings; the older stock is assumed alike. Colours are judgement: unpainted light grey, greys, cream, some green and blue.

### rural_farm
- **Farmhouse:** as detached_house, more often weatherboard with a corrugated steel roof (judgement).
- **Sheds:** woolsheds, hay barns, implement sheds and dairy sheds with corrugated steel walls and roofs, gable or single-pitch. BRANZ says only that metal dominates the walls of farm buildings [nzl-14][nzl-15].
- **Measured:** at the Northland rural site, simple gables are the largest group (33.6%) and only 9.1% of roofs are complex [nzl-1].

## nzl-auckland: Auckland

### detached_house
- **Share:** 71.8% of households in separate houses, the lowest in the country [nzl-4][nzl-5].
- **Older suburbs** (Ponsonby, Grey Lynn, Mount Eden, Devonport): villas and bungalows, timber-framed, weatherboard, gabled and hipped roofs mostly of corrugated iron with some clay and concrete tile; interwar houses in brick veneer or weatherboard [nzl-22].
- **Post-war suburbs:** state and group houses as in the national pattern [nzl-30].
- **1988–2004:** many plaster-clad houses with complex roofs, parapets and small eaves [nzl-35].
- **Storeys:** more two-storey houses than elsewhere. More than half of the new houses reported for Auckland in 2023 had two storeys (19 returns), and BRANZ noted the same in 2014 [nzl-11][nzl-12].
- **Era:** 42.4% of homes built since 2000 [nzl-3].
- No Auckland split of cladding shares exists. The classes file copies the national shares and says so.

### terrace_row
- Joined dwellings rose from 19.2% of occupied dwellings in 2018 to 27.9% in 2023; Albert-Eden and Maungakiekie-Tāmaki are at about two in five [nzl-3][nzl-5].
- Mostly two- and three-storey townhouses built since about 2015, with older rows of single-storey flats. Townhouses and apartments were 49% of national consents in 2023 [nzl-6].
- Materials are judgement: brick veneer, fibre-cement, plaster and metal; low-pitch gable or single-pitch roofs.

### apartment
- 14,697 dwellings in four- to six-storey buildings in 2023, and most of the country's dwellings in buildings of seven or more storeys, mainly in the Waitematā local board area [nzl-3].
- Concrete frames; precast, rendered or glazed walls; balconies. Apartment blocks of 1988–2004 share the plaster claddings of the houses of that time [nzl-35]. Shares are judgement.

### shop_commercial
- Character main streets: one and two storeys with parapets; plastered brick with some exposed brick and a few timber shops; corrugated iron roofs; timber shopfronts and verandahs [nzl-22].
- Shopping centres and retail sheds as elsewhere.

### office
- The largest office stock and most towers. Glass curtain wall and precast concrete; flat roofs. Shares are judgement.

### industrial and rural_farm
- No regional evidence; both copy the national pattern.

## nzl-wellington: Wellington

### detached_house
- **Share:** 73.0% of households in separate houses [nzl-4].
- **Timber:** the 1916 census remarked on Wellington's preference for wooden houses because of earthquakes [nzl-18]. Weatherboard cottages and villas with corrugated steel roofs fill the inner suburbs (Mount Victoria, Aro Valley, Thorndon, Newtown); see the photograph links [nzl-49][nzl-50].
- **Storeys:** two storeys are common on the steep, narrow sections. Eight of the ten new houses reported for Wellington City in 2023 had two or more storeys, and five of ten in Porirua [nzl-11]. The Hutt Valley, the Kapiti Coast and the Wairarapa are mostly single-storey.
- **State houses:** large estates in the Hutt Valley and Porirua from the 1940s and 1950s; the first workers' dwellings in Petone (1906) and Newtown [nzl-30][nzl-51].
- The wall and roof shares in the classes file are judgement: the national survey shares moved towards timber and steel. No age split for the region was found.

### terrace_row
- Joined dwellings are 26.6% of households in the region and about two in five in Wellington City, the highest of any territorial authority [nzl-3][nzl-4].
- Older joined houses and flats in the inner suburbs; newer townhouses of two and three storeys. Materials are judgement.

### apartment
- 4,098 dwellings in four- to six-storey buildings in 2023; taller blocks are in Wellington City [nzl-3].
- State flats set the type early: the Berhampore flats and the ten-storey Dixon Street flats (115 units) [nzl-30].

### shop_commercial and office
- Offices: government and commercial blocks in concrete and glass from the 1950s on, with older masonry buildings between them [nzl-29]. Shares are judgement.
- Shops: no regional evidence; copies the national pattern.

### industrial and rural_farm
- No regional evidence; both copy the national pattern.

## nzl-canterbury: Canterbury

### detached_house
- **Share:** 80.1% of households in separate houses [nzl-4].
- **Walls** (314 houses in greater Christchurch, surveyed after the earthquakes; single-storey houses): brick or block veneer 55%, weatherboard 30%, stucco 14%, plywood or fibre-cement sheet 4%, plaster on polystyrene 3%, other 3% [nzl-13]. Brick veneer is far more common than in the national surveys.
- **Roofs:** sheet steel 59%, heavy tiles 23%, metal tiles 16%, other 3%. Heavy tiles are 39% of roofs on houses of 1930–1959 and 7% on houses built since 2000 [nzl-13].
- **Form:** 72% single-storey; footprint up to 100 m² 20%, 101–150 m² 42%, larger 38% [nzl-13].
- **Older suburbs:** single-storey villas, timber bungalows, some brick bungalows and Art Deco houses [nzl-23][nzl-24]. Of about 100 houses built before 1900 and recorded during demolition, 79 were weatherboard, 15 brick and 3 stone; 63 had one storey [nzl-21].
- **Era:** 46.3% of homes built since 2000 (18.3% in the 2000s, 17.3% in the 2010s), the highest share in the country [nzl-3].
- **Rebuild:** brick lost share after 2011 and aerated concrete panel took some of it [nzl-12].
- **Roof colours (measured):** the Christchurch orthophoto palette is light grey #c4c7c7 (31%), mid grey #828686 (30%), grey #a2a2a2 (19%), dark grey #65696a (11%) and terracotta #af8777 (8%), for all buildings [nzl-2].

### terrace_row
- Joined dwellings are 19.1% of households. Christchurch City gained 10,605 joined dwellings between 2013 and 2023, the largest rise outside Auckland; Selwyn's nearly tripled [nzl-3][nzl-4].
- Mostly two-storey townhouses in the inner suburbs. Materials are judgement.

### apartment
- 774 dwellings in four- to six-storey buildings in 2023 [nzl-3]. Most tall buildings in central Christchurch were demolished after 2011 [nzl-37].

### shop_commercial and office
- Central Christchurch lost most of its masonry shop buildings and most of its high-rise offices in 2010–2011. The rebuilt centre is low and mid-rise [nzl-37].
- Materials of the rebuilt centre were not found in a source; the precast, glass and metal shares are judgement.
- Suburban and small-town shops follow the national pattern.

### industrial and rural_farm
- No regional evidence; both copy the national pattern.

## nzl-otago-southland: Otago and Southland

### detached_house
- **Share:** separate houses hold 82.4% of households in Otago and 89.2% in Southland [nzl-4].
- **Brick:** Heritage New Zealand describes Dunedin's historic housing as mostly brick, in villas of one and two storeys from the 1870s on [nzl-25]. One listed example is double brick with a slate roof (1882) [nzl-26]. Older Dunedin houses often have slate roofs [nzl-28].
- **Stone:** schist cottages and churches in Central Otago gold towns such as Arrowtown [nzl-39].
- **Era:** 23.2% of Otago's homes were built before 1950 [nzl-3]. Southland's share was not found.
- **State houses:** as elsewhere, for example Corstorphine in Dunedin [nzl-30][nzl-47].
- The shares in the classes file (brick 40%, weatherboard 30%, render 17%) are judgement. No survey gives them.

### terrace_row
- Dunedin has a few two-storey Victorian terraces in plastered brick with corrugated iron roofs. Heritage New Zealand calls terrace housing rare in New Zealand [nzl-27][nzl-46].
- Otherwise rows of flats and recent townhouses as in the national pattern.

### apartment
- Few. No source found for form or materials; the cells are empty.

### shop_commercial
- Victorian and Edwardian centres of two and three storeys in brick and stone. Cream Oamaru limestone, often with dark basalt ('bluestone'), marks Dunedin and Oamaru [nzl-28][nzl-29][nzl-33].
- Colours in the classes file (#e6dcc0 for the limestone, #5a5d60 for bluestone) are judgement from descriptions.

### office, industrial and rural_farm
- No regional evidence; all three copy the national pattern. Stone farm buildings in Central Otago are added by judgement.

## nzl-west-coast: West Coast

### detached_house
- **Share:** 87.7% of households in separate houses; joined dwellings are 8.9%, the lowest of any region [nzl-4].
- **Era:** 34.5% of homes built before 1950, the highest share in the country [nzl-3].
- **Size:** the smallest new homes, 120.3 m² on average in the year to January 2024 [nzl-3].
- **Measured:** at Franz Josef, simple gables (31.7%) outnumber hips (19.4%) and only 21.1% of roofs are complex [nzl-1].
- **Materials:** timber weatherboard and fibre-cement walls with corrugated steel roofs. This is judgement; no source gives shares.

### Other classes
- **terrace_row:** few; copies the national pattern.
- **apartment and office:** practically absent; the cells are empty.
- **shop_commercial:** small centres of one and two storeys. Hokitika's listed buildings date from 1895 to 1935 [nzl-40].
- **industrial and rural_farm:** no regional evidence; both copy the national pattern.

## Measured evidence from our own sites

Roof forms from roofer's plane counts ([buildings catalogue](../../catalogue/buildings.md), sections 2 and 8) [nzl-1]. All buildings of a site are counted together, not by class.

| Site | Region | LoD2.2 buildings | flat | stepped flat | shed | gable | hip | pyramid | complex |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Auckland | `nzl-auckland` | 48,897 | 6.8% | 1.5% | 1.8% | 8.9% | 10.1% | 4.4% | 66.6% |
| Northland rural | `nzl-provincial-north` | 232 | 16.8% | 4.3% | 11.2% | 33.6% | 18.5% | 6.5% | 9.1% |
| Kaiapoi | `nzl-canterbury` | 4,402 | 13.8% | 2.0% | 3.2% | 22.2% | 16.9% | 3.2% | 38.7% |
| Christchurch | `nzl-canterbury` | 21,041 | 10.4% | 1.4% | 2.1% | 14.8% | 14.2% | 4.3% | 52.7% |
| Franz Josef | `nzl-west-coast` | 625 | 13.6% | 2.9% | 6.6% | 31.7% | 19.4% | 4.8% | 21.1% |

How to read it:

- **These are plane counts, not roof types.** Five planes or more count as complex, so most real hip and gable houses with a porch, a garage or a lean-to are complex. A gable with a lean-to counts as hip.
- **Each row is one site, not its region.**
- **What it supports:** among simple roofs, gables and hips are about even in the cities (Auckland 8.9% and 10.1%, Christchurch 14.8% and 14.2%), and gables lead in small towns and the country (Kaiapoi, Franz Josef, Northland rural). The classes file follows this.
- **Where the numbers are used directly:** only in the `rural_farm` row of `nzl-provincial-north` (Northland rural, with flat and stepped flat added together). Elsewhere the roof-form cells are judgement guided by this table.
- **Roof colours:** the Christchurch palette is measured in the orthophoto [nzl-2] and is used for `nzl-canterbury` houses. No other NZ site has a fitted palette yet.
- **Porirua** (`nzl-wellington`) is built but is not in the catalogue tables, so it adds nothing here yet.
- **No built site** lies in `nzl-otago-southland`.

## Sources

The full list, with licences and dates, is in [`tables/NZL-sources.csv`](tables/NZL-sources.csv): 53 entries.

- **Our products (2):** the buildings catalogue [nzl-1] and the Canterbury style's measured roof palette [nzl-2].
- **Official statistics (3) and a commentary:** Stats NZ's housing report of 2025 [nzl-3]; the 2023 Census dwelling-type table by region [nzl-4]; Auckland Council's census report [nzl-5]; a census commentary [nzl-6].
- **BRANZ surveys (11):** the house stock in 2010–11, 2018–19 and 2005 [nzl-7] to [nzl-10]; new houses [nzl-11][nzl-12]; Christchurch houses after the earthquakes [nzl-13]; new non-residential buildings [nzl-14] to [nzl-17]. BRANZ is the national building research body, not a statistics office; its stock surveys are weighted samples of 494 to 832 houses.
- **Other literature (23):** census history of materials [nzl-18]; house typologies [nzl-19][nzl-20]; Christchurch houses in 1900 [nzl-21]; council character statements and guides [nzl-22] to [nzl-24]; Heritage New Zealand list entries [nzl-25] to [nzl-27]; Dunedin building stones [nzl-28]; Wikipedia articles [nzl-29] to [nzl-40].
- **Photographs, as reference links only (13):** five Wikimedia Commons categories [nzl-41] to [nzl-45] and eight files [nzl-46] to [nzl-53]. Their page text, author and licence were read. **The images themselves were not viewed and no colour was read from them.** Nothing was copied or downloaded into the repository.

## Gaps

What is not known, and what failed:

- **No regional statistics on wall or roof materials.** The census stopped asking in 1981. The BRANZ surveys report only national shares; valuation records hold wall and roof materials by property but were not available. Outside greater Christchurch, every regional material share is judgement.
- **Roof forms are not measured as types.** No survey counts hip against gable. Our sites give plane counts only.
- **Colours are judgement**, except Christchurch roofs. No photograph was viewed: Wikimedia Commons refused API requests from the workstation (HTTP 429), so only page text was read through the fetch tool.
- **Terraces, apartments, shops and offices have no material statistics at all.** BRANZ's new-dwelling survey covers detached houses only, and its non-residential survey is not split into shops, offices and industry. Those rows are judgement and low confidence.
- **Stock share is empty in every row.** The census counts dwellings, not buildings, and no source counts buildings by class.
- **Wellington:** the council's character-area design guides and its heritage site returned HTTP 403, so the timber and two-storey character rests on the census history, BRANZ's storey counts for new houses (10 returns) and photograph page text.
- **Otago and Southland:** Dunedin City Council's thematic history of housing returned HTTP 403. No source was found for Southland or for Queenstown; the region may need a split between Dunedin and Southland, and Queenstown Lakes and Central Otago.
- **West Coast:** no description of materials was found; the Reefton and Hokitika articles say nothing on them.
- **Te Ara and BRANZ's Renovate site** (house eras, materials) returned HTTP 403 and are not cited.
- **Christchurch character guides:** only the Beckenham Loop guide was read. The rebuilt centre's materials were not found in a source.
- **Eras by region:** only Canterbury, Tasman, Auckland, West Coast, Gisborne and Otago are stated in the text of the Stats NZ report; the rest are in a chart that was not read.
- **Non-residential stock:** the BRANZ figures describe new buildings from 2009 to 2023. The share of older brick and fibre-cement factories is unknown.
- **Māori and Pacific building forms** (marae, churches) and civic buildings are outside the seven classes and are not covered.
- **Chatham Islands:** no evidence; placed in `nzl-provincial-north`.
- **Licences not checked** for the two journal articles [nzl-18][nzl-21] and stated from Stats NZ's general terms for [nzl-3].
