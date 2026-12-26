# Thailand (THA): ordinary building styles

Thailand is a country of detached houses that are turning from timber to concrete. In 2024, 70.3% of private households lived in a detached house, 14.1% in a shophouse, row house or commercial building, 7.7% in a townhouse or semi-detached house and 7.3% in a condominium unit (tha-1). Of all dwellings, 71.6% were of brick or concrete, 18.9% part brick and part wood, and 9.2% wood (tha-1); in 2000 wood was still the largest group (tha-6). The ordinary new house is a concrete frame with brick or block infill, rendered and painted, under a steel-trussed roof of concrete tile, fibre cement or metal sheet (tha-8). The older house is of timber on posts, or has had its open ground floor walled in with masonry. Towns are lined with concrete shophouses about 4 m wide and three or four storeys high (tha-9, tha-10). Greater Bangkok is another country: 30% detached houses, 25% townhouses and 25% condominium units (tha-1). Dwelling type and wall and roof material are statistics; roof forms, colours, windows and the non-residential classes are judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/THA-regions.csv`](tables/THA-regions.csv), [`tables/THA-classes.csv`](tables/THA-classes.csv), [`tables/THA-sources.csv`](tables/THA-sources.csv). Source ids such as `tha-3` refer to the last file and to the [sources](#sources) list.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `tha-country`: Thailand | whole country | The survey is at country level; the same house types and shophouses occur everywhere, in different shares. | none | medium |

The parts that differ most, and would be regions in a fuller survey:

- **Greater Bangkok** (Bangkok, Nonthaburi, Pathum Thani, Samut Prakan): townhouses, condominiums and towers; 87% masonry (tha-1). A quarter of the population lives in the metropolitan region (tha-16).
- **The north-east (Isan):** 93% detached houses; only 53% masonry, 40% half brick and half wood (tha-2).
- **The north:** 91% detached; 21% wood, the highest share, and 25% half-and-half (tha-2).
- **The south:** 79% detached, 16% row houses; 83% masonry (tha-2); low roofs against storms (tha-6); Sino-Portuguese shophouses in Phuket (tha-13).
- **Climate:** savanna over most of the country, monsoon in most of the south and far east, rainforest in part of the south (tha-14, tha-15). The codes `Aw`, `Am`, `Af` in the table are the compiler's.

## Statistics

Private households by type of dwelling and construction material, 2024, percent (tha-1, tha-2, tha-3; Household Socio-Economic Survey). The yearbook labels the dwelling types slightly differently on its two pages.

| | Kingdom | Greater Bangkok | Central | North | North-east | South |
|---|---:|---:|---:|---:|---:|---:|
| Detached house | 70.3 | 30.2 | 64.6 | 91.0 | 92.8 | 79.2 |
| Shophouse, row house, commercial building | 14.1 | 18.6 | 24.3 | 6.5 | 4.5 | 15.6 |
| Townhouse or semi-detached (twin) house | 7.7 | 24.5 | 7.6 | 0.6 | 0.4 | 3.7 |
| Condominium unit, apartment or flat | 7.3 | 24.6 | 3.3 | 1.7 | 2.3 | 1.3 |
| Brick, concrete or stone | 71.6 | 87.3 | 79.5 | 53.4 | 53.0 | 82.5 |
| Wood | 9.2 | 6.1 | 9.4 | 21.1 | 6.7 | 7.0 |
| Part brick, part wood | 18.9 | 6.4 | 10.8 | 24.5 | 40.1 | 10.0 |

- **Change:** between the censuses of 2000 and 2010, dwellings of cement or brick rose from 4.4 to 11.0 million, wooden ones fell from 6.7 to 4.6 million, and half-and-half ones rose from 3.1 to 4.4 million (tha-6). In 2010, 77.3% of households lived in detached houses (tha-6); the share has fallen to 70.3%.
- **Detached houses only:** nearly all wood and half-wood dwellings are detached houses, so about 60% of detached houses are masonry, 27% half-and-half and 13% wood. This is the compiler's arithmetic, not a published figure.

Main roof and wall material of surveyed households, 2019 (tha-4, tha-5). These are unweighted counts of 22,237 households in the data file, so they are close to, but not, national shares.

| Roof | % | Exterior wall | % |
|---|---:|---|---:|
| Tiles (the form calls them ceramic; in practice all tiles) | 60.5 | Cement (rendered masonry) | 55.5 |
| Zinc (galvanised sheet) | 34.3 | Cement blocks | 19.1 |
| Steel, aluminium and other metal | 3.2 | Wood planks | 14.9 |
| Cement | 1.2 | Stone with cement; bricks | 5.3 |
| Thatch, grass, wood | 0.7 | Tin | 2.1 |
| | | Bamboo, plywood, boards, other | 3.1 |

## Classes

- **`detached_house`**
  - **New:** one to three storeys, cast concrete frame, clay brick or concrete block infill, steel roof trusses, roof of cement sheet, metal sheet, glazed or cast cement tile (tha-8). Houses sampled in the north and south were single-storey with concrete or block walls; public housing uses gabled tile roofs (tha-6).
  - **Old:** timber on posts with a steep gabled roof and long eaves; lower roofs and hipped forms in the south (tha-11, tha-12). Many have a masonry ground floor added under the timber floor; sampled north-eastern houses were mostly of two storeys in wood, concrete or both (tha-6).
  - **Suburbs:** estates of detached houses since the 1960s, later gated (tha-20, tha-21).
  - Roof forms, the split of tiles into concrete, fibre cement and clay, and all colours are judgement. Photograph pages were read for licence only (tha-30, tha-31).
- **`terrace_row`**: townhouses and twin houses, a quarter of Greater Bangkok's dwellings and under 1% in the north and north-east (tha-1, tha-2); public housing builds both (tha-6). Timber row houses are the older form (tha-9). Sizes and looks are judgement.
- **`apartment`**: 7.3% of households, 24.6% in Greater Bangkok (tha-1). Public housing condominium blocks are brick-walled concrete frames (tha-6). No count of blocks by height; the mix of rental blocks, low condominiums and towers is judgement.
- **`shop_commercial`**: the concrete shophouse, the developers' standard after 1960, up to four storeys, on units of 4 m or 5 m by 12 m, its front later caged in steel and its roof built over (tha-9, tha-10); it lines most streets of Bangkok (tha-16). Timber shophouses came before (tha-9). In the south, one- and two-storey Sino-Portuguese shophouses with Chinese tile roofs (tha-13, tha-29).
- **`office`**: Bangkok has 581 buildings over 90 m, from the boom of the 1980s onward (tha-16). No other evidence.
- **`industrial`**: 62 industrial estates in 16 provinces (tha-19); steel-framed factories (tha-7). Looks are judgement.
- **`rural_farm`**: the farmhouse follows the rural material figures above: masonry about half, half-and-half a quarter (north) to two fifths (north-east), wood 7 to 21%. Small farms: 43% under 10 rai (tha-18). Nothing was found on barns and sheds.

## Sources

Opened on 25 December 2026; full titles, URLs and licences are in `THA-sources.csv`. 31 sources: 5 statistics (tha-1 to tha-5), 18 literature (tha-6 to tha-23) and 8 photograph pages (tha-24 to tha-31).

- **Strongest:** the statistical yearbook's housing table (tha-1, tha-2), the household survey's roof and wall variables (tha-4, tha-5), the university survey report that reprints the 2010 census tables (tha-6) and the engineer's house description (tha-8).
- **Photographs:** three category lists and five file pages were read for author and licence. The images could not be viewed, so no colour or form is read from a photograph. None is copied.
- **Texts** are summarised in the compiler's words.

## Gaps

- **Storeys and roof form are not in any statistic found.** Single- against two-storey houses, and gable against hip, are judgement.
- **Roof tiles are one category** in the survey; concrete, fibre cement and clay tile cannot be separated. No market-share source could be read.
- **Detached houses by material** is derived, not published. The census microdata would give it directly.
- **Shophouses are counted with row houses**, and by household, not by building.
- **Apartments:** no heights. The Bangkok rule limiting buildings on narrow streets to 23 m, said to explain the eight-storey condominium, appeared only in search results; the newspaper page redirected to a paid-access gate and the journal paper's text could not be extracted, so the rule is not cited.
- **Non-residential and farm buildings:** almost no evidence.
- **Refused or failed:** the 2022 household survey report (two copies, both over the fetch size limit; the 2019 survey's roof and wall variables were read from the microdata catalogue instead); the Wikipedia page "Housing in Thailand" (404, a guessed title); a newspaper article (redirect to a paid gate, not followed); a university thesis on townhouses (no answer in 30 s); two papers whose PDF text could not be extracted. None was retried by another route.
