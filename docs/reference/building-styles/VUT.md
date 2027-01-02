# Vanuatu (VUT): ordinary building styles

Vanuatu's housing is split between two building traditions in about equal numbers. The 2020 census counted 61,345 private households: a third live behind walls of concrete or cement, a third behind traditional walls of woven bamboo, cane or palm, and a fifth behind iron sheet. Roofs are 55% metal and 40% traditional thatch, mostly of natangura palm leaf. The stock is young: 45% of dwellings were under six years old in 2020, after Cyclones Pam (2015) and Harold (2020). 80% of households live in detached houses, but 16% live in a house attached to others, an unusual share. Flats, shops, offices and sheds are barely described: those classes below are mostly judgement.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/VUT-regions.csv`](tables/VUT-regions.csv), [`tables/VUT-classes.csv`](tables/VUT-classes.csv), [`tables/VUT-sources.csv`](tables/VUT-sources.csv). Source ids such as `vut-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `vut-country`: Vanuatu | whole country | Thatched bamboo houses and block or iron houses stand side by side on every island; the mix changes between town and village. | none | medium |

The survey is at country level. The parts that differ most:

- **Port Vila and Luganville:** iron roofs on three quarters or more of homes and concrete walls on about half in the cyclone-affected towns of 2015 (vut-7); informal settlements house over 30% of Greater Port Vila, with 23 settlements there and 19 around Luganville (vut-8).
- **The rural islands:** half of houses are thatched (vut-8); on Ambrym 79% of roofs were natangura before Pam (vut-7).
- **Climate:** a tropical rainforest climate for both towns, about 2,300 mm of rain a year (vut-9, vut-10); `Af` is the compiler's reading.

## National statistics

Private households by main wall and roof material, census 2020 (vut-1, vut-2). These are counts of the census file, which covers every household; not-stated cases are left out.

| Material | Walls | Share | Roofs | Share |
|---|---:|---:|---:|---:|
| Concrete, cement or brick | 21,069 | 34.4% | 1,655 | 2.7% |
| Traditional (bush) materials | 19,701 | 32.1% | 24,504 | 40.0% |
| Metal | 12,642 | 20.6% | 33,494 | 54.6% |
| Wood | 4,435 | 7.2% | 852 | 1.4% |
| Makeshift (plastic and the like) | 2,566 | 4.2% | 800 | 1.3% |
| Other | 881 | 1.4% | 7 | 0.0% |

- **Type of living quarter (vut-3):** one-family house detached 80.1%; one-family house attached to one or more houses 16.1%; building with two or more apartments 1.4%; building where households share a kitchen and toilet 1.5%; lodging house 0.2%; dwelling attached to a shop 0.5%.
- **Age of dwelling (vut-4, 47,128 answers):** under one year 7.5%, one to five years 37.3%, six to nine 16.9%, ten to nineteen 17.9%, twenty or more 20.4%.
- **An earlier sample (vut-5, vut-6):** the 2010 household survey gave roofs of iron 49%, natangura 42%, coconut leaf 4.5% and wild cane 3.4%. Its wall variable codes 36% as "other" and lists "iron roof" as a wall material, so it is not used for walls.
- **No urban and rural split** of the census was reached; the analytical report was too large to fetch.

## `detached_house`

- **The traditional house:** a bamboo frame on palm posts, lashed with vine, walls of woven bamboo, roof of natangura palm or wild-cane thatch at a steep pitch (vut-11, vut-7). Thatch lets wind through and sheds ash; people who sheltered in traditional houses survived Pam (vut-11).
- **The modern house:** concrete block, or iron sheet on a timber frame, under a low iron roof. Many concrete houses with iron roofs failed in Pam (vut-11). About 90% of houses are self-built by families, often mixing traditional and modern materials (vut-8).
- Roof forms, pitches, colours, windows and sizes are judgement; no photograph was viewed. Commons titles name wooden and weatherboard houses and a 1960 prefabricated house in Luganville (vut-14).

## `terrace_row`

- 16.1% of households (9,857) live in a one-family house attached to one or more other houses (vut-3). No source describes them; the row gives the share only.

## `apartment`

- 1.4% of households live in buildings with two or more apartments (vut-3). Nothing describes them.

## `shop_commercial`

- Luganville's very wide main street is lined with general stores and boutiques (vut-10); Commons titles show Port Vila shops with balconies, a Chinatown and island co-op stores (vut-13). The ordinary shop is not described.

## `office`

- The tallest building is a hotel and casino in Port Vila (vut-9); no height was found. Offices are not described.

## `industrial`

- Thousands of Quonset huts with curved iron roofs were built at Luganville in the Second World War (vut-10); how many stand today is not known.

## `rural_farm`

- Village houses: half thatched (vut-8). In the Pam-affected islands, rural roofs were 58% iron and 37% natangura, rural walls 34% iron and 31% concrete; bamboo walls were the least durable (vut-7).
- The nakamal, the men's meeting house of traditional materials, stands in villages of the north and centre (vut-12). Farm sheds and copra driers are not described.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/VUT-sources.csv`](tables/VUT-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| vut-1 to vut-4 | S | Census 2020, household file variables | Walls, roofs, living quarters, age |
| vut-5, vut-6 | S | Household survey 2010, wall and roof variables | An earlier count of roofs |
| vut-7 | L | REACH, shelter assessment after Cyclone Pam, 2015 | Urban and rural materials |
| vut-8 | L | National Housing Policy 2025-2035 | Self-building, thatch, settlements |
| vut-9, vut-10 | L | Wikipedia: Port Vila, Luganville | Towns, climate, tallest building, Quonset huts |
| vut-11 | L | ANU, traditional engineering, 2024 | Traditional house construction |
| vut-12 | L | Wikipedia: Nakamal | Meeting houses |
| vut-13 to vut-15 | Ph | Commons: Buildings and Houses in Vanuatu; one photograph | Reference only |

- **Photographs:** no image was viewed; only category lists and one description page were read. Colours are judgement throughout. Texts are summarised in the compiler's words; nothing was copied or kept.

## Gaps

- **Everything visual:** colours, roof forms, windows and eaves rest on no source.
- **No urban and rural tabulation** of the census; the farm row leans on the cyclone survey and the housing policy.
- **Attached houses (16%)** are counted but not described.
- **Fetches that failed** (not cited):
  - The statistics office's national profile (404) and census report page (404); a regional statistics news page on the analytical report (403); the analytical report itself on another host (file over the size limit); the global exposure model summary for Vanuatu (404).
  - A botanical garden blog on traditional shelters (403); a risk-reduction portal's page on safeguarding indigenous architecture (403).
