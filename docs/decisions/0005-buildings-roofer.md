# ADR 0005: Buildings: roofer for LOD2, own LOD1 baseline, no 3dfier

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D6, D7, D8, D18, §6.5, §6.6

## Decision
- LOD2: 3DBAG roofer (GPL-3.0) as a pinned binary (Docker fallback) run via subprocess; CityJSONSeq converted by our own converter.
- LOD1: our own percentile extrusion, also the fallback per building.
- 3dfier is not used (LoD0/1 only).
- LiDAR class 6 is not trusted; building points are derived by footprint overlay (HAG > 2 m).

## M1 note
roofer is installed in M6. Until then `3dgeo-tiles doctor` reports it as **pending** (not a failure). `doctor.ROOFER_REQUIRED` must be set to `True` in M6.
