# Iceland (ISL): ordinary building styles

Iceland builds in concrete. The 2021 census counts 141,113 dwellings, and 81% of them have concrete outer walls; 9% are timber and 2% brick or stone, which here means rendered pumice block. The concrete is cast in place, rendered and painted white, cream or pale grey, or, on buildings of the 1930s to 1950s, dashed with crushed stone. Roofs are low and covered in painted corrugated metal. Just over half of all dwellings are flats in blocks of three to five storeys; the rest are houses, about a fifth of them timber-framed. The old centres keep timber houses clad in painted corrugated iron, but they are a small part of the stock: only 2% of dwellings date from before 1919.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ISL-regions.csv`](tables/ISL-regions.csv), [`tables/ISL-classes.csv`](tables/ISL-classes.csv), [`tables/ISL-sources.csv`](tables/ISL-sources.csv). Source ids such as `isl-1` refer to the last file and to the [sources](#sources) list.

## Region

This is a country-level survey with one region, `isl-country`, covering the whole country. It was not split. The parts that differ most:

- **The capital region** holds 63% of dwellings (88,508). 91% of them are concrete and 4% timber, and 66% are in buildings of three or more dwellings (isl-1, isl-4).
- **The south and the east** have the most timber: 33% of dwellings in Suðurland and 25% in Austurland are wood (isl-1). In the southern lowland, houses from before 1940 are mainly timber, those of 1940–1970 concrete with some pumice block, and those after 1980 timber again (isl-10).
- **The north-west and the Westfjords** have the fewest flats (19% of dwellings in multi-dwelling buildings in the north-west) and the most empty dwellings (isl-5).

## National statistics

Conventional dwellings, census of 1 January 2021 (isl-1 to isl-4).

| Outer walls | Dwellings | Share | Capital region | Rest of the country |
|---|---:|---:|---:|---:|
| Concrete | 114,347 | 81.0% | 91.3% | 63.7% |
| Wood | 13,224 | 9.4% | 3.9% | 18.6% |
| Brick or stone | 2,711 | 1.9% | 1.1% | 3.3% |
| Other material | 5,243 | 3.7% | 3.1% | 4.8% |
| Not specified | 5,588 | 4.0% | 0.6% | 9.6% |

| Type of building | Dwellings | Share | | Period of construction | Share |
|---|---:|---:|---|---|---:|
| One dwelling (detached and terraced) | 55,406 | 39.3% | | before 1919 | 1.9% |
| Two dwellings | 10,278 | 7.3% | | 1919–1945 | 8.4% |
| Three or more dwellings | 75,139 | 53.2% | | 1946–1960 | 13.0% |
| Non-residential building | 290 | 0.2% | | 1961–1980 | 28.4% |
| | | | | 1981–2000 | 22.2% |
| | | | | 2001 and later | 26.1% |

- **In 1981** the shares were 77% concrete, 11% wood and 6% brick or stone, so the mix has been stable for forty years (isl-1).
- **By people:** in 2018, 32% lived in detached houses, 19% in semi-detached or terraced houses, 11% in flats in buildings of fewer than ten dwellings and 37% in larger ones (isl-6).
- **By storeys, capital area:** 56% of dwellings are in buildings of 3–5 storeys and 26% in buildings of 1–2 storeys, from the property register (isl-9).
- **Average dwelling:** 105.8 m², 41 years old (isl-4).
- **None of these tables crosses material with building type.** The statement that about a fifth of house dwellings are timber is the compiler's division of the wood count by the dwellings in one- and two-dwelling buildings.

## Building classes

### Detached houses

- **Form:** one storey for the most part, or two with a half-sunk ground floor, under a low gable or hip roof. In the southern lowland 68–74% of low-rise houses have one storey and 19–23% two (isl-9).
- **Walls:** rendered concrete on about three houses in four. The 1930s to 1950s coated the concrete with a layer of Icelandic rock, and whole districts were dashed (isl-12, isl-16). Timber-framed houses are clad in boards or sheet.
- **Corrugated-iron houses:** iron went onto walls after 1890 and marked timber houses until about 1935 (isl-13). After the fire of 1915 new ones were limited to 75 m² and two storeys (isl-14). They were painted red, blue, green and yellow (isl-14, isl-26).
- **Roofs:** corrugated iron has been the roof covering since the 1880s (isl-13). Flat roofs were judged unsuitable and raised (isl-15, isl-16).
- **Not known:** the roof-form split, roof colours and wall colours. They are judgement.

### Terraces and row houses

No table separates them. They belong to the suburbs built from the 1960s on (isl-20) and are taken to follow the detached houses of the same years. Most cells of this row are empty or judgement.

### Apartment blocks

- **Form:** three to five storeys, with a few taller slabs and towers. Walls are structural concrete cast in place; the literature describes no large-panel system (isl-9).
- **Eras:** the first blocks are the functionalist ones of the 1930s to 1950s, stone-dashed, with corner windows and arched balconies (isl-16). Breiðholt, the largest planned suburb, was built from 1966 to 1985 as cheap blocks mixed with houses (isl-20). Building since 2000 is mostly flats: 99% of homes approved in Reykjavík in 2024 (isl-8).
- **Not known:** how many older blocks have been overclad in metal or panel; roofs; colours.

### Shops and commercial buildings

Almost no evidence. Old-town shops are houses with a shopfront. The largest shopping centre has three floors and 65,200 m² (isl-22). Retail sheds were not found in any source.

### Offices

Low-rise. Only seven buildings exceed 50 m; the tallest has 20 floors (isl-19). The first towers date from the years before 2008 (isl-12).

### Industrial buildings

No source opened describes them. The row is judgement: steel sheds clad in profiled metal, and older concrete workshops.

### Farm buildings

Turf farms were general before 1910 and concrete was dominant by the 1930s (isl-18). Concrete farmhouses were promoted from the 1910s (isl-11). Outside the capital 64% of dwellings are concrete and 19% wood (isl-1). Byres, sheep houses and barns are not described in any source opened.

## Sources

31 sources: 8 statistics, 15 texts and 8 photograph or category pages. The full list with URLs and licences is in `tables/ISL-sources.csv`.

- **Strongest:** the four census tables of Statistics Iceland (isl-1 to isl-4) and the register-based figures in isl-9 and isl-10.
- **Photographs:** five file pages and three category pages were read for author, licence and description. **No image was viewed**, so no colour in the tables was checked against a photograph. None is copied.
- **Texts** are summarised in the compiler's words.

## Gaps

- **Colours and roof forms** are judgement throughout.
- **No cross-table** of wall material by building type or by period.
- **The stone-dashed finish** has no word in the vocabulary and no count; it is recorded as render.
- **Corrugated iron as wall cladding** is recorded as `metal_cladding`.
- **Non-residential buildings:** no counts and no descriptions for shops, industry or farm outbuildings.
- **Fetches that failed** (not cited): a doctoral thesis and two papers on Icelandic concrete and the dashed finish in a university repository (403); an open-access book on Icelandic farmhouses, at the library and at the publisher (403); a Nordic Council report on building stocks (403); two Arctic statistics tables (403); a news item on empty dwellings (403); a magazine article on corrugated iron (403). The census report PDF of Statistics Iceland was fetched but its text could not be extracted; the tables were read from the statistical database instead.
- **Eurostat's 2011 census table** (isl-7) gives a different split by building type from the revised 2011 figures in isl-2; the revised figures are used.
