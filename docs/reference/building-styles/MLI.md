# Mali (MLI): ordinary building styles

Mali's ordinary building is a one-storey earth house in a family compound. In the 2009 census two households in three lived behind banco (earth) walls (66.9%), and 45% under a flat earth roof, against 31% under sheet metal, 10.5% under thatch and 5% under a concrete slab. Half of all households (52.2%) lived in a concession, rooms of several households round a shared yard; 28.8% in a simple single house, 10.1% in a hut, 2.7% in a villa and 2.0% in an apartment building. The towns are another country: urban walls are cement (dur) for 47% and banco for 27%, and urban roofs are sheet metal for 61% and concrete for 18%; in Bamako 70% of households are under sheet and 26% under a slab. Those shares are statistics. Roof forms, every colour and every window are not: no photograph could be viewed for this page, and the cells for them are empty.

**Status:** desk research by a software agent, 26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MLI-regions.csv`](tables/MLI-regions.csv), [`tables/MLI-classes.csv`](tables/MLI-classes.csv), [`tables/MLI-sources.csv`](tables/MLI-sources.csv). Source ids such as `mli-1` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why it is one region | Built sites | Confidence |
|---|---|---|---|---|
| `mli-country`: Mali | whole country | A country-level survey: one row per class for the whole country. | none | medium |

The survey is at country level only. The parts that differ most, from the census and the descriptions opened:

- **Bamako:** 1.8 million people in 2009 and 4.2 million in 2022 (mli-11). Cement walls for 61% of households, sheet roofs for 70% and slabs for 26% (mli-1). The only towers (mli-11).
- **The inland delta and river towns** (Djenné, Mopti, Ségou): flat-roofed two-storey earth town houses round a small court, with buttressed facades and palm-stick toron (mli-12, mli-10).
- **The Dogon country:** villages of close-packed houses and granaries with pointed roofs on the Bandiagara escarpment (mli-13).
- **The south** (Sikasso, Kayes): sheet roofs on banco walls; in a precarious quarter of Sikasso 52% of houses were banco and over 96% under corrugated sheet (mli-9). The Saharan north was not looked at.

Climate classes (`BWh`, `BSh`, `Aw`) are the compiler's, not from a source.

## National statistics

Households by type of building and wall material, census of April 2009 (mli-1, table H-8):

| Type | Households | Share | Banco walls | Cement (dur) | Semi-dur | Survey class |
|---|---:|---:|---:|---:|---:|---|
| Concession of several dwellings | 1,229,967 | 52.2% | 71.5% | 15.2% | 10.8% | `terrace_row` |
| Simple single house | 677,148 | 28.8% | 80.7% | 9.6% | 7.0% | `detached_house` |
| Hut (case) | 236,945 | 10.1% | 57.2% | – | 0.5% | `detached_house` |
| Villa | 62,708 | 2.7% | 3.2% | 89.3% | 5.2% | `detached_house` |
| Apartment building | 47,861 | 2.0% | 19.6% | 65.5% | 11.7% | `apartment` |
| Tent | 23,685 | 1.0% | – | – | – | – |
| Other, shack, not stated | 76,979 | 3.3% | | | | – |
| **All** | **2,355,293** | **100%** | **66.9%** | **14.5%** | **8.1%** | |

Huts are 38.5% wood or straw. Roof material by area (mli-1, table H-9; shares of households):

| Roof | Mali | Urban | Rural | Bamako |
|---|---:|---:|---:|---:|
| Banco (flat earth) | 45.2% | 14.3% | 54.0% | 0.4% |
| Sheet metal (with or without ceiling) | 30.7% | 60.9% | 22.2% | 69.7% |
| Thatch | 10.5% | 1.5% | 13.0% | 0.1% |
| Concrete | 5.0% | 17.6% | 1.5% | 26.4% |
| Tile | 1.2% | 0.6% | 1.4% | 0.2% |
| Other, not stated | 7.3% | 5.1% | 7.9% | 3.2% |

- **Walls by area:** urban dur 46.9%, semi-dur 20.6%, banco 26.9%; rural banco 78.2%; Bamako dur 60.6%, semi-dur 22.9%, banco 13.4% (H-9).
- **Banco walls go with earth roofs:** of the 1.58 million banco-walled households, 1.02 million had a banco roof and 0.34 million sheet; slabs sit almost only on cement walls (H-9).
- **Later figures:** a farm survey of 2017-18 (unweighted case counts) gives banco walls for 73.8% and banco roofs for 43.0% against 41.3% of a class read as sheet (mli-2, mli-3). The 2022 census habitat report exists but was over the fetch size limit.
- **How the tables are used:** `detached_house` takes the walls of its three types and the national roofs; `terrace_row` the concession walls and the national roofs; `apartment` the apartment-building walls and the roofs of urban cement-walled households; `rural_farm` the rural shares. The census counts households, not buildings, so `stock_share` is empty. Earth roofs have no word in the vocabulary and are counted as `concrete_slab` (a flat terrace); wood and straw walls have none either and are left out.

## `mli-country`: the classes

- **`detached_house`**
  - Simple single houses, huts and villas: 41.5% of households (mli-1). Banco walls for 70%. One storey, earth towns apart.
  - The census and a 2001 report sort walls into banco, semi-dur (banco with a cement render and floor, mli-9) and dur (cement); in 1992 a square metre cost about 65,000, 85,000 and 120,000 FCFA in the three (mli-7).
  - Medium confidence for walls and type; roof forms and every colour are judgement.
- **`terrace_row`**
  - The concession is the commonest dwelling: 52.2% of households, 57.8% in Bamako (mli-1, H-10); a Bamako survey of 200 households found 58% (mli-8). In Sikasso the rooms line the yard as single rooms or two-room units (mli-9).
- **`apartment`**
  - 2.0% of households; one in five of those 'apartment buildings' has banco walls (mli-1), so many are low earth buildings rather than blocks. The state social housing programme had built 7,469 dwellings by 2015 (mli-6).
- **`shop_commercial`** and **`industrial`**
  - No description found. The exposure model counts about 0.1 million commercial buildings against 4.1 million residential (mli-4). Bamako's industrial area is in commune II (mli-11). Rows empty.
- **`office`**
  - The BCEAO tower, 20 storeys and neo-Sudanic, is Mali's tallest building; the ACI 2000 district and the Cité administrative (mli-11). The neo-Sudanese style of colonial public buildings (mli-10). Facades not described.
- **`rural_farm`**
  - Rural dwellings: banco walls 78.2%, banco roofs 54.0%, sheet 22.2%, thatch 13.0% (mli-1). Dogon granaries with pointed roofs and a men's shelter roofed in millet stalks (mli-13). Outbuildings are in no statistics.

## Sources

Opened on 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/MLI-sources.csv`](tables/MLI-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mli-1 | S | INSTAT, RGPH 2009, série Habitat | Types, walls, roofs: national, urban, rural, Bamako |
| mli-2, mli-3 | D | World Bank microdata, EAC-I 2017 | Walls and roofs of farm households (unweighted) |
| mli-4 | D | GEM exposure model, Mali | Building counts by use (modelled) |
| mli-5 | L | UN-Habitat country brief 2023 | Bamako population |
| mli-6 | L | World Bank housing finance note, 2015 | Social housing built; land titles |
| mli-7 | L | Istanbul+5 urban indicators report, Bamako, 2001 | Construction classes and costs |
| mli-8, mli-9 | S, L | Master's theses: Bamako commune V (2012); Sikasso (2006) | Local surveys of roofs, walls, types |
| mli-10 to mli-13 | L | Wikipedia: Sudano-Sahelian architecture, Bamako, Djenné, Dogon people | Earth building, towers, town houses, villages |
| mli-14 to mli-16 | Ph | Commons categories: Architecture of Mali, Buildings in Bamako, Dogon architecture | Where photographs were looked for |
| mli-17, mli-18 | Ph | Two Commons files (GMason; Toujours Passages) | Reference only |

- **Photographs:** two file pages were opened for their author and licence. The images could not be viewed, so nothing in the tables is read from them. None is copied. All texts are summarised in the compiler's words.

## Gaps

- **No colours, windows, eaves, storey heights or footprints.** No photograph could be viewed and no source gives them.
- **Roof forms are judgement:** the census gives the material only. Whether sheet roofs are single-pitch or gabled, and how many hide behind a parapet, is not known.
- **The statistics are from 2009.** The 2022 census habitat report could not be fetched (over the size limit); Bamako has more than doubled since.
- **No eras:** no source gives construction periods. **Shops, offices, industry and farm outbuildings:** almost no description.
- **Fetches that failed** (not cited): the 2022 census habitat report and the 2009 census habitat analysis (over the size limit); a Quebec geography journal paper on Bamako housing (bot check); IRD papers on Bamako (the server asks for a VPN); a journal article on Bamako (403); a CRS construction guide for Mali (404); an MIT page on Mali's settlements (404); the Timbuktu article (no description of houses).
