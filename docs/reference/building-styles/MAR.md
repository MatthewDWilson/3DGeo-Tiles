# Morocco (MAR): ordinary building styles

Half of Morocco's households live in one kind of building: the "modern Moroccan house", a flat-roofed rendered house of ground floor plus two, built wall to wall on a narrow plot with a shop or garage at the street. It is white or cream on the Atlantic coast and in the north and red-pink ochre around Marrakesh. Apartments are the young and growing type, a quarter of urban households in 2024. In the countryside, above all in the Atlas and south of it, houses of stone or rammed earth under flat earth roofs are still a large share. The 2014 census gives households by type of dwelling, wall material, roof material and age; the first results of the 2024 census update the types. Colours, windows, storeys and all non-residential classes are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MAR-regions.csv`](tables/MAR-regions.csv), [`tables/MAR-classes.csv`](tables/MAR-classes.csv), [`tables/MAR-sources.csv`](tables/MAR-sources.csv). Source ids such as `mar-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `mar-country`: Morocco | whole country | Flat-roofed rendered row houses with trade at the street; earth and stone under earth roofs in the mountains and the south. | none | medium |

The survey is at country level, at the owner's request. The parts that differ most, and would need their own region in a later pass:

- **The Atlantic cities (Casablanca to Kenitra):** the most apartments, 30% of urban households in Casablanca-Settat in 2014, and the most shanty housing, 9.7% (mar-1); the colonial new towns in Art Deco and neo-Moorish style (mar-19).
- **The north (Tangier, Tetouan, the Rif):** white and blue houses (mar-21, mar-26); the wettest part, over 1,200 mm a year at Chefchaouen (mar-23); 73.6% of urban households in Moroccan-type houses and 23% in apartments in 2024 (mar-7).
- **Marrakesh and its plain:** the red or ochre city (mar-22); 12.7% of urban households in traditional houses, the highest share (mar-2).
- **The High and Middle Atlas:** stone and rammed earth under earth roofs; winter snow (mar-5, mar-12, mar-23).
- **The valleys south of the Atlas:** rammed-earth kasbahs and fortified villages (mar-15, mar-17); under 120 mm of rain (mar-23).
- **Climate:** `Csa` at Casablanca and `BSh` at Marrakesh are stated (mar-20, mar-22). The other classes in the table are the compiler's reading of the climate zones in mar-23.

## National statistics

Households by type of dwelling, censuses of 2004 and 2014 (mar-2), with the 2024 figures as reported (mar-6):

| Type of dwelling | Urban 2004 | Urban 2014 | Rural 2014 | All 2014 | Urban 2024 | Rural 2024 |
|---|---:|---:|---:|---:|---:|---:|
| Modern Moroccan house | 62.6% | 65.0% | 25.9% | 51.6% | 65.4% | 37.6% |
| Apartment | 12.4% | 17.5% | 0.3% | 11.6% | 24.4% | |
| Traditional Moroccan house | 8.1% | 5.5% | 4.8% | 5.2% | 2.6% | |
| Villa or floor of a villa | 3.3% | 4.5% | 0.8% | 3.2% | 2.7% | |
| Shanty or makeshift dwelling | 8.2% | 5.2% | 3.1% | 4.5% | | |
| Rural-type dwelling | 1.1% | 1.3% | 64.0% | 22.8% | | 53.3% |

Main wall and roof material, 2014 census. These are case counts of the census sample file (730,099 households), which the catalogue warns are not weighted results (mar-3, mar-4):

| Walls | Share | Roof | Share |
|---|---:|---|---:|
| Reinforced concrete, fired brick or block | 75.1% | Slab | 76.3% |
| Pisé or mud brick | 9.8% | Timber, reeds or grass covered with earth | 13.8% |
| Stone laid in mortar | 7.4% | Salvaged sheet, plastic and the like | 5.3% |
| Stone laid in earth | 6.7% | Cement or metal sheet | 2.3% |
| Salvaged materials, timber and other | 0.9% | Timber boards or tiles | 2.1% |

Age of occupied dwellings, 2014 (mar-2):

| Age | Urban | Rural | All |
|---|---:|---:|---:|
| Under 10 years | 21.2% | 19.2% | 20.5% |
| 10 to 19 years | 24.0% | 19.4% | 22.4% |
| 20 to 49 years | 40.6% | 30.8% | 37.2% |
| 50 years and more | 14.2% | 30.5% | 19.8% |

- **Other figures:**
  - The stock was 8.86 million dwellings in 2014, 69.8% of them urban; 12.3% were vacant and 8.0% second homes. Apartments were 48.5% of the vacant urban dwellings and 30.4% of the urban dwellings under ten years old (mar-1, mar-2).
  - The 2012 housing survey gives average floor areas: apartment 85 m², Moroccan house 101 m², villa about 282 m² (mar-8).
  - Urban dwellings over 50 years old fell to 7.4% by 2024 (mar-6).
- **Use in the tables:** `stock_share` is the share of households in 2014, not of buildings: 0.26 detached (rural-type and villa), 0.57 row (modern and traditional Moroccan houses), 0.12 apartment. Shanty housing (4.5%) has no class. The `eras` cells turn the ages into periods counted back from 2014.

## The classes

- **`detached_house`**
  - **Rural-type dwellings** carry almost all the stone (14.1% of households) and earth walls (9.8%) and the earth roofs (13.8%) of the census sample. Set against the 22.8% of households in rural-type dwellings, most of these had stone or earth walls and over half an earth roof in 2014.
  - In the High Atlas earthquake zone 34.6% of dwellings had pisé or mud-brick walls, 16.2% stone laid in earth and 51.6% earth roofs; stone leads in Chichaoua and Azilal, earth in Al Haouz, Ouarzazate and Taroudannt (mar-5).
  - Rammed-earth walls are 50–60 cm thick and stone walls 40–90 cm, with one to three storeys; in small towns, frames with hollow block are built in phases, starter bars left for the next floor (mar-12).
  - **Villas** are 3.2% of households, on plots of 1,500–3,000 m² in quarters laid out from the 1960s (mar-2, mar-14).
  - The table moves the 2014 shares towards block and slab, since rural-type dwellings fell from 64% to 53% of rural households by 2024 (mar-6). The size of that step is judgement. `thatch` stands for the earth roof, which the vocabulary lacks.
- **`terrace_row`**
  - **The modern Moroccan house:** it grew from the 8 by 8 m courtyard cell of the 1950s, which was meant to be temporary, into a house of ground floor plus two with trade on the street floor, and was named as a type by the 2012 housing survey (mar-13, mar-18).
  - **Traditional houses** (5.2% of households, falling): courtyard houses of two or more storeys with almost no openings to the street, in earth or brick (mar-15, mar-16); attached earth houses inside the fortified villages of the south (mar-17).
  - Slab roofs and rendered block follow from the census sample. The unrendered share (0.10) and the colours are judgement.
- **`apartment`**
  - A young stock, concentrated in Casablanca and Rabat (mar-1). Older blocks: Art Deco, neo-Moorish and streamline blocks of the colonial new towns, where the 1914 rules set four storeys and flat roofs (mar-15, mar-19), and the collective blocks of the 1950s (mar-18).
  - Shanty-town households are being rehoused in apartment complexes or on serviced plots (mar-20).
  - No source describes the recent blocks; storeys, materials and colours are judgement.
- **`shop_commercial`**
  - Ground floors of modern Moroccan houses (mar-13). Nothing was found on retail sheds or malls; the row is nearly empty.
- **`office`**
  - Casablanca: whitewashed colonial administrative buildings with green roof tile, textured concrete of the 1970s, and recent towers (mar-19, mar-20). No heights were found.
- **`industrial`**
  - Greater Casablanca has about 56% of industrial employment (mar-20); the northern port platform hosts several hundred firms (mar-24). The exposure model classes a quarter of industrial buildings as steel (mar-10). Nothing describes their look.
- **`rural_farm`**
  - The rural-type dwelling is the farmstead, so the row repeats part of `detached_house`: stone 0.45, earth 0.35, earth roofs 0.55. Barns and sheds were not surveyed.
- **A check from a model:** the GEM exposure model (mar-9, mar-10), built from the same census, gives about 10% earthen and 15% stone residential buildings and puts nearly all at one to three storeys. It agrees with the census sample because it is derived from it.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/MAR-sources.csv`](tables/MAR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mar-1, mar-2 | S | HCP, note and study on the housing stock, census 2014 | Dwelling types, age, vacancy |
| mar-3, mar-4 | S | Census 2014 sample in the IHSN catalogue | Wall and roof materials |
| mar-5 | S | EcoActu, reporting HCP | Materials in the High Atlas |
| mar-6, mar-7 | S | Hespress, reporting HCP; HCP regional sheet | Census 2024 |
| mar-8 | S | La Vie éco, reporting the 2012 housing survey | Floor areas by type |
| mar-9 to mar-11 | D | GEM global exposure model, Morocco | Modelled classes and storeys |
| mar-12 | L | González-Rodrigo et al. 2024 | Village and small-town construction |
| mar-13, mar-14 | L | Medkouri 2021; Navez-Bouchanine 2002 | The modern Moroccan house; villa quarters |
| mar-15 to mar-24 | L | Wikipedia: architecture, cities, climate | Context named in the text |
| mar-25 to mar-28 | Ph | Wikimedia Commons categories and one file | What is photographed; no shares |

- **Photographs:** three category pages and one file page were read, as reference only. The images themselves could not be viewed, so no colour rests on a photograph. Nothing is copied.
- **Texts:** all statistics, papers and articles are summarised in the compiler's words.

## Gaps

- **Wall and roof materials are sample case counts** from a catalogue page, not published tables, and they are not split by type of dwelling or by town and countryside. The split in the tables is the compiler's arithmetic.
- **The 2024 census** was seen only through a press report and one regional sheet; its material tables were not found.
- **Households, not buildings:** a modern Moroccan house often holds several households, so the shares overstate it against villas and rural dwellings.
- **Storeys:** no statistics. "Ground floor plus two" is from one essay.
- **Colours:** none measured and none read from an image; white, blue and ochre come from descriptions of three cities.
- **Recent apartment blocks, shops, offices and industry:** almost no evidence.
- **Shanty housing** (4.5% of households in 2014) has no class and no look.
- **Fetches that failed** (not cited):
  - The Swiss reconnaissance paper on the 2023 earthquake (verification page) and a paper on Moroccan house types in the HAL archive (access denied).
  - Wikipedia pages on the slum-clearance programme (no such title); the article on Moroccan architecture was read to two thirds of its length.
