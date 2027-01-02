# Türkiye (TUR): ordinary building styles

Türkiye has two building stocks that look nothing alike. By count, most buildings are low: 44% have one storey and 29% two, and half of the buildings standing in 2000 were load-bearing masonry of brick, concrete block, stone or adobe (tur-4, tur-5). By people, the country lives in flats: about 80% of urban households are in concrete-frame apartment blocks of three to seven storeys with hollow-brick infill, rendered, with balconies, and usually a tiled timber roof over the top slab (tur-8). The stock is young: among households that know the age of their building, half live in one built since 2001 (tur-1). Storeys, building age, structural system and wall material rest on the Building Census 2000, building permits and the 2021 household survey; roof forms, roof materials, the share of rendered walls, colours and every non-residential class are the compiler's judgement or are left empty.

**Status:** desk research by a software agent: the country on 25 December 2026, nine regions on 29 December 2026 ([regional packs](#regional-packs)). Not checked by a person. See the [method](README.md). The stock figures predate the earthquakes of February 2023.

Data: [`tables/TUR-regions.csv`](tables/TUR-regions.csv), [`tables/TUR-classes.csv`](tables/TUR-classes.csv), [`tables/TUR-sources.csv`](tables/TUR-sources.csv). Source ids such as `tur-4` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `tur-country`: Türkiye | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

Since 29 December 2026 every province has a regional pack ([below](#regional-packs)), and `tur-country` serves only builds that name it. In the country survey, the parts that differ most are set by the wall material of masonry buildings, mapped by province in tur-4:

- **Aegean, Marmara, western and central Black Sea:** brick.
- **Eastern Mediterranean and the south-east:** concrete block (briket), still preferred to brick there after 2000.
- **Central and eastern Anatolia:** stone; adobe in central Anatolia, where masonry is still built (Yozgat, Nevşehir, Kırşehir, Niğde).
- **Eastern and central Black Sea:** timber.
- **The largest cities:** tall buildings are confined to a few of them (tur-5).

Climate classes are the compiler's; no source opened states them.

## National statistics

Buildings, from the Building Census 2000 and occupancy permits 2001–2015 (tur-4):

| | Census 2000 | Permits 2001–2015 |
|---|---:|---:|
| Buildings | 7,838,675 | 1,221,607 |
| Dwellings per building | 2.4 | 5.1 |
| Residential | 86.0% | 85.7% |
| Load-bearing masonry | 51.2% | 5.7% |
| Frame (concrete, with a little steel and timber) | 48.5% | about 91% concrete |
| Prefabricated | 0.3% | 1.3% |

- **Age:** 3.27 million buildings from before 1980 (74% masonry), 4.50 million from 1980–2000 (37% masonry), 1.22 million permitted in 2001–2015 (tur-4).
- **Walls of masonry buildings, 2000:** brick 40%, concrete block 22%, stone 18%, adobe 14%. **Infill of framed buildings:** brick 79%, block 14% (tur-4). Across the whole stock about 65% of buildings have brick walls or infill (tur-5).
- **Storeys of buildings** (census 2000 with permits to 2018, 9.39 million buildings): one 44.4%, two 29.5%, three 5.9%; 78.9% are low-rise by the thesis's definition (tur-5).

Households, Survey on Building and Dwelling Characteristics 2021 (tur-1, cross-checked with tur-3):

| Storeys of the building | Households | Period built | Households |
|---|---:|---|---:|
| One | 11.7% | 1980 or earlier | 12.6% |
| Two | 17.3% | 1981–2000 | 30.9% |
| Five | 14.4% | 2001–2010 | 19.3% |
| Six | 13.0% | 2011–2021 | 28.1% |
| Ten or more | 9.5% | Not known | 9.1% |

- The other heights were shown only in charts that could not be read.
- Of households in buildings of three or more storeys, 53.6% have no lift.

## `detached_house`

- **Form:** one storey in most cases, by the building counts above. Traditional houses have a four-pitched roof with wide eaves (tur-12); rural masonry houses have tiles on timber or an earth roof on beams (tur-11). The roof-form shares are judgement.
- **Walls:** masonry of brick, concrete block, stone or adobe, by region as listed above, and concrete frames with brick infill in newer houses (tur-4). Adobe and timber all but stop after 1990 (tur-4). How many brick walls are left unrendered is not recorded; the table's 0.10 is judgement.
- **Timber:** the timber frame with infill (hımış) and lath-and-plaster (bağdadi) are the old town and village systems (tur-11, tur-12).
- **Eras:** 36% of buildings are from before 1980, 50% from 1980–2000, 14% from 2001–2015 (tur-4, all buildings).
- **Left empty:** windows, shutters, eaves, storey height and footprint.

## `terrace_row`

No statistics separate attached houses, and the row is empty. Two types are described: the old town house with a stone ground floor and a timber-framed upper floor that projects over the street (tur-12), and informal gecekondu quarters built by migrants since the 1950s, now being replaced by mass housing (tur-13). Istanbul's municipality is quoted as saying 60% of the city's dwellings are unlicensed (tur-11).

## `apartment`

- **The ordinary block:** a cast-in-place concrete frame of three to seven storeys, storey height 2.7 to 3.0 m with a taller ground floor of 3.5 to 4.5 m, plan about 12 by 18 m on its plot, hollow clay tile infill, large windows and cantilevered balconies, and a timber roof on rafters over the top slab (tur-8). Upper floors often overhang the ground floor, which is often open-fronted (tur-10).
- **Tunnel-form blocks:** shear-wall buildings cast in steel forms since about 1980, of four to six storeys or of ten to sixteen, with precast facade panels, about four flats a floor (tur-9, tur-10).
- **Mass housing:** TOKİ delivered more than 590,000 dwellings between 1984 and 2017 (tur-14), a few per cent of the stock.
- **Storeys and age:** see the household table; five and six storeys are the commonest heights after one and two.
- **Judgement:** hip against flat roofs, tile against other coverings, the share rendered, balconies on 0.8 of blocks, and colours. Mosaic-faced fronts have no vocabulary term.

## `shop_commercial`, `office`, `industrial`

- **Shops:** mostly the ground floor of apartment blocks (tur-8, tur-10). No source on shop buildings as such.
- **Offices:** nothing found.
- **Industry:** counts only. Non-residential buildings are 14% of the stock; prefabricated systems are rare and use light panels; industrial buildings and warehouses were 2.5 of the 32 million m² permitted in the third quarter of 2024 (tur-4, tur-7).
- The rows are empty and the pack's looks for these classes are judgement.

## `rural_farm`

Rural masonry is mostly stone, concrete block and adobe, where urban masonry is mostly brick (tur-4). Roofs are tile on timber or earth (tur-11). No source describes barns or sheds, so the shares in the row are judgement guided by the census wall materials. Earth roofs are entered as `concrete_slab` for want of a term.

## Regional packs

Nine packs covering all 81 provinces, surveyed on 29 December 2026 along the NUTS-1 regions: Istanbul alone, the two Marmara regions (TR2 and TR4) together, and the other seven as they are. Each regional survey summed TÜİK's 2021 Building and Dwelling Characteristics Survey province tables, read through the TÜİK data portal: households by the number of storeys of their building and by construction year, with the 2011 census table 6.23 as a cross-check. So the storeys and eras of the residential rows in [`tables/TUR-classes.csv`](tables/TUR-classes.csv) are statistics. Two limits: they count households, not buildings, so low houses weigh less than in a count of buildings; and they are not split by dwelling type, so every residential row of a region carries the same eras. **The split between houses and flats is part statistic, part judgement:** households in buildings of three or more storeys are counted, but the share of low houses that are detached rather than attached is judgement. No province table of structure, wall material or roof material exists on the portal, so every wall share, roof form, roof covering and colour is judgement guided by planning rules (Istanbul 2018, Bursa 2018, Konya 2026, the national zoning regulation), the Ministry of Environment's regional type-house books and studies of traditional houses. Measured colours were found only as RAL codes for Samsun's conservation zones. Flat earth roofs are recorded as `earth` and drawn as concrete slab in earth colours. The stock figures predate the February 2023 earthquakes.

The packs are generated from these tables: the house, flat and farm look weights follow each region's shares of concrete block, stone, adobe, brick and timber walls and of earth roofs, house and apartment storeys come from the storey tables, and the wall and roof palettes are the survey's colour lists. Each pack copies the `tur-country` looks under regional ids and adds the region's own looks. No colour has yet been checked against photographs.

| Region | Provinces | Why it is one region | Confidence |
|---|---|---|---|
| `tur-istanbul`: İstanbul | TR-34 | A city of rendered reinforced-concrete apartment blocks: in 2021, 54.9% of households lived in buildings of six or more storeys and only 5.8% in one or two (Türkiye 34.4% and 29.1%), with about 3.9 flats a building, hipped clay-tile roofs over the older blocks and flat roofs on towers, site estates and newer blocks; masonry and timber houses survive only in the historic peninsula, along the Bosphorus and in the rural north and west. | medium |
| `tur-marmara`: Marmara outside Istanbul: Thrace, the Marmara basin, Eskişehir and Bolu | TR-59, TR-22, TR-39, TR-10, TR-17, TR-16, TR-26, TR-11, TR-41, TR-54, TR-81, TR-14, TR-77 | Hipped Marseille-tile roofs over rendered concrete-frame blocks of three to five storeys with brick infill, lower than Istanbul's and Ankara's, beside two-storey towns and villages of timber-framed, brick, stone and adobe houses under clay tile. | medium |
| `tur-aegean`: Ege (Aegean) | TR-35, TR-09, TR-20, TR-48, TR-45, TR-03, TR-43, TR-64 | White and pastel rendered concrete-frame blocks, many with flat roofs, in İzmir and the coastal towns; whitewashed stone houses under red Marseille tile in Muğla and the Ionian villages, flat-roofed white cubes on the Bodrum peninsula; stone and rendered timber-frame houses under tile in the inland uplands of Afyon, Kütahya and Uşak. | medium |
| `tur-mediterranean`: Mediterranean (Akdeniz) | TR-07, TR-32, TR-15, TR-01, TR-33, TR-31, TR-46, TR-80 | Flat concrete roofs crowded with solar water heaters and tanks over rendered concrete-frame blocks in pale warm colours, with concrete-block (briket) rather than brick walls in the east, low-pitched tile roofs only on part of the stock, and in Hatay and Kahramanmaraş a large new stock of post-2023 disaster-housing blocks. | low |
| `tur-central-anatolia`: Central Anatolia (İç Anadolu: Ankara, Konya, Kayseri, Cappadocia, Sivas, Yozgat) | TR-06, TR-42, TR-70, TR-71, TR-68, TR-51, TR-50, TR-40, TR-38, TR-58, TR-66 | The plateau's low stock is stone (tuff in Cappadocia and Kayseri) and adobe masonry under flat earth roofs, now mostly re-roofed with low hipped tile or metal roofs, while Ankara and Kayseri live in the country's tallest apartment stock (59% of households in buildings of six storeys or more). | medium |
| `tur-west-black-sea`: Western and central Black Sea (TR8 Batı Karadeniz) | TR-67, TR-78, TR-74, TR-37, TR-18, TR-57, TR-55, TR-60, TR-19, TR-05 | Pitched, mostly hipped tiled roofs over rendered concrete-frame blocks that are lower than the national average, and older two-storey houses with a stone ground floor and a timber-framed upper floor (Safranbolu, Kastamonu, Amasya, Tokat), timber-clad on the coast (Bartın, Sinop) and adobe-filled inland (Çorum, Çankırı, Tokat). | medium |
| `tur-east-black-sea`: Doğu Karadeniz (eastern Black Sea) | TR-61, TR-52, TR-28, TR-53, TR-08, TR-29 | A steep wet coast where houses of two or three storeys stand scattered on tea and hazelnut slopes under wide-eaved hipped or gable roofs of corrugated sheet metal or tile, with stone ground floors and timber-framed (göz dolma) or rendered upper floors, while Trabzon's and Rize's tall rendered apartment blocks crowd the narrow coastal strip. | medium |
| `tur-east-anatolia`: Eastern Anatolia | TR-25, TR-24, TR-69, TR-04, TR-36, TR-76, TR-75, TR-44, TR-23, TR-12, TR-62, TR-65, TR-49, TR-13, TR-30 | A cold high plateau where most buildings are one- and two-storey load-bearing masonry of basalt or andesite rubble, adobe or concrete block, under flat earth roofs or the metal-sheet roofs that replace them, while the towns live in rendered concrete-frame blocks of three to seven storeys with pitched metal or tile roofs; Kars keeps a Russian-era grid of dressed-basalt buildings. | medium |
| `tur-southeast`: South-eastern Anatolia | TR-27, TR-02, TR-79, TR-63, TR-21, TR-47, TR-72, TR-73, TR-56 | Flat roofs (concrete, older ones of earth) over low houses of concrete block (briket) and local stone, with whole old towns in one stone: honey-yellow limestone in Mardin, cream limestone in Şanlıurfa and Gaziantep, black basalt in Diyarbakır, gypsum-plastered rubble in Siirt; the cities are rendered concrete-frame blocks. | low |

### `tur-istanbul`: İstanbul

The country's tallest stock: reinforced-concrete apartman blocks of five to eight storeys for nine households in ten, hipped tile roofs and flat terraces in nearly equal measure, gecekondu districts rebuilt as blocks, gated site estates, towers at Levent and Ataşehir, and the Ottoman timber houses of the Bosphorus and Fener-Balat.

Example places: Fatih, Beyoğlu, Kadıköy, Üsküdar, Bağcılar, Esenyurt, Ataşehir, Levent, Sarıyer, Balat, Silivri, Çatalca. Sources: tur-50, tur-51, tur-52, tur-53, tur-40, tur-41, tur-42, tur-43, tur-5, tur-48, tur-44. Confidence: medium.

Whole unit TR-34 (39 districts). About 1.16-1.2 million buildings and 4.5 million flats in the IMM inventory of 2019-2021 (tur-42, tur-43). Households in 2021 (4,755,086): by storeys of their building 1: 2.1%, 2: 3.7%, 3: 6.2%, 4: 10.2%, 5: 22.9%, 6+: 54.9%, mean 6.88 against 4.97 for Türkiye (tur-50; 2011 mean 5.65, tur-52); by construction year 10.4% to 1980, 36.8% 1981-2000, 45.7% since 2001, 7.1% unknown (tur-51). Building Census 2000 for 29 districts (724,609 buildings): 52.9% of 1-3 storeys, 43.9% of 4-7, 2.7% of 8-15; RC frame 74.4%, brick or block masonry 21.7% (tur-40). Buildings by period in 2019-2020: 22.6% before 1980, 47.6% 1980-2000, 29.8% after 2000, the last by difference from the total (tur-41, tur-42). 89.7% of buildings residential; brick infill in over 90% (tur-5). Roofs: 55% of the city's suitable rooftop potential is on pitched roofs and 45% on flat (tur-48), an area-weighted model, not a building count. Climate classes are the compiler's own; no source opened states them. The figures predate the 2023 earthquakes and the urban-transformation rebuilding since 2012 is not counted separately.

### `tur-marmara`: Marmara outside Istanbul: Thrace, the Marmara basin, Eskişehir and Bolu

Hipped tile roofs almost everywhere, apartment blocks lower than the national run (two to five storeys in Sakarya, Düzce and Bursa's districts), the industrial belt of Kocaeli and Sakarya rebuilt after 1999, and the stone-and-timber Ottoman village houses of Cumalıkızık and Bolu.

Example places: Bursa, Kocaeli (İzmit, Gölcük), Sakarya (Adapazarı), Tekirdağ (Çorlu, Çerkezköy), Balıkesir, Eskişehir, Edirne, Çanakkale, Bolu, Düzce, Yalova, Bilecik, Kırklareli, Cumalıkızık. Sources: tur-60, tur-61, tur-62, tur-63, tur-64, tur-65, tur-66, tur-67, tur-68, tur-69, tur-4, tur-5, tur-8. Confidence: medium.

Thirteen provinces, the TÜİK statistical regions TR2 (Batı Marmara) and TR4 (Doğu Marmara) exactly. 3,883,773 households in 2021, 15.3% of Türkiye's 25,329,833 (tur-60); 1,962,759 dwellings received occupancy permits in 2010-2025, 18.2% of the national 10,809,829 (tur-62). Households by storeys of their building: one 10.3%, two 17.7%, three 18.2%, four 17.1%, five 15.4%, six or more 21.3%, against 11.7/17.3/11.3/10.7/14.4/34.4% for Türkiye: blocks are lower than nationally, with Sakarya and Düzce mostly two and three storeys and Tekirdağ 43% six or more (tur-60). Building age is close to the national mix (tur-61). Residential buildings in Tekirdağ, Kocaeli, Yalova and Düzce are more than 75% reinforced-concrete frame; Edirne and Eskişehir keep much masonry; Bolu has the country's highest share of timber infill, 17% (tur-5, Building Census 2000). Istanbul (TR-34) is a separate region. Climate classes are the compiler's; no source opened states them. The 2023 earthquakes were outside this region; the 1999 İzmit and Düzce earthquakes were inside it.

### `tur-aegean`: Ege (Aegean)

İzmir's apartment blocks under flat terraces as often as tile, white flat-roofed cubes on the Bodrum peninsula, whitewashed stone villages under red tile (Şirince, Muğla), dark stone towns such as Kula, and low houses in the uplands of Afyon, Kütahya and Uşak.

Example places: İzmir, Manisa, Aydın, Denizli, Muğla, Bodrum, Kuşadası, Çeşme, Şirince, Birgi, Kula, Afyonkarahisar, Kütahya, Uşak. Sources: tur-94, tur-95, tur-96, tur-85, tur-87, tur-88, tur-89, tur-90, tur-80, tur-81, tur-86, tur-91, tur-92, tur-93, tur-4, tur-5. Confidence: medium.

Whole ISO units TR-35, TR-09, TR-20, TR-48, TR-45, TR-03, TR-43, TR-64: the eight provinces of the geographical Aegean region (NUTS-1 TR3). İzmir holds about 4 million people, a bit under 40% of the region (tur-85). Households 2021 (tur-94): 3,621,042 in the region; 35.5% in buildings of one or two storeys, 43.0% in three to five, 21.5% in six or more; mean 3.94 storeys (Türkiye 4.97); construction year known for 90.6%, of which 17.3% to 1980, 37.5% 1981-2000, 45.2% since 2001 (tur-95). Other statistics are second hand and cover İzmir (permitted buildings to 2018: 69% RC, about 30% masonry, RC 73% 1-3 storeys, 25.1% 4-8, about 2% 9+; tur-85) and Denizli city (census 2000: masonry 31%, RC 1-2 storeys 33%, 3-5 30%, 6+ 6%; tur-87); no province table of structure, wall or roof material was found on the TÜİK portal. About 72% of İzmir's suitable roof capacity is on flat roofs by a satellite study (tur-88), while Afyon, Kütahya and Uşak stand out for pitched roofs. Belts in words: coastal (İzmir, Aydın, Muğla) apartment-dominated towns, whitewash and holiday estates; Muğla's summer houses keep its buildings low (tur-5); inland uplands of low houses and masonry (Afyon has the country's highest masonry share among non-residential buildings, tur-5). Climate classes are the compiler's; no source opened states them. Stock figures predate any change since 2023.

### `tur-mediterranean`: Mediterranean (Akdeniz)

Flat roofs with solar water heaters on houses and blocks along the coast, Antalya's and Alanya's holiday blocks, Mersin's and Adana's tall briket-infill apartment blocks, Antakya's stone courtyard houses and the earthquake rebuilding of Hatay and Kahramanmaraş; tile roofs inland around the lakes.

Example places: Antalya, Alanya, Manavgat, Mersin, Tarsus, Adana, Osmaniye, Antakya, İskenderun, Kahramanmaraş, Isparta, Burdur. Sources: tur-109, tur-110, tur-100, tur-101, tur-102, tur-105, tur-4, tur-6. Confidence: low.

Whole ISO units; the eight provinces form the Akdeniz geographic region and the NUTS-1 region TR6. In 2021 the region's 3,231,267 households lived 40.6% in buildings of one or two storeys (Türkiye 29.1%), 30.2% in three to five and 29.2% in six or more; mean 4.63 storeys against 4.97 (tur-109). Households by construction year of their building: 11.7% to 1980, 30.8% 1981-2000, 47.2% since 2001, 10.4% unknown (tur-110); Antalya is youngest, Isparta and Burdur oldest. The address register of 2013 counts 2.00 million residential structures in the region, 12.3% of Türkiye's, and 86,050 seasonal (holiday) structures, 3.6% of all built structures against 2.9% nationally (tur-102). In the four eastern provinces (Adana, Hatay, Kahramanmaraş, Osmaniye) MAKS counts 1,244,199 buildings, 89.2% residential, and 2,544,739 dwellings in 2021, 2.29 a residential building (tur-100). The 2023 earthquakes left 25.4% of Hatay's and 20.6% of Kahramanmaraş's 2021 dwellings collapsed, for urgent demolition or heavily damaged (tur-100); 146,553 and 68,190 disaster dwellings had been allotted there by January 2026 (tur-101). Concrete block is the masonry and infill material of the eastern Mediterranean (tur-4). The lake district (Isparta, Burdur) and inland Kahramanmaraş have pitched tile roofs and an older stone, adobe and timber-frame tradition that may justify a separate region in a later pass. No province table of structure, wall or roof material was found on the TÜİK portal. Climate classes are the compiler's.

### `tur-central-anatolia`: Central Anatolia (İç Anadolu: Ankara, Konya, Kayseri, Cappadocia, Sivas, Yozgat)

Ankara's and Kayseri's tall apartment blocks (the highest mean storeys of any province), TOKİ estates, hipped tile and metal roofs, Kayseri's tuff, Cappadocia's cut-stone houses, and adobe and flat earth-roofed villages on the plateau.

Example places: Ankara, Konya, Kayseri, Sivas, Nevşehir, Ürgüp, Göreme, Aksaray, Niğde, Karaman, Kırıkkale, Kırşehir, Yozgat, Sille, Beypazarı, Divriği. Sources: tur-120, tur-121, tur-4, tur-5, tur-122, tur-123, tur-124, tur-126, tur-128. Confidence: medium.

Eleven provinces, exactly the statistical regions TR5 (Ankara, Konya, Karaman) and TR7 (Kırıkkale, Aksaray, Niğde, Nevşehir, Kırşehir, Kayseri, Sivas, Yozgat); Eskişehir and Çankırı, in the geographic İç Anadolu region, are not in it. 3,871,321 households in 2021, 15.3% of Türkiye's (tur-120). Households by storeys of their building: 1: 11.3%, 2: 11.7%, 3: 6.1%, 4: 7.1%, 5: 17.2%, 6+: 46.6%; mean storeys Kayseri 8.2 and Ankara 7.1, the two highest provinces, Yozgat 3.5 (tur-120). Residential load-bearing masonry exceeded 75% of residential buildings in Kırşehir, Konya, Nevşehir, Niğde, Aksaray and Yozgat in the 2000 census with later permits (tur-5); stone and adobe are the masonry materials (tur-4). Belts inside the region: tuff stone and rock-cut houses in Nevşehir, Kayseri, Niğde and Aksaray (Cappadocia); adobe and flat earth roofs on the Konya plain, Karaman, Kırşehir and Yozgat; stone with timber-framed adobe upper floors in Ankara, Kırıkkale and Sivas. Climate classes are the compiler's; no source opened states them.

### `tur-west-black-sea`: Western and central Black Sea (TR8 Batı Karadeniz)

Hipped tile and metal roofs, Safranbolu's and Amasya's Ottoman timber-frame houses, Kastamonu's timber villages, the coal towns of Zonguldak and Karabük, Samsun's blocks and the inland towns of Tokat and Çorum.

Example places: Samsun, Zonguldak, Karabük, Safranbolu, Bartın, Amasra, Kastamonu, Sinop, Amasya, Tokat, Çorum, Çankırı. Sources: tur-140, tur-141, tur-142, tur-4, tur-144, tur-147, tur-148, tur-151, tur-152, tur-155. Confidence: medium.

The ten provinces of NUTS-1 TR8 (Batı Karadeniz), whole units. 1,534,274 households in 2021, 6.06% of Türkiye (tur-140). Households by storeys of their building: one 10.1%, two 27.0%, three 14.0%, four 9.7%, five 11.9%, six or more 27.3%; average 4.15 storeys against 4.97 for Türkiye (tur-140). Construction year, known years only: 1980 or before 19.4%, 1981-2000 35.1%, 2001 or after 45.5%, against 13.8/34.0/52.2 for Türkiye (tur-141): an older and lower stock than the country's. Masonry walls are mostly brick here, with timber infill in the central Black Sea and adobe infill of frames in the central Black Sea and the north of central Anatolia (tur-4). Two sub-areas differ: the wet coast and Kastamonu-Bartın-Karabük (timber, wide eaves, timber cladding, more sheet roofs in villages) and the drier Yeşilırmak and inland provinces Amasya, Tokat, Çorum and Çankırı (adobe-filled frames, more one-storey houses: 15-17% of households). Çankırı is geographically central Anatolian but belongs to TR8 and its houses match Çorum's (tur-151). Climate classes are the compiler's; no source opened states them.

### `tur-east-black-sea`: Doğu Karadeniz (eastern Black Sea)

Steep wet coast: scattered houses on tea slopes with stone ground floors and timber above, wide eaves and metal roofs, serender granaries on posts, and Trabzon's and Rize's tall blocks crowded on the coast strip.

Example places: Trabzon, Rize, Ordu, Giresun, Artvin, Gümüşhane, Akçaabat, Of, Çayeli, Hopa, Ünye, Fatsa, Uzungöl. Sources: tur-160, tur-161, tur-162, tur-163, tur-164, tur-165, tur-166, tur-168, tur-171, tur-4. Confidence: medium.

Statistical region TR90: 912,552 households in 2021, 3.6% of Türkiye's 25,329,833 (tur-160). Households by storeys of their building: 1 storey 7.5%, 2 25.0%, 3 16.5%, 4 9.8%, 5 10.5%, 6+ 30.6% (Türkiye 11.7/17.3/11.3/10.7/14.4/34.4); Rize 43.2% and Trabzon 39.4% in 6+, Ordu 18.8% and Gümüşhane 19.6% (tur-160). Households by period, of those known: to 1980 0.218, 1981-2000 0.311, since 2001 0.471 (Türkiye 0.139/0.340/0.521; tur-161). Gümüşhane (TR-29) lies inland behind the coastal range and is drier; it shares the steep sheet-metal roofs (tur-165) but its villages lean to the eastern Anatolian stone house. Metal-sheet and tile roofs and timber-and-stone walls rest on the literature; no source counts them. Climate classes are the compiler's; no source opened states them.

### `tur-east-anatolia`: Eastern Anatolia

The cold high plateau: half the households in one- or two-storey houses, flat earth-roofed stone and adobe villages now re-roofed with metal sheet, Kars's Russian-era basalt, and Erzurum's, Van's, Malatya's and Elazığ's apartment blocks under metal roofs.

Example places: Erzurum, Van, Malatya, Elazığ, Erzincan, Kars, Ağrı, Muş, Bitlis, Bingöl, Iğdır, Hakkari, Tunceli, Ardahan, Bayburt, Erciş, Doğubayazıt. Sources: tur-197, tur-198, tur-199, tur-180, tur-5, tur-6, tur-181, tur-182, tur-183, tur-186, tur-187, tur-190, tur-192, tur-193, tur-195, tur-196. Confidence: medium.

Households 2021 (tur-197, tur-198): 1,528,230 in the 15 provinces; 51.3% live in buildings of one or two storeys against 29.1% nationally, mean storeys 3.56 against 4.97, one-storey shares from 16.7% (Malatya) to 62.6% (Ardahan); 62% of households with a known year live in buildings from 2001 or later (Türkiye 52%). In 2011 46.1% of households were in one-storey buildings (tur-199). The 15 provinces are TÜİK's NUTS-1 regions TRA (Kuzeydoğu Anadolu) and TRB (Ortadoğu Anadolu); 14 of them form the geographic Eastern Anatolia region of the statistics used here, and Bayburt (geographically Black Sea) is added by the brief. Address register 2013: 1,594,834 buildings in the geographic region, 9.8% of Türkiye's, 90.3% of them in the 'building' (dwelling) class and 8.4% workplaces (tur-180). Census 2000 with permits to 2018: 82.4% of buildings residential, 2.34 dwellings per residential building against 2.70 nationally, 234 m2 of floor per residential building; residential masonry above 75% in Ağrı, Kars, Van, Ardahan and Iğdır, Van only 12.7% concrete frame, and 78.5% of Van's buildings have hollow-concrete-block walls or infill (tur-5). Malatya and Elazığ sit lower and warmer (about 900-1,000 m, compiler's judgement) and look more like central Anatolia; most of Malatya's stock was destroyed or condemned in February 2023 (tur-6, tur-193) and is being rebuilt as tunnel-form blocks and village houses (tur-194). Climate classes: Kars Dfb (tur-196); the rest are the compiler's.

### `tur-southeast`: South-eastern Anatolia

Flat-roofed houses of briket and concrete, tall new blocks in Diyarbakır and Gaziantep, Mardin's honey-coloured limestone town, Diyarbakır's black basalt, the cream stone courtyard houses of Şanlıurfa and Gaziantep, and the 2023 earthquake zone.

Example places: Gaziantep, Şanlıurfa, Diyarbakır, Mardin, Midyat, Adıyaman, Batman, Siirt, Kilis, Harran, Nizip. Sources: tur-4, tur-200, tur-217, tur-218, tur-219, tur-201, tur-202, tur-206, tur-208, tur-209, tur-211, tur-213, tur-215. Confidence: low.

The nine provinces of the geographic South-eastern Anatolia region (NUTS-1 TRC). In 2021 Gaziantep, Adıyaman, Kilis, Şanlıurfa and Diyarbakır held 467,819 buildings with 1,124,587 independent units, 2.40 units a building (census 2000 plus occupancy permits 2001-2021, tur-200); Mardin, Batman, Şırnak and Siirt have no building count in any source opened. Masonry walls and the infill of frames are concrete block (briket) more often than brick here, in 2000 and still in 2001-2015 (tur-4). In 2021, 56.8% of the region's 1,992,288 households lived in buildings of three or more storeys and 34.1% in six or more (Türkiye 70.9% and 34.4%), and 66.4% of those with a known year in buildings from 2001 or later (tur-217, tur-218); 55.5% heated mainly with solid fuel, so most houses have stove chimneys (tur-219). Half of 1,445 Diyarbakır dwellings surveyed in 2006 had a flat roof with no roof structure over it (tur-213). Gaziantep, Adıyaman and Kilis lost a large part of their stock in the earthquakes of 6 February 2023 (tur-211, tur-212); the counts predate them. Climate classes are the compiler's; no source opened states them.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/TUR-sources.csv`](tables/TUR-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| tur-1 | S | TÜİK, Building and Dwelling Characteristics 2021 (bulletin text, reproduced) | Households by storeys and period |
| tur-2, tur-3 | L | TÜİK press notice; Hürriyet Daily News | Confirmation and cross-check |
| tur-4 | L | Ay and Eroğlu Azak 2021 | Census 2000 and permits: system, walls, age |
| tur-5 | L | Talas Soylu 2019 (thesis) | Census 2000 and permits: storeys |
| tur-6, tur-7 | L | Eroğlu Azak and Ay 2023; permit statistics in the press | Background; floor area by use |
| tur-8 to tur-10 | L | World Housing Encyclopedia reports 64 and 101, and a 2026 note | Apartment blocks |
| tur-11, tur-12 | L | Korkmaz and others 2010; Ministry of Culture and Tourism | Rural and traditional houses |
| tur-13 to tur-15 | L | Wikipedia: Gecekondu, TOKİ; Housing Europe | Informal and mass housing |
| tur-16 to tur-20 | Ph | Wikimedia Commons, two categories and three files | Where photographs are |

- **Statistics at second hand:** tur-4 and tur-5 are academic tabulations of TÜİK's census and permit data, and tur-1 is the bulletin's text on another site. TÜİK's own tables were not opened.
- **Photographs:** only the pages were read; the images could not be viewed, so nothing in the tables rests on a photograph, and none is copied.

The regional surveys added 132 sources (86 literature, 46 statistics), listed with the others in the same file.

## Gaps

- **Roofs:** no statistics on roof form or covering, nationally or (in the regional surveys) by province. A trade-association breakdown of roofing sales exists but the pages refused the fetch.
- **Render against bare brick or block,** and all colours: judgement.
- **Storeys three, four and seven to nine** of the 2021 survey were in charts only in the country survey; the regional surveys read the province tables (one to five storeys and six or more).
- **The census is from 2000.** Later buildings are known from permits, which leave out unlicensed building.
- **Houses against other low buildings** are not separated, so `stock_share` is empty.
- **Shops, offices, industry and farm buildings:** no description found.
- **Regions** are described in words only, from maps in tur-4.
- **Refused or failed fetches** (not cited): the DHS 2018 final report (403); three press pages on the roofing sector (403); a paper on the classification of rural houses (403); Habertürk's report of the 2021 survey (aborted); an OECD table of dwelling types (moved); a World Bank feature (404).
