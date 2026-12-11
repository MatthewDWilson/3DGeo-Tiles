"""Shared procedural tiling textures (§5.4 as amended in M10, ADR 0021).

The textures are near white: glTF multiplies the base-colour texture by COLOR_0, so
the style's per-feature colour stays the colour and the texture adds detail. They
tile seamlessly (every filter wraps) and are deterministic: a fixed PCG64 seed, SciPy
filters and Pillow's JPEG encoder at a fixed quality. Features that carry them are
``synthetic_appearance = 1``.
"""

from __future__ import annotations

import io
from functools import cache

import numpy as np
import numpy.typing as npt
from PIL import Image
from scipy import ndimage

JPEG_QUALITY = 85


def _field(rng: np.random.Generator, size: int, sigma: float) -> npt.NDArray[np.float64]:
    """Wrapped Gaussian-filtered white noise, scaled to [0, 1]."""
    f = ndimage.gaussian_filter(rng.standard_normal((size, size)), sigma, mode="wrap")
    lo, hi = f.min(), f.max()
    return np.asarray((f - lo) / (hi - lo) if hi > lo else f * 0, dtype=np.float64)


def _jpeg(rgb: npt.NDArray[np.float64]) -> bytes:
    img = Image.fromarray(np.clip(np.rint(rgb * 255), 0, 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=False, progressive=False)
    return buf.getvalue()


@cache
def foliage(seed: int = 0, size: int = 256, contrast: float = 0.45) -> bytes:
    """Leaf clumps: bright tops of clumps, dark gaps between them, fine speckle, and a
    slight yellow-green shift in the lit parts. Mean brightness about 0.8."""
    rng = np.random.Generator(np.random.PCG64(seed))
    clumps = _field(rng, size, size / 32)  # clumps about 1/16 of the tile
    leaves = _field(rng, size, size / 128)  # single leaves
    tint = _field(rng, size, size / 12)
    shade = 0.55 * clumps + 0.45 * leaves
    shade = np.clip((shade - 0.5) * 1.8 + 0.5, 0.0, 1.0)  # sharper clump edges
    lum = 1.0 - contrast * (1.0 - shade)
    rgb = np.stack([lum, lum, lum], axis=-1)
    warm = 0.06 * (tint - 0.5)
    rgb[..., 0] *= 1.0 + warm
    rgb[..., 2] *= 1.0 - warm
    return _jpeg(rgb)
