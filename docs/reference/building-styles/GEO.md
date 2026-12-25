# Georgia (GEO): ordinary building styles

In Georgia 58% of households live in an individual house and 42% in a flat, and the split follows town and village almost exactly: 94% of village households have a house, 70% of town households a flat. Houses are of brick, block or stone, with a few per cent of timber; flats are mostly in Soviet blocks of concrete panels, large block and brick. Two thirds of all dwellings were finished between 1951 and 1990 and only a few per cent since 2005, although Tbilisi has grown by a fifth in ten years. Roofs, in a national household sample, are of metal sheet for half of households and of fibre-cement sheet for more than a third; clay tile is rare. These figures count households, not buildings: no count of buildings by type was found, and nothing records roof form, wall finish or colour. No photograph could be viewed.

**Status:** desk research by a software agent, 25 December 2026. Not checked by a person. See the [method](README.md). The survey is at country level: one region, `geo-country`.

Data: [`tables/GEO-regions.csv`](tables/GEO-regions.csv), [`tables/GEO-classes.csv`](tables/GEO-classes.csv), [`tables/GEO-sources.csv`](tables/GEO-sources.csv). Source ids such as `geo-1` refer to the last file and to the [sources](#sources) table.

## Where the country differs most

Georgia is surveyed as one region. Abkhazia and South Ossetia are outside the statistics (geo-4). A later split would start from these differences:

- **Tbilisi:** 1,331,485 people in 2024, a third of the country and 20.1% more than in 2014 (geo-5). 78% of households lived in blocks of more than ten flats in 2013, against 53% in other towns (geo-7). The centre is 19th-century, with carved wooden balconies and Art Nouveau streets; Saburtalo, Dighomi and Gldani are mass-built Soviet districts; towers and residents' own "kamikaze loggias" came after 1991 (geo-9, geo-13, geo-14, geo-15).
- **Western Georgia (Imereti, Samegrelo, Guria, lower Racha):** the oda, a timber house raised on stone or timber supports, or with a stone ground floor, with wide carved balconies (geo-11, geo-12).
- **Adjara and Batumi:** two-storey houses of stone and timber (geo-11, geo-12); hotel and apartment towers in Batumi since 2010 (geo-16).
- **Kartli and Kakheti:** hall houses with carved timber pillars, some once earth-roofed (geo-11, geo-12).
- **The highlands and the southern plateau:** tower houses in Svaneti (geo-20); stone and semi-underground houses in Samtskhe-Javakheti, now used as stores beside standard houses of the Soviet decades (geo-10).

## National statistics

Households by dwelling, Geostat's household energy survey of 2022 (geo-1), in per cent:

| | All | Towns | Villages |
|---|---:|---:|---:|
| Individual house | 58.0 | 30.4 | 94.1 |
| Apartment | 41.9 | 69.5 | 5.8 |
| Outer walls: concrete slabs | 30.1 | 48.9 | 5.7 |
| Outer walls: brick, hollow brick, block, stone | 63.7 | 47.7 | 84.6 |
| Outer walls: wood | 2.0 | 0.5 | 3.9 |
| Outer walls: mixed materials | 3.1 | 1.2 | 5.5 |
| Outer walls: earth, adobe; other; unknown | 1.2 | 1.7 | 0.3 |
| Completed to 1950 | 12.1 | 13.4 | 10.6 |
| Completed 1951 to 1990 | 65.1 | 62.6 | 68.3 |
| Completed 1991 to 2005 | 6.3 | 4.4 | 9.0 |
| Completed 2006 and after | 4.0 | 3.0 | 5.3 |
| Year unknown | 12.4 | 16.6 | 6.9 |
| Dwelling over 100 m² | 40.0 | 22.2 | 63.4 |
| Outer walls insulated | 4.8 | 4.8 | 4.7 |

Roof and wall material in the 2018 MICS household sample (geo-2, geo-3): counts of 12,270 surveyed households, **not weighted**, all dwelling types together.

| Roof | Share | | Outer wall | Share |
|---|---:|---|---|---:|
| Metal or tin | 49.0% | | Cement | 53.4% |
| Fibre-cement sheet | 36.6% | | Cement blocks | 20.7% |
| Concrete | 9.1% | | Stone in lime or cement | 9.0% |
| Ceramic tile | 4.2% | | Covered adobe | 4.5% |
| Other | 1.2% | | Bricks | 4.3% |
| | | | Wood (planks, reused wood) | 4.3% |
| | | | Stone in mud; uncovered adobe; other | 3.8% |

- **What the tables say:** the village house is of block, brick or stone and dates from the Soviet decades; timber is now rare (2 to 4% of households); fibre-cement sheet covers more than a third of roofs and tile hardly any.
- **Two readings of walls:** "cement" in the sample is probably plastered or concrete walls of any structure, so it cannot be set against Geostat's "concrete slabs".
- **Limits:** households are not buildings; empty and unfinished dwellings are missed; one household in eight did not know the year.

An expert's estimate for an earthquake-loss model in 2009 (geo-8), share of people living in each type:

| Type | Towns | Villages |
|---|---:|---:|
| Rubble stone, 1 to 2 storeys | 5% | 20% |
| Brick or small block, 1 to 3 storeys | 40% | 55% |
| Brick blocks of 4 to 5 and of 9 storeys | 15% | 0% |
| Large concrete block, 2 to 9 storeys | 14% | 5% |
| Precast panel, 5 to 12 storeys | 20% | 0% |
| Precast or monolithic concrete frame | 4% | 0% |
| Timber | 2% | 20% |

## Classes

- **`detached_house`** (58% of households)
  - **Period:** of village households with a known year, 11% before 1951, 73% in 1951 to 1990, 10% in 1991 to 2005, 6% later (geo-1).
  - **Walls:** brick, block or stone for 85% of village households; wood 3.9%; mixed 5.5% (geo-1). Timber was put at 20% of villagers in 2009 (geo-8), which the surveys do not bear out.
  - **Roofs:** metal sheet and fibre-cement sheet (geo-2); houses cannot be separated from flats in the sample.
  - **Form:** almost identical houses have been built in villages since the 1950s (geo-10); one or two storeys; 63% of village dwellings exceed 100 m² (geo-1).
  - **Not known:** roof form, render against bare block, colours, balconies, windows.
- **`terrace_row`**
  - Not counted. Old Tbilisi houses of stone, brick and wood with open carved balconies, from about the 1840s (geo-9, geo-11, geo-15).
- **`apartment`** (42% of households)
  - **Structure:** about half of town households have concrete-slab walls (geo-1); panel blocks 20%, large block 14%, brick blocks 15% of townspeople in the 2009 estimate (geo-8).
  - **Storeys by period:** three to six with decorated brick or block fronts before 1955; five in panel in the 1960s; nine and up to twenty later (geo-9, geo-21).
  - **Since 1991:** steel, concrete and glass; added loggias on old blocks (geo-9, geo-14).
  - **Not known:** number of blocks, roofs, finishes, colours.
- **`shop_commercial`**: nothing found.
- **`office`**: Soviet public buildings of 1938 to 1984 and new towers in Tbilisi and Batumi are named (geo-14, geo-16, geo-19); no description of ordinary offices.
- **`industrial`**: Rustavi had about 90 plants, most shut after 1991 (geo-17).
- **`rural_farm`**: old stone and semi-underground houses serve as stores and byres in the south (geo-10); nothing on other farm buildings.

## Sources

| Id | Kind | Source | Used for |
|---|---|---|---|
| geo-1 | S | Geostat, Energy consumption in households 2022 | Dwelling type, period, walls, area |
| geo-2, geo-3 | S | MICS 2018 data dictionary (World Bank) | Roof and wall material, unweighted |
| geo-4, geo-5 | S | Geostat, census 2014 release and census 2024 main results | Population, urban share, Tbilisi |
| geo-6 | L | Census 2014 dwelling questionnaire | That a dwelling form exists; not readable |
| geo-7 | L | CRRC-Georgia, dwellings in Georgia's cities | Houses and flats in towns, 2013 |
| geo-8 | L | WHE-PAGER form for Georgia, 2009 | Expert shares by construction type |
| geo-9 | L | Georgia Today, architecture in Tbilisi | Soviet blocks by period; old houses |
| geo-10 | L | Quaestiones Geographicae 2021 | Samtskhe-Javakheti houses |
| geo-11, geo-12 | L | Tourism administration; relax.ge | Traditional house types by region |
| geo-13 | L | Gogishvili 2023, Gldani | A Soviet estate |
| geo-14 to geo-21 | L | Wikipedia: Tbilisi, Old Tbilisi, Batumi, Rustavi, Chiatura, Architecture of Georgia, Svaneti, Khrushchevka | Places and periods |
| geo-22 to geo-26 | Ph | Wikimedia Commons: two category pages, three photograph pages | Reference; pages read, images not viewed |

## Gaps

- **No count of buildings.** The 2014 census had a dwelling form (geo-6), but no table of dwellings or buildings by type, storeys, period or material was found; every share here counts households.
- **Roof form, wall finish and colour** are recorded nowhere. Roof material comes from an unweighted sample and is not split by dwelling type.
- **Flats by kind of block** (panel, large block, brick, new frame) rest on one expert estimate of 2009.
- **Building since 2014,** which is large in Tbilisi and Batumi, is not measured in anything found.
- **Row houses and all non-residential classes:** no figures and almost no description.
- **Photographs:** pages could be read only as text; no colour or form was checked.
- **Sources that failed:** the MICS 2018 report and a paper on rural building tradition (files too large for the tool); the UNECE profile at the UN library, a Cardiff paper on Tbilisi and a Dezeen article (403); a household-energy data paper (browser check); a USAID construction survey (host not found); a TU Delft thesis record (502); a blog on oda houses (sign-in redirect); a guessed Commons category for oda houses (404).
- **Köppen classes** are the compiler's, not from a source.
