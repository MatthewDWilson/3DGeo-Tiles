# Dominican Republic (DOM): ordinary building styles

The Dominican Republic's ordinary building is a house of concrete block. The 2022 census counted 3,694,060 occupied private dwellings: 82% have walls of block or concrete and 15% of wood or palm board; half are under a concrete roof and half under zinc. The split follows town and country: 60% of urban roofs are concrete, 72% of rural roofs are zinc. Two thirds of dwellings are independent houses and 18% are apartments, over half of those in and around Santo Domingo, where residential towers reach 42 floors. Shops, offices and sheds are little described in what was read: those classes below are nearly empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/DOM-regions.csv`](tables/DOM-regions.csv), [`tables/DOM-classes.csv`](tables/DOM-classes.csv), [`tables/DOM-sources.csv`](tables/DOM-sources.csv). Source ids such as `dom-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `dom-country`: Dominican Republic | whole country | The block house under a slab or zinc and the painted board house occur everywhere; the mix changes with town and country. | none | medium |

The survey is at country level. The parts that differ most:

- **Greater Santo Domingo (Ozama region):** 390,242 apartments, 57% of the country's; in the Distrito Nacional apartments (156,996) outnumber houses (143,762). About half the duplex houses and a third of the cuartería rooms are here too (dom-5). Towers stand in Naco, Piantini, Bella Vista and along Avenida Anacaona (dom-13, dom-24).
- **Santiago and the Cibao:** the second city, with free-zone parks and high-rise housing since the 1990s (dom-14); wooden houses with galleries persist in the valley's towns (dom-11).
- **Rural areas:** 72% zinc roofs and 30% wood or palm-board walls (dom-1, dom-2).
- **The east:** over 50 large resorts around Punta Cana (dom-20); sugar towns and bateyes around La Romana and San Pedro de Macorís (dom-18, dom-19, dom-23).
- **The south-west:** plainer wooden houses with few galleries (dom-10); dry, with 350 mm of rain a year in the Neiba valley (dom-15).
- **Climate:** Santo Domingo is on the border of Af and Am (dom-13), Puerto Plata Am (dom-17), San Pedro de Macorís and La Romana Aw (dom-18, dom-19). No source read classes the south-west or the mountains.

## National statistics

Occupied private dwellings by main wall material, census 2022 (dom-1):

| Wall material | All | Share | Urban | Rural |
|---|---:|---:|---:|---:|
| Block or concrete | 3,035,365 | 82.2% | 88.5% | 65.4% |
| Wood | 484,877 | 13.1% | 8.4% | 25.6% |
| Zinc | 102,920 | 2.8% | 2.1% | 4.5% |
| Palm board | 57,816 | 1.6% | 0.6% | 4.0% |
| Cardboard, plywood, waste, tejamanil, yagua, other | 13,082 | 0.4% | 0.3% | 0.6% |
| **All** | **3,694,060** | **100%** | 2,677,318 | 1,016,742 |

By main roof material (dom-2):

| Roof material | All | Share | Urban | Rural |
|---|---:|---:|---:|---:|
| Concrete | 1,881,428 | 50.9% | 60.3% | 26.2% |
| Zinc | 1,755,486 | 47.5% | 38.2% | 72.1% |
| Asbestos cement | 38,553 | 1.0% | 1.1% | 0.8% |
| Cane, yagua and other | 18,593 | 0.5% | 0.4% | 0.9% |

By type of dwelling (dom-5):

| Type | Dwellings | Share |
|---|---:|---:|
| Independent house | 2,442,901 | 66.1% |
| Apartment | 681,247 | 18.4% |
| Duplex house | 256,875 | 7.0% |
| Row house | 99,203 | 2.7% |
| Room in a cuartería or at the back of a lot | 93,827 | 2.5% |
| Dwelling shared with a business | 88,244 | 2.4% |
| Barracks, premises not built as housing, other | 31,763 | 0.9% |

- **Other counts:** in 2018 independent houses were 76.4% and apartments 13.7% by another official series (dom-6). A first census release gave block or concrete walls as 85.4% (dom-4); the later, fuller figure of 82.2% is used. A 2019 household sample, not weighted, has zinc or asbestos roofs 64% and concrete 35%; walls cement block 45%, cement 30%, palm board 9.5%, wood 11% (dom-7, dom-8).
- **Size and builders:** three rooms is the commonest dwelling (33.7%), then four (25.9%) and two (20.7%) (dom-3). Most housing is built by the families themselves (dom-12).
- **Age and storeys:** no statistics were found. The `eras` cells are empty.

## `detached_house`

- **The block house:** the census does not give materials by type of dwelling. Taking apartments as block-walled and concrete-roofed leaves other dwellings at about 78% block, 18% wood or palm board and 4% zinc walls, with about 58% zinc and 40% concrete roofs. This is the compiler's estimate.
- **The board house:** pine or palm boards, a gable roof of zinc (once of cane), a front gallery, lattice screens, two strong colours such as turquoise with white or red with yellow (dom-9). In the south the houses have doors more than windows and little gallery (dom-10). They are being replaced by block and there is no national inventory (dom-9). Wooden houses with ornamental carpentry of the later 19th century stand in Puerto Plata and Santiago (dom-11, dom-17).
- Roof forms, colours of block houses, windows and storeys are judgement: no photograph was viewed.

## `terrace_row`

- Duplex houses, row houses and cuartería rooms together are 12% of dwellings (dom-5). The text read does not define the duplex or describe any of the three.

## `apartment`

- 681,247 apartments, 18.4% of dwellings and rising (dom-5, dom-6).
- Tall residential buildings: one of 42 floors finished in 2008; the capital's ten tallest are 110 m to 161 m (dom-24, dom-25). The state built large housing projects in 1966-78 (dom-15).
- The ordinary low apartment building is not described in any source read; its height is judgement.

## `shop_commercial`

- 88,244 dwellings share a building with a business (dom-5). Nothing read describes shops.

## `office`

- Reinforced concrete with sun-control screens from the mid 20th century (dom-11). No source read describes office buildings; the row is empty.

## `industrial`

- About 50 free zones with some 500 companies (dom-21); 15 parks in Santiago (dom-14); a free zone at La Romana (dom-19). Nothing describes the sheds.

## `rural_farm`

- The row describes rural dwellings: 65% block, 30% wood or palm board, 5% zinc walls; 72% zinc and 26% concrete roofs (dom-1, dom-2). Cane and yagua thatch is on 0.3% of rural roofs.
- Bateyes are company settlements of barracks and a few houses (dom-23); the census counts 15,108 barrack dwellings (dom-5).
- Tobacco, rice and cacao in the Cibao, sugar in the south-east, poultry everywhere (dom-22). No source read describes barns or sheds.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/DOM-sources.csv`](tables/DOM-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| dom-1 to dom-4 | S | ONE, census 2022, as reported by El Inmobiliario (Fascículo I; first release) | Walls, roofs and rooms, urban and rural |
| dom-5, dom-6 | S | Diario Libre, from ONE (census 2022; 2018 series) | Dwellings by type and region |
| dom-7, dom-8 | S | ENHOGAR-MICS 2019, roof and wall variables | A second count of materials |
| dom-9, dom-10 | L | El Inmobiliario 2025; Acento 2021 | Board houses |
| dom-11, dom-12 | L | Spanish Wikipedia: architecture of the country; Habitat for Humanity | Periods; self-building |
| dom-13 to dom-24 | L | Wikipedia: cities, economy, agriculture, batey, one tower | Towns, climate, industry, towers |
| dom-25 | D | The Skyscraper Center, Santo Domingo | Heights |
| dom-26 to dom-29 | Ph | Commons: one category, three photographs | Reference only |

- **The census figures are second-hand:** the statistics office's own pages refused the fetch, so its numbers are taken from two newspapers that reproduce its tables.
- **Photographs:** no image was viewed. The tool used returns a page's text, so only a category list and description pages were read. Colours in the tables are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or saved.

## Gaps

- **Everything visual:** colours, roof forms, windows, galleries and eaves rest on no source.
- **Materials by dwelling type** are not published in what was read; the house shares are an estimate. **No statistics** on storeys, building age or any non-residential class, and none by province. Shops, offices and sheds rest on a sentence or two each.
- **Fetches that failed** (not cited):
  - The statistics office's census report page and two further articles of the newspaper that reports it (403); the country disaster risk profile (403); the university repository record of a vulnerability study of Santo Domingo Este (no answer); a list of the country's tallest buildings (404; the title was a guess).
  - A university text on Dominican architecture and the conference paper of the same vulnerability study: the files opened but no usable text could be read from them.
