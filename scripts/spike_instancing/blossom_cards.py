# SPDX-License-Identifier: AGPL-3.0-or-later
"""Flower cards (blossom level 2): colour-preserving cutouts of flower photos.

Used by ``make_textures.py`` for texture entries of kind ``<kind>_blossom``. Like the
``needle`` cutout (the crop fitted into 512x512 RGBA, binary alpha), but the RGB is kept:
the library scales each card's flower pixels to the species' sourced blossom colour when it
loads the card (``instancing.card_to_colour``). Entry fields, all optional:

- ``background``: ``sky`` (default: bluer and greener than red by ``sky_br``/``sky_gr``,
  brighter than ``sky_lum``; ``clouds`` also drops bright unsaturated texels), ``border``
  (colour distance ``dist`` from the crop's edge median), ``dark`` (luminance under
  ``dark``) or ``flowers`` (keep bright texels that are neither leaf-green nor sky-blue).
- Mask clean-up: ``close``, ``max_hole``, ``min_area``, ``keep_largest``; edge unmixing
  from the sky colour ``decontam`` (``band``, ``alpha_cut``); ``erode``.
- Colour: ``despill`` (blue limited to the mean of red and green, plus
  ``despill_margin``), ``brightness`` (target mean luminance), ``saturation``.

Transparent texels take the mean opaque colour, so mipmaps do not bleed black or sky.
"""

from __future__ import annotations

import io
from typing import Any

import numpy as np
from PIL import Image
from scipy import ndimage

SIZE = 512
LUM = np.array([0.2126, 0.7152, 0.0722])


def background(rgb: np.ndarray, t: dict[str, Any]) -> np.ndarray:
    mode = t.get("background", "sky")
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if mode == "sky":
        bg = ((b - r) > t.get("sky_br", 0.12)) & ((g - r) > t.get("sky_gr", -0.02))
        bg &= rgb @ LUM > t.get("sky_lum", 0.0)  # sky is bright: dark twigs in blue light stay
        if t.get("clouds"):
            mx, mn = rgb.max(-1), rgb.min(-1)
            bg |= (rgb @ LUM > t.get("cloud_lum", 0.75)) & ((mx - mn) < t.get("cloud_sat", 0.08))
        return bg
    if mode == "border":
        edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        return np.linalg.norm(rgb - np.median(edge, axis=0), axis=-1) <= t.get("dist", 0.18)
    if (
        mode == "flowers"
    ):  # pale flowers on foliage: keep bright texels that are neither leaf-green nor sky-blue
        lum = rgb @ LUM
        fl = (
            (lum > t.get("flower_lum", 0.55))
            & ((g - np.maximum(r, b)) < t.get("flower_green", 0.06))
            & ((b - r) < t.get("flower_blue", 0.08))
        )
        return ~fl
    if mode == "dark":
        return rgb @ LUM < t.get("dark", 0.12)
    raise SystemExit(f"unknown background {mode}")


def cutout(im: Image.Image, t: dict[str, Any]) -> tuple[np.ndarray, dict[str, Any]]:
    im.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=np.float64) / 255
    fg = ~background(rgb, t)
    fg = ndimage.binary_opening(fg, iterations=1)  # specks
    if t.get("close", True):  # off for twiggy crowns: sky between twigs must stay open
        fg = ndimage.binary_closing(fg, iterations=1)
    holes = ndimage.binary_fill_holes(fg) & ~fg  # fill only small holes (sky between petals stays)
    lab, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, lab, range(1, n + 1))
        fg |= np.isin(lab, 1 + np.flatnonzero(sizes <= t.get("max_hole", 12)))
    lab, n = ndimage.label(fg)
    if n:
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, 1 + np.flatnonzero(sizes >= t.get("min_area", 40)))
        if t.get(
            "keep_largest"
        ):  # one subject only (e.g. a single candle): drop every other component
            fg = lab == 1 + int(np.argmax(sizes))
    if t.get("decontam", True):  # unmix the sky colour from texels near the background
        bgm = ~fg
        sky = np.median(rgb[bgm], axis=0)
        band = fg & (ndimage.distance_transform_edt(fg) <= t.get("band", 2.5))
        core = fg & ~band
        if core.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
            f = rgb[iy, ix]  # nearest core colour
            d = f - sky
            a = np.clip(((rgb - sky) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-4), 0, 1)
            near_bg = band & (ndimage.distance_transform_edt(~bgm) <= t.get("band", 2.5))
            fg = fg & ~(near_bg & (a < t.get("alpha_cut", 0.5)))
            fix = near_bg & fg
            rgb = rgb.copy()
            rgb[fix] = np.clip(sky + (rgb[fix] - sky) / np.maximum(a[fix], 0.5)[:, None], 0, 1)
    if t.get("erode", 0):
        fg = ndimage.binary_erosion(fg, iterations=t["erode"])
    if not fg.any() or fg.all():
        raise SystemExit(f"{t['file']}: cutout found no flowers (or no background)")
    if t.get("despill"):  # blue-spill suppression (red, pink, white flowers; not jacaranda)
        rgb = rgb.copy()
        rgb[..., 2] = np.minimum(
            rgb[..., 2], (rgb[..., 0] + rgb[..., 1]) / 2 + t.get("despill_margin", 0.0)
        )
    if "brightness" in t:  # uniform scale: hue and saturation kept
        cur = (rgb @ LUM)[fg].mean()
        rgb = np.clip(rgb * (t["brightness"] / cur), 0, 1)
    if "saturation" in t:
        lum = (rgb @ LUM)[..., None]
        rgb = np.clip(lum + (rgb - lum) * t["saturation"], 0, 1)
    mean = rgb[fg].mean(axis=0)
    canvas = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    canvas[..., :3] = np.round(mean * 255).astype(np.uint8)  # mip-safe fill
    h, w = fg.shape
    y0, x0 = (SIZE - h) // 2, (SIZE - w) // 2
    sub = canvas[y0 : y0 + h, x0 : x0 + w]
    sub[fg, :3] = np.round(rgb[fg] * 255).astype(np.uint8)
    sub[..., 3] = fg.astype(np.uint8) * 255
    op = canvas[..., 3] > 0
    stats = {
        "mean_rgb": [int(v) for v in np.round(canvas[op, :3].mean(axis=0))],
        "coverage": round(float(op.mean()), 3),
    }
    return canvas, stats


def png(rgba: np.ndarray) -> bytes:
    b = io.BytesIO()
    Image.fromarray(rgba).save(b, format="PNG", optimize=True)
    return b.getvalue()
