# ADR 0059: CityStack/citypy spike: adopt concepts only

- **Status:** accepted (Phase 2 plan, workstream B3: "a one-day spike; adopt concepts only, unless it fits cleanly"). The agent's own design choice; no dependency is added.
- **Date:** 17 December 2026.

## What was examined
- **City Stack** (O. J. Post, TU Delft MSc thesis, 2024) and its command-line tool **citypy** (`github.com/OliverJPost/citypy`).
  - There is no separate package called citypy, and no citypy on PyPI (404). `ekalits/citypy` is a copy.
- **momepy** (pysal), as the established library for urban morphology.
- **Method:** the source code of both was read (cloned outside the repository). Neither was installed or run.
  - Auto mode blocked the throwaway environment, and the decision does not need a run.
  - The thesis PDF (about 145 MB) was not read. The typology below comes from the code.

## Findings
| | City Stack / citypy | momepy |
|---|---|---|
| Licence | GPL-3.0 (plain GPLv3 text). It may be combined with AGPL-3.0 (GPLv3 §13), but any vendored code would stay GPL. | BSD-3-Clause |
| State | 11 commits, last 2025-04-25, not on PyPI; installed with `poetry install` | Active; 1.0.0 released 2026-07-02, Python ≥ 3.12, shapely ≥ 2.1 |
| Dependencies | About 30 pinned, including momepy ^0.8 (the old class API, removed in 1.0), osmnx ^1.9, polars 0.20, catboost, dask, and bundled pre-trained models (`.gmm`, `.cbm`) | geopandas, shapely, libpysal, networkx |
| Inputs | `citypy download "<city>" "<country>"`: geocodes the place and downloads OSM or Overture, GHSL heights and an OpenTopography DEM. **The DEM needs an API key** (`acquire_raster.py`). Later steps read its own GeoPackage schema. | Any GeoDataFrames |
| CRS | **Forced to the local UTM zone** (`estimate_utm_crs()` in `download_cli.py` and `acquire_extents.py`); there is no option to keep NZTM, LV95 or LUREF | Keeps the input CRS. It does not check that the CRS is projected, so the caller must. |
| Unit | Buildings, streets, blocks, enclosures and tessellation, then a **100 m grid** (`gridify.create_grid(width=100)`) | Buildings, tessellation, blocks, streets |
| Typology | Two hard labels per 100 m cell, each the most-intersecting class smoothed by a 3×3 mode filter. **Street:** 13 clusters from an unsupervised Gaussian mixture. **Building:** 9 classes from a CatBoost model (apartments, big_commercial, complex, detached, filled_block, industrial, irregular_block, perimeter_block, terraced). | None; metrics only |

**How the typology compares with our 12 labels (ADR 0055):**
- **A different axis.** It classifies building arrangement and street pattern, for generating cities. Ours is LCZ-like: height, density, land cover and use.
- **Missing classes.** It has no vegetation, water, agricultural or paved-open classes, and height is not a class axis.
- **Hard labels.** Its labels come from a model trained on 43 cities, not from a probability mixture checked against an independent map.
- **Partial overlap.** The building classes overlap ours only in part: perimeter or filled block are compact; detached is open low-rise; industrial and big_commercial are large low-rise.

## Decisions
1. **No citypy dependency.** It breaks the project's rules:
   - it needs a key to build (CLAUDE.md: builds must succeed with no keys);
   - it forces UTM (ADR 0039: the region's CRS);
   - it downloads its own data, so it would not go through the source lock (plan §5.7);
   - its environment pins momepy 0.8, so it cannot share one with momepy 1.0;
   - it ships binary models, and it is dormant.
2. **Concepts adopted, for later work:**
   - **its building-form vocabulary** (detached, terraced, perimeter block, filled block, apartments, industrial, big commercial), as candidate *archetypes* for workstream C2 (building archetypes from form and context), computed from our own metrics;
   - **a 3×3 mode smoothing of the cell labels**, as an option to test in C1 if speckle in the label maps proves a problem. The current maps show isolated cells, but the mixture keeps their uncertainty, so nothing is smoothed now;
   - **enclosures and tessellation as an intermediate unit** between buildings and cells, if street blocks prove too coarse (Christchurch's large blocks agree least with LCZ; ADR 0058).
3. **momepy 1.0 is the library to use if one is needed.** It is BSD, active, keeps our CRS and works on our own GeoDataFrames: tessellation, enclosures, `shared_walls`, `building_adjacency`, `street_profile`.
   - It is not added now. The context metrics are simple and already computed directly.
   - If it is added later (C2 needs shared walls or street profile), the call sites check `crs.is_projected`, because momepy does not.

## Sources
- The thesis: https://repository.tudelft.nl/record/uuid:d6dc629c-c75e-4578-b1a1-8ac741133751
- https://github.com/OliverJPost/citypy: `pyproject.toml`, `LICENSE`, `citypy/cli/commands/download_cli.py`, `gridify.py`, `encode.py`, `citypy/acquire/acquire_raster.py`, `acquire_extents.py`
- https://github.com/OliverJPost/CityStack
- https://pypi.org/project/momepy/ (1.0.0, BSD-3-Clause)
- https://github.com/pysal/momepy
