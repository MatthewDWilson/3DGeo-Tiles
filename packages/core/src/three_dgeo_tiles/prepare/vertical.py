# SPDX-License-Identifier: AGPL-3.0-or-later
"""Height sources in another datum than the build's (ADR 0145).

A build has one vertical datum, its region's. A source whose horizontal or vertical CRS
differs is converted with PROJ, from the source's compound CRS to the region's
(:func:`source_srs`, ``Region.processing_crs``).

GDAL and PDAL use PROJ's C library, which does not see pyproj's search path. Without our
grid directory on its path, PROJ drops the vertical step without a word: spiked on
28 December 2026, a 250 m LN02 raster warped to EGM2008 came out at 250.0 m without the
path and at 249.495 m with it. So every process that converts calls
:func:`use_grids` first, and :func:`expected_shift` gives the grid-based shift at a
point, which the caller compares with what GDAL or PDAL produced.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path
from typing import Any

from three_dgeo_tiles import crs

#: Largest difference allowed between PROJ's grid shift and what GDAL or PDAL applied.
SHIFT_TOLERANCE_M = 0.02


class DatumError(RuntimeError):
    """A height source cannot be converted to the build's datum with its grid."""


def use_grids() -> None:
    """Put our PROJ grid directory, then PROJ's own data, on GDAL's and PDAL's search
    path in this process (idempotent; call in each worker)."""
    from osgeo import osr

    from three_dgeo_tiles.config import proj_grid_dir

    base = Path(sys.prefix) / "share" / "proj"
    osr.SetPROJSearchPaths([str(proj_grid_dir().expanduser()), str(base)])


def source_srs(entry: Any) -> str | None:
    """The source's compound CRS (``EPSG:2056+5728``), or ``None`` when it is already the
    build's (or does not say)."""
    reg = crs.region()
    h = entry.crs or reg.horizontal_crs
    v = entry.vertical_crs or reg.vertical_crs
    if h == reg.horizontal_crs and v == reg.vertical_crs:
        return None
    return f"{h}+{v.split(':')[1]}"


def expected_shift(src_srs: str, x: float, y: float, z: float = 0.0) -> float:
    """The height change PROJ's best (grid-based) operation makes at ``(x, y, z)`` in
    ``src_srs``. Raises :class:`DatumError` when that operation's grid is missing."""
    import pyproj
    from pyproj.transformer import TransformerGroup

    crs.register_grid_dir()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        group = TransformerGroup(src_srs, crs.region().processing_crs, always_xy=True)
    if not group.best_available or not group.transformers:
        missing = [g.short_name for op in group.unavailable_operations for g in op.grids]
        raise DatumError(
            f"{src_srs} -> {crs.region().processing_crs}: the grid-based conversion is not "
            f"available (missing {', '.join(missing) or 'grids'}); fetch the grid into "
            "$THREEDGEO_DATA_DIR/proj"
        )
    t: pyproj.Transformer = group.transformers[0]
    return float(t.transform(x, y, z)[2] - z)


def check_shift(src_srs: str, x: float, y: float, z: float, got_z: float) -> float:
    """Compare a converted height with PROJ's grid shift; return the shift. Raises
    :class:`DatumError` when they differ by more than :data:`SHIFT_TOLERANCE_M` (PROJ
    dropped the vertical step)."""
    want = expected_shift(src_srs, x, y, z)
    if abs((got_z - z) - want) > SHIFT_TOLERANCE_M:
        raise DatumError(
            f"{src_srs}: the height changed by {got_z - z:+.3f} m, PROJ's grid gives "
            f"{want:+.3f} m; the vertical step was not applied"
        )
    return want
