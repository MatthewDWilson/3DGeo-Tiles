# SPDX-License-Identifier: AGPL-3.0-or-later
"""Building colours (plan §6.6 step 6, §5.10).

Roof: the median RGB of ortho pixels inside the footprint shrunk by 1 m, ignoring
shadow (luminance < 0.12). With fewer than 30 usable pixels the roof falls back to
the style colour. Facades are always style colours (``synthetic_appearance = 1``).

Until the style profile lands (M9, §5.10), the style colours are the constants below.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from rasterio.features import geometry_mask
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings.lod1 import geom_window

SHADOW_LUMINANCE = 0.12
MIN_PIXELS = 30
SHRINK_M = 1.0
#: Provisional style colours (RGBA 0-255) until styles/default.json (M9).
FACADE_RGBA = (222, 214, 198, 255)
ROOF_FALLBACK_RGBA = (120, 118, 116, 255)


def roof_colour(ortho: Any, footprint: BaseGeometry) -> tuple[tuple[int, int, int, int], int]:
    """(RGBA, usable pixel count). Falls back to the style roof colour below
    ``MIN_PIXELS``; ``ortho`` is an open rasterio dataset (RGB)."""
    rgba, n, _ = roof_evidence(ortho, footprint)
    return rgba, n


def roof_evidence(
    ortho: Any, footprint: BaseGeometry
) -> tuple[tuple[int, int, int, int], int, float]:
    """(RGBA, usable pixel count, luminance interquartile range) of the roof pixels.

    The spread tells a uniform roof (small) from a footprint that mixes roof, facade
    and street, as layover does on tall buildings (ADR 0031)."""
    inner = footprint.buffer(-SHRINK_M)
    if inner.is_empty:
        return ROOF_FALLBACK_RGBA, 0, 0.0
    win, t = geom_window(ortho, inner)
    rgb = ortho.read([1, 2, 3], window=win, boundless=True, fill_value=0).astype(np.float64)
    mask = ~geometry_mask([inner], out_shape=rgb.shape[1:], transform=t)
    px = rgb[:, mask].T / 255.0  # (n, 3)
    if not len(px):
        return ROOF_FALLBACK_RGBA, 0, 0.0
    lum = px @ np.array([0.2126, 0.7152, 0.0722])
    keep = lum >= SHADOW_LUMINANCE
    px, lum = px[keep], lum[keep]
    if len(px) < MIN_PIXELS:
        return ROOF_FALLBACK_RGBA, len(px), 0.0
    med = np.median(px, axis=0) * 255
    r, g, b = (round(float(v)) for v in med)
    q1, q3 = np.percentile(lum, [25, 75])
    return (r, g, b, 255), len(px), round(float(q3 - q1), 4)
