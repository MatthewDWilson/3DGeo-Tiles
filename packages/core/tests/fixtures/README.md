# Test fixtures

- `kaiapoi_small/` (M3): a 200 × 200 m clip of real open data in Kaiapoi (LiDAR LAZ, 1 m
  DEM/DSM, 0.16 m ortho, Overture buildings/segments/water). Cut by
  `scripts/make_fixture.py` from the M3 source lock; versions and sha256s in
  `fixture.json`; licences in its own `ATTRIBUTION.md` (CC BY 4.0 and ODbL).
- `synthetic/` (M3): a 20 × 20 m synthetic scene (ground, one building, one tree) for unit
  tests, made by `scripts/make_synthetic_fixtures.py`. No third-party content.
- Total size budget: **15 MB**, enforced by `tests/unit/test_repo_hygiene.py`.
