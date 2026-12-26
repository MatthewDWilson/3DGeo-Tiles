# Armenia (ARM): ordinary building styles

Armenia counts two housing stocks that look nothing alike. By number it is a country of houses: 417,297 dwelling houses against 19,183 multi-apartment buildings at the end of 2020. By dwellings it is half flats: those buildings hold 446,024 apartments, more than half of them in Yerevan. The statistical office records, for every multi-apartment building, its storeys, the material of its outer walls, the shape of its roof and the year it was commissioned. Seven in ten have stone walls, which in Armenia means tuff, and three in four have pitched roofs. Panel buildings are a quarter of the total and nearly all of the blocks of nine storeys or more. For houses the statistics give only number and area, so their walls, roofs and colours rest on general literature, and no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `arm-country`.

Data: [`tables/ARM-regions.csv`](tables/ARM-regions.csv), [`tables/ARM-classes.csv`](tables/ARM-classes.csv), [`tables/ARM-sources.csv`](tables/ARM-sources.csv). Source ids such as `arm-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Armenia is surveyed as one region. A later split would start from these differences:

- **Yerevan:** 235,803 of the country's 446,024 flats and 62,534 houses (arm-1). Of its 4,916 blocks, 2,421 are of panels and 2,369 of stone; 45% have flat roofs; 2,093 of the country's 2,770 blocks of nine storeys or more are here. The regional tuff is pink, hence the "pink city" (arm-13). The centre has been a building site since 2000 (arm-14).
- **Gyumri and Shirak:** 19th-century streets of red and black tuff, more than a thousand buildings in the Kumayri district (arm-16); 475 monolithic concrete blocks in Gyumri, built after the 1988 earthquake under a four-storey limit (arm-1, arm-17).
- **Lori and Tavush:** old houses with whitewashed walls, carved balconies and gabled tile roofs (arm-11, arm-20). Vanadzor has 349 monolithic blocks (arm-1).
- **Ararat valley and Armavir:** 2,177 small multi-apartment buildings in the villages of Armavir alone, 1,231 of one storey; 371 of the one-storey ones have flat roofs (arm-1).
- **Syunik and the south:** grey stone around Goris, beige around Meghri (arm-11); Kapan has more panel blocks (149) than stone ones (104) (arm-1).

## National statistics

Housing stock at the end of 2020 (arm-1): 98.6 million m², 55.7% of it in towns and 27% in Yerevan.

| | Buildings | Dwellings | Area, million m² |
|---|---:|---:|---:|
| Dwelling houses | 417,297 (160,662 urban, 256,635 rural) | 417,297 | 69.6 |
| Multi-apartment buildings | 19,183 (12,296 urban, 6,887 rural) | 446,024 | 28.7 |

Multi-apartment buildings by storeys, outer walls and roof shape (arm-1):

| Storeys | Buildings | Stone | Panel | Monolithic | Other | Pitched roof | Flat roof |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3,796 | 3,395 | 253 | 17 | 131 | 3,348 | 448 |
| 2 | 4,851 | 4,320 | 327 | 146 | 58 | 4,155 | 696 |
| 3 | 1,288 | 1,061 | 118 | 109 | 0 | 1,229 | 59 |
| 4 | 2,658 | 1,618 | 339 | 700 | 1 | 2,250 | 408 |
| 5 | 3,576 | 2,766 | 618 | 192 | 0 | 3,318 | 258 |
| 6 to 8 | 244 | 107 | 114 | 23 | 0 | 141 | 103 |
| 9 and more | 2,770 | 14 | 2,661 | 95 | 0 | 28 | 2,742 |
| **All** | **19,183** | **13,281** | **4,430** | **1,282** | **190** | **14,469** | **4,714** |

Year of commissioning of the 19,052 buildings with a date (arm-1, two tables added by the compiler):

| to 1950 | 1951–1970 | 1971–1980 | 1981–1990 | 1991–2000 | 2001–2010 | 2011–2020 |
|---:|---:|---:|---:|---:|---:|---:|
| 8.7% | 29.2% | 23.6% | 22.8% | 9.8% | 5.0% | 1.0% |

- **What the tables say:** a block of three to five storeys is of stone with a pitched roof (90% pitched); a block of nine or more is of panels with a flat roof (96% and 99%). Three quarters of all blocks date from 1951 to 1990.
- **Half the "multi-apartment buildings" are small:** 8,647 have one or two storeys, and three quarters of those are in villages.
- **Limits:** the figures stop at 2020, before the present building boom. The statistical office's online tables run to 2025 (arm-2, arm-3), but their values could not be read with the tools allowed.

## Classes

- **`detached_house`** (95.6% of residential buildings, 48% of dwellings, 71% of housing area)
  - **Size:** mean total area 167 m² (arm-1), which fits a house of two storeys.
  - **Walls:** no statistics. Tuff is the dominant building stone in Yerevan and Gyumri (arm-13); black tuff marks 19th-century towns (arm-12); Lori and Dilijan houses are whitewashed (arm-11, arm-20).
  - **Roofs:** no statistics. Surveys ask about slate (asbestos-cement sheet), tin and tile (arm-25, arm-27); such sheet is still made in Ararat (arm-23). Old Yerevan houses had flat roofs; Lori and Dilijan have gabled tile roofs (arm-11, arm-20).
  - **Not known:** shares of any material, storeys, building period, colours, windows.
- **`terrace_row`** (2.0%)
  - The compiler takes the 8,647 one and two-storey multi-apartment buildings as this class: 89% stone, 87% pitched roofs (arm-1). Some two-storey ones are small blocks of flats.
  - Old town rows (Gyumri, Goris, Dilijan) count as houses in the statistics and cannot be separated.
- **`apartment`** (2.4% of buildings, about half of dwellings)
  - **Mix of the 10,536 blocks of three storeys or more:** stone 52.8%, panel 36.6%, monolithic 10.6%; pitched 66%, flat 34%; five storeys 34%, four 25%, nine or more 26%, three 12% (arm-1).
  - **Stone blocks:** series of 1958 to 1970 with 50 cm walls, 2.7 m storeys and plans of 35 to 50 m by 11 m (arm-7); a reinforced stone series of four to five storeys from the early 1970s to 1988 (arm-9). The "midis" wall is stone facing on a concrete core, 600 mm thick (arm-5).
  - **Panel blocks:** mainly nine storeys, from the 1970s (arm-8); about every second flat in Yerevan and every fifth in the country (arm-6).
  - **Changes by residents:** balconies glazed in one by one, floors added on top (arm-6).
  - **Not known:** roof covering, colours, windows, balcony shares.
- **`shop_commercial`**, **`office`**
  - Public and commercial buildings together are 12 to 15% of the building stock (arm-4). Soviet civic buildings in Yerevan are of tuff, neoclassical to 1950s and modernist later (arm-12, arm-14). No description of ordinary shops.
- **`industrial`**
  - Nothing on the buildings. The 1988 earthquake destroyed 130 factories (arm-17); a Dilijan factory of 1962 has stood empty since the 1990s (arm-20).
- **`rural_farm`**
  - Nothing found. 256,635 houses stand in villages (arm-1).

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| arm-1 | S | Armstat, Housing stock and public utilities 2020 | Blocks by storeys, walls, roof shape, period; houses and flats |
| arm-2, arm-3 | S | ArmStatBank, housing stock tables | Which series exist to 2025; values not read |
| arm-4 | L | IEA, Energy Efficient Buildings in Armenia | Shares of the stock; non-residential share |
| arm-5 | L | Urbanista, the housing stock in Armenia | Stone and panel shares; the midis wall |
| arm-6 | L | Docomomo Journal 68, Socialist mass housing | Panel flats; periods; changes by residents |
| arm-7 to arm-9 | L | World Housing Encyclopedia reports 202 to 204 | Stone, panel and reinforced stone series |
| arm-10 | L | Journal of Architectural and Engineering Research, 2026 | No unified building register |
| arm-11 to arm-22 | L | Wikipedia: vernacular architecture, Armenian architecture, Tuff, Yerevan, Gyumri, Kumayri, 1988 earthquake, Kond, Khrushchevka, Dilijan, Vanadzor, Goris | Materials, old house types, places |
| arm-23 | L | Hetq, asbestos roof sheets | Fibre-cement sheet still made and used |
| arm-24 | L | ArchDaily, tuff and basalt | Background |
| arm-25 to arm-28 | D | Data dictionaries: DHS 2015-16 roof and wall, ILCS 1998-99 roofing, census 2001 | Which materials surveys record; no counts |
| arm-29 to arm-33 | Ph | Wikimedia Commons: three category pages, two photograph pages | Reference; pages read, images not viewed |

## Gaps

- **Houses have no statistics beyond number and area.** Wall material, roof, storeys and period of 96% of the country's buildings are not published in anything found. The 2001 and 2011 censuses asked wall material and period, but no table was found.
- **Roof shape is pitched or flat only;** hip against gable is judgement. Roof covering is not recorded at all.
- **Stone is one category:** tuff, basalt and the faced "midis" wall are not separated, and colour is not recorded.
- **After 2020:** the new blocks and towers of Yerevan are not in the figures used.
- **Non-residential buildings:** no count and no description of shops, offices, factories or farm buildings.
- **Photographs:** pages could be read only as text; no colour or form was checked.
- **Sources that failed:** the DHS 2015-16 report (403); two news pages and a data aggregator quoting Armstat (403); the UNECE country profile of 2017 at the national library and the UN library (403); a paper on managing multi-residential buildings (no answer); a guessed Commons category for Yerevan apartment buildings (404).
- **Köppen classes** are the compiler's, not from a source.
