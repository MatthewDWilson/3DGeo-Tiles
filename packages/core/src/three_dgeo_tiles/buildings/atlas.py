"""Per-tile roof atlas from the ortho (§5.4 as amended in M10, ADR 0022).

For each L3 building tile, every observed roof gets a rectangle of the ortho around
its footprint (plus a margin), packed into one JPEG. glTF multiplies the texture by
COLOR_0, so each rectangle is stored divided by the roof's *ceiling* colour C (the
``percentile`` of its footprint pixels per channel, at least ``CEILING_MIN``), and the
roof's COLOR_0 is C: the product is the ortho again (pixels above C are clipped), and
COLOR_0 alone is a plausible roof colour where textures are not drawn. Unobserved
roofs map to a white block, so they show their COLOR_0 (the style fallback).

Packing is deterministic: rectangles sorted by (height desc, feature_id), shelves
left to right, a 2-pixel edge-replicated gutter against mipmap bleeding. If the
atlas would exceed ``max_px`` in height, every rectangle is downsampled by 2 and the
packing repeats.
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import rasterio
from PIL import Image
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.textures import JPEG_QUALITY

FloatArray = npt.NDArray[np.float64]
GUTTER = 2
WHITE = 8  # side of the white block for unobserved roofs
CEILING_MIN = 0.25  # avoid amplifying noise on very dark roofs


@dataclass(frozen=True)
class RoofImage:
    """One roof's normalised ortho rectangle: ``x0``/``ytop`` (NZTM of the top-left
    pixel corner), pixel size ``res``, the image (h, w, 3) in [0, 1], and ceiling C."""

    x0: float
    ytop: float
    res: float
    image: FloatArray
    ceiling: tuple[int, int, int, int]


def roof_image(
    ortho: Any, footprint: BaseGeometry, margin_m: float, percentile: float
) -> RoofImage | None:
    """The normalised ortho rectangle of one roof, or None when nothing is inside."""
    x0, y0, x1, y1 = footprint.bounds
    x0, y0, x1, y1 = x0 - margin_m, y0 - margin_m, x1 + margin_m, y1 + margin_m
    win = from_bounds(x0, y0, x1, y1, ortho.transform).round_offsets().round_lengths()
    if win.width < 1 or win.height < 1:
        return None
    rgb = ortho.read([1, 2, 3], window=win, boundless=True, fill_value=0).astype(np.float64)
    rgb = np.moveaxis(rgb, 0, -1) / 255.0
    t = ortho.window_transform(win)
    inside = ~geometry_mask([footprint], out_shape=rgb.shape[:2], transform=t)
    if not inside.any():
        return None
    c = np.percentile(rgb[inside], percentile, axis=0)
    c = np.maximum(c, CEILING_MIN)
    img = np.clip(rgb / c, 0.0, 1.0)
    ceiling = (*(round(float(v) * 255) for v in c), 255)
    return RoofImage(float(t.c), float(t.f), float(t.a), img, ceiling)  # type: ignore[arg-type]


@dataclass(frozen=True)
class Placement:
    col: int
    row: int
    scale: int  # downsampling factor applied to the roof image


@dataclass(frozen=True)
class Atlas:
    jpeg: bytes
    width: int
    height: int
    placements: dict[str, Placement]
    images: dict[str, RoofImage]

    def uv(self, fid: str | None, xy: FloatArray) -> FloatArray:
        """Texture coordinates of NZTM points on the roof of ``fid`` (None or an
        unplaced roof: the centre of the white block)."""
        if fid is None or fid not in self.placements:
            c = (WHITE / 2) / np.array([self.width, self.height])
            return np.tile(c, (len(xy), 1))
        p, im = self.placements[fid], self.images[fid]
        res = im.res * p.scale
        col = p.col + GUTTER + (xy[:, 0] - im.x0) / res
        row = p.row + GUTTER + (im.ytop - xy[:, 1]) / res
        return np.column_stack([col / self.width, row / self.height])


def _downsample(img: FloatArray, k: int) -> FloatArray:
    if k == 1:
        return img
    h, w = (img.shape[0] // k) * k, (img.shape[1] // k) * k
    if h == 0 or w == 0:
        return img[:1, :1]
    return img[:h, :w].reshape(h // k, k, w // k, k, 3).mean(axis=(1, 3))


def _pack(
    sizes: Sequence[tuple[str, int, int]], width: int
) -> tuple[dict[str, tuple[int, int]], int]:
    """Shelf packing of (key, h, w), already in order. Returns positions and height."""
    pos: dict[str, tuple[int, int]] = {}
    x = y = shelf = 0
    for key, h, w in sizes:
        if x + w > width and x > 0:
            y += shelf
            x = shelf = 0
        pos[key] = (x, y)
        x += w
        shelf = max(shelf, h)
    return pos, y + shelf


def build_atlas(images: dict[str, RoofImage], max_px: int) -> Atlas:
    """Pack ``images`` (feature_id -> roof image) into one JPEG atlas."""
    scale = 1
    while True:
        tiles = {k: _downsample(v.image, scale) for k, v in images.items()}
        padded = {k: np.pad(t, ((GUTTER, GUTTER), (GUTTER, GUTTER), (0, 0)), mode="edge")
                  for k, t in tiles.items()}  # fmt: skip
        sizes = sorted(((k, p.shape[0], p.shape[1]) for k, p in padded.items()),
                       key=lambda s: (-s[1], s[0]))  # fmt: skip
        area = sum(h * w for _, h, w in sizes) + (WHITE + GUTTER) ** 2
        widest = max((w for _, _, w in sizes), default=WHITE)
        width = min(max_px, max(widest, WHITE, int(np.ceil(np.sqrt(area) * 1.05))))
        width = (width + 3) // 4 * 4
        pos, height = _pack([("", WHITE, WHITE), *sizes], width)
        height = (height + 3) // 4 * 4
        if (height <= max_px and widest <= max_px) or all(
            min(v.image.shape[:2]) // scale <= 1 for v in images.values()
        ):
            break
        scale *= 2
    atlas = np.ones((max(height, WHITE), width, 3))
    for k, p in padded.items():
        c, r = pos[k]
        atlas[r : r + p.shape[0], c : c + p.shape[1]] = p
    img = Image.fromarray(np.clip(np.rint(atlas * 255), 0, 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=False, progressive=False)
    placements = {k: Placement(pos[k][0], pos[k][1], scale) for k in padded}
    return Atlas(buf.getvalue(), width, max(height, WHITE), placements, images)


def tile_atlas(
    ortho_path: str,
    roofs: Sequence[tuple[str, BaseGeometry]],
    *,
    margin_m: float,
    percentile: float,
    max_px: int,
) -> Atlas:
    """The atlas of one tile's observed roofs (feature_id, footprint)."""
    images: dict[str, RoofImage] = {}
    with rasterio.open(ortho_path) as ortho:
        for fid, fp in sorted(roofs, key=lambda t: t[0]):
            im = roof_image(ortho, fp, margin_m, percentile)
            if im is not None:
                images[fid] = im
    return build_atlas(images, max_px)
