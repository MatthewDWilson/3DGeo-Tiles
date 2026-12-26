# China (CHN): regional building styles

**Status:** desk research by a software agent, 27 December 2026. A person has not checked it. It refines the country survey `CHN.md` (one region, `chn-country`) into seven regions. Method and vocabulary: [README](README.md). Data: `CHN-regions.csv`, `CHN-classes.csv`, `CHN-sources.csv`. Source ids such as [chn-9] refer to the sources file; chn-1 to chn-31 are the country survey's, chn-32 to chn-43 are new.

## Summary

China's ordinary buildings are brick everywhere, but the regions differ in how many storeys the village house has, how much earth and timber is left, and how tall the cities are. The 2010 census long-form tables by province [chn-1][chn-5], read again for this survey, split the country cleanly. In the north, north-east and north-west, 56–66% of households lived on one floor and two- or three-storey buildings were rare (3–12%). In the Yangtze basin and on the south coast, the two- or three-storey house leads (42% and 33%) and only about 31–33% lived on one floor. The north-east keeps the most brick-and-timber housing (42%) and the most seven- to nine-storey blocks (15%). The south-west and north-west keep the most earth, timber and other structures (19% and 16%). The south coast has the most reinforced concrete (34%) and the tallest cities outside Beijing and Shanghai. Tibet is small but looks different from all of them: flat-roofed, whitewashed stone and earth houses, nearly all built since 2000. Finishes, roofs, colours and windows are still counted by no source, and no photograph was viewed, so those cells stay empty.

## Regions

| Region | Units (ISO 3166-2) | Why it is one region | Confidence |
|---|---|---|---|
| `chn-north-east` | CN-LN, CN-JL, CN-HL | Single-storey brick-and-timber village houses (56.4% one storey, 42.2% brick-and-timber); almost no two- or three-storey buildings (3.1%); the most seven- to nine-storey city blocks (14.8%) | medium |
| `chn-north` | CN-BJ, CN-TJ, CN-HE, CN-SX, CN-NM, CN-SD, CN-HA | Single-storey brick courtyard houses (65.8% one storey; 76.0% in Hebei); flat roofs favoured on the dry plain; Beijing and Tianjin the urban exceptions | medium |
| `chn-north-west` | CN-SN, CN-GS, CN-QH, CN-NX, CN-XJ | Single-storey houses (63.1%), much earth (other structures 15.8%), a young stock (41.3% built 2000–2010), loess cave dwellings | low |
| `chn-yangtze` | CN-SH, CN-JS, CN-ZJ, CN-AH, CN-JX, CN-HB, CN-HN | Two- and three-storey brick-concrete village houses lead (41.8%); white walls, grey tile and fire gables in the old towns | medium |
| `chn-south-coast` | CN-FJ, CN-GD, CN-GX, CN-HI, CN-HK, CN-MO | Most reinforced concrete (33.6%), tall cities (16.2% at seven storeys or more), two- and three-storey houses, arcades, urban villages, Hong Kong and Macao towers | medium |
| `chn-south-west` | CN-CQ, CN-SC, CN-GZ, CN-YN | Most earth, timber and other structures (18.8%; Yunnan 32.4%); timber stilt houses; Chongqing's towers | low |
| `chn-tibet` | CN-XZ | Flat-roofed whitewashed stone and earth houses with black window frames; 79.6% of housing built 2000–2010 | low |

33 first-level units are covered, each once. Taiwan (CN-TW in ISO 3166-2) is left out: it has its own pack, `twn-country`. Codes are the letter codes in force since 2017 [chn-43].

How the regions were decided:

- **The starting split held, with one change.** Tibet was taken out of `chn-south-west` into its own region, `chn-tibet`. Its roofs are flat, its walls stone and earth under whitewash, and its windows framed in black [chn-35][chn-36]; the Sichuan basin and the Yunnan–Guizhou plateau have pitched tile roofs and timber [chn-33][chn-38]. That is the kind of street-level difference the method splits on. Tibet holds only 0.2% of households, so the region is small.
- **Storeys separate north from south.** One-storey share of households, 2010: Hebei 76.0%, Shandong 72.5%, Gansu 72.0%, Inner Mongolia 69.0%, Xinjiang 64.5%, Shanxi 64.4%, Heilongjiang 63.2%, Henan 61.2%; against Zhejiang 16.4%, Shanghai 14.4%, Fujian 21.1%, Guangdong 27.6%, Jiangxi 28.8%, Hubei 31.1%. Two or three storeys: Zhejiang 50.1%, Jiangxi 49.3%, Hunan 45.4%, Fujian 45.0% [chn-1].
- **Structure separates the north-east and the west.** Brick-and-timber: Heilongjiang 48.7%, Shandong 48.7%, Jilin 47.5%, Hebei 46.6%. Other structures (earth, bamboo, timber): Yunnan 32.4%, Tibet 24.5%, Gansu 21.2%, Qinghai 18.8%, Sichuan 16.0%, Shaanxi 15.3% [chn-1].
- **Units that sit between regions:**
  - Henan is the least northern unit of `chn-north` (23.8% two or three storeys, 51.2% brick-concrete) but 61.2% of its households live on one floor.
  - Anhui (46.0% one storey) is the most northern unit of `chn-yangtze`; its south is the home of the Huizhou style.
  - Guangxi (46.7% one storey) and above all Hainan (63.9% one storey, 40.9% brick-and-timber) are less urban than Guangdong and Fujian. No source shows a different look, so they stay in `chn-south-coast`; Hainan may need its own region later.
  - Qinghai's pastoral Tibetan areas, and the Tibetan prefectures of western Sichuan, Gansu and north-west Yunnan, look like `chn-tibet` but hold few of their units' buildings (method question 7).
- **Hong Kong and Macao** are part of `chn-south-coast` by the starting split. They are outside the national census and are tower cities unlike the rest of the region; a later split may be needed.

## Regional statistics

Family households, 2010 census long form (10% sample), by region, summed from the province rows of [chn-1] and [chn-5]. Hong Kong and Macao are not in these tables. Read through the page reader on 2026-12-27; the national row matches the country page exactly.

| Region | Households (sample) | 1 storey | 2–3 | 4–6 | 7–9 | 10+ | Steel/RC | Mixed | Brick-timber | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `chn-north-east` | 3,486,591 | 56.4% | 3.1% | 23.0% | 14.8% | 2.7% | 23.6% | 29.7% | 42.2% | 4.5% |
| `chn-north` | 10,452,426 | 65.8% | 11.0% | 18.3% | 2.5% | 2.5% | 18.5% | 37.9% | 39.8% | 3.8% |
| `chn-north-west` | 2,744,656 | 63.1% | 11.8% | 19.6% | 3.8% | 1.7% | 19.6% | 33.6% | 31.0% | 15.8% |
| `chn-yangtze` | 11,369,500 | 31.0% | 41.8% | 20.4% | 4.1% | 2.7% | 23.5% | 48.3% | 25.4% | 2.8% |
| `chn-south-coast` | 5,312,711 | 32.5% | 33.3% | 18.0% | 11.7% | 4.5% | 33.6% | 44.6% | 17.0% | 4.8% |
| `chn-south-west` | 5,837,476 | 46.3% | 31.6% | 11.7% | 7.5% | 2.8% | 20.2% | 35.1% | 25.8% | 18.8% |
| `chn-tibet` | 67,612 | 53.9% | 41.4% | 4.4% | 0.2% | 0.1% | 20.2% | 14.5% | 40.8% | 24.5% |
| China | 39,270,972 | 47.3% | 25.4% | 18.4% | 6.1% | 2.8% | 22.8% | 40.3% | 30.1% | 6.8% |

Households by period the housing was built, 2010 [chn-5].

| Region | Before 1949 | 1949–1979 | 1980s | 1990s | 2000–2010 |
|---|---:|---:|---:|---:|---:|
| `chn-north-east` | 0.4% | 12.7% | 25.7% | 31.9% | 29.3% |
| `chn-north` | 0.8% | 10.6% | 23.3% | 34.0% | 31.3% |
| `chn-north-west` | 0.5% | 8.4% | 17.6% | 32.2% | 41.3% |
| `chn-yangtze` | 1.5% | 8.7% | 20.3% | 34.8% | 34.7% |
| `chn-south-coast` | 1.7% | 10.5% | 17.3% | 33.1% | 37.4% |
| `chn-south-west` | 1.9% | 13.9% | 20.0% | 30.0% | 34.3% |
| `chn-tibet` | 0.6% | 2.0% | 3.9% | 13.8% | 79.6% |

Farm housing by structure at the end of 2016, agricultural census [chn-9]: brick-concrete, brick or stone with timber, reinforced concrete, bamboo-grass-adobe, other. East 57.9 / 25.1 / 15.7 / 0.9 / 0.5%; centre 65.3 / 18.9 / 13.5 / 1.5 / 0.8%; west 50.6 / 30.9 / 9.5 / 5.9 / 3.1%; north-east 47.8 / 42.5 / 5.3 / 3.6 / 0.9%. Only `chn-north-east` matches a census region exactly; `chn-north-west` and `chn-south-west` lie wholly in the west; the others mix two regions, and their wall cells use the compiler's mean or the larger part (each row's note says which).

## chn-north-east: Liaoning, Jilin, Heilongjiang

- **Houses:** single-storey, south-facing brick houses with kang heating. In Heilongjiang villages the plan grew from about 40 m² (1950s) to 70 m² (1970s) and over 100 m² (about 2010); walls went from reed-and-clay adobe to red brick from the 1970s, 0.42–0.50 m thick; roofs from reed or straw to tile, then cement tile, galvanised iron and coated-steel sheet from the 1980s and 1990s; windows are large, timber (once often painted blue) and later plastic-steel [chn-37]. Farm housing is 42.5% brick or stone with timber, the most of any region, and only 5.3% reinforced concrete [chn-9].
- **Apartments:** 14.8% of households lived in seven- to nine-storey buildings, five times the national share; 23.0% in four to six [chn-1].
- **Industry:** red is the commonest coated-steel roof colour in Heilongjiang [chn-16].
- **Differs from the country picture:** more one-storey houses, steel-sheet roofs on houses, more mid-rise blocks, almost no two- or three-storey houses.

## chn-north: Beijing, Tianjin, Hebei, Shanxi, Inner Mongolia, Shandong, Henan

- **Houses:** the single-storey brick courtyard house. 65.8% of households lived on one floor in 2010 [chn-1]. Flat roofs and single storeys suit the dry plain [chn-33]; the Beijing courtyard house has grey-brick single-storey ranges round a yard [chn-20]. No source gives the share of flat against pitched roofs.
- **Structure:** brick-and-timber 39.8% and mixed 37.9% of households; Shanxi and Inner Mongolia also have 12–14% other structures [chn-1]. Shanxi's loess caves are described under `chn-north-west` [chn-21].
- **Cities:** Beijing had 22.9% of its households at ten storeys or more and Tianjin 44.9% at four to six; elsewhere 15–23% lived at four to six storeys [chn-1].
- **Industry:** blue coated-steel roofs are most extensive in Shandong and Henan, red in Hebei and Inner Mongolia [chn-16].
- **Differs from the country picture:** the most single-storey houses, flat roofs (by literature), fewer reinforced-concrete buildings (18.5%).

## chn-north-west: Shaanxi, Gansu, Qinghai, Ningxia, Xinjiang

- **Houses:** single storey (63.1%). Other structures — earth above all — are 15.8% of households, 21.2% in Gansu [chn-1]; bamboo, grass and adobe are 5.9% of western farm housing against 0.9% in the east [chn-9]. Flat roofs suit the arid climate [chn-33]. Cave dwellings of the loess plateau housed 30 to 40 million people in the early 2000s [chn-21].
- **Young stock:** 41.3% of households lived in housing built 2000–2010; Xinjiang 52.8%, Qinghai 49.8%, Ningxia 48.5% [chn-5].
- **Shaanxi** has more two- and three-storey buildings (19.8%) and brick-concrete (48.5%) than its neighbours [chn-1].
- **Gap:** no description of Xinjiang's houses could be opened (several pages refused the request); the region rests on the census.

## chn-yangtze: Shanghai, Jiangsu, Zhejiang, Anhui, Jiangxi, Hubei, Hunan

- **Houses:** the two- and three-storey brick-concrete village house (41.8% of households; Zhejiang 50.1%, Jiangxi 49.3%, Hunan 45.4%) [chn-1]. Roofs are pitched against heavy rain [chn-33].
- **Old look:** white walls, grey brick and black tile, closed outer walls round small courtyards, and stepped fire gables rising above the gable roofs, at home in southern Anhui [chn-32]. Shanghai's lane houses of two or three storeys in exposed brick are a remnant [chn-22]. Its share of today's stock is not known.
- **Cities:** Shanghai had 41.6% of households at four to six storeys and 13.5% at ten or more, and the largest pre-1949 share in the country (4.2%); Zhejiang has the next (3.2%) [chn-1][chn-5].
- **Industry:** blue coated-steel roofs are most extensive in Jiangsu [chn-16].
- **Differs from the country picture:** two- and three-storey houses instead of one; brick-concrete more than brick-and-timber (48.3% against 25.4%); white walls and fire gables in the old towns.

## chn-south-coast: Fujian, Guangdong, Guangxi, Hainan, Hong Kong, Macao

- **Houses:** two- and three-storey village houses lead in Fujian (45.0%) and Guangdong (29.2%); Guangxi and Hainan have more single-storey houses (46.7% and 63.9%) [chn-1]. Lingnan houses use green (blue-grey) brick and pale colours, with curved 'wok-ear' fire gables on traditional houses [chn-34]. Rammed-earth tulou survive in Fujian and Guangdong [chn-23].
- **Structure:** the most reinforced concrete of any region, 33.6% of households (Fujian 39.1%, Guangdong 38.5%, Hainan 38.8%) [chn-1].
- **Rows and shops:** arcaded shop-houses (qilou) of two to four storeys from the 1920s and 1930s [chn-25]; Hong Kong tong lau, shops below and homes above, mostly from the first half of the 20th century [chn-34][chn-39]; urban-village rental blocks of three to five storeys or more, building cover above 70%, in Guangzhou, Shenzhen and Xiamen [chn-19].
- **Cities:** 16.2% of mainland households at seven storeys or more, 23.3% in Guangdong [chn-1].
- **Hong Kong:** in 2016, 29.1% of people lived in public rental housing, 15.8% in subsidised ownership and 53.2% in private permanent housing; about half live in public or subsidised tower blocks; village housing covers 44% of residential land but holds about 7% of people [chn-39]. About 868,700 public rental units, 456,700 subsidised sale flats and 1.66 million private units [chn-40]. Village houses are at most three storeys, 8.23 m high and 65.03 m² roofed over [chn-41]; about 43,000 had been built under the Small House Policy by October 2020 [chn-42].
- **Macao:** no figure could be read (the pages found refused the request or were unreadable).
- **Differs from the country picture:** concrete frames, more mid- and high-rise blocks, arcades, urban villages, Hong Kong's towers and three-storey village houses.

## chn-south-west: Chongqing, Sichuan, Guizhou, Yunnan

- **Houses:** single storey leads (46.3%) but two or three storeys are common (31.6%) [chn-1]. Other structures — earth, timber, bamboo — are 18.8% of households, 32.4% in Yunnan [chn-1]. In south-east Guizhou the Miao village house is a timber stilt house of three storeys on steep slopes, jointed in fir without nails, with livestock below, the family on the middle floor, storage above, and a bench-railed balcony [chn-38]. Its share of the stock is not known.
- **Chongqing:** 14.4% of households at seven to nine storeys and 9.7% at ten or more in 2010 [chn-1]; over 60% of urban households had a lift in 2020 [chn-12].
- **Differs from the country picture:** more earth and timber, stilt houses, a tall mountain city.

## chn-tibet: Tibet

- **Houses:** one storey (53.9%) or two or three (41.4%) [chn-1]. In Lhasa the typical house has two storeys, stone ground-floor walls over 1 m thick tapering upwards, upper floors often of mud brick, a flat roof of beaten clay, whitewashed fronts with thick black frames round doors and windows, small slate canopies over them, and a courtyard [chn-36]. Flat roofs cover the central and western plateau; the wetter east has sloping roofs of slate, shingle or tile; houses reach three storeys in farming areas and one in herding areas; windows are small; concrete has been used since about 1980 [chn-35].
- **Structure:** brick-or-stone-and-timber 40.8%, other 24.5%, reinforced concrete 20.2% [chn-1]; the classes file reads the first as stone and the second as earth.
- **New stock:** 79.6% of households lived in housing built 2000–2010, far more than any other region [chn-5]. What those new houses look like is not described in any source opened.
- **Differs from the country picture:** flat roofs, stone and earth walls, white walls with black window frames, very few blocks (4.7% of households at four storeys or more).

## Limits and open questions

- **Households, not buildings:** the census counts family households by the building they live in. A six-storey block with 30 households weighs thirty times a house. Shares of buildings would favour houses much more.
- **All households, not villages:** the village table by province (9-1c) could not be read through the page reader (the numbers it returned did not match the storey totals), so the house rows use all households of the region, which mixes cities in. The eras are all households too.
- **2010, not 2020:** the 2020 census tables are published as images and were not read. The stock has changed much since, above all in cities and in Tibet.
- **Wall cells are structure, not finish,** and for three regions they are a mean of two agricultural-census regions.
- **No roof form, roof material, colour or window** rests on any count; no photograph was viewed. Flat roofs in the north, north-west and Tibet and pitched roofs in the south are literature, not shares.
- **Hong Kong** figures are people and units, not buildings; **Macao** has none.
- **Pages that failed** (not cited): the Hong Kong Housing in Figures PDF and a Mexican-hosted paper on northern courtyard types (unreadable binary), a Macao report and a Tsinghua paper on North China Plain housing (403), Archnet's record of Kashgar housing (429), and a magazine article on Kashgar (403). None was retried.
- **Open questions:** does Hainan need its own region; should Hong Kong and Macao be split from the mainland coast; should the loess belt (northern Shaanxi, Shanxi, eastern Gansu, Ningxia) become a region of its own, cutting units (method question 7); how much of the north's single-storey stock has flat roofs.
