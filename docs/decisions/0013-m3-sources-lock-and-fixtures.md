# ADR 0013: M3 details the plan leaves open (sources, lock, fixtures)

- **Status:** Accepted (2026-12-10, M3)
- **Plan:** §3, §5.7, §6.1, §7 M3, §8.1

## Decisions

1. **Imagery is recorded, not downloaded, by `acquire`.** For `stac_static` sources with
   `download: false` (both Waimakariri imagery collections), the lock holds each item's asset URL
   and its STAC `file:checksum` sha256, but no local path. `prepare` (M4) window-reads the COG
   overviews over HTTPS. This follows plan §3 ("overview reads at 0.16 m"). Downloading all 77
   items at 0.04 m would be about 10 GB. The fixture build proves the route works:
   `gdalbuildvrt` → `gdalwarp -ovr AUTO -tr 0.16` → `gdal_translate -b 1 -b 2 -b 3` reads a
   200 × 200 m window in under a second. The sources are RGBA (lossless WebP), so the alpha band
   must be dropped explicitly before JPEG/YCbCr output; `gdalwarp` alone keeps it.
2. **Candidate STAC items come from NZTopo50 sheet arithmetic, then each item's geometry is
   checked.** LINZ item ids are sheet tile names (`BW24_10000_0402`, `BW24_500_079029`). The
   naming was checked against the real listings: the 20 OpenTopography AOI tiles, the 2 DEM items
   and the 70 imagery items all match (`sources/nztiles.py`, unit tests). This needs a few dozen
   item requests instead of 1,273 per collection. Collections without a `sheet_scale` fall back to
   every item link.
3. **Coverage gate.** A STAC collection whose `capture-area.geojson` covers less than
   `min_coverage` (default 0.99) of the AOI fails `resolve`. A required source stops the run; an
   optional one is skipped and listed in `coverage.md`. For OpenTopography, the AOI tiles must
   equal the 20 names in plan §3. Missing names fail; extra names only warn.
4. **Checksums.** OpenTopography's S3 ETags are dummies, so LAZ sha256s come from our own
   download (`checksum_source: download`). Later `--lock` runs verify against them. LINZ assets use
   the STAC multihash (`1220` + sha256), checked on download. Every download is resumable
   (`Range` onto `.part`) and is checked for size and sha256 before it is renamed into place.
5. **Overture replay.** Overture keeps about two releases (plan C9). The cached GeoParquet
   extract (bbox of AOI plus halo, `ORDER BY id`) and its sha256 are therefore the replay record.
   `acquire --lock` reuses the cache. If the file is missing it re-queries the pinned release,
   fails clearly if that release has expired, and fails if a re-extract differs from the locked
   sha256.
6. **Lock portability and safety.** URLs in the lock are stripped of userinfo and
   credential-like query parameters, and the model rejects any URL that still has them. Paths
   are relative to `$THREEDGEO_DATA_DIR/sources`. `local_file` keeps its path template
   (`${PROJ_GRID_DIR}/…`), so a lock moves between machines. `retrieved_at` is the one wall-clock
   value; the lock is metadata, not a content file (§8.1.4).
7. **Credentials.** Descriptors name an environment variable only. The value is added to the
   request at send time and never stored. `SourceHTTPError` is raised outside the `except` block,
   so the httpx exception (whose text holds the full URL, key included) is not kept as
   `__context__`. Optional sources whose key is not set are skipped before any request.
   `lds_wfs` (LINZ building outlines) is described in `defaults.yml` but not built; it is not in
   the `nz-poc` profile (M10).
8. **Pasteable output** (operator request, 2026-12-10). All CLI output, `doctor` results (text and
   `--json`) and structlog lines pass through `display.tilde`. It replaces the home directory with
   `~`, matching whole path components only.
9. **Fixture window.** `kaiapoi_small` is E 1572110–1572310, N 5196840–5197040 (NZTM). It was
   chosen by scoring 25 m-spaced 200 m windows inside the AOI on Overture buildings, junctions of
   vehicle roads, and Kaiapoi River polygon share (5–35%). The winner has 56 buildings, a
   signal-controlled junction, 12.8% river, and riverside willows. It totals 1.95 MB (LAZ
   1.15 MB). `window.geojson` is deliberately not called `aoi.geojson`, to avoid confusion with the
   protected POC boundary.

## Consequences

- **M6 input:** the evidence report (check A) shows that many roof returns are class 1, not class 6,
  in this survey. 50% of class-1 points above 2 m HAG lie inside the 1 m-buffered footprints, which
  cover 18% of the AOI. Roof extraction should use class 1 and 6 above 2 m HAG inside footprints.
- **M4 input:** imagery is read remotely, so `prepare` needs the network unless a `local_file`
  override supplies the ortho.

> **Note (2026-12-14):** the `lds_wfs` adapter is now built (`sources/lds_wfs.py`, ADR 0045, dev PR 46). It serves `linz.parcels` (role `parcels`, optional, needs `LINZ_DATA_SERVICE_API_KEY`), which is in all four NZ profiles. `linz.building_outlines` still uses it in `defaults.yml` but is in no profile, and no stage reads its role (see ADR 0045 / the code).
