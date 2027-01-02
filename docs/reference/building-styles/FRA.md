# France (FRA): ordinary building styles

France is a country of houses outside its big cities and of flats inside them: 54.4% of its 38.6 million dwellings are houses, but only 19% in the Paris urban unit and 89% outside urban units (fra-1). The ordinary house is a rendered masonry *pavillon* under a clay-tile roof; clay tile covers about three houses in four (fra-10). Slate replaces tile in the west, the Ardennes and the mountains, canal tile takes over south of a line from Nantes to Grenoble, and brick shows in the north (fra-11, fra-20, fra-22, fra-25). The cities hold old rendered and stone-fronted apartment buildings, Paris its zinc mansards, and every large town a ring of post-war bars and towers (fra-18, fra-27). The census gives dwelling type and age well; it records no wall or roof material, so every material share below comes from trade figures or is the compiler's estimate.

**Status:** desk research by a software agent: the country on 25 December 2026, nine regions on 29 December 2026 ([regional packs](#regional-packs)). Not checked by a person. See the [method](README.md).

Data: [`tables/FRA-regions.csv`](tables/FRA-regions.csv), [`tables/FRA-classes.csv`](tables/FRA-classes.csv), [`tables/FRA-sources.csv`](tables/FRA-sources.csv). Source ids such as `fra-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `fra-country`: France | whole country (metropolitan) | Rendered masonry houses under clay tile over most of the country, with slate in the west, canal tile in the south and brick in the north; stone-fronted and rendered apartment buildings in the cities, and post-war concrete estates around them. | none | medium |
| `fra-brittany`: Bretagne | FR-BRE | Slate roofs almost everywhere over white-rendered houses with granite surrounds (the néo-breton house of 1960-2000) and older granite or schist houses and longères; 70% of dwellings are houses, against 55% for France. | none | medium |
| `fra-normandy`: Normandie | FR-NOR | Steep roofs of slate or red-brown flat tile over long, narrow houses in a patchwork of exposed timber frame with torchis, brick, flint, Caen limestone and Armorican granite, and Reconstruction town centres of 1945-1965 in stone or concrete under steep slate roofs. | none | medium |
| `fra-ile-de-france`: Île-de-France | FR-IDF | Only 25% of dwellings are houses against 55% for France; 16% of France's dwellings but 27% of its flats. Paris is almost all flats (97%) in stone and plaster buildings under zinc; the inner ring mixes post-war estates and inter-war meulière and rendered pavillons; the outer ring is 40-55% houses, a third of them built 1971-1990, under red-brown clay tile. | none | medium |
| `fra-hauts-de-france`: Hauts-de-France | FR-HDF | Brick country: 70% of dwellings are houses, many of them narrow brick town houses and miners' rows of 1850-1950 under red mechanical tile or pantile; 19% of houses date from 1919-1945, twice the national share, from the rebuilding after 1914-1918 and the inter-war estates. Flemish limewashed farmhouses with tarred plinths and steep pantile roofs in the north, cob and timber in Picardy, slate in the Thiérache. | none | medium |
| `fra-grand-est`: Grand Est | FR-GES | Steep flat-tile roofs and half-timbering in Alsace; low-pitch canal-tile village rows with the street-facing eaves and the open usoir in Lorraine; chalk, earth block and brick in Champagne; yellow Jaumont and pink Vosges sandstone with German imperial quarters in Metz and Strasbourg. Older stock than France: 21.2% of main residences date from before 1946 against 19.8%. | basel-tripoint (Saint-Louis, Haut-Rhin) | medium |
| `fra-auvergne-rhone-alpes`: Auvergne-Rhone-Alpes | FR-ARA | Half of all dwellings are flats (50.0% against 44.3% for France), from Lyon's tall rendered 19th-century buildings to Alpine resort blocks; canal tile at low pitch in the Rhone valley and Lyon, steep four-pitch flat-tile roofs in the Dauphine, timber-boarded farms with slate or lauze in the Savoie Alps, dark volcanic stone and lauze in Auvergne; second homes 11.7% of dwellings. | none | medium |
| `fra-provence`: Provence-Alpes-Côte d'Azur | FR-PAC | Flats are 59.7% of dwellings against 44.6% in metropolitan France; low canal-tile roofs of about 15-18 degrees with génoise eaves; lime renders in sand beige, ochre yellow, pink and red ochre; three-window town houses in Marseille and coloured Italianate fronts on the Riviera. | none | medium |
| `fra-occitanie`: Occitanie | FR-OCC | A region of houses (60.0% of dwellings) under canal tile, split between the pink-brick Toulouse country, where even ordinary terraced houses (toulousaines) show brick surrounds, and the rendered Languedoc and Catalan villages with génoise eaves; slate and stone slab in the Pyrenees and the Massif Central. | none | medium |
| `fra-nouvelle-aquitaine`: Nouvelle-Aquitaine | FR-NAQ | The most house-dominated of the three (69.8% of dwellings, against 54.4% nationally): pale limestone houses under canal tile in Bordeaux, the Charentes and Périgord; granite under slate and flat tile in the Limousin; white Basque houses with red or green timber; timber-framed Landes farms; slate in Béarn. | none | low |

**Parts of the country that differ most.** Written for the country survey; the first five now have regions of their own (below). Corsica, Centre-Val de Loire, Bourgogne-Franche-Comté, Pays de la Loire and the overseas departments still use `fra-country`.

- **Île-de-France:** only a fifth of dwellings are houses (fra-1, fra-6); stone and plaster apartment buildings under zinc (fra-27), brick social housing of 1921–1939 on the Paris ring (fra-26), millstone houses in the older suburbs (fra-23), large estates.
- **The north (Hauts-de-France):** brick walls, Flemish pantiles north of the Somme (fra-20), miners' rows (fra-22).
- **Brittany and the west:** slate roofs (fra-25), white render with granite surrounds on houses built since the 1960s (fra-28), single-storey long farmhouses (fra-21).
- **The south (Provence, Languedoc, the south-west):** canal tile at low pitch (fra-11, fra-20), lime render coloured by its sand (fra-16), the *mas* (fra-24); Bordeaux has its own single-storey limestone rows (fra-31).
- **Mountains and the east:** slate and stone slab at altitude (fra-20, fra-25); the larger rounded flat tile of Alsace and Franche-Comté (fra-20). Chalets and half-timbered houses were not surveyed.
- **Overseas departments:** not described. Houses are 65% of dwellings there (fra-1).

## National statistics

Dwellings on 1 January 2026, France without Mayotte (fra-1, fra-2): 38.6 million, of which 20.99 million houses (54.4%) and 17.63 million flats. Main residences are 82.7%, second homes 9.7%, vacant dwellings 7.6%.

Main residences by period of completion, census of 2023 (fra-3; shares computed here from the counts):

| Period | Houses | Share | Flats | Share |
|---|---:|---:|---:|---:|
| before 1919 | 2,377,910 | 13.9% | 1,080,645 | 8.2% |
| 1919–1945 | 1,601,987 | 9.4% | 961,457 | 7.3% |
| 1946–1970 | 2,866,868 | 16.8% | 3,345,530 | 25.3% |
| 1971–1990 | 4,906,496 | 28.7% | 3,689,723 | 27.9% |
| 1991–2005 | 2,786,660 | 16.3% | 1,915,100 | 14.5% |
| 2006–2020 | 2,564,531 | 15.0% | 2,246,293 | 17.0% |

- **Houses are young:** six in ten date from after 1970, and fewer than a quarter from before 1946.
- **Flats peak in 1946–1990:** more than half were built then. Social housing is the core of it: 35% of it dates from 1957–1977 (fra-5).
- **Sizes:** a house has 116 m² on average (a quarter under 88 m², a quarter over 138 m²); a flat 63 m² (fra-4).
- **Buildings, not dwellings** (fra-9, stock to 1999): 10.7 million detached houses (72%), 2.8 million terraced houses (19%), 0.8 million small multi-family buildings (5%, about 4.5 dwellings each) and 0.5 million apartment blocks (3%, about 13 each). Of the apartment buildings, 45% date from before 1949. This is the source of `stock_share`; it leaves out non-residential buildings.
- **New building, 2025** (fra-8, a sample survey of permits): 67,336 detached houses, 33,949 grouped houses and 135,719 flats started. Flat roofs are 12.1% of new roof area; 93.6% of detached houses get a pitched trussed or framed roof; in collective housing pitched timber roofs still cover 65.6% of roof area. Timber cladding is 6% of facade area.

## `detached_house`

- **Form:** the *pavillon*, a modest house with four free sides set back in its plot, built from repeated standard models (fra-17). One floor with rooms in the roof, or two floors; this split is judgement.
- **Walls:** masonry under render. New houses about 2013 were built half in clay block and half in concrete block, with timber at 10–12% (fra-12); in 2015 clay block was in 41.7% of detached houses (fra-10). Both are rendered, so the look is render either way. Old houses are rubble stone, lime rendered at least on the front (fra-14, fra-16). The table's 0.80 render, 0.10 bare stone and 0.06 brick are judgement.
- **Roofs:** clay tile on 74% of houses (fra-10). In the market for tiles and slates, slate has 17%; among tiles, clay has 85% and concrete about 9%; among clay tiles, interlocking tiles are about 70% of sales, flat tiles 20% and canal tiles 10% (fra-11). These are sales, not the stock. Flat roofs are rare (fra-8).
- **Regional variants that count nationally:** the white rendered, slate-roofed house of Brittany and Loire-Atlantique, with granite surrounds and dormers (fra-28); the southern house under canal tile; millstone houses of 1880–1939 around Paris (fra-23).
- **Colours:** render in off-white, cream, beige and ochre; around Paris the guide names neutral tones and pale ochres (fra-14). Hex values are judgement.

## `terrace_row`

- **Street houses** (*maisons de bourg*): built on narrow plots to the pavement line and wall to wall, a ground floor with one or two floors and a two-pitch roof, openings in regular classical order, cornices and bands (fra-14). Flat or interlocking tile, sometimes zinc or slate (fra-14).
- **Brick rows of the north:** narrow two-storey miners' and workers' houses in long rows (fra-22).
- **Bordeaux:** single-storey limestone *échoppes*, 5–6 m or 8–10 m wide, mostly 1850–1914 (fra-31).
- **Grouped houses in estates:** a third of the houses started in 2025 (fra-8); up to 60 dwellings a hectare against 5 for detached houses (fra-13).
- **Eras:** the census does not separate attached houses; the row repeats the house figures and says so.

## `apartment`

- **Before 1946** (15% of flats, 45% of the apartment buildings standing in 1999): small rendered or stone-fronted town buildings (fra-9). The Paris type is regulated and uniform (fra-19), under zinc or slate mansards with dormers (fra-27). Brick social housing of 1921–1939, about six storeys (fra-26).
- **1946–1990** (53% of flats): estates of bars and towers built by industrial methods (fra-18), and private blocks of the same years, which no source opened describes.
- **Since 1991** (31% of flats): no description was found. New blocks still mostly have pitched roofs by area (fra-8).

## `shop_commercial`

- Shops fill the ground floor of street houses; the shopfront is what one sees (fra-14).
- Edge-of-town retail parks: at least five units and 3,000 m², along ring roads, since the post-war boom (fra-29). Their sheds were not described by any source; the row is judgement.

## `office`

- La Défense: about 3 million m² in 61 high-rise buildings; first towers capped at 100 m on a 42 m by 24 m base, later ones up to 231 m (fra-30).
- Elsewhere offices use city-centre stone buildings (fra-19) or plain blocks that no source describes. Low confidence.

## `industrial`

- No typology was found. Corrugated fibre-cement sheets are sold mainly for farm and industrial roofs (fra-11). The row is judgement.

## `rural_farm`

- **Old farms** follow the region: the single-storey *longère* with house and byre in line (fra-21); the south-facing *mas* with narrow openings, none to the north, and L or U additions (fra-24). The Commons category tree names more families: Bresse farms, the Norman *clos-masure* (fra-33).
- **Modern sheds:** guidance asks for tile or fibre-cement sheet in natural grey, anthracite or tile red, wide overhangs, neutral cladding and coloured doors, because the usual shed looks industrial (fra-15).

## Regional packs

Nine regions, one pack each, surveyed on 29 December 2026 from the Insee census of 2023 (region and department pages) and regional heritage guidance (CAUE, parks, DRAC, city colour charts). Each pack starts from the `fra-country` looks and changes walls, roofs, colours and the template shapes; the class rows are in [`tables/FRA-classes.csv`](tables/FRA-classes.csv). The census gives no wall or roof material for any region, so every material share and most colours are the compiler's judgement, and no colour has yet been checked against photographs.

### `fra-brittany`: Bretagne (FR-BRE)

White-rendered néo-breton houses with granite surrounds under steep slate roofs, granite and schist longères and town houses, and Reconstruction blocks in Brest and Lorient.

Insee census 2023 for FR-BRE (fra-70): 2,031,508 dwellings, 5.4% of France; 70.4% houses (France 54.7%); 18.6% of houses from before 1946 and 29.8% from 1971-1990, the years of the néo-breton house. Slate needs at least about 42° (fra-82). The néo-breton house (white render, granite surrounds, slate, dormers, blind gables) is described in fra-28 and fra-80; granite, schist and render colours are named in fra-81. No source counts wall or roof materials: the shares and all hex values are the compiler's judgement from those descriptions, not yet checked against photographs.

Sources: fra-70, fra-72, fra-73, fra-77, fra-78, fra-79, fra-80, fra-81, fra-82, fra-28, fra-25.

### `fra-normandy`: Normandie (FR-NOR)

Steep-roofed houses under slate or red-brown flat tile: half-timbering in the Pays d'Auge, brick and flint in Caux, Caen limestone in the Bessin, granite in the Cotentin, and the Reconstruction towns of Le Havre, Caen and Saint-Lô.

Insee census 2023 for FR-NOR (fra-71): 1,882,983 dwellings, 5.0% of France; 66.0% houses; 26.9% of houses from before 1946 (France 23.3%) and 31.1% of flats from 1946-1970 (France 25.3%), the Reconstruction. Roofs at least 40° under red-brown flat tile or slate (fra-87), 50-60° and mostly slate in the Reconstruction towns (fra-93); timber frame with earth infill on a stone, brick or flint plinth (fra-88). Render and timber colours are RAL Design codes of the Honfleur guide (fra-85) converted to hex; the choice of codes and all other hex values, and every material share, are the compiler's judgement, not yet checked against photographs.

Sources: fra-71, fra-74, fra-75, fra-76, fra-85, fra-86, fra-87, fra-88, fra-89, fra-90, fra-91, fra-92, fra-93, fra-95.

### `fra-ile-de-france`: Île-de-France (FR-IDF)

Paris's stone apartment buildings under zinc mansards, the inner suburbs' brick and millstone (meulière) houses, rendered pavillons under clay tile in the outer ring, post-war estates and the towers of La Défense.

Insee census 2023 for FR-IDF (fra-40, fra-41): 6,140,783 dwellings, 16.2% of France; 25.0% houses and 73.3% flats (France 54.7% and 44.3%). Houses are 0.8% of Paris's dwellings, 10.6-22.1% in the inner ring and 40.4-55.2% in the outer ring, which holds 74% of the region's houses. 31.4% of Paris's flats predate 1919. Paris roofs by area (Apur aerial survey 2022): zinc or undetermined 78%, mineral 12%, tile 7%, planted 3%. Render, meulière, brick and joinery colours come from the Chevreuse park chart (RAL Design codes converted to hex) and the Maisons-Alfort chart (swatches read from the PDF); which colour goes with which look, and every material share outside Paris, are the compiler's judgement, not yet checked against photographs.

Sources: fra-40, fra-41, fra-43, fra-44, fra-46, fra-48, fra-49.

### `fra-hauts-de-france`: Hauts-de-France (FR-HDF)

Red brick everywhere under orange-red pantiles: narrow two-bay town houses, miners' rows, interwar rebuilt villages, whitewashed Flemish farms with tarred plinths, and textile mills.

Insee census 2023 for FR-HDF (fra-55): 2,974,849 dwellings, 7.9% of France; 69.5% houses (Nord 64.4%, Pas-de-Calais 76.8%). Houses of 1919-1945 are 19.1% (France 9.4%; Nord 23.2%), the rebuilding after 1914-1918. Two-bay brick town-house rows of 1850-1950, 3.5-6 m wide, are said to be a quarter of the regional stock (DRAC Nord-Pas-de-Calais cahier); the northern pantile is laid at 45-55° and Flemish rural roofs at 50-60°; Flemish farms are limewashed white over a black tarred plinth with dark joinery (CAUE and Flanders guides). Hex values and all material shares are the compiler's judgement: the colour charts found print their swatches as images. Not yet checked against photographs.

Sources: fra-55, fra-56, fra-57, fra-58, fra-59, fra-61, fra-68, fra-69.

### `fra-grand-est`: Grand Est (FR-GES)

Alsatian half-timbered houses in pastel render under steep beaver-tail tile, Lorraine village rows with low canal-tile roofs and eaves to the street, chalk and brick in Champagne, slate and blue stone in the Ardennes, and the pink sandstone and yellow Jaumont stone of Strasbourg and Metz.

Insee census 2023 for FR-GES (fra-100 and following): 2,954,868 dwellings, 7.8% of France; 55.4% houses (Bas-Rhin 44.4%, Meuse 76.6%); 21.2% of main residences from before 1946. Alsatian roofs are steep (over 40°, often up to 60°) in flat beaver-tail tile; half-timbering was rendered over from about 1870; renders are pale beige, ochre or pink from local sand. The Lorraine village house has its eaves to the street, two storeys and a knee storey, canal tile under 30° and a forecourt (usoir) 3-7 m deep. Render colours follow RAL and Weber names in the Montagne de Reims guide. Every material share and hex value is the compiler's judgement, not yet checked against photographs.

Sources: fra-100, fra-101, fra-102, fra-104, fra-106, fra-108, fra-110, fra-112, fra-113.

### `fra-auvergne-rhone-alpes`: Auvergne-Rhone-Alpes (FR-ARA)

Rendered houses in ochres and pinks under low canal tile along the Rhône, the tall silk-weavers' buildings of Lyon, Savoyard chalets of timber on stone under wide eaves, steep Dauphiné roofs, rammed-earth (pisé) farms, and black volcanic stone under lauze in Auvergne.

Insee census 2023 for FR-ARA (fra-117 and following): 4,718,896 dwellings, 12.5% of France; 49.1% houses and 50.0% flats (Rhône 71.0% flats; Savoie and Haute-Savoie about 61% flats with 37.1% and 23.4% second homes; Cantal, Haute-Loire and Allier 71-77% houses). Canal tile at about 30% along the Rhône, which is the northern limit of low roofs; four-pitch Dauphiné roofs at about 50° in flat tile; Lyon's canut buildings have even rows of tall windows for looms of 3.8-3.9 m; Savoie flat tile in red to brown-red, and grey-green schist lauze as the mountain roof; Auvergne basalt and lauze (survey sources). Colours follow NCS and RAL references of one Haute-Savoie chart; Lyon's ochres and pinks, every material share and the chalet's eaves width are the compiler's judgement, not yet checked against photographs.

Sources: fra-117, fra-118, fra-119, fra-120, fra-121, fra-122, fra-124, fra-125.

### `fra-provence`: Provence-Alpes-Côte d'Azur (FR-PAC)

Ochre, yellow and pink rendered houses under low canal tile with génoise eaves, shutters in sage, blue and grey, stone mas and bastides, the narrow three-window houses of Marseille, and the post-war blocks of the coast.

Insee census 2023 for FR-PAC (fra-130 and following): 3,249,929 dwellings, 8.8% of metropolitan France; 39.4% houses and 59.7% flats; 17.5% second homes; 29.5% of flats from 1946-1970. Canal-tile roofs at about 15-18° with génoise eaves of 1-4 tile rows (Ministry of Culture fiche); the Marseille trois-fenêtres house is 6.5-7 m wide, 13-14 m deep, two to four storeys (AGAM); renders took ochre tones from local sand and Roussillon pigments (Vaucluse fiche). About 66 swatch colours were read from the Grasse colour chart; which look carries which colour, and every material share, are the compiler's judgement, not yet checked against photographs.

Sources: fra-130, fra-133, fra-134, fra-137, fra-138, fra-139, fra-140, fra-142, fra-143.

### `fra-occitanie`: Occitanie (FR-OCC)

Toulouse's pink brick (brique foraine) and the low-roofed toulousaine house, rendered villas under canal tile, limestone villages of the Causses and Languedoc, Catalan ochres in Roussillon, and slate in the Pyrenees.

Insee census 2023 for FR-OCC (fra-130 and following): 3,798,163 dwellings, 10.3% of metropolitan France; 60.0% houses; 15.0% second homes; 40.3% of flats built since 1991 (France 30.7%). Toulouse's guide 'Toulouse, la ville et ses faubourgs' describes the one-storey toulousaine and gives 11 NCS references (hex approximations); the brique foraine is 42 x 28 x 5 cm, ochre-yellow to orange-red; CAUE 66 describes Roussillon's canal tile, ochre renders and dark ironwork; the Sérignan chart gives 28 RAL Design references. Which look carries which colour, and every material share, are the compiler's judgement, not yet checked against photographs.

Sources: fra-131, fra-133, fra-135, fra-147, fra-148, fra-149, fra-150, fra-140, fra-142.

### `fra-nouvelle-aquitaine`: Nouvelle-Aquitaine (FR-NAQ)

Pale limestone of Bordeaux and the Charentes under canal tile, Bordeaux's one-storey échoppes, white Basque houses with red or green timbers, slate in Béarn and the Limousin's granite, Périgord stone under lauze, and Landes timber-framed farms.

Insee census 2023 for FR-NAQ (fra-130 and following): 3,700,709 dwellings, 10.0% of metropolitan France; 69.8% houses; 24.7% of houses from before 1946 (Creuse 47.5%). Basque houses (CAUE 64): white gable fronts gridded in red, three bays, a deep porch (lorio), red and green the commonest colours; Béarn slate at 40-50°; Bordeaux échoppes of one storey, 5-10 m wide, about 11,000 of them. No colour chart was found for the region: every hex value, and every material share, is the compiler's judgement, not yet checked against photographs. Low confidence: the region joins at least five distinct building cultures whose shares of the stock are not known.

Sources: fra-132, fra-133, fra-136, fra-152, fra-153, fra-155, fra-156, fra-158, fra-160.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph category (Ph). Full titles, URLs and licences are in [`tables/FRA-sources.csv`](tables/FRA-sources.csv).

| Ids | Kind | Source | Used for |
|---|---|---|---|
| fra-1, fra-2 | S | Insee, housing stock 2026 and the annual series | Houses against flats |
| fra-3 | S | Insee, census 2023, France | Period of completion by type |
| fra-4 | S | Insee Première 2090, housing survey 2023–2024 | Floor areas |
| fra-5, fra-6 | S | SDES, main residences (2026, 2022) | Age by tenure; rural and Paris shares |
| fra-7 | S | Insee Focus 178 | Tile and brick industry |
| fra-8 | S | CODIFAB and BatiEtude, new housing 2025 | Roof structure, flat roofs, cladding |
| fra-9 | L | TABULA/EPISCOPE France | Buildings by type and period |
| fra-10 to fra-12 | L | FFB, Baselopresse, Pipame | Tile, slate and block shares |
| fra-13 | L | Sénat report 813 | Densities, plots |
| fra-14 to fra-16 | L | Chevreuse colour guide; Udap Calvados; DRAC render sheet | Street houses, farm sheds, render |
| fra-17 to fra-31 | L | Fifteen French Wikipedia articles | Building types and regional roofs |
| fra-32 to fra-34 | Ph | Three Commons category pages | Category trees only |
| fra-40 | S | Dossier complet, Région d'Île-de-France (11): recensement de la population 2023 (LOG T1, T2, T3, T5, T8, T10, G1) (Insee, 2026) | Dwellings by category and type (6,140,783; houses 25.0%, flats 73.3%); main residences by period of completion split into houses and flats; rooms; tenure (HLM 21.8%) |
| fra-41 | S | Dossiers complets, départements de Paris (75), Seine-et-Marne (77), Yvelines (78), Essonne (91), Hauts-de-Seine (92), Seine-Saint-Denis (93), Val-de-Marne (94), Val-d'Oise (95): recensement 2023 (LOG T3, G1) (Insee, 2026) | Houses against flats and period of completion by department; the other departments use the same URL with geo=DEP-77, DEP-78, DEP-91, DEP-92, DEP-93, DEP-94, DEP-95 |
| fra-42 | S | Dossier complet, France métropolitaine: recensement de la population 2023 (LOG T3, G1) (Insee, 2026) | Metropolitan totals (36,907,413 dwellings) for the region's share; France entière is fra-3 |
| fra-43 | S | Matériau de toiture prédominant à Paris (predominant roofing material in Paris) (Atelier parisien d'urbanisme (Apur), 2022) | Paris roofs by main material from aerial photographs, November 2022: zinc or undetermined 78%, mineral 12%, tile 7%, planted 3% |
| fra-44 | L | Paris (non plus) ne s'est pas construite en un jour : la preuve avec cette carte (Ville de Paris (map by Apur), 2025) | Age of Paris buildings: about 11,200 built before 1800 (a little under 9%), 45% from the Haussmann period, nearly 15% from the second half of the 20th century, 4% from the 21st century |
| fra-45 | L | Transformations de Paris sous le Second Empire (Wikipédia (fr), 2026) | Height rules of 1859 by street width (11.7, 14.6, 17.55 and 20 m), roofs under a 45-degree line, cut stone on the new boulevards, six storeys on the main avenues; first 100,000 characters read |
| fra-46 | L | Diagnostic régional sur les tissus pavillonnaires franciliens (DRIHL Île-de-France, Service des observatoires, études et évaluations, ) | 1.5 million houses in 2015, a quarter of the stock, 70% in the outer ring; Seine-Saint-Denis more than 150,000 houses. Undated; data of 2015, so about 2017-2018 |
| fra-47 | L | Note rapide 870: Révéler la diversité des formes bâties (BD TUF 2020) (L'Institut Paris Region, 2020) | About half of the region's built-up land is individual housing, detached or grouped; typology of urban fabrics |
| fra-48 | L | Charte des couleurs destinées à la rénovation des façades (nuancier urbain) (Ville de Maisons-Alfort, 2018) | Facade materials of the town (render, cut stone, meulière, brick); four roof coverings by period (flat tile, slate, interlocking tile, zinc); typical joinery and shutters; swatch fills for meulière, brick, stone, earth and sand renders, joinery, ironwork and shopfronts read from the PDF (swatches-out.txt). Year from the upload path |
| fra-49 | L | Guide couleurs: les maisons rurales, pavillons en site rural, fermes (restauration et construction) (Parc naturel régional de la Haute Vallée de Chevreuse, ) | Rural houses: grouped and joined, long ground floor or one floor with dormers, flat tile and some slate, meulière walls with rocaillage, ochre lime renders with lighter surrounds; facade chart in RAL Design codes (19 codes plus RAL 1019) and joinery families. Undated; uploaded 2023 |
| fra-50 | L | Fiche conseil fermes: toitures (Parc naturel régional de la Haute Vallée de Chevreuse, ) | Courtyard farms: red-brown roofs in large plain planes, rare roof openings (hay dormers), capucine dormers the commonest; no PVC, no white joinery on farm buildings |
| fra-51 | L | Les grands ensembles: un nouveau champ d'étude pour l'Inventaire (Région Île-de-France, service Patrimoines et Inventaire, ) | Working group on post-war housing estates since 2007; example record (cité des Boullereaux, Champigny): four towers R+12 and two bars R+4, concrete frame with brick infill and render, flat roofs, south balconies, roller shutters |
| fra-55 | S | Dossier complet, Région des Hauts-de-France (32): recensement de la population 2023 (LOG T1, T2, T3, T5, T8, T10, G1) (Insee, 2026) | Dwellings by category and type (2,974,849; houses 69.5%, flats 29.5%); main residences by period of completion split into houses and flats; rooms; tenure (HLM 18.8%) |
| fra-56 | S | Dossiers complets, départements de l'Aisne (02), du Nord (59), de l'Oise (60), du Pas-de-Calais (62), de la Somme (80): recensement 2023 (LOG T3, G1) (Insee, 2026) | Houses against flats and period of completion by department; the other departments use the same URL with geo=DEP-02, DEP-60, DEP-62, DEP-80 |
| fra-57 | L | Cahier de recommandations architecturales: réhabiliter les maisons ordinaires de l'époque industrielle en Nord-Pas-de-Calais (façade, toiture, menuiseries, thermique) (DRAC Nord-Pas-de-Calais and the Services territoriaux de l'architecture et du patrimoine du Nord et du Pas-de-Calais, with the CAUE, 2012) | Brick bonds and joints, glazed brick, tarred or bitumen plinths, white limewash, lime then cement render, schist block of the Reconstruction with false cement timbering; pantiles replaced thatch from the 18th century; panne du Nord at 45-55 degrees; mechanical tile from the late 19th century, widely used in inter-war estates; mansard roofs and dormers; white PVC roller shutters now dominant. Copy on the proreno.fr resource site |
| fra-58 | L | Fiche typologie RenoStandard: maison du Nord, maison de ville en brique R+1 (RenoStandard programme (published on proreno.fr), ) | Town houses of 1850-1950 in rows: a quarter of the regional housing stock; two bays, ridge parallel to the street, 3.50-6 m wide, R+1 plus attic, brick 34 cm, mechanical tiles at 30-50 degrees, extensions in zinc, tile or steel; variants (Lille 1930, Amiens 1930, bourg house, miners' house). Undated |
| fra-59 | L | Fiche A4.1, maison ouvrière basique (typologie PROFEEL/RESTORE) (CSTB and Pouget Consultants (sources M. Lopez Diaz, J.-B. Cremnitzer), typologie PROFEEL millésime 2021, 2021) | Workers' house from 1860, the dominant type of workers' housing: cellar, two rooms per floor, attic; brick fronts; street slope broken (brisis) in mechanical tile or slate; narrow; ceiling about 2.6 m; about 90 m2; regions where brick is the main wall material include Hauts-de-France |
| fra-60 | L | Guide de rénovation des façades (annexe 5E9 du PLU d'Amiens): prescriptions couleur par quartier (Ville d'Amiens, 2011) | Colour palettes by quarter: general palettes from red brick, raw clay pinks and ochres lit by stone tints; pale pink brick in La Vallée; named joinery families; swatches are images, no colour values readable. Date from the file name (8 December 2011) |
| fra-61 | L | Mieux connaître pour protéger: la maison paysanne (CAUE de la Somme, ) | Cob and timber farms of the Vimeu, Ponthieu and Plateau picard; brick farms of the Santerre and Vermandois; chalk and brick; whitewashed cob near the coast, weatherboarding south of Amiens, chalk in the Doullennais; ground floor and attic; Nord brick 22 x 11 x 6 cm. Hosted by Maisons paysannes de France, Picardie; uploaded 2013 |
| fra-62 | L | Mieux connaître pour protéger: la maison des années 1920/1930 (CAUE de la Somme, ) | Houses of the Reconstruction after 1914-1918 in the east of the Somme: built from models and in series, styles of the time, polychrome brick with glazed brick or chalk, cement render imitating half-timbering or stone, dormers |
| fra-63 | L | Mieux connaître pour protéger: la maison ouvrière (CAUE de la Somme, ) | The 'amiénoise' and 'abbevilloise' row houses, one or two floors plus attic; red and ochre two-colour brick; limewashed reveals; red limewash on poor brick; louvred and folding shutters |
| fra-64 | L | Mieux connaître pour protéger: la maison bourgeoise (CAUE de la Somme, ) | Bourgeois houses in brick or stone, one to two floors plus attic, slate roofs of two or four slopes (violet natural slate), mansard roofs frequent in towns; ground floors altered for shops; openings taller than wide |
| fra-65 | L | Mieux connaître pour protéger: la villa (CAUE de la Somme, ) | Villas: complex volumes and roofs, brick with glazed brick, chalk or flint near the coast, cement render imitating half-timbering, slate and flat or mechanical tile |
| fra-66 | L | Fil d'Ariane 16: Construire et rénover dans l'Aisne: la Thiérache (CAUE de l'Aisne, ) | Thiérache: brick, cob in timber frames, slate on roofs and walls, hipped gables, eaves projecting about 80 cm, farm buildings with hip and trapezoidal gable in slate or timber cladding. Uploaded 2021 |
| fra-67 | L | Recommandations architecturales: Pays compiégnois (CAUE de l'Oise (published by the Agglomération de la Région de Compiègne), 2012) | Roofs of 35-50 degrees in flat tile, red mechanical tile or slate; two storeys in towns, single storey in villages with the barn on the street; stone in the east, brick, timber frame and stone in the west; forest-village renders from off-white to yellow ochre with false timbering in wine red or green; brick kinds (orange, red, sand-lime white or beige, glazed) |
| fra-68 | L | Restaurer une maison rurale traditionnelle: guide de recommandations (Pays des Moulins de Flandre, ) | Flemish rural houses: long and low (15-18 m), no upper floor, cob on timber frame and brick plinth, white limewash, black tarred plinth, roofs 50-60 degrees with a kick, pantiles from bright orange to aubergine black, joinery painted dark green, red or navy (pastels on brick walls); red-orange brick inland, yellow brick in maritime Flanders; brick sizes. Undated; uploaded 2008 |
| fra-69 | L | Un terrain d'application privilégié pour mettre en cohérence protection du patrimoine et développement durable (Bassin minier du Nord-Pas-de-Calais) (R. Alessandri; ICOMOS 17th General Assembly, Paris, 2012) | 563 mining estates with almost 70,000 dwellings along more than 120 km of the coalfield (abstract only; the full article was not read) |
| fra-70 | S | Dossier complet, Région de Bretagne (53): recensement de la population 2023 (LOG T1, T3, T5, T6, T8, G1) (Insee, 2026) | Dwellings by category and type 2012-2023 (2,031,508 dwellings; 70.4% houses, 28.7% flats; 13.1% second homes); main residences by period of completion for houses and flats; rooms per dwelling |
| fra-71 | S | Dossier complet, Région de Normandie (28): recensement de la population 2023 (LOG T1, T3, T6, T8, G1) (Insee, 2026) | Dwellings by category and type 2012-2023 (1,882,983 dwellings; 66.0% houses, 33.0% flats); main residences by period of completion for houses and flats; rooms |
| fra-72 | S | Dossier complet, Commune de Brest (29019): recensement de la population 2023 (Insee, 2026) | 86,432 dwellings, 74.4% flats; main residences by period: 39.7% from 1946-1970 |
| fra-73 | S | Dossier complet, Commune de Lorient (56121): recensement de la population 2023 (Insee, 2026) | 36,845 dwellings, 73.7% flats; main residences by period: 44.9% from 1946-1970 |
| fra-74 | S | Dossier complet, Commune du Havre (76351): recensement de la population 2023 (Insee, 2026) | 95,653 dwellings, 73.2% flats; 42.6% of main residences and 44.8% of flats from 1946-1970 |
| fra-75 | S | Dossier complet, Commune de Caen (14118): recensement de la population 2023 (Insee, 2026) | 71,593 dwellings, 83.3% flats; 31.3% of main residences from 1946-1970 |
| fra-76 | S | Dossier complet, Commune de Saint-Lô (50502): recensement de la population 2023 (Insee, 2026) | 11,624 dwellings, 56.5% flats; 36.7% of main residences from 1946-1970 |
| fra-77 | S | Potentiel de rénovation énergétique du parc résidentiel breton (presentation to the SPRH partners' committee, 2 October 2025) (Cellule économique de Bretagne and Énergies Demain, for the Région Bretagne, Ademe and DREAL Bretagne, 2025) | 1.9 million dwellings in 2021, 1.37 million houses (71.9%); 18 architectural families with stock shares (labels and values not matched in the extracted text) |
| fra-78 | L | Guide de recommandations pour la colorisation des façades du centre-ville de Vannes (Ville de Vannes, 2024) | Typologies of a Breton town centre from timber-framed houses to 1960-2000 blocks: storeys, walls (granite rubble under light lime render, dressed-stone surrounds), dormers, shutters, flat roofs on 1960-2000 blocks |
| fra-79 | L | Guide de coloration des façades du centre-ville (Plabennec) (Ville de Plabennec, 2024) | Existing colours (whites, slate greys, beiges, strong dark grey); town houses with granite surrounds painted white or very light neutral; hinged timber shutters; RAL references on the palettes |
| fra-80 | L | PLU du Conquet, annexe 27: Le nuancier (guide de coloration de façades, March 2021) (Commune du Conquet, 2022) | Bourg house (ground + 1 + attic, 3-5 bays, render with granite surrounds), néo-breton house (ground + attic, render, granite surrounds, slate, dormers), builders' houses; joinery whites and light greys, joint colours |
| fra-81 | L | Charte chromatique des façades (Lesneven) (Ville de Lesneven, 2024) | Blond and grey granite, dark schist and brown sandstone rubble, dark grey slate roofs; render colours (cream-whites, pale yellows, pink-whites); joinery, shutter and door colours |
| fra-82 | L | Fiche conseil: La volumétrie de toiture (Finistère) (Ministère de la Culture (service not named on the sheet), ) | Slate generalised in Finistère in the 19th century, replacing thatch in part; minimum pitch about 42 degrees for local natural slate; symmetric two-pitch roofs with straight gables |
| fra-83 | L | Inventaire général: les maisons et fermes sur la commune de Pontivy (dossier IA00010533) (Région Bretagne (Inventaire du patrimoine), ) | Walls of granite, schist, dressed stone, rubble and timber frame; roofs of slate and thatch; 2,715 buildings, 55 noted, 34 studied |
| fra-84 | L | Reconstruction de Brest (Wikipédia (fr), 2026) | War damage (4,800 of 11,700 buildings destroyed), Mathon plan 1943/1948, uniform centre with varied façades, 12-storey towers of 1952 |
| fra-85 | L | Guide colorimétrique: couleur et patrimoine (Honfleur), with the Architecte des Bâtiments de France, DRAC, CAUE du Calvados and Fondation du patrimoine (Ville de Honfleur, 2025) | Four façade families (timber frame, brick, slate or timber hanging, stone and render); render in sand and stone tones without pigment; timber, shutter and door palettes as RAL Design codes; PSMV joinery colours |
| fra-86 | L | Étude couleur pour Malaunay: charte chromatique (fiches pratiques) (CAUE de la Seine-Maritime, 2016) | Industrial-valley village built in brick until 1945 (red-purple to brown coal-fired brick), workers' rows, slate and tile; block and mechanical or concrete tile after the Reconstruction; NCS wall and RAL joinery references |
| fra-87 | L | Fiche conseil de l'Udap du Calvados: Maisons individuelles (Udap du Calvados (DRAC de Normandie), 2021) | Long narrow plans; pitch at least 40 degrees; red-brown flat tile (65 per m2) and rectangular slate; render light ochre-beige to grey-beige; portrait windows with glazing bars; painted timber shutters; dormer sizes |
| fra-88 | L | Fiche conseil de l'Udap du Calvados: Le pan de bois dans le Calvados (Udap du Calvados (DRAC de Normandie), 2021) | Timber-frame construction: plinths 0.6-1.2 m in flint, brick or limestone; torchis the commonest infill; limestone infill in the Bessin and Caen plain; jetties; slate or timber hanging |
| fra-89 | L | Fiche conseil: Observer, apprécier, s'inspirer pour demain. Le Pays d'Auge (DRAC-STAP Basse-Normandie (Calvados, Manche and Orne), 2013) | Brick, timber frame, torchis and stone; roofs of thatch, slate or tile; brown timbers on beige render; brick colours; a stone plinth always |
| fra-90 | L | Fiche conseil: Observer, apprécier, s'inspirer pour demain. Le Bessin (DRAC-STAP Basse-Normandie, 2013) | Limestone rendered or bare, slate roofs; render colours beige, golden blond, ochre, brown; light shutters, darker doors |
| fra-91 | L | Fiche conseil: Observer, apprécier, s'inspirer pour demain. Les bocages virois, mortainais et domfrontais (DRAC-STAP Basse-Normandie, 2013) | Granite (blue-grey, blond, russet), schist and sandstone; grey granite surrounds, schist roofs, light grey joinery |
| fra-92 | L | Essentiel Connaissance n°01: L'identité normande dans l'Eure (Udap de l'Eure (Préfecture de l'Eure), 2019) | Timber framing across the Eure (natural, stained or painted, now often in strong colours), brick (red, pink, glazed, yellow from the mid-19th century), two-colour walls with flint and stone |
| fra-93 | L | Patrimoine de la Reconstruction en Normandie (P. Gourbin, published by the Ville de Vire Normandie, ) | Reconstruction rules: two-pitch roofs of 50-60 degrees imposed; slate on the immense majority of roofs, flat tile in some towns; flat roofs on the later IRP blocks; pre-cut stone, precast and exposed-aggregate concrete, render; brick in the Pays d'Auge, Perche and Eure |
| fra-94 | L | Reconstruction du Havre (Wikipédia (fr), 2026) | 133 ha, more than 12,000 dwellings, 6.24 m grid; concrete with Seine gravel and other aggregates; three floors over a mezzanine to ten- and thirteen-storey towers |
| fra-95 | L | Clos-masure (Wikipédia (fr), 2026) | Pays de Caux farms: long low house, walls of stone, brick and flint; roofs about 65% slate, 8% tile, 16% thatch (no date or base given); torchis in over half the buildings of the Seine valley and southern Caux |
| fra-96 | L | AVAP de Caen: présentation synthétique (diagnostic architectural et patrimonial) (Ville de Caen, 2018) | Caen building types: old town houses, 17th-19th-century stone buildings with slate or tile, garden-city houses, régionaliste villas, Reconstruction blocks R+4 to R+5 + attic in Caen stone |
| fra-100 | S | Dossier complet, Région du Grand Est (44): recensement de la population 2023 (LOG T1-T3, T8, G1) (Insee, 2026) | Dwellings by category and type; main residences by period of completion, houses and flats; rooms |
| fra-101 | S | Dossiers complets, départements 08, 10, 51, 52, 54, 55, 57, 67, 68, 88: recensement 2023 (LOG T2, T3, G1) (Insee, 2026) | House and flat shares, pre-1946 shares and second homes by department; the URL pattern is the same for every department code |
| fra-102 | L | Fiche patrimoine: Les couvertures (Alsace) (DRAC Grand Est, UDAP du Bas-Rhin et du Haut-Rhin, ) | Alsatian roofs: flat red clay tile (beaver-tail), Gilardoni interlocking tile from the 19th century, slate on public and industrial buildings, two-pitch roofs with or without half-hips, ridge parallel or perpendicular to the street |
| fra-103 | L | Fiche patrimoine: La façade (Alsace) (DRAC Grand Est, UDAP du Bas-Rhin et du Haut-Rhin, ) | Facades of old Alsatian houses are light; lime render tinted by local sands in light beige, ochre or pink; panels between half-timbering limewashed |
| fra-104 | L | Fiche conseil: Couverture et toiture (architecture d'habitation, Lorraine) (DRAC Grand Est (UDAP de Lorraine), ) | Lorraine roofs: canal tile on low pitches under 30 degrees, about 42 tiles a m2; flat beaver-tail tile 16x38 cm in eastern Moselle; mechanical canal tiles admitted. Read through a search summary and a partly garbled text extraction; the figures were not checked in the rendered page |
| fra-105 | L | Fiche conseil: Implantation et volumétrie (architecture d'habitation) (DRAC Grand Est (illustrations DRAC Lorraine, STAP 54), 2026) | Simple volumes with symmetrical two-pitch roofs; ridges and openings aligned along streets; Lorraine usoirs never fenced; in the Vosges massif gables parallel to the slope |
| fra-106 | L | Matériaux et couleurs du bâti de la Montagne de Reims (guide) (Parc naturel régional de la Montagne de Reims, 2024) | Chalk, chalk-earth blocks, millstone and brick; R+1 plus attic; openings 1.5-2 times as tall as wide with brick surrounds; eaves about 30 cm, none at gables; render palette (RAL 1015, 1013 and Weber references), joinery palette (RAL 9001, 7035, 5003, 8004 and others), activity-building palette (RAL 1015, 8012, 8025, 8014, 7006, 7022, 1019, 7015, 7032, 5008) |
| fra-107 | L | Le patrimoine bâti des villages de la Champagne viticole (Mission Coteaux, Maisons et Caves de Champagne (UNESCO bid file 2.4), 2007) | Winegrowers' houses; village-street rows in the Barséquanais; half-timbering, earth and brick in the Perthois and Vitry area, chalk and brick elsewhere; slate as a mark of wealth |
| fra-108 | L | Habitat lorrain (Wikipédia (French), many authors, 2026) | Lorraine block farmhouse: three bays, ridge parallel to the street, low asymmetric roof in canal tile, mechanical tile from the late 19th century; plot widths; Hautes-Vosges and Moselle variants. First 100,000 characters read |
| fra-109 | L | Lorraine house (Wikipedia (English), many authors, 2024) | Transverse single-unit house, eaves to the street, two storeys with a knee storey, plastered rubble walls with sandstone or limestone surrounds, wooden shutters |
| fra-110 | L | Culture de l'Alsace (section architecture) (Wikipédia (French), many authors, 2026) | Alsatian house: stone base, half-timbering with earth infill, two-pitch roofs often about 60 degrees, beaver-tail tile replaced by Gilardoni tile, lime render white or coloured, half-timbering rendered over from about 1870; sub-regional variants |
| fra-111 | L | Pierre de Jaumont (Wikipédia (French), many authors, 2026) | Yellow-ochre oolitic limestone used in Metz and the houses of the Metz villages |
| fra-112 | L | Quartier impérial de Metz (Wikipédia (French), many authors, 2026) | Imperial quarter dominated by grey and pink sandstone, yellow Jaumont stone; villas limited to three levels by the 1903 rules; historicist and Jugendstil buildings 1903-1914 |
| fra-113 | L | Neustadt, Strasbourg (Wikipedia (English), many authors, 2026) | German imperial extension of 1871-1918, historicist styles, Art Nouveau, UNESCO 2017; no materials or roofs given |
| fra-114 | L | Habitat ancien en Alsace, fiche 3: L'appartement en immeuble de rapport mitoyen (DREAL Grand Est and partners, ) | Alsatian rental building: 41 cm brick walls, brick or stone street fronts, generous windows, roofs with dormers |
| fra-115 | L | Vivre la maison bloc (fiche patrimoine 01) (Parc naturel régional des Vosges du Nord, ) | Lorraine and Alsace Bossue block house: village-street rows, deep plan, low roof often in canal tile, lean-to Schopf over the usoir, gable to the street in Alsace Bossue |
| fra-116 | L | Habitat ancien en Alsace, fiche 8: La maison à colombages avec Schlupf (DREAL Grand Est and partners, ) | Half-timbered house with a narrow Schlupf gap to its neighbours, common in plain towns and villages; brick infill under lime render; thin walls |
| fra-117 | S | Dossier complet, Région Auvergne-Rhône-Alpes (84): recensement de la population 2023 (LOG T1-T3, T8, G1) (Insee, 2026) | Dwellings by category and type; main residences by period of completion, houses and flats |
| fra-118 | S | Dossiers complets, départements 03, 15, 38, 43, 63, 69, 73, 74: recensement 2023 (LOG T2, T3, G1) (Insee, 2026) | House and flat shares, pre-1946 shares and second homes by department; same URL pattern for each code; 01, 07, 26 and 42 were not fetched |
| fra-119 | L | Fiche conseil n°3: Les couvertures dans le Rhône (série patrimoine) (UDAP du Rhône et de la métropole de Lyon, DRAC Auvergne-Rhône-Alpes, 2016) | Canal tile at 28-35%, the Rhone as the northern limit of low-pitch roofs, red dominant but straw and cream on the Saone banks and in the north; Roman tile since about 1950 at 30-40%, dark red; mechanical tile in 1880-1900 districts; mansard brisis in glazed flat tile, slate or zinc; 30 cm verge overhang |
| fra-120 | L | Fiche conseil: les tuiles en Isère (UDAP de l'Isère, DRAC Auvergne-Rhône-Alpes, ) | Dauphine house: four steep pitches (about 50 degrees on page 2, given as 50% on page 1) in flat scale tile, the commonest tile in Isere; Rhone house canal tile at 15-20 degrees (25% on page 1); mountain house two pitches of 35 degrees (60% on page 1), once thatch, now wood, slate, lauze or corrugated sheet; after H. Raulin 1977 |
| fra-121 | L | Fiches conseil C1 (Tuiles plates avec débords de toit maîtrisés) and C5 (Lauzes avec faible débord en rive et égout), Savoie and Haute-Savoie (UDAP de Savoie et Haute-Savoie, DRAC Auvergne-Rhône-Alpes, 2020) | Flat scale tile 17x27 cm, red to brown-red, wide eaves in the Chablais; lauze in grey-green and grey-blue schist, laid straight in Tarentaise and diagonally in Maurienne, no overhang in Maurienne. The C1 sheet is at the same path with Fiche-C1-Couverture-en-tuiles-plates-a-debord-maitrise-en-Savoie-et-Haute-Savoie |
| fra-122 | L | A.V.A.P. des Pentes de la Croix-Rousse, Lyon 1er: diagnostic (approbation janvier 2020) (Métropole de Lyon, 2020) | Canut buildings: identical large evenly spaced windows, ceilings for looms of 3.8-3.9 m; 19th-century buildings of 5-11 bays, R+5; houses on the climbs of two or three levels under canal tile at 35-45%; lime render, tinted limewash; Couzon, Saint-Fortunat and Villebois stones |
| fra-123 | L | Nuancier communal (annexe au PLU), Cranves-Sales (Commune de Cranves-Sales (Haute-Savoie), 2023) | Roof RAL references (7016, 7015, 7043, 8019, 8002, 7039, 8017, 8012, 3009) and facade NCS references (20 codes, e.g. S 0603-Y20R, 1005-Y20R, 1510-Y20R, 2010-Y20R, 1020-Y, 2502-R, 2000-N) for its residential zones |
| fra-124 | L | Patrimoine, restauration, architecture: fiches 2 (Murs et enduits) and 5 (Charpentes et couvertures) (CAUE du Cantal, STAP du Cantal, Communauté de communes du Pays de Saint-Flour/Margeride, ) | Saint-Flour area: basalt, granite, trachyandesite and schist walls; lime renders with buttered joints; lauze, canal tile from Grizols and Correze slate since the railway. Fiche 2 at https://www.sites-cites.fr/app/uploads/2020/12/MURS-ET-ENDUITS.pdf |
| fra-125 | L | L'habitat rural au fil du temps (Nature et enfants n°4) (Parc naturel régional des Volcans d'Auvergne, ) | Tall block farms on slopes at 400-900 m under canal tile with genoise; ground-level block farms on plateaus at 1,000-1,700 m under lauze or thatch with a ramp to the barn; separate houses from the late 19th century |
| fra-126 | L | Pisé (Wikipédia (French), many authors, 2026) | Rammed earth in the Dauphine, avant-pays savoyard, Ain, Rhone, Loire and Puy-de-Dome; 18th to early 20th century; walls about 60 cm; stone bases |
| fra-127 | L | Toits dauphinois et à mantelure d'Arandon (Office de tourisme des Balcons du Dauphiné, ) | Dauphine roofs: four very steep pitches in flat scale tile with a coyau; toits a mantelure with stepped stone-slab gables in the Bas-Dauphine and Bugey |
| fra-128 | L | Chalet (Wikipédia (French), many authors, 2026) | Chalet as the inhabited mountain farm in Savoie (Vallee d'Abondance); stone alpine huts at altitude; chalet building boom from 1960; timber cladding on concrete blocks in resorts |
| fra-129 | L | Pierre de Volvic (Wikipédia (French), many authors, 2026) | Grey to black trachyandesite from the Puy de la Nugere, used in Clermont-Ferrand and Riom from the late 12th century; gives the historic quarters their dark look |
| fra-130 | S | Dossier complet, Région de Provence-Alpes-Côte d'Azur (93): recensement de la population 2023 (LOG T1, T3, T8, G1) (Insee, 2026) | Dwellings, houses against flats, second homes, main residences by period and type (PACA) |
| fra-131 | S | Dossier complet, Région Occitanie (76): recensement de la population 2023 (LOG T1, T3, T8, G1) (Insee, 2026) | Dwellings, houses against flats, second homes, main residences by period and type (Occitanie) |
| fra-132 | S | Dossier complet, Région Nouvelle-Aquitaine (75): recensement de la population 2023 (LOG T1, T3, T8, G1) (Insee, 2026) | Dwellings, houses against flats, second homes, main residences by period and type (Nouvelle-Aquitaine) |
| fra-133 | S | Dossier complet, France métropolitaine: recensement de la population 2023 (LOG T3, G1) (Insee, 2026) | Metropolitan reference: 36,907,413 dwellings, 54.4% houses; main residences by period and type; denominator of the regional shares |
| fra-134 | S | Dossiers complets, départements 04, 05, 06, 13, 83, 84: recensement de la population 2023 (LOG T1, T3, G1) (Insee, 2026) | Houses against flats and second homes by department in PACA (URL shown for DEP-13; the others differ only in the geo code) |
| fra-135 | S | Dossiers complets, départements 09, 11, 12, 30, 31, 32, 34, 46, 48, 65, 66, 81, 82: recensement de la population 2023 (LOG T1, T3, G1) (Insee, 2026) | Houses against flats by department in Occitanie; the Aude (11) page showed blank LOG T1 and T3 cells, G1 only |
| fra-136 | S | Dossiers complets, départements 16, 17, 19, 23, 24, 33, 40, 47, 64, 79, 86, 87: recensement de la population 2023 (LOG T1, T3, G1) (Insee, 2026) | Houses against flats by department in Nouvelle-Aquitaine; Charente (16) blank on two downloads, Pyrénées-Atlantiques (64) G1 only |
| fra-137 | L | Panorama architectural (Marseille building types: deux fenêtres, domaine, trois fenêtres, haussmannien, Art déco, Reconstruction) (AGAM, Agence d'urbanisme de l'agglomération marseillaise, 2024) | Trois fenêtres: 6.5-7 m wide, 13-14 m deep, R+1 to R+3 plus attic, 1830-1900, canal tile, natural-cement render; deux fenêtres 5-7 m wide, R+3; post-war blocks |
| fra-138 | L | Guide des couleurs de la commune (charte chromatique de Grasse) (Ville de Grasse (colour consultant architect), 2025) | Three facade palettes (stone and sand; ochre yellows and oranges; red ochres and pink beiges), shutter greens and grey-blues; swatch RGB values read from the PDF vector fills; history of ochre use after 1890 |
| fra-139 | L | Fiche conseil façades: les couleurs (Vaucluse) (UDAP de Vaucluse, CAUE de Vaucluse, DRAC Provence-Alpes-Côte d'Azur, ) | Old renders take their colour from local sand, mostly beige-ochre or beige-brown; bright colours came from lime washes tinted with natural ochres (Roussillon); avoid the neighbour's exact colour; prefer light colours |
| fra-140 | L | Fiche conseil centre ancien 05: les toitures en tuiles canal (Ministère de la Culture (UDAP; issuing department not identified in the text read), 2022) | Canal-tile roofs: simple one- or two-pitch forms at about 15 to 18 degrees, two inverted layers of round tiles overlapping by a third |
| fra-141 | L | Fiche conseil 16: les toitures en tuiles mécaniques (Var) (UDAP du Var, DRAC Provence-Alpes-Côte d'Azur, ) | Interlocking (Marseille) tiles appear from the mid-19th century beside canal tile, on steeper roofs; plain red or natural terracotta; 12-14 tiles per m2 |
| fra-142 | L | Génoise (architecture) (Wikipédia (fr), 2026) | Génoise eaves: one to four rows of canal tile corbelled out, from Aquitaine and Saintonge to Provence; first recorded in Provence in the 1630s-1640s |
| fra-143 | L | Bastide (construction) (Wikipédia (fr), 2026) | Provençal bastide: imposing isolated house, hip roof, symmetrical front, at least one floor over the garden floor, canal tile, several rows of génoise |
| fra-144 | L | Vieux-Nice (Wikipédia (fr), 2026) | Only: orange walls of the narrow lanes; Niçois shutters with a lower flap |
| fra-145 | L | Tuile canal (Wikipédia (fr), 2026) | Canal tile 30-50 cm long, 15-20 cm wide; south-west, centre and some eastern regions |
| fra-146 | L | Nuancier Ville de Toulon, annexe au plan local d'urbanisme (Ville de Toulon and CAUE du Var, 2014 (annexed 2025)) | Structure only: 69 facade tints for old buildings, town houses and pavillons, 15 for eclectic buildings 1890-1915, 12 for 1920-1940, 24 for 1950 on; 105 shutter tints. Swatches are scanned images and were not read |
| fra-147 | L | Brique foraine (Wikipédia (fr), 2026) | Toulouse brick 42 x 28 x 5 cm, colour from ochre yellow to orange red; under-fired brick was limewashed or painted ox-blood red; golden age in the 19th century |
| fra-148 | L | Toulouse, la ville et ses faubourgs: couleur et architecture (Mairie de Toulouse (Service de l'esthétique et du patrimoine urbain) and SDAP de la Haute-Garonne, ) | The toulousaine (18th-20th c.): street-line terraced house, rendered second-rate brick with exposed brick surrounds, canal tile, painted wooden shutters; renders grey, pink, light sienna; joinery grey, grey-blue, red-brown, ochre; pignon houses 1860-1940 under interlocking flat tile; NCS references |
| fra-149 | L | Mise en couleur harmonisée des enduits et des menuiseries dans les Pyrénées-Orientales (le bâti ancien, matériaux et techniques) (CAUE des Pyrénées-Orientales, ) | Catalan Roussillon: canal tile, slate slabs (llose) near quarries, render colours from ochre yellow to ochre red from ground earths, granite, pink marble surrounds, dark ironwork, simple houses rendered on the street front only |
| fra-150 | L | Nuancier de la commune de Sérignan: guide couleurs pour les façades anciennes (UDAP de l'Hérault (DRAC Occitanie), 2016) | RAL Design references for renders and joinery in a Languedoc village; converted to hex here |
| fra-151 | L | Datation et typochronologie de l'habitat rural de la plaine languedocienne (Études héraultaises 40) (Études héraultaises (Inventaire général Languedoc-Roussillon author), 2010) | Painted dates under the génoise: 137 in six Biterrois communes, only one before the Revolution (village house stock is mostly 19th century) |
| fra-152 | L | Focus en Pyrénées béarnaises: les maisons traditionnelles (CAUE des Pyrénées-Atlantiques, 2018) | Béarn houses: rectangular plan, long front under a steep slate roof (40-50 degrees in the valleys), four slopes or two with half-hips and a kick at the eaves, rendered river-pebble walls, symmetrical 18th-century fronts, street fronts over 20 m long |
| fra-153 | L | L'habitat traditionnel en Labourd (CAUE des Pyrénées-Atlantiques, 2016) | Labourd farmhouse: wide white gable front gridded in red, east-facing, three symmetrical bays, lorio porch 2-5 m deep, low canal-tile roof; walls 80% stone; red and green most common, also ochre washes and brown, grey or blue timber |
| fra-154 | L | Découvre l'architecture des maisons de pays: la maison basque (CAUE des Pyrénées-Atlantiques, 2020) | Timber-framed upper floor, stone ground floor, white infill; timber and shutters red or green; tiled roof |
| fra-155 | L | Maison landaise (Wikipédia (fr), 2026) | Landes house: load-bearing timber frame with cob, later brick infill; three-slope roof (four in the Pays de Born), facing east with a porch (emban); airial hamlets |
| fra-156 | L | Catalogue d'exposition 07: les couvertures (Limousin) (Maisons paysannes de France, délégation Limousin, ) | Limousin roofs: steep frames once thatched, then flat hooked tile and slate; canal tile (30-35 cm) in the Vienne basin and western Limousin; tile red, brown or peach; about 100 tile works in Haute-Vienne in 1850 |
| fra-157 | L | Histoire de la maison paysanne traditionnelle (Charente house types) (Maisons paysannes de France, Poitou-Charentes, ) | House types of the Charente countryside: one-room houses, longères, deep block houses, upstairs houses with outside stair (maison à balet), axial maisons de maître of two to three storeys, closed-courtyard farms |
| fra-158 | L | Comment restaurer et adapter une maison de pays ancienne en Charente (Maisons paysannes de France, Poitou-Charentes, ) | Charente: dressed stone in the Cognac area, limestone rubble in Angoumois, granite in Confolentais; slate on maisons de maître after 1850, curved tile elsewhere; hipped roofs; lime render on house fronts, bare rubble on farm buildings |
| fra-159 | L | Architecture of France: Périgord Noir (The Connexion (press), ) | Limestone walls; lauze roofs of dry-laid limestone slabs, 800 kg to over a tonne per m2; slate in Corrèze, clay tile near Bergerac; many lauze roofs replaced by tile in the 1960s |
| fra-160 | L | Échoppes bordelaises: low-rise fixture (Invisible Bordeaux (blog), 2012) | Échoppes: single storey over a cellar, 5-6 m (single) or 8-10 m (double) wide, cream Bordeaux limestone, mostly 1850-1930, about 11,000 in the city |

- **Photographs:** none was viewed. The fetch tool returns page text, so only category trees and file names were read. No colour in this survey was checked against a photograph.
- **Texts** are summarised in the compiler's words. Most publishers state no licence on the page; the CODIFAB survey forbids reproduction and is cited for a few figures only.

## Gaps

- **No statistics on wall or roof material** of the stock. Roof shares rest on trade figures of 2011–2018; wall shares are judgement.
- **Roof forms, colours, windows, shutters, balconies, eaves:** no source. Forms and colours are judgement; the other cells are mostly empty.
- **Storeys** are not in any table opened.
- **Regional split:** nine of the thirteen metropolitan regions have their own pack (29 December 2026); Corsica, Centre-Val de Loire, Bourgogne-Franche-Comté and Pays de la Loire do not. Each region's own gaps are in its notes above.
- **Flats since 1970, offices, shops, industry:** almost no descriptive source.
- **Half-timbered houses, chalets, Basque and Alsatian houses, the overseas departments:** not surveyed.
- **Fetches that failed** (not cited): the Insee English page for the census tables (404; the French page was used); Commons categories guessed for detached houses, long farmhouses, miners' rows and large estates (404 or empty); the Chambre d'agriculture Hauts-de-France sheet on farm buildings (503); the Wallonia farm-building guide hosted in Vaud (connection reset).
