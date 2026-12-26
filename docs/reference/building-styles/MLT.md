# Malta (MLT): ordinary building styles

Malta builds with flat roofs and two walling materials: the honey-coloured globigerina limestone of the old stock, and the hollow concrete block that has replaced it and is usually rendered. The 2021 census counted 297,304 dwellings, a third more than in 2011, and a quarter of them were secondary, seasonal or vacant. Flats and penthouses became, for the first time, the commonest main residence, at almost half. The EU household survey of 2021 puts apartments and maisonettes at 59.5% of inhabited dwellings and semi-detached or terraced houses at 35.8%, which leaves about 5% for detached houses and the rest. The street front of the old town house carries a closed timber balcony, the gallarija. Colours, windows and the split between bare stone and render rest on judgement; no photograph could be viewed, and the national statistics office refused every request.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `mlt-country`.

Data: [`tables/MLT-regions.csv`](tables/MLT-regions.csv), [`tables/MLT-classes.csv`](tables/MLT-classes.csv), [`tables/MLT-sources.csv`](tables/MLT-sources.csv). Source ids such as `mlt-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Malta is surveyed as one region. A later split would start from these differences:

- **Valletta, the Three Cities, Sliema and Rabat:** tall narrow party-wall town houses of limestone round small courtyards, with closed timber balconies on stone brackets (mlt-9, mlt-10).
- **The Sliema to St Julian's coast:** 11 of the 14 buildings of 14 floors or more (mlt-12).
- **St Paul's Bay:** almost 24,000 dwellings, 8% of the country's (mlt-2).
- **Gozo:** lower and with more terraced houses and farmhouses in the compiler's understanding, not checked; no source with figures for Gozo was opened.
- **Harbour localities such as Kalkara:** an old core and much building since 1980 (mlt-3).

## National statistics

- **Dwellings, census 2021 (mlt-2):** 297,304, up 33% on 2011; just over a quarter secondary, seasonal or vacant; flats and penthouses almost half of main residences.
- **Inhabited dwellings, EU-SILC 2021 (mlt-1):** apartments or maisonettes 59.5%; semi-detached or terraced houses 35.8%; the remaining 4.7% are detached houses and other dwellings.
- **Residential buildings (mlt-6):** about 153,000 in permanent use and about 72,000 used temporarily or vacant; one year's permits covered 7,800 dwellings and 1,100 manufacturing, warehouse, retail, hotel and office buildings.
- **Housing survey 2026 (mlt-4):** respondents' homes were flats or penthouses 40%, maisonettes 19%, houses or villas 40%.

One locality, Kalkara, census 2021 (mlt-3). It is a harbour town, not the country:

| Dwellings (all, 1,631) | Count | Share | | Main dwellings by period (1,230) | Count | Share |
|---|---:|---:|---|---|---:|---:|
| Flat or penthouse | 679 | 41.6% | | 1918 or before | 83 | 6.7% |
| Terraced house | 443 | 27.2% | | 1919-1945 | 95 | 7.7% |
| Maisonette | 399 | 24.5% | | 1946-1960 | 107 | 8.7% |
| Semi or fully detached house | 62 | 3.8% | | 1961-1980 | 150 | 12.2% |
| Other | 48 | 2.9% | | 1981-2000 | 345 | 28.0% |
| | | | | 2001-2015 | 265 | 21.5% |
| | | | | 2016 or after | 185 | 15.0% |

- **Features of main dwellings in Kalkara (mlt-3):** air conditioning 83%, a well 39%, PV panels 13%, solar water heater 7%.
- **Why `stock_share` is of dwellings:** no count of buildings by type was opened.

## Classes

- **`detached_house`** (about 4.7% of inhabited dwellings, mlt-1)
  - Villas, bungalows and farmhouses have their own Commons categories (mlt-13) but no figures. Flat roofs; walls of limestone or of rendered concrete block (mlt-7, mlt-8). Everything else is judgement.
- **`terrace_row`** (35.8% with semi-detached pairs, mlt-1)
  - **Old town house:** tall, narrow, round a central stone stair and a courtyard, faced in honey-coloured limestone, with the gallarija on the upper floor (mlt-9, mlt-10).
  - **Later terraced house:** two or three storeys, flat roof; the census ranks terraced houses third among main residences (mlt-2). Window and door rhythm is judgement.
  - **Eras:** only Kalkara's (mlt-3), used in the table as a stand-in.
- **`apartment`** (59.5% with maisonettes, mlt-1)
  - Maisonettes are flats with their own street door, often one above the other: a two-storey building of two dwellings, between this class and the house classes.
  - A typical social housing block of the early 1990s: five floors of eight flats, limestone balconies 1 m deep with side fins, single-glazed aluminium windows (mlt-5).
  - New building since 2011 is mostly flats (mlt-2); colours and storeys are judgement.
- **`shop_commercial`**: shops under flats; no count (mlt-6 gives permits only).
- **`office`**: of 14 buildings of 14 floors or more, 3 are offices; most are from 2012 on (mlt-12).
- **`industrial`**: nothing found beyond permits (mlt-6).
- **`rural_farm`**: 49 farmhouse photographs on Commons (mlt-15), not viewed; no description of field rooms or livestock buildings.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| mlt-1 | S | Business Today, EU-SILC 2021 | Inhabited dwellings by type |
| mlt-2 | S | The Shift News, census 2021 | Dwellings, growth, flats, vacancy, St Paul's Bay |
| mlt-3 | S | Wirt il-Kalkara, census 2021 for Kalkara | Types, periods and features in one locality |
| mlt-4 | L | Housing Authority, Housing Satisfaction Survey 2026 | Respondents' dwelling types |
| mlt-5 | L | Gatt, Caruana and Yousif 2020 | A social housing block |
| mlt-6 | S | Concerted Action EPBD, Malta 2020 | Residential buildings in use; permits |
| mlt-7, mlt-8 | L | Bartolo 2011, Micallef 2014 (abstracts) | Limestone against hollow concrete block |
| mlt-9 to mlt-11 | L | Wikipedia: Gallarija, Architecture of Malta; Christie's, history of town houses | Town house and balcony |
| mlt-12 | L | Wikipedia, tallest buildings in Malta | Towers |
| mlt-13 to mlt-15 | Ph | Wikimedia Commons: two categories, one photograph page | Reference; pages read, images not viewed |

## Gaps

- **The census tables themselves:** the national statistics office refused every page (403), including the dwelling-characteristics report and the EU-SILC 2023 and 2024 releases; the national figures come from news reports of them.
- **Terraced against semi-detached and detached:** EU-SILC pools semi-detached with terraced houses.
- **Bare limestone against render:** no figure for the stock or for new building; Micallef says only that concrete block is now the commoner block (mlt-8).
- **Storeys and building heights:** no national figure; heights in the table are judgement.
- **Non-residential:** no count or description of shops, offices, factories or farm buildings.
- **Photographs:** pages read as text only; colours are judgement.
- **Sources that failed:** NSO (403, several pages); MaltaToday (403); the National Audit Office census report (403); the Long-Term Renovation Strategy 2050 (403); a University of Malta paper on residential construction (larger than the fetch limit); Statista (403); a Business Weekly article via PressReader (403).
- **Köppen class** is the compiler's, not from a source.
