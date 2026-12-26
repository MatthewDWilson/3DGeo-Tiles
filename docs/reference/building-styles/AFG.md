# Afghanistan (AFG): ordinary building styles

Afghanistan is surveyed here as one region, the whole country. It is a country of earth houses: in the living-conditions survey of 2016-17, two thirds of households had external walls of sun-dried mud brick, almost a fifth of stone laid in mud, and only 15% of fired brick or concrete, which are found mostly in the towns. Seven in ten roofs are flat roofs of timber and earth; one in eight is of mud brick, that is domes and vaults, the roof of the west and north. Most houses stand inside a walled compound and are one storey high. Flats are under 1% of households, nearly all in Kabul. Dwelling type, wall and roof material and building period rest on weighted statistics; forms and colours are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/AFG-regions.csv`](tables/AFG-regions.csv), [`tables/AFG-classes.csv`](tables/AFG-classes.csv), [`tables/AFG-sources.csv`](tables/AFG-sources.csv). Source ids such as `afg-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `afg-country`: Afghanistan | whole country | Flat-roofed mud-brick and stone houses inside walled compounds; domed mud-brick roofs in the west and north; flats under 1% of households. | none | medium |

The country is not split. The parts that differ most, and would be the first regions of a later split:

- **Kabul:** 90% of dwellings are detached houses, of which 26% in a regular layout, 48% irregular and 16% on the hillsides; 6% are flats and 2% flats in mixed-use buildings (afg-4). Soviet-aided blocks and new townships (afg-10 to afg-13). Climate class BSk (afg-13).
- **The west and north (Herat, Badghis, Balkh, Faryab):** domed and vaulted mud-brick roofs (afg-7 to afg-9, afg-18). Climate class BSk at Herat (afg-14).
- **The south (Kandahar, Helmand):** hot, class BSh bordering on BWh (afg-15); no text on its houses was read.
- **The central highlands and the wooded east (Nuristan, Kunar):** stone houses; rural stone walls are 23% (afg-1). The Pamiri house of the Wakhan has a roof light (afg-20). No text on the timber houses of the east was opened.

## National statistics

Households by type of dwelling, 2016-17, weighted (afg-1, table 10.2):

| Type | All | Urban | Rural | Kuchi (nomads) |
|---|---:|---:|---:|---:|
| Single-family house | 68.3% | 51.9% | 78.7% | 5.2% |
| Part of a shared house | 25.6% | 46.0% | 20.1% | 0.9% |
| Flat | 0.5% | 1.2% | 0.2% | 0.2% |
| Tent | 4.5% | 0.1% | 0.0% | 88.0% |
| Temporary shelter, shack | 1.1% | 0.7% | 0.9% | 5.8% |

Main material of external walls and roof, households, weighted (afg-1, tables 10.3 and 10.4):

| Walls | All | Urban | Rural | Roof | All | Urban | Rural |
|---|---:|---:|---:|---|---:|---:|---:|
| Mud brick, mud | 66.6% | 55.1% | 70.7% | Wood with mud | 71.5% | 52.1% | 78.4% |
| Stone with mud | 17.7% | 1.9% | 23.4% | Mud brick | 12.5% | 4.9% | 15.2% |
| Fired brick, stone | 10.6% | 30.8% | 3.4% | Girders with fired brick | 9.6% | 23.6% | 4.6% |
| Concrete | 4.3% | 12.0% | 1.6% | Concrete | 5.7% | 18.7% | 1.2% |
| Other | 0.7% | 0.2% | 0.9% | Tin, metal | 0.3% | 0.3% | 0.2% |

- **Floors:** mud or earth in 82.1% of households (afg-1).
- **Building period:** 62.6% of dwellings were built after 1997 (30.6% in 1997-2006, 20.4% in 2007-2011, 9.2% in 2012-2014, 2.4% since; afg-1).
- **The microdata catalogue** gives the same categories as unweighted counts (afg-2, afg-3): 63% mud-brick walls and 75% wood-and-mud roofs.
- **Buildings:** the exposure model has 6.4 million residential, 0.4 million commercial and 0.1 million industrial buildings for 2025 (afg-5).
- **Why `stock_share` is empty:** the counts are of households, not buildings.

## `afg-country`: the classes

- **`detached_house`**
  - The compound house: rooms in a line along one side of a yard, facing the sun, with a veranda, inside a mud wall 3-5 m high that also holds stores and animal shelters (afg-6).
  - Walls: pakhsa (layers of poured mud about 0.5 m high, walls 40-80 cm thick) is commoner and larger than adobe brick (35-50 cm walls), both on dry-stone footings (afg-6). Stone walls in the highlands (afg-1).
  - Roofs: flat, of round timber beams about 0.6-1.0 m apart, mats or poles and 60-100 mm of clay with a mud and straw plaster, not tied to the walls (afg-6, afg-7). Mud-brick vaults (pooshesh) span about 3 m; shallow vaults between steel or concrete girders are the urban roof (afg-7).
  - Domes: about 95% of houses in the 2023 Herat earthquake area had adobe domed roofs (afg-8); domed houses are spread over all of Herat's municipal area and are being replaced by houses of industrial materials (afg-9).
  - Storeys: adobe and pakhsa houses are mostly one storey, rarely two (afg-6). The two-storey brick and concrete city house is the compiler's knowledge.
- **`terrace_row`**: 46% of urban households live in part of a shared house (afg-1), which is a tenure, not a form. Houses built wall to wall in irregular districts and on hillsides (afg-4, afg-17). Shares in the row are urban wall materials, not a count of rows.
- **`apartment`**: four-storey mikrorayon blocks from the 1960s and six-storey ones in the 1980s (afg-10), about sixty in all (afg-13), prefabricated concrete with 30-40 flats each (afg-11); planned townships since 2001 (afg-12). Kabul's flats: 22,818 units and 8,031 in mixed-use buildings (afg-4).
- **`shop_commercial`**: commercial land is 3% of Kabul's built-up area (afg-4); Kandahar's bazaars and a commercial strip (afg-15). Nothing describes the buildings.
- **`office`**: nothing found.
- **`industrial`**: industrial land is 5% of Kabul's built-up area (afg-4); industrial parks at Herat and Kandahar (afg-14, afg-15).
- **`rural_farm`**: the rural columns of the tables above; walled compounds (qala) of up to a hectare (afg-6).

## Sources

Opened on 26 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/AFG-sources.csv`](tables/AFG-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| afg-1 | S | Central Statistics Organization, Living Conditions Survey 2016-17, analysis report, chapter 10 | Dwelling type, walls, roofs, floors, period |
| afg-2, afg-3 | S | The same survey in the IHSN catalogue, wall and roof variables | Categories, unweighted counts |
| afg-4 | L | UN-Habitat, Knowing Kabul | Kabul's dwelling typology and land use |
| afg-5 | D | Global Earthquake Model, Afghanistan exposure model | Building counts |
| afg-6 | L | Mashal and Jiménez Rios 2025 | Rural earthen houses |
| afg-7 | L | Aloko and Ulfat, World Housing Encyclopedia housing report | House and roof types |
| afg-8 | L | Alluqmani and others 2026 | Herat domes |
| afg-9 | L | Samimi 2018, thesis abstract | Herat's domed houses |
| afg-10 to afg-12 | L | Nasseri 2014; Sallah 2024; Ghanizada 2025 | Soviet blocks, townships |
| afg-13 to afg-15 | L | Wikipedia: Kabul, Herat, Kandahar | Climate, dwelling counts, land use |
| afg-16 | Ph | Commons category: Houses in Afghanistan | Where photographs were looked for |
| afg-17 to afg-20 | Ph | Four Commons files (DFAT, CC BY 2.0; Arnesen, CC BY-SA 2.0; Klika, public domain; Vicart, CC0) | Captions only |

- **Photographs:** the file pages were read for caption, author and licence. The fetch tool returns a page's text, so no image was seen. None is copied anywhere.
- **Texts** are summarised in the compiler's words.

## Gaps

- **Roof material has no term** for an earth roof: `roof_materials` is empty for houses although the shares are known. Domes are written as `barrel`.
- **Colours and roof forms beyond flat and dome** are judgement; no photograph could be viewed.
- **Storeys** of houses: no statistic; one review only (afg-6).
- **Flats, shops, offices, industry, farm buildings:** almost no description. The glass-fronted markets, wedding halls and offices of the cities are the compiler's knowledge.
- **Regional tables** by province exist in afg-1 only as a figure on building period; walls and roofs were read nationally and by urban and rural.
- **Fetches that failed** (not cited): the State of Afghan Cities 2015 volume (too large; one copy 404); the Habitat III country report (text not extractable); the OpenQuake South Asia construction-practices page (404); a GEM risk profile on PreventionWeb (403); a UNDP story on vernacular building (403); a CORE copy of a survey of Afghan vernacular houses (403).
