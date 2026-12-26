# Belarus (BLR): ordinary building styles

Belarus is three-quarters urban, and its towns are towns of blocks. In a 2019 household survey, 54% of households had a roof of bitumen felt, which is the flat roof of a block of flats, and 38% had concrete walls. The other 46% live under pitched roofs, and nearly four in five of those roofs are corrugated asbestos-cement sheet; metal is a fifth and tile almost absent. Walls of brick are as common as concrete, and one household in eight lives within timber walls. More than half of the floor area completed each year is now in individual houses. The national statistics office could not be reached, so the survey rests on that one household survey, a World Bank project paper and descriptions. No photograph could be viewed, and no colour is recorded.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `blr-country`.

Data: [`tables/BLR-regions.csv`](tables/BLR-regions.csv), [`tables/BLR-classes.csv`](tables/BLR-classes.csv), [`tables/BLR-sources.csv`](tables/BLR-sources.csv). Source ids such as `blr-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Belarus is surveyed as one region. A later split would start from these differences:

- **Minsk:** about 80% destroyed in the war and rebuilt in the Stalin-era manner, with the 1940s–1950s ensemble of the 15 km main avenue (blr-9, blr-18). Estates of 9 to 20 storeys from the 1960s on (blr-10), 19-storey panel towers in large numbers (blr-13), and cottage settlements outside the city (blr-10).
- **The west:** most photographs of timber houses listed on Commons are from Grodno region (blr-19). Nothing was found that describes the western towns.
- **The rural south and east:** nothing found. The survey report gives roof and wall figures by region only as "finished" or not, at close to 100% everywhere (blr-3).

## National statistics

Household survey (MICS) of 2019, 8,668 households with an answer (blr-1, blr-2). These are counts of surveyed households, not weighted, and they count households, not buildings.

| Exterior walls | Households | Share | | Roof | Households | Share |
|---|---:|---:|---|---|---:|---:|
| Concrete or reinforced concrete | 3,272 | 37.7% | | Bitumen felt (ruberoid) | 4,675 | 53.9% |
| Brick | 2,950 | 34.0% | | Asbestos-cement sheet ("slate") | 3,067 | 35.4% |
| Wood | 1,116 | 12.9% | | Metal | 830 | 9.6% |
| Covered brick or block | 972 | 11.2% | | Ceramic tile | 62 | 0.7% |
| Cement block | 226 | 2.6% | | Wood | 5 | 0.1% |
| Plastic panels | 123 | 1.4% | | Other or no answer | 29 | 0.3% |
| Other | 9 | 0.1% | | | | |

- **Reading the roofs:** felt means a flat roof. So about 54% of households are in flat-roofed blocks and 46% under pitched roofs. Of the 3,964 pitched roofs, 77.4% are asbestos-cement sheet, 20.9% metal, 1.6% tile.
- **Reading the walls:** concrete is the panel and frame block. Brick covers both brick blocks and brick houses. Wood, plastic panels (siding) and cement block are houses: together 16.9% of households. The survey does not say who lives in a house; if a third of households do, about two fifths of their houses are timber.
- **More pitched roofs than houses:** pitched roofs (46%) outnumber any likely share of houses, so a good part of the brick blocks of flats have pitched sheet roofs. The first brick mass series had them (blr-16).
- **Urban and rural:** 6,542 of the 8,668 households (75.5%) are urban by the survey's weights (blr-3).
- **Floor area:** 254 million m² of residential floor area in 2016, half of it in blocks of flats built from 1950 to 1995 (blr-4).
- **New building:** 4.23 million m² in 2022, 28.9% rural (blr-6); 4.39 million m² and 47,300 dwellings in 2024, 35.9% rural (blr-5); individual houses were 52.6% of the floor area completed in the first nine months of 2026 (blr-7).
- **Use in the tables:** the roof-material cell of `detached_house` is the pitched-roof split above. No other cell could be filled from statistics.

## `blr-country`: the classes

- **`detached_house`** (statistics for roof covering; the rest literature and judgement)
  - **Timber houses:** the traditional house is of pine or spruce logs on oak sills (blr-11), with a two-slope roof (blr-17). Blocks of timber houses were also built after the war to meet the shortage (blr-9). One household in eight still has timber walls (blr-1).
  - **Brick and block houses:** not described in any source; they are inside the brick, covered-block and cement-block rows of the table.
  - **Siding:** plastic panels were the wall of 1.4% of households in 2019 (blr-1).
  - **Recent houses:** over half of new floor area (blr-7); cottage settlements near Minsk (blr-10).
  - **Agro-towns:** 1,426 formed from 2005; about 8,000 houses built in them, of some 90 m² each, with complaints about their quality (blr-8). That is a small number beside the whole stock.
  - **Roofs:** asbestos-cement sheet on three in four pitched roofs in 2019, metal on one in five (blr-2). Metal has surely gained since; no later figure was found.
- **`terrace_row`** (judgement): no statistics. Two-storey flat-roofed panel townhouses of 105 to 120 m² are being built by the state builder on the edge of Minsk (blr-14).
- **`apartment`** (statistics for the national shares; literature for form)
  - **Types by height:** three-storey, five-storey and nine- to twelve-storey blocks of 1950 to 1995 are the types a World Bank study uses (blr-4).
  - **First mass series:** 1956 to the 1970s, 4 to 5 storeys, concrete panel or brick; one series was designed in Minsk for the republic (blr-16). The 1-464 panel series has a 2.7 m storey, cross walls at 2.7 to 3.6 m and a plan about 11.5 m deep, as recorded in Russia (blr-15).
  - **After 1960:** standard designs in large panel, brick, monolithic and volumetric-block construction; 9 to 20 storeys in the Minsk estates and in Gomel and Brest (blr-10).
  - **Now:** panel building continues. The M111-90 tower of 19 storeys is common in Minsk and other cities; a newer series reaches 19 to 24 storeys; the tallest panel blocks are 23 storeys near Minsk and 24 in Gomel (blr-12, blr-13).
  - **Stalin-era blocks:** the rebuilt centre of Minsk (blr-9, blr-18).
- **`shop_commercial`:** no source. The row is empty.
- **`office`** (literature, thin): the main avenue of Minsk and glazed banks and public buildings of the 1990s (blr-9, blr-10, blr-18).
- **`industrial`:** no source. The row is empty.
- **`rural_farm`** (literature, thin): log outbuildings (blr-11); planned village centres of the Soviet years in timber, stone and brick (blr-10); agro-towns (blr-8). Nothing on the buildings of working farms.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/BLR-sources.csv`](tables/BLR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| blr-1, blr-2 | S | MICS 2019 household file, wall and roof material (World Bank Microdata Library) | The table above |
| blr-3 | S | MICS 2019 survey findings report, table SR.2.1 | Urban and rural households |
| blr-4 | L | World Bank and GEF project paper, 2019 | Floor area; blocks of 1950 to 1995 |
| blr-5 to blr-7 | L | Myfin.by 2025 and 2023; RTVI 2026 (news reports of official figures) | New building |
| blr-8 to blr-10 | L | Wikipedia: Agrogorodok; Architecture of Belarus (English and Russian) | Agro-towns; Minsk; mass housing |
| blr-11 | L | Navumava and Ovseychik 2017 | Timber building |
| blr-12 to blr-14 | L | Nasha Niva 2026, three reports | Panel towers and townhouses |
| blr-15, blr-16 | L | World Housing Encyclopedia report 55; Wikipedia, Khrushchevka | Soviet series and their dimensions |
| blr-17, blr-18 | L | Wikipedia: Izba; Independence Avenue (Minsk) | Log house; Minsk centre |
| blr-19 to blr-22 | Ph | Wikimedia Commons: two category lists and two file pages | Where photographs are; none viewed |

- **Counting:** 22 sources, 3 of them statistics, all three from one survey. The new-building figures are official but read in news reports.
- **Photographs:** only category lists and file description pages could be read, not the images. Authors and licences are in the CSV. Nothing is copied.

## Gaps

- **No building counts at all:** not the number of houses, of blocks, their storeys or their periods. The statistics office's site did not answer.
- **Households, not buildings:** the survey over-weights big blocks and leaves out empty houses and dachas. Its counts are unweighted.
- **Roof form and colour, windows, sizes:** nothing. The pack's choices on these stay judgement.
- **Brick against concrete among blocks** can only be inferred.
- **Shops, offices outside Minsk, industry and farms:** no source.
- **Regions:** no evidence on how the west, Polesia or the east differ.
- **Refused or failed** (not cited): Belstat, four pages (no answer); the UNECE country profile at the UN digital library and at UN iLibrary (403) and its older edition in a web archive (403); Zerkalo (403); CORE (403); the Russian Museum of Ethnography, a mail.ru news page and a wiki page on the M-464 series (no answer). Two papers on folk building, from Minsk and Brest, were fetched but gave no usable text.
