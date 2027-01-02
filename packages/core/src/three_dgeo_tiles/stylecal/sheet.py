# SPDX-License-Identifier: AGPL-3.0-or-later
"""Evidence contact sheet: orthophoto crops of sampled features beside their measured
colour and the calibrated palette colour nearest to it (ADR 0027)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from rasterio.features import geometry_mask

from three_dgeo_tiles.stylecal import Rasters, Samples, _window, hex_to_rgb, rgb_to_lab

CELL = 112
SWATCH = 16
MAX_HALF_M = 30.0


def _crop(rasters: Rasters, sample_geom: object, pad_m: float) -> Image.Image:
    g = sample_geom
    x0, y0, x1, y1 = g.bounds  # type: ignore[attr-defined]
    side = max(x1 - x0, y1 - y0) / 2 + pad_m
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if side > MAX_HALF_M:  # large polygons (rivers): a window on an interior point
        side = MAX_HALF_M
        cx, cy = g.representative_point().coords[0]  # type: ignore[attr-defined]
    win = _window(rasters.ortho, (cx - side, cy - side, cx + side, cy + side))
    if win is None:
        return Image.new("RGB", (CELL, CELL), (0, 0, 0))
    rgb = rasters.ortho.read([1, 2, 3], window=win)
    inside = ~geometry_mask(
        [g], out_shape=rgb.shape[1:], transform=rasters.ortho.window_transform(win)
    )
    edge = inside ^ np.roll(inside, 1, 0) | inside ^ np.roll(inside, 1, 1)
    img = np.moveaxis(rgb, 0, -1).copy()
    img[edge] = (255, 0, 255)  # sampled area outline
    return Image.fromarray(img).resize((CELL, CELL), Image.Resampling.LANCZOS)


def nearest(rgb: np.ndarray, palette: Sequence[str]) -> str:
    lab = rgb_to_lab(rgb)[0]
    pal = rgb_to_lab(np.stack([hex_to_rgb(c) for c in palette]))
    return palette[int(np.linalg.norm(pal - lab, axis=1).argmin())]


def contact_sheet(
    rasters: Rasters,
    samples: Samples,
    palettes: Mapping[str, Sequence[str]],
    path: Path,
    *,
    per_layer: int = 12,
    pad_m: Mapping[str, float] | None = None,
) -> int:
    """One row per layer, ``per_layer`` held-out samples spread over its strata.
    Under each crop: measured colour (left), nearest profile colour (right).
    Returns the number of crops."""
    pad = {"roof": 3.0, "road": 2.0, "tree": 2.0, "water": 2.0, **(pad_m or {})}
    layers = [layer for layer in ("roof", "road", "tree", "water") if layer in palettes]
    rows = []
    for layer in layers:
        held = [s for s in samples.items if s.layer == layer and s.split == "held"]
        strata = sorted({s.stratum for s in held})
        picked = []
        for i in range(per_layer):  # round-robin over strata, deterministic
            pool = [s for s in held if s.stratum == strata[i % len(strata)]] if strata else []
            j = i // max(1, len(strata))
            if j < len(pool):
                picked.append(pool[j * max(1, len(pool) // per_layer) % len(pool)])
        rows.append((layer, picked))
    w = per_layer * (CELL + 4) + 4
    h = len(rows) * (CELL + SWATCH + 22) + 4
    sheet = Image.new("RGB", (w, h), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)
    n = 0
    for r, (layer, picked) in enumerate(rows):
        y = 4 + r * (CELL + SWATCH + 22)
        draw.text(
            (4, y), f"{layer} (held-out): crop | measured | nearest profile colour", fill=(0, 0, 0)
        )
        for c, s in enumerate(picked):
            x = 4 + c * (CELL + 4)
            sheet.paste(_crop(rasters, s.geom, pad[layer]), (x, y + 14))
            meas = tuple(int(v) for v in np.round(s.rgb))
            near = tuple(int(v) for v in hex_to_rgb(nearest(s.rgb[None], palettes[layer])))
            draw.rectangle([x, y + 14 + CELL, x + CELL // 2 - 1, y + 14 + CELL + SWATCH], fill=meas)
            draw.rectangle(
                [x + CELL // 2, y + 14 + CELL, x + CELL - 1, y + 14 + CELL + SWATCH], fill=near
            )
            n += 1
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, quality=85)
    return n
