# Uzbekistan (UZB): ordinary building styles

Uzbekistan is surveyed here as one region, the whole country. Four in five dwellings are individual houses, nearly all built round a yard behind a wall and gate (hovli), and about 88% of households live in one. Seven in ten residential buildings are of earth: rammed clay (pakhsa), mud brick or unfired brick, mostly plastered, so that the street sees render more than clay. Fired brick is a fifth of the living fund and grows in the towns. Roofs are grey fibre-cement sheet on seven in ten sampled households. The flats are in 46,476 blocks, three quarters of them under five storeys, and hold about 12% of the people; in Tashkent half. Dwelling type, structure and the storeys of blocks rest on statistics; the look of walls, roof forms and colours are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/UZB-regions.csv`](tables/UZB-regions.csv), [`tables/UZB-classes.csv`](tables/UZB-classes.csv), [`tables/UZB-sources.csv`](tables/UZB-sources.csv). Source ids such as `uzb-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `uzb-country`: Uzbekistan | whole country | Plastered earthen courtyard houses under grey fibre-cement sheet; flats in blocks mostly of four storeys. | none | medium |

The country is not split. The parts that differ most, and would be the first regions of a later split:

- **Tashkent:** 51% of residents in flats and 45% in courtyard houses (uzb-6); earthen buildings 13-27% in the large cities against about 70% nationally (uzb-10). Rebuilt with apartment blocks after the earthquake of 1966, which destroyed 78,000-95,000 mostly adobe homes (uzb-14, uzb-15). Climate class Csa (uzb-14).
- **The south and the oases (Kashkadarya, Samarkand, Surkhandarya, Bukhara):** earthen buildings over 80% in Kashkadarya and about 82% in Samarkand and Andijan (uzb-10); the most rural provinces (uzb-6).
- **The Fergana valley:** dense and urbanised (Namangan 66% urban; uzb-6); the most new houses a year in Namangan (uzb-5).
- **Khorezm and Karakalpakstan:** the most rural province is Khorezm, 62% (uzb-6); flat-roofed clay houses are the compiler's knowledge.

## National statistics

| Measure | Value | Source |
|---|---|---|
| Dwellings, 1 January 2023 | 7,301,200, of which individual houses 79.9% | uzb-1 |
| Residential buildings (cadastre, 1 February 2021) | 7,135,881; individual houses 80.1% of the stock; 44,827 multi-storey buildings with 1,375,623 flats | uzb-10 |
| Multi-apartment buildings, 1 January 2025 | 46,476; five storeys or more 27.1% | uzb-2 |
| Households, January-September 2025 | private house 88.1%, flat 11.7% (urban 77.6% and 22.1%) | uzb-3, uzb-4 |
| People, 2026 census (preliminary, as reported) | private houses 86%, flats 12% | uzb-6 |
| Individual houses completed a year, 2010-2025 | 60,000-76,000 | uzb-5 |
| Flats built 2017-2023 | 351,786 | uzb-12 |

Living fund by wall material (uzb-11, citing official tables):

| Wall | All | Urban | Rural |
|---|---:|---:|---:|
| Loam (pakhsa, clay) | 42.3% | 21.5% | 55.6% |
| Unfired brick | 26.9% | 23.4% | 29.1% |
| Burnt brick | 17.6% | 27.1% | 11.5% |
| Reinforced concrete | 13.2% | 28.0% | 3.8% |

Roof and wall material of 4,180 sampled households, 2021-22 (uzb-7, uzb-8; case counts, not weighted):

| Roof | Share | Wall (label as given) | Share |
|---|---:|---|---:|
| Slate, cement sheet | 69.6% | Plaster | 35.2% |
| Metal, metal tile | 13.0% | Stone with lime or cement | 12.9% |
| Ruberoid | 6.7% | Pakhsa | 10.4% |
| Concrete | 3.7% | Burnt brick | 8.6% |
| Ceramic tile | 3.0% | Cement; cement blocks | 6.9%; 5.0% |
| Clay with straw | 2.3% | Unburnt brick; dirt | 5.5%; 4.4% |
| Other | 1.7% | Travertine; marble tile | 4.8%; 1.5% |

- **Reading the walls:** the survey records the visible finish; plaster covers both earthen and brick walls. The structural table above is the better guide to what is underneath.
- **Why `stock_share` is empty:** the counts are of dwellings and households; by building count flats are under 1% of residential buildings (uzb-10), which says little about the look of the towns.

## `uzb-country`: the classes

- **`detached_house`**: the courtyard house of one storey; in an old Tashkent district two-storey houses rose from 2% before 1966 to about 23% in 2001, and fired brick took over from unfired (uzb-11). Standard-design rural houses: 847 in 2009, 6,800 in 2010, 7,400 contracted in 2011 (uzb-13).
- **`terrace_row`**: courtyard houses wall to wall in the old quarters; many demolished for redevelopment (uzb-12). The statistics do not separate them from detached houses.
- **`apartment`**: blocks of mostly four storeys; 27.1% of five or more (uzb-2), about 31 flats each on average (uzb-10); in 2024, 18% of 42,072 assessed buildings were in good condition and 13% needed renovation (uzb-12).
- **`shop_commercial`, `office`, `industrial`**: only modelled counts, 0.6 million commercial and 0.2 million industrial buildings (uzb-9), and the business centre of Tashkent City (uzb-12).
- **`rural_farm`**: rural walls as above; farm buildings other than houses are described by no source opened.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/UZB-sources.csv`](tables/UZB-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| uzb-1 to uzb-5 | S | National Statistics Committee: four releases and one SIAT table | Dwellings, blocks, households, new houses |
| uzb-6 | L | Kun.uz on the 2026 census | People by dwelling kind, Tashkent |
| uzb-7, uzb-8 | S | MICS 2021-22, roof and wall variables | Materials (counts) |
| uzb-9 | D | Global Earthquake Model, Uzbekistan exposure model | Building counts |
| uzb-10 | L | Ismailov and others 2024 | Cadastral building stock |
| uzb-11 | L | Akhmedov and Abirov 2021 | Wall material of the living fund, storeys |
| uzb-12 | L | UN Special Rapporteur on housing, 2025 | Building, demolition, condition |
| uzb-13 | L | Asian Development Bank 2011 | Rural housing scheme |
| uzb-14, uzb-15 | L | Wikipedia: Tashkent; 1966 Tashkent earthquake | Climate, rebuilding |
| uzb-16 to uzb-18 | Ph | Commons category and two files (Shuhrataxmedov, CC BY-SA 3.0; Ziegler175, CC BY-SA 4.0) | Captions only |

- **Photographs:** the file pages were read for caption, author and licence; no image was seen and none is copied anywhere.
- **Texts** are summarised in the compiler's words.

## Gaps

- **The look of walls:** the split between plastered earth, bare yellow brick and white render is the compiler's estimate from two tables that measure different things.
- **Roof forms and all colours** are judgement; no photograph could be viewed.
- **Building periods:** none found by class.
- **The regional tables** of the cadastre (uzb-10) were images and could not be read; only the regional earthen shares in its text are used.
- **Shops, offices, industry and farm buildings:** almost no evidence.
- **Fetches that failed** (not cited): the UN Special Rapporteur report as PDF (403; the Word copy was read); a Chatham House article on Uzbek housing (403); a heritage journal article on Tashkent's mahallas (bot wall); a UNDP rural housing page (403); a Daryo report on housing completed in 2025 (403).
