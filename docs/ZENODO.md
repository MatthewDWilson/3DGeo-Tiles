# Zenodo records: draft texts

Drafts of the texts for two of the [Zenodo](https://zenodo.org) records of version 1.0: the software and the example products. **Nothing here is published yet.** The records wait for the contract freeze (V6 of the [plan](V1-PLAN.md)), and the owner publishes them. The tree library (V7) and the building styles (V8) have texts of their own.

Fill in everything in `<angle brackets>` from the final release. The owner decides the authors and their order, and writes the statement on the use of AI.

## Before you publish

- [ ] **Decide how the software is uploaded.** Zenodo's link to GitHub archives new releases automatically once it is switched on ([Zenodo's guide](https://help.zenodo.org/docs/vcs/enable-repository/)). This project makes several releases a day, and we found no documented way to skip some. We suggest uploading the 1.0.0 source archive by hand, or switching the link on only for the 1.0.0 release and off again after it.
- [ ] **Decide where the metadata comes from,** if the GitHub link is used. Zenodo reads `CITATION.cff`, but ignores it when the repository also has a `.zenodo.json` ([guide](https://help.zenodo.org/docs/vcs/describe-software/)).
- [ ] **Reserve the DOIs first.** A draft record can [reserve its DOI](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/), so the README, the citation file and the four records can name each other before anything is public.
- [ ] **Check the files.** They can be changed only for minor corrections in the first 30 days. After that, a change means a new version with its own DOI ([guide](https://help.zenodo.org/docs/deposit/manage-files/)). The descriptions can always be edited.

## Record 1: the software

| Field | Text |
|---|---|
| Type | Software |
| Title | 3DGeo-Tiles: geolocated 3D environments from open geospatial data |
| Creators | `<authors and ORCIDs, from the owner>` |
| Version | `<1.0.0>` |
| Licence | AGPL-3.0-or-later |
| Language | English |
| Keywords | 3D Tiles; glTF; digital twin; LiDAR; 3D city model; vegetation; OpenStreetMap; Overture Maps; open data; reproducibility |
| File | The source archive of release `<v1.0.0>` |

**Description**

> 3DGeo-Tiles builds geolocated 3D environments from open geospatial data. It reads LiDAR, elevation models, aerial or satellite imagery and vector maps, and writes OGC 3D Tiles 1.1 (glTF 2.0) that open in CesiumJS and other 3D Tiles viewers.
>
> A product can hold terrain, buildings, roads, railways, bridges, water, trees, fences, hedges and walls. Every object keeps its own ID and attributes, and a GeoParquet table holds the same objects for use in GIS and analysis.
>
> Where there is LiDAR, buildings are reconstructed with their roof shapes, and trees are placed and sized from the point cloud. Some regions use official 3D buildings instead. Where there is no LiDAR, ground and trees come from global models, and buildings get typical heights for their region. Such values are labelled as estimates.
>
> Each product records the exact version and checksum of every source, the settings, the software version and commit, the licence and the credits. A quality report comes with it. The same inputs give the same product, except that the roof reconstruction tool varies slightly from run to run.
>
> The software runs on Linux (x86-64) and in WSL2 on Windows, from the command line or as a web service. No API keys are needed. To begin, follow `docs/GETTING-STARTED.md`, which builds a small real sample included in the archive.
>
> **Limits.** Facades, windows, tree species and many colours are plausible, not observed, unless a source supplies them. Accuracy depends on the source data; `docs/METHODS.md` gives the checks made and the known limits.
>
> **Licences.** The software is AGPL-3.0-or-later. The archive also holds data and models under licences of their own, such as the sample data and the building style packs (CC BY 4.0). `docs/licences.md` and the files beside the data give the details. Products built with the software have their own licence, which is ODbL-1.0 whenever they contain OpenStreetMap data.
>
> `<statement on the use of AI, from the owner>`

**Related records**

| Relation | Record |
|---|---|
| is supplement to | The GitHub release, `https://github.com/MatthewDWilson/3DGeo-Tiles/tree/<v1.0.0>` |
| is supplemented by | `<DOI of the tree library>`, `<DOI of the building styles>`, `<DOI of the example products>` |
| is documented by | `<DOI of the paper, when there is one>` |

## Record 2: the example products

One record holds all the sites, with one ZIP file for each. A product has hundreds or thousands of small files, and a Zenodo record takes at most 100 files and 50 GB ([guide](https://help.zenodo.org/docs/deposit/manage-files/)).

**To decide**
- [ ] **Which sites.** We suggest the sites in the validation table of the plan (V5b), rebuilt with the 1.0.0 code. The sites built so far range from about 50 MB to 1.2 GB before zipping.
- [ ] **One licence for the record.** It is ODbL-1.0 if every product states that. Leave out any product marked private use only or non-commercial. Give a product with another licence its own record.

| Field | Text |
|---|---|
| Type | Dataset |
| Title | 3DGeo-Tiles example products: 3D Tiles of `<n>` sites in `<n>` countries |
| Creators | `<authors and ORCIDs, from the owner>` |
| Version | `<1.0.0>` |
| Licence | ODbL-1.0 |
| Language | English |
| Keywords | 3D Tiles; glTF; digital twin; 3D city model; vegetation; terrain; OpenStreetMap; Overture Maps; GeoParquet |
| Files | `<site>.zip` for each site, `README.md`, `ATTRIBUTION.md` |

**Description**

> Ready-made 3D environments of `<n>` sites, built with 3DGeo-Tiles `<1.0.0>` from open data. They show what the software makes in different places and from different data: cities with detailed LiDAR, official 3D buildings, forest, and places with no LiDAR at all.
>
> Each ZIP file is one complete product:
>
> - `tileset.json` and `layers/`: the scene as OGC 3D Tiles 1.1, with one tileset for each layer;
> - `metadata/features.parquet`: every object with its attributes, as GeoParquet;
> - `manifest.json`: the software version and commit, the licence, the settings and a checksum for each file;
> - `source_lock.json`: the exact version of every source;
> - `ATTRIBUTION.md`: the credits, which must stay with the product;
> - `qa/`: the quality report.
>
> **To view a site,** unzip it. With 3DGeo-Tiles installed, run `pixi run 3dgeo-tiles serve <folder>` and open http://127.0.0.1:8080/. Any viewer that supports 3D Tiles 1.1 can also open `tileset.json` from a web server.
>
> **Limits.** The scenes combine measured and generated content. The attributes say how each object's height was found. Facades, windows, tree species and many colours are plausible, not observed, unless a source supplies them. Each source has its own date, so a scene may not show a place as it is today. Don't use the products for navigation, engineering design or legal boundaries.
>
> **Licence and credits.** The products contain OpenStreetMap data and are available under the Open Database License (ODbL) 1.0. © OpenStreetMap contributors, Overture Maps Foundation. The other sources, listed for each site in `ATTRIBUTION.md`, need their own credit too.

**The sites** (one row for each, from its `manifest.json`, `ATTRIBUTION.md` and QA report)

| Site | Country | Area | Elevation | Buildings | Product ID | ZIP size |
|---|---|---|---|---|---|---|
| `<name>` | `<country>` | `<km²>` | `<source and year>` | `<source>` | `<16 digits>` | `<MB>` |

**Related records**

| Relation | Record |
|---|---|
| is compiled by | `<DOI of the software>` |
| is derived from | The DOI or web address of each main source |
| is documented by | `<DOI of the paper, when there is one>` |

### Making the ZIP files

1. **Check the product.** `qa/qa-report.md` says pass, and `pixi run 3dgeo-tiles validate <folder>/tileset.json` finds 0 errors.
2. **Check the licence.** `licence` in `manifest.json` is `ODbL-1.0`, and there is no `output_licence`.
3. **Zip the product folder** whole, with its product ID as the folder name.
4. **Test the ZIP.** Unzip it somewhere else, compare the files with the checksums under `files` in `manifest.json`, and open it with `serve`.

We tried these steps on the small Kaiapoi sample: all 29 checksums matched after unzipping, the validator found 0 errors, and the viewer's page loaded.
