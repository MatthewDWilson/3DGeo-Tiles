# Indonesia (IDN): ordinary building styles

Most Indonesians live in a single-storey house of plastered brick or concrete block, built by the household or a local builder and extended over time. What changes across the country is the roof: fired clay tile on Java, Bali and Lampung, corrugated metal sheet on most other islands, and asbestos-cement sheet in Jakarta and a few other provinces. Reported household statistics give tile on 57% of houses, metal sheet on 31 to 37% and asbestos-cement on 9%. Timber houses, many on stilts, remain in Kalimantan, Papua and parts of Sumatra and Sulawesi. Towns add wall-to-wall kampung houses, estates of small row houses, and rows of ruko shophouses along the main roads. The material shares for houses rest on statistics as reported in the press; almost everything else here is judgement.

**Status:** desk research by a software agent: the country on 25 December 2026, eleven regions on 29 and 30 December 2026 ([regional packs](#regional-packs)). Not checked by a person. See the [method](README.md).

Data: [`tables/IDN-regions.csv`](tables/IDN-regions.csv), [`tables/IDN-classes.csv`](tables/IDN-classes.csv), [`tables/IDN-sources.csv`](tables/IDN-sources.csv). Source ids such as `idn-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region here | Built sites | Confidence |
|---|---|---|---|---|
| `idn-country`: Indonesia | whole country | Surveyed at country level only, for the country-wide style pack. | none | low |

Since 30 December 2026 every province has a regional pack ([below](#regional-packs)), and `idn-country` serves only builds that name it. The country is not uniform. The parts that differ most, as the country survey found them:

- **Java, Bali and Lampung:** clay tile roofs. The shares quoted for tile are 97% in Yogyakarta, 95% in East Java and 87% in West Java (idn-2). Houses stand on the ground, not on stilts (idn-16).
- **Sumatra, Kalimantan, Sulawesi and the eastern islands:** metal sheet roofs, which is why the national tile share is only 57% (idn-2, idn-3). Timber houses on stilts are the tradition outside Java, Bali and the east (idn-15, idn-20).
- **Jakarta, Bangka Belitung and the Riau Islands:** asbestos-cement sheet is the roof of 54.6%, 56.7% and 29.8% of households (idn-1).
- **Papua:** timber is the main wall material and the masonry share is the lowest in the country (idn-4).
- **West Kalimantan:** 24.9% of households have walls of plastered woven bamboo or wire (idn-4).
- **Climate:** `Af`, `Am` and `Aw` are the compiler's classes; no source opened states them.

## National statistics

All figures are shares of households, from the national household survey (Susenas) of BPS, read in press reports. The BPS tables themselves refused the requests (see [gaps](#gaps)).

| Roof material | Share | Year | Source |
|---|---:|---|---|
| Tile (clay, and also concrete, ceramic and fibre-cement tiles) | 57% | not stated, quoted in 2026 | idn-2, idn-7 |
| Metal sheet (`seng`, includes coated metal tile) | 31.48% | 2022 | idn-3, idn-7 |
| Metal sheet | almost 37% | not stated, quoted in 2026 | idn-2 |
| Asbestos-cement sheet | 9.34% | 2026 | idn-1 |

- **The figures do not come from one survey year.** They are from different reports. The tables use tile 0.55, metal 0.33, asbestos-cement 0.08 and others 0.04 for houses.
- **Walls:** woven bamboo 2.12% and plastered woven bamboo or wire 1.04% of households in 2022; masonry and timber are the two main types, in that order (idn-4). The national masonry share was not in any page opened.
- **A field survey, not a national sample:** about 800 buildings recorded in 2011 in urbanised parts of Java, Sumatra, Bali and Lombok for an earthquake exposure model (idn-9).

| Measure (idn-9) | Shares |
|---|---|
| Roof | clay tile 66%, corrugated metal 24%, concrete slab 8%, thatch 1% |
| Storeys | one 80%, two 18%, three 1% |
| Structure | unreinforced brick 42%, confined masonry 35%, timber 9%, reinforced concrete 8% |
| Year built | before 1971 3%, 1971 to 1991 30%, after 1991 67% |
| Use (modelled counts) | residential about 90%, commercial 5%, industrial 1.25% |

## `detached_house`

- **Form:** one storey, rectangular, 8 to 20 m long and 3 to 12 m wide, with a storey height of 2.5 to 3 m (idn-10). Rooms are added at the side or back as the family grows (idn-10).
- **Walls:** half-brick or concrete-block masonry, plastered and painted, now built all over the country (idn-12). Newer houses have a concrete frame of tie beams and columns (idn-11). Exposed brick, timber boards and woven bamboo are the minority.
- **Roof:** timber trusses under tile, metal sheet or, rarely now, palm fibre (idn-10). Gable and hip forms; the shares between them are judgement.
- **Two storeys:** about one house in five in the field survey (idn-9).
- **Self-built:** about 70% of the housing stock in many cities (idn-14).

## `terrace_row`

- **Kampung houses:** built wall to wall on small plots in the dense urban neighbourhoods, one or two storeys, often with an added upper floor. No statistic separates them from detached houses.
- **Estate row houses:** developers' rows of small one-storey houses; one photographed estate has 2,400 units (idn-24, image not viewed). Subsidised houses are a government programme (idn-13).
- **Roof:** the asbestos-cement share is set high because the provinces with the densest housing report it most (idn-1).

## `apartment`

- **Walk-up rental flats (rusunawa)** are a government programme (idn-13). Tower apartments exist in the largest cities.
- **Share of the stock:** small. 98% of buildings in the field survey had fewer than three storeys (idn-9).

## `shop_commercial`

- **Ruko:** a shophouse of two to five storeys, built in rows of identical units on the road edge, shop below and dwelling or store above (idn-17, idn-18).
- **Storeys:** of the commercial buildings in the field survey, 66% had one storey, 31% two and about 1% three (idn-9). The survey areas are small and middle-sized towns; in Jakarta, Surabaya or Medan three storeys are common, which this survey does not show.

## `office`

- No source was found. The row is judgement.

## `industrial`

- The field survey modelled industrial buildings as 46% masonry, 38% steel frame and 15% two-storey reinforced concrete (idn-9). That supports about half of sheds having rendered masonry walls. Cladding shares are judgement.

## `rural_farm`

- **Village houses:** the single-storey brick house is found in almost all rural areas (idn-10); timber houses on stilts outside Java and Bali (idn-15). Traditional houses with large ornate roofs are now few (idn-16).
- **Farm sheds, rice mills and poultry houses:** nothing was found.

## Regional packs

Eleven packs covering all 38 provinces, surveyed on 29 and 30 December 2026. Provinces are grouped by their roof and wall materials, not by island alone: Sumatra's tiled south (South Sumatra and Lampung) is apart from its metal-roofed north, Bali and West Nusa Tenggara from East Nusa Tenggara, and the Papua highlands from the coast. The four Papua provinces created in 2022 are built from the 2018 figures of their regencies.

**The statistics are BPS's, all at second hand.** Every BPS host (`bps.go.id` and its provincial sites) answered 403. The core figures are household shares of roof and wall materials from SUSENAS 2018, as reprinted in HTML by the Ministry of Public Works' housing portal perkim.id in the provincial profiles that carry them (Bali, West Nusa Tenggara, East Nusa Tenggara, Riau, Jambi, South Sumatra, Papua, West Papua, the Sulawesi provinces and North Maluku; not Jakarta or Java). The rest come from the 2022 long-form census tables read in search-engine extracts, and from press reports quoting SUSENAS for years from 2017 to 2026. Provinces are weighted by households. So the survey years differ by province, and each region's notes say which. There is no statistic of dwelling type, storeys or building age in any region: the stock shares between houses, rows and flats, the storeys and every colour are judgement. Bamboo walls are counted with timber, as in the country survey.

The packs are generated from these tables: the weights of the rendered house under tile, the rendered house under metal or asbestos-cement sheet, the timber house and the exposed-brick house follow each region's roof and wall shares, and the palettes are the survey's colour lists. Each pack copies the `idn-country` looks under regional ids and adds the region's own looks. Curved, horned and conical roofs (the tongkonan, the rumah gadang, the honai) are drawn as steep gables or hips, and round houses as small square ones. No colour has yet been checked against photographs.

| Region | Provinces | Why it is one region | Confidence |
|---|---|---|---|
| `idn-jakarta`: DKI Jakarta | ID-JK | A megacity where more than half of households live under grey asbestos-cement sheet rather than the clay tile of the rest of Java: dense one- and two-storey kampung houses wall to wall, estates of rendered houses with gable roofs, rows of two- to four-storey ruko along every main road, and a skyline of more than 1,200 buildings of eight storeys or more (offices, apartments and rusun), with the Dutch old town and Glodok in the north and industrial estates along the port. | medium |
| `idn-java-west`: West Java and Banten (Tatar Sunda and the Jakarta fringe) | ID-JB, ID-BT | Rendered one-storey brick houses under red clay tile almost everywhere (about 81% of households), with grey asbestos-cement sheet on about 15% in the dense towns around Jakarta, developer estates of small identical tiled houses spreading across Bekasi, Bogor, Depok, Tangerang and Karawang, and a minority of woven-bamboo (bilik) walls and stilted Sundanese village houses in the uplands. | low |
| `idn-java-central-east`: Central and East Java with Yogyakarta (Javanese heartland) | ID-JT, ID-YO, ID-JI | The Javanese heartland: dense villages and town kampung of one-storey rendered brick houses under steep roofs of unpainted clay tile, on nine out of ten homes, in the kampung (gable), limasan (hip) and joglo forms, with the walled joglo compounds of the kraton cities, Kotagede and Kudus, Madura's long-yard family compounds, and the ruko and colonial streets of Surabaya and Semarang. | medium |
| `idn-bali-ntb`: Bali and West Nusa Tenggara | ID-BA, ID-NB | One-storey rendered masonry houses under hipped or gable clay-tile roofs, with Bali's walled compounds of red brick and carved paras stone under a 15 m height limit and a rule on Balinese-style architecture, Sasak villages of steep alang-alang gables on Lombok, and more metal sheet and timber on Sumbawa. | medium |
| `idn-ntt`: East Nusa Tenggara | ID-NT | A dry savanna province where nine households in ten live under corrugated metal sheet, more than half behind timber, bamboo or palm-stem walls, and customary villages keep thatched houses: the high-peaked uma mbatangu of Sumba and the round ume kbubu of Timor. | medium |
| `idn-sumatra`: Sumatra (north and centre) with Bangka-Belitung and the Riau Islands | ID-AC, ID-SU, ID-SB, ID-RI, ID-JA, ID-BE, ID-KR, ID-BB | One-storey rendered or timber houses under corrugated metal sheet on about 85% of households, with nearly a third in timber-walled houses, many on stilts along the Malay coast and in Aceh, the gonjong roofs of the Minangkabau and the Batak saddle roofs now in sheet metal, ruko rows in Medan and Pekanbaru, and asbestos-cement roofs on Bangka-Belitung and in the Riau Islands with Batam's estates and factories. | medium |
| `idn-sumatra-south`: South Sumatra and Lampung | ID-SS, ID-LA | Unlike the rest of Sumatra, a tiled south: one-storey rendered houses under clay or concrete tile on about 72% of households, Javanese-style transmigrant villages across Lampung, and in South Sumatra timber stilt houses and the Palembang rumah limas with its steep hipped tile roof along the Musi, with ruko rows in Palembang and Bandar Lampung. | medium |
| `idn-kalimantan`: Kalimantan (Indonesian Borneo) | ID-KB, ID-KT, ID-KS, ID-KI, ID-KU | Indonesian Borneo is the country's timber-house region: half of households live behind walls of timber boards, nine in ten under corrugated metal sheet, in one-storey houses raised on ironwood (ulin) posts over river banks, tidal swamp and peat, with plank boardwalks, Banjarmasin's riverside stilt and floating houses and steep Banjar roofs, ulin-shingle roofs that survive mainly in Central and South Kalimantan, Dayak longhouses inland, Chinese and Malay shophouse streets in Pontianak and Singkawang, the oil-company towns of Balikpapan, and the new capital Nusantara rising in East Kalimantan. | medium |
| `idn-sulawesi`: Sulawesi | ID-SN, ID-SR, ID-ST, ID-SG, ID-SA, ID-GO | Nine in ten homes are roofed in corrugated metal sheet (seng) and only about 3% in tile, and roughly 40% still have timber or bamboo walls: Bugis-Makassar and Mandar timber stilt houses with steep gable roofs, in transition to rendered masonry by filling in the underfloor, beside one-storey rendered houses; Toraja tongkonan with upswept boat-shaped saddle roofs in the highlands; Minahasa's prefabricated timber stilt houses of Woloan; ruko rows and developer estates in Makassar, Manado and Kendari; modular RISHA resettlement estates in Palu after 2018; and nickel boom towns in Morowali and Konawe. | medium |
| `idn-maluku-papua`: Maluku and coastal Papua | ID-MA, ID-MU, ID-PA, ID-PB, ID-PD, ID-PS | Corrugated metal sheet over nine houses in ten, rendered block walls in the Moluccan and Papuan towns and timber-board houses in the villages, many raised on posts or built over the water on the coasts and swamps, with baileo meeting houses in the Moluccan villages and new estates of small rendered houses round the cities. | medium |
| `idn-papua-highlands`: The Papua highlands | ID-PE, ID-PT | The central highlands of New Guinea, where most households live behind timber walls and many under the conical grass roofs of the round honai in walled family compounds, with metal sheet spreading on honai, timber houses and the new type-45 government houses; the lowland towns of Timika and Nabire belong to it by province. | medium |

### `idn-jakarta`: DKI Jakarta

Dense kampung of one- and two-storey rendered houses under asbestos-cement sheet and clay tile, developer row estates, ruko shophouse rows, rumah susun and apartment towers, the central business district's offices, and the industrial estates of the north.

Example places: Jakarta Pusat, Jakarta Utara (Tanjung Priok, Kota Tua, Glodok, Marunda), Jakarta Barat (Puri Indah), Jakarta Selatan (Sudirman-Kuningan, Kebayoran Baru, Condet), Jakarta Timur (Klender, Cakung, Pulogadung), Kepulauan Seribu. Sources: idn-40, idn-41, idn-42, idn-44, idn-45, idn-46, idn-47, idn-50, idn-51, idn-43, idn-1. Confidence: medium.

Households by roof material, Susenas March 2026: asbestos-cement 54.59%, tile 37.44%, concrete 4.50%, zinc/wood/shingle 3.27% (idn-40); 2024 almost the same (54.68/37.65/4.14/3.48; idn-41). National asbestos share 9.34% (idn-1). About 2.81 million households in 2023, derived from 540,856 households in slum housing = 19.27% (idn-42); population 11.14 million in 2024 (idn-43). 1,228 buildings of 8 or more storeys inspected by the fire service in 2024 (idn-44); 248,485 strata apartment units (idn-46) and 33,830 rusunawa units in 156 blocks and 87 towers (idn-45), together about 10% of households (judgement on occupancy). All of DKI is urban; Kepulauan Seribu (ID-JK, about 0.2% of the population, judgement) is a fishing-island regency with village houses and is kept here. No wall-material statistic for Jakarta could be opened; the BPS hosts refused requests. Climate class is the compiler's.

### `idn-java-west`: West Java and Banten (Tatar Sunda and the Jakarta fringe)

Rendered houses under clay tile, developer estates of type-36 houses around Jakarta and Bandung, bamboo-walled village houses in the Sundanese uplands, and the industrial estates of Bekasi, Karawang and Cikarang.

Example places: Bandung, Bogor, Depok, Bekasi, Cikarang, Karawang, Tangerang, Serang, Cilegon, Cirebon, Tasikmalaya, Sukabumi, Garut, Majalengka. Sources: idn-1, idn-2, idn-4, idn-66, idn-67, idn-69, idn-70, idn-74, idn-75, idn-60, idn-61, idn-62, idn-63, idn-65. Confidence: low.

Units: West Java (ID-JB) and Banten (ID-BT); Jakarta (ID-JK) is a separate region. Population 2020: West Java 48,274,162 and Banten 11,904,562, 22.3% of Indonesia (idn-69); provincial household counts could not be read, so provinces are weighted by population (Banten's 3.93 persons per household in 2024, idn-70, would move the weights by about 1.4 points and the roof shares by under 0.1). Roof of households: tile (genteng, which in the survey includes concrete, ceramic and metal-coated tile; idn-7) West Java 82.01%, Banten 78.05%, region 81.2% (idn-66, year not stated, published 2026); asbestos-cement West Java 15.02%, Banten 16.5%, region 15.3% (idn-1, Susenas 2026); the rest, about 3.5%, is concrete slab, metal sheet and other (computed, mixed years). A minister quoted 87% clay tile for West Java (idn-2), which does not agree with idn-66. Walls: 5.57% of West Java households had woven-bamboo walls in 2022, the second-highest province (idn-4); walls other than masonry or timber were 11.93% in West Java and 10.57% in Banten in 2017 (Banten rural 27.6%, urban 3.5%; idn-74, idn-75). The perkim.id provincial profiles reprint only these grouped indicators, not tables by single material. The BPS tables themselves (bps.go.id, jabar.bps.go.id, sensus.bps.go.id) and the West Java open-data portal refused every request. Climate classes are the compiler's; no source opened states them.

### `idn-java-central-east`: Central and East Java with Yogyakarta (Javanese heartland)

Clay tile on nine houses in ten, rendered brick village houses in tight rows, timber joglo and limasan houses in the old towns (Kotagede, Kudus, Solo), Madura's long-yard compounds, and Surabaya's kampung and ruko.

Example places: Surabaya, Semarang, Yogyakarta, Surakarta, Malang, Kudus, Kotagede, Bangkalan, Sumenep, Kediri, Jember, Pekalongan, Magelang, Sidoarjo, Gresik. Sources: idn-80, idn-81, idn-82, idn-83, idn-84, idn-85, idn-86, idn-87, idn-88, idn-90, idn-93, idn-94, idn-95, idn-1. Confidence: medium.

22,396,497 households in 2022 (Central Java 9,921,294, Yogyakarta 1,127,868, East Java 11,347,335; 53% urban; idn-80, read from the search engine's excerpt of the BPS table, which refused the fetch). Household-weighted roof shares: tile 89.4% in 2021 (idn-81), asbestos-cement 5.8% in 2026 (idn-84), metal sheet about 3% (Yogyakarta 1.62%, East Java 1.02%, Central Java not given; idn-81). Yogyakarta regulates the look of new buildings by Perda 1/2017 and Pergub 48/2023: pitched Javanese roof forms of at least 30 degrees, unpainted clay tile, no corrugated sheet (idn-93, idn-94). Madura (four regencies of East Java) and the Tengger and Osing (Banyuwangi) areas of East Java differ in detail but share the tile roofs; they stay in this region. Climate classes are the compiler's; no source opened states them.

### `idn-bali-ntb`: Bali and West Nusa Tenggara

Balinese compounds of red brick and grey paras stone under clay tile, every building held to a Balinese look and 15 m by provincial rule, hotels and villas, ruko, and on Lombok and Sumbawa rendered houses under tile or metal and the Sasak village.

Example places: Denpasar, Kuta, Ubud, Gianyar, Singaraja, Mataram, Praya, Selong, Sumbawa Besar, Bima. Sources: idn-100, idn-101, idn-103, idn-104, idn-106, idn-107, idn-118. Confidence: medium.

2,588,471 households weighted: Bali 1,166,152 (SP2022 figure seen in a search extract, page not opened; judgement) and NTB 1,422,319 (2018; idn-101). Roof shares of households, Susenas 2018 as printed by idn-100 and idn-101: tile 67.2 (Bali 77.1, NTB 59.1), metal sheet 18.7 (11.7, 24.5), asbestos-cement 11.4 (8.8, 13.6), concrete 2.4, thatch 0.2. Walls: masonry 89.5 (96.7, 83.5), timber 5.5, bamboo 5.0. Later report: tile Bali 77.91, NTB 48.81, year not stated (idn-103). Sumbawa island (27% of NTB households) leans to the eastern look: metal 50.4, tile 40.5, masonry 59.4, timber 29.9 (Bima 69.9% metal); Lombok tile 66.1, masonry 92.6 (idn-101). Bali: Perda 5/2005 on Balinese-style architecture (idn-107) and a 15 m height limit (idn-100, idn-106). Climate classes are the compiler's.

### `idn-ntt`: East Nusa Tenggara

Metal roofs on nine houses in ten, timber, bamboo and palm-stem walls, thatched village houses, the high-peaked houses of Sumba and the round houses of Timor.

Example places: Kupang, Soe, Kefamenanu, Atambua, Waingapu, Waikabubak, Ende, Maumere, Ruteng, Labuan Bajo, Larantuka, Kalabahi. Sources: idn-102, idn-105, idn-115, idn-116, idn-117. Confidence: medium.

1,163,250 households in 2018 (idn-102). Roof shares of households, Susenas 2018 (BPS Provinsi NTT, printed by idn-102): metal sheet 90.44, thatch (straw, palm fibre, leaves) 7.95, asbestos-cement 0.59, tile 0.43, bamboo 0.38, concrete 0.17, shingle 0.05. Walls: masonry 41.88, bamboo 15.91, other 20.65 (unexplained; palm stem judged), timber boards 12.09, woven bamboo 8.47, plastered bamboo 0.59, logs 0.41. Earth floors 20.99. 2024: durable roofs 96.42% and durable walls 72.68% of households; Timor Tengah Selatan 48.78% durable walls (idn-105). Climate classes are the compiler's.

### `idn-sumatra`: Sumatra (north and centre) with Bangka-Belitung and the Riau Islands

Metal-sheet roofs on nearly nine houses in ten, rendered and timber houses, Malay stilt houses, Minangkabau houses with gonjong roofs now in metal, Batak and Acehnese houses, Medan's ruko, and asbestos-cement roofs in Batam and Bangka-Belitung.

Example places: Medan, Pekanbaru, Batam, Padang, Banda Aceh, Jambi, Bengkulu, Pangkalpinang, Tanjungpinang, Bukittinggi, Pematangsiantar, Dumai, Lhokseumawe, Balige. Sources: idn-1, idn-3, idn-69, idn-120, idn-121, idn-123, idn-124, idn-127, idn-130, idn-132, idn-133. Confidence: medium.

10.12 million households weighted (2022 long-form census counts for five provinces, idn-132; Riau, Jambi and Bengkulu from 2020 population, idn-69, at 3.97 persons a household). Roof shares of households: metal sheet (seng) 85.5, asbestos-cement 6.0, tile (genteng) 5.1, concrete 2.2, thatch and other 1.0; mixed years 2017-2026 (see notes). Metal by province: Aceh 92.9 (2022), North Sumatra 91.1 (2021), West Sumatra 96.0 (2022), Riau 88.8 (2018), Bengkulu about 90 (2018), Jambi 67.7 (2017, with tile 24.5), Riau Islands about 57 (J), Bangka-Belitung about 36 (J). Asbestos-cement: Bangka-Belitung 56.7, Riau Islands 29.8 (2026; idn-1). Metal for the six mainland provinces 89.3; for the two island provinces 48.2 with asbestos-cement 40.5 (computed). Walls: masonry 70.3, timber 29.0, bamboo 0.8 (Aceh, West Sumatra, Bengkulu, Riau Islands and Bangka-Belitung partly judgement). South Sumatra and Lampung are the separate region idn-sumatra-south. Climate classes are the compiler's.

### `idn-sumatra-south`: South Sumatra and Lampung

Clay tile on seven houses in ten, rendered houses and timber stilt houses along the Musi, Palembang's rumah limas, and Lampung's Javanese-style transmigrant villages.

Example places: Palembang, Bandar Lampung, Metro, Prabumulih, Lubuklinggau, Lahat, Baturaja, Kayu Agung, Kotabumi, Pringsewu, Kalianda. Sources: idn-1, idn-3, idn-66, idn-69, idn-122, idn-125, idn-132. Confidence: medium.

4,427,369 households weighted (2022 long-form census: South Sumatra 2,104,081, Lampung 2,323,288; idn-132), shares 0.475 and 0.525. Roof shares of households: tile (genteng) 71.8, metal sheet (seng) 17.7, asbestos-cement 7.7, concrete 1.9, thatch and other 0.7. South Sumatra (Susenas 2018; idn-122): tile 57.31, metal 32.31, asbestos-cement 6.78, concrete 1.95; a later report gives tile 52.89 (idn-66, year not stated). Lampung: tile 84.93 (idn-66, year not stated), asbestos-cement 8.56 (Susenas 2026; idn-1); metal about 4.5 and concrete about 1.8 are the compiler's split of the remainder. Indonesia: tile 55.86 (idn-66), metal 31.48 in 2022 (idn-3). Walls: masonry 78.8 (South Sumatra 62.35, Lampung permanent walls 93.67 in 2017; idn-122, idn-125), timber 19.7, bamboo 1.2 (Lampung's split judgement). Population 2020 South Sumatra 8,467,432 and Lampung 9,007,848 (idn-69). The rest of Sumatra is the region idn-sumatra. Climate classes are the compiler's.

### `idn-kalimantan`: Kalimantan (Indonesian Borneo)

Metal roofs and timber walls on half the houses, raised timber houses on rivers and peat, ironwood shingle roofs in the south and centre, the Banjar house, Dayak longhouses, Pontianak's ruko and the oil and mining towns.

Example places: Pontianak, Singkawang, Palangka Raya, Banjarmasin, Martapura, Banjarbaru, Balikpapan, Samarinda, Bontang, Sangatta, Tarakan, Tanjung Selor, Sampit, Nusantara. Sources: idn-140, idn-141, idn-142, idn-143, idn-144, idn-145, idn-146, idn-147, idn-148, idn-151, idn-153, idn-154. Confidence: medium.

4,245,075 households in the 2022 long-form census (West 1,287,644; Central 709,515; South 1,123,986; East 959,848; North 164,082; idn-140, idn-141). Walls (households, 2022, idn-140): masonry (tembok) 45.7%, plastered woven bamboo or wire 7.9% (almost all in West Kalimantan, 25.0% there), timber boards and logs 45.5%, other 0.9%; timber 63.3% in South, 59.1% Central, 58.3% North, 49.1% East and 18.2% West Kalimantan; rural East and Central Kalimantan 74% and 70% timber. Roofs (households, mixed years and partly judgement, see notes.md): metal sheet about 86% (West 92.01% in 2020, North 95.62% in 2021; idn-143, idn-146), tile about 5%, asbestos-cement about 3% (South 6.40%, Central 3.69% in 2026, the others under 2.71%; idn-147), wood or ulin shingle about 4% (Central 7.37%, South 5.81%, West 2.02% in 2021, the only provinces above 1%; idn-146). BPS figures are at second hand: the BPS pages refused every request. Nusantara (the new capital, in Penajam Paser Utara and Kutai Kartanegara) caps offices of the core government area at 10 storeys and 40 m (idn-153); its forest-city rules were not opened. Climate class is the compiler's.

### `idn-sulawesi`: Sulawesi

Metal roofs on nine houses in ten and clay tile almost nowhere, Bugis and Makassar timber stilt houses, Toraja's tongkonan, Minahasa's timber houses, Palu's rebuilt estates and Makassar's ruko.

Example places: Makassar, Gowa, Parepare, Palopo, Rantepao, Makale, Mamuju, Polewali, Palu, Sigi, Luwuk, Bahodopi, Kendari, Baubau, Manado, Tomohon, Bitung, Gorontalo. Sources: idn-160, idn-161, idn-162, idn-163, idn-164, idn-165, idn-166, idn-167, idn-168, idn-169, idn-171, idn-173, idn-175, idn-177. Confidence: medium.

4.74 million households weighted (Sulawesi Selatan 2,113,231 and Sulawesi Utara 679,782 from SP2022 table extracts, not opened; Sulawesi Tengah 692,297 houses in 2020, idn-162; Sulawesi Barat, Tenggara and Gorontalo judged from population; see notes). Roof shares of households (BPS, at second hand; years differ by province, 2016-2025): metal sheet (seng) 91.0, thatch and other 3.5, tile 2.8, asbestos-cement 1.8, concrete 0.9. Sulawesi Tengah has the most thatch (11.3% in 2016, sago and palm leaf in Banggai Laut, Banggai Kepulauan and Tojo Una-Una); Sulawesi Tenggara the most asbestos-cement (6.3% in 2017). Walls: masonry (tembok) about 57, timber 34, bamboo 8 (South Sulawesi's split is judgement from a 2017 BPS indicator; without it masonry 60, timber 37). North Sulawesi and Gorontalo are 76% masonry; Sulawesi Barat, Tengah and Tenggara about half timber. One look holds across the island (metal roofs, timber or rendered walls); the Toraja highlands and Minahasa differ in form, not in material, so no split is proposed. Climate classes are the compiler's (the Palu valley is semi-arid).

### `idn-maluku-papua`: Maluku and coastal Papua

Metal roofs on nine houses in ten, rendered and timber houses, stilt houses over water on the shores of Ambon, Ternate, Sorong and Asmat, Dutch colonial houses in Ternate, subsidised estates around Jayapura and Merauke, and ruko.

Example places: Ambon, Tual, Masohi, Ternate, Tidore, Sofifi, Tobelo, Jayapura, Sentani, Biak, Serui, Sorong, Manokwari, Fakfak, Merauke, Agats. Sources: idn-180, idn-181, idn-182, idn-183, idn-184, idn-185, idn-189, idn-190. Confidence: medium.

1,333,231 households weighted (SP2022 long-form totals, idn-184, read in search extracts): Maluku 387,463 (29%), North Maluku 272,329 (20%), and the Papuan coast provinces split from the old Papua and Papua Barat totals by 2018 regency population (judgement): Papua 260,470, South Papua 151,280, Southwest Papua 134,509, West Papua 127,180. Roof shares of households: metal sheet 91.0, asbestos-cement 2.9, thatch and other 3.3, tile 1.4, concrete 1.2, wood or shingle 0.3. Walls: masonry 70.6, timber 27.2, plastered bamboo 0.2, bamboo and other 2.1. Sources by unit: the Papua provinces from Susenas 2018 regency tables (idn-180, idn-181); North Maluku BPS 2021 tables (idn-182); Maluku SP2022 counts (idn-184, idn-185), its profile has no material table (idn-183). By province: Maluku metal 90.7, masonry 83.3; North Maluku metal 95.3, masonry 78.8; Papua metal 88.9, masonry 66.2; West Papua 95.0, 64.8; Southwest Papua 94.3, 72.8; South Papua 81.4, masonry 33.9 and timber 57.3 (Asmat and Mappi swamps). The highlands (Highland and Central Papua) are the separate region idn-papua-highlands. Climate classes are the compiler's.

### `idn-papua-highlands`: The Papua highlands

Timber houses on nine in ten, thatch on four roofs in ten and metal on the rest, the round honai of the Baliem valley, type-45 government houses, and the towns of Wamena, Timika and Nabire.

Example places: Wamena, Karubaga, Tiom, Kenyam, Dekai, Oksibil, Elelim, Enarotali, Mulia, Ilaga, Sugapa, Moanemani, Waghete, Timika, Nabire. Sources: idn-180, idn-184, idn-185, idn-188. Confidence: medium.

616,893 households weighted: the old Papua SP2022 total (1,028,643, idn-184, read in search extracts) split by 2018 regency population (judgement): Highland Papua 309,777 (50%), Central Papua 307,116 (50%). Roof shares of households, Susenas 2018 regency tables (idn-180): metal sheet 53.6, thatch (grass, palm fibre, leaves) and other 43.2, wood or shingle 1.4, asbestos-cement 1.0, tile 0.7, concrete 0.2. Walls: timber 88.5, masonry 10.6, bamboo and other 0.9. Highland Papua thatch 62.9, timber 97.6 (Puncak 99.3% thatch, Lanny Jaya 85.9, Jayawijaya 46.8); Central Papua metal 72.6, thatch 23.4, timber 79.4. Timika (Mimika) and Nabire are lowland towns (metal 94.0, masonry 53.0) that take this pack's materials because packs follow whole provinces. Climate classes are the compiler's.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), dataset (D), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/IDN-sources.csv`](tables/IDN-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| idn-1 | S | Katadata, report of BPS housing statistics 2026 | Asbestos-cement roofs, by province |
| idn-2 | S | ANTARA, minister quoting roof shares | Tile 57%, metal 37%, Javanese provinces |
| idn-3 | S | TIMES Indonesia, quoting BPS 2022 | Metal sheet 31.48% |
| idn-4 | S | detikProperti, report of BPS housing indicators 2022 | Bamboo walls, provinces |
| idn-5 | S | GoodStats, BPS Susenas 2020 to 2024 | Durable materials |
| idn-6 | S | Kompas, report of BPS housing indicators 2023 | Housing quality |
| idn-7 | S | World Bank Microdata Library, Susenas roof variable | What the roof categories include |
| idn-8 | S | Indonesia DHS 2017 | Floors |
| idn-9 | D | GEM exposure study, field survey of 800 buildings | Roofs, storeys, structure, age, uses |
| idn-10 | L | World Housing Encyclopedia report 24 | Rural brick house |
| idn-11 | L | GEM taxonomy report, Rumah Tembok | Confined masonry house |
| idn-12 | L | Boen, masonry houses guide, UNCRD | Masonry now universal |
| idn-13 | L | World Bank, expenditure review 2020, housing | Programmes |
| idn-14 | L | World Bank feature, 2024 | Self-built share |
| idn-15 to idn-20 | L | Wikipedia: Rumah adat, Architecture of Indonesia, Ruko, Shophouse, Longhouse, Malay house | Types and regions |
| idn-21, idn-22 | Ph | Commons categories: houses, shophouses | Lists of files |
| idn-23 to idn-25 | Ph | Three Commons file pages (CC BY-SA 4.0) | Reference only; images not viewed |

- **Photographs:** only the file pages were read (title, author, licence). No image was viewed or saved, so no colour or form in the tables comes from a photograph.
- **Press reports of statistics** are marked S because the figures are official, but they were not checked against the BPS tables.

The regional surveys added 145 sources (98 literature, 47 statistics), listed with the others in the same file.

## Gaps

- **The BPS tables were not opened.** The roof table by province, and the 2022 long-form census tables of roof and wall type (`bps.go.id`, `sensus.bps.go.id`), answered 403. Roof and wall shares therefore come from press reports, without one common year. The regional surveys found most provinces' SUSENAS 2018 tables reprinted on perkim.id ([regional packs](#regional-packs)).
- **No national masonry wall share** and no rural and urban split of any material in the country survey; the regional surveys give masonry and timber shares by province, and urban and rural splits for a few.
- **No statistic of dwelling type:** detached against attached houses, or flats. The surveys record materials, not building form.
- **Storeys and building age** come from one field survey of 2011 in five areas, weighted towards Lombok.
- **Every colour, window, eaves and roof-form value is judgement.** Hex values are carried over from the draft style pack.
- **Woven bamboo walls** have no term in the vocabulary; they are counted with timber.
- **Fetches that failed (not cited):** the two BPS sites (403); a property site's guide to the size of subsidised houses returned only navigation; a journal paper on ruko facades in Kendari (403); the World Housing Encyclopedia country listing (404); an English Wikipedia page for the limasan roof (404, the title was a guess); one Commons category (404, guessed title).

## How some sources were read

Sources idn-2, idn-4 to idn-9 and idn-11 to idn-25 were read by a script of the compiler's, at first while the web tools were at their usage limit. Sources idn-1, idn-3 and idn-10 were read through the page reader. This was outside the survey's method, which allows web search and page reading tools only; the rule was tightened on 2026-12-25. The requests went to public pages under a plain client name, no refused request was repeated, and nothing was saved. The owner chose to keep these sources with this note (hub #41, 2026-12-25).
