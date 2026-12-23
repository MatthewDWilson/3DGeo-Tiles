# Switzerland (CHE): ordinary building styles

**Status:** desk research by a software agent, 23 December 2026. A person has not checked it. Method: [README](README.md). Data: [`tables/CHE-regions.csv`](tables/CHE-regions.csv), [`tables/CHE-classes.csv`](tables/CHE-classes.csv), [`tables/CHE-sources.csv`](tables/CHE-sources.csv). Source ids such as `che-3` refer to the sources file.

## Summary

Switzerland has about 1.8 million buildings with residential use. 57% are single-family houses, 28% are multi-family houses and 15% are mixed-use buildings (`che-1`, `che-2`). Most ordinary buildings are rendered masonry under a pitched roof, with two or three storeys. The look changes with the old farmhouse landscapes: timber post and half-timber in the Mittelland, rendered limestone in the Jura, squared-log building in the Pre-Alps and the Valais, masonry houses with small deep windows in the Engadine, and stone and render of Lombard character in Ticino (`che-4`). This page uses seven regions. Storeys and building periods come from the federal buildings and dwellings statistics (GWS) by canton and are solid. Roof forms, materials and colours are not recorded in any Swiss statistic found here, so those shares are the compiler's judgement, guided by literature. Our one built site, Zurich, gives measured roof colours only.

**What is measured, what is statistics, what is judgement:**

| Property | Basis | Where |
|---|---|---|
| Building category, storeys, building period | **statistics**: GWS 2025 by canton (`che-2`, `che-3`) | every region, residential classes only |
| Roof colour | **measured** for one site (Zurich, `che-55`) | one city, all building types together |
| Roof form | not measured: 97.3% of Zurich buildings are official swissBUILDINGS3D models, so there is no roofer roof-form table | – |
| Flat against pitched roofs | **literature**: national roof areas (`che-33`) | whole country, by area, not by region or class |
| Roof and wall materials, wall colours, windows, shutters, balconies, eaves | **literature** for the types, **judgement** for every share | every region |
| Shops, offices, industrial buildings | **judgement**; no statistics on non-residential buildings were found | national pattern only |

## Regions

| Region | Cantons | Share of Swiss buildings with residential use | Why it is distinct |
|---|---|---:|---|
| `che-mittelland` | ZH, BE, LU, ZG, FR, SO, BS, BL, SH, SG, AG, TG | 64% | Rendered masonry under clay-tile gables; large hipped or half-timbered farmhouses. The national pattern. |
| `che-jura` | NE, JU | 3% | Old rendered limestone stock; wide low stone farmhouses; grid-planned watchmaking towns. |
| `che-romandie` | GE, VD | 10% | Taller, denser urban blocks; stone and render farm and wine villages. |
| `che-prealps` | UR, SZ, OW, NW, GL, AR, AI | 5% | Squared-log houses, gable fronts, pent roofs over window rows, Appenzell panelled and shingled fronts. |
| `che-valais` | VS | 7% | Dark larch log houses and raised granaries, stone-slab roofs, chalet resorts; rendered blocks on the valley floor. |
| `che-graubunden` | GR | 4% | Thick-walled rendered Engadine houses with sgraffito; Walser log houses; metal and fibre-cement roofs. |
| `che-ticino` | TI | 6% | Lombard character: render and low tile roofs by the lakes, stone villages and stone-slab roofs in the valleys. |

Notes on the boundaries:

- **Every canton is in exactly one region.** The real boundary between lowland and Alpine building runs through cantons, not along them.
- **Cut cantons, listed with the region that holds most of their buildings:**
  - Bern is in `che-mittelland`. The Bernese Oberland (Grindelwald, Simmental, Saanenland) is chalet country and looks like `che-prealps`. The Bernese Jura looks like `che-jura`.
  - Lucerne (Entlebuch), St. Gallen (Toggenburg, Sarganserland) and Fribourg (Gruyère) are in `che-mittelland`; their uplands look like `che-prealps`.
  - Vaud is in `che-romandie`. The Vaud Alps (Pays-d'Enhaut, Ormonts) are chalet country; the Vaud Jura looks like `che-jura`.
  - Basel-Landschaft and Solothurn are in `che-mittelland`; their Jura villages look like `che-jura`.
  - Graubünden's Italian-speaking valleys (Mesolcina, Bregaglia, Poschiavo) are close to `che-ticino`.
- **A style pack should not follow canton lines here.** A rule on altitude or on the old house landscape would fit better. That is outside this survey's method.
- **Check against a second source:** the Ballenberg open-air museum arranges its houses in 13 zones (`che-8`). Jura, Ticino, Valais and Grisons match regions here. Its Central, Bernese and East Midlands and Western Switzerland zones differ in the farmhouse only, so they are merged in `che-mittelland` (with Geneva and Vaud kept apart for their towns). Its Central Switzerland, Eastern Switzerland and Bernese Oberland zones make up `che-prealps`.
- **Climate classes** in the regions file are the compiler's judgement; no climate source was read.
- **Confidence in the split:** medium for five regions. Low for `che-jura` and `che-romandie`: the evidence for treating them apart from the Mittelland is the building statistics and the farmhouse literature, not a study of the street-level look.

## Statistics by region

Buildings with residential use, 31 December 2025 (Vaud: 2024, because the 2025 cantonal figures were not published in the dataflow). Computed from `che-3`; national figures agree with table `che-2`.

**Category** (share of buildings with residential use):

| Region | Buildings | Single-family | Multi-family | Residential with secondary use | Partly residential |
|---|---:|---:|---:|---:|---:|
| `che-mittelland` | 1,156,976 | 56% | 28% | 12% | 4% |
| `che-jura` | 55,599 | 55% | 26% | 13% | 6% |
| `che-romandie` | 184,370 | 56% | 27% | 13% | 4% |
| `che-prealps` | 96,691 | 52% | 31% | 12% | 6% |
| `che-valais` | 121,551 | 62% | 29% | 5% | 4% |
| `che-graubunden` | 75,586 | 50% | 32% | 10% | 7% |
| `che-ticino` | 114,980 | 67% | 26% | 5% | 2% |
| Switzerland | 1,806,308 | 57% | 28% | 11% | 4% |

**Building period** (all buildings with residential use):

| Region | Before 1919 | 1919–1945 | 1946–1980 | 1981–2000 | 2001–2025 |
|---|---:|---:|---:|---:|---:|
| `che-mittelland` | 18% | 10% | 30% | 22% | 20% |
| `che-jura` | 30% | 8% | 30% | 17% | 16% |
| `che-romandie` | 23% | 9% | 28% | 19% | 21% |
| `che-prealps` | 25% | 7% | 27% | 22% | 19% |
| `che-valais` | 16% | 7% | 32% | 23% | 23% |
| `che-graubunden` | 29% | 7% | 28% | 20% | 16% |
| `che-ticino` | 10% | 24% | 37% | 15% | 14% |
| Switzerland | 19% | 10% | 30% | 21% | 19% |

**Storeys** (all buildings with residential use):

| Region | 1 | 2 | 3 | 4 | 5 or more |
|---|---:|---:|---:|---:|---:|
| `che-mittelland` | 6% | 46% | 32% | 10% | 7% |
| `che-jura` | 7% | 45% | 31% | 10% | 7% |
| `che-romandie` | 8% | 43% | 31% | 7% | 10% |
| `che-prealps` | 5% | 41% | 37% | 13% | 5% |
| `che-valais` | 10% | 50% | 28% | 7% | 5% |
| `che-graubunden` | 13% | 42% | 32% | 10% | 4% |
| `che-ticino` | 12% | 55% | 24% | 5% | 4% |
| Switzerland | 7% | 45% | 31% | 10% | 7% |

What the statistics show:

- **Cities stand out more than regions.** Basel-Stadt has 34% of its buildings at five storeys or more, Geneva 20%, Zurich canton 15%; no other canton exceeds 12%.
- **Old stock:** Appenzell Ausserrhoden (45% before 1919), Appenzell Innerrhoden (39%), Glarus (37%), Neuchâtel (33%), Graubünden (29%). Basel-Stadt has 55% before 1946.
- **Ticino is odd:** only 10% before 1919 but 24% in 1919–1945, against 10% nationally. This may be a register convention for undated old houses, not a real building boom. It is not checked.
- **Limits:**
  - GWS covers only buildings with residential use. Sheds, offices, factories, barns and shops without dwellings are not counted. A press article of the Federal Office of Energy gives 2.3 million buildings in all (`che-42`), so roughly a fifth of buildings are outside these tables.
  - GWS does not separate detached houses from row houses, and records no roof form, roof material or wall material.
  - For that reason `stock_share` is left empty in the classes file. The GWS shares are in each row's note.

## National evidence on roofs

- **Flat against pitched, by area** (`che-33`, from the sonnendach.ch roof model, roofs suitable for solar only, flat meaning 10° or less):
  - pitched roofs 294 km², flat roofs 147 km²: one third of suitable roof area is flat;
  - about 3.48 million pitched roof faces of 20 m² or more against 0.57 million flat faces of 50 m² or more;
  - the largest flat roofs (over 300 m²) are mainly industrial; pitched faces of 50–150 m² (houses and small blocks) are the biggest group.
- **Reading for this survey:** flat roofs are a minority of buildings but a large share of roof area. They concentrate in industry, offices, retail and apartment blocks since about 1960. The class rows turn this into shares by judgement (houses about 12% flat, apartment blocks about 38%, industry about 60% in the Mittelland).
- **Roof coverings:** no national statistic was found. The literature agrees on the direction: shingle and thatch gave way to clay tile in the lowlands from the 16th century, thatch going last in the 19th (`che-4`); in the Alps stone slab and shingle gave way to tinplate, clay tile and fibre-cement slate (`che-34`, `che-22`). A Bernese cantonal guide for rural building names clay tile, fibre-cement sheets, wood shingle and fine-profiled metal sheet as the fitting coverings, in matt dark browns (`che-35`).

## Measured evidence: Zurich

One built site lies in Switzerland, in `che-mittelland` (`che-55`; [buildings catalogue](../../catalogue/buildings.md), sections 4, 5 and 8).

- **Product:** Zurich, `6b2faef0716767a3`, version 0.21.0, style `switzerland@0.4.0`; 5,121 buildings.
- **Geometry:** 97.3% of the buildings are the official swissBUILDINGS3D 3.0 models. Only 1.5% were reconstructed by roofer. So there is **no measured roof-form table** for Switzerland.
- **Use and storeys:** from the federal building register (GWR), not measured by us.
- **Roof colour: measured** in the SWISSIMAGE orthophoto. The style's fallback palette is fitted to those measurements (2,027 sampled roofs, after the catalogue's toning of lightness × 0.6 and saturation × 1.2):

  | Colour | Weight |
  |---|---:|
  | `#706a63` | 0.37 |
  | `#857e76` | 0.29 |
  | `#56514d` | 0.14 |
  | `#262527` | 0.11 |
  | `#a4a3a4` | 0.10 |

- **What it says:** seen from above, inner Zurich's roofs are grey-brown, not tile red. Aged dark clay tile, gravel, green roofs and metal all fall in this range, and the toning darkens them. The palette mixes every building type of one inner-city area.
- **How it is used here:** the greys of the `che-mittelland` apartment row follow it. The red-browns given for houses and farms are judgement and are **not** supported by this measurement. Nothing is measured for facades, or for any other region.

## che-mittelland: Mittelland, Basel and the northern lowlands

Cantons ZH, BE, LU, ZG, FR, SO, BS, BL, SH, SG, AG, TG. The plateau between Jura and Alps with all the large German-speaking cities. It holds 64% of the country's residential buildings, so it is also the national pattern.

- **Detached house**
  - Two storeys under a gable roof (62% of single-family houses have two storeys, 27% three). Hipped and half-hipped roofs on interwar houses and villas; flat roofs on some houses since about 2000.
  - Rendered masonry in white, cream and pale grey; timber cladding on a minority and on newer timber-frame houses.
  - Clay tile dominates, with concrete tile and fibre-cement slate.
  - Windows are moderate, with hinged shutters on older houses and roller blinds or slatted blinds on newer ones; nearly every house has one or the other.
  - Eras: a fifth before 1946, a third 1946–1980, nearly half since 1981.
- **Terrace and row house**
  - Not counted apart in the register. Literature names interwar terraces built for sale in Basel and Winterthur and cooperative rows (`che-7`), and the Flarz of the Zurich Oberland, a row of joined cottages with long window bands for home weavers (`che-4`, `che-26`).
  - Two storeys, gable roof along the row, rendered. Post-war estates mix rows with blocks: the Tscharnergut in Bern has nine row houses beside its towers (`che-29`).
- **Apartment**
  - Before 1946 (28%): street-lining blocks of three to five storeys with pitched tile roofs; block-edge building appeared around 1900 (`che-6`).
  - 1946–1980 (32%): the standard post-war block with two or three flats per landing (`che-6`), three or four storeys, low gable roof at first, flat roofs and prefabricated concrete panels in the 1960s and 1970s. Large estates on the city edges: Tscharnergut, Bern, 1958–1965, with 20-storey point towers, 8-storey slabs and 4-storey blocks, partly in prefabricated sandwich concrete elements (`che-29`); Göhner panel estates around Zurich (`che-31`).
  - Since 1981 (40%): rendered external insulation, balconies on every flat, mostly flat roofs since 2000 by judgement.
  - Storeys: three is commonest (40% of multi-family houses), 23% four, 15% five or more.
- **Shop and commercial**
  - Ground-floor shops in old-town and street buildings, which the register counts as residential buildings with secondary use; 60% of those were built before 1946.
  - Bern's old town is an example of what the roofs look like: plain clay tiles (beaver-tail) are required, with sandstone dormer fronts on the grander houses (`che-37`).
  - Retail sheds and shopping centres at the edges: flat roofs, metal and glass. Judgement only.
- **Office**
  - Mid-rise, flat-roofed, with stone, concrete or glass fronts. Few towers: about ten buildings of 100 m or more in the whole country, mostly in Zurich and Basel; the tallest is 205 m in Basel (`che-32`). Judgement only for shares.
- **Industrial**
  - Flat-roofed sheds with metal or concrete walls; older factories with sawtooth roofs. Judgement only, apart from the roof-area finding above.
- **Rural and farm**
  - Multi-purpose farmhouses: dwelling, threshing floor and byre under one roof, common since the 15th century (`che-4`).
  - Bern, Fribourg, central Aargau: timber post-and-plank building held on into the 19th century; very large hipped or half-hipped roofs. A Bernese example is about 20 m long. Around it stand the Stöckli (house of the retired generation), granaries and barns (`che-4`, `che-11`). Fribourg farmhouses follow the Bernese form (`che-12`).
  - North-east (Zurich, Thurgau, Schaffhausen): half-timber (Riegel) shaped the villages of the 18th and 19th centuries (`che-13`).
  - North and west: rendered stone replaced timber from the 16th century (`che-4`).
  - Roofs: steep tile roofs replaced low shingle roofs from the 16th century; thatch lasted in Aargau until fire insurance ended it in the 19th century (`che-4`, `che-10`). Today clay tile, with fibre cement and metal sheet on farm buildings (`che-35`).

## che-jura: Jura arc

Cantons NE, JU. Limestone ridges and high plateaux at 700–1,100 m, with long winters.

- **Detached house:** as the national pattern, rendered, with more old stock (24% before 1946). No regional evidence on materials; no colours given.
- **Terrace and row house:** no evidence. The towns are built of blocks, not terraces.
- **Apartment**
  - The oldest apartment stock in the country: 37% of multi-family houses date from before 1919 and 47% from before 1946.
  - La Chaux-de-Fonds, at about 1,000 m, was laid out on a grid after the fire of 1794 and is, with Le Locle, a World Heritage site since 2009 (`che-27`). HLS notes that in small towns such as Le Locle the multi-family house grew out of the farmhouse, with one flat per floor (`che-6`).
  - Three to five storeys, rendered, pitched tile roofs, plain regular windows. Shares are judgement.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm**
  - Stone multi-purpose farmhouses under one wide roof, standing alone or in loose villages (`che-9`).
  - Neuchâtel Jura: the gable-front farm of the 16th to 18th century, ridge at right angles to the slope, with a moderate pitch that keeps a deep layer of snow as insulation and feeds the cistern. Later farms turned the ridge and grew to about 30 m by 15 m. Fibre cement was replacing tile by 1971 (`che-41`).

## che-romandie: Lake Geneva and Vaud

Cantons GE, VD. Geneva, Lausanne and the towns of the lake shore, with farm and wine country behind.

- **Detached house:** two storeys (56%) or three (32%), rendered, tile roof. A larger share of hipped roofs than in German Switzerland is the compiler's judgement, without a source.
- **Terrace and row house:** HLS says that in Romandie, as in Zurich, public and cooperative builders chose rented flats over houses (`che-7`). No evidence on the look of row houses.
- **Apartment**
  - The tallest stock in the country: 8% of multi-family houses have seven storeys or more, against 3% nationally. In canton Geneva a fifth of all residential buildings have five storeys or more.
  - Geneva was early with hygienic, two-sided flats (competition of 1903) (`che-6`).
  - Large estates: Le Lignon, Geneva, 1963–1971: 2,780 flats in one 15-storey building 1,065 m long, with towers of 26 and 30 floors (`che-30`).
  - Flat roofs on the post-war stock, mansard and pitched roofs on the 19th-century blocks; shares are judgement.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm:** stone is commoner in the Geneva countryside and south-west Vaud; timber towards Fribourg; large multi-purpose farmhouses with separate granaries and oven houses (`che-12`).

## che-prealps: Central and north-eastern Pre-Alps

Cantons UR, SZ, OW, NW, GL, AR, AI. Dairy country of scattered farms and small valley towns. By look it continues west into the Bernese Oberland and Gruyère and east into Toggenburg.

- **Detached house**
  - Older houses are squared-log buildings with the gable to the valley. Small pent roofs (Klebdächer) over the rows of windows appeared in the 16th century; high steep gables spread in the 18th (`che-14`, `che-4`).
  - Appenzell: log walls behind a panelled front with continuous bands of windows, the weather side clad in small round shingles; once often red, later a contrasting paint, white on merchants' houses (`che-23`).
  - Newer houses are rendered masonry or timber-clad, still gabled. A quarter of the houses predate 1919.
  - Chalet rules in the neighbouring Bernese Oberland show the type that resorts enforce: gable roof of 20–26°, overhang of at least 1.6 m at the gable and 1.2 m at the eaves, no flat or shed roofs, no shiny metal (`che-36`). Several resorts allow only chalets (`che-21`).
- **Terrace and row house:** no evidence; rare by judgement.
- **Apartment:** low: 45% of multi-family houses have three storeys and only 10% have five or more. Rendered or timber-clad, gable roofs, balconies. Shares are judgement.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm**
  - House, barn and granary usually stand apart in central Switzerland (`che-14`); in Appenzell the barn is attached at right angles (`che-23`).
  - Roof history in Appenzell: low shingle roofs weighted with stones (ridge angle about 130°), steeper from about 1600, about 90° by the mid-17th century, then nailed shingle and tile (`che-23`).
  - Today's coverings (tile, fibre cement, metal sheet) are judgement.

## che-valais: Valais

Canton VS. The Rhône valley and its side valleys, from 400 m to resort villages above 1,500 m.

- **Detached house**
  - Side valleys and resorts: a timber upper part on a rendered masonry base, low gable roof, wide eaves, balconies. Old log houses are of squared larch about 16 cm thick that weathers from pale to black in the sun (`che-22`).
  - French-speaking lower Valais has more stone houses; German-speaking upper Valais is log-built (`che-4`). Squared-log building dominates and half-timber is almost absent (`che-18`).
  - Valley floor: rendered masonry houses as in the national pattern.
  - Houses are low: 13% have one storey and 63% two.
- **Terrace and row house:** no evidence; rare by judgement.
- **Apartment**
  - 37% of multi-family houses date from 1946–1980, the resort and valley-town boom years.
  - Two kinds by judgement: rendered flat-roofed blocks in Sion, Martigny, Visp and Brig, and chalet-style blocks with timber cladding and full-width balconies in resorts.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm**
  - Small separate log buildings. The raccard or Stadel is a raised granary on posts about 50 cm high, each capped by a stone disc that overhangs 20–30 cm to stop rodents (`che-25`, `che-22`).
  - Large multi-purpose houses in the Val d'Illiez; stone barns near Lake Geneva (`che-18`, `che-4`).
  - Roofs: split gneiss slabs where they were to hand, slate or shingle elsewhere; many have been replaced by tile or fibre cement (`che-22`). Stone-slab roofs are still required inside set perimeters and are subsidised by municipality, canton and Confederation (`che-38`).

## che-graubunden: Graubünden

Canton GR. Three looks in one canton: the Engadine and the southern valleys, the Walser and Prättigau timber country, and the Chur Rhine valley.

- **Detached house**
  - The oldest house stock in the country: 30% of single-family houses predate 1919; a fifth have one storey.
  - Engadine house: a timber core wrapped in masonry, rendered, three storeys with dwelling and byre under one roof; small windows in deep funnel-shaped reveals, oriels, sgraffito on the gable front. The form dates from rebuilding in the 16th to 18th centuries (`che-20`, `che-4`, `che-19`).
  - Walser house (Davos, Prättigau, Vals): squared-log building on a masonry base, small windows in rows (`che-22`).
  - Roofs: the equal-sided gable roof is the commonest form. Coverings were stone slab or wood shingle, later tinplate, clay tile or fibre-cement slate (`che-34`).
- **Terrace and row house:** no evidence. Engadine village houses stand close along the street but are separate buildings.
- **Apartment:** a third of residential buildings, many of them holiday flats by judgement; 47% have three storeys and 8% five or more. Rendered, gable roofs, balconies. Shares are judgement.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm**
  - Compact villages are the rule; scattered farms and hamlets mark the Walser areas (`che-34`).
  - Byres and barns are log, pillar or masonry built. Log buildings stand on a masonry base and the timber is never painted (`che-34`). Large barns in the Surselva; white plastered alp buildings with tapered window niches in the Engadine (`che-19`).

## che-ticino: Ticino

Canton TI. South of the Alps: lakes and hills in the south (Sottoceneri), deep valleys in the north (Sopraceneri).

- **Detached house**
  - The highest share of single-family houses of any region (67%), low (63% two storeys, 17% one), and with an unusual era profile (see the statistics section).
  - By the lakes and in the suburbs: rendered houses and villas with low-pitched tile roofs and shutters. The warm colours given in the data are the compiler's judgement; the cantonal guide on colour could not be fetched.
  - In the valleys: stone houses built like a medieval tower house, rooms stacked with the kitchen below (`che-4`).
- **Terrace and row house**
  - Not planned terraces but the attached houses of old village cores. One documented example in Rancate: a typical farm house of the core, three storeys, attached to its neighbours, compact rectangular plan, pitched roof, living rooms on one front and a loggia to the inner courtyard (`che-40`).
- **Apartment:** nearly half of the multi-family houses date from 1946–1980. They are low: 42% have only two storeys. Rendered or exposed concrete, flat or low hipped roofs, balconies. Shares are judgement.
- **Shop, office, industrial:** no regional evidence; cells left empty.
- **Rural and farm**
  - Rustici: granite walls and a granite-slab roof, mortar mostly on the inside, rarely rendered. Many are now holiday houses with the stonework left as it was (`che-24`).
  - Stone-slab (piode) roofs are required when rustici and houses in historic cores are renovated, with cantonal grants (2.5 million francs for 2017–2020) (`che-39`).
  - Sottoceneri: large Lombard courtyard farmsteads (masseria a corte), many once owned by Lombard landlords (`che-4`, `che-15`).
  - Leventina, Blenio and Bosco/Gurin: log houses like those north of the Alps; stone replaced timber about 200 years ago (`che-15`, `che-4`).

## Sources

All sources, with licences and what each was used for, are in [`tables/CHE-sources.csv`](tables/CHE-sources.csv) (55 entries). In groups:

- **Statistics:** BFS buildings and dwellings statistics (GWS) 2025: topic page, national table T 09.02.02.02 and the cantonal dataflow (`che-1` to `che-3`). The spreadsheets were read outside the repository and are not stored in it.
- **Literature on house landscapes:** HLS articles Bauernhaus, Chalet, Wohnhäuser and Wohnungsbau (`che-4` to `che-7`); the Ballenberg open-air museum's theme zones (`che-8` to `che-19`); Wikipedia articles on house types, estates and towns (`che-20` to `che-32`); Chiffelle 1971 on the Neuchâtel Jura (`che-41`).
- **Literature on roofs and rules:** the ZHAW roof-area study for the Federal Office of Energy (`che-33`); cantonal and municipal guides from Graubünden, Bern, Grindelwald, the city of Bern and Raron (`che-34` to `che-38`); a news report on Ticino roof grants and a Minergie renovation sheet (`che-39`, `che-40`).
- **Energy typologies:** Switzerland is not in TABULA/EPISCOPE (`che-44`). A Swiss archetype set from energy certificates exists (`che-43`), but its figures are in supplements that were not read; it is listed for follow-up, not used for any share.
- **Photographs, as reference only:** six Wikimedia Commons categories and four photographs with author and licence (`che-45` to `che-54`). File pages were read for author and licence. **The images themselves were not inspected**, so no colour in this survey is read from a photograph.
- **Product:** the Zurich site and the `switzerland` style's measured roof palette (`che-55`).
- **ISOS**, the federal inventory of townscapes (about 1,250 sites), was only read about (`che-28`); no site sheet was used.

## Gaps

- **No roof-form measurement.** Zurich uses official building models, so roofer gives no roof-form table. Roof forms could be measured from swissBUILDINGS3D itself, or from the sonnendach.ch roof faces (pitch and area per face), for any canton. That would replace every judged roof-form share on this page.
- **No statistics on roof or wall materials.** The register records neither. Every material share is judgement.
- **Colours are judgement**, apart from the Zurich roof palette. No photograph was inspected. Facade colours are not measured anywhere.
- **Non-residential buildings.** No count of shops, offices, industrial or farm buildings by region was found. The six regions other than the Mittelland have empty rows for shops, offices and industry.
- **Detached against row houses.** The register counts them together. `stock_share` is empty in every row.
- **Fetches that failed** (not cited):
  - Canton Ticino's guides on colour, on building in historic cores, on grants for traditional roofs, and two essays on the rural house (the canton's web server did not answer). This is the main reason Ticino's rows are low confidence.
  - Canton St. Gallen's heritage guide on roof coverings (no answer).
  - The eREN study of apartment-block types in western Switzerland (file too large to fetch, then encrypted).
  - The UNESCO page for La Chaux-de-Fonds and Le Locle (refused), the Geneva archive of the Streicher et al. archetype paper (unavailable), an EPFL thesis and archive page on Jura farmhouses (refused or in error).
  - German Wikipedia has no article under the titles tried for the Jura house, Dreisässenhaus, Hochstudhaus, Bernese farmhouse, Simmental house or Swiss architecture.
  - The Wikimedia Commons API refused requests (rate limit); category and file pages were read one by one instead, and only a few.
- **Not read:** the volumes of "Die Bauernhäuser der Schweiz" themselves (known only through HLS and Ballenberg), ISOS site sheets, the Geneva atlas of housing types 1946–1990, the supplements of the Swiss archetype paper.
- **Ticino's 1919–1945 peak** in the register is unexplained.
- **Vaud** uses 2024 figures.
- **Sub-cantonal looks** (Bernese Oberland, Toggenburg, Gruyère, Vaud Alps, Bernese Jura, the three parts of Graubünden, Sopraceneri and Sottoceneri) are described in prose only. The data rows are per canton group and blur them.
