# ADR 0008: Validation (3d-tiles-validator) and viewer (CesiumJS + Playwright)

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D14, D15, §5.9

## Decision
- CesiumGS 3d-tiles-validator 0.6.1 (Node 22) must report 0 errors; warnings only from an allow-list.
- Static CesiumJS 1.148.x viewer with no ion token, tested headless with Playwright.

## M1 finding (verified 2026-12-09)
The validator CLI **exits 0 even when it reports errors** (a deliberately broken tileset gave `numErrors: 3`, exit 0). `3dgeo-tiles validate` and `three_dgeo_tiles.validator.run_validator` therefore always write a JSON report and fail on `numErrors > 0`. An integration test covers both the 0-error and the error case.

> **Note (2026-12-14):** no warning allow-list was built. `3dgeo-tiles validate` (`cli.py:validate`) and the QA report (`qa/report.py`) fail only on validator errors; warnings and infos are counted and reported, but never block (see the code).
