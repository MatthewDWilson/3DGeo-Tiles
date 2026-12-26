# Denmark (DNK): ordinary building styles

Denmark builds in brick. Its commonest building is the single-storey detached house of 1960 to 1980 in yellow or red facing brick under a low roof of corrugated fibre cement, and behind it stand older red brick villas with steep red tiled roofs. Row houses are mostly recent: half were built after 1978. Apartment buildings are old by count (half are from before 1931, the red brick and rendered street blocks of the cities) and the system-built estates of the 1960s are few but large. The building register (BBR) gives buildings by type and period, and its count of fibre cement roofs reached this survey through two secondary reports. Statistics Denmark's own tables on wall and roof material could not be reached, so wall shares and every colour below are estimates.

**Status:** desk research by a software agent, 25 December 2026, at country level only. Not checked by a person. See the [method](README.md).

Data: [`tables/DNK-regions.csv`](tables/DNK-regions.csv), [`tables/DNK-classes.csv`](tables/DNK-classes.csv), [`tables/DNK-sources.csv`](tables/DNK-sources.csv). Source ids such as `dnk-3` refer to the last file and to the [sources](#sources) table.

## Region

One region, `dnk-country`, the whole country. Climate `Cfb` is the compiler's reading; dnk-23 says only "temperate". No 3DGeo-Tiles site is built in Denmark, so nothing is measured.

Parts of the country that differ most, and would be the first candidates for a split:

- **Copenhagen and Frederiksberg:** apartment blocks instead of detached houses. Only 2% (Frederiksberg) and 7% (Copenhagen) of dwellings are under fibre cement roofs (dnk-3).
- **West and north Jutland:** more than a third of dwellings under fibre cement in many municipalities, up to about 40% in Skive (dnk-3). Farm walls in bare dark red brick; parallel farms north of the Limfjord (dnk-21).
- **Zealand, Funen and east Jutland:** four-winged farms; timber framing tarred black on Funen and in Jutland, limewashed on Zealand (dnk-12, dnk-21).
- **Bornholm and the old market towns:** timber-framed streets (dnk-17, dnk-18). Not looked at further.

## National statistics

Heated residential buildings in the building register, 2012, as reported by the TABULA typology (dnk-1). Farmhouses are counted with single-family houses.

| Period | Single-family houses | Share | Row, chain and paired houses | Share | Apartment buildings | Share | Share of apartment floor area |
|---|---:|---:|---:|---:|---:|---:|---:|
| before 1851 | 35,803 | 3.0% | 3,632 | 1.5% | 1,714 | 1.9% | 1.0% |
| 1851–1930 | 297,832 | 24.7% | 24,873 | 10.6% | 41,672 | 47.4% | 30.9% |
| 1931–1950 | 134,001 | 11.1% | 14,204 | 6.1% | 16,659 | 18.9% | 18.1% |
| 1951–1960 | 108,299 | 9.0% | 15,608 | 6.7% | 5,574 | 6.3% | 9.7% |
| 1961–1972 | 273,139 | 22.7% | 31,965 | 13.6% | 6,594 | 7.5% | 17.3% |
| 1973–1978 | 147,183 | 12.2% | 24,163 | 10.3% | 2,102 | 2.4% | 5.5% |
| 1979–1998 | 127,005 | 10.6% | 81,801 | 34.9% | 8,647 | 9.8% | 9.7% |
| 1999–2006 | 48,836 | 4.1% | 24,895 | 10.6% | 3,385 | 3.8% | 4.7% |
| after 2006 | 31,525 | 2.6% | 13,531 | 5.8% | 1,642 | 1.9% | 3.2% |
| **All** | **1,203,623** | | **234,672** | | **87,989** | | |

- **Mix:** 79% of residential buildings are single-family houses, 15% row, chain or paired houses and 6% apartment buildings. The `stock_share` cells use this denominator, not all buildings.
- **Houses:** 35% date from 1961–1978. About 450,000 detached houses were built from 1960 to 1980, as many as in the hundred years before (dnk-6, dnk-7). There were 1,019,387 detached houses in 2006 (dnk-13).
- **Fibre cement roofs:** over 500,000 single-family houses (detached, row, chain, paired and farmhouses) and about 70,000 summer houses have them, from the register's roof table for 2026 (dnk-2): about a third of such houses. Up to about 385,000 dwellings built 1930–1989 are counted by another analysis (dnk-3).
- **Thatch:** about 55,000 thatched buildings, some 9,000 of them summer houses (dnk-4).
- **Since 2012:** not covered. The table stops at 2012.

## Classes

### `detached_house`

- **1915–1940, the master-builder's villa:** compact and nearly square, one and a half or two storeys on a full basement, red (also yellow) soft-struck brick, red clay tile on a steep half-hipped roof of about 45°, a brick cornice and no eaves overhang, white barred windows (dnk-5, dnk-8, dnk-14).
- **1920s–1940s, the bungalow:** small and square, a low pyramid roof in fibre cement or roofing felt, brick with or without render, corner windows (dnk-5, dnk-15).
- **1938–1960, state-loan houses and the 1950s villa:** small (at most 110 m²), brick or aerated concrete; the 1950s villa has one and a half storeys, a 45° gable roof in red tile, red or yellow brick and white woodwork, now with an overhang (dnk-5, dnk-7, dnk-9).
- **1960–1980, the type house:** one storey, one long wing or an L, an inner leaf of lightweight concrete faced in yellow, red, white or "mocha" brick, a low roof with a wide overhang in black or grey corrugated fibre cement (minimum pitch 14°), large unbarred panes and sliding doors (dnk-5, dnk-6, dnk-10, dnk-11). Sizes rose from about 100 m² to 143 m² by 1970–1974 (dnk-7).
- **Since 1990:** red brick, white windows and a large hipped tiled roof in the 1990s (dnk-7); about one new house in five was timber in the early 2000s (dnk-5).
- **In the table:** eras, stock share and the fibre cement share (0.34) are statistics. The brick share (0.82), the other roof materials, roof forms and all colours are judgement.

### `terrace_row`

- Row, chain and paired houses. Revived in the 1920s and 1930s (dnk-19); two-storey system-built rows in Hvidovre in 1951–1954 (dnk-20).
- From the 1970s, low-dense (tæt-lav) estates of one or two storeys in the suburbs (dnk-16, dnk-19). 35% of all row houses date from 1979–1998 and 16% from after 1998 (dnk-1).
- No source describes their walls, roofs or colours. Material shares are judgement; colour and window cells are empty.

### `apartment`

- **1850–1900:** speculative tenements with back buildings and very small flats (dnk-19).
- **1920s–1930s:** large perimeter blocks round open courts, then open rows and park estates; white functionalist fronts; balconies become usual (dnk-19).
- **1940s–1950s:** brick again, in park layouts (dnk-19). Bellahøj (1950–57) is the first system-built high estate (dnk-20).
- **1960s–1970s:** large slab estates from 1962–63 (dnk-20): 10% of the buildings but 23% of the floor area.
- No statistics on wall or roof material, storeys or colours were reached. The shares are judgement.

### `shop_commercial`, `office`, `industrial`

- Nothing was found: no counts, no material statistics, no typology. The rows are empty.

### `rural_farm`

- **Form:** several wings round a yard; four wings on Zealand, Funen and in east Jutland, single wings on the south Funen islands, parallel farms north of the Limfjord (dnk-21, dnk-22). The angled smallholding spread about 1920 (dnk-21).
- **Walls:** timber framing until the late 1800s, then brick; limewashed, or bare dark red brick in south and west Jutland (dnk-12, dnk-21).
- **Roofs:** thatch until about 1900, then tile (dnk-12); corrugated fibre cement on many farm buildings (dnk-10). Thatch needs 45–50° (dnk-4).
- Modern sheds and pig houses were not found in any source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/DNK-sources.csv`](tables/DNK-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| dnk-1 | S | TABULA/EPISCOPE country page, register counts 2012 | Buildings by type and period |
| dnk-2 | S | Bolius, asbestos roof check (quotes StatBank BYGB50, 2026) | Fibre cement roofs on houses |
| dnk-3 | S | DI analysis of asbestos roofs, 2026 | Fibre cement by municipality |
| dnk-4 | L | Bolius, thatched roofs | Number of thatched buildings |
| dnk-5 to dnk-12 | L | Bolius house-type articles (8) | House types, materials, sizes |
| dnk-13 to dnk-17 | L | Danish Wikipedia: Parcelhus, Murermestervilla, Bungalow, Tæt-lav, Bindingsværk | Types and periods |
| dnk-18 | L | Wikipedia, Architecture of Denmark | Brick, timber-framed towns |
| dnk-19, dnk-20 | L | Lex: housing construction; system building | Apartment periods |
| dnk-21 | L | Lex: Bondegård | Farm forms by region |
| dnk-22 | L | Slots- og Kulturstyrelsen, rural building customs (fragments) | Farm forms |
| dnk-23 | L | Wikipedia, Geography of Denmark | Parts of the country |
| dnk-24 | Ph | Commons, 1970s house at Ryomgård; Old Dane; CC BY-SA 4.0 | Reference only |

- Two of the three statistics are secondary: they quote Statistics Denmark's register tables, which could not be opened.
- The one photograph page was read without its image; it supports no value. Nothing is copied from any source.

## Gaps

- **Statistics Denmark could not be reached.** Seven requests to dst.dk, statbank.dk and its API got no answer. Its tables hold buildings by wall material (BYGB60 per a search summary) and roof material (BYGB50) by use and year: they would replace most judgement here.
- **Wall material and all colours** are judgement, as is the yellow-against-red brick split.
- **Roof materials other than fibre cement, and roof forms,** are judgement.
- **Non-residential buildings:** nothing found. Three rows are empty.
- **Apartment storeys, balconies and windows:** not found.
- **Stock since 2012** and the dwelling split (the register counts above are buildings).
- **Regions:** fibre cement shares are known for a few municipalities only.
- **Other fetches that failed:** the SBi typology report and a housing history on vbn.aau.dk (403); an environment agency report on asbestos roofs (no answer); a mapping of 1940s–50s brick estates on gi.dk (over the size limit); the guide to apartment houses on gi.dk and dnk-22 (little or no extractable text); a study of apartment types on adk.elsevierpure.com (403); Realdania's farm guide, lex.dk "enfamiliehus" and Danish Wikipedia "Statslånshus" (404).
