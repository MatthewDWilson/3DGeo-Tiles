# Côte d'Ivoire (CIV): ordinary building styles

Côte d'Ivoire's ordinary building is one storey high under a sheet-metal roof. In the 2015 household survey three quarters of dwellings had sheet-metal roofs (75.8%), one in six a roof of plant fibre (16.7%) and under 2% a concrete one. Walls are cement (45.7%) or earth (37.3%). The commonest dwelling is not a house on its own but a room or two in a row: 28.3% of households lived in a shared yard (cour commune) and 24.2% in a row house, against 24.3% in a villa or a house standing alone, 16.4% in a traditional hut and 5.0% in a flat. Round Abidjan the shared yard holds more than half the people and 93% of roofs are sheet metal. Tall buildings are a matter of one district, the Abidjan Plateau. Those shares are statistics. Roof forms, the share of plastered walls, every colour and every window are not: no photograph could be viewed for this page, and the cells for them are empty.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/CIV-regions.csv`](tables/CIV-regions.csv), [`tables/CIV-classes.csv`](tables/CIV-classes.csv), [`tables/CIV-sources.csv`](tables/CIV-sources.csv). Source ids such as `civ-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `civ-country`: Côte d'Ivoire | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. No regional statistics were found; the parts that differ most, from the descriptions opened:

- **Abidjan:** 5.6 million of the country's 29.4 million people (civ-9). Shared yards and rows under sheet metal; estates of flats and low houses in Yopougon and Abobo (civ-17); villas in Cocody and Marcory (civ-13); the only towers, on the Plateau (civ-14).
- **The savanna north:** round earth houses of the Senufo, thatched in the wetter south of their area and flat-roofed further north (civ-19).
- **The forest south and the other towns:** nothing specific was found. The country is 52.5% urban, with 17 towns of over 100,000 people (civ-9).

Climate classes (`Am`, `Aw`) are the compiler's, not from a source.

## National statistics

Households by type of dwelling, national household surveys (civ-1; the types are those of civ-6):

| Type | 2008 | 2015 | Survey class |
|---|---:|---:|---|
| Shared yard (cour commune) | 37.7% | 28.3% | `terrace_row` |
| Row house built by a private owner | 11.3% | 23.3% | `terrace_row` |
| Row house built by a housing company | 2.5% | 0.9% | `terrace_row` |
| House standing alone (maison isolée) | 11.7% | 16.7% | `detached_house` |
| Villa | 7.6% | 7.6% | `detached_house` |
| Traditional hut (case traditionnelle) | 21.4% | 16.4% | `detached_house` |
| Shack (baraque) | 1.8% | 1.8% | `detached_house` |
| Flat (appartement) | 6.2% | 5.0% | `apartment` |

Materials, national (civ-1):

| Roof | 2008 | 2015 | | Walls | 2008 | 2015 |
|---|---:|---:|---|---|---:|---:|
| Sheet metal | 75.4% | 75.8% | | Cement ("dur") | 64.8% | 45.7% |
| Plant fibre | 18.5% | 16.7% | | Earth (banco) | 29.7% | 37.3% |
| Plastic sheet | – | 3.9% | | "Semi-dur" | – | 10.2% |
| Concrete | 2.9% | 1.6% | | Stabilised earth block | – | 3.8% |
| Tile | – | 0.4% | | Planks | 2.9% | 1.6% |
| Other | 3.1% | 1.5% | | Sheet metal, bamboo, other | 2.6% | 1.5% |

People listed in 5,127 households within 50 km of Abidjan in 2019, the city centre left out (civ-2):

| Type of construction | Share | | Roof | Share | | Walls | Share |
|---|---:|---|---|---:|---|---|---:|
| Shared yard | 55.6% | | Sheet metal | 92.8% | | Hard | 89.1% |
| Single house | 20.1% | | Concrete | 5.1% | | Wood | 4.4% |
| Row | 12.5% | | Tile or fibre-cement | 0.8% | | Medium hard | 3.2% |
| Villa | 4.2% | | Plant fibre | 0.8% | | Earth | 2.7% |
| Flat in a building | 3.6% | | Plastic sheet | 0.5% | | Stabilised earth | 0.4% |
| Shack | 3.3% | | | | | Sheet metal | 0.2% |
| Traditional hut | 0.7% | | | | | | |

- **How the tables are used:** the `detached_house` row takes the national material shares (no table gives materials by type), `terrace_row` the shares round Abidjan, and `rural_farm` shares derived from the two. The surveys count households or people, not buildings, so `stock_share` is empty.
- **Greater Abidjan in 2015:** shared yards 42.7% of dwellings, rows 27.6%, shacks 6.3% (civ-3).
- **The 2008 and 2015 wall classes differ** (2015 adds "semi-dur" and stabilised earth), so the fall in cement walls is partly a change of classes.
- **A later survey:** of 12,965 households answering in 2021–22, 11,628 had a roof of permanent materials; these are unweighted counts (civ-4, civ-5).

## `civ-country`: the classes

- **`detached_house`**
  - Villas, houses standing alone, traditional huts and shacks: 42.5% of households (civ-1). One storey.
  - Sheet metal on four roofs in five; thatch on the huts. The house standing alone grew from 11.7% to 16.7% of households between 2008 and 2015.
  - Medium confidence for the materials, which are statistics for all dwellings. Roof forms and plastered against bare walls are judgement.
- **`terrace_row`**
  - The largest class. A shared yard is a group of dwellings round a common open space (civ-2); the rows are mostly built by private owners (23.3% of households) and seldom by housing companies (0.9%) (civ-1).
  - Estates of low houses and flats were built in Yopougon by the housing companies SICOGI and SOGEFIHA; the district was planned from the late 1960s (civ-17).
  - About four buildings in five are said to have been put up without a permit (civ-20).
- **`apartment`**
  - 5.0% of households nationally, 3.6% of people round Abidjan (civ-1, civ-2).
  - Concrete roofs are rarer than flats in both surveys, so most blocks of flats must carry a sheet roof over the top floor. The row's roof shares rest on that inference; the rest is judgement.
- **`shop_commercial`**
  - No source describes ordinary shops. The row is empty. Adjamé and Treichville are Abidjan's trading quarters (civ-13).
- **`office`**
  - The Plateau: functionalist office towers from two booms, the late 1960s to 1977 and 1982 to 1985 (civ-14, civ-15).
  - Twelve towers of 90 m or more, with 13 to 30 storeys; the ten with a date are of 1969 to 1984. The city had 190 high-rises in 2011 (civ-14). Five government towers by Renard and Semichon were finished in 1977 and 1984 (civ-16).
  - No source gives facade materials. Those cells are empty.
- **`industrial`**
  - Zones at Vridi (factories and warehouses since 1950), Koumassi, the port and Yopougon (first zone opened in 1972) (civ-13, civ-17). Nothing on the buildings themselves.
- **`rural_farm`**
  - No rural table was found. The shares are derived: thatch and earth walls are almost absent round Abidjan and 47.5% of people are rural, so about a third of rural roofs are thatch and about two thirds of rural walls earth. Low confidence.
  - Rural buildings are described as often of wood with thatch (civ-20). Farm outbuildings are in no source.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/CIV-sources.csv`](tables/CIV-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| civ-1 | S | Djezou and others for AFD, 2020: tables from the 2008 and 2015 household surveys | Dwelling types, roofs, walls, national |
| civ-2 | S | Stanford AUDRI Abidjan survey, wave 1 report | Types and materials round Abidjan, 2019 |
| civ-3 | L | Reall, market indicators (from the CAHF yearbook 2020) | Greater Abidjan 2015 |
| civ-4 to civ-8 | D | World Bank and IHSN catalogues: EHCVM 2021–22, ENV 2015, DHS 2021 | Classes of the surveys; one unweighted count |
| civ-9, civ-10 | S | UN-Habitat country brief, English and French | Census 2021: urban share, Abidjan |
| civ-11, civ-12 | D | GEM exposure model, Ivory Coast and Africa | Building counts by use |
| civ-13 to civ-15 | L | Wikipedia (en): Abidjan, tallest buildings, Plateau | Communes, towers |
| civ-16 | L | African State Architecture | Government towers |
| civ-17 to civ-19 | L | Wikipedia: Yopougon, Grand-Bassam, Senufo people | Estates, colonial town, northern houses |
| civ-20 | L | Oxford Business Group, 2022 | Permits, rural building |
| civ-21 to civ-23 | Ph | Commons categories Abidjan, Buildings in Abidjan, Abobo | Where photographs were looked for |
| civ-24 to civ-28 | Ph | Five Commons files (Kod B; Alastor pouleto; Sencia; Palmstephanieh; Alex Sirac) | Reference only |

- **Photographs:** five file pages were opened for their author and licence. The images themselves could not be viewed, so nothing in the tables is read from them. None is copied. All texts are summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints.** No photograph could be viewed and no source gives them. Those cells are empty in every row.
- **Roof forms are judgement,** since the surveys give the roof material only. **Building age:** no source gives construction periods, so the `eras` cells are empty.
- **No materials by type of dwelling, by region or by urban and rural.** The 2021 census tables on housing were not found.
- **The national statistics are from 2015.** The Abidjan survey of 2019 leaves out the city centre and reports people, not households.
- **Shops, offices, industry and farm outbuildings:** no statistics and almost no description. Facade materials of the Plateau towers were not found.
- **The colonial town of Grand-Bassam** (civ-18) and the northern earth mosques are not ordinary stock and are not in the tables.
- **Fetches that failed** (not cited): the DHS Program reports for 2021 (403); the UNESCO page for Grand-Bassam (403); the MICS 2016 report (over the fetch size limit); IRD papers on Abidjan's shared yards (the server asks for a VPN); a UNU Press book chapter on Abidjan (503); a World Bank report (403); an EPFL thesis on the cour commune (timeout); the 1998 census housing report (text could not be decoded); a Sika Finance article on the 2021 census (paywall).
