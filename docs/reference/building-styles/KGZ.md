# Kyrgyzstan (KGZ): ordinary building styles

Kyrgyzstan is surveyed here as one region, the whole country. It is a country of single-storey houses: in the 2009 census three quarters of households lived in an individual house, and 94% of rural ones. The walls are earthen (clay and straw block, mud brick, rammed earth) or brick, usually plastered and whitewashed, and the roof is grey fibre-cement sheet on seven in ten sampled households, metal on two in ten. Flats are a fifth of households, nearly all in the towns: two-storey brick houses of flats from before 1957, masonry blocks of three and four storeys, and precast panel blocks of five to nine storeys built from 1965, which are 35–40% of multi-storey housing in Bishkek. Dwelling type and roof material rest on statistics; wall shares rest on literature; colours are the compiler's estimates.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/KGZ-regions.csv`](tables/KGZ-regions.csv), [`tables/KGZ-classes.csv`](tables/KGZ-classes.csv), [`tables/KGZ-sources.csv`](tables/KGZ-sources.csv). Source ids such as `kgz-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is distinct | Built sites | Confidence |
|---|---|---|---|---|
| `kgz-country`: Kyrgyzstan | whole country | Single-storey earthen and brick houses under grey fibre-cement sheet; panel and brick blocks of four and five storeys in the towns. | none | low |

The country is not split. The parts that differ most, and would be the first regions of a later split:

- **Bishkek and the Chuy valley:** nearly a third of the population (kgz-5). Soviet blocks round courtyards, private houses outside the centre, new towers in the south (kgz-23). About 48 new residential areas round the capital hold 223,258 people, 27.9% of the city, in houses built without approved designs (kgz-21). Climate class Dsa (kgz-23).
- **The Fergana valley south (Osh, Jalal-Abad, Batken):** hot summers, class Dsa at Osh (kgz-24, kgz-27). The six Commons views filed as adobe houses are all from southern villages (kgz-30). No text on its houses was read.
- **Issyk-Kul and the mountain districts (Naryn):** cooler, class Dfb at Karakol, where wooden houses with carved porches were built after the earthquake of 1887 (kgz-25). In two high villages old houses have metal roofs with open gable ends (kgz-17).

## National statistics

Households by kind of premise, census of 24 March 2009 (kgz-1):

| Kind of premise | All | Urban | Rural |
|---|---:|---:|---:|
| Individual house | 75.5% | 48.5% | 94.5% |
| Part of an individual house | 1.0% | 2.0% | 0.4% |
| Separate flat | 20.7% | 44.0% | 4.3% |
| Communal flat | 0.8% | 1.6% | 0.2% |
| Hostel | 1.4% | 3.3% | 0.1% |
| Other, temporary (huts, wagons, yurts, tents) | 0.3% | 0.4% | 0.2% |

- **Premises (kgz-1):** 1,183,000 were counted, of which 889,200 individual houses with 70.4 million m² and 255,300 separate flats with 13.3 million m². The census also recorded storeys, wall material, period of construction and seismic resistance; those tables are in a later volume that was not found.
- **Buildings (kgz-7):** an exposure model built on the 2022 housing census has 843,600 residential, 78,500 commercial and 21,300 industrial buildings for 2025.

Roof and wall material of 6,968 sampled households, 2018 (kgz-2, kgz-3). These are case counts from the survey's catalogue, not weighted estimates:

| Roof | Share | Wall (label as given) | Share |
|---|---:|---|---:|
| Fibre-cement and similar sheet | 69.1% | "Stone with lime or cement" | 52.2% |
| Metal | 20.0% | Bricks, slag-concrete blocks | 13.5% |
| Cement or concrete slab | 9.6% | Cement blocks | 11.4% |
| Roofing paper | 0.9% | Clay plaster | 8.7% |
| Ceramic tile | 0.2% | Cement | 7.6% |
| Other | 0.2% | Clay, bare adobe | 4.9% |
| | | Wood | 0.7% |

- **Reading the roofs:** slab roofs belong to blocks of flats. They cover fewer than half of the households in flats, so many blocks have pitched sheet roofs; among houses, sheet is then about three quarters and metal about one quarter. That split is the compiler's inference.
- **Reading the walls:** the labels are the survey's standard list and fit the country badly; a stone majority contradicts every other source. The table is used only for what is unambiguous: timber walls are under 1%.
- **Why `stock_share` is empty:** the counts are of households and premises, and the model's classes were not broken down.

## `kgz-country`: the classes

- **`detached_house`**
  - The earthen house: one storey about 3 m high, about 10 by 10 m, five or six windows of about 1.0–1.2 by 1.2 m, openings 12–15% of the wall; found in every region (kgz-8). Walls of 40–60 cm in older houses and 30–40 cm in recent ones; 60–80 m² formerly, 90–100 m² with four or five rooms now (kgz-17).
  - Shares: about 40% of buildings earthen and over half masonry; up to 80% of rural houses of clay (kgz-18, citing earlier studies).
  - The brick house: one or two storeys, an irregular plan of about 15 by 15 m, built since about 1990 in all parts of the country (kgz-9). New rural houses have concrete foundations and plastic windows (kgz-18).
  - Roofs: sheet and metal as above; open gables on poorer houses, closed gables or hipped roofs on richer ones (kgz-17).
  - Timber houses are a local type (Karakol, kgz-25) and under 1% of households (kgz-3).
- **`terrace_row`**: 1.0% of households live in part of a house (kgz-1). Nothing describes these buildings.
- **`apartment`**
  - Two-storey brick blocks with timber floors, 1920–1957: about 30 by 12 m, storeys of 3.5 m, large windows; about 5% of residential buildings in Bishkek and 5–7% in other cities (kgz-10).
  - Masonry blocks of three and four storeys, mostly of the 1960s: about 60 by 12 m, storeys of 2.7 m, windows 1.2 m square, openings 10–12% (kgz-11).
  - Panel blocks, built from 1965: five to nine storeys of 3 m, about 40 by 11 m, windows 1.8 or 1.2 m wide by 1.5 m, openings about 17%; 35–40% of multi-storey housing in Bishkek, fewer in Tokmok, Osh and Karakol (kgz-12).
  - Cast concrete blocks of 4 to 18 storeys, often 12, and a few frame towers of nine and twelve (kgz-13, kgz-14, kgz-15).
  - Bishkek has over 30,000 residential buildings, and unreinforced masonry is the commonest type in every district (kgz-20). Most residents still live in Soviet-era flats; premium towers have gone up in the south since the 2010s (kgz-23).
- **`shop_commercial`**: the container market, 6,000–7,000 shipping containers stacked two high at Dordoy (kgz-26). Nothing else was found.
- **`office`**: only the marble-faced public buildings of central Bishkek (kgz-23). The row is empty.
- **`industrial`**: a count only (kgz-7). The row is empty.
- **`rural_farm`**: rural houses as above. Yurts serve the summer pastures and are not buildings (kgz-16). Byres and sheep sheds were not found.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/KGZ-sources.csv`](tables/KGZ-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| kgz-1 | S | National Statistical Committee, census 2009, Book I | Premises and households by kind |
| kgz-2, kgz-3 | S | Multiple Indicator Cluster Survey 2018, roof and wall variables | Roof and wall material (counts) |
| kgz-4, kgz-5 | S | National Statistical Committee, housing amenities note; brief handbook with 2022 census | Background, population |
| kgz-6 | D | IPUMS International, wall-material variable of the 2009 census | That the census recorded it |
| kgz-7 | D | Global Earthquake Model, Kyrgyzstan exposure model | Building counts |
| kgz-8 to kgz-16 | L | World Housing Encyclopedia reports 42, 36, 41, 34, 38, 40, 33, 39, 35 (Uranova, Begaliev) | Building types, sizes, shares |
| kgz-17, kgz-18 | L | Mehta, Zörner and Greenough 2022; Mehta and Zörner 2023 | Rural houses |
| kgz-19 | L | Scaini and others 2024 | Regional building types |
| kgz-20 | L | COMET policy brief, Earthquake Risk in Bishkek | Bishkek's stock |
| kgz-21 | L | UNECE report on Bishkek's informal settlements | New settlements |
| kgz-22 | L | Habitat for Humanity, country profile | Half-built and adobe houses |
| kgz-23 to kgz-28 | L | Wikipedia: Bishkek, Osh, Karakol, Dordoy Bazaar, Geography of Kyrgyzstan, Khrushchevka | Towns, climate, market |
| kgz-29 to kgz-31 | Ph | Commons categories: Houses in Kyrgyzstan; Adobe houses in Kyrgyzstan; Buildings in Bishkek | Where photographs were looked for |
| kgz-32 to kgz-34 | Ph | Three Commons files (CIvictim, CC BY-SA 3.0 or GFDL; Nikolaus88, CC BY 3.0; Bulykin, CC BY-SA 4.0) | Captions and dates only |

- **Photographs:** the three file pages were read for caption, author and licence. The fetch tool returns a page's text, so no image was seen. None is copied anywhere.
- **Texts** are summarised in the compiler's words.

## Gaps

- **Wall material:** the census of 2009 recorded it, with storeys and period of construction, but the tables were not found; the 2018 survey's labels cannot be trusted. The earthen and brick shares are from literature.
- **Building periods:** none found for any class.
- **Colours and roof forms** are judgement; no photograph could be viewed.
- **The south and the timber districts** are described by one source each; the national row hides them.
- **New blocks and towers since 2010, shops, offices, industry and farm buildings:** almost no evidence.
- **The World Housing Encyclopedia reports** date from about 2000 and describe the stock of that time.
- **Fetches that failed** (not cited): two World Bank reports on seismic risk and on Bishkek's new settlements (500); a World Bank study of multifamily buildings (403); a World Bank and GFDRR vulnerability report (403); the UNECE housing profile of Kyrgyzstan (404 on one copy, 403 on the UN digital library); a journal article on new settlements (403); an older World Housing Encyclopedia address (404).
