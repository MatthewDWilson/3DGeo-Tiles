# Lithuania (LTU): ordinary building styles

Lithuania looks different depending on what is counted. By buildings it is a country of small private houses: the property register holds about 530,000 one- and two-apartment buildings, 93% of all residential buildings, with about 130 m² of floor area each. By people it is a country of flats: 59% of residents live in one, half of the whole population in a building of ten or more dwellings, and over half of the 41,000 multi-apartment buildings date from 1961 to 1992. Statistics give the type of building, its size band and, for blocks and offices, its period. Nothing published that could be opened records wall material, roof form, roof covering or colour, and no photograph could be viewed, so those cells are empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `ltu-country`.

Data: [`tables/LTU-regions.csv`](tables/LTU-regions.csv), [`tables/LTU-classes.csv`](tables/LTU-classes.csv), [`tables/LTU-sources.csv`](tables/LTU-sources.csv). Source ids such as `ltu-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Lithuania is surveyed as one region. A later split would start from these differences:

- **Vilnius and its suburbs:** the large Soviet estates, such as Lazdynai with about 31,000 people (ltu-21); more than 100 timber villas of 1890 to 1910 and interwar brick villas in Žvėrynas (ltu-23); suburbs reaching about 30 km out, the fastest-growing settlements in the country (ltu-12).
- **Kaunas:** about 12,000 buildings of 1919 to 1940, some 7,000 of them residential, mostly single-family houses to standard designs, with apartment houses beside them (ltu-22).
- **The coast and the Curonian Spit:** timber fishermen's homesteads (ltu-26). No source on Klaipėda was opened.
- **The ethnographic regions** (Aukštaitija, Žemaitija, Dzūkija, Suvalkija, Lithuania Minor; ltu-24): farmhouses are said to differ between them, but no source that describes the difference could be opened.

## National statistics

Residential buildings in the property register (ltu-5; multi-apartment buildings as at the end of 2019, ltu-4):

| Kind of building | Buildings | Share | Floor area | Mean per building |
|---|---:|---:|---:|---:|
| One- and two-apartment buildings | 529,592 | 92.8% | 69.5 million m² | about 130 m² |
| Multi-apartment, under 1,000 m² | 24,113 | 4.2% | 9.3 million m² | about 390 m² |
| Multi-apartment, 1,000 to 5,000 m² | 15,072 | 2.6% | 37.8 million m² | about 2,500 m² |
| Multi-apartment, over 5,000 m² | 1,836 | 0.3% | 12.3 million m² | about 6,700 m² |

Period of construction, by count of buildings (ltu-4, ltu-7):

| Period | Multi-apartment buildings | Office buildings |
|---|---:|---:|
| to 1900 | 3.7% | 2.2% |
| 1901–1960 | 31.4% | 20.3% |
| 1961–1992 | 55.3% | 60.7% |
| 1993–2005 | 4.3% | 9.1% |
| 2006 and later | 5.3% (to 2019) | 7.7% (to 2024) |

- **Dwellings, 2011 census (ltu-1):** 1,374,233, of which 36.2% in one-dwelling buildings, 4.0% in two-dwelling buildings and 59.6% in buildings of three or more. 14.4% of dwellings were unoccupied, and 18.5% of those in one-dwelling buildings.
- **People, 2023 (ltu-2):** 34.4% in detached houses, 4.8% in semi-detached or terraced houses, 9.4% in flats in buildings of under ten dwellings, 49.9% in flats in larger buildings. In cities 84% live in flats; in rural areas 61% live in houses. In 2015 the shares were 36.1%, 6.3%, 8.1% and 49.3% (ltu-3).
- **Whole stock by floor area (ltu-6):** 201.7 million m², of which one- and two-apartment buildings 34%, multi-apartment 29%, industrial 18%, administrative 5%. About 17% is from before 1961 and 58% from 1961 to 1992. The register held 2.654 million buildings of all kinds in 2024 (ltu-7).
- **Use in the tables:** `stock_share` is the share of residential buildings. The `eras` cells of `apartment` and `office` are the counts above. There is no such table for houses.

## `ltu-country`: the classes

- **`detached_house`** (statistics for type; the rest literature and judgement)
  - **Pre-war farmstead houses:** in 1967 there were still 264,000 single farmsteads, 73.9% of rural houses; about 115,000 were cleared between 1967 and 1991 (ltu-11, ltu-12). What is left of them is the old timber village house (ltu-27, ltu-28; photographs listed, not viewed).
  - **Soviet-era houses:** after a short try at flats in the villages, collective-farm settlements were built with single-storey brick houses on plots; free-standing houses were 60% of housing built there in 1974–75 (ltu-11). Private building in towns was restricted from the 1960s (ltu-14).
  - **The Alytus house:** a timber-framed panel house made in a factory at Alytus, Scandinavian in its model (ltu-11, ltu-15); said to stand in almost every town (ltu-16). No count could be opened.
  - **After 1990:** very large private houses, some of 500 to 700 m² and many left unfinished, mark the early 1990s (ltu-14). Suburban building has continued since (ltu-12).
  - **Roofs:** about 1 million tonnes of asbestos-cement products were in place, and only 6% had been removed by 2014; rural owners are paid to replace such roofs (ltu-17). Asbestos-cement was banned in 2002 (ltu-18). So corrugated fibre-cement sheet is still the usual roof of houses built before 1990. No share is known.
- **`terrace_row`** (statistics, thin)
  - Not counted apart from houses. Two-dwelling buildings hold 4.0% of dwellings (ltu-1); 4.8% of people live in semi-detached or terraced houses (ltu-2).
  - Semi-detached and terraced houses were added to farm settlements in the later Soviet years (ltu-11). Recent row houses were not found in any source.
- **`apartment`** (statistics for count, size and period)
  - **Most blocks are small:** 59% of multi-apartment buildings have under 1,000 m². Late-Soviet rural blocks held 4 to 8 households (ltu-12); early experimental settlements used two- and three-storey blocks (ltu-11).
  - **A third are from before 1961** by count, though they hold far fewer people than the later estates.
  - **1961 to 1992:** prefabricated concrete blocks, mostly 5 to 12 storeys (ltu-9, ltu-10). The first Soviet mass series were 4 to 5 storeys, panel or brick (ltu-20); the common 1-464 panel series has a 2.7 m storey and cross walls at 2.7 to 3.6 m, as recorded in Russia (ltu-19).
  - **Since 1993:** under 10% of buildings by count to 2019. About 107,000 dwellings of all kinds were built in 2011 to 2021 (ltu-10).
  - Brick against panel is not recorded anywhere that could be opened. Commons has separate categories for brick and panel blocks (ltu-29).
- **`shop_commercial`:** no source. The row is empty.
- **`office`** (statistics for period only): 10,505 office buildings of about 1,000 m² on average, three in five from 1961 to 1992 (ltu-7). The first multi-storey offices of Kaunas are interwar (ltu-22).
- **`industrial`:** 35.5 million m², 18% of all floor area (ltu-6). Production complexes of former collective farms are largely abandoned and collapsing (ltu-13). Nothing on form.
- **`rural_farm`:** old farmsteads as above; 750 collective and 275 state farms in 1989, with 1,086 central settlements (ltu-11, ltu-12), whose farm buildings are now often empty (ltu-13).

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LTU-sources.csv`](tables/LTU-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ltu-1 | S | Eurostat, 2011 census, dwellings by type of building | Dwellings by building type; vacancy |
| ltu-2, ltu-3 | S | Eurostat, EU-SILC, people by dwelling type, 2023 and 2015 | House or flat, by degree of urbanisation |
| ltu-4 | L | Monstvilas and others 2023, multi-apartment buildings | Register counts by size and period |
| ltu-5 | L | Monstvilas and others 2023, one- and two-apartment stock | Count and area of houses |
| ltu-6 | L | Prozuments and others 2023 | Whole stock by use and period |
| ltu-7 | L | Bliūdžius and others 2024 | Office buildings by period |
| ltu-8 | L | World Bank 2014, energy-efficiency case study | Blocks by period (an older count) |
| ltu-9, ltu-10 | L | Chandrasekaran and others 2021; Tupėnaitė 2022 | Soviet blocks described |
| ltu-11, ltu-12 | L | Drėmaitė; Kriaučiūnas and others 2025 | Rural settlements and houses |
| ltu-13 | L | Marcinkevičius and Karvelytė-Balbierienė 2017 | Abandoned farm complexes |
| ltu-14 | L | Šukys, TU Delft thesis | Houses of the early 1990s |
| ltu-15, ltu-16 | L | Babrauskas 2022 (abstract); LRT 2025 | The Alytus house |
| ltu-17, ltu-18 | L | National Audit Office 2015; Šeškauskas 2001 | Asbestos-cement roofing |
| ltu-19, ltu-20 | L | World Housing Encyclopedia report 55; Wikipedia, Khrushchevka | Soviet series and their dimensions |
| ltu-21 to ltu-26 | L | Wikipedia: Lazdynai, Modernist Kaunas, Žvėrynas, Cultural regions, Architecture of Lithuania, Nida | Places that differ |
| ltu-27 to ltu-31 | Ph | Wikimedia Commons: three category lists and two file pages | Where photographs are; none viewed |

- **Counting:** 31 sources, 3 of them statistics. Four papers (ltu-4 to ltu-7) reproduce register tables and are the strongest evidence after Eurostat.
- **Photographs:** only category lists and file description pages could be read, not the images. Authors and licences are in the CSV. Nothing is copied.

## Gaps

- **Wall and roof material, roof form and colour** are not in any source opened. The pack's choices on these stay judgement.
- **Houses by period** were not found; only the whole stock by floor area (ltu-6).
- **Brick against panel** among Soviet blocks is not recorded; nor are storeys, except in words.
- **Shops, industrial and farm buildings:** no counts by kind and no description.
- **The ethnographic regions and Klaipėda** are named but not described.
- **Refused or failed** (not cited): Statistics Lithuania's census and yearbook pages (403); the OECD housing report (403); the National Audit Office site (403); the government document store (403); the Universal Lithuanian Encyclopedia (403); Eurostat's Statistics Explained (closed until 4 January); a Heidelberg journal (bot check); a Vilnius Tech journal (connection reset); Structurae (403); 15min (403). One TU Delft thesis on Vilnius blocks gave no readable text.
- **Second-hand statistics:** ltu-4 to ltu-8 quote the register; the register's own tables were not opened. The 2021 census was not reached, so dwelling counts are from 2011.
