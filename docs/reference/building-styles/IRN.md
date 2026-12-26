# Iran (IRN): ordinary building styles

Iran is three-quarters urban, and its towns are built wall to wall: steel or concrete frames filled with brick, under flat roofs, open to the street and the yard and blank at the sides. The 2011 census found a steel frame in 26% of dwellings, a concrete frame in 18% and neither in 55%; in villages 79% had neither. Older town houses and most village houses are therefore plain masonry, and on the plateau many are still adobe under domes, vaults or flat earth roofs. The wet Caspian coast is the exception, with verandas, raised floors and hipped roofs now covered in sheet metal. Since 2007 the Mehr scheme has added about two million flats, mostly in new towns. No source opened describes facades, and no photograph could be viewed: facing materials (buff brick, cut stone, render) and every colour are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `irn-country`.

Data: [`tables/IRN-regions.csv`](tables/IRN-regions.csv), [`tables/IRN-classes.csv`](tables/IRN-classes.csv), [`tables/IRN-sources.csv`](tables/IRN-sources.csv). Source ids such as `irn-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Iran is surveyed as one region. A later split would start from these differences:

- **The Caspian coast (Gilan, Mazandaran):** houses on platforms or posts, with porches on one to four sides; hip roofs most common, gables on the plain; roof slopes of 10-20% on the plain, 30-40% in the foothills and more in the mountains; thatch and wooden lath now mostly replaced by sheet metal (irn-9). Rain is nearly constant and timber plentiful (irn-10). Dwellings are the smallest in the country: 82 m² in Gilan (irn-1).
- **The desert towns (Yazd, Kerman, Kashan, Nain, Bam):** adobe, domes and wind towers (irn-17, irn-18). Yazd is built almost wholly of adobe (irn-18) and has the largest dwellings, 135 m² (irn-1).
- **Tehran:** 41% of units had steel frames and 11% concrete as early as 1996, over 60% in the northern districts and under a third in parts of the south (irn-3). Dwellings average 85 m² (irn-1).
- **Mountain villages:** Masuleh in the Alborz, mostly two storeys, each roof the yard of the house above (irn-20); Abyaneh, of red mud brick with lattice windows and wooden balconies (irn-19).
- **Not surveyed:** Khuzestan and the Gulf coast, Kurdistan and the Zagros, Azerbaijan, Khorasan, Sistan.

## National statistics

Usual residential units by skeleton, censuses of 2006 and 2011 (irn-1). "Other" is every unit with neither a steel nor a concrete frame: brick with steel or timber beams, block, stone, timber and adobe.

| | Units | Metal | Reinforced concrete | Other | Not stated |
|---|---:|---:|---:|---:|---:|
| 2006, all | 15.86 million | 25.7% | 12.0% | 61.2% | 1.0% |
| 2006, urban | 11.43 million | 33.1% | 14.5% | 51.2% | 1.2% |
| 2006, rural | 4.43 million | 6.6% | 5.7% | 87.1% | 0.7% |
| 2011, all | 19.95 million | 25.9% | 18.2% | 55.0% | 0.9% |
| 2011, urban | 14.78 million | 31.7% | 20.7% | 46.6% | 0.9% |
| 2011, rural | 5.17 million | 9.5% | 11.1% | 78.7% | 0.7% |

- **Floor area, 2011** (irn-1): 98.9 m² a dwelling; urban 102.1, rural 89.5. Tehran 85.4, Gilan 82.3, Isfahan 123.6, Yazd 134.8.
- **2016** (irn-2): 24.2 million households of 3.3 persons; 74.0% urban, up from 71.4% in 2011; 60.5% of households own, 30.7% rent (36.7% in towns, 12.3% in villages).
- **Tehran, 1996** (irn-3): 1,484,138 residential units; steel 41%, concrete 11%, other 46%, unknown 2%. Steel and concrete are the newer and larger buildings.
- **The census form of 2016** (irn-4) asks whether a dwelling is an apartment or a house, its skeleton, and for the rest its material: brick and steel, brick and wood, block, all brick or stone, all wood, adobe and wood, adobe and mud. The tables were not opened.
- **Why `stock_share` is empty:** the census counts dwellings, not buildings, and no split of apartments and houses was opened.

## `irn-country`: the classes

- **`detached_house`** (low)
  - Free-standing houses are a village and small-town type; in towns houses share side walls (irn-5).
  - **The rural brick house:** one storey, about 5 by 9 m and 3 m high, brick walls tied by concrete columns and beams, about 5 m from its neighbour, openings on a quarter of the wall (irn-7).
  - **The adobe house:** one storey, about 12 by 12 m, walls 0.7-0.8 m thick, small windows, roofs of adobe domes or vaults or flat on timber joists, all coated in mud and straw that is renewed every four to six years; found across the country and most in the desert (irn-8).
  - **The Caspian house:** see above (irn-9, irn-10). Openings are 20-40% of the front on the plain and about 15% in the mountains (irn-9).
  - Roof materials in the table use `thatch` for the mud-and-straw roof and `barrel` for vaults and domes.
- **`terrace_row`** (low)
  - The steel frame with brick infill and a brick jack-arch roof: two to five floors of 3 m, 12-20 by 9-15 m, party walls on two sides and openings on the other two; 30-40% of urban construction in most cities, less in the north and near the desert; about half of all buildings finished in the early 1970s had jack-arch floors (irn-5).
  - Older masonry houses make up the census's "other": 47% of urban dwellings in 2011 (irn-1).
  - Facing brick, stone fronts and render are in the table by judgement.
- **`apartment`** (low)
  - Low-rise blocks: four to six floors of 2.7 m, five to nine dwellings, a window over about 70% of the front wall (irn-6).
  - **Mass housing:** the Mehr scheme, begun in 2007, was planned for two million dwellings in five years and is described as about two million affordable apartments (irn-11, irn-12); Parand, a new town near Tehran, was occupied between 2012 and 2015 (irn-13).
  - Average new dwelling about 80 m² (irn-11).
  - No source gives storeys of the stock, the share of towers, or facade materials.
- **`shop_commercial`** (low): the steel-frame type is also built with shops under dwellings (irn-5). Otherwise judgement; colours are empty.
- **`office`** (low): no evidence beyond the names of Tehran's tower complexes (irn-22).
- **`industrial`**: no evidence. The row is empty.
- **`rural_farm`** (low): the row describes rural dwellings. On the Caspian coast the space under the house serves as store, byre or poultry house (irn-9). Nothing was found on barns, stables or poultry halls.

## Sources

Kinds: S statistics, L literature, D dataset, Ph photograph or category page (reference only).

| Id | Kind | Source | Used for |
|---|---|---|---|
| irn-1 | S | Statistical Centre of Iran, selected findings of the 2011 census | Dwellings by skeleton, 2006 and 2011; floor area by province |
| irn-2 | S | Statistical Centre of Iran, 2016 census selected results | Households, urban share, tenure |
| irn-3 | S | JICA, seismic microzoning of Greater Tehran, chapter 2 | Tehran dwellings by structure and district, 1996 census |
| irn-4 | D | 2016 census questionnaire, English translation (IPUMS) | The census categories |
| irn-5 to irn-8 | L | World Housing Encyclopedia reports 25, 26, 27, 104 | Steel-frame, confined-brick and adobe housing |
| irn-9, irn-10 | L | Ahmadi and others 2024 (Mazandaran); Taheri 2018 (Gilan) | Caspian rural houses |
| irn-11 to irn-13 | L | Wikipedia, Construction industry in Iran; two papers on Mehr housing (abstracts) | Stock, output, the Mehr scheme |
| irn-14 to irn-20 | L | Wikipedia: Iranian architecture, Tehran, Architecture of Tehran, Windcatcher, Yazd, Abyaneh, Masuleh | Background and regional types |
| irn-21 to irn-27 | Ph | Wikimedia Commons: three category pages, four photograph pages | Reference; pages read, images not viewed |

## Gaps

- **Apartments against houses:** the census asks it, but no table was opened. The Statistical Centre's site did not connect; its 2016 findings on another host are in Persian with a font the reader could not decode.
- **Material of the 55% "other":** brick with steel beams, brick with timber, block, stone and adobe are not separated in what was opened, so the adobe share is judgement.
- **No statistics on appearance:** facing material, colour, roof form and windows. The pack's main apartment look, the stone-fronted infill block, rests on no source.
- **Storeys and building age:** nothing opened. `eras` is empty in every row.
- **Non-residential buildings:** no count and no description of shops, offices, factories or farm buildings.
- **Photographs:** pages could be read only as text; no colour or form was checked.
- **Other sources that failed:** Encyclopaedia Iranica on rural housing in Gilan (403); four studies of Tehran facade materials (two pages redirected without content, two 403); a paper on the Isfahan building stock (503, and a certificate error on a second host); a news article on construction materials by province (404); a UN-Habitat country page (empty); a design-magazine article on travertine (403); three Wikipedia titles guessed for Mehr housing, housing in Iran and Ekbatan (404).
- **Köppen classes** are the compiler's, not from a source.
