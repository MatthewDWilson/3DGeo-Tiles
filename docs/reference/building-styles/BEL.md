# Belgium (BEL): ordinary building styles

Belgium builds houses, and builds them in brick. The land register of 2026 counts 3.65 million houses against 260,505 apartment buildings: 1.18 million closed (terraced) houses, 1.02 million half-open (semi-detached) and 1.45 million open (detached) ones, the last group including farms (bel-1). Flats are 31% of dwellings and rising fast, in small buildings of six or seven dwellings (bel-1, bel-11). The stock is old in Wallonia and Brussels and younger in Flanders (bel-7). The post-war detached house has brick-faced cavity walls and a tiled gable roof (bel-9), and Belgian brickworks make facing brick only (bel-10). Houses stand in ribbons along the roads: a quarter of Flemish buildings (bel-15). No statistics record wall or roof material, so those shares are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026, at country level only. Not checked by a person. See the [method](README.md).

Data: [`tables/BEL-regions.csv`](tables/BEL-regions.csv), [`tables/BEL-classes.csv`](tables/BEL-classes.csv), [`tables/BEL-sources.csv`](tables/BEL-sources.csv). Source ids such as `bel-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `bel-country`: Belgium | whole country | This survey was asked for at country level. Facing brick is the common ground. | none | medium |

**Parts of the country that differ most** and would become regions in a fuller survey:

- **Brussels:** 61% of residential buildings are closed houses and 26% apartment buildings; open houses are 3.5% (bel-1). 49% of dwellings date from before 1946 (bel-7). The North quarter holds the office towers (bel-20).
- **Flanders:** the youngest stock, 12% from before 1919 (bel-7); open houses are 39% of residential buildings and 47% of them were built after 1981 (bel-1); ribbons, fermettes and bungalows (bel-9, bel-14, bel-15).
- **The Walloon industrial belt:** very old rows; 53% of dwellings in Charleroi date from before 1919 (bel-13); miners' rows (bel-19).
- **The Ardennes and the Condroz:** open houses dominate (68% of residential buildings in one Ardennes commune, bel-3). Stone and slate are expected there but no source opened describes them.

## National statistics

Land register, reference year 2026 (bel-1). Shares are computed here from the counts.

| Type | Buildings | Share | Built after 1981 | Dwellings | Survey class |
|---|---:|---:|---:|---:|---|
| Closed house | 1,184,698 | 30.3% | 11.3% | 1,332,570 | `terrace_row` |
| Half-open house | 1,020,913 | 26.1% | 26.7% | 1,039,874 | `detached_house` |
| Open house, farm, country house | 1,446,524 | 37.0% | 44.5% | 1,463,152 | `detached_house`, `rural_farm` |
| Apartment building | 260,505 | 6.7% | 36.5% | 1,748,456 | `apartment` |

By region (bel-1):

| Region | Closed | Half-open | Open | Apartment buildings | Dwellings per apartment building |
|---|---:|---:|---:|---:|---:|
| Flanders | 28.0% | 26.4% | 39.0% | 6.6% | 6.6 |
| Brussels | 61.2% | 9.3% | 3.5% | 26.0% | 8.5 |
| Wallonia | 30.4% | 27.5% | 37.6% | 4.5% | 5.7 |

Built ground area (bel-2): closed houses 5% under 45 m², 21% 45–64 m², 50% 65–104 m², 24% over 104 m²; half-open 2%, 7%, 38% and 53%; open 0.3%, 0.7%, 11% and 88%.

Dwellings by period of construction, Census 2021 as reproduced by the building federation (bel-7):

| Area | before 1919 | 1919–1945 | 1946–1970 | 1971–1990 | 1991–2010 | 2011 and later |
|---|---:|---:|---:|---:|---:|---:|
| Belgium | 22% | 12% | 22% | 20% | 16% | 8% |
| Flanders | 12% | 12% | 24% | 22% | 19% | 10% |
| Wallonia | 38% | 10% | 17% | 16% | 13% | 6% |
| Brussels | 30% | 19% | 24% | 13% | 8% | 5% |

- **`stock_share`** uses the four residential types of the register as its denominator; shops, offices and industry are not counted. Half-open houses, a quarter of all residential buildings, count with `detached_house` as the method asks.

## `detached_house`

- **Eras:** of 878,772 detached houses built before 1991, 28% date from before 1945, 31% from 1945–1969 and 41% from 1970–1990 (bel-9). Set against the register total, that is 17%, 19% and 25% of open houses, with 39% since 1990.
- **1945–1969:** a law of 1948 subsidised about 100,000 mostly detached houses by 1961 (bel-16). The type is a rectangular two-storey house with an unused attic under a sharply gabled roof, red brick and clay tiles, chosen from catalogues (bel-9).
- **1970–1990:** a single-storey house on a rectangular or L-shaped plan with a separate garage, in washed old brick: the bungalow and the farmhouse-style fermette (bel-9). The fermette has one floor and an attic with dormers, bare or white- or yellow-painted brick, red tiles or thatch, and few small-paned windows with green and white shutters (bel-14).
- **Walls:** cavity walls faced in brick (bel-9, bel-10). The table's 0.82 brick is judgement.
- **Windows:** small; glazing is 10–12% of the envelope, and most houses have external roller shutters (bel-9, from 716 audited houses).
- **Size:** 88% of open houses cover more than 104 m² (bel-2).
- **Since 1990:** no source opened describes these houses. Flat roofs, white render and dark brick are in the table by judgement.

## `terrace_row`

- **Old:** only 11% of closed houses were built after 1981 (bel-1). Half cover 65–104 m² and a quarter less than 65 m² (bel-2).
- **Where:** the majority type of Brussels (bel-1, bel-6) and of the old industrial towns (bel-13).
- **Workers' rows:** narrow two-storey brick houses in long rows, with one room per floor in the earliest (bel-19).
- **The house with a garage below and the living floor above** is named in one line by one source (bel-21); its share is unknown.
- **Materials and colours** are judgement: brick, with a share of painted and rendered fronts.

## `apartment`

- **Small buildings:** 6.7 dwellings each on average (bel-1). Many are therefore three or four storeys, or divided houses.
- **Growth:** flats went from a quarter to a third of Flemish dwellings in ten years, and were 75% of the dwellings built there in 2023 (bel-11); in Wallonia flats overtook houses in permits in 2017–2018 (bel-12); in Brussels apartment buildings grew by 74% from 2001 to 2025 (bel-6).
- **Age:** 36.5% of buildings date from after 1981 (bel-1); in 2006, 55% of dwellings in multi-family buildings were from before 1970 (bel-8).
- **Look:** no source. Brick facing, flat roofs and balconies are judgement.

## `shop_commercial`, `office`, `industrial`

- **Shops:** in the ground floors of town houses, and since the 1990s in the ribbons along main roads (bel-15). Judgement otherwise.
- **Offices:** the Brussels North quarter, 1.2 million m² in towers planned at 28 floors (bel-20). Nothing else was found.
- **Industry:** no source. The row is judgement.

## `rural_farm`

- **Long farm** of the Kempen, Hageland and Flanders: house, byre and barn in one range with the doors in the long wall; brick, once wattle and daub; thatch replaced by red and blue tiles from the late 19th century; built until the mid 20th century (bel-18).
- **Closed square farm** of Haspengouw, Brabant, Hainaut and the Condroz: ranges round a yard behind a gate, in brick or stone, with bluestone details after 1750 (bel-17).
- **Counts:** the register puts farms with open houses (bel-1). Modern sheds were not surveyed.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph category (Ph). Full titles, URLs and licences are in [`tables/BEL-sources.csv`](tables/BEL-sources.csv).

| Ids | Kind | Source | Used for |
|---|---|---|---|
| bel-1 to bel-3 | S | Statbel, land-register building statistics 2026 (three tables) | Types, age, footprints, regions |
| bel-4, bel-5 | S | Statistiek Vlaanderen, housing stock and typology | Flemish shares |
| bel-6 | S | Bruxelles Environnement, land use | Brussels buildings |
| bel-7 | L | Embuild note reproducing Census 2021 | Period of construction |
| bel-8 | L | TABULA/EPISCOPE Belgium | Units by type and period, 2006 |
| bel-9 | L | Attia and others, Université de Liège, 2021 | Post-war detached houses |
| bel-10 | L | Pipame report (France), 2016 | Facing brick |
| bel-11 to bel-13 | L | VRT, RTBF, ULB census analysis | Flats; old Walloon cities |
| bel-14 to bel-21 | L | Eight Wikipedia articles (nl, fr) | Fermette, ribbons, farms, rows, offices |
| bel-22 to bel-24 | Ph | Three Commons category pages | Category trees and file names only |

- **Photographs:** none was viewed; the fetch tool returns page text only. No colour here was checked against a photograph.
- **Texts** are summarised in the compiler's words. The Statbel tables state their source and no licence.

## Gaps

- **No statistics on wall or roof material.** Brick is well attested in words, not in numbers. Tile against slate against flat roofs is judgement.
- **Colours, roof forms, balconies:** no source.
- **Houses since 1990 and all apartment buildings:** counted but not described.
- **Stone and slate in the south-east, the coast (not surveyed), Brussels town houses:** no source was opened; two Brussels heritage pages returned 404.
- **Non-residential buildings:** no counts and almost no description.
- **Census 2021** was read through a trade federation's note, not at Statbel.
- **Fetches that failed** (not cited): the Statbel website (it asks a human-verification question, so only the be.STAT tables were used); a Springer paper on Flemish social housing materials (no answer); the Brussels guide to post-war building materials (redirect loop); the Walloon renovation guide's stock chapter (no answer); a reuse guide for roofers (over the size limit); Commons and Wikipedia pages guessed for terraced houses, fermettes and square farms (404).
