# Laos (LAO): ordinary building styles

Laos is a country of houses, most of them still timber. In the 2015 census 43.3% of households had wooden walls, 41.2% brick or concrete and 14.2% bamboo. Roofs were zinc (50.2%) or "tile, sipax or concrete" (42.3%). The 2017 survey sample shows that this second group is nearly all calamine, that is fibre-cement sheet (43.5%), with ceramic tile at 1%. Light roofs of grass, bamboo or leaf were 7.6%. In the villages the timber house on stilts is still the majority, but houses with a brick ground floor under a timber upper floor, and houses wholly of brick, are increasing. Shares of roof forms, storeys and all colours below are the compiler's estimates, not statistics.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. This page is at country level only: one region, `lao-country`. See the [method](README.md).

Data: [`tables/LAO-regions.csv`](tables/LAO-regions.csv), [`tables/LAO-classes.csv`](tables/LAO-classes.csv), [`tables/LAO-sources.csv`](tables/LAO-sources.csv). Source ids such as `lao-3` refer to the last file and to the [sources](#sources) table.

## Which parts of the country differ most

The country is not split into regions in this pass. A later split would follow these lines (households, 2015 census, lao-1):

| Area | Brick or concrete walls | Wood walls | Bamboo walls | Zinc roofs | Light roofs |
|---|---:|---:|---:|---:|---:|
| Laos | 41.2% | 43.3% | 14.2% | 50.2% | 7.6% |
| Urban | 69.1% | 23.5% | 6.3% | 39.0% | 2.7% |
| Rural with roads | 28.7% | 52.4% | 17.6% | 56.3% | 9.1% |
| Rural without roads | 9.7% | 64.1% | 24.7% | 54.1% | 18.1% |
| Vientiane Capital | 86.3% | 10.2% | 2.6% | 29.7% | 1.4% |
| Oudomxay | 23.6% | 40.7% | 34.4% | 43.3% | 19.6% |
| Xienkhuang | 21.1% | 74.8% | 3.3% | 26.9% | 10.9% |
| Champasack | 23.7% | 68.0% | 7.4% | 72.2% | 2.8% |

- **North:** bamboo walls and light roofs are commonest in Oudomxay, Bokeo and Phongsaly.
- **Timber provinces:** wooden walls are commonest in Xienkhuang, Champasack and Huaphanh.
- **South:** the south (Savannakhet, Saravane, Sekong, Champasack, Attapeu) has the most zinc roofs (lao-1).
- **Luang Prabang:** the old town is a protected site (lao-12).

## National statistics

- **Roofs (lao-1):** zinc 50.2%, tile, sipax or concrete 42.3%, bamboo, grass and other light materials 7.6%.
- **Roof split (lao-2):** the 2017 sample, unweighted counts of 22,287 households: metal 50.3%, calamine or cement fibre 43.5%, thatch or palm 3.9%, ceramic tile 1.0%, cement 0.4%.
- **Walls (lao-1):** wood 43.3%, brick or concrete 41.2%, bamboo 14.2%.
- **Wall split (lao-3):** the 2017 sample: cement 37.5%, wood planks 36.5%, bamboo lattice, mat and other bamboo 15.5%, cement blocks 5.3%, bricks 2.7%.
- **Floor area (lao-1):** 58% of households have 26-75 m², 10% 25 m² or less, 7% over 150 m².
- **Not available:** dwelling type, storeys and construction year in the report read.

## `detached_house`

- **Lowland stilt house:** a timber house on posts, the usual village house; still the majority in a village surveyed north of Vientiane (lao-4).
- **Rebuilt houses:** stilt houses rebuilt as two-storey half-brick houses (brick below, timber above), and one- and two-storey brick houses, are increasing (lao-4).
- **Vientiane:** colonial-period houses were on stilts. After 1954 there were bamboo sheds on high stilts and timber or half-concrete houses on posts; modern houses stand on the ground in reinforced concrete (lao-5). Single families tend to live in one-storey brick houses and extended families in wooden stilt houses (lao-6).
- **In the table:** census shares. Bamboo walls are entered as timber; fibre-cement sheet is entered for "tile/sipax" on the evidence of lao-2. Colours are judgement.

## `terrace_row`

- **Thakhek row houses (lao-7):** fronts 3.0-4.5 m, depth 16-24 m, 3.5-4.0 m floor to floor, shops below and dwellings above.
  - **Colonial:** thick plastered brick, stucco ornament, gable or hip roofs of clay tile, double-lap tile or zinc.
  - **Modern:** a concrete frame with half-brick walls under zinc, double-lap tile or concrete.
- **Other towns:** one town only; the other Mekong towns are assumed similar.

## `apartment`

- No source read counts or describes blocks of flats. The row is judgement.

## `shop_commercial`

- Shops are mostly the ground floors of row houses (lao-7). Markets and roadside shops were not found in any source.

## `office`

- **Tall buildings:** very few. The Skyscraper Center lists four in Vientiane, the tallest a 138 m hotel (lao-10).
- **Public buildings:** white buildings under steep tiled roofs in the national style are known to the compiler but appear in no source read.

## `industrial`

- **Zones:** twelve special economic zones, five round Vientiane (lao-8).
- **Firms:** 178 companies in the zones in 2023, only 18 of them industrial, with 3,644 jobs (lao-9).
- **Buildings:** no source read describes them. The row is judgement.

## `rural_farm`

- **Farmhouses:** the rural houses of the detached-house section. Off the road network walls are wood (64.1%) or bamboo (24.7%), and 18.1% of roofs are light materials (lao-1).
- **Other farm buildings:** rice barns on stilts, field huts and animal shelters are known to the compiler but were not found in any source.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/LAO-sources.csv`](tables/LAO-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| lao-1 | S | Lao Statistics Bureau, 2015 census main report | Roof, wall, floor, floor area by province and area |
| lao-2, lao-3 | S | LSIS II 2017, roof and wall variables (World Bank Microdata Library) | Fibre cement against tile; wall split |
| lao-4 | L | Kawamoto, Sitthiwan and Yoshida, 2004 (abstract) | Village house types and change |
| lao-5 | L | Sompongchaikul, 2001 (thesis record) | Vientiane house types |
| lao-6 | L | Phongsavanh, Abe and Yoshida, 2009 (abstract) | Brick and stilt houses in Vientiane |
| lao-7 | L | Pattananurot and Khongsaktrakun, 2020 | Row houses of Thakhek |
| lao-8, lao-9 | L | Invest Laos; Lao News Agency, 2024 | Economic zones |
| lao-10 | L | The Skyscraper Center, Vientiane | Tall buildings |
| lao-11, lao-12 | L | Wikipedia: Architecture of Laos; Town of Luang Prabang | Bamboo walls; protected town |
| lao-13, lao-14 | Ph | Commons categories: houses; stilt houses in Laos | Where photographs were found |
| lao-15 | Ph | House in Savannakhet 01.jpg; Ilya Plekhanov; CC BY-SA 3.0 | Town house |

- **Photographs:** only the file and category pages were read, not the images. None is copied. Texts are summarised in the compiler's words.

## Gaps

- **No statistic gives dwelling type, storeys, construction year or roof form.** It is not known how many houses stand on stilts.
- **"Sipax"** is not defined in the report read. It is read as fibre-cement sheet only because the 2017 sample puts calamine or cement fibre at 43.5% and ceramic tile at 1%. Concrete roof tiles may hide in either group.
- **The brick ground floor under a timber house** counts in the census under one wall material; which one is not stated.
- **Apartments, shops, offices, sheds and farm buildings:** almost nothing.
- **Fetches that failed** (not cited):
  - UNESCO's Luang Prabang page (403); an IOM fact sheet on the economic zones (text not extractable).
  - A Bangkok Post article on Vientiane's skyline (paywall redirect, not followed).
  - The census variable page at the World Bank library (404).
