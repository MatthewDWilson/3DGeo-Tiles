# kaiapoi_small: attribution and licences

A 200 × 200 m clip of real open data in Kaiapoi, New Zealand (NZTM2000 / EPSG:2193,
heights NZVD2016 / EPSG:7839), window E 1572110–1572310, N 5196840–5197040. It holds the
Kaiapoi River edge, a riverside reserve with trees, a road junction and a residential
block. It was cut by `scripts/make_fixture.py` from the sources pinned in the M3 source
lock; versions and file checksums are in `fixture.json`.

The clip is redistributed under the licences below, as their terms allow, for testing
this software. The files are modified (clipped, resampled or re-encoded) from the
originals.

## LiDAR point cloud: `lidar.laz`

CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

Environment Canterbury Regional Council, Waimakariri District Council, Hurunui District
Council, and Toitū Te Whenua LINZ (2025). Canterbury, New Zealand 2020-2025. Collected by
Aerial Surveys, distributed by OpenTopography and LINZ. https://doi.org/10.5069/G9Q23XF8.

Copyright in the underlying dataset from which this work has been derived is owned by
Environment Canterbury Regional Council.

Modification: points inside the window from OpenTopography collection `NZ20_Cant2`,
merged from the overlapping 1000-scale tiles and sorted by GPS time.

## Elevation models: `dem_1m.tif`, `dsm_1m.tif`

CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

Canterbury LiDAR 1m DEM (2020-2025) and Canterbury LiDAR 1m DSM (2020-2025),
Environment Canterbury (licensor), sourced from Toitū Te Whenua Land Information New
Zealand (LINZ) via the NZ Elevation open data registry.

Modification: windowed to the clip extent and re-compressed (deflate).

## Aerial imagery: `ortho_0.16m.tif`

CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

Waimakariri 0.04m Urban Aerial Photos (2025), Waimakariri District Council (licensor),
sourced from Toitū Te Whenua Land Information New Zealand (LINZ) via the NZ Imagery open
data registry. Captured 8–16 February 2025.

Modification: resampled from 0.04 m to 0.16 m (from the COG overviews), mosaicked,
alpha band removed, JPEG-compressed.

## Overture Maps extracts: `overture_buildings.parquet`, `overture_segments.parquet`, `overture_water.parquet`

Overture Maps release `2026-11-18.0` (schema 2.0.0); rows whose bounding box overlaps the
clip, ordered by `id`, all columns kept.

- © OpenStreetMap contributors, Overture Maps Foundation. These extracts are made
  available under the Open Database License (ODbL 1.0,
  https://opendatacommons.org/licenses/odbl/1-0/). Any rights in individual contents of
  the database are licensed under the Database Contents License
  (https://opendatacommons.org/licenses/dbcl/1-0/). See
  https://www.openstreetmap.org/copyright and https://docs.overturemaps.org/attribution/.
- Three building records come from Esri Community Maps: © Esri Community Maps
  contributors, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Each record's
  `sources` column names its dataset and licence.

## Window boundary: `window.geojson`

Derived from the coordinates above; no third-party content.
