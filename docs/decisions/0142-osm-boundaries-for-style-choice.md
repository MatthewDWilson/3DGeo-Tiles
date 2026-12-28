# ADR 0142: country, subdivision and region codes from OpenStreetMap

- **Status:** proposed (workstream H; the table is read by the Phase 2 agent's `--style auto`, P2-57)
- **Date:** 28 December 2026

## Context

The owner asked (hub #41, 27 December 2026) for the local building style to be chosen
automatically where none is named, including for an area that crosses a border, with
boundaries from OpenStreetMap by default and Natural Earth where OpenStreetMap is
excluded. The Phase 2 agent builds the choice and the Natural Earth source. This ADR
is the OpenStreetMap side: a table that says which country, subdivision and region
each part of the area lies in.

## Decision

A second optional source on the `overpass` adapter of ADR 0131, `osm.boundaries`, with
the lock role `osm_boundaries`. It is listed in no shipped profile; `--style auto`
decides when it is read.

1. **Lines in the box only.** One dated query fetches the ways of the administrative
   boundary relations of levels 2, 4, 5 and 6 that lie in the box
   (the AOI, the halo and 100 m). A whole relation is never fetched: a country's
   outline with its coast is tens of megabytes and often times out.
2. **Cells.** Those lines, with the box outline, are polygonised. Every line takes
   part, so an enclave inside the box is its own cell. With no line there is one
   cell, the box.
3. **Codes by `is_in`.** A second query asks, for one point inside each cell, which
   boundary areas contain it. Overpass tests the point against the whole relation,
   so the answer is exact at the box edge. At most 100 cells are asked about, the
   largest first, 25 points to a request. **This query is not dated** (see the
   spike below).
4. **What is cached:** the lines (way id and coordinates) and, per point, each area's
   id, level and codes (`ISO3166-1`, `ISO3166-2`, `ref:gss`). No names, and nothing
   about contributors (the query does not ask for it). Both files are hashed in the
   lock and replayed as in ADR 0131; the points are in the lock's `query`.
5. **The table:** the features stage writes `osm_boundaries.parquet` with `piece_id`,
   `iso3166_1` (level 2), `iso3166_2` (level 4), `iso3166_2_local`, `gss` and
   `geometry` in the processing CRS. `iso3166_2_local` and `gss` are the `ISO3166-2`
   and `ref:gss` codes of the deepest level 5 or 6 area that has one: a county in
   England (GB-NBL, E06000057), a department in France (FR-68), a province in Italy.
   Cells with the same four codes are merged into one piece. Pieces are sorted by their
   representative point. A code that is not mapped is null.
6. **English regions are not in OpenStreetMap.** The Phase 2 agent asked for them
   (the England packs follow regions). Only one of the nine is mapped (South East
   England, as `boundary=statistical`, `ref:gss` E12000008); level 5 holds combined
   authorities (E47…) and Greater London (E61000001). The county level is complete,
   so the table gives county codes, and the reader maps counties to regions.

## Checked live (27 December 2026, the public Overpass, date 2026-12-27T19:00Z)

| Box | Lines | Cells | Pieces: country, subdivision, local code, GSS code (share of the box) | Cache | Time |
|---|---|---|---|---|---|
| Basel, 7.5 by 7.8 km | 36 | 6 | FR, FR-GES, FR-68 (14%); CH, CH-BS (48%); DE, DE-BW (14%); CH, CH-BL (23%) | 16 kB | 7 s |
| Christchurch | 0 | 1 | NZ, NZ-CAN (100%) | 0.2 kB | 3 s |
| Campione d'Italia (an enclave) | 7 | 3 | CH, CH-TI (91%); IT, IT-25, IT-CO (9%) | 6 kB | 4 s |
| The England and Scotland border at the coast | 18 | 4 | GB, GB-SCT, GB-SCB, S12000026 (34%); GB, GB-ENG, GB-NBL, E06000057 (35%); the sea off each (5%, 26%) with no local code | 130 kB | 5 s |
| Chesterfield and Sheffield | 5 | 2 | GB, GB-ENG, GB-DBY, E10000007 (66%); GB, GB-ENG, no local code, E47000002 (34%) | 36 kB | 4 s |

Times are for both queries. The cache size is mostly the coastline or border lines.

## Through the pipeline (27 December 2026)

Central Christchurch (`aois/christchurch-square.geojson`) with a profile that lists
`osm.boundaries`: `acquire` wrote the lock entry (no lines, one cell, 252 bytes
cached), and `build --until features` wrote `osm_boundaries.parquet` with one piece,
NZ and NZ-CAN, a polygon of 0.64 km² in EPSG:2193. A site with a border inside it has
not been built yet; Basel is the Phase 2 agent's `--style auto` test.

## Spike: `is_in` ignores the date (27 December 2026)

The Phase 2 agent asked for this check in review. A point in Strasbourg (48.58,
7.75), where the region changed from Alsace to Grand Est in 2016:

| Query as at | `rel[admin_level=4]` in a box | `is_in` at the point |
|---|---|---|
| 2014-06-01 | Alsace, FR-A | Grand Est, FR-GES |
| 2026-12-27 | Grand Est, FR-GES | Grand Est, FR-GES |
| no date | Grand Est, FR-GES | Grand Est, FR-GES |

The relation query follows the date; `is_in` answers from the current areas (the
response's `timestamp_areas_base`) and reports no error. So the cells query is sent
without a date, and the limit below is stated.

## Limits

- Countries that keep their `ISO3166-2` codes at level 3 give a null `iso3166_2`;
  the reader falls back to the country. Codes at level 5 or 6 are in
  `iso3166_2_local`.
- A metropolitan county (Sheffield above) has no `ISO3166-2` code at level 6, only the
  combined authority's GSS code at level 5.
- **The codes are as at the fetch, not the pinned date** (the spike above). The lines
  are dated. The cached answer, hashed in the lock, is the record, and a build from
  the same cache is reproducible. A fetch on another machine later gives the same
  bytes unless a containing boundary or one of its codes changed in between; then
  acquire fails as it does for changed tags ("restore the cached file or make the
  lock again"), and never silently uses the newer answer. Only area ids, levels and
  codes are compared, so renames and other edits do not trigger it.
- At sea, beyond territorial waters, a piece has no codes.
- More than 100 cells: the smallest are left out of the table, counted in the lock
  and the QA (`cells_left_out`), and a warning names the AOI. With levels 2 to 6 the
  largest count seen is 6 (Basel). A building in such a cell matches no piece.

## Licence

ODbL, credited only when the source is in the lock, as ADR 0131. A product built
without it (`--boundaries naturalearth`) carries no OpenStreetMap boundary data.
