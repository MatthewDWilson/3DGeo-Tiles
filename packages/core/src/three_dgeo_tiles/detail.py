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
from typing import Any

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


#: Version of the roof normal maps and of the tangents written with them (ADR 0118).
#: It enters the buildings fingerprint only where a style sets roof relief.
ROOF_NORMAL_VERSION = "1"


def roof_height(pattern: str, px: int, seed: int) -> FloatArray:
    """(px, px) height of one tile of a roof pattern, 0 to 1, laid out as the roof
    texture of the same pattern (``three_dgeo_tiles.textures.roof``): columns along
    the eave, rows down the slope (row 0 is the upslope edge)."""
    row, col = np.meshgrid(np.arange(px) + 0.5, np.arange(px) + 0.5, indexing="ij")
    u = col / px
    up = 1.0 - row / px  # the texture's own v: 0 at the bottom (downslope) row
    if pattern == "corrugated":
        h = 0.5 + 0.5 * np.cos(2 * np.pi * 6 * u)  # 6 ribs a tile, as the texture
    elif pattern == "tile":
        course = up * 4
        r = np.floor(course)
        cv = course % 1.0  # 0 at a tile's lower edge
        cu = (u * 5 + 0.5 * (r % 2)) % 1.0
        # each tile is highest at its lower edge, where it laps the course below,
        # and gently arched across; the joints between tiles are grooves
        h = 0.7 * (1.0 - cv) + 0.3 * np.sin(np.pi * cu)
    elif pattern == "membrane":
        d = np.abs(((u * 2) % 1.0) - 0.5)  # 0.5 at a seam
        h = np.exp(-(((0.5 - d) / 0.012) ** 2)) + 0.15 * (grain(px, seed) + 2) / 4
    elif pattern == "gravel":
        h = (np.clip(grain(px, seed, ((px // 4, 0.4), (px // 2, 0.6))), -2, 2) + 2) / 4
    else:
        raise ValueError(f"unknown roof pattern {pattern!r}")
    out: FloatArray = np.clip(h, 0.0, 1.0).astype(np.float32)
    return out


@cache
def roof_normal_png(pattern: str, px: int, tile_m: float, relief_m: float, seed: int) -> bytes:
    """The tangent-space normal map (PNG) of a roof pattern ``relief_m`` high on a
    tile ``tile_m`` across, for the roof texture's UVs (ADR 0118). glTF convention,
    as :func:`normal_map_png`. Slopes are capped at 60 degrees, so a step between
    courses stays a shaded edge."""
    h = roof_height(pattern, px, seed) * np.float32(relief_m)
    step = tile_m / px
    cap = float(np.tan(np.radians(60.0)))
    dhdu = np.clip((np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2 * step), -cap, cap)
    dhdup = np.clip((np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) / (2 * step), -cap, cap)
    n = np.dstack([-dhdu, -dhdup, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return _png(np.clip(np.rint((n * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8))


def uv_tangents(
    positions: npt.NDArray[np.floating[Any]],
    uvs: npt.NDArray[np.floating[Any]],
    normals: npt.NDArray[np.floating[Any]],
) -> FloatArray:
    """(3k, 4) glTF tangents of k unindexed triangles from their positions (3k, 3),
    texture coordinates (3k, 2) and unit normals (3k, 3), all in one right-handed
    frame.

    The tangent is the direction in which U grows, made perpendicular to the normal.
    The handedness w is +1 or -1 so that the bitangent, cross(N, T) * w, points up the
    image: the way V falls (glTF images have V = 0 at the top). A triangle with no
    UV area gets a tangent across its normal and w = +1.
    """
    p = np.asarray(positions, dtype=np.float64).reshape(-1, 3, 3)
    t = np.asarray(uvs, dtype=np.float64).reshape(-1, 3, 2)
    n = np.asarray(normals, dtype=np.float64).reshape(-1, 3, 3)[:, 0]
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    d1, d2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    ok = np.abs(det) > 1e-12
    inv = 1.0 / np.where(ok, det, 1.0)
    dpdu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * inv[:, None]
    dpdv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) * inv[:, None]
    tan = dpdu - n * np.einsum("ki,ki->k", dpdu, n)[:, None]
    length = np.linalg.norm(tan, axis=1)
    ok &= length > 1e-9
    # fallback: any direction across the normal
    ref = np.where((np.abs(n[:, 2]) < 0.9)[:, None], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0])
    alt = np.cross(ref, n)
    alt /= np.linalg.norm(alt, axis=1, keepdims=True)
    tan = np.where(ok[:, None], tan / np.where(length > 1e-9, length, 1.0)[:, None], alt)
    w = np.where(ok & (np.einsum("ki,ki->k", np.cross(n, tan), dpdv) > 0), -1.0, 1.0)
    out: FloatArray = np.repeat(np.column_stack([tan, w]), 3, axis=0).astype(np.float32)
    return out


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
