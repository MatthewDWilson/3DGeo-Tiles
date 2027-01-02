# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bounding volumes (plan §5.1).

Layer tilesets use ``box`` volumes in the anchor's ENU frame, in tileset (z-up)
axes, computed from the actual vertices. The root tileset uses ``region``
(radians, ellipsoidal heights), which ignores transforms.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.crs import Anchor, ecef_to_geodetic, enu_to_ecef

#: Boxes are padded by this much and rounded outward to whole millimetres.
PAD_M = 0.01


@dataclass(frozen=True)
class Box:
    """Axis-aligned box in ENU metres (z-up)."""

    min: tuple[float, float, float]
    max: tuple[float, float, float]

    @classmethod
    def from_points(cls, enu: npt.ArrayLike) -> Box:
        p = np.asarray(enu, dtype=np.float64).reshape(-1, 3)
        if len(p) == 0:
            raise ValueError("cannot bound an empty point set")
        lo, hi = p.min(axis=0), p.max(axis=0)
        return cls(
            (float(lo[0]), float(lo[1]), float(lo[2])),
            (float(hi[0]), float(hi[1]), float(hi[2])),
        )

    @staticmethod
    def union(boxes: Iterable[Box]) -> Box:
        bs = list(boxes)
        if not bs:
            raise ValueError("union of no boxes")
        lo = np.min([b.min for b in bs], axis=0)
        hi = np.max([b.max for b in bs], axis=0)
        return Box(
            (float(lo[0]), float(lo[1]), float(lo[2])),
            (float(hi[0]), float(hi[1]), float(hi[2])),
        )

    def contains(self, other: Box, tol: float = 1e-6) -> bool:
        return all(self.min[i] - tol <= other.min[i] for i in range(3)) and all(
            other.max[i] <= self.max[i] + tol for i in range(3)
        )

    def corners(self) -> npt.NDArray[np.float64]:
        lo, hi = self.min, self.max
        return np.array(
            [[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        )

    def padded(self, pad: float = PAD_M) -> Box:
        lo = [math.floor((v - pad) * 1000) / 1000 for v in self.min]
        hi = [math.ceil((v + pad) * 1000) / 1000 for v in self.max]
        return Box((lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2]))

    def to_3dtiles(self) -> list[float]:
        """3D Tiles ``box``: centre then three half-axis vectors (padded, mm-rounded)."""
        b = self.padded()
        c = [(b.min[i] + b.max[i]) / 2 for i in range(3)]
        h = [(b.max[i] - b.min[i]) / 2 for i in range(3)]
        vals = [c[0], c[1], c[2], h[0], 0.0, 0.0, 0.0, h[1], 0.0, 0.0, 0.0, h[2]]
        return [round(v, 4) + 0.0 for v in vals]


def region_from_box(box: Box, anchor: Anchor) -> list[float]:
    """3D Tiles ``region`` [west, south, east, north, minH, maxH] enclosing an ENU box.

    The box corners are converted to geodetic coordinates. A flat ENU box face bulges
    below the ellipsoid tangent plane by at most d^2/2R (under 1 m for d < 3.5 km),
    so the heights get a 1 m margin and the angles a small one.
    """
    geo = ecef_to_geodetic(enu_to_ecef(box.padded().corners(), anchor))
    lon, lat, h = np.radians(geo[:, 0]), np.radians(geo[:, 1]), geo[:, 2]
    eps = 1e-7  # radians, about 0.6 m
    return [
        round(float(lon.min()) - eps, 10),
        round(float(lat.min()) - eps, 10),
        round(float(lon.max()) + eps, 10),
        round(float(lat.max()) + eps, 10),
        round(float(h.min()) - 1.0, 3),
        round(float(h.max()) + 1.0, 3),
    ]
