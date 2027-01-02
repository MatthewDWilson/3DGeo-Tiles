# Ukraine (UKR): ordinary building styles

Ukraine's households are split almost evenly between flats and houses: in 2021, 47.3% lived in flats and 49.1% in single-family houses (ukr-4). The flats are in about 200,000 apartment buildings, nearly two thirds of them built from the 1960s to the 1980s as standard series in brick or concrete panel: five-storey walk-ups first, then blocks of nine to sixteen storeys (ukr-4, ukr-5). The house is single-storey, of brick, block, stone or clay, and its roof is grey corrugated fibre-cement sheet, which covers more than 70% of the country's roofs (ukr-2, ukr-6). Only about one household in eight lives in a dwelling built since 1991 (ukr-3). Dwelling type, building age and the main roof and wall materials rest on statistics; roof forms, colours, windows and every non-residential class are the compiler's judgement or are left empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The sources describe the stock before 2022; about 13% of it has since been damaged or destroyed (ukr-16), which this page does not cover.

Data: [`tables/UKR-regions.csv`](tables/UKR-regions.csv), [`tables/UKR-classes.csv`](tables/UKR-classes.csv), [`tables/UKR-sources.csv`](tables/UKR-sources.csv). Source ids such as `ukr-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `ukr-country`: Ukraine | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | low |

The parts that differ most, and would be the first regions in a later split:

- **The west** (Lviv, Chernivtsi, Transcarpathia): towns built under Austria and Poland, and log houses with shingle roofs in the Carpathians (ukr-9, ukr-12).
- **The forest north** (Polissia): timber houses left unplastered (ukr-9, ukr-10).
- **The steppe south and centre:** clay-on-frame and clay-block houses, whitewashed (ukr-10, ukr-11). The compiler expects sawn shell-limestone walls on the Black Sea coast, but no source opened describes them.
- **Kyiv and the largest cities:** 81.8% of households in big cities live in flats, against 5.5% or fewer in rural areas (ukr-4).

Climate classes (`Dfb`, `Dfa`, `BSk`, `Cfa`) are the compiler's; no source opened states them.

## National statistics

Households by type of dwelling, State Statistics Service survey of November 2021, as reported by ukr-4:

| | All | Big cities | Small cities | Rural |
|---|---:|---:|---:|---:|
| Flat | 47.3% | 81.8% | 48.1% | – |
| Single-family house | 49.1% | – | about 50% | 94.5% |

Households by decade in which their dwelling was built, the same survey for 2021 (ukr-3). The source is a slide of one oblast's statistics office that shows the national series beside the oblast's; which series is which was worked out from the slide's own text, so read it with that in mind.

| 1940s and earlier | 1950s | 1960s | 1970s | 1980s | 1991–2000 | 2001 and later |
|---:|---:|---:|---:|---:|---:|---:|
| 6.1% | 12.1% | 21.5% | 23.6% | 23.6% | 9.8% | 3.3% |

- **Check:** ukr-4 gives 73% of urban households in dwellings of the 1960s to 1980s and 16% in dwellings of the 1950s or earlier, which agrees.
- **Apartment buildings:** about 88% date from before 1991 (ukr-4, from the fourth damage and needs assessment). Urban building in 1990 was about 15% of one to four storeys, 34% of five, 30% of nine or ten, and 21% taller blocks and other kinds (ukr-4).
- **Stock:** about 1.0 billion m² in 2020; apartment buildings hold about 60% of the floor area (ukr-4, ukr-5).

Main material of the dwelling, MICS 2012, 11,321 households (ukr-1, ukr-2). These are unweighted counts of a sample, not population estimates, and they pool houses with flats.

| Roof | Share | Wall | Share |
|---|---:|---|---:|
| Fibre-cement sheet | 58.4% | Brick | 54.6% |
| Concrete | 31.0% | Cement block | 15.6% |
| Metal sheet | 7.9% | Stone with lime or cement | 10.9% |
| Ceramic tile | 2.1% | Wood | 6.0% |
| Wood | 0.5% | Concrete | 5.2% |
| | | Adobe, covered or bare | 4.2% |
| | | Stone with mud | 2.7% |

- **How the tables use them:** concrete roofs are taken to be blocks of flats. That leaves about a third of flats and nearly all houses under pitched roofs, mostly fibre-cement. Metal is raised a little for re-roofing since 2012. These steps are judgement.
- **Caution:** "stone" may include brick in some answers, and panel blocks may sit under "cement block" or "concrete".

## `detached_house`

- **Form:** one storey, sometimes with an attic room; two storeys in houses built since the 1990s (ukr-5, ukr-13). The traditional roof has four slopes; the two-slope roof with a gable window is newer (ukr-10). The hip and gable shares in the table are judgement.
- **Walls:** brick is the main material, then block, stone, wood and clay (ukr-1). The older house is clay on a timber frame or clay block, whitewashed, with colour around the windows, doors and base (ukr-9, ukr-10, ukr-11). Houses built after 1945 are brick or block with pitched roofs (ukr-13). Timber dominates in the forest north and the Carpathians (ukr-10, ukr-12).
- **Roof:** corrugated fibre-cement sheet first, then metal; clay tile is rare (ukr-2, ukr-6). Thatch and shingle were the old coverings and survive in traces (ukr-9, ukr-12).
- **Eras:** private houses fall into those before 1960 of clay, straw, wood and brick; brick or wood houses of the 1960s; one-storey rural houses of the 1970s and 1980s; larger brick or block cottages from the 1980s on; and insulated houses since 2000 (ukr-5).
- **Left empty:** windows, shutters, eaves, storey height and footprint. Colours are judgement from descriptions: white silicate brick, red brick, whitewash, grey sheet.

## `terrace_row`

No source describes row houses, and the row is empty. The compiler expects old town houses in the western cities and townhouse estates built since about 2005; neither is evidenced.

## `apartment`

- **Before 1920:** low and mid-rise brick blocks with thick red-brick walls, ceilings of three to four metres and moulded street fronts (ukr-5).
- **1930s to 1950s (stalinka):** brick, red before the war and white silicate after, with stucco on the better blocks and ceilings of about 3.1 m; two- and three-storey standard blocks until about 1960 (ukr-5, ukr-8).
- **Mid-1950s to 1970s (khrushchevka):** four and five storeys, no lift, ceilings of 2.5 m, in concrete panel (series 1-464 and others) or brick (series 1-447, which had pitched roofs); some panels are faced in ceramic tile, and brick fronts are ceramic or silicate (ukr-4, ukr-5, ukr-7).
- **Late 1960s to 1980s:** nine to sixteen storeys in panel, brick or block, flat roofs with bitumen and internal drains (ukr-4, ukr-5).
- **Since 2000:** taller frame buildings with better insulation; about 12% of apartment buildings (ukr-4, ukr-5).
- **Roofs:** about 60% flat by the reading of ukr-2 above; the rest pitched, mostly fibre-cement.
- **Condition:** in a sample of 300 blocks in three western oblasts, three quarters had no insulation and 4% were fully insulated (ukr-14), so the original brick or panel still shows on most.
- **Judgement:** the split between panel and brick, and all colours.

## `shop_commercial`, `office`, `industrial`

No source was found for any of the three, and the rows are empty. The pack's looks for them are judgement.

## `rural_farm`

- **Farmstead:** the family farm once had a threshing barn (klunia or stodola), a stable and a separate store; collectivisation removed most of them from family holdings (ukr-10).
- **Collective farms:** standard buildings of concrete and block (ukr-10).
- **Roofs:** fibre-cement is assumed to lead, as it does nationally (ukr-6). All shares in the row are judgement.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/UKR-sources.csv`](tables/UKR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ukr-1, ukr-2 | S | MICS 2012 Ukraine, wall and roof material | Materials of dwellings |
| ukr-3 | S | Zhytomyr statistics office, households and housing 2021 | Dwellings by decade built, national |
| ukr-4 | L | UN-Habitat, Housing Provision and Outcomes in Ukraine | Dwelling type, eras, storeys, series |
| ukr-5 | L | IEA, Rebuilding Ukraine with Energy Efficiency | Archetypes, number of blocks |
| ukr-6 | L | Kyiv Post, quoting UNEP | Asbestos-cement roofs |
| ukr-7, ukr-8 | L | Wikipedia: Khrushchevka, Stalinka | Apartment series |
| ukr-9 to ukr-12 | L | Wikipedia, Encyclopedia of Ukraine, Earth Architecture | Traditional houses and farmsteads |
| ukr-13 | L | Malaia, Housing Rural Ukraine | Rural houses after 1945 |
| ukr-14 to ukr-16 | L | Habitat for Humanity, Humanitarian Media Hub, Housing Europe | Condition, age, damage |
| ukr-17 to ukr-20 | Ph | Wikimedia Commons, three categories and one file | Where photographs are |

- **Photographs:** only the pages were read. The tool used could not show the images, so no colour or form in the tables rests on a photograph, and none is copied.
- **Texts:** all summarised in the compiler's words.

## Gaps

- **No count of buildings by type, storeys or wall material.** The State Statistics Service's site did not answer (three pages timed out), so its housing-stock tables were not opened. `stock_share` is empty in every row.
- **Materials are from one 2012 sample,** unweighted and not split between houses and flats. The apportioning to houses and flats is judgement.
- **Panel against brick** in apartment blocks is not known.
- **Colours, windows, eaves, storey heights and footprints** have no evidence; the colours given are judgement and the rest is empty.
- **Shops, offices and industry:** nothing found. **Row houses:** nothing found.
- **Regions:** the west, the south and the forest north are described in words only.
- **Refused or failed fetches** (not cited): three pages of the State Statistics Service (no answer); GlobalSecurity on Brezhnev-era blocks (403); an article on the colours of vernacular houses in a Polish repository (403); the Habitat for Humanity report itself (over the size limit; its news page is cited).
