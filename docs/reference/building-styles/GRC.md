# Greece (GRC): ordinary building styles

Greece counted 4,285,084 buildings in its 2021 Buildings Census, and that census is unusually useful for this survey: it records the frame material, the kind of roof and its covering, the number of floors, whether the building stands on pilotis, its use, its age and how many dwellings it holds. The ordinary Greek building is low and rendered. Half of all buildings have a ground floor only and a third have two storeys. Six in ten have a reinforced-concrete frame; the rest are brick, block or stone. Just over half have a tiled pitched roof and just under four in ten a flat terrace. Seven in ten residential buildings hold a single dwelling. The apartment building (polykatoikia) dominates the cities and holds 45% of dwellings, but it is only one building in eight, and most apartment buildings are small: three to five flats on three floors. The census says nothing about colour, windows or balconies, and no photograph could be viewed, so those remain unknown here.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). Two regions: `grc-south-aegean` (GR-L, the Cyclades and the Dodecanese; added 28 December 2026 at the owner's request, hub #41) and `grc-country` for the rest of the country.

Data: [`tables/GRC-regions.csv`](tables/GRC-regions.csv), [`tables/GRC-classes.csv`](tables/GRC-classes.csv), [`tables/GRC-sources.csv`](tables/GRC-sources.csv). Source ids such as `grc-6` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

The South Aegean has been split off as `grc-south-aegean` (below). Further splits would start from these differences:

- **Northern Greece** (Macedonia, Thrace and Epirus in the census's grouping): tiled roofs on 69% of buildings and terraces on 19%, against 52% and 39% for the country; brick or block frames on 28% (grc-6).
- **The Aegean islands, above all the Cyclades:** whitewashed stone houses with flat roofs, small windows and blue joinery (grc-15). The South Aegean held 5.4% of the country's buildings in 2011 (grc-7).
- **Epirus and the Mani:** exposed stone. Zagori houses have walls up to a metre thick and roofs of stone tiles (grc-18); the Mani has dry-stone limestone houses and towers, protected since 1978 (grc-19).
- **Attica:** 19.1% of the country's buildings in 2011 (grc-7), and the home of the large polykatoikia.
- **Corfu and the old towns of Crete and Rhodes:** tall, closely packed houses in ochre, pink and cream with iron or timber balconies (grc-15).

## National statistics

All from the 2021 Buildings Census (grc-2 to grc-6) unless marked. Shares are of all buildings.

| Storeys (ground floor counted) | Buildings | Share |
|---|---:|---:|
| 1 | 2,143,666 | 50.0% |
| 2 | 1,408,395 | 32.9% |
| 3 | 413,619 | 9.7% |
| 4 | 145,217 | 3.4% |
| 5 | 76,238 | 1.8% |
| 6 | 56,113 | 1.3% |
| 7 or more | 38,736 | 0.9% |

- **Pilotis:** 177,529 buildings (4.1%) stand on an open ground floor. They are counted above with the open floor as a storey. Among buildings with three or more floors above ground level they are 119,001 of 316,304 (38%).
- **Not in the table:** 3,100 buildings wholly below ground.

| Frame material | Share | Roof | Share |
|---|---:|---|---:|
| Concrete | 60.6% | Terrace (flat) | 38.8% |
| Brick or concrete block | 19.2% | Pitched, tiles | 51.5% |
| Stone | 17.0% | Pitched, sheets | 9.6% |
| Metal | 1.3% | Pitched, other | 0.1% |
| Wood | 0.5% | | |
| Other | 1.5% | | |

- **Touching a neighbour:** 1,479,857 buildings (34.5%).
- **Use:** dwellings only 69.7%; mixed use 8.2% (mostly dwellings with a shop); shop or office 3.4%; hotel or tourist lodging 1.3%; factory or workshop 1.0%; other uses 14.0%; churches, schools and the rest make up the remainder.
- **Dwellings per residential building** (3,286,768 buildings): one 69.1%, two 15.3%, three to five 9.6%, six to nine 3.1%, ten to nineteen 2.2%, twenty or more 0.5%.
- **Period:** before 1946 10.5%; 1946 to 1980 46.0%; 1981 to 2000 30.1%; after 2000 13.5%.
- **Dwellings, 2011 census (grc-8):** 38.6% in buildings of one dwelling, 16.5% of two, 44.7% of more.
- **Main material by use, 2011 (grc-7):** concrete for 61.5% of dwellings, 65.9% of shops and offices, 83.8% of hotels and 49.5% of factories and workshops.

## `grc-country`: the classes

- **`detached_house`**
  - **Form:** one or two storeys. The concrete-frame house is built frame first, then brick or block infill and three coats of render; bars are left standing so that a floor can be added later (grc-16).
  - **Roof:** tile is commoner than terrace for the country and far commoner in the north (grc-6). The table's 0.60 tile against 0.36 terrace for houses is derived, not counted.
  - **Walls:** render over concrete frame, brick, block or stone. Exposed stone in the mountain villages (grc-17, grc-18, grc-19); whitewash in the islands (grc-15).
  - **Eras:** three quarters of the stock predates the first insulation rules of 1980 according to the typology (grc-12); the census gives 56.5% of buildings before 1981 (grc-5).
- **`terrace_row`**
  - Greece has few planned terraces. The row here is the house built wall to wall on a town or village street; a third of all buildings touch a neighbour (grc-6).
  - Old-town houses of three or four floors on Hydra, Corfu, Chania and Rhodes are described in grc-15.
- **`apartment`**
  - **The polykatoikia:** a reinforced-concrete frame with shear walls and a small lift core, usually four to five storeys; the open or shop ground floor is its weak point in earthquakes (grc-13).
  - **History:** the horizontal-property law and the first building regulation date from 1929; bays could project 1.4 m until 1937, then 0.4 m; height followed street width, to 26 m; from the 1950s landowners gave plots to builders in exchange for flats (grc-14).
  - **Size:** most are small. 62% of apartment buildings hold three to five dwellings; only 18% hold ten or more (grc-4).
  - **Pilotis:** see the statistics above. The typology lists a floor over pilotis as a standard element (grc-12).
- **`shop_commercial`**
  - 177,633 shop or office buildings and 64,814 hotels and tourist lodgings (grc-3), mostly concrete-framed (grc-7). Shops also fill the ground floors of mixed-use buildings.
  - Nothing was found on their form or colours.
- **`office`**
  - Counted with shops. Curtain walls appeared on Athens office buildings about 1958 to 1961 (grc-14). Tall buildings are rare: 0.9% of buildings have seven storeys or more (grc-2).
- **`industrial`**
  - 45,493 factory and workshop buildings (grc-3). Half were concrete-framed in 2011 (grc-7); metal frames are 1.3% of all buildings (grc-6). The steel shed is therefore the minority.
- **`rural_farm`**
  - Only the traditional stone house is described: living floor above a store or stable (grc-15, grc-17). Farm buildings are hidden in the census's "other use" (14.0%).

## `grc-south-aegean`: the South Aegean islands

The ISO unit GR-L, the Cyclades and the Dodecanese: 235,705 buildings, 5.5% of Greece. The census's regional rows show a different building stock from the rest of the country (ELSTAT 2021, tables 1, 2, 4, 6 and 9; rows "ΠΕΡΙΦΕΡΕΙΑ ΝΟΤΙΟΥ ΑΙΓΑΙΟΥ" and "ΣΥΝΟΛΟ ΧΩΡΑΣ"):

| Share of all buildings | GR-L | Greece |
|---|---:|---:|
| Flat terrace roof | 86.8% | 38.8% |
| Tiled pitched roof | 8.3% | 51.5% |
| Sheet roof | 4.4% | 9.6% |
| Stone frame | 27.5% | 17.0% |
| Brick or block frame | 9.4% | 19.2% |
| One storey | 53.8% | 50.0% |
| Two storeys | 38.3% | 32.9% |
| Four storeys or more | 1.2% | 7.4% |
| Hotels and tourist lodgings | 6.6% | 1.5% |
| Religious buildings | 2.7% | 1.2% |
| Built before 1946 | 18.3% | 10.5% |

**Cyclades and Dodecanese.** They are kept as one region:
- **Flat roofs:** on 93.5% of buildings in the Cyclades and 79.1% in the Dodecanese (81.6% leaving out Symi, Chalki and Kastellorizo).
- **The tiled-roof towns:** Symi (77.6% tiled), Chalki (89.3%) and Kastellorizo (99.1%) hold only 1.7% of the region's buildings. Andros (24.8%) and Kea-Kythnos (17.0%) are the tiled corners of the Cyclades.
- **Colour is where the two groups differ:**
  - **Cyclades:** the 1989 presidential decree for the traditional settlements requires white limewash (a slight blue tint allowed), timber joinery, at most two storeys and 7.5 m, and limits balconies (grc-30). It does not set the colour of doors and shutters.
  - **Dodecanese:** no such rule was found. Symi and Kastellorizo are colour-washed neoclassical towns (grc-33, grc-34, grc-35).
  - **In the pack:** white for about 70% of walls, with stone, ochre, cream and terracotta for the rest.

**The pack's looks.**
- **Houses:** whitewashed cubic houses and village rows with blue, green, oxblood, natural-wood or turquoise joinery. The joinery colours rest on one travel source (grc-37) and are judgement.
- **Stone:** stone houses and field houses, from the 27.5% stone frames.
- **Dodecanese:** colour-washed houses and island neoclassical houses, plus the tiled minority.
- **Larger buildings:** small white three-storey blocks, white shops and rooms-to-let.
- **Churches:** whitewashed churches and chapels under blue or white domes. The Greece pack's church became the mainland Byzantine look at the same time.

**Not known.** These are judgement, not evidence:
- the share of each look within a class;
- the split between detached houses and rows;
- shutter and balcony shares;
- every colour.

No source on the materials of Rhodes Old Town or Lindos was opened. Colours were then checked against 40 Commons photographs of Naxos, Santorini, Symi and Lindos ([photos/GRC-SA.md](photos/GRC-SA.md)); Rhodes town, Kos and Mykonos were not covered. Survey notes, with the full census extraction, were written by a software agent and checked by the compiler.

## Sources

Opened on 25 December 2026. Kinds: statistics (S), literature (L), photograph (Ph). Full titles, URLs and licences are in [`tables/GRC-sources.csv`](tables/GRC-sources.csv).

| Id | Kind | Source | Used for |
|---|---|---|---|
| grc-1 | S | ELSTAT, 2021 Buildings Census, index of tables | Finding the tables |
| grc-2 | S | ELSTAT 2021, table 1 | Storeys, pilotis |
| grc-3 | S | ELSTAT 2021, table 2 | Use |
| grc-4 | S | ELSTAT 2021, table 4 | Dwellings per building |
| grc-5 | S | ELSTAT 2021, table 6 | Period of construction |
| grc-6 | S | ELSTAT 2021, table 9 | Frame, roof, adjoining |
| grc-7 | S | ELSTAT, 2011 Buildings Census leaflet | Regions, material by use |
| grc-8 | S | ELSTAT, 2011 census release on dwellings | Dwellings by kind of building |
| grc-9 | S | ELSTAT, leaflet on the 2011 censuses | Background |
| grc-10 | S | ELSTAT, 2021 Buildings Census page | What was recorded |
| grc-11 | L | EPISCOPE, Greece country page | Typology, climate zones |
| grc-12 | L | NOA, TABULA scientific report | Age bands, constructions |
| grc-13 | L | World Housing Encyclopedia, report 15 | Concrete-frame apartment building |
| grc-14 | L | Wikipedia, Modern architecture in Athens | History of the polykatoikia |
| grc-15 | L | Elxis, traditional building styles | Traditional types |
| grc-16 | L | Elxis, how houses are built | Frame, infill, starter bars |
| grc-17 | L | Greeka, Epirus architecture | Stone houses |
| grc-18 | L | Wikipedia, Zagori | Stone walls and roofs |
| grc-19 | L | Wikipedia, Mani Peninsula | Tower houses |
| grc-20 | S | Eurostat, Housing in Europe 2025 | EU context only |
| grc-21 to grc-28 | Ph | Wikimedia Commons: three category pages and five photograph pages (Athens, Mani, Desfina, Steiri, Mykonos) | Reference; pages read, images not viewed |

## Gaps

- **Colours, windows, balconies, shutters, eaves, storey heights and footprints are all empty.** No source gives them, and the photograph pages could be read only as text (description, author, licence). The pack's palettes are therefore still judgement.
- **Roof and material by class are derived.** The census tables that cross use with roof, material and storeys (tables 3, 10, 12 and 13) and period with storeys (7, 11) were over the fetch size limit. The 2021 booklet of results was also too large. They would settle the house and apartment rows.
- **Detached against attached** is a derived split; **hip against gable** is judgement.
- **The 2011 leaflet's charts** (grc-7) lost their labels in extraction; only the figures stated in its text are used.
- **Shops, offices, industry and farms:** counts only. No typology of non-residential buildings was found.
- **Regions:** only northern Greece was read from the regional rows. Islands, Attica and Crete were not.
- **Refused or failed:** Domus (403) and Bloomberg (403) on the polykatoikia; Greek Reporter (403) on the Eurostat flat share; a university repository copy of a paper on house extensions (empty page); Wikipedia pages guessed for "Housing in Greece" and "Cycladic architecture" (404); a page on building rules for small settlements (404). Rules for the protected Cycladic settlements (decrees of 1978 and 1989) were not found in a readable form.
- **Köppen classes** are the compiler's, not from a source.
