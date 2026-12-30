# Open urban-tree species priors

**What share of a city's trees is each genus and species?** These tables answer that from open data only. 3DGeo-Tiles can use them as species priors where a city has no tree data of its own. Compiled in December 2026.

**Rule:** every number comes from a dataset whose licence allows reuse (CC0, CC BY, public domain, or an attribution-only government licence), checked on the publisher's own page. Each source is credited in [ATTRIBUTION.md](ATTRIBUTION.md).

## Files

| File | Content |
|---|---|
| [`shares_by_city.csv`](shares_by_city.csv) | **Main table.** Genus and species shares per city from open city tree inventories. When a city publishes complementary datasets (street trees and park trees), they are added together. Columns: `city_slug, taxon_rank (genus/species), taxon_clean, count, n_rank_total, share`. Join on `city_slug` to `city_sources.csv` for the city's name, country and centre. |
| [`city_sources.csv`](city_sources.csv) | One row per inventory city: `city_slug, city, country, lat, lon` (WGS 84 centre), the `sources` behind its shares with their licences, and `centre_source`. Centres come from the GBIF city list (`cities.csv`) where the city is in it, otherwise from GeoNames cities500 (CC BY 4.0). For a council area or shire, the centre is a representative town, named in `centre_source` (for example Boroondara → Camberwell). |
| [`shares_by_source.csv.gz`](shares_by_source.csv.gz) | The same per source dataset, with `licence_id, licence_url, landing_url, publisher`. |
| [`sources.csv`](sources.csv) | One row per source: publisher, dataset, licence, the date checked, trees identified to genus, the top genera, and `sample_kind`. Two sources hold notable trees only and one is an arboretum; treat those as biased samples. |
| [`registry.csv`](registry.csv) | **Every dataset checked (244)**, with `decision` (include / ask / exclude), the reason, the licence URL, a short quote of the licence statement, and the date checked. |
| [`ATTRIBUTION.md`](ATTRIBUTION.md) | The credit line for every source. |
| [`cities.csv`](cities.csv) | City centres for the GBIF and TreeGOER layers, from Natural Earth (public domain) with GeoNames (CC BY 4.0) as fallback. |
| [`gbif/`](gbif/) | GBIF layer (below), with the 847 contributing datasets in `gbif_datasetkey_counts.csv`. |
| [`osm/`](osm/) | OpenStreetMap layer (ODbL, below). |
| [`treegoer/`](treegoer/) | Climate-based "possible genera" per city (below). |

## Results in brief

**City inventories:**
- 82 open sources, 8.80 million trees identified to genus, in 17 countries.
- The largest are:
  - London 1.13 M, Berlin 947k, Calgary 486k, Buenos Aires 361k, Montreal 338k;
  - Winnipeg 308k, Barcelona 292k, Vienna 230k, Hamburg 229k, Valencia 226k;
  - Christchurch 135k.
- Licences:
  - CC BY (all versions): 51;
  - OGL (UK, Canada, municipal): 9;
  - Etalab Licence Ouverte: 8;
  - DL-DE-BY: 5;
  - CC0: 4;
  - DL-DE-Zero: 3;
  - PDDL: 2;
  - Public Domain Mark: 1;
  - US public domain: 1.

**Coverage:** mostly Europe, North America and Australia. Asia, Africa and most of Latin America have no open inventory in this set. There, only the GBIF and TreeGOER layers apply.

**New Zealand:**
- Christchurch is open: CC BY 4.0, 186,675 records, of which 28% are removed trees or stumps.
- Wellington publishes 13,936 trees with botanical names, but with no licence.
- Porirua and Auckland publish notable trees only.
- Waimakariri (Kaiapoi) publishes no species data.

**Overlap:** Camden's own dataset and the Camden part of London's cover the same trees. Never add the two.

## Not included: no licence on the dataset

These are left out until the publisher states a licence on the dataset itself. A portal-wide "open data" page, a mirror's licence field, a third party's republication or a liability disclaimer is not enough.

- **New York** (1.1 M, 2015 census): no licence on the dataset. A CC0 copy on GBIF was republished by the US Geological Survey, not by NYC Parks.
- **Toronto**, **Seattle**, **Portland**, **Philadelphia**, **San Jose**, **Minneapolis**, **New Orleans**, **Waterloo**: no licence on the dataset.
- **Denver:** a state mirror says public domain, but the city's own current item has only a disclaimer.
- **Amsterdam:** the city says only "openbaar, tenzij anders aangegeven" ("public unless stated otherwise"); a national register says CC0.
- **Wellington**, **Porirua**, **Waimakariri**, **Launceston**, **Oslo**, **Antwerp**, and others: no licence stated.

Also left out:
- ShareAlike data: Paris, Rennes, Montpellier, Grenoble (ODbL); Haarlem, Prato (CC BY-SA);
- non-commercial data: Richardson, Pereira;
- the OpenTreeMap instances: dead or stale.

Twelve datasets are still undecided:
- Canadian municipal licences not named OGL (Edmonton, Guelph, Oakville, Victoria, Ajax);
- Gent's Flemish licence;
- IODL 2.0 and ODC-BY;
- three conflicting statements: Assen, Auckland notable trees, Basel;
- Merano, which is CC BY 4.0 but has no download.

`registry.csv` gives the reason, the URL and the date for every one.

## Supporting layers, kept separate

| Layer | Licence | Coverage | Caveats |
|---|---|---|---|
| **GBIF** occurrences: CC0 and CC BY 4.0 records, kingdom Plantae, tree species only, within 5 km of each centre | Derived dataset **GBIF.org (22 December 2026), https://doi.org/10.15468/dd.m3dvkv**; records CC0 / CC BY 4.0 | 425 of 429 cities have records; 112 have 1,000 or more (812,410 unique records in all) | **Biodiversity records, not street trees:** observations and herbarium specimens. In Ottawa the top genus is *Rhamnus*, an invasive buckthorn. Use only where there is no inventory. |
| **OpenStreetMap** `natural=tree` with species or genus tags, within 5 km | ODbL 1.0, © OpenStreetMap contributors | all 429 geocoded cities queried; 404 have mapped trees within 5 km, 25 small towns have none; 2,553,096 trees, 577,908 identified to genus; 227 cities have any, 36 have 1,000 or more | Tagging is very uneven: Paris has 100,508 identified trees, Bologna 61,709, Hamburg 54,911, Vienna 52,473, but Christchurch 74, Auckland 68 and Kaiapoi none. A separate ODbL database: never merge it into the CC BY tables. |
| **TreeGOER** v2024.07 (CHELSA variant) with CHELSA V2.1 climate | CC BY 4.0 (TreeGOER); CC0 (CHELSA) | 429 cities | **What the climate allows, not what is planted.** A species counts for a city when the city's mean annual temperature and rainfall both fall inside the species' 5–95% range. The median city gets 452 possible genera. Use it as a weak prior or a filter. TreeGOER's WorldClim variant is not used, because WorldClim is non-commercial. |

## Method

1. **Finding sources:**
   - the source links of the Global Urban Tree Inventory (GUTI; Ossola et al. 2020, *Global Ecology and Biogeography* 29: 1907–1914). GUTI is CC BY-NC and was used **only to find** the original city datasets. The city names behind the GBIF, OSM and TreeGOER layers (`cities.csv`) also come from its source lists; their centres are from Natural Earth or GeoNames. **No GUTI species records, counts or coordinates are in these files.**
   - the source list of OpenTrees.org, also CC BY-NC and also used only to find sources;
   - direct searches of the publishers' portals.

   About 40% of older links had moved and were followed to the publisher's current dataset.
2. **Licence check:** each licence was read on the publisher's own dataset page or in its API metadata, and quoted with its URL and date. Where a mirror (a national or state portal) disagreed with the publisher, the publisher's statement won. Unclear cases are `ask`.
3. **Data:** only the species and genus columns were downloaded, mostly through API group-by queries. No site's bot protection was bypassed.
4. **Cleaning:**
   - Genus names are capitalised; species are reduced to "Genus epithet".
   - Cultivars, authors and varieties are removed, and hybrids are written without the × sign (`Platanus hispanica`).
   - Clear misspellings of genera are corrected. Synonyms are **not** yet reconciled.
   - Vacant, stump, removed and unidentified records are left out of the shares.
5. **Shares:** share = count / records identified at that rank, per source and per city. Duplicate copies of the same dataset are counted once.

## Known gaps

- **Synonyms are not reconciled yet.** For example, *Platanus acerifolia* and *P. hispanica* appear separately.
- **Common names or codes only:** Austin and Columbus (both open) need a checked name table before their shares can be computed.
- **OSM** covers all 429 geocoded cities (run finished 23 December 2026): 404 have mapped trees within 5 km and 25 small towns have none.

## How to help

Know an open tree inventory that is missing, or a licence that has changed? Open a [GitHub issue](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/new) titled `Species priors: <city>`. Link the publisher's dataset page and its licence statement, and give the date you checked them.
