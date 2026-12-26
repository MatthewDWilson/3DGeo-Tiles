# Data availability reference

Which open data 3DGeo-Tiles could build from, around the world, and under what licence. These pages
are a reference for anyone building for their own area. They also ask for help: they were compiled
by desk research in December 2026 and have not yet been checked by a person, so corrections and
additions from people who know the data are very welcome.

| Page | Contents |
|---|---|
| [Country data availability](countries.md) | 87 countries and territories: route (A: open LiDAR, B: open imagery and DEM, C: global data only), LiDAR, aerial imagery, 3D buildings and licences, with [one page per country](countries.md#all-countries) and the [global fallback datasets](countries/global.md). |
| [3D building reference](3d-buildings.md) | 88 existing 3D building datasets and 396 [landmark building models](3d-buildings-landmarks.md), with licences and whether derived 3D Tiles may be published. |
| [Building styles by region](building-styles/README.md) | What ordinary buildings look like, by region and building class, in ten pilot countries: roof forms and materials, wall materials and colours, windows, storeys and eras, with the evidence behind each row. A first pass, not yet checked by a person. |
| [OpenStreetMap coverage](osm-coverage.md) | Which OpenStreetMap features the default style draws, shows from other data or leaves out, with the share of real features in Christchurch and Zurich. Generated from [`osm-coverage.json`](osm-coverage.json). |
| [Landmark model policy](landmark-policy.md) | Draft for the owner: the rights in a building and in a 3D model of it (copyright term, freedom of panorama by country, heritage laws, trademarks, provenance), and the checks a landmark model must pass before it could be published. Not legal advice. |
| [Open urban-tree species priors](species-priors/README.md) | Genus and species shares per city from 82 open city tree inventories (8.8 M trees), with the licence and attribution of every source, plus GBIF (DOI [10.15468/dd.m3dvkv](https://doi.org/10.15468/dd.m3dvkv)), OpenStreetMap and TreeGOER layers. |

## In short

- **Countries.** 24 of the 87 countries support route A, all in the first tier: 19 in Europe,
  plus the United States, Canada, Australia, New Zealand and Hong Kong. 14 are route B and 49
  route C. In federal countries the route often changes at state borders. Five route A countries
  require a key or login for every download, and eighteen countries have legal limits on
  fine-resolution geodata that go beyond licence terms.
- **3D buildings.** 44 of 88 datasets allow published derived tiles; six can already be read by
  3DGeo-Tiles (including 3DBAG, PLATEAU and North Rhine-Westphalia), and many more open LoD2
  models (all German Länder, swissBUILDINGS3D, several cities) through the CityJSON/CityGML
  reader. Global height products are open or ODbL share-alike; the large map services forbid
  derived products.
- **Landmarks.** 170 of 396 landmark models (43%) allow derived use, but few are both
  georeferenced and to scale. Many CC BY uploads on model-sharing sites are captured from
  Google Earth or re-uploaded from others and are marked `no` or `unknown`.
- **Caveat.** Most rows are flagged for checking. Nothing here is legal advice: check the cited
  licence page before relying on a call.

## How to help

Each page has a **How to help** section. In short: open a
[GitHub issue](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/new) titled `Country data: <ISO3>`
or `3D building reference: <name>`, say what should change, and link the publisher's own page
that shows it, with the date you checked it.

The country and 3D building pages hold metadata only: names, links, licences and notes; their CSV
files are in [`data/`](data/). The species priors hold derived counts and shares from open datasets,
each used under its licence and credited in [`species-priors/ATTRIBUTION.md`](species-priors/ATTRIBUTION.md).
