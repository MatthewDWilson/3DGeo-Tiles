# El Salvador (SLV): ordinary building styles

El Salvador builds one-storey houses of brick or concrete block between concrete columns. The 2024 census counted about 2.2 million dwellings, 1,841,206 occupied; independent houses were 95%, flats 1.9% and improvised dwellings 1.1% (slv-1). Walls were block, brick or concrete in 77-79% of dwellings, adobe in 11.2% (15.3% in 2007) and metal sheet in 7.9%; roofs were metal sheet on 58%, asbestos-cement sheet on 25% and tile on 13% (slv-1, slv-2). Bahareque (cane and mud) fell from a third of buildings in 1971 to about 5% in 2004 (slv-5), and the earthquakes of 2001 destroyed mostly adobe and bahareque houses (slv-6, slv-7). Material shares below are statistics; forms, colours and windows are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/SLV-regions.csv`](tables/SLV-regions.csv), [`tables/SLV-classes.csv`](tables/SLV-classes.csv), [`tables/SLV-sources.csv`](tables/SLV-sources.csv). Source ids such as `slv-1` refer to the last file and to the [sources](#sources) table.

## Region

This survey is at country level: one region, `slv-country`, the whole country. It is small, and the parts that differ most are:

- **The San Salvador metropolitan area.** Adobe is prohibited there by the planning agency (slv-4); towers in Colonia Escalón and San Benito, the tallest of 19 or 20 floors (slv-8, slv-9); Soyapango, the largest municipality, is a satellite city (slv-11). San Salvador department holds 24.3% of private dwellings and La Libertad 12.5% (slv-1). Most free-zone factories are in La Libertad, San Salvador and La Paz (slv-3). Climate: tropical wet and dry (slv-8).
- **The countryside and the old towns.** Adobe and bahareque; bahareque was 9% of rural buildings in 2004 (slv-5); Suchitoto keeps adobe courtyard houses (slv-10).

## National statistics

| | 2007 census | 2024 census |
|---|---:|---:|
| Occupied dwellings | about 1.37 million | 1,841,206 |
| Independent houses | | 95% |
| Flats | | 1.9% |
| Improvised dwellings | | 1.1% |
| Walls: block, brick or concrete | about 71% | 77% (slv-2); 79% (slv-1) |
| Walls: adobe | 15.3% | 11.2% |
| Walls: metal sheet | 6.5% | 7.9% |
| Walls: palm, wood or waste | | under 1% |
| Roof: metal sheet | | 58% |
| Roof: asbestos-cement sheet | | 25% |
| Roof: tile | | 13% |
| Floor: earth | 23% | 12.1% |

- **Sources:** two press reports of the 2024 census, one quoting the central bank (slv-1, slv-2); the 2007 dwelling count is the 2024 figure less the growth of 468,353 given in slv-1, and the 2007 masonry share is slv-2's "up more than 6 points".
- **Use in the tables:** the house row takes the 2024 shares for all dwellings; the remaining 4% of roofs is taken as concrete slab (not confirmed). The census does not separate row houses from independent houses.

## `detached_house`

- **Brick or block between columns (sistema mixto).** The commonest house; reinforced masonry performed well in 2001 (slv-6). How much is rendered and painted, and brick against block, is not recorded.
- **Adobe house.** One storey; in the country about 5 x 6 m with walls 0.3 to 0.5 m and openings on only two walls; in towns larger, on plots of 15 x 30 m, with walls up to 1 m and many openings; storey about 3 m; metal sheet or tile on timber (slv-4, slv-13).
- **Sheet-walled house.** 7.9% of dwellings in 2024, rising (slv-2).
- **Remittance houses** of two storeys in the east (slv-14): no count.

## `terrace_row`

- No count. Adobe courtyard houses on the street in old towns (slv-4, slv-10); the mass estates of the capital's satellite towns are not described by any source opened.

## `apartment`

- Flats are 1.9% of occupied dwellings (slv-1). The look is judgement.

## `shop_commercial`

- No source opened describes shops. The row is judgement.

## `office`

- Towers in Escalón and San Benito; Torre Futura, glass, 92 m, 19 or 20 floors, 2009; Centro Financiero Gigante 19 floors (slv-8, slv-9). Office buildings fell in 1986 and 2001 (slv-8).

## `industrial`

- 156 companies in 14 free zones in 2021, mostly textiles, 53,543 jobs; Olocuilta 30, Ciudad Arce 28, Ilopango 25 companies (slv-3). The halls are not described.

## `rural_farm`

- The rural adobe house above (slv-4); bahareque houses of one storey, 8-10 m by 4-8 m, gable roofs, tile replaced by sheet (slv-5); a surveyed bahareque house of 5.45 x 3.40 m with 3.55 m walls under tile (slv-6). Farm sheds are not described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in `tables/SLV-sources.csv`.

| Id | Kind | Source | Used for |
|---|---|---|---|
| slv-1, slv-2 | S | Press reports of the 2024 census (E&N; El Diario de Hoy) | Types, walls, roofs, floors |
| slv-3 | S | ORMUSA, free zones from MINEC data | Industry |
| slv-4, slv-5 | L | World Housing Encyclopedia 14 and 141 | Adobe, bahareque |
| slv-6, slv-7 | L | JSCE 2001 report; Habitat for Humanity case | Earthquake damage, house sizes |
| slv-8 to slv-11 | L | Wikipedia: San Salvador, Torre Futura, Suchitoto, Soyapango | Setting, towers |
| slv-12 to slv-16 | Ph | One Commons category and four file pages | Reference; images not viewed |

Photographs: four file pages were read for author, licence and caption (Christopher Arthur Aragon, CC BY-SA 4.0; Daniel Chavez Castro, CC BY 3.0; Roberto Alas, CC BY-SA 3.0). The images were not viewed. Nothing is copied.

## Gaps

- **The census figures come from press reports,** not the census tables; the EHPM tables of DIGESTYC were not found, and an El Mundo report of the census could not be reached (host not found). The slab share and the bahareque share of 2024 are unconfirmed.
- **No urban and rural split of materials,** no storeys and no building age; `stock_share` and `eras` are empty.
- **Rendered against bare brick or block** is not recorded.
- **Row estates, shops and farm buildings** have no evidence.
- **Fetches that failed** (not cited): an IDB housing loan document (a Word file, unreadable); Skyscraper Center lists (members only).
