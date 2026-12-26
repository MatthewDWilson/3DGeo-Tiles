# Ethiopia (ETH): ordinary building styles

The ordinary Ethiopian building is a single-storey house of eucalyptus poles plastered with mud and straw (*chika*). Wood and mud was the wall of 73.9% of the 15.1 million housing units counted in 2007 (eth-1), and of 68.1% and 64.0% of the households sampled in 2015-16 and 2018-19 (eth-5, eth-3). The roof is what has changed: corrugated iron covered 38.3% of housing units in 2007 against 50.8% under thatch, and 63.7% and then 70.5% of the sampled households a decade later (eth-1, eth-6, eth-4). In towns the tin roof was already nine in ten in 2007. The north builds in stone, the pastoral east in poles, thatch and plastic sheet, the south in bamboo and thatch. Addis Ababa adds the government's concrete-frame condominium blocks and a growing number of towers. No statistic separates houses from rows or flats, counts storeys or dates buildings, and nothing was found on shops, offices or sheds as building types. Roof forms and every colour are the compiler's judgement.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/ETH-regions.csv`](tables/ETH-regions.csv), [`tables/ETH-classes.csv`](tables/ETH-classes.csv), [`tables/ETH-sources.csv`](tables/ETH-sources.csv). Source ids such as `eth-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `eth-country`: Ethiopia | whole country | This pass surveys the country as one region, for a country-wide style pack. | none | medium |

The parts that differ most (housing units, 2007 census; eth-1, shares computed by the compiler from the regional counts):

- **Tigray:** stone-and-mud walls on 67.0% of units and wood and mud on only 20.7%; flat wood-and-mud (earth) roofs on 34.5%, corrugated iron on 40.9%.
- **Afar and Somali:** wood-and-thatch or wood-only walls on 67.0% and 60.5%; thatch on 57.9% and 53.0% of roofs, and plastic sheet on 18.2% of Somali roofs. These are largely pastoral dwellings.
- **The south (SNNP):** wood and mud 65.7%, wood and thatch 25.0%, reed or bamboo 7.9%; thatch on 63.0% of roofs and bamboo or reed on 10.8%. Dorze houses are tall bamboo beehives (eth-12).
- **Amhara and Oromia:** the chika heartland, 85.5% and 87.5% wood and mud; roofs were about half thatch in 2007 (50.4% and 54.7%).
- **Addis Ababa:** 76.9% wood and mud, 13.0% plastered hollow block, 3.0% corrugated-iron walls, 2.5% stone and cement; 98.0% of roofs corrugated iron (eth-2).
- **Dire Dawa and Harar:** stone and block. In Dire Dawa stone and mud 17.5%, stone and cement 16.4%, plastered block 15.6%; Harar's old town has whitewashed or painted stone houses (eth-11).

Climate classes are the compiler's; no source opened states them.

## National statistics

Housing units by wall material, 2007 census (eth-1; 15,103,134 units, 2,897,017 urban):

| Wall | Urban | Rural | Total |
|---|---:|---:|---:|
| Wood and mud | 80.0% | 72.5% | 73.9% |
| Wood and thatch, or wood only | 2.2% | 15.5% | 13.0% |
| Stone and mud | 4.3% | 7.8% | 7.1% |
| Reed or bamboo | 0.3% | 3.0% | 2.5% |
| Hollow blocks, plastered | 5.5% | 0.1% | 1.2% |
| Stone and cement | 3.8% | 0.2% | 0.9% |
| Corrugated iron | 1.3% | 0.2% | 0.4% |
| Mud bricks | 1.0% | 0.1% | 0.3% |
| Hollow blocks, unplastered | 0.6% | 0.0% | 0.2% |
| Bricks | 0.6% | 0.0% | 0.1% |

Housing units by roof material, 2007 census (eth-1):

| Roof | Urban | Rural | Total |
|---|---:|---:|---:|
| Corrugated iron sheet | 90.8% | 25.8% | 38.3% |
| Thatch | 6.0% | 61.4% | 50.8% |
| Wood and mud | 1.4% | 5.8% | 5.0% |
| Bamboo or reed | 0.3% | 4.1% | 3.4% |
| Plastic sheet | 0.6% | 1.4% | 1.2% |
| Concrete or cement | 0.5% | 0.6% | 0.6% |

Households sampled by the Socioeconomic Survey (eth-3 to eth-6). These are counts of cases in the data files, not weighted estimates, and the samples are not designed like a census; read them as the direction of change.

| | 2015-16 (4,954 households) | 2018-19 (6,770 households) |
|---|---:|---:|
| Walls: wood and mud | 68.1% | 64.0% |
| Walls: stone and mud | 10.0% | 7.0% |
| Walls: blocks, plastered | 4.6% | 12.1% |
| Walls: stone and cement | 4.4% | 5.7% |
| Walls: wood and thatch, wood only, reed | 7.3% | 7.1% |
| Roof: corrugated iron sheet | 63.7% | 70.5% |
| Roof: thatch | 25.1% | 16.8% |
| Roof: wood and mud | 4.8% | 4.1% |
| Roof: concrete | 1.0% | 3.0% |
| Roof: plastic canvas | 1.9% | 4.4% |

- **Size and type (eth-1):** 53.1% of housing units had one room in 2007 and 29.2% two; the average was 1.8 rooms (2.1 in towns). Of 2.9 million urban units 97.0% were conventional, 2.6% improvised and 0.4% mobile.
- **Age (eth-2):** in Addis Ababa in 2007 half the units (49.9%) were 20 years old or more and 13.2% under five.
- **Animals (eth-1):** in 48.6% of rural units livestock spent the night in the room where people slept.

## `detached_house`

- **Chika house:** walls of wattle and daub, roof rafters of round eucalyptus under corrugated iron (eth-7). It is seven in ten dwellings in every source. The stock is predominantly single storey (eth-7).
- **Round house (tukul):** the round hut found throughout the country (eth-18); Addis Ababa itself began as round mud-and-straw huts under thatch (eth-9). Thatch still covered half of all units in 2007 and a quarter to a sixth of the later samples.
- **Stone house:** stone and mud is 7 to 10% nationally and two thirds of Tigray; the northern tradition is stone with timber (eth-10). A third of Tigray's roofs are flat, of wood and mud.
- **Block house:** plastered hollow block was 1.2% of units in 2007 (5.5% in towns, 13.0% in Addis Ababa) and 12.1% of the 2018-19 sample.

The table blends the three sources. Roof forms (gable 0.50, conical drawn as pyramid 0.24) and all colours are judgement; no photograph could be viewed.

## `terrace_row`

No source counts rows. The cells repeat the urban census shares (80.0% wood and mud, 90.8% corrugated iron). Kebele rental housing, the government-owned small dwellings of the inner cities, is old and built of mud, wood and salvaged materials; by UN-Habitat's definition 80% of Addis Ababa was slum in 2011, and 70% of that was government-owned rental housing (eth-7).

## `apartment`

The Integrated Housing Development Programme is the only apartment type with a source. Blocks have a reinforced-concrete frame, part precast, with masonry infill plastered on both faces and metal-framed single-glazed windows; unit types are mixed on each floor, and commercial units and communal buildings share the sites (eth-7). Blocks are of ground plus two to ground plus four floors (eth-8); eight-storey blocks were proposed (eth-7). 171,000 units stood by 2011 (eth-7) and nearly 400,000 after twelve years (eth-8), most in Addis Ababa: 69,921 were built in the regions before the programme stopped there, where the blocks were called an eyesore in low-rise towns (eth-7). Private apartment buildings, roofs and colours have no source.

## `shop_commercial`, `office`, `industrial`

- **Shops:** empty. The exposure model has 0.5 million commercial buildings (eth-16).
- **Offices:** empty. Three buildings pass 100 m: 209.3 m (49 floors above ground, 2022), 117.7 m and 103 m (eth-14, eth-15). Addis Ababa is described as in a boom of tall buildings and malls (eth-9); a typology of more than a million of its buildings exists but was not opened (eth-17).
- **Industry:** empty. Hawassa Industrial Park has 37 sheds, 22 of 11,000 m2 and 12 of 5,500 m2 (eth-13); the model has 0.2 million industrial buildings (eth-16).

## `rural_farm`

Rural houses stand for farm buildings: half of rural households kept animals in the room they slept in (eth-1), so a separate barn is not the rule. Rural walls in 2007 were 72.5% wood and mud, 15.5% wood and thatch, 7.8% stone and mud and 3.0% reed or bamboo; roofs 61.4% thatch and 25.8% corrugated iron. The roof cell is moved towards the later samples, which is judgement.

## Sources

24 sources: 6 statistics (two census volumes and four survey variable pages), 3 datasets, 10 literature, 5 photograph pages. Full list: [`tables/ETH-sources.csv`](tables/ETH-sources.csv).

| Ids | What |
|---|---|
| eth-1, eth-2 | 2007 census, national and Addis Ababa volumes, Central Statistical Agency |
| eth-3 to eth-6 | Socioeconomic Survey 2018-19 and 2015-16: wall and roof variables (case counts) |
| eth-7, eth-8 | UN-Habitat on the condominium programme; Wikipedia, Housing in Ethiopia |
| eth-9 to eth-14, eth-18 | Wikipedia: Addis Ababa, Architecture of Ethiopia, Harar, Dorze people, Hawassa Industrial Park, the bank headquarters, Tukul |
| eth-15 to eth-17, eth-19 | Skyscraper Center; Global Exposure Model (reference only); LSE Cities project page; census catalogue |
| eth-20 to eth-24 | Wikimedia Commons: three categories and two photograph pages (text only) |

## Gaps

- **The census is from 2007** and the later figures are unweighted sample counts. The health-survey report, which has weighted housing tables, was refused (403).
- **No photograph could be viewed.** Every colour, the roof forms, pitches, windows and eaves are judgement or empty.
- **Houses, rows and flats are not separated** by any source, and no source counts storeys or building age outside Addis Ababa.
- **Shops, offices, industry and farm outbuildings** have no descriptive source.
- **The UN-Habitat report's text layer** was partly unreadable; its tables and its licence line could not be read.
- **Refused or failed:** the DHS programme's report (403); the housing-finance yearbook page (403); UNIDO's industrial-park page (403); a Springer article on vernacular houses (503); a Delft thesis (over the size limit) and a British Academy paper (no readable text); Wikipedia pages for the tallest buildings and for the hidmo (404).
