# ADR 0141: The official-sources catalogue and `--official-sources`

- **Status:** Proposed (28 December 2026). V1 plan item V3b.
- **Asked for by:** the owner, hub #41, 27 December 2026: "if a user ran with an official sources flag, we would have something to build from if they don't provide the source(s) list. We already did the searches, so I'm thinking here of transforming that into something that can inform the pipeline." Confirmed for v1.0 at 18:45 UTC: "The minimum level we are aiming for is that the pipeline runs anywhere globally, with fallbacks; users can control or add data, but our catalogue provides a good starting point. Version numbering and a date on the catalogue will help."
- **Related:** ADR 0079 (regions), ADR 0091 (taxa, for the pattern of a versioned data table), plan §3 and §5.2 (sources and the lock).

## Context

**How a build gets its sources today:**
- Each site has a hand-written source profile (`config/sources/profiles/<id>.yml`, 17 of them).
- A profile names a region (`config/regions/<id>.yml`: the horizontal CRS, the height system, the geoid grid and the tile grid) and a list of source ids.
- The ids point at 78 descriptors in `config/sources/defaults.yml`, each with an adapter, a role, a licence and adapter parameters.
- `resolve` turns the list into a lock of dated, hashed source versions; `acquire` downloads them. An optional source that fails is left out (0.212.0).

**So a new place needs three hand-written things:** a region, descriptors for its sources, and a profile. None of them exist for most of the world.

**What we already know:**
- The M12 agent's country scan (hub outbox `country-scan/<ISO3>.yml`, checked 19–20 December 2026) covers about 90 countries.
- **Per layer, each record gives:** coverage, resolution, years, access type, whether a key is needed, licence and licence URL, whether derived products may be redistributed, an attribution template, the adapter it would fit, a source URL, and a `verify` flag with notes.
- **Each country gets a route:** A, open LiDAR allowing derived products; B, open DEM, DSM or imagery only; C, global data only.
- `building-scan/` does the same for building datasets.

## Decision

### 1. A versioned, dated catalogue in the repository

```
config/sources/catalogue/
  catalogue.yml       # version (semver), date, schema version, the global fallbacks
  <ISO3>.yml          # one file per country: its entries
  catalogue.schema.json
```

- **What it holds:** metadata and links only, never data. It is our own text (from the scans), published under the repository's licence.
- **What stays out:** the agents' working notes (`verify_note`). An entry keeps only a short public `note`.
- **Version and date:** `catalogue.yml` carries `version` and `date`. Any change to an entry bumps the version (patch for a fix, minor for new entries or countries) and is recorded in a `CHANGELOG.md` beside it, as the tree library does.

**An entry** (validated by a pydantic model, `sources/catalogue.py`):

| Field | Meaning |
|---|---|
| `id` | unique, `<iso3>.<publisher>.<layer>[.<qualifier>]` |
| `country` | ISO 3166-1 alpha-3; `subdivisions`: optional ISO 3166-2 codes where the entry is regional |
| `role` | one of the existing source roles (`lidar`, `dem`, `dsm`, `imagery`, `buildings`, ...) |
| `title`, `publisher` | as published |
| `licence`, `licence_url`, `attribution` | as for a descriptor; `attribution` may be a template filled from the resolved dataset |
| `derived_ok` | `true` only where the licence is confirmed to allow redistributing derived products |
| `status` | `ok`, `verify` (a licence or access question is open), `manual` (order or portal only, no automatic access), `unsupported` (no adapter yet) |
| `key_env` | the environment variable of a needed key, or none |
| `coverage` | a CRS84 bounding box, optionally an outline file; `probe: true` where the adapter itself checks AOI coverage |
| `resolution_m`, `years` | for ranking and for the report |
| `checked` | the date the entry was last verified |
| `source` | how to get the data (section 2) |
| `priority` | an integer, for ties within a country (higher first) |

### 2. From an entry to a descriptor

An entry's `source` has one of two forms:
- **`descriptor`:** a complete source descriptor (adapter and params), as in `defaults.yml`, for services that cover a whole country in one place (swisstopo, Luxembourg ACT).
- **`discover`:** a *discoverer* plus its params. At resolve time, it finds the dataset covering the AOI and returns a complete descriptor. Discoverers are a small, new set of functions in `sources/discover.py`, each tested with mocked HTTP:
  - `stac_catalog`: a static STAC catalogue's collections, filtered by role pattern and AOI intersection, newest first (LINZ `nz-elevation` and `nz-imagery`);
  - `opentopography`: the OpenTopography catalogue API by bounding box (point clouds);
  - `tnm`: the USGS National Map products API by dataset and bounding box, keeping one project (3DEP point clouds and 1 m DEM);
  - more as the catalogue grows. An entry whose access has no adapter or discoverer is `unsupported`, so the catalogue also shows which adapters are worth writing next.

The returned descriptor is an ordinary `SourceDescriptor`, so resolving, locking, acquiring and crediting stay exactly as they are.

### 3. `--official-sources`

`3dgeo-tiles acquire --aoi <file> --official-sources` (and the API's `official_sources: true`) builds a profile when the user gives no source list.

**1. Region.**
- If the AOI lies in a hand-written region (NZ, CH, LU, the existing UTM regions), that region is used.
- Otherwise an **automatic UTM region** is used (section 4).

**2. Country.** The countries whose entries' coverage meets the AOI, from the entries' bounding boxes. An AOI may meet two countries.

**3. Candidates, per role** in the layer set (LiDAR points, DEM, DSM, imagery, buildings, plus the context layers): the country entries for that role that pass every gate:
- `status: ok`;
- `derived_ok: true`;
- a needed key is set (the check reads only whether the variable is set, never its value);
- an adapter or discoverer exists;
- the coverage meets the AOI.

**4. Choice.**
- Candidates are tried in order: priority, then finest resolution, then newest years, then id.
- The first that resolves with full AOI coverage is taken.
- A discoverer that finds nothing for the AOI, or a resolve that fails its coverage check, moves on to the next candidate.

**5. Fallback.** A role with no official source takes the **global fallback** named in `catalogue.yml`:
- Copernicus DEM GLO-30 for the DEM and DSM;
- Overture for buildings, transport, water, land use and infrastructure;
- OSM way tags;
- ESA WorldCover;
- the Meta canopy-height grid;
- EGM2008.

  These are today's no-key global sources. An optional role with no source is left out, as now.

**6. Output.**
- The chosen descriptors are written as an ordinary profile, `official_profile.yml`, beside the lock. The lock's `profile` is `official@<catalogue version>`.
- `coverage.md` lists, for each role, the entry taken and every entry passed over, with the reason: "licence not confirmed", "needs `X_API_KEY`", "manual order only", "no adapter", "does not cover the AOI".
- The user can edit the written profile and build from it like any other. A rebuild reads the lock, never the catalogue again, so a product does not change when the catalogue does.

**Precedence:** sources the user names (`--source <id>`, a profile, or a user sources file) always win, then catalogue entries, then the global fallback. A `verify` or `manual` entry can be included only by naming it.

### 4. The automatic UTM region

**What it is:** a region `utm-<zone><N|S>`, made from the AOI centroid when no hand-written region contains the AOI:
- horizontal CRS WGS 84 / UTM (EPSG:326zz or 327zz);
- heights on EGM2008 (EPSG:3855), from the PROJ-data grid already used by the Brazil and Luxembourg regions;
- a quadtree tile grid generated from the zone with the same rules as `config/tiling/`;
- traffic side from a small country table.

**How it is recorded:** it is generated, not written by hand, and recorded in full in the lock and the manifest, so the product is reproducible without the generator.

**Limits:**
- Datums other than WGS 84 (national realisations such as SIRGAS, ETRS89 or GDA2020) differ from WGS 84 by up to about 1–2 m in places, which matters when official sources are given in them. Where a country has an official source in a national CRS, its catalogue file names the hand-written region to use instead, and we write one.
- The automatic region is the fallback, not the target.

### 5. Freshness and checks

- **`checked`:** every entry has a `checked` date. `acquire --official-sources` warns when a chosen entry is older than a set age, 180 days by default.
- **`doctor --catalogue`:** opt-in, network. It probes every `ok` entry's endpoint and reports failures; it is never run in CI.
- **A failed entry falls back,** rather than failing the build (section 3, step 4).

### 6. What the product records

- **The lock and coverage report:** the lock pins the resolved sources as now; the catalogue version, date and the entry ids taken and skipped go in `coverage.md`.
- **The manifest:** adding the catalogue version to the manifest (`provenance.catalogue`) is an output contract change (plan §5.6). It waits for the contract freeze review (V6), together with the PROV export (V5b). Until then, it is recorded in the lock and the coverage report only.

## Order of work

1. **This ADR, the schema and the loader:**
   - `catalogue.yml`, the pydantic model and JSON schema, and validation tests;
   - NZ, CH and LU entries converted by hand from today's profiles;
   - the `stac_catalog` discoverer for LINZ.
2. **`--official-sources` with the global fallback:**
   - selection, gating, the written profile and the coverage report;
   - tests on a synthetic catalogue;
   - an end-to-end test on the Kaiapoi fixture's AOI, with mocked HTTP.
3. **The automatic UTM region**, and a test site outside every hand-written region, built from global sources alone.
4. **The `tnm` and `opentopography` discoverers;** US entries.
5. **The M12 agent converts the country scans in batches,** route A countries first:
   - each entry takes its licence fields from the scan, and `verify: true` records become `status: verify`;
   - each batch is a data-only PR that bumps the catalogue version.

## Consequences

- **A new place needs no hand-written files** to get a first build. It gets official data where we know of it and can use it, and global data elsewhere.
- **The catalogue goes stale:** endpoints move and licences change. The `checked` dates, the age warning and `doctor --catalogue` make that visible, and the fallback keeps builds running.
- **Licences:** only confirmed `derived_ok` entries are chosen automatically. Six scan records with open licence questions (Flanders LiDAR, South Africa NGI imagery, Costa Rica SNIT, Romania ANCPI, the Cyprus cadastre, Norway's point cloud) start as `verify`.
- **Coverage:** country-level bounding boxes are coarse. Regional LiDAR often covers only part of a country, so the first version relies on discoverers and resolve-time coverage checks. Outlines are added source by source.
- **Several countries in one AOI:** official sources from two countries are not mosaicked within one role. The first country's source that covers the whole AOI is taken; otherwise the global fallback is used. A per-role mosaic would be new work.
