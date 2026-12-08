# ADR 0003: Platform (WSL2 + Docker Engine) and environment (pixi)

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D3, D4, §4

## Decision
- All work runs in WSL2 Ubuntu 24.04 on the ext4 filesystem, with Docker Engine inside WSL (not Docker Desktop).
- pixi (conda-forge) provides Python 3.12, GDAL, PDAL, PROJ and Node 22 from one binary stack, locked in `pixi.lock`. pip (pixi `pypi-dependencies`) is used only for packages not on conda-forge: manifold3d, pytest-playwright, cjio, and the editable core package.
- The core package's `pyproject.toml` lists no runtime dependencies, so pip never tries to build GDAL/PDAL from source.

## Versions resolved in M1 (linux-64, 2026-12-09)
Python 3.12.16, GDAL 3.13.3, PDAL 2.10.2, python-pdal 3.5.5, PROJ 9.9.0, pyproj 3.8.0, shapely 2.2.0, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, trimesh 5.2.2, fast-simplification 0.2.0, pygltflib 1.16.5, manifold3d 3.5.5, Node 22.23.5. All Appendix A versions were available; none needed substituting.

`mapbox_earcut` is pinned `2.1.*` in `pixi.toml` because the unconstrained solve picked 1.0.0.
