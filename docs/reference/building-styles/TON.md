# Tonga (TON): ordinary building styles

Tonga's ordinary building is a detached single-storey house under a corrugated iron roof. The 2021 census counted 18,847 households: 89% live in a detached one-family house and another 9% in a house made of several small structures. Walls divide almost evenly between wood (49%) and concrete, cement or brick (47%); metal walls are under 4% and traditional walls almost gone. A household survey of 2019 shows that most of the "wood" is plywood sheet on a timber frame, the form of the cyclone house built in reconstruction programmes for forty years. Iron covers 92% of roofs. Flats and attached houses are each about 1% of households. Shops, offices and sheds are barely described: those classes below are mostly judgement.

**Status:** desk research by a software agent, 25 and 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/TON-regions.csv`](tables/TON-regions.csv), [`tables/TON-classes.csv`](tables/TON-classes.csv), [`tables/TON-sources.csv`](tables/TON-sources.csv). Source ids such as `ton-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `ton-country`: Tonga | whole country | The same block and timber houses under iron roofs occur in every island group; only the mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **Tongatapu (73% of households) and Vava'u:** concrete about half of walls (ton-1). Nuku'alofa is the only town with a business district (ton-6).
- **Ha'apai and the Niuas:** wood about three quarters and 70% of walls; Ha'apai also has the highest share of wood roofs (10%) (ton-1).
- **Climate:** `Af`, as given for Nuku'alofa, about 1,720 mm of rain a year with no dry season (ton-5).

## National statistics

Households by material of the outer wall of the main dwelling, census 2021 (ton-1):

| Division | Households | Wood | Metal | Concrete, cement or brick | Traditional or other |
|---|---:|---:|---:|---:|---:|
| Tongatapu | 13,705 | 48.0% | 3.7% | 48.0% | 0.3% |
| Vava'u | 2,790 | 47.1% | 3.2% | 49.5% | 0.2% |
| Ha'apai | 1,157 | 75.1% | 2.7% | 21.9% | 0.3% |
| 'Eua | 931 | 40.3% | 3.4% | 53.9% | 2.4% |
| Ongo Niua | 264 | 70.1% | 3.8% | 25.8% | 0.4% |
| Urban | 4,069 | 52.7% | 2.5% | 44.6% | 0.2% |
| Rural | 14,778 | 48.5% | 3.9% | 47.2% | 0.4% |
| **Tonga** | **18,847** | **49.4%** | **3.6%** | **46.6%** | **0.4%** |

- **Roofs (ton-1):** metal 91.5%, wood 6.6%, concrete 1.7%, traditional 0.1%. The wood share is high against the 2019 survey sample (1.5% wood planks; ton-4); it is entered as given.
- **Building structure (ton-1):** detached one-family house 88.9%; one-family house of several small structures 9.1%; building with two or more apartments 0.8% (153 households); dwelling attached to a shop or other non-residential building 1.2%. There is no category for a house attached to other houses (ton-2).
- **A finer split of walls (ton-3):** the 2019 survey sample gives plywood 39%, cement 21%, wood planks 13%, bricks 11%, cement blocks 9%, cardboard 3%, metal 3%. Plywood outnumbers boards three to one; the tables use that ratio to split the census wood.
- **Floors (ton-1):** concrete 83%, wood 15%.
- **Age:** not in the tables read. `eras` is empty.

## `detached_house`

- **Two kinds in equal numbers:** the painted concrete-block house and the timber-framed house clad in plywood or boards (ton-1, ton-3).
- **The cyclone resilient house** ("hurricane house"), a two-room timber-framed house clad in plywood on a concrete slab, has been the standard reconstruction house for about 40 years (ton-9). After the 2022 tsunami, resettlement houses were one-bedroom units (ton-11).
- **Remittances** from Tongans abroad pay for building materials and imported kitset houses, locally called fale 'Amelika (ton-8, ton-6).
- **The traditional fale,** a curved thatched roof on tree-trunk posts with woven screens (ton-7), survives in 61 households with traditional walls (ton-1).
- Roof forms, pitch, colours, windows and storeys are judgement; no photograph was viewed.

## `terrace_row`

- Only dwellings attached to shops are counted (233 households, ton-1). Nothing describes attached houses.

## `apartment`

- 153 households (0.8%) live in buildings with two or more apartments (ton-1). Their form is not described.

## `shop_commercial`

- **The village shop (fale koloa):** a one-room building or a shipping container with a wire grate over the window (ton-12); in many villages these are run by Chinese owners (ton-13, ton-14).
- **Central Nuku'alofa** burned in the 2006 riots and was rebuilt from 2008, mainly in reinforced concrete with glass windows; the buildings it replaced were timber-framed or timber and concrete (ton-5, ton-10).

## `office`

- No tall building was found. The rebuilt centre's buildings are concrete and glass (ton-10). Heights are judgement.

## `industrial`

- No source read describes industrial buildings.

## `rural_farm`

- The row describes village dwellings of the 14,778 rural households: walls wood 48.5%, concrete 47.2%, metal 3.9%; roofs metal 91.2% (ton-1). Farm sheds and allotment shelters are not described in any source read.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/TON-sources.csv`](tables/TON-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| ton-1 | S | Census 2021, household tables H3 to H5 | Structure, wall, roof, floor by division |
| ton-2 | S | Census 2021 household questionnaire | How the questions were asked |
| ton-3, ton-4 | S | MICS 2019, wall and roof variables | Plywood against boards |
| ton-5 to ton-7 | L | Wikipedia: Nuku'alofa, Tonga, Tongan art | Town, climate, traditional fale |
| ton-8 | L | 'Ilaiu 2009, Interstices 10 | Remitted materials and kitset houses |
| ton-9 | L | Leger and Azuhata 2022 | The cyclone resilient house |
| ton-10, ton-11 | L | RNZ 2012 and 2022 | Rebuilt centre; resettlement houses |
| ton-12 to ton-14 | L | Tonga Pocket Guide; Wikipedia, Chinese in Tonga; Kaniva Tonga | Village shops |
| ton-15 | Ph | Commons: Buildings in Tonga | Reference only |

- **Photographs:** no image was viewed; only the category list was read. Colours are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or kept.

## Gaps

- **Everything visual:** colours, roof forms, windows and eaves rest on no source.
- **No statistics** on storeys, building age, or any non-residential class; houses attached to houses are not a census category.
- **Fetches that failed** (not cited):
  - The 2021 census analytical report on a regional statistics library (403); the 2016 census basic tables (file over the size limit) and analytical report (expired certificate); the global exposure model summary for Tonga (404).
  - A survey of households after Cyclone Gita (the file's text could not be searched usefully); a Red Cross press release (403); the Prime Minister's Office rebuilding page (timed out); a New Zealand housing agency page on houses shipped to Tonga (empty); a journal paper on aid houses in Ha'apai (403); a Māori news article on shop ownership (404).
