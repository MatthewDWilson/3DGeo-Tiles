# ADR 0009: Coordinate pipeline and mandatory geoid guard

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D16, C1, C2, §5.1

## Decision
Processing in EPSG:2193 + EPSG:7839 (NZVD2016). Output in local ENU metres about one anchor (AOI centroid, H = 0), written to glTF as `(E, U, −N)`; each layer root carries the column-major ENU→ECEF transform. Heights become ellipsoidal through the NZGeoid2016 grid.

## M1 implementation and findings (verified 2026-12-09)
- Without `nz_linz_nzgeoid2016.tif`, PROJ 9.9.0 **silently** picks a ballpark vertical operation and returns h = H (spike: h − H = 0.000 m). With the grid it chooses `NZGD2000 to NZVD2016 height (2)` (`vgridshift`) and h − H = **12.168 m** at the AOI centre.
- `crs.assert_geoid_available()` fails hard unless: PROJ networking is off; `TransformerGroup.best_available` is true; the chosen pipeline contains `vgridshift` with `nz_linz_nzgeoid2016.tif`; and h − H at the AOI is in [11.9, 12.5] m.
- **Grid location:** `$THREEDGEO_DATA_DIR/proj` (default `~/3dgeo-data/proj`; override `THREEDGEO_PROJ_DIR`), provisioned by `pixi run fetch-geoid` (`projsync --file nz_linz_nzgeoid2016.tif --target-dir …`) and added to PROJ's search path with `pyproj.datadir.append_data_dir`. This keeps the grid outside the repo and outside `.pixi/` (which is rebuilt on reinstall). Grid sha256 on 2026-12-09: `b986261d778e30b52b7d9ae24280c704c280c13bb02e51f3dca65fa862d1f027` (5,232,082 bytes). CI caches the same directory.
- `PROJ_NETWORK=OFF` is set in pixi activation and in CI.
- PROJ 9.9.0 now registers the compound CRS as **EPSG:11460** ("NZGD2000 / NZTM 2000 + NZVD2016 height"); the plan noted it was unknown to PROJ 9.7.1. We keep using the explicit `EPSG:2193+7839` string.
- **Checksum (R1, dev issue 3):** the recorded sha256 is `crs.GEOID_GRID_SHA256`. A mismatch is a `doctor` **warning** only, because PROJ-data may republish the grid; the h − H range check is the gate.
