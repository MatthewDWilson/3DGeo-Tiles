# SPDX-License-Identifier: AGPL-3.0-or-later
"""An observed height raster over a modelled fallback, blended at the seam (ADR 0145).

Both rasters are on the build's grid and datum already. Where the observed one has data
it wins; within ``seam_m`` of the edge of its data, the two are mixed linearly by the
distance from that edge, so that the ground does not step where the national survey
ends. Outside it, the fallback alone.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def seam_weight(observed_valid: npt.NDArray[np.bool_], res_m: float, seam_m: float) -> FloatArray:
    """Weight of the observed raster per cell: 0 outside its data, rising linearly to 1
    at ``seam_m`` inside the edge of its data."""
    from scipy.ndimage import distance_transform_edt

    if not observed_valid.any():
        return np.zeros(observed_valid.shape)
    if observed_valid.all() or seam_m <= 0:
        return observed_valid.astype(np.float64)
    inside = distance_transform_edt(observed_valid) * res_m  # metres to the nearest gap
    return np.where(observed_valid, np.clip(inside / seam_m, 0.0, 1.0), 0.0)


def blend(
    observed: FloatArray,
    fallback: FloatArray,
    nodata: float,
    res_m: float,
    seam_m: float,
) -> tuple[FloatArray, npt.NDArray[np.bool_], dict[str, Any]]:
    """``(heights, observed_valid, stats)``: the observed raster over the fallback,
    blended across ``seam_m``. A cell with neither is ``nodata``. ``stats``: the share of
    cells from each source and the step between them along the seam (median and 95th
    percentile of |observed - fallback| on the observed side's edge cells)."""
    ov = observed != nodata
    fv = fallback != nodata
    w = seam_weight(ov, res_m, seam_m)
    out = np.full(observed.shape, nodata, dtype=np.float64)
    both = ov & fv
    out[both] = w[both] * observed[both] + (1.0 - w[both]) * fallback[both]
    only_o = ov & ~fv
    out[only_o] = observed[only_o]
    only_f = fv & ~ov
    out[only_f] = fallback[only_f]
    edge = both & (w > 0) & (w <= max(res_m / seam_m, 1e-9) * 1.5) if seam_m > 0 else both
    step = np.abs(observed[edge] - fallback[edge]) if edge.any() else np.zeros(0)
    n = float(observed.size)
    stats = {
        "observed_share": round(float(ov.sum()) / n, 6),
        "fallback_share": round(float((fv & ~ov).sum()) / n, 6),
        "seam_cells": int(edge.sum()),
        "seam_step_median_m": round(float(np.median(step)), 3) if step.size else None,
        "seam_step_p95_m": round(float(np.percentile(step, 95)), 3) if step.size else None,
    }
    return out, ov, stats
