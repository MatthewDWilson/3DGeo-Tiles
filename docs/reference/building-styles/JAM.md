# Jamaica (JAM): ordinary building styles

Jamaica's ordinary building is a detached, single-storey house. The 2011 census counted 711,331 housing units: nine in ten are separate houses, seven in ten have walls of concrete block, and about a quarter are of wood or of wood with concrete. A household sample of the same year puts metal sheet ("zinc") on about two thirds of roofs and a concrete slab on about a quarter, up from well under a tenth in 1991. Wood is the main wall material only in the far west. Flats, shops, offices and sheds are few beside the houses and little is published about them: those classes below rest on a few sentences each.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/JAM-regions.csv`](tables/JAM-regions.csv), [`tables/JAM-classes.csv`](tables/JAM-classes.csv), [`tables/JAM-sources.csv`](tables/JAM-sources.csv). Source ids such as `jam-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `jam-country`: Jamaica | whole country | The block house and the board house occur in every parish; only their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **The west (Westmoreland, Hanover):** wood is the main wall material, 56% and 47% of housing units (jam-2). The 2025 hurricane flattened many board houses there (jam-15, jam-27).
- **The central plateau and south (Manchester, St Elizabeth, Clarendon, St Ann):** 77% to 88% concrete block. Mandeville has large suburban houses built by returning residents (jam-21).
- **Kingston, St Andrew and St Catherine:** 80% of the country's attached units, with the housing schemes of Portmore (jam-1, jam-19); all the tall buildings but one.
- **The north coast:** resort hotels, villas and townhouses at Montego Bay, Ocho Rios and Negril (jam-20, jam-25, jam-29).
- **Climate:** Kingston is tropical wet-and-dry (Aw/As) in the rain shadow of the Blue Mountains (jam-18); Montego Bay is tropical monsoon (Am, jam-20). No source read classes the wet north-east or the hills.

## National statistics

Housing units by material of the outer walls, census 2011 (jam-2). Group sums are the compiler's.

| Wall material | Jamaica | Share | Ten country parishes | Kingston, St Andrew, St Catherine, St James |
|---|---:|---:|---:|---:|
| Concrete and blocks | 499,659 | 70.2% | 66.4% | 75.0% |
| Wood | 128,711 | 18.1% | 21.3% | 14.1% |
| Wood and concrete | 59,595 | 8.4% | 8.8% | 7.9% |
| Nog | 7,381 | 1.0% | 1.4% | 0.6% |
| Stone and brick | 3,605 | 0.5% | 0.5% | 0.5% |
| Wood and brick | 2,839 | 0.4% | 0.3% | 0.5% |
| Other and not reported | 9,541 | 1.3% | 1.4% | 1.3% |
| **All** | **711,331** | **100%** | 391,406 | 319,925 |

Housing units by type, census 2011 (jam-1):

| Type | Units | Share |
|---|---:|---:|
| Separate house, detached | 642,650 | 90.3% |
| Attached unit | 53,753 | 7.6% |
| Part of a commercial building | 4,518 | 0.6% |
| Improvised unit | 4,595 | 0.6% |
| Other and not reported | 5,815 | 0.8% |

- **Roofs:** the census asked for roofing material (jam-4) but no roofing table is among those published (jam-3). A 2011 household sample of 5,960, not weighted, has metal sheet 67.3%, concrete 26.7%, tiles 0.5% and an unlabelled answer 4.5% (jam-5). A 1991 sample had metal 89%, concrete 7.2%, wood shingles 1.6% (jam-9).
- **Walls, other counts:** the 2011 sample has cement block 69.7% and reinforced concrete 6.3%, wood planks 8.4%, plywood 6.8% and reused wood 3.0% (jam-6). A 1997 sample had block and steel 58%, wood 25%, concrete nog 10% (jam-7): wood and nog are giving way to block.
- **Dwelling type, surveys:** separate houses were 80.6% of dwellings in 2009 and 78.9% in 2015 (jam-10); a 1997 sample had part of a house 15%, semi-detached 4.6%, town house 1.9%, apartment building 1.0% (jam-8). Surveys count dwellings; the census table counts housing units.
- **Who builds:** of 111,525 units added between 2001 and 2011, 43,905 came from the housing trust and large developers and the rest from private builders and the informal sector (jam-10). About 20% of people live in squatter settlements by a 2008 study (jam-10, jam-18).
- **Age and storeys:** no statistics were found. The `eras` cells are empty.

## `detached_house`

- **The block house:** 150 mm concrete block with reinforced stiffeners and belt beams, rendered; typically one storey, rectangular, detached. The roof is a timber frame at 20 to 30 degrees, usually a gable, covered in zinc or clay tile; concrete slabs are described for multi-storey buildings only (jam-11). The type spread after the 1907 earthquake.
- **Flat concrete roofs** are nonetheless on about a quarter of homes (jam-5) and are increasingly usual on new houses (jam-16).
- **The board house:** a timber frame clad in boards, raised off the ground, with fretwork on the better ones; nog (timber frame with masonry infill) is the older urban form (jam-12, jam-16, jam-22). Wood alone is 18% of housing units and wood with concrete another 8% (jam-2).
- **Hurricane Melissa** (October 2025) tore the roofs from about 120,000 structures and destroyed about 24,000 (jam-27), so part of the stock described by the 2011 census is being rebuilt.
- Hip against gable, colours, windows, verandas and eaves are judgement: no photograph was viewed.

## `terrace_row`

- The census counts 53,753 attached units and does not split them in the table read (jam-1). St Catherine has 22,903, St Andrew 16,117.
- Portmore was built as housing schemes by one contractor from the late 1960s; Greater Portmore added 10,000 units in 1991 (jam-19). No source read says how the units are joined or what they are made of.

## `apartment`

- Apartment buildings held about 1% of dwellings in a 1997 sample (jam-8). Strata developments of apartments and townhouses are growing, and a state programme built inner-city apartments in the 2000s (jam-10).
- Height: 12 storeys is the limit of the 2017 development order for Kingston and St Andrew; a 10-storey residence stands, and 20 storeys and more are asked for (jam-13, jam-14). A 28-storey residential tower was topped out near Montego Bay in 2025 (jam-17).

## `shop_commercial`

- Kingston's centre was rebuilt after 1907 in reinforced concrete of three storeys, under an 18 m limit (jam-18). Falmouth keeps commercial buildings of 1790 to 1840 (jam-22).
- Shops in downtown Kingston are painted in bright colours that show what is sold (jam-33, description only).
- Nothing read describes the ordinary shop, the covered pavement or the shopping plaza.

## `office`

- Downtown Kingston, its waterfront (rebuilt in the 1960s to 1980s) and New Kingston hold the offices (jam-18). The tallest building listed is a 60 m hotel (jam-30). Forms and materials are not described.

## `industrial`

- The port at Newport West and apparel factories in Kingston (jam-18); factories and a textile mill around Spanish Town (jam-23); free zones with garment and light manufacturing, and four alumina plants (jam-25). Nothing describes the sheds.

## `rural_farm`

- The row describes country dwellings. The census table has no urban and rural split, so the ten parishes without a large town stand for the countryside: two thirds block, a little over a quarter wood (table above).
- Sugar in nearly every parish, coffee in the hills, cattle, goats and pigs (jam-26). No source read describes farm buildings.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/JAM-sources.csv`](tables/JAM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| jam-1, jam-2 | S | STATIN, census 2011, tables 1.3 and 1.4 | Housing units by type and by wall material, by parish |
| jam-3, jam-4 | S | STATIN table index; census study description | What was asked and published |
| jam-5, jam-6 | S | Jamaica MICS 2011, roof and wall variables | Roof material; a second count of walls |
| jam-7 to jam-9 | S | Survey of Living Conditions 1997 and 1991 | Earlier walls, dwelling types and roofs |
| jam-10 | L | National Housing Policy, draft 2019 | Dwelling types, supply, squatting |
| jam-11 | L | World Housing Encyclopedia report 207 | The concrete block house |
| jam-12 to jam-17 | L | The Gleaner and Jamaica Observer, 2019-2026 | Timber houses, flat roofs, building heights |
| jam-18 to jam-29 | L | Wikipedia: Kingston, Portmore, Montego Bay, Mandeville, Falmouth, Spanish Town and others | Towns, climate, industry, hurricane damage |
| jam-30 | D | The Skyscraper Center, Kingston | Tallest building |
| jam-31 to jam-35 | Ph | Commons: two categories, three photographs | Reference only |

- **Photographs:** no image was viewed. The tool used returns a page's text, so only category lists and description pages were read. Colours in the tables are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or saved.

## Gaps

- **Everything visual:** colours, hip against gable, windows, verandas and eaves rest on no source.
- **Roofs** rest on an unweighted sample; the census roofing table was not found. **No statistics** on storeys, building age or any non-residential class.
- **Attached units** are one census number: rows, pairs, townhouses and flats are not separated.
- **The 2022 census** housing tables were not found; the stock has changed since 2011, most of all in the hurricane-hit west.
- **Fetches that failed** (not cited):
  - The census housing volume and general report on the census site (404); the same two tables on the statistics office's newer site (503); the regional statistics portal's copy of the housing volume (certificate error).
  - A study of the informal building sector (403); the squatter management policy (expired certificate); the regional construction-practices page of a global risk model (404); a travel guide's architecture page (403).
  - A housing sector plan and the census questionnaire: the files opened but no usable text could be read from them.
