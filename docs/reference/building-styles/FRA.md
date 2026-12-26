# France (FRA): ordinary building styles

France is a country of houses outside its big cities and of flats inside them: 54.4% of its 38.6 million dwellings are houses, but only 19% in the Paris urban unit and 89% outside urban units (fra-1). The ordinary house is a rendered masonry *pavillon* under a clay-tile roof; clay tile covers about three houses in four (fra-10). Slate replaces tile in the west, the Ardennes and the mountains, canal tile takes over south of a line from Nantes to Grenoble, and brick shows in the north (fra-11, fra-20, fra-22, fra-25). The cities hold old rendered and stone-fronted apartment buildings, Paris its zinc mansards, and every large town a ring of post-war bars and towers (fra-18, fra-27). The census gives dwelling type and age well; it records no wall or roof material, so every material share below comes from trade figures or is the compiler's estimate.

**Status:** desk research by a software agent, 25 December 2026, at country level only. Not checked by a person. See the [method](README.md).

Data: [`tables/FRA-regions.csv`](tables/FRA-regions.csv), [`tables/FRA-classes.csv`](tables/FRA-classes.csv), [`tables/FRA-sources.csv`](tables/FRA-sources.csv). Source ids such as `fra-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `fra-country`: France | whole country (metropolitan) | This survey was asked for at country level. Rendered houses under clay tile are the common ground. | none | medium |

**Parts of the country that differ most** and would become regions in a fuller survey:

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

- **Photographs:** none was viewed. The fetch tool returns page text, so only category trees and file names were read. No colour in this survey was checked against a photograph.
- **Texts** are summarised in the compiler's words. Most publishers state no licence on the page; the CODIFAB survey forbids reproduction and is cited for a few figures only.

## Gaps

- **No statistics on wall or roof material** of the stock. Roof shares rest on trade figures of 2011–2018; wall shares are judgement.
- **Roof forms, colours, windows, shutters, balconies, eaves:** no source. Forms and colours are judgement; the other cells are mostly empty.
- **Storeys** are not in any table opened.
- **Regional split:** not attempted. Counts of houses by region and department exist at Insee and were not fetched.
- **Flats since 1970, offices, shops, industry:** almost no descriptive source.
- **Half-timbered houses, chalets, Basque and Alsatian houses, the overseas departments:** not surveyed.
- **Fetches that failed** (not cited): the Insee English page for the census tables (404; the French page was used); Commons categories guessed for detached houses, long farmhouses, miners' rows and large estates (404 or empty); the Chambre d'agriculture Hauts-de-France sheet on farm buildings (503); the Wallonia farm-building guide hosted in Vaud (connection reset).
