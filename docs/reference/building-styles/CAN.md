# Canada (CAN)

Compiled 2026-12-23 by desk research. Method and vocabulary: [README.md](README.md).
Tables: [tables/CAN-regions.csv](tables/CAN-regions.csv), [tables/CAN-classes.csv](tables/CAN-classes.csv), [tables/CAN-sources.csv](tables/CAN-sources.csv).
Source ids such as `can-8` refer to rows of the sources table.

## Summary

Canada's ordinary buildings are mostly wood-framed houses of one or two storeys with pitched roofs covered in asphalt shingles. Just over half of all dwellings are single-detached houses (52.6% in 2021, `can-1`). What changes from region to region is the wall finish and the share of attached and stacked housing. The Atlantic provinces are timber, clad in clapboard, shingle and now vinyl, with painted colour on the coast. Quebec's towns are built of flat-roofed brick plexes with outside stairs and balconies. Ontario builds in brick in every era and has the country's largest stock of apartment towers. The Prairies are wood frame finished in stucco or siding, on a railway grid, with grain elevators in the country. The British Columbia coast is stucco and wood siding with low-pitched roofs, and glass residential towers in Vancouver. The North is small, plain housing raised on piles. Shops, offices and industrial buildings differ little between regions. Statistics cover dwelling types only. Materials, colours and proportions come from literature and judgement, and there is no measured evidence from our own products.

## How to read this page

- **Dwellings, not buildings.** The census counts occupied private dwellings by structural type (`can-1`). A tower with 200 flats counts 200 times; a house counts once. The share of *buildings* that are houses is therefore higher than the dwelling shares below.
- **`stock_share` is empty** in every row. No count of buildings by class was found for any region.
- **`eras` is empty** in every row. The census period-of-construction tables could not be opened (see Gaps).
- **Shares of forms and materials are the compiler's judgement** unless the note of the row says otherwise. They are informed by the literature cited in the row.
- **Colours are judgement.** Hex values were chosen from written descriptions (red and buff brick, white stucco, grey shingles, "CPR red" elevators). None was sampled from a photograph. Treat them as placeholders.
- **1½ storeys** is recorded as a range of 1–2.

## National background

### Dwelling types by region, 2021

Shares of occupied private dwellings, aggregated to the regions of this page from the provincial counts of `can-1`.

| Region | Dwellings | Single-detached | Semi-detached | Row | Flat in duplex | Apartment, under 5 storeys | Apartment, 5+ storeys | Movable |
|---|---|---|---|---|---|---|---|---|
| Atlantic | 1,053,695 | 67.1% | 4.5% | 3.3% | 5.3% | 13.2% | 3.2% | 3.2% |
| Quebec | 3,749,035 | 44.6% | 5.3% | 2.6% | 7.2% | 33.2% | 6.0% | 0.6% |
| Ontario | 5,491,200 | 53.6% | 5.5% | 9.2% | 3.3% | 10.0% | 17.9% | 0.3% |
| Prairies | 2,600,855 | 63.8% | 5.0% | 6.4% | 2.4% | 14.8% | 5.0% | 2.5% |
| British Columbia | 2,041,835 | 42.4% | 3.1% | 8.3% | 12.2% | 20.4% | 10.9% | 2.5% |
| The North | 42,315 | 54.9% | 7.8% | 14.0% | 3.0% | 13.8% | 1.1% | 4.9% |
| **Canada** | 14,978,940 | 52.6% | 5.0% | 6.5% | 5.5% | 18.3% | 10.7% | 1.3% |

"Other single-attached house" (0.1–0.6%) is left out, so rows do not quite reach 100%.

What the table shows:

- Quebec has by far the most low-rise apartments. These are largely plexes.
- Ontario has the most high-rise apartments and the most row houses among the provinces.
- British Columbia has the fewest single-detached houses and the most flats in duplexes. In the census a house with a secondary suite counts as two duplex flats, so many of these look like detached houses from the street.
- The Atlantic provinces and the Prairies are the most detached.
- Nunavut alone has 30.4% row houses, the highest in the country.

### Things common to all regions

- **Structure.** Houses and low-rise apartments are wood-framed. Most dwellings in Canada have always been of wood (`can-8`).
- **Roof covering.** Asphalt shingles are the usual covering of pitched roofs. Canada produced about 39 million bundles in 2022 (`can-5`). No statistic gives the share of roofs by material. Flat roofs carry membranes.
- **Post-war houses look the same everywhere.** Wartime and veterans' houses of the 1940s are 1½ storeys with a steep gable roof and clapboard walls; some 38,000 were built by 1947 (`can-28`). Bungalows, ranch houses and split-levels followed (`can-9`). The Nova Scotia Archives remark that a ranch-house street there could be anywhere in Canada (`can-16`).
- **Recent growth is in apartments.** High-rise apartments were the fastest-growing dwelling type between 2016 and 2021, and multi-unit dwellings were 68.1% of units permitted since 2011 (`can-2`). An earlier rental apartment boom peaked in the 1960s (`can-3`).
- **Commercial and institutional buildings.** About 482,000 in 2014; Ontario held 35.6% and the Atlantic provinces 7.7% (`can-4`).
- **Shutters.** No evidence was found. Where shutters exist on post-war houses they are fixed decoration (`can-20`). The column is empty.

## Regions

| Region id | Units | Climate | Why it is distinct | Confidence |
|---|---|---|---|---|
| `can-atlantic` | CA-NL; CA-PE; CA-NS; CA-NB | Dfb, Dfc | Timber houses, gable roofs, clapboard, shingle and vinyl; painted colour on the coast; mansard timber rows in St. John's | low |
| `can-quebec` | CA-QC | Dfb, Dfc | Flat-roofed brick plexes with outside stairs and balconies; steep-roofed farmhouses with metal roofs; most low-rise apartments | medium |
| `can-ontario` | CA-ON | Dfb, Dfa, Dfc | Brick houses in every era; tall narrow brick houses in old towns; most apartment towers | medium |
| `can-prairies` | CA-MB; CA-SK; CA-AB | Dfb, BSk, Dfc | Wood frame in stucco or siding on a railway grid; grain elevators, false-front shops, gambrel barns | low |
| `can-british-columbia` | CA-BC | Cfb, Csb, Dfb, BSk, Dfc | Stucco and wood siding, low-pitched roofs; stucco low-rise condominiums; glass towers | medium |
| `can-north` | CA-YT; CA-NT; CA-NU | Dfc, ET | Small plain houses and multiplexes on piles; many attached dwellings; almost no farms | low |

Choices made:

- **Newfoundland stays with the Maritimes.** St. John's differs (mansard rows, brighter paint), but the evidence found is for one city only.
- **The three Prairie provinces are one region.** No evidence of a visible difference was found.
- **British Columbia is one region**, described from the south coast, where most buildings are. The interior is drier and colder and is closer to the Prairies.
- **Northern Ontario, northern Quebec and Labrador** stay with their provinces because regions follow ISO 3166-2 units. Nunavik (far northern Quebec) should use the North region.
- **Climate classes** are the compiler's reading of the Köppen–Geiger map, not taken from a cited source.

## Atlantic Canada (`can-atlantic`)

Newfoundland and Labrador, Prince Edward Island, Nova Scotia, New Brunswick. About 1.05 million dwellings, 72% of them detached or semi-detached.

### Detached house

- **Form.** Simple rectangular timber houses of 1½–2 storeys under a medium to steep gable roof. Windows sit close under the eaves, and a central upper window may break the eaves line (`can-8`). The early 19th-century type has a gable or hipped roof with returned eaves and a symmetrical front around a centre door (`can-15`). Cape Cod cottages are common in the Maritimes (`can-24`).
- **Post-war.** Bungalows and ranch houses as in the rest of Canada (`can-16`, `can-28`).
- **Materials.** Timber frame, clad in clapboard or wood shingles. Vinyl siding is judged to be the commonest finish today; this is judgement, not a statistic. Brick and stone are rare.
- **Colours.** White and pale neutrals inland; stronger blues, reds, yellows and greens on the coast. Judgement.
- **Windows.** Portrait, two or three per floor, symmetrical.
- **Evidence.** Literature for form; judgement for shares. Confidence low.

### Terrace or row house

- **St. John's.** After the fire of 1892 the centre was rebuilt in attached timber houses of three storeys with mansard roofs and hooded dormers (`can-23`). They are painted in strong, varied colours, promoted as "Jellybean Row" (`can-22`). A reference photograph of Gower Street is listed as `can-38`.
- **Halifax.** One district of 1918–1920 has rows of four and six houses in concrete block faced to look like stone (`can-37`).
- **Elsewhere.** Row houses are only 3% of dwellings. Recent townhouses are judged to be vinyl-clad with gable roofs.
- **Confidence** low.

### Apartment

- 13% of dwellings are in buildings under five storeys and 3% in taller ones, nearly all of the latter in Halifax (`can-1`).
- No source on their look was found. The row follows the wood-frame walk-up found across Canada. Judgement only.

### Shop or commercial

- National pattern. Old port towns keep timber, brick and stone shop buildings with dwellings above; Water Street in St. John's has stone and brick mercantile buildings of about 3½ storeys (`can-23`). Lunenburg is a timber town with painted shopfronts (`can-34`).

### Office

- National pattern, lower. Mid-rise in Halifax and St. John's. No source.

### Industrial

- National pattern. Coastal fish stores, stages and wharf sheds in timber are part of the look of outports but were not documented here.

### Rural or farm

- Timber barns with gable or gambrel roofs; farmhouses as the detached house above (`can-8`, `can-11`).

## Quebec (`can-quebec`)

About 3.75 million dwellings. Half are detached or semi-detached; a third are apartments in buildings under five storeys.

### Detached house

- **Traditional farmhouse.** One to 1½ storeys under a tall, steep gable or hipped roof, often with bellcast (upturned) eaves and dormers. Early survivors are stone; most rural houses were wood (`can-8`, `can-32`). Roofs were covered in sheet metal, and tin tiles in towns (`can-9`).
- **Post-war bungalow.** One storey over a basement, a two-slope roof of low pitch (under 30°) in asphalt shingles with a wide overhang. Walls are brick, stone, artificial masonry, or siding in wood, aluminium or plastic. Many openings of varied size (`can-14`).
- **Materials today.** Brick first, then vinyl; stone and aluminium siding follow. Shares are judgement.
- **Roofs.** Asphalt shingle, with a visible minority of sheet-metal roofs on older houses. The 14% in the table is judgement.
- **Balconies.** Galleries and verandas are common on older houses and under bungalow overhangs.
- **Confidence** low.

### Terrace or row house

- **Town house of the old suburbs.** Two or three storeys, built to the pavement across the whole lot width, with party walls. Flat or low-pitched roof (under 15°). Brick front; side and rear walls often in board, asbestos-cement shingle or sheet metal. Windows align from floor to floor, usually with segmental arches (`can-13`).
- **Stone rows.** Montreal has three-storey grey stone rows with outside stairs (reference photograph `can-41`). The older Quebec town house is stone with parapet gables and chimneys (`can-8`).
- Most attached buildings in Quebec towns hold stacked flats and are described under apartment.
- **Confidence** low.

### Apartment

- **The plex** is the typical building. Two to four storeys of stacked flats, each with its own street door. Flat membrane roof behind a prominent cornice of sheet metal or wood. Brick walls. Stairs inside or outside, with wrought-iron railings; stacked balconies or galleries on the front. Rectangular sash or casement windows with lintels. The type replaced the false-front house from about 1910 (`can-12`).
- **Montreal.** Tens of thousands of outside staircases, often curved and in metal, are the city's signature (`can-25`, `can-8`).
- **Taller blocks.** Only 6% of dwellings are in buildings of five storeys or more. Concrete or brick slabs; no source on their look.
- **Balconies.** On most plexes (0.85, judgement).
- **Colours.** Red, dark red and orange-brown brick, grey limestone, buff brick. Judgement.
- **Confidence** medium for form, low for shares.

### Shop or commercial

- National pattern. Older main streets are flat-roofed brick with a cornice, shops below and flats above.

### Office

- National pattern. Montreal's main office towers date from the early 1960s (`can-25`).

### Industrial

- National pattern, with many surviving brick factories, mills and warehouses in Montreal (`can-25`).

### Rural or farm

- Barns are long and low, in tight boarded timber, often painted in bright colours, with ventilation cupolas on the ridge. Round and polygonal barns are more common here than elsewhere (`can-11`).

## Ontario (`can-ontario`)

About 5.49 million dwellings, the largest region. 59% detached or semi-detached, 9% row houses, 18% in buildings of five storeys or more.

### Detached house

- **Brick.** Most houses of every era in Toronto are brick (`can-29`). Ottawa's older districts are red brick, two to three storeys (`can-30`). Brick became popular in the second half of the 19th century, chiefly in Ontario (`can-8`).
- **Victorian town house.** Bay-and-gable: 2½ storeys, tall and narrow (3.7–7.6 m), a bay window under a steep front gable, in red or buff ("white") brick, built 1860s–1890s, detached, semi-detached or in rows (`can-27`).
- **Ontario cottage.** 1½ storeys, symmetrical, with a small gable over the centre door; rural and small-town, 1820s to 1900 (`can-35`). A three-bay hipped-roof version also exists (`can-8`).
- **Post-war.** Single-storey ranch houses and bungalows (`can-30`), then two-storey houses with brick fronts.
- **Mixed walls.** Many recent houses have brick on the front and siding on the sides. The table gives one mix.
- **Colours.** Red-orange and brown brick, buff brick, with white and grey siding. Judgement.
- **Confidence** medium for brick being dominant; low for the shares.

### Terrace or row house

- Victorian brick rows in Toronto, as the bay-and-gable above (`can-27`), and Second Empire rows with mansard roofs (`can-8`).
- Post-1970 townhouses make up most of the 9% of dwellings. Brick-fronted, two to three storeys. Judgement.

### Apartment

- **Towers in the park.** Southern Ontario has 1,925 apartment towers and 1,155 blocks of five to seven storeys built between 1945 and 1984, almost half a million flats (`can-6`). They are plain slabs faced in brick or concrete with repeated balconies (`can-29`, `can-30`).
- **Condominium towers** since the mid-1990s are glazed (`can-29`).
- **Low-rise.** 10% of dwellings; brick walk-ups of three to four storeys. Judgement.
- **Storeys.** The commonest building is still low; the range runs to 45 and above.

### Shop or commercial

- Toronto's main streets: brick buildings of two to five storeys on fronts under 12.5 m, built to the pavement, retail below and dwellings above (`can-29`). The 19th-century type is two to three storeys with a flat roof and cornice (`can-8`).
- Newer retail is single-storey big-box stores and malls (`can-30`).

### Office

- Glass and steel towers in Toronto. Ottawa's centre is mid-rise under a height limit, with plain government blocks of the 1960s and 1970s (`can-30`).

### Industrial

- Brick factories of the Victorian era near Toronto's harbour and railways (`can-29`). Otherwise single-storey warehouses (`can-30`).

### Rural or farm

- Timber barns, many on stone foundations, with gable or gambrel roofs; Pennsylvania, Dutch and English types (`can-11`).
- Farmhouses are brick, 1½–2 storeys, with gables (`can-8`).
- New farm buildings are clad and roofed in metal (`can-11`).

## Prairies (`can-prairies`)

Manitoba, Saskatchewan, Alberta. About 2.6 million dwellings, 69% detached or semi-detached.

### Detached house

- **Early.** Sod and log first houses, then wood-frame houses built from catalogue and pattern-book plans once the railway brought milled lumber (`can-18`, `can-24`).
- **Foursquare.** About 1907 to the 1920s: two storeys, a low-pitched hipped roof with dormers, a full-width front porch, walls in brick, clapboard or wood shingle (`can-17`).
- **Post-war.** In a Winnipeg subdivision of 1950: one, 1½ and two storeys; steep gable roofs, some low gable and hipped roofs with wide overhangs; asphalt shingles; frame walls in stucco with wood trim, often with horizontal siding on the upper part; picture windows; colours including white stucco, wine, coral, green and yellow (`can-19`).
- **Today.** Stucco and vinyl siding are judged about equal. No statistic.
- **Ukrainian settler houses** with white plastered walls and thatch were a regional type (`can-8`, `can-24`); few remain and they are not in the table.
- **Confidence** low.

### Terrace or row house

- 6% of dwellings, mostly in Alberta. No source on their look. Judgement only.

### Apartment

- 15% of dwellings in buildings under five storeys, 5% in taller ones (8% in Manitoba). No source on their look. The row describes a three- to four-storey wood-frame walk-up. Judgement only.

### Shop or commercial

- Small-town main streets have timber shops with a "boomtown" false front that hides a gable roof (`can-8`).
- City centres have brick blocks; Winnipeg's Exchange District keeps about 150 warehouses, banks and early tall buildings of 1881–1918 (`can-36`).

### Office

- National pattern. Early Winnipeg office buildings are faced in terracotta (`can-36`).

### Industrial

- **Grain elevators** are the regional landmark. Timber, 24 m or taller, with a gable roof and a gable-roofed cupola; painted "CPR red" until the late 1960s and in company colours after. There were 5,758 in 1933; most are gone, replaced by a few large concrete or steel terminals (`can-10`). Reference photograph: `can-39`; index: `can-43`.
- Otherwise national pattern.

### Rural or farm

- Gambrel-roofed timber barns are the Prairie type (`can-8`).
- Steel grain bins from the 1970s (`can-10`) and arched machine sheds; the `barrel` share in the table stands for these and is judgement.

## British Columbia (`can-british-columbia`)

About 2.04 million dwellings. Only 42% are single-detached; 12% are flats in duplexes and 31% are apartments.

### Detached house

- **Structure.** Wood frame, in local fir and cedar (`can-31`). Frame versions of Victorian styles, then Craftsman and California bungalows (`can-8`, `can-31`).
- **1935–1965.** 1½ storeys with the main floor well above grade, hipped asphalt roof, stucco with pebble or coloured-glass dash, wide lap siding on the basement, a large picture window (`can-20`).
- **1965–1985, Vancouver Special.** Two storeys on grade, a low-pitched front gable, brick or stone facing on the ground floor and stucco above, a shallow balcony with sliding doors across the front (`can-26`).
- **West Coast style.** Cedar siding and shed roofs (`can-9`).
- **Roofs.** Low pitches are common. Some cedar shingle and shake roofs remain; the 8% is judgement.
- **Colours.** Off-white, beige and grey stucco; stained or painted wood in browns, greys and greens. Judgement.
- **Confidence** low for shares.

### Terrace or row house

- 8% of dwellings. No source on their look. Wood-frame townhouses of two to three storeys. Judgement only.

### Apartment

- **Low-rise.** Three- and four-storey wood-frame buildings. In a CMHC survey of 46 such buildings on the coast, built 1985–1991, 60% of walls were stucco and the rest vinyl or wood siding; masonry was rare. Windows were aluminium, set almost flush. 39% of walls had no roof overhang, 31% up to 300 mm, 25% 301–600 mm. About half the walls had balconies or decks, and flat roofs with parapets were usual (`can-7`). The sample was chosen for the study and is not random, so it counts as literature.
- **After the "leaky condo" failures** (1985–2000), walls were rebuilt or built new as rainscreens, often in fibre-cement (`can-33`).
- **High-rise.** Slim concrete towers on podiums with large areas of glass (`can-31`). Condominiums are 23.6% of dwellings, the highest share in Canada (`can-2`).
- **Confidence** medium for the low-rise description.

### Shop or commercial

- National pattern. Shops fill the podiums of residential towers in Vancouver (`can-31`).

### Office

- National pattern, with more glass (`can-31`).

### Industrial

- National pattern. No regional source.

### Rural or farm

- National pattern. A hipped-gable barn is illustrated as a British Columbia example (`can-8`).

## The North (`can-north`)

Yukon, Northwest Territories, Nunavut. About 42,000 dwellings.

### Detached house

- Small rectangular houses. On permafrost they stand on piles with open air beneath, and forms are kept simple against wind and drifting snow (`can-21`).
- Two reference photographs from Iqaluit show houses on stilts painted green (`can-40`) and blue (title only, index `can-44`).
- No evidence was found for roof or wall materials. Those cells are empty.
- Movable dwellings are 8% of the stock in Yukon (`can-1`).

### Terrace or row house

- Row houses are 30% of dwellings in Nunavut and 11% in the Northwest Territories (`can-1`). These are duplexes and multiplexes built as public housing; five-plexes are a current type (`can-21`).
- No evidence on materials or colours.

### Apartment

- 14% of dwellings, almost all in buildings under five storeys (`can-1`). No evidence on their look.

### Shop or commercial, office, industrial

- No evidence found. Rows are present and empty.

### Rural or farm

- Almost no farm buildings. Row present and empty.

## Measured evidence from our own sites

- There is **none** for Canada.
- One site has been built in the country, Ottawa Rockcliffe (Ontario), but no roof-form table has been published for it.
- When one is published, it should replace the judgement shares in the `can-ontario` `detached_house` row, and that row can then be marked `measured`.

## Sources

All 45 sources are in [tables/CAN-sources.csv](tables/CAN-sources.csv) with URL, licence and access date. In short:

- **Statistics (5).** Census 2021 structural type of dwelling (`can-1`); The Daily on housing 2021 (`can-2`, `can-3`); Survey of Commercial and Institutional Energy Use 2014 (`can-4`); a Statistics Canada note on roofing (`can-5`).
- **Reports and surveys (2).** Tower Renewal Partnership on Ontario apartment towers (`can-6`); CMHC survey of coastal BC building envelopes (`can-7`).
- **Heritage guides and encyclopaedias (15).** Parks Canada's *The Buildings of Canada* (`can-8`); The Canadian Encyclopedia (`can-9` to `can-11`); Ville de Québec type sheets (`can-12` to `can-14`); Nova Scotia Archives (`can-15`, `can-16`); Edmonton Historical Board (`can-17`); Doors Open Alberta (`can-18`); Winnipeg Architecture Foundation (`can-19`); Vancouver Heritage Foundation (`can-20`); Polar Knowledge Canada (`can-21`); Newfoundland and Labrador Tourism (`can-22`).
- **Wikipedia articles (15).** `can-23` to `can-37`. Used as secondary literature where no better source was opened.
- **Photographs (4) and photo indexes (4).** Wikimedia Commons, `can-38` to `can-45`. Recorded with author and licence. Used as reference only; nothing was copied or downloaded into the repository.

No text or image was copied from any source.

## Gaps

### Fetches that failed

These were tried and are **not** cited.

- Statistics Canada interactive tables, the Census Profile and the census dataset index returned a security check or HTTP 403. **Period of construction by province was not obtained**, so `eras` is empty.
- Natural Resources Canada, Survey of Household Energy Use 2003 and 2015: the table pages returned an error or nothing. The index shows no cladding or roofing tables.
- Natural Resources Canada, Survey of Commercial and Institutional Energy Use 2014 tables (by year of construction and number of floors): the spreadsheet downloaded but could not be read with the tools at hand.
- The Canadian Encyclopedia, "Canadian Architecture: 1867–1914": the page returned navigation only.
- Atlas Obscura, Bloomberg and Medium articles on Montreal plexes and stairs: HTTP 403.
- French Wikipedia article on the plex: HTTP 404 at the address tried.
- Heritage Newfoundland and Labrador, "Newfoundland Folk Architecture": timed out. Outport house types (saltbox, flat-roofed two-storey house) are therefore missing from the Atlantic section.
- CBC feature on Inuit housing design: HTTP 403.
- McGill "Building Canada" pages by province: redirected to an archive catalogue.
- Wikimedia Commons search API: rate-limited after the first requests. Only four file pages and four category pages were opened. Several guessed category addresses returned HTTP 404.

### Things not found

- **No statistics on wall cladding or roofing by region.** Every material share is judgement. This is the largest weakness of the page.
- **No building counts by class**, so `stock_share` is empty.
- **No colour measurements.** All hex values are judgement from written descriptions.
- **Prairie and Atlantic apartments and row houses, and British Columbia row houses:** no source on their look.
- **The North:** almost everything beyond dwelling type. No evidence for materials, roofs or colours, or for any non-residential class.
- **Shops, offices and industrial buildings:** one national pattern, by judgement, copied to five regions with small changes.
- **Window-to-wall ratios, eaves, storey heights and footprints:** judgement in every row.
- **Mobile homes** (up to 8% of dwellings in Yukon) have no class and are not described.
- **Interior British Columbia and northern Ontario** are not described separately.
- **Aluminium siding** is recorded as `metal_cladding`, and exterior insulation finish systems as `render`.

### What would improve the page most

1. Roof-form and height tables from the Ottawa Rockcliffe product.
2. The census period-of-construction table by province, for `eras`.
3. A source on cladding market shares (CMHC or an industry survey).
4. A gentle, spaced pass over Wikimedia Commons street photographs for colours, ten or so per region.
5. Municipal heritage type sheets for Halifax, Winnipeg, Calgary and Whitehorse, like those of Ville de Québec.
