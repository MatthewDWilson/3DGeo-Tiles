# SPDX-License-Identifier: AGPL-3.0-or-later
"""Small generated tiling maps for close-up surface detail (workstream H, ADR 0110).

A product cannot hold fine grain in its per-tile ground textures (grain in a JPEG costs
far more than the size budget), so grain comes from maps a few kilobytes in size that
repeat every metre or two: a tangent-space normal map for lit terrain and roads, and a
grey speckle that multiplies a road's colour.

Everything here is generated, so no asset licence applies. The noise is value noise on a
lattice that wraps, hashed with integer arithmetic: the maps tile without a seam and
come out the same on every machine.
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from functools import cache

import numpy as np
import numpy.typing as npt
from PIL import Image

from three_dgeo_tiles.terrain.ground import _hash01

FloatArray = npt.NDArray[np.float32]

#: Version of the detail maps and of how the stages use them. It enters a stage's
#: fingerprint only where a style switches detail on. Bump it when that output changes.
DETAIL_VERSION = "1"

#: Octaves of the grain as (cells across the map, weight): coarse lumps down to grit.
OCTAVES: tuple[tuple[int, float], ...] = ((4, 0.2), (8, 0.3), (16, 0.3), (32, 0.2))


def tiling_noise(px: int, cells: int, seed: int) -> FloatArray:
    """(px, px) smooth value noise in [-1, 1] that repeats: ``cells`` lattice cells
    across, with the lattice wrapped at the edges."""
    if px % cells:
        raise ValueError(f"px ({px}) must be a multiple of cells ({cells})")
    t = (np.arange(px, dtype=np.float64) + 0.5) * cells / px
    i0 = np.floor(t).astype(np.int64)
    f = (t - i0).astype(np.float32)
    s = f * f * (3 - 2 * f)
    lu = np.arange(cells, dtype=np.int64)
    gu, gv = np.meshgrid(lu, lu)
    lat = _hash01(gu, gv, seed) * 2 - 1  # (cells, cells), rows = v
    a, b = i0 % cells, (i0 + 1) % cells
    rows = lat[a] * (1 - s)[:, None] + lat[b] * s[:, None]
    out: FloatArray = (rows[:, a] * (1 - s)[None, :] + rows[:, b] * s[None, :]).astype(np.float32)
    return out


def grain(px: int, seed: int, octaves: Sequence[tuple[int, float]] = OCTAVES) -> FloatArray:
    """(px, px) tiling grain with zero mean and unit standard deviation."""
    out = np.zeros((px, px), dtype=np.float32)
    for k, (cells, weight) in enumerate(octaves):
        if cells <= px // 2:
            out += float(weight) * tiling_noise(px, cells, seed * 7919 + k)
    out -= out.mean()
    std = float(out.std())
    return out / std if std > 0 else out


def _png(arr: npt.NDArray[np.uint8]) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, "PNG", optimize=True)
    return buf.getvalue()


@cache
def normal_map_png(px: int, period_m: float, relief_m: float, seed: int) -> bytes:
    """A tiling tangent-space normal map (PNG) of grain ``relief_m`` high (one standard
    deviation) on a surface that repeats every ``period_m``.

    glTF convention: red is +U (right in the image), green is up the image (towards
    row 0, so decreasing V), blue points out of the surface.
    """
    h = grain(px, seed) * np.float32(relief_m)
    step = period_m / px
    dhdu = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2 * step)
    # rows run down the image; "up" is towards row 0
    dhdup = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2 * step)
    n = np.dstack([-dhdu, -dhdup, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return _png(np.clip(np.rint((n * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8))


@cache
def wave_normal_png(px: int, tile_m: float, relief_m: float, seed: int) -> bytes:
    """The tangent-space normal map (PNG) of the water's ripple pattern
    (:func:`three_dgeo_tiles.textures.water_waves`), ``relief_m`` from trough to crest,
    repeating every ``tile_m`` (ADR 0117). ``px`` divides 256.

    It is made for the water layer's UVs, where V grows to the north, so the image's
    rows run north and its "up" is south. With the layer's east tangent (handedness
    +1) the bitangent is north: green is therefore the slope towards growing rows.
    """
    from three_dgeo_tiles.textures import water_waves

    # the ripple texture is 256 px a side: the same field, averaged down to px
    k = 256 // px
    h = water_waves(seed, 256).reshape(px, k, px, k).mean(axis=(1, 3)) * (relief_m / 2)
    step = tile_m / px
    dhdu = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2 * step)
    dhdn = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) / (2 * step)
    n = np.dstack([-dhdu, -dhdn, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return _png(np.clip(np.rint((n * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8))


@cache
def speckle_png(px: int, amplitude: float, seed: int) -> bytes:
    """A tiling grey speckle (PNG) that multiplies a surface's colour: white on
    average at its brightest grains, darker by up to about 2 x ``amplitude``."""
    g = np.clip(grain(px, seed, ((px // 8, 0.3), (px // 4, 0.3), (px // 2, 0.4))), -2.0, 2.0)
    v = 1.0 - amplitude * (g + 2.0) / 2.0  # 1 down to 1 - 2 * amplitude
    grey = np.clip(np.rint(v * 255), 0, 255).astype(np.uint8)
    return _png(np.dstack([grey, grey, grey]))


@cache
def speckle_gain(px: int, amplitude: float, seed: int) -> float:
    """What to multiply a colour by so that its mean under :func:`speckle_png` is the
    colour itself: the speckle only darkens, and a viewer reads it as sRGB."""
    v = np.asarray(Image.open(io.BytesIO(speckle_png(px, amplitude, seed))))[..., 0] / 255.0
    linear = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return float(1.0 / linear.mean())


def repeats(size_m: float, period_m: float) -> float:
    """How often a map of ``period_m`` repeats across ``size_m``: a whole number, so
    the map meets itself at tile edges."""
    return float(max(1, round(size_m / period_m)))


def level_normals(count: int) -> FloatArray:
    """(count, 3) normals in glTF space that point straight up (+Y)."""
    out: FloatArray = np.tile(np.asarray([0.0, 1.0, 0.0], dtype=np.float32), (count, 1))
    return out


def east_tangents(count: int) -> FloatArray:
    """(count, 4) tangents in glTF space for a ground-like surface whose U runs east
    (+X) and whose V runs south (+Z), as an image laid north-up on the ground: east,
    with handedness +1 (the bitangent, normal x tangent, then points north, which is
    up the image).

    The same tangent at every vertex costs almost nothing once compressed; a tangent
    per vertex cost more than the positions. It is exact for level normals. On a
    sloping road it is off the surface by the slope, a few degrees, which only skews
    the grain a little.
    """
    out: FloatArray = np.tile(np.asarray([1.0, 0.0, 0.0, 1.0], dtype=np.float32), (count, 1))
    return out
