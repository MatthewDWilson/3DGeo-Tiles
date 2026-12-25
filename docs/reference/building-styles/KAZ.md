# Kazakhstan (KAZ): ordinary building styles

By count, Kazakhstan is a country of single-family houses: the housing register held 2,594,614 residential houses on 1 January 2026, and 2,295,016 of them (88.5%) were individual houses. Most are single-storey, rendered or whitewashed, and roofed in grey corrugated fibre-cement sheet. Their walls are adobe, cinder block, reed panel or timber in seven cases in ten, and brick or stone in the rest. By people it is the reverse: the 2021 census found more dwellings in apartment buildings than in houses, and those buildings are only 68,445 houses of six flats or more. Their main wall is brick, not panel: brick or stone is 39% of the floor area of multi-flat houses, cast concrete 22% and large panel 8%. Wall material, building kind and age rest on the register. Roof forms, colours, windows and every non-residential class are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `kaz-country`.

Data: [`tables/KAZ-regions.csv`](tables/KAZ-regions.csv), [`tables/KAZ-classes.csv`](tables/KAZ-classes.csv), [`tables/KAZ-sources.csv`](tables/KAZ-sources.csv). Source ids such as `kaz-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Kazakhstan is surveyed as one region. A later split would start from these differences:

- **The south (Turkistan, Shymkent, Zhambyl, Kyzylorda, Almaty region):** the most houses of any regions, 340,000 in Turkistan and 282,000 in Almaty region (kaz-3). Mud-brick houses grouped round a courtyard are the tradition (kaz-14).
- **The north and east:** timber houses and reed-panel houses of the 1950s; about 10,000 reed houses were built in 1955 to 1957 (kaz-14). The register does not count either.
- **The Caspian west:** Aktau is a planned city of numbered microdistricts begun in 1958, with nine-storey blocks (kaz-18). Shell-rock walls are 1,463 houses in the whole register (kaz-1).
- **Astana and Almaty:** all 31 buildings of 100 m or more, 20 of them in Astana (kaz-17); Almaty builds for strong earthquakes (kaz-9, kaz-15).

## National statistics

Residential houses in the housing register, 1 January 2026 (kaz-1):

| Kind of house | Houses | Share | Towns | Villages | Survey class |
|---|---:|---:|---:|---:|---|
| Individual house | 2,295,016 | 88.5% | 945,317 | 1,349,699 | `detached_house` |
| Two flats | 198,050 | 7.6% | 51,452 | 146,598 | `terrace_row` |
| Three to five flats | 33,103 | 1.3% | 18,388 | 14,715 | `terrace_row` |
| Six flats or more | 68,445 | 2.6% | 57,793 | 10,652 | `apartment` |
| **All** | **2,594,614** | **100%** | 1,072,950 | 1,521,664 | |

Outer walls (kaz-1). The first two columns count houses, the last two floor area:

| Wall material | Individual houses | Multi-flat houses | Area, individual | Area, multi-flat |
|---|---:|---:|---:|---:|
| Brick or stone | 27.1% | 34.3% | 34.9% | 39.3% |
| Large panel | 0.1% | 2.6% | 0.1% | 7.8% |
| Frame and panel | 0.5% | 0.9% | 0.4% | 0.4% |
| Large block | 0.2% | 1.2% | 0.2% | 1.0% |
| Cast concrete | 0.9% | 7.8% | 1.1% | 22.1% |
| Shell rock | 0.1% | 0.0% | 0.1% | 0.0% |
| Other materials (adobe, cinder block, timber, reed panel and so on) | 71.1% | 53.1% | 63.2% | 29.3% |

- **Adobe** is named only in the table by year: 637,610 houses, 24.6% of all, and 38% of those from before 1971 (kaz-1).
- **Floor area:** 447.3 million m², 297.9 million of it in towns; 221.1 million m² in individual houses and 226.2 million in multi-flat houses (kaz-1, kaz-2). An individual house has 96 m² on average.
- **Flats:** 3.9 million in multi-flat houses, 3.4 million of them in towns (kaz-1). The 2021 census counted 5.61 million dwellings, 2.4 million in individual houses and 3.0 million in apartment buildings (kaz-4).
- **Heating:** 46% of floor area has central heating, 67% in towns and 5% in villages (kaz-2); 2.3 million dwellings burn solid fuel in a stove (kaz-4), so most houses have a chimney.

Year of commissioning, by count (kaz-1):

| Period | Individual houses | Multi-flat houses | Adobe houses | Brick or stone houses |
|---|---:|---:|---:|---:|
| to 1970 | 27.0% | 37.1% | 38.2% | 15.6% |
| 1971 to 1990 | 22.8% | 43.3% | 24.3% | 22.3% |
| 1991 to 2005 | 14.8% | 7.9% | 16.2% | 13.9% |
| 2006 to 2025 | 33.9% | 11.2% | 19.7% | 46.5% |
| no year | 1.5% | 0.5% | 1.6% | 1.7% |

- **What it says:** a third of the houses are new since 2006, and brick took over from adobe: in 2021 to 2025, 80,336 brick houses were commissioned against 9,408 of adobe.
- **A household sample of 2015** (kaz-5, kaz-6, kaz-7; 16,500 households, unweighted counts, flats included). Roofs: fibre-cement sheet 53.8%, cement 28.3%, metal or profiled sheet 14.2%, shingles 1.9%, ceramic tile 1.1%. Walls: brick 28.6%, cement blocks 27.9%, stone in mortar 11.4%, covered adobe 11.0%, cement 5.0%, slag block 3.2%, timber 3.3%.
- **A hazard model** built on the 2020 building census gives 2,378,980 residential buildings: adobe 34.5%, wood 28.1%, masonry 25.8%, steel 8.3%, concrete frame 1.7%, precast concrete 1.5% (kaz-8). Its wood and steel classes do not agree with the 3.3% of timber walls in the household sample; they probably hold the register's 'other materials'.

## `kaz-country`: the classes

- **`detached_house`**
  - **The ordinary house:** one storey, adobe or block under render and limewash, or brick; a two-pitch or hipped roof of grey fibre-cement sheet. Adobe walls need render and wide eaves (kaz-12). Asbestos cement was still in heavy use in 2003 (kaz-13).
  - **Since 2006:** brick, and 'other materials' that the register does not name (kaz-1); metal tile came in the early 1990s (kaz-20). The two-storey brick 'cottage' is judgement: no source gives storeys.
  - **Not known:** storeys, roof form, colours, windows. The one house photograph could not be viewed (kaz-22).
- **`terrace_row`**
  - Two-flat houses are 198,050, three quarters of them in villages (kaz-1): the state-farm house for two families. Newer townhouses cannot be told apart in the register; multi-flat houses of all kinds commissioned since 2006 are 33,674.
- **`apartment`**
  - **Walls:** brick or stone first, then cast concrete, then panel (table above). Sand-lime brick is the white brick of Soviet blocks (kaz-19).
  - **Soviet blocks:** five-storey series from 1956, with regional series for Kazakhstan; the brick series had pitched roofs (kaz-11). Panel blocks of Almaty and the south have 5 or 9 storeys, sections of about 35 by 13 m, 3 m a storey (kaz-9); series 1-464c is about 89 by 11.5 m with windows 10 to 15% of the wall (kaz-10).
  - **Cities:** Almaty built about 1.4 million m² in 1966 to 1971 (kaz-15); Astana's first high-rise districts date from 1963 (kaz-16).
  - **Not known:** storeys of the stock, the share of flat roofs, finishes and colours.
- **`shop_commercial`**, **`industrial`**
  - Nothing found. The rows are judgement.
- **`office`**
  - Towers only: 21 to 75 floors, 1974 to 2025; about a quarter of the buildings over 100 m are housing (kaz-17).
- **`rural_farm`**
  - Village houses as above: 72% of the 1.35 million village houses are of adobe or 'other materials' (kaz-1). Livestock sheds, sheep winterings and grain stores were not described by any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/KAZ-sources.csv`](tables/KAZ-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| kaz-1 | S | Bureau of National Statistics, housing stock at 1 January 2026, tables | Houses by kind, wall, year, size |
| kaz-2, kaz-3 | S | The same, publication page for 2025 and news release for 2024 | Headline figures, regions |
| kaz-4 | S | inbusiness.kz, report of the 2021 census | Dwellings by kind, sizes, stoves |
| kaz-5, kaz-6, kaz-7 | S | MICS 2015, roof and wall variables and catalogue entry | Roof and wall material of households |
| kaz-8 | L | Scaini and others 2024, exposure database for Central Asia | Buildings by structural class |
| kaz-9, kaz-10 | L | World Housing Encyclopedia reports 32 and 55 | Panel blocks |
| kaz-11 to kaz-13, kaz-18 to kaz-20 | L | Russian Wikipedia: Хрущёвка, Саман, Шифер, Актау, Силикатный кирпич, Металлочерепица | Types and materials |
| kaz-14 | L | Yussupov and Yussupova 2022 | Houses of the south, reed houses |
| kaz-15 to kaz-17, kaz-21 | L | English Wikipedia: Almaty, Astana, tallest buildings, architecture | Cities and towers |
| kaz-22 to kaz-25 | Ph | Wikimedia Commons: one file page and three categories | Reference only |

- **Photographs:** only the pages were read; no image could be viewed, so no colour or form rests on a photograph. Nothing is copied.
- **Texts and tables** are summarised in the compiler's words. The statistics pages state no licence.

## Gaps

- **Storeys** are in no source: not for houses, not for blocks.
- **Roof form, roof colour, wall colour, windows, eaves:** judgement throughout. Roof material rests on one household sample of 2015 that pools houses and flats.
- **'Other wall materials'** are 71% of individual houses, and only adobe is split out. Cinder block, timber, reed panel and aerated block are not counted.
- **The sources disagree on timber** (28% of buildings in kaz-8, 3% of households in kaz-6).
- **Shops, offices, industry and farm buildings:** no statistics and no description.
- **Regions:** the register has every table by region, but they were not read.
- **Fetches that failed** (not cited):
  - The census volume on housing characteristics (Bureau of National Statistics, 2023): the file was fetched but its text could not be decoded.
  - The exposure report of the World Bank's Central Asia risk programme (403), the Global Earthquake Model page on construction practice in Central Asia (404), the UN country profile of the housing sector (403), an energy-efficiency study of the residential sector (403).
  - World Housing Encyclopedia category page for Kazakhstan (404); the World Monuments Fund page on steppe architecture held no text.
