# SPDX-License-Identifier: AGPL-3.0-or-later
"""Procedural roofs (ADR 0031, issue #31).

The orthophoto is evidence only: it gives a roof its colour (``colour.roof_colour``)
where that colour is reliable, and never its texture. On tall buildings the imagery
is not true-ortho, so a footprint shows the roof shifted and the building's own
facades (layover); there the colour is used only when the footprint's pixels agree
(a small luminance spread), otherwise the style's roof palette applies.

Every LoD2.2 or LoD1 roof gets a shared, seamlessly tiling texture by pattern:

- ``corrugated``: profiled metal, ribs running down the slope;
- ``tile``: courses of tiles across the slope, staggered;
- ``membrane``: a flat roof's membrane with seams and mottling;
- ``gravel``: a flat roof's ballast.

The pattern comes from the roof's slope, its building's facade group and its colour,
with the weights in the style (``building.roof_texture``) and a random generator
seeded by the feature ID, so a building keeps its roof between builds (§5.10).

Texture coordinates are metric: on a sloped face ``v`` runs down the slope and ``u``
along the eave; on a flat face they follow the footprint's main axis.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

FloatArray = npt.NDArray[np.float64]

ROOF_PATTERNS = ("corrugated", "tile", "membrane", "gravel")
#: Faces flatter than this are "flat" for the pattern choice and the UV frame.
FLAT_DEG = 8.0
#: Layover (ADR 0031): from this height, the ortho colour is used only when the
#: footprint's luminance interquartile range is at most ``TALL_MAX_SPREAD``. Measured on
#: Christchurch: median spread 0.08 below 10 m, 0.10 at 10-25 m, 0.18 at 25-50 m.
TALL_M = 20.0
#: Reddish pitched roofs: tile weight multiplier (evidence, not a rule).
REDDISH_TILE_BOOST = 3.0
TALL_MAX_SPREAD = 0.12


def roof_slope_deg(
    xyz: FloatArray, tris: npt.NDArray[np.int64], roof: npt.NDArray[np.bool_]
) -> float:
    """Area-weighted mean slope (degrees) of the roof triangles; 0 without any."""
    if not roof.any():
        return 0.0
    p = xyz[tris[roof]]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(n, axis=1)
    ok = area > 1e-9
    if not ok.any():
        return 0.0
    cos = np.abs(n[ok, 2]) / area[ok]
    slope = np.degrees(np.arccos(np.clip(cos, 0.0, 1.0)))
    return float(np.average(slope, weights=area[ok]))


def is_reddish(rgba: tuple[int, ...]) -> bool:
    """Terracotta or brick-red tiles: red clearly above green and blue."""
    r, g, b = (float(v) for v in rgba[:3])
    return r > 1.15 * g and r > 1.25 * b and r > 70


def roof_pattern(
    rng: np.random.Generator,
    spec: Mapping[str, Any],
    slope_deg: float,
    group: str,
    rgba: tuple[int, ...],
) -> str:
    """The roof pattern for one building (see the module docstring).

    ``spec`` is the style's ``building.roof_patterns``: ``{"flat": {pattern: weight},
    "pitched": {...}, "by_group": {group: {"flat": ..., "pitched": ...}}}``. On a
    reddish pitched roof the tile weight is multiplied by ``REDDISH_TILE_BOOST``: red
    roofs are often tiles, but red-painted steel is common too.
    """
    kind = "flat" if slope_deg < FLAT_DEG else "pitched"
    weights = dict((spec.get("by_group") or {}).get(group, {}).get(kind) or spec[kind])
    if kind == "pitched" and "tile" in weights and is_reddish(rgba):
        weights["tile"] = weights["tile"] * REDDISH_TILE_BOOST
    names: list[str] = sorted(weights)
    w = np.asarray([float(weights[k]) for k in names])
    return names[int(rng.choice(len(names), p=w / w.sum()))]


def main_axis(footprint: BaseGeometry) -> FloatArray:
    """Unit vector along the longer side of the footprint's minimum rotated rectangle."""
    rect = shapely.minimum_rotated_rectangle(footprint)
    c = np.asarray(rect.exterior.coords)[:3]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    e = e1 if np.hypot(*e1) >= np.hypot(*e2) else e2
    length = float(np.hypot(*e))
    return np.asarray([1.0, 0.0]) if length < 1e-9 else e / length


def roof_uv(tri_xyz: FloatArray, axis: FloatArray, tile_m: float) -> FloatArray:
    """(k, 3, 2) texture coordinates of roof triangles (k, 3, 3), in units of
    ``tile_m``, in coordinates local to the building (float32 UVs lose precision at
    projected-CRS magnitudes).

    Sloped faces: ``v`` down the slope, measured along the face (so tiles keep their
    size on steep roofs), and ``u`` along the eave. Flat faces: ``u`` along ``axis``
    (the footprint's main axis) and ``v`` across it.
    """
    n = np.cross(tri_xyz[:, 1] - tri_xyz[:, 0], tri_xyz[:, 2] - tri_xyz[:, 0])
    length = np.linalg.norm(n, axis=1)
    n = n / np.where(length > 1e-12, length, 1.0)[:, None]
    horiz = np.hypot(n[:, 0], n[:, 1])
    flat = np.degrees(np.arctan2(horiz, np.abs(n[:, 2]))) < FLAT_DEG
    # Downslope direction (horizontal), and the eave direction across it.
    down = np.where(
        flat[:, None], np.asarray([[-axis[1], axis[0]]]),
        n[:, :2] / np.where(horiz > 1e-12, horiz, 1.0)[:, None],
    )  # fmt: skip
    eave = np.column_stack([-down[:, 1], down[:, 0]])
    xy = tri_xyz[:, :, :2]
    u = np.einsum("kvi,ki->kv", xy, eave)
    v_h = np.einsum("kvi,ki->kv", xy, down)
    cos = np.where(flat, 1.0, np.abs(n[:, 2]))
    v = v_h / np.maximum(cos, 0.2)[:, None]  # distance along the face
    return np.stack([u, v], axis=-1) / tile_m
