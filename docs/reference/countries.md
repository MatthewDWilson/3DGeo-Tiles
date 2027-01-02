# Country data availability: LiDAR, imagery and 3D buildings by country

Which open geodata each country publishes that 3DGeo-Tiles could build from, and under what
licence: 87 countries and territories, with sub-national entries where the answer changes at a
state or regional border. Each country has its own page (linked in the table below), and the
global fallback datasets are on [global.md](countries/global.md).

**Status: a snapshot, checked on 19–20 December 2026, and not yet verified by a person.** About two
thirds of the layer entries are flagged for checking. Treat every licence call as a pointer to the
cited page, not as a conclusion. **Nothing here is legal advice.** We publish it to serve as a
reference and to ask for corrections and additions: see [How to help](#how-to-help).

The pages hold metadata only: names, links, licences and our notes. No third-party data is copied
into this repository. Machine-readable versions are in [`data/countries/`](data/countries/) (see
[Files and columns](#files-and-columns)).

Related pages:
- [Data availability reference](README.md): the index of this section, with a short summary.
- [3D building reference](3d-buildings.md): 3D building datasets and landmark models in more detail.
- [Adding a location](../ADD-A-LOCATION.md): how to build for your own area.

## Routes

Each country, and each sub-national unit with its own entry, is assigned the route that applies to
most of its populated area:

- **Route A:** open LiDAR point clouds (national or large regional) that allow derived products.
- **Route B:** no usable open LiDAR, but an open orthophoto and DEM.
- **Route C:** global data only (Overture/OpenStreetMap, Copernicus DEM, Sentinel-2, WorldCover).

Local exceptions, such as a city with open data in a route C country, are described on the
country's page.

**Table 1.** National routes by UN M49 region (87 countries).

| Region | A | B | C | Total |
|---|---|---|---|---|
| Europe | 19 | 7 | 5 | 31 |
| Americas | 2 | 3 | 9 | 14 |
| Asia | 1 | 2 | 18 | 21 |
| Oceania | 2 | 1 | 9 | 12 |
| Africa | 0 | 1 | 8 | 9 |
| **Total** | **24** | **14** | **49** | **87** |

The countries were chosen in four tiers rather than sampled: countries known or expected to publish
open LiDAR first, then the Pacific, then large imagery-only countries, then an extension to the
rest of Europe, the Caribbean and Central America, South and West Asia, and Africa. The counts
describe this set and do not estimate global prevalence.

**Findings:**
- **Route A** is found only in the first tier: 19 European countries, the United States, Canada,
  Australia, New Zealand and Hong Kong.
- **Federal countries** often change route at state borders. Germany has 8 Länder on route A and 8
  on route B; Australia's ACT, NSW, Queensland, South Australia and Tasmania are route A through
  ELVIS, and Victoria, Western Australia and the Northern Territory route C; England and Scotland
  are route A, Wales route B and Northern Ireland route C.
- **Access barriers.** Twenty-nine countries need a key, account or login for at least one layer.
  Five gate open route A data this way: Denmark (14-day personal API keys), Sweden and Portugal (a
  login for every file), Finland (an API key) and Spain (an account after 20 downloads). Others
  need portal exports, e-mail orders, captchas or fees.
- **Legal limits beyond licences.** Eighteen countries have them, for example India (data finer
  than 1 m / 3 m accuracy reserved for Indian entities), China (map review before publication),
  the Republic of Korea (export limits), Japan (Survey Act approval) and several countries that
  classify orthophotos or terrain data. Whether they apply to publishing 3D Tiles made from global
  data is a legal question this page does not settle.

## How the survey was made

This was desk research, assisted by software agents (Claude Code), each following a fixed written
brief.
- For each country, an agent read the national mapping agency's pages, open-data catalogues and
  their APIs (CKAN, CSW/GeoNetwork, STAC, INSPIRE ATOM feeds, ArcGIS REST), and small metadata or
  tile-index files. No data tiles were downloaded.
- Nine layers were recorded per country: LiDAR point clouds, DEM, DSM, orthophoto, official 3D
  buildings, building footprints, cadastre, geoid (the national height system) and land cover.
- Every licence call cites the page that was opened (`licence_url`). Where the agency's own pages
  did not settle a point, the layer is flagged `verify` with the reason, instead of guessed.
- Each record was reviewed before it was published, and a second verification pass re-opened the
  agency pages for 43 records, changing values only on evidence from a page that was opened.

**Derived tiles** (`derived_redistribution`) answers one question: may 3D Tiles built from this
layer be published, possibly for commercial reuse? `yes`, `no`, `conditional` (share-alike,
non-commercial, a display clause or an approval) or `unknown`.

## Limitations

- **Verification.** 419 of 652 layer entries (64%) are still flagged, rising from 58% of countries'
  layers in the first tier to 82% in the last. Agent research can misread a page, follow an
  outdated page or conflate similar datasets.
- **Reachability.** Many agency sites refused automated requests, timed out or had broken
  certificate chains (certificate checks were never disabled). From roughly Portugal onwards in the
  first tier, records rely on direct fetches of known portals rather than open web search. Some
  later facts come from search excerpts and are flagged.
- **Licence families.** The `licence_id` family is assigned automatically from the first licence
  named; the per-layer `derived_redistribution` call is the authoritative one.
- **Granularity.** Routes are per country or per sub-national unit, not per area of interest.
  Coverage percentages for partial LiDAR were not measured.
- **Snapshot.** Open-data policy changes quickly (for example Scotland 2025–27, Kärnten 2022–29,
  Lithuania's draft open-licence law, national surveys being procured in the Dominican Republic and
  Panama, and the EU High-Value Datasets releases). The records describe December 2026.

## All countries

**LiDAR**, **Aerial** and **3D buildings** give the coverage (`national`, `partial` or `none`) and,
in brackets, whether derived tiles may be published. "By region" means the country page has
sub-national entries. **Open licence** is the licence family of the first of LiDAR, orthophoto or
DEM that allows derived tiles. **Flags** counts the entries still to be checked.

<!-- COUNTRIES -->
| Code | Country | Route | LiDAR | Aerial (orthophoto) | 3D buildings | Open licence | Flags |
|---|---|---|---|---|---|---|---|
| ARE | [United Arab Emirates](countries/ARE.md) | C | none | none | none | none found | 8 |
| ARG | [Argentina](countries/ARG.md) | C | none | partial (unknown) | none | AR-IGN-terms | 6 |
| AUS | [Australia](countries/AUS.md) | A | partial (conditional), by region | partial (conditional) | partial (yes) | CC-BY-4.0 | 9 |
| AUT | [Austria](countries/AUT.md) | B | none | national (yes) | partial (yes) | CC-BY-4.0 | 13 |
| BEL | [Belgium](countries/BEL.md) | A | partial (conditional), by region | national (yes) | national (yes) | CC-BY-4.0 | 8 |
| BGD | [Bangladesh](countries/BGD.md) | C | none | national (unknown) | none found | none found | 3 |
| BGR | [Bulgaria](countries/BGR.md) | C | none | national (no) | none found | none found | 5 |
| BRA | [Brazil](countries/BRA.md) | C | partial (conditional), by region | partial (yes) | partial (conditional) | CC0-1.0 | 8 |
| CAN | [Canada](countries/CAN.md) | A | partial (yes), by region | none | partial (yes) | OGL-Canada-2.0 | 7 |
| CHE | [Switzerland](countries/CHE.md) | A | national (yes) | national (yes) | national (yes) | swisstopo-OGD | 4 |
| CHL | [Chile](countries/CHL.md) | C | none | none | none found | terms-attribution-only (conditional) | 7 |
| CHN | [China](countries/CHN.md) | C | none | none | none | none found | 7 |
| COK | [Cook Islands](countries/COK.md) | C | national (conditional) | national (conditional) | none found | CK-GDLA (conditional) | 4 |
| COL | [Colombia](countries/COL.md) | B | none | partial (conditional) | none found | CC-BY-4.0 | 8 |
| CRI | [Costa Rica](countries/CRI.md) | C | partial (unknown) | national (unknown) | none found | none found | 7 |
| CYP | [Cyprus](countries/CYP.md) | B | national (unknown) | national (yes) | none found | CC-BY-4.0 | 7 |
| CZE | [Czechia](countries/CZE.md) | A | national (yes) | national (yes) | partial (yes) | CC-BY-4.0 | 4 |
| DEU | [Germany](countries/DEU.md) | A | partial (conditional), by region | national (conditional) | national (conditional) | varies (conditional) | 12 |
| DNK | [Denmark](countries/DNK.md) | A | national (yes) | national (yes) | none found | CC-BY-4.0 | 5 |
| DOM | [Dominican Republic](countries/DOM.md) | C | none | none | none found | none found | 5 |
| EGY | [Egypt](countries/EGY.md) | C | none | unknown (no) | none found | CPN-DEM | 5 |
| ESP | [Spain](countries/ESP.md) | A | national (yes) | national (yes) | none | CC-BY-4.0 | 7 |
| EST | [Estonia](countries/EST.md) | A | national (yes) | national (yes) | national (yes) | EE-MaRu-2025 | 6 |
| ETH | [Ethiopia](countries/ETH.md) | C | none | partial (conditional) | none found | varies (conditional) | 3 |
| FIN | [Finland](countries/FIN.md) | A | national (yes) | national (yes) | partial (yes) | CC-BY-4.0 | 3 |
| FJI | [Fiji](countries/FJI.md) | C | partial (unknown) | none | none found | none found | 6 |
| FRA | [France (metropolitan; overseas noted)](countries/FRA.md) | A | partial (yes) | national (yes) | partial (yes) | Etalab-2.0 | 4 |
| GBR | [United Kingdom](countries/GBR.md) | A | partial (yes), by region | partial (yes) | none | OGL-UK-3.0 | 4 |
| GHA | [Ghana](countries/GHA.md) | C | partial (unknown) | partial (conditional) | none found | CC-BY-SA-4.0 (conditional) | 2 |
| GRC | [Greece](countries/GRC.md) | C | none | national (unknown) | none found | none found | 8 |
| HKG | [Hong Kong SAR (China)](countries/HKG.md) | A | national (conditional) | national (conditional) | national (conditional) | HK-CSDI-terms (conditional) | 4 |
| HRV | [Croatia](countries/HRV.md) | B | national (conditional) | national (yes) | partial (yes) | HR-NN-56-2023 | 6 |
| HUN | [Hungary](countries/HUN.md) | B | none | national (yes) | none found | CC-BY-4.0 | 5 |
| IDN | [Indonesia](countries/IDN.md) | C | none | partial (unknown) | none | none found | 7 |
| IND | [India](countries/IND.md) | C | none | partial (no) | none found | none found | 4 |
| IRL | [Ireland](countries/IRL.md) | B | partial (unknown) | national (no) | none found | CC-BY-4.0 | 0 |
| ISL | [Iceland](countries/ISL.md) | B | none | partial (yes) | none found | CC-BY-4.0 | 5 |
| ISR | [Israel](countries/ISR.md) | C | none | national (yes) | partial (unknown) | IL-data-gov | 5 |
| ITA | [Italy](countries/ITA.md) | C | partial (yes), by region | partial (unknown) | none found | CC-BY-4.0 | 15 |
| JAM | [Jamaica](countries/JAM.md) | C | partial (unknown) | national (yes) | none found | US-PD | 7 |
| JPN | [Japan](countries/JPN.md) | B | partial (yes) | national (yes) | partial (yes) | CC-BY-4.0 | 5 |
| KEN | [Kenya](countries/KEN.md) | C | none | partial (conditional) | none found | CPN-DEM | 4 |
| KOR | [South Korea](countries/KOR.md) | C | none | national (conditional) | partial (unknown) | KR-data-go-unrestricted (conditional) | 7 |
| LKA | [Sri Lanka](countries/LKA.md) | C | partial (no), by region | none found | none found | CC-BY-4.0 | 3 |
| LTU | [Lithuania](countries/LTU.md) | C | national (no) | national (no) | none found | none found | 7 |
| LUX | [Luxembourg](countries/LUX.md) | A | national (yes) | national (yes) | national (yes) | CC0-1.0 | 2 |
| LVA | [Latvia](countries/LVA.md) | A | national (yes) | national (yes) | partial (yes) | CC-BY-4.0 | 4 |
| MAR | [Morocco](countries/MAR.md) | C | none | national (no) | none found | CPN-DEM | 7 |
| MEX | [Mexico](countries/MEX.md) | B | partial (unknown), by region | national (yes) | none found | MX-INEGI-free-use | 8 |
| MLT | [Malta](countries/MLT.md) | B | national (unknown) | national (yes) | none found | CC-BY-4.0 | 7 |
| MYS | [Malaysia](countries/MYS.md) | C | partial (no) | partial (no) | none found | none found | 1 |
| NCL | [New Caledonia (Nouvelle-Calédonie)](countries/NCL.md) | B | none | national (yes) | partial (no) | Etalab-2.0 | 3 |
| NGA | [Nigeria](countries/NGA.md) | C | none | none | none found | CPN-DEM | 4 |
| NIU | [Niue](countries/NIU.md) | C | none | none | none found | CPN-DEM | 4 |
| NLD | [Netherlands](countries/NLD.md) | A | national (yes) | national (yes) | national (yes) | CC0-1.0 | 4 |
| NOR | [Norway](countries/NOR.md) | A | national (conditional) | national (no) | none found | CC-BY-4.0 | 7 |
| NPL | [Nepal](countries/NPL.md) | C | partial (no) | partial (no) | none found | none found | 3 |
| NZL | [New Zealand](countries/NZL.md) | A | partial (yes), by region | national (yes) | partial (yes) | CC-BY-4.0 | 4 |
| PAN | [Panama](countries/PAN.md) | C | partial (unknown) | partial (unknown) | none found | none found | 6 |
| PER | [Peru](countries/PER.md) | C | none | partial (unknown) | none found | none found | 7 |
| PHL | [Philippines](countries/PHL.md) | C | partial (conditional) | partial (conditional) | none found | no-licence-stated (conditional) | 5 |
| PNG | [Papua New Guinea](countries/PNG.md) | C | partial (unknown) | partial (unknown) | none found | none found | 5 |
| POL | [Poland](countries/POL.md) | A | national (yes) | national (yes) | national (yes) | CC-BY-4.0 | 7 |
| PRT | [Portugal](countries/PRT.md) | A | partial (yes) | national (yes) | none found | CC-BY-4.0 | 6 |
| PYF | [French Polynesia (Polynésie française)](countries/PYF.md) | C | partial (yes) | partial (conditional) | none found | Etalab-2.0 | 4 |
| QAT | [Qatar](countries/QAT.md) | C | partial (unknown) | national (unknown) | none found | none found | 4 |
| ROU | [Romania](countries/ROU.md) | B | partial (unknown) | national (yes) | none found | CC-BY-4.0 | 7 |
| RWA | [Rwanda](countries/RWA.md) | C | partial (unknown) | national (unknown) | partial (unknown) | CC-BY-4.0 (conditional) | 5 |
| SAU | [Saudi Arabia](countries/SAU.md) | C | none | national (unknown) | none found | none found | 4 |
| SGP | [Singapore](countries/SGP.md) | C | none | none | none | none found | 6 |
| SLB | [Solomon Islands](countries/SLB.md) | C | partial (unknown) | none | none found | none found | 3 |
| SRB | [Serbia](countries/SRB.md) | C | partial (no) | national (no) | none found | none found | 6 |
| SVK | [Slovakia](countries/SVK.md) | A | national (yes) | national (yes) | none found | CC-BY-4.0 | 5 |
| SVN | [Slovenia](countries/SVN.md) | A | national (yes) | national (yes) | none | CC-BY-4.0 | 4 |
| SWE | [Sweden](countries/SWE.md) | A | national (yes) | national (yes) | none found | CC-BY-4.0 | 5 |
| THA | [Thailand](countries/THA.md) | C | partial (unknown) | national (unknown) | national (unknown) | none found | 7 |
| TON | [Tonga](countries/TON.md) | C | partial (unknown) | none | none found | none found | 5 |
| TTO | [Trinidad and Tobago](countries/TTO.md) | C | national (unknown) | national (unknown) | none found | none found | 6 |
| TUR | [Türkiye](countries/TUR.md) | C | partial (unknown) | national (no) | partial (unknown) | none found | 8 |
| TWN | [Taiwan](countries/TWN.md) | C | none | national (conditional) | national (conditional) | TW-OGDL-1.0 | 7 |
| TZA | [United Republic of Tanzania](countries/TZA.md) | C | partial (unknown), by region | partial (conditional) | none found | varies (conditional) | 5 |
| URY | [Uruguay](countries/URY.md) | B | partial (yes) | national (yes) | partial (yes) | UY-open-data | 6 |
| USA | [United States](countries/USA.md) | A | national (yes) | national (yes) | partial (yes) | US-PD | 8 |
| VNM | [Vietnam](countries/VNM.md) | C | none | national (unknown) | none found | none found | 5 |
| VUT | [Vanuatu](countries/VUT.md) | C | partial (unknown) | partial (unknown) | none found | CPN-DEM | 4 |
| WSM | [Samoa](countries/WSM.md) | C | national (unknown) | national (unknown) | none found | none found | 6 |
| ZAF | [South Africa](countries/ZAF.md) | B | partial (unknown), by region | national (unknown) | none found | terms-as-is (conditional) | 9 |
<!-- /COUNTRIES -->

## How to help

If you know your country's data better than we do, please correct us. Open a
[GitHub issue](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/new) with the title starting
`Country data:` and the ISO3 code, for example `Country data: NOR`. Please include:

- the country (and region, if it applies) and the layer: LiDAR, DEM, DSM, orthophoto, 3D buildings,
  building footprints, cadastre, geoid or land cover;
- what should change: coverage, resolution, years, access, licence, or the derived-tiles answer;
- a link to the publisher's own page that shows it (a licence page, terms of use or catalogue
  record), and the date you checked it.

New datasets, newly opened programmes and countries we have not covered are all welcome. If you
work for a publisher, a short note confirming the licence that applies to derived 3D products is the
most useful correction of all. We record what publishers state on their pages and do not give legal
advice; a correction changes our table, not anyone's rights.

Pull requests that edit the CSV files in [`data/countries/`](data/countries/) are also welcome.
Please change one country per pull request and keep the existing columns. The pages in this
section are regenerated from the CSV files and the country records.

## Files and columns

| File | Contents |
|---|---|
| [`countries.csv`](data/countries/countries.csv) | One row per country (`subunit` empty), plus one per sub-national unit that has its own route. |
| [`layers.csv`](data/countries/layers.csv) | One row per country (or unit) and layer. |
| [`licences.csv`](data/countries/licences.csv) | The licence families used, with their attributes. |
| [`global_datasets.csv`](data/countries/global_datasets.csv) | The global fallback datasets. |

All files are UTF-8 with a header row. Empty means "not recorded" or "not applicable"; booleans are
`true` or `false`.

**`countries.csv`:** `iso3`; `subunit` (empty for the national row); `name`; `un_region` and
`un_subregion` (UN M49); `tier` (1–4, see above); `route` (`A`, `B` or `C`); `route_notes`;
`legal_limits` (empty if none was found); `n_verify` (entries flagged for checking); `checked`.

**`layers.csv`**

| Column | Meaning |
|---|---|
| `iso3`, `subunit`, `layer` | Key. `layer` is `lidar`, `dem`, `dsm`, `orthophoto`, `buildings_3d`, `building_footprints`, `cadastre`, `geoid` or `land_cover`. Most sub-national units have a one-line summary, stored as a `lidar` row with `coverage = subunit_summary` and the summary in `resolution`. |
| `recorded` | `false` when the layer was not researched. |
| `coverage` | `national`, `partial`, `none`, `not_recorded` or `subunit_summary`. |
| `resolution`, `years` | Point density, grid spacing or scale; acquisition or publication years. |
| `access`, `key_required` | `STAC`, `WCS`, `WMS`, `WMTS`, `API`, `bulk`, `portal` or `request`; whether an account, key or login is needed. |
| `formats`, `crs` | Delivery formats; horizontal and vertical reference systems. |
| `licence`, `licence_url`, `licence_id` | The licence as found, the page opened, and its family (`licences.csv`). |
| `derived_redistribution` | May 3D Tiles derived from it be published? `yes`, `no`, `conditional` or `unknown`. |
| `attribution` | Required attribution text, if stated. |
| `adapter_fit`, `adapter_class` | How 3DGeo-Tiles could read it: `existing:<adapter>`, `new: <pattern>` or `manual`. |
| `source_url` | Dataset, catalogue or service URL. |
| `verify`, `verify_note` | Whether a person still needs to check it, and what is unclear. |
