# Malawi (MWI): ordinary building styles

Malawi's ordinary building is a one-storey house of red burnt brick or of sun-dried mud brick under corrugated iron sheets or grass thatch. The 2018 census counted 4.8 million housing units: 41% permanent (iron, tile or concrete roof on burnt-brick, concrete or stone walls), 23% semi-permanent and 36% traditional (thatch on mud walls). In a 2019-20 household sample, burnt brick is the wall of about two homes in three and sun-dried brick, rammed earth or mud of about one in three; iron sheets roof 55% and grass 44%. Twenty years earlier three roofs in four were thatched: the stock is moving from grass to iron and from mud brick to burnt brick, one house at a time. Flats, offices and factories are few and concentrated in Lilongwe and Blantyre. Material shares below rest on the census and the household survey; forms, colours and windows are the compiler's judgement, and no photograph could be viewed.

**Status:** desk research by a software agent, 25-26 December 2026. Not checked by a person. See the [method](README.md).

Data: [`tables/MWI-regions.csv`](tables/MWI-regions.csv), [`tables/MWI-classes.csv`](tables/MWI-classes.csv), [`tables/MWI-sources.csv`](tables/MWI-sources.csv). Source ids such as `mwi-3` refer to the last file and to the [sources](#sources) table.

## Region

| Region | Units | Why one region | Built sites | Confidence |
|---|---|---|---|---|
| `mwi-country`: Malawi | whole country | The same brick or mud-brick houses under iron or thatch occur everywhere; only their mix changes. | none | medium |

The survey is at country level. The parts that differ most:

- **The four cities** (Lilongwe, Blantyre, Mzuzu, Zomba): brick and iron, rented rooms, the only flats, offices and industrial estates. Blantyre city had 88% iron roofs when the country had 24% (mwi-5).
- **The Central Region:** the most traditional housing, 44% of units against 32% in the South and 20% in the North (mwi-1).
- **The North:** the most permanent housing, 54% of units (mwi-1).
- **Climate:** Lilongwe `Cwa`, Blantyre `Aw`, Mzuzu `Cwb` (mwi-10 to mwi-12).

## National statistics

Housing units by type, census 2018 (mwi-1):

| Type | Malawi | North | Centre | South |
|---|---:|---:|---:|---:|
| Permanent | 41.1% | 53.9% | 33.6% | 45.1% |
| Semi-permanent | 23.0% | 26.3% | 22.1% | 23.1% |
| Traditional | 35.9% | 19.8% | 44.3% | 31.8% |

Main materials, share of dwellings:

| Source | Iron sheets | Grass | Burnt brick | Unfired brick, earth, mud | Concrete |
|---|---:|---:|---:|---:|---:|
| IHS5 2019-20, unweighted sample of 11,434 (mwi-2 to mwi-4) | 55.3% | 44.4% | 63.5% | 31.9% | 3.7% |
| Earlier IHS, weighted (mwi-5) | 23.7% | 75.8% | 20-30% | about 70% | |
| – urban (mwi-5) | 81.9% | 16.8% | | | |

- **What agrees:** the census and the IHS5 sample both put permanent housing at 35-41% and traditional at 29-36%.
- **Caution:** the IHS5 figures are case counts, not population estimates; the earlier report gives burnt brick as both 20% and 30%.
- **Not counted anywhere read:** storeys, building age, plastered against bare brick, and non-residential buildings. The exposure model's 41% two-storey share (mwi-7) is modelled and is not used.

## `detached_house`

- **Burnt-brick house:** bare red brick fired in field clamps, under iron sheets; the urban standard and the goal of rural upgrading (mwi-6).
- **Mud-brick house:** sun-dried brick in mud mortar, often under thatch at first. Building usually starts this way; whoever can afford it replaces the thatch with iron and the sun-dried brick with burnt brick, in horizontal increments over years (mwi-6).
- **Size:** informal urban houses of about 6 m by 4 m, 2.4 m to the roof, limited by the roof timbers (mwi-6); in Blantyre's informal areas 57% were adobe, 39% burnt brick, 92% iron-roofed (mwi-6).
- **Plots:** high-density areas 200-1,000 m², traditional housing areas 250-450 m², low-density areas 2,000-4,000 m² (mwi-6).

## `terrace_row`

- **Rented rooms:** 11.5% of housing units are rented (mwi-1); renting is commonest among the urban poor (mwi-6). Rows of rooms under one iron roof are the compiler's reading of that market; nothing counts them.

## `apartment`

- Rare. Lilongwe's Area 17 is mostly flats (mwi-10); the housing profile mentions rental apartments only at the top of the market (mwi-6). Nothing describes their form.

## `shop_commercial`

- The 2015 planning act requires six floors in the business districts of the four cities, but most new buildings there do not comply and single-storey shops line central roads (mwi-9).

## `office`

- Mid-rise commercial zoning in Lilongwe's Areas 13, 16 and 19 (mwi-10). No storey counts of existing offices were found.

## `industrial`

- Blantyre has eight designated industrial sites; Makata and Limbe are the heavy ones (mwi-11). Industrial buildings are under 1% of the exposure model (mwi-7, mwi-8).

## `rural_farm`

- Rural dwellings carry the traditional housing: thatch and mud brick. Tobacco barns, granaries and kraals are not described by any source opened.

## Sources

Opened on 25 and 26 December 2026. Kinds: statistics (S), literature (L), dataset (D), photograph (Ph). Full titles, URLs and licences are in [`tables/MWI-sources.csv`](tables/MWI-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| mwi-1 | S | NSO, 2018 census main report | Housing unit types by region, households, tenure, rooms |
| mwi-2 to mwi-4 | S | NSO, IHS5 2019-20 data dictionary (FAO catalogue) | Construction type, walls, roofs (sample counts) |
| mwi-5 | S | NSO, earlier IHS report, chapter 7 | Roof and wall shares, urban and rural, by district |
| mwi-6 | L | UN-Habitat, Malawi urban housing sector profile, 2010 | Definitions, incremental building, sizes, Blantyre materials, plots |
| mwi-7, mwi-8 | D | GEM global exposure model, Malawi | Building counts by class and use |
| mwi-9 | L | The Nation, 2018 | Six-floor rule and single-storey buildings in city centres |
| mwi-10 to mwi-12 | L | Wikipedia: Lilongwe, Blantyre, Mzuzu | Planning areas, industry, climate |
| mwi-13, mwi-14 | Ph | Wikimedia Commons: houses and huts in Malawi | Titles only |

- **Photographs:** none was viewed; only category pages' file titles were read. **Texts:** all are summarised in the compiler's words.

## Gaps

- **Weighted 2019-20 material shares** were not found; the IHS5 report itself was not opened, and the census main report has no wall or roof table.
- **Refused or failed:** the building-classification survey of 2017 in central and southern Malawi (Kloukinas and others): repository, publisher and journal pages refused (403) or were unavailable (503), not retried; a Lund thesis on tobacco farming opened but its text could not be decoded; the GFDRR report on Malawi's built environment (403); a news article on a Blantyre bank head office (404).
- **Judgement throughout:** roof forms and pitches, all colours, windows, bare against plastered brick, every row, flat, shop, office and industrial weight. Storeys and building age are not counted; `eras` is empty.
- **Vocabulary:** sun-dried brick, rammed earth and mud are all `adobe`; open-sided tobacco barns and round granaries have no form.
