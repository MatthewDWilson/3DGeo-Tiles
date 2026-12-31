# SPDX-License-Identifier: AGPL-3.0-or-later
"""Modelled ground under large buildings (#321, register row 59).

A global terrain model without LiDAR (GEDTM30, the corrected Copernicus model; ADR 0097,
ADR 0153) partly records large buildings as ground, so a mound stays inside their
outlines and can rise through the roof (Emmendingen: 11.6 m under a 19,014 m² hall).
Inside each mapped outline of at least :data:`MIN_AREA_M2`, where the ground is
modelled, the ground is replaced by a plane fitted to the ground in a ring around the
outline (least squares, so a slope stays a slope), and only lowered, never raised.
Observed
ground (a national survey) is never changed: an outline that lies mostly on observed
cells (ADR 0145) is left out.

Nothing here reads the clock or a global random state.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np
import shapely

#: Version of this rule, in the prepare stage's fingerprint where the ground is modelled.
VERSION = 1
#: Outlines smaller than this keep the modelled ground: their mounds are small
#: (median ground range 0.55 m over Emmendingen's 801 outlines, #321).
MIN_AREA_M2 = 2000.0
#: The outline is widened by this much before the fill: one cell of GEDTM30 (30 m),
#: whose mounds spread that far past the walls. At Emmendingen's 19,014 m² hall the
#: median ground inside fell from 210.9 m to 208.3 m with 3 m, and to 205.0 m with
#: 30 m, against 205.3 m in a ring 5 to 40 m outside it.
EDGE_M = 30.0
#: The plane under each outline is fitted to the ground in a ring this wide around it.
RING_M = 20.0
#: Cells are lowered only by more than this: the fill is not exact on a slope, and a
#: few centimetres either way are not a mound.
MIN_DROP_M = 0.5
#: An outline with more than this share of observed cells is left as it is.
MAX_OBSERVED_SHARE = 0.5


def flatten_under(
    dem: Path,
    dest: Path,
    outlines: Iterable[Any],
    observed_mask: Path | None = None,
) -> dict[str, Any]:
    """Write ``dest``: ``dem`` with the ground under large outlines filled from around
    them, lowered only. Returns counts for QA."""
    import rasterio
    from rasterio.features import rasterize

    with rasterio.open(dem) as ds:
        profile = ds.profile
        z = ds.read(1).astype(np.float64)
        transform = ds.transform
        nodata = ds.nodata
        bounds = shapely.box(*ds.bounds)
    res = abs(transform.a)
    obs = None
    if observed_mask is not None:
        with rasterio.open(observed_mask) as m:
            obs = m.read(1) == 1

    big = sorted(
        (g for g in outlines if g.area >= MIN_AREA_M2 and g.intersects(bounds)),
        key=lambda g: (round(g.area, 1), g.wkt[:64]),
    )
    kept, skipped_observed = [], 0
    for g in big:
        if obs is not None:
            cells = rasterize([(g, 1)], out_shape=z.shape, transform=transform, dtype="uint8")
            share = float(obs[cells == 1].mean()) if cells.any() else 0.0
            if share > MAX_OBSERVED_SHARE:
                skipped_observed += 1
                continue
        kept.append(g)

    stats: dict[str, Any] = {
        "min_area_m2": MIN_AREA_M2,
        "outlines": len(kept),
        "skipped_observed": skipped_observed,
        "lowered_max_m": 0.0,
        "lowered_cells": 0,
    }
    out = z
    if kept:
        from scipy import ndimage

        hole = rasterize(
            [(g.buffer(EDGE_M), 1) for g in kept],
            out_shape=z.shape,
            transform=transform,
            dtype="uint8",
        ).astype(bool)
        valid = np.isfinite(z) if nodata is None else (z != nodata) & np.isfinite(z)
        plane = np.full_like(z, np.inf)
        labels, n = ndimage.label(hole)
        ring_cells = max(1, round(RING_M / res))
        for k in range(1, n + 1):
            part = labels == k
            ring = ndimage.binary_dilation(part, iterations=ring_cells) & ~hole & valid
            iy, ix = np.nonzero(ring)
            if iy.size < 10:
                continue
            a = np.column_stack([np.ones(iy.size), ix * res, iy * res])
            coef = np.linalg.lstsq(a, z[iy, ix], rcond=None)[0]
            py, px = np.nonzero(part)
            plane[py, px] = coef[0] + coef[1] * px * res + coef[2] * py * res
        lower = hole & valid & (plane < z - MIN_DROP_M)
        out = np.where(lower, plane, z)
        drop = (z - out)[lower]
        stats["lowered_cells"] = int(lower.sum())
        stats["lowered_max_m"] = round(float(drop.max()), 2) if drop.size else 0.0
        stats["lowered_median_m"] = round(float(np.median(drop)), 2) if drop.size else 0.0
    with rasterio.open(dest, "w", **profile) as w:
        w.write(out.astype(profile["dtype"]), 1)
    return stats
