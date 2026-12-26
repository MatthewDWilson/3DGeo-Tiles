# Iraq (IRQ): ordinary building styles

Iraq is a country of houses. The 2024 census, the first in decades, counted 8.04 million housing units in its preliminary results: 92.1% houses, 6.6% apartments, 0.4% mud-brick houses (irq-7, irq-8). The house is a flat-roofed box of one or two floors, walled in cement block or brick (about 40% and 37% of households in the 2018 MICS sample) or in poured cement (14%), with stone only in a few per cent (irq-1). Its roof is a reinforced concrete slab (59%) or the older brick jack arch on steel joists (33%), flat either way (irq-2). Baghdad's older houses are of pale yellow brick (irq-10, irq-12); since 2003 large plots have been cut into small houses, mostly without permits (irq-10, irq-11). Flats arrived late and in big projects such as Bismayah (irq-13). The household surveys are read as unweighted case counts; colours are the compiler's estimates.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `irq-country`.

Data: [`tables/IRQ-regions.csv`](tables/IRQ-regions.csv), [`tables/IRQ-classes.csv`](tables/IRQ-classes.csv), [`tables/IRQ-sources.csv`](tables/IRQ-sources.csv). Source ids such as `irq-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Baghdad and the central plain:** yellow-brick houses of the 20th century, divided plots and illegal building since 2003 (irq-10, irq-11, irq-12); most towers under construction (irq-17).
- **Kurdistan Region (Erbil, Sulaymaniyah, Duhok):** a cooler climate (irq-18), and 15 of the 22 finished towers (irq-17). Stone walls are commoner in the 2012 survey (10.8%), whose sample covered the region well, than in MICS 2018 (3.7%) (irq-1, irq-3); a split by region was not opened.
- **Mosul and the north-west:** old courtyard houses of local gypsum alabaster ('Mosul marble'), being rebuilt after the war (irq-16).
- **Basra and the south:** timber oriels (*shanasheel*) on about 400 old buildings in Basra (irq-14); reed buildings in the marshes (irq-15).

## Statistics

Housing units, census 2024, preliminary (irq-7, irq-8): 8,037,221; houses 92.1%, apartments 6.6%, mud-brick houses 0.4%. The final count is 8.34 million privately occupied units, 72% owned and 19% rented (irq-9).

Walls and roofs in household surveys (unweighted case counts, not population figures):

| Material | IHSES 2007 (irq-6) | IHSES 2012 (irq-3) | MICS 2018 (irq-1) |
|---|---:|---:|---:|
| Cement block | 31.3% | 47.5% | 40.3% |
| Brick | 50.7% | 29.6% | 36.9% |
| Cement, precast concrete | 1.0% | 1.6% | 13.7% |
| Stone | 7.5% | 10.8% | 4.0% |
| Clay, mud brick, dirt | 8.6% | 9.3% | 1.8% |

- **Roofs:** MICS 2018: reinforced concrete 58.8%, brick jack arches on steel joists 32.6%, corrugated sheet or asbestos 1.9%, reed or mat 1.8%, metal 1.4% (irq-2). IHSES 2012: concrete 50.7%, jack arches 27.5%, timber 18.4% (irq-5).
- **Type of unit, 2012:** house 87.1%, clay house 10.8%, flat 1.4% (irq-4). Clay houses have nearly gone by 2024 (irq-8).
- **No statistics** on storeys, ages, colours or non-residential buildings were found.

## Building classes

- **`detached_house`**
  - **Courtyard houses (to 1958):** two floors round an inner court, plain brick fronts with few openings, pale yellow brick and brown timber oriels with coloured glass (irq-10, irq-14).
  - **Villas (1958-2003):** one or two floors set in the middle of the plot with a garden and a low fence, large windows (irq-10); sand-coloured brick bungalows with arched walkways in Baghdad's Harthiya (irq-12).
  - **After 2003:** high walls instead of fences (irq-12); block overtakes brick (irq-3, irq-6); extra floors beyond the rules (irq-12).
  - **Mosul:** courtyard houses with alabaster basements and walls (irq-16).
- **`terrace_row`**
  - Not counted. Divided plots make attached houses of 50 to 100 m2: a 300 m2 house split into six, an 800 m2 plot into four (irq-10, irq-12).
- **`apartment`**
  - 6.6% of units (irq-7). Bismayah: about 100,000 flats in U-shaped ten-floor buildings from 2013 (irq-13); Iraq Gate: 5,160 flats in 49 buildings (irq-12). Older walk-ups are not described.
- **`shop_commercial`**
  - Malls and multistorey clinics on main streets (irq-12). No description of shop rows.
- **`office`**
  - 22 buildings of 99 m or more, 21 to 51 floors, all since 1982 and most recent (irq-17).
- **`industrial`**
  - No evidence beyond the names of industries (irq-19).
- **`rural_farm`**
  - Clay houses, reed mudhifs and new poultry and dairy farms are named (irq-4, irq-15, irq-20); no farm building is described.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/IRQ-sources.csv`](tables/IRQ-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| irq-1 | S | World Bank Microdata Library, Multiple Indicator Cluster Survey (MICS) 2018: main material of exterior walls (HC6) (2018) | Unweighted households: cement blocks 40.3%, bricks 36.9%, cement 13.7%, stone with lime or cement 3.7%, dirt and adobe under 2% |
| irq-2 | S | World Bank Microdata Library, Multiple Indicator Cluster Survey (MICS) 2018: main material of roof (HC5) (2018) | Unweighted households: reinforced concrete 58.8%, brick jack arches on steel joists 32.6%, corrugated sheets or asbestos 1.9%, reed or mat 1.8%, metal 1.4% |
| irq-3 | S | World Bank Microdata Library, Household Socio-Economic Survey 2012: principal material of the walls (q0405) (2012) | Unweighted cases: cement blocks 47.5%, brick 29.6%, stone 10.8%, clay 9.3%, precast concrete 1.6%, thermostone 0.7% |
| irq-4 | S | World Bank Microdata Library, Household Socio-Economic Survey 2012: type of household unit (q0404) (2012) | Unweighted cases: house 87.1%, flat 1.4%, clay house 10.8%, reed house 0.1% |
| irq-5 | S | World Bank Microdata Library, Household Socio-Economic Survey 2012: principal material of ceiling (q0406) (2012) | Unweighted cases: reinforced concrete 50.7%, iron bars (jack arch) 27.5%, wood 18.4% |
| irq-6 | S | World Bank Microdata Library, Household Socio-Economic Survey 2006-2007: principal material of the walls (q0304) (2007) | Unweighted cases: brick 50.7%, cement blocks 31.3%, clay 8.6%, stone 7.5% |
| irq-7 | S | Iraq Business News, from the Prime Minister's media office, Iraqi Census: Key Findings (2024) | Census 2024, preliminary: 8,037,221 housing units |
| irq-8 | S | 964media, Iraq Announces Census Results: Population Reaches 45.4 Million (2024) | Census 2024, preliminary: mud-brick houses 0.4% of housing units |
| irq-9 | S | Kurdistan24, Iraq's Population Tops 46 Million in Latest Census (2025) | Census 2024, final: 8.34 million privately occupied housing units |
| irq-10 | L | Fanack (K. Metwalli; D. M. Abdulrazzaq), Baghdad's architectural changes: a lost identity (2023) | Baghdad houses in three periods: two-storey courtyard houses of pale yellow brick with timber oriels (to 1958) |
| irq-11 | L | Fanack (K. Metwalli; D. M. Abdulrazzaq), Baghdad's housing crisis: challenges of agricultural land loss and urban sprawl (2024) | Most houses built in Baghdad since 2003 are illegal |
| irq-12 | L | S. Foltyn, Al Jazeera, Iraq: The changing face of Baghdad's historic neighbourhoods (2020) | Sand-coloured brick bungalows of the 1970s |
| irq-13 | L | Wikipedia, Bismayah New City (2026) | About 100,000 flats in U-shaped buildings of ten floors with lifts, from 2013 |
| irq-14 | L | Wikipedia, Shanasheel (2026) | Projecting timber latticed oriels of Baghdad and Basra |
| irq-15 | L | Wikipedia, Mudhif (2026) | Reed buildings of the southern marshes, rebuilt about every ten years |
| irq-16 | L | H. Ditmars, The Art Newspaper, Living history: meet the Mosul residents rebuilding their city (2022) | Old Mosul courtyard houses of 'Mosul marble', a local gypsum alabaster |
| irq-17 | L | Wikipedia, List of tallest buildings in Iraq (2026) | 22 finished buildings of 99 m or more (Erbil 12, Baghdad 7, Sulaymaniyah 3), 21 to 51 floors |
| irq-18 | L | Wikipedia, Erbil (2026) | Climate Csa bordering BSh |
| irq-19 | L | Wikipedia, Baghdad (2026) | Climate BWh |
| irq-20 | L | Wikipedia, Agriculture in Iraq (2026) | Grain, rice and dates |
| irq-21 | Ph | Wikimedia Commons, various authors, Category:Houses in Iraq (2026) | Where house photographs are (24 files |

- **Photographs:** none could be viewed; the fetch tool returns text only. One Commons category is cited as a place to look.
- **Texts:** all are summarised in the compiler's words. The census figures come from press reports of the government's announcement.

## Gaps

- **Weights:** the survey shares are unweighted counts of sampled households; the published MICS and IHSES report tables were not opened.
- **Buildings, not units:** no count of buildings, storeys or ages was found; the census tables themselves were not published in a form that could be opened.
- **Wall finish:** block and brick are counted, not whether they are rendered, clad or bare. Stone and panel fronts on brick houses are not counted.
- **Hex colours** are read from 'pale yellow' and 'sand-coloured' brick (irq-10, irq-12), not from photographs.
- **Fetches that failed** (not cited): the statistics office's annual abstract (404 after a redirect); the Iraqi News Agency's census report (403); a Journal of Engineering paper on Baghdad houses through DOAJ (403); a journal paper on Zayouna housing (over the size limit).
