# Cyprus (CYP): ordinary building styles

Cyprus is a country of concrete-frame buildings with brick infill under white or cream render. The 2021 census counted 492,931 dwellings in the government-controlled area, 60.5% of them urban. By type of building, 39.4% of conventional dwellings are in detached houses, 13.5% in two-dwelling houses and 31.9% in multi-storey apartment buildings; 6.6% are in mixed-use buildings, the shop-under-flats type. The apartment stock grew after 1974, when about 200,000 refugees had to be housed: blocks of four to five storeys with an open ground storey for parking or shops. Flat concrete roofs have been usual since the 1930s, and 93.5% of households heat water with solar collectors on the roof. Roof covering, colours and windows rest on literature and judgement; no photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `cyp-country`.

Data: [`tables/CYP-regions.csv`](tables/CYP-regions.csv), [`tables/CYP-classes.csv`](tables/CYP-classes.csv), [`tables/CYP-sources.csv`](tables/CYP-sources.csv). Source ids such as `cyp-4` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Cyprus is surveyed as one region. A later split would start from these differences:

- **Limassol:** 25 of the island's 44 buildings of 50 m or more, most built since 2000 (cyp-12); Germasogeia and Ypsonas grew by a third in dwellings between 2011 and 2021 (cyp-2).
- **Nicosia and its suburbs:** a third of all dwellings (163,350, cyp-1); the old walled city has courtyard houses of the Venetian and Ottoman periods (cyp-9, cyp-14).
- **Troodos villages:** houses of volcanic stone in browns, greys and ochres stacked down the slopes, with pitched roofs (cyp-9).
- **Mesaoria plain:** the adobe house with an arcade on the yard (cyp-10).
- **Resort coast (Ayia Napa, Paralimni, Paphos):** all of Famagusta district counts as rural; Paphos has 15% of the dwellings but 11% of the people, a sign of holiday homes (cyp-1).
- **The north:** no statistics were found; one photograph page of a modern street in Kyrenia was read (cyp-16).

## National statistics

Conventional dwellings by type of building, census 2021 (cyp-4, whose total matches cyp-1):

| Type of building | Dwellings | Share | Urban | Survey class |
|---|---:|---:|---:|---|
| Detached house | 193,427 | 39.4% | 75,512 | `detached_house` |
| Two-dwelling house | 66,404 | 13.5% | 48,220 | `detached_house` (pairs) |
| Multi-storey apartment building | 156,614 | 31.9% | 121,254 | `apartment` |
| Building of various purposes | 42,889 | 8.7% | mostly urban | – |
| Mixed-use building | 32,211 | 6.6% | mostly urban | `shop_commercial`, `apartment` |
| **All conventional dwellings** | **491,545** | **100%** | | |

- **Occupancy:** 354,818 dwellings of usual residence; 138,113 vacant or of temporary use (cyp-1). 353,432 conventional dwellings were occupied, 69.9% by owners (cyp-3).
- **By district (cyp-1):** Nicosia 163,350, Limassol 132,574, Larnaca 82,274, Paphos 74,473, Famagusta 40,260.
- **By people (Eurostat 2018, cyp-5):** 43.6% live in detached houses, 28.5% in semi-detached houses and 26.6% in flats.
- **Building period:** the stock built before 1960 is mostly rural; from 1961 to 1980 urban building first outpaced rural (cyp-4). No table by period was opened.
- **New building:** 7,170 building permits in 2023; dwelling units up 12.2% on 2022, driven by apartment blocks (cyp-13).
- **Why `stock_share` is of dwellings:** no count of buildings by type was found; the shares in the classes table are of conventional dwellings.

## Classes

- **`detached_house`** (52.9% of dwellings with pairs)
  - **Form:** concrete frame and brick infill, mostly two storeys, with covered verandas and balconies; flat roofs from the 1930s and in most later houses; stone cladding on some ground floors (cyp-7, cyp-8).
  - **Old houses:** mud brick or stone round a yard; white limestone villages such as Lefkara and Omodos; volcanic stone in the Troodos; pitched roofs in the mountains (cyp-9, cyp-10).
  - **Colour and windows:** white render, white and blue later (cyp-7); wooden shutters on old houses, rolling shutters later (cyp-7, cyp-9). Shares are judgement.
  - **Roof:** the split of flat against tiled hip or gable roofs is judgement; no source gives it.
- **`terrace_row`**: no census category. Town-core rows round courtyards exist (cyp-9); no count or description. Cells empty.
- **`apartment`** (31.9% of dwellings)
  - **Type:** gravity-designed concrete frames with unreinforced brick infill, four to five storeys, more than 30% of all dwellings, open ground storey for cars and shops, plan about 12 by 18 m, 3 m storeys, concrete slab roof, 6 m between blocks (cyp-6).
  - **Since 2000:** taller residential towers on the Limassol and Nicosia skylines, 11 to 39 floors (cyp-12).
  - **Not known:** colours, window shares, balcony kinds; judgement in the table.
- **`shop_commercial`** (6.6% of dwellings are in mixed-use buildings, cyp-4): shops on the open ground storeys of blocks (cyp-6). No count of retail buildings.
- **`office`**: 8 of the 44 tall buildings are offices, 5 mixed use (cyp-12). Ordinary offices not described.
- **`industrial`**: nothing found.
- **`rural_farm`**: village houses with storerooms on a shared yard (cyp-9); 39.5% of dwellings are rural (cyp-1). No farm building described.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| cyp-1 | S | CYSTAT, census 2021 final results | Dwellings, occupancy, districts, urban share |
| cyp-2 | S | CYSTAT, census 2021 preliminary results | Districts, growth, fastest-growing places |
| cyp-3 | S | Housing Europe 2025, Cyprus | Tenure; refugee housing after 1974 |
| cyp-4 | S | DOM digest of census 2021 | Dwellings by type of building, urban and rural |
| cyp-5 | S | Cyprus Profile, Eurostat 2018 | People by dwelling type |
| cyp-6 | L | World Housing Encyclopedia report 13 | The concrete-frame block: storeys, plan, open ground storey |
| cyp-7 | L | Çakmak Aydınlı and Gurdalli 2025 | Modern houses 1930-1974: roofs, frames, render, verandas, shutters |
| cyp-8 | L | Florides et al. 2001 (abstract) | The uninsulated flat-roofed house |
| cyp-9 | L | DOM, traditional architecture | Old materials and roofs by area |
| cyp-10 | L | Dinçyürek et al. 2003 (abstract) | Adobe arcaded houses of the Mesaoria |
| cyp-11 | L | Planet Ark 2024 | Solar water heaters |
| cyp-12 | L | Wikipedia, tallest buildings in Cyprus | Towers: number, place, floors, use |
| cyp-13 | S | Cyprus Business Now, permits 2023 | New building |
| cyp-14 to cyp-16 | Ph | Wikimedia Commons: one category, two photograph pages | Reference; pages read, images not viewed |

## Gaps

- **Houses:** no statistic on roof form, roof covering, wall material, storeys or period was found; the census tables by period and by number of storeys were not reached.
- **Buildings against dwellings:** every share is of dwellings; one detached house counts as one, a block of 20 flats as 20.
- **The north:** no statistics; the pack treats the island as one.
- **Non-residential:** no count or description of shops, offices, factories or farm buildings.
- **Colours and windows:** judgement; photographs could be read only as pages.
- **Sources that failed:** an e3s paper on the typical concrete house (403); the Chrysostomou et al. exposure paper (bot wall); a property-forum page on roofs (no DNS answer); a Stockwatch article on Eurostat figures (403); the Athens Journal of Architecture paper on rural houses (403); the press-release mirror of the final results (redirect, not followed).
- **Köppen classes** are the compiler's, not from a source.
