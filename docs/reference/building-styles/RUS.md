# Russia (RUS): ordinary building styles

Most Russians live in flats: a 2020 survey put 65% of people in apartments, 31% in private houses and 4% in dormitories. The flats are in standard-series blocks that look alike from Kaliningrad to Vladivostok: five-storey brick and panel walk-ups of 1956 to the 1970s, nine- to seventeen-storey panel and block slabs of 1965 to the 1990s, rendered brick blocks with pitched roofs from before 1961, and, since 2000, towers of 17 storeys and more. Around and between them stand single-storey houses, half of whose floor area was still in timber in 2015: log houses with three windows to the street, boarded or re-clad in siding, and newer houses of brick and block. **No official statistics could be opened for this page:** the statistics office's site and every other address in the .ru domain failed to answer. The figures below come from journal articles and encyclopedia pages that quote censuses, and every share in the tables is judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `rus-country`.

Data: [`tables/RUS-regions.csv`](tables/RUS-regions.csv), [`tables/RUS-classes.csv`](tables/RUS-classes.csv), [`tables/RUS-sources.csv`](tables/RUS-sources.csv). Source ids such as `rus-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Russia is surveyed as one region, which is too coarse. A later split would start from these differences:

- **The north, Siberia and the Far East:** the most timber. In 81 large cities in 2015 wooden buildings held 9.5% of living space on average, but 14% in the European north, 19.8% in Siberia and 11.4% in the Far East (rus-1). In the north the house and its yard stand under one roof, often on two floors (rus-12).
- **The south and the North Caucasus:** stone and brick (11% stone in the cities of rus-1); houses along the street with an open, fenced yard (rus-12). Brick houses are commoner in the centre and south (rus-3).
- **Moscow:** about 100 of the 104 buildings of 150 m and more (rus-22); its own panel series, some in great numbers (rus-7, rus-8); the first townhouses (rus-20).
- **Seismic east and south:** panel series 122, 135 and 1-464c, by the source 20 to 100% of housing in such zones (rus-10).
- **Not surveyed:** Saint Petersburg's courtyard tenements, Kaliningrad, the Arctic towns.

## Figures found

None of these is a table from the statistics office; each is as reported by the source named.

| Figure | Value | Source |
|---|---|---|
| People in flats, private houses, dormitories (survey, 2020) | 65%, 31%, 4% | rus-3 |
| Housing stock per person, 2023 and 2024 | 28.8 and 29.4 m² | rus-2 |
| Urban RSFSR, 1989 census: people behind concrete, stone or brick, and wooden outer walls | 40%, 41%, 15% | rus-1 |
| Urban RSFSR, 1989: people in housing built before 1941, and in the 1950s to 1980s | 7.3%, 89.2% | rus-1 |
| Wood in the living space of individual houses, 2015 | 50% | rus-1 |
| Wooden share of state-owned urban floor space, 1953 | 37% | rus-9 |
| Floor area of the four- and five-storey first mass series in Russia (2008 data) | about 230 million m² | rus-5 |
| Housing completed in buildings of 17 floors and more, 2009 and 2019 | 12.1%, 26.0% | rus-4 |
| Housing completed in buildings of one to three floors, 2009 and 2019 | 51.9%, 49.7% | rus-4 |
| Individual houses in the floor area completed in 2024 | about 58% | rus-4 |
| Urban families with a dacha, 1993 to 1994 | about one in four | rus-18 |

- **How to read them:** the stock is Soviet in its flats (nine in ten urban people in 1989 lived in post-1950 buildings), brick is as common as concrete in it, and new building has split into towers and private houses.
- **The official stock leaves out** summer garden houses (rus-2), so dachas are in no housing figure although they stand in every building-footprint layer.

## `rus-country`: the classes

- **`detached_house`**
  - **The log house (izba):** pine or spruce logs; one main room 4 to 5 m wide, or two rooms behind a five-wall plan; a two-pitch roof; three windows to the street, four in the Volga region and the north from about 1900 (rus-12). Board cladding spread from the later 19th century (rus-12). Carved window surrounds are openwork in the north and Volga region and relief-cut in the centre (rus-13).
  - **Paint:** one photograph page describes country houses near Omsk in bright blue and green (rus-26). No other colour evidence was found.
  - **Factory timber houses:** single-storey panel houses of about 14 by 11 m, 2.7 m a storey, in the forest regions (rus-11).
  - **Roofs:** corrugated asbestos-cement sheet through the 20th century (rus-14), sheet metal and, from the early 1990s, pressed metal tile, which needs 14° or more (rus-15). Vinyl siding is the usual re-cladding (rus-16).
  - **New houses:** private building boomed from the 1990s, mostly at the edge of large cities (rus-3); the law allows three storeys (rus-19).
  - **Dachas:** plots of about 600 m²; Soviet rules allowed one storey and 25 m² of living area, which produced the steep mansard roof; much larger since the late 1980s; mostly timber (rus-18, rus-27).
- **`terrace_row`**
  - Low post-war houses of one to three storeys and 8 to 18 flats, in hollow brick or slag block, stand between this class and the next (rus-9). Townhouses date from 1995 and the 2000s, mainly round Moscow (rus-20). No count was found.
- **`apartment`**
  - **Before 1961:** brick, red before the war and white sand-lime after, rendered; 2 to 10 storeys; pitched timber roofs under sheet iron or asbestos-cement sheet; storeys of about 3 m (rus-9, rus-17).
  - **1956 to the 1970s:** five storeys, the most allowed without a lift (rus-7); large panel, block and brick; series 1-464 and 1-335 the commonest panels and 1-447 the commonest brick, with a pitched roof (rus-5); 2.7 m a storey; early panels bare or painted, some faced with small tiles (rus-5, rus-7).
  - **1965 to the 1990s:** 9, 12, 14 and 16 or 17 storeys; three-layer panels, blocks and sand-lime brick; loggias to every flat in several series (rus-8). Blocks stand in microdistricts (rus-21), and the sectional block is the usual form (rus-23).
  - **Sizes:** a panel block is about 12 m deep and 36 to 90 m long, with some 80 flats in five storeys; windows are 10 to 15% of the wall (rus-10).
  - **Since 2000:** blocks of 17 to 25 storeys, panel and cast concrete (rus-3, rus-4, rus-7).
- **`shop_commercial`**, **`industrial`**
  - Nothing found beyond a general page on shopping centres (rus-24). The rows are judgement.
- **`office`**
  - Towers of 27 to 97 floors, nearly all in Moscow and nearly all since 2000 (rus-22, rus-21). Ordinary offices: nothing found.
- **`rural_farm`**
  - Yard forms by part of the country as above (rus-12). Corrugated asbestos-cement sheet also clads utility buildings (rus-14). Collective-farm sheds were not described by any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/RUS-sources.csv`](tables/RUS-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| rus-1 | L | Kalyukin and Kohl 2020, Urban Studies | 1989 census, wood by region, 2015 |
| rus-2 | S | Rosstat series of housing stock per person, as republished | Stock per person, definition |
| rus-3, rus-6, rus-21, rus-22 | L | English Wikipedia: Housing in Russia, Panel buildings, Russian architecture, tallest buildings | Types by era, survey split, towers |
| rus-4 | L | Russian Wikipedia: Строительство в России | Completions by storeys |
| rus-5, rus-7, rus-8, rus-9, rus-23 | L | Russian Wikipedia: Хрущёвка, Типовые серии, Брежневка, Сталинка, Многоквартирный дом | Apartment series |
| rus-10, rus-11 | L | World Housing Encyclopedia reports 55 and 57 | Panel blocks, timber panel houses |
| rus-12 to rus-17 | L | Russian Wikipedia: Изба, Наличник, Шифер, Металлочерепица, Сайдинг, Силикатный кирпич | Houses and materials |
| rus-18 to rus-20, rus-24 | L | Wikipedia: Dacha, ИЖС, Таунхаус, Торговый центр | Dachas, limits, townhouses |
| rus-25 | L | IFC market profile | Context only |
| rus-26 to rus-29 | Ph | Wikimedia Commons: two file pages and two categories | Reference only |

- **Photographs:** only the pages were read; no image could be viewed. Nothing is copied.
- **Encyclopedia pages** carry most of this survey; two of them bear notices that they lack sources (rus-3, rus-20). Long pages were read only to their first 100,000 characters.

## Gaps

- **No statistics.** Not opened: the housing-stock yearbook, the 2020 census volume on housing, any regional office's tables, and news pages that quote them. All timed out; none was retried by another route. They hold dwellings by kind, wall material, period and storeys, and would replace most of this page.
- **The 1989 census figures** are 37 years old and cover towns of the RSFSR only.
- **Roof forms, roof and wall colours, windows:** judgement throughout.
- **Houses:** no count of log, boarded, siding-clad, brick or block houses; no storeys; no sizes except one factory series.
- **Low multi-flat houses and timber barracks:** known to exist (rus-9), not counted.
- **Shops, offices outside Moscow's towers, industry, farm buildings, garages:** nothing found.
- **Other fetches that failed** (not cited):
  - UN country profile of the housing sector, chapter on the stock (403), and its library record (403).
  - A first repository copy of rus-1 (403); a data aggregator's stock series (403); the Global Earthquake Model page on construction practice in North Asia (404).
  - World Housing Encyclopedia report on large-block buildings and a household budget survey's wall-material variable: opened, but no readable figures.
  - A World Bank assessment of apartment-building renovation: record page only, no text.
