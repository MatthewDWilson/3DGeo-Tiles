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
    inner = footprint.buffer(-SHRINK_M)
    if inner.is_empty:
        return ROOF_FALLBACK_RGBA, 0
    win, t = geom_window(ortho, inner)
    rgb = ortho.read([1, 2, 3], window=win, boundless=True, fill_value=0).astype(np.float64)
    mask = ~geometry_mask([inner], out_shape=rgb.shape[1:], transform=t)
    px = rgb[:, mask].T / 255.0  # (n, 3)
    if not len(px):
        return ROOF_FALLBACK_RGBA, 0
    lum = px @ np.array([0.2126, 0.7152, 0.0722])
    px = px[lum >= SHADOW_LUMINANCE]
    if len(px) < MIN_PIXELS:
        return ROOF_FALLBACK_RGBA, len(px)
    med = np.median(px, axis=0) * 255
    r, g, b = (round(float(v)) for v in med)
    return (r, g, b, 255), len(px)
