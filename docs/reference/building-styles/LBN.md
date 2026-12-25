# Lebanon (LBN): ordinary building styles

Lebanon is a country of flats. In the 2018-2019 labour force and living conditions survey, 86% of dwellings were apartments, 11% independent houses and 1% villas, and a third of dwellings were at least 50 years old (lbn-1). The apartment building became the common way of living in the 1950s: reinforced concrete frames with ribbon windows and balconies across the whole front (lbn-4, lbn-5), after Mandate buildings of four floors in ochre stone (lbn-6). Houses are fewer but distinct: the 19th-century central hall house with three arched windows in a stone front under a red-tiled hipped roof (lbn-2, lbn-3, lbn-7), and new mountain houses that some municipalities oblige to use limestone and red tiles (lbn-8). No national statistic records walls, roofs, floors or buildings; every share of materials and colours below is the compiler's estimate.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `lbn-country`.

Data: [`tables/LBN-regions.csv`](tables/LBN-regions.csv), [`tables/LBN-classes.csv`](tables/LBN-classes.csv), [`tables/LBN-sources.csv`](tables/LBN-sources.csv). Source ids such as `lbn-3` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The country is surveyed as one region. A later split would start from these differences:

- **Beirut and its suburbs:** 31 municipalities in one built-up area (lbn-10). Unplanned wartime growth along the coast and the heights (lbn-13), unregulated vertical growth in and round the old camps (lbn-10), the dense southern suburbs (lbn-12), and 53 of the country's 56 buildings of 80 m or more (lbn-11).
- **Mount Lebanon, the Chouf and the mountain villages:** stone houses with red tiles; in the Chouf over 70% of buildings since 2000 meet a limestone and red-tile rule (lbn-8).
- **The Bekaa:** the farming plain, with 42% of cultivated land (lbn-14).
- **Akkar, Tripoli and the south:** olives and plains farming (lbn-14); no source opened describes their buildings.

## Statistics

Dwellings by type, 2018-2019 (lbn-1), 40,000 households, camps excluded:

| Type | Share of dwellings | Survey class |
|---|---:|---|
| Apartment | 86% | `apartment` |
| Independent house | 11% | `detached_house` |
| Villa | 1% | `detached_house` |
| Other | 2% | – |

- **Age:** about a third of dwellings were at least 50 years old (built before about 1969); very few were recent (lbn-1).
- **Tenure:** 69% of dwellings were owned by their residents (lbn-1).
- **No building count:** the last census of buildings (2004) was not found. Beirut's building attributes are modelled because no complete record exists (lbn-16); a field survey of 2010-2014 recorded year, floors and flats for Beirut buildings (lbn-9) but its results were not published in the paper opened.
- **No statistics** on walls, roofs, storeys or non-residential buildings.

## Building classes

- **`detached_house`**
  - **Central hall house:** the 19th-century Levantine house (lbn-7): a large central hall with rooms round it and three arched openings on the front, dressed stone or ochre-coated walls and a pyramidal red-tiled roof without dormers or chimneys (lbn-2, lbn-3). The tiles were red Marseille tiles, carried on steel (lbn-2). Found from Byblos and Batroun to the mountain villages (lbn-3).
  - **New houses:** concrete houses of one to three floors are the common type, but no source describes them. In the Chouf, new houses must use limestone and red-tiled roofs (lbn-8).
- **`terrace_row`**
  - Old Beirut quarters are lines of attached houses and small buildings, first of sandstone, later of sandstone on concrete columns, then concrete (lbn-2). Not counted.
- **`apartment`**
  - **Mandate buildings (1920s-1940s):** four floors in ochre limestone with colonnades and ironwork (lbn-6); thin marble balconies with patterned rails, lengthened over time (lbn-2).
  - **Modern apartment building (1950s on):** concrete frame, ribbon windows, balconies across the front, shared halls, stairs and lifts (lbn-4); textured concrete, colour and sun screens on the better ones (lbn-5). Building permits from 1951 and the first master plan in 1952 (lbn-2).
  - **After 1990:** dense and tall in Beirut; unregulated floors added round the camps (lbn-10). In a Beirut model, buildings before 1950 under four floors are masonry, and the rest are concrete frames designed without seismic rules until 2005 (lbn-9).
  - Concrete roofs cover 80% of the capital's area (lbn-13).
- **`shop_commercial`**
  - Shops on the ground floors of mixed streets (lbn-10); no description of their fronts.
- **`office`**
  - 56 buildings of 80 m or more, 18 to 52 floors, 48 of them finished between 2000 and 2019 (lbn-11). Modernist offices of the 1960s are named (lbn-15).
- **`industrial`**
  - No evidence.
- **`rural_farm`**
  - Bekaa grain, vines and sugar beet; olives in the north; greenhouses on the coast; terraces in the mountains (lbn-14). No farm building is described.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LBN-sources.csv`](tables/LBN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| lbn-1 | S | Central Administration of Statistics and International Labour Organization, Labour Force and Household Living Conditions Survey (LFHLCS) 2018-2019 Lebanon (2019) | Dwellings by type: apartment 86%, independent house 11%, villa 1%, other 2% |
| lbn-2 | L | American University of Beirut, Debs Center news, The Beiruti Building (2021) | Beirut's houses and buildings from the 19th century: sandstone walls, then concrete |
| lbn-3 | L | S. Droit and A. Fawaz, Hotelibanais, The Triple Arches: Lebanon's Architectural Legacy (traditional Lebanese house) (2019) | The 19th-century house: dressed stone, ochre coats, pyramidal red-tiled roof, triple-arched windows |
| lbn-4 | L | S. Maneval, Arab Urbanism, Furnishing Modernity (photo essay on Beirut apartment buildings) (2020) | The apartment building as the common house type of the 1950s-1970s: reinforced concrete, ribbon windows, balconies across the whole facade, shared halls and lifts |
| lbn-5 | L | Arab Architecture database, Ali Chatila Building (n.d.) | A 1961 Beirut apartment building as typical of the dozens one engineer-architect designed in 1950-1976: stacked terraces, bush-hammered concrete, coloured parapets, concrete sun screens |
| lbn-6 | L | Wikipedia, Beit Beirut (2026) | A 1924 apartment building of two four-storey blocks in ochre Deir el Qamar stone, raised in 1932 |
| lbn-7 | L | Wikipedia, Liwan (2026) | The three-arched or central hall house as the 19th-century Levantine model, along the coasts of Lebanon, Syria, Palestine and Turkey |
| lbn-8 | L | The Daily Star, carried by Zawya, Chouf embraces architectural heritage (2009) | Chouf municipalities require limestone and red tile roofs on new houses |
| lbn-9 | L | R. Iskandar and others, 17th World Conference on Earthquake Engineering, Agent-based simulation of pedestrians' earthquake evacuation; application to Beirut, Lebanon (2020) | Beirut building survey (LIBRIS 2010-2014) with year, floors and flats |
| lbn-10 | L | UN-Habitat, Beirut City Profile: executive brief (2021) | Beirut as 31 municipalities |
| lbn-11 | L | Wikipedia, List of tallest buildings in Lebanon (2026) | 56 buildings of 80 m or more, 18 to 52 floors, 53 in Beirut, 48 of them finished 2000-2019 |
| lbn-12 | L | Wikipedia, Dahieh (2026) | The southern suburbs: 15.6 km2, one of the most densely populated communities in the country |
| lbn-13 | L | Wikipedia, Beirut (2026) | Climate Csa |
| lbn-14 | L | Wikipedia, Agriculture in Lebanon (2026) | Bekaa 42% of cultivated land |
| lbn-15 | L | Wikipedia, Architecture of Lebanon (2026) | Ottoman and Mandate influence on houses |
| lbn-16 | L | A. Krayem, A. Yeretzian, G. Faour, A. Ahmad, S. Najem, AUB Issam Fares Institute policy brief, Urban Insights through Machine Learning in Data-Scarce Environments (2020) | Floors and construction period of Beirut's buildings estimated by models because no complete record exists |
| lbn-17 | Ph | Wikimedia Commons, various authors, Category:Houses in Lebanon (2026) | Where house photographs are (25 files, 60 more for Beirut) |

- **Photographs:** none could be viewed; the fetch tool returns text only. One Commons category is cited as a place to look.
- **Texts:** all are summarised in the compiler's words. lbn-1 and lbn-9 were read from their PDFs with a local text extractor.

## Gaps

- **Only one statistic:** dwelling type and age (lbn-1). Nothing counts buildings, walls, roofs or floors. Every share of materials, roof forms and colours is judgement.
- **Stone facing:** stone on fronts of new houses and blocks is described only for the Chouf (lbn-8); how common it is elsewhere is not known.
- **New concrete houses** outside the heritage literature are not described at all, though houses are 12% of dwellings.
- **Hex colours** are read from written descriptions (ochre stone, red Marseille tiles), not from photographs.
- **Fetches that failed** (not cited): the full LFHLCS report (over the size limit); the Ministry of Environment's 2001 state of the environment chapter on construction (server error); the arXiv paper on Beirut building characterisation (its text could not be extracted); a paper on Beirut's construction periods in PLoS ONE through DOAJ (403); a CORE paper on Lebanese building rules (403); the WCEE 2017 paper on a Lebanese village's buildings (TLS error); a real-estate law article (behind a sign-up wall).
