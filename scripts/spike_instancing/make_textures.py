# SPDX-License-Identifier: AGPL-3.0-or-later
"""Photo textures for the tree library (A2, ADR 0088).

Usage: python make_textures.py <out-dir> [--cache <dir>]

Reads ``texture_sources.json`` (beside this script): for each texture, a Wikimedia
Commons file, its sha1, licence and author (read from the file's own Commons page),
and a crop. Downloads each file into the cache (default
``$THREEDGEO_DATA_DIR/sources/textures``), checks the sha1 before opening it, and
writes into ``<out-dir>``:

- ``leaf_*.png`` (kind ``needle`` or ``cutout``): an alpha mask from a herbarium sheet or
  a leaf on a plain background (texels that differ from the background), luminance made
  near-white (``instancing._neutral``) so the style palette sets the colour, as the
  generated leaf textures do;
- kind ``skin`` (saguaro skin, prickly pear pads; A3, ADR 0089): opaque and tileable like
  bark, then made neutral, since these are tinted ``leaves_*`` materials;
- ``bark*.png``: the crop with its lighting gradient removed, made tileable (half-offset
  and cross-faded seams), 512 px;
- ``textures.json``: every file's sha256 with its source, author and licence. The library
  copies these records into ``library.json``.

Point ``vegetation.instancing.textures_dir`` at ``<out-dir>``; without it the library
keeps its generated textures.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import blossom_cards  # the sibling module (this script's folder is on sys.path)
import numpy as np
from PIL import Image, ImageFilter, ImageOps

from three_dgeo_tiles.vegetation import instancing as inst

HERE = Path(__file__).resolve().parent
SIZE = 512
Image.MAX_IMAGE_PIXELS = 100_000_000  # the BM aspen sheet is 80 Mpx


def fetch(url: str, sha1: str, cache: Path) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"{sha1}{Path(urllib.parse.urlsplit(url).path).suffix.lower()}"
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "3d-tiles-texture-fetch/0.1"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        got = hashlib.sha1(data).hexdigest()
        if got != sha1:
            raise SystemExit(f"{url}: sha1 {got} != {sha1}")
        path.write_bytes(data)
        time.sleep(5)  # Commons rate-limits bursts of full-size downloads
    elif hashlib.sha1(path.read_bytes()).hexdigest() != sha1:
        raise SystemExit(f"{path}: sha1 mismatch")
    return path


def crop(path: Path, box: list[float]) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    return im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))


def flatten(rgb: np.ndarray) -> np.ndarray:
    """Divide out the low-frequency lighting, keeping the mean colour."""
    im = Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8))
    low = np.asarray(im.filter(ImageFilter.GaussianBlur(SIZE / 6)), dtype=np.float64) / 255
    lum = low @ np.array([0.2126, 0.7152, 0.0722])
    return np.clip(rgb * (lum.mean() / np.maximum(lum, 0.02))[..., None], 0, 1)


def tileable(rgb: np.ndarray) -> np.ndarray:
    """Half-offset copy cross-faded over the seams (a quarter of the size each side)."""
    n = rgb.shape[0]
    shifted = np.roll(rgb, (n // 2, n // 2), axis=(0, 1))
    t = np.abs(np.arange(n) - (n - 1) / 2) / ((n - 1) / 2)  # 0 centre, 1 edges
    w1 = np.clip((t - 0.5) / 0.5, 0, 1)  # weight of the shifted copy near the edges
    w = np.maximum(w1[:, None], w1[None, :])[..., None]
    return rgb * (1 - w) + shifted * w


def skin(
    im: Image.Image,
    contrast: float = 1.0,
    separable: bool = False,
    mean_colour: list[int] | None = None,
) -> bytes:
    """A tileable, opaque surface. Neutral grey (the material's colour tints it) unless
    ``mean_colour`` (sRGB 0-255) is given: then each channel is scaled so the mean is that
    colour and the colour is kept, for untinted materials such as fruit."""
    side = min(im.size)
    im = im.crop((0, 0, side, side)).resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    flat = flatten(np.asarray(im, dtype=np.float64) / 255)
    rgb = tileable_separable(flat) if separable else tileable(flat)
    mean = rgb.mean(axis=(0, 1))
    rgb = np.clip(mean + (rgb - mean) * contrast, 0, 1)  # spines and shadows toned down
    if mean_colour is not None:
        target = np.asarray(mean_colour, dtype=np.float64) / 255
        rgb = np.clip(rgb * (target / np.maximum(rgb.reshape(-1, 3).mean(axis=0), 1e-4)), 0, 1)
    rgba = np.concatenate([rgb, np.ones((SIZE, SIZE, 1))], axis=-1)
    if mean_colour is not None:
        return inst._png(np.round(rgba * 255).astype(np.uint8))
    return inst._png(inst._neutral(np.round(rgba * 255).astype(np.uint8)))


def tileable_separable(rgb: np.ndarray) -> np.ndarray:
    """``tileable`` one axis at a time (entry key ``"tile": "separable"``): rolling along one
    axis only puts that roll's wrap seam on the centre line, where its weight is 0, so no
    hard cross is left near the edges (the plain version shows one on high-contrast bark)."""
    n = rgb.shape[0]
    t = np.abs(np.arange(n) - (n - 1) / 2) / ((n - 1) / 2)
    w = np.clip((t - 0.5) / 0.5, 0, 1)
    out = rgb * (1 - w[None, :, None]) + np.roll(rgb, n // 2, axis=1) * w[None, :, None]
    return out * (1 - w[:, None, None]) + np.roll(out, n // 2, axis=0) * w[:, None, None]


def bark(im: Image.Image, separable: bool = False, mean_colour: list[int] | None = None) -> bytes:
    """A tileable bark square. ``mean_colour`` (sRGB 0-255): scale each channel so the
    texture's mean is that colour, keeping the detail; for a photo taken in shade whose
    colour is known from a sourced description (record the target as an estimate)."""
    side = min(im.size)
    im = im.crop((0, 0, side, side)).resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=np.float64) / 255
    rgb = (tileable_separable if separable else tileable)(flatten(rgb))
    if mean_colour is not None:
        target = np.asarray(mean_colour, dtype=np.float64) / 255
        rgb = np.clip(rgb * (target / np.maximum(rgb.reshape(-1, 3).mean(axis=0), 1e-4)), 0, 1)
    rgba = np.concatenate([rgb, np.ones((SIZE, SIZE, 1))], axis=-1)
    return inst._png(np.round(rgba * 255).astype(np.uint8))


def needle(
    im: Image.Image,
    border: bool = False,
    contrast: float = 1.0,
    fill_holes: bool = False,
    green: float | None = None,
    min_area: int = 0,
    hole_max: int = 0,
    yellow: float | None = None,
    mean_colour: list[int] | None = None,
) -> bytes:
    """A leaf or needle cutout. ``border``: the background is the crop's edge colour (use
    it for a scan on pure white, where the sheet estimate finds nothing). ``contrast`` < 1
    tones a dark, high-contrast scan down toward its mean before it is made neutral.
    ``green`` (entry ``"background": "green"``, ``green_key``): fresh foliage against a
    mixed, blurred, non-green background: a texel is leaf where green exceeds red by more
    than ``green`` and blue by half of it; specks are removed by a 3 px median."""
    im.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=np.float64) / 255
    if border:  # a leaf on a dark or coloured background: the crop's edge texels
        edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        sheet = np.median(edge, axis=0)
    else:  # the sheet: the brightest, least saturated texels; foliage differs from it
        lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
        sheet = np.median(rgb[lum > np.quantile(lum, 0.6)], axis=0)
    dist = np.linalg.norm(rgb - sheet, axis=-1)
    mask = dist > 0.18
    if fill_holes:  # pale highlights or a line engraving's white leaf interiors
        from scipy.ndimage import binary_fill_holes

        mask = binary_fill_holes(mask)
    if yellow is not None:  # yellow flowers against foliage and sky (``"background": "foliage"``)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        key = (r - b > yellow) & (r > 0.45) & (r - g > -0.08)
        med = Image.fromarray(key.astype(np.uint8) * 255).filter(ImageFilter.MedianFilter(3))
        mask = np.asarray(med) > 127
        if min_area:
            from scipy.ndimage import label

            lab, _ = label(mask)
            sizes = np.bincount(lab.ravel())
            sizes[0] = 0
            mask = sizes[lab] >= min_area
    if green is not None:  # the green key in place of the sheet
        key = (rgb[..., 1] - rgb[..., 0] > green) & (rgb[..., 1] - rgb[..., 2] > green / 2)
        med = Image.fromarray(key.astype(np.uint8) * 255).filter(ImageFilter.MedianFilter(3))
        mask = np.asarray(med) > 127
        # Opt-in (``hole_max``, ``min_area``), so earlier green-key cards are unchanged; e.g.
        # the macadamia spray card, whose glossy flash highlights are not green.
        if hole_max or min_area:
            from scipy.ndimage import binary_fill_holes, label

            if fill_holes and hole_max:  # only holes up to hole_max texels: shadowed gaps stay open
                holes = binary_fill_holes(mask) & ~mask
                lab, _ = label(holes)
                sizes = np.bincount(lab.ravel())
                sizes[0] = hole_max + 1
                mask = mask | (sizes[lab] <= hole_max)
            if min_area:  # drop specks and stray foliage smaller than min_area texels
                lab, _ = label(mask)
                sizes = np.bincount(lab.ravel())
                sizes[0] = 0
                mask = sizes[lab] >= min_area
    alpha = mask.astype(np.uint8) * 255
    if not alpha.any() or alpha.all():
        raise SystemExit("leaf cutout found no leaf (or no background): set background or crop")
    if contrast != 1.0:
        mean = rgb[alpha > 0].mean(axis=0)
        rgb = np.clip(mean + (rgb - mean) * contrast, 0, 1)
    if mean_colour is not None:  # flower textures: scale each channel to a target mean
        mean = rgb[alpha > 0].mean(axis=0)
        rgb = np.clip(rgb * (np.asarray(mean_colour) / 255) / np.maximum(mean, 1e-6), 0, 1)
    canvas = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    h, w = alpha.shape
    y0, x0 = (SIZE - h) // 2, (SIZE - w) // 2
    canvas[y0 : y0 + h, x0 : x0 + w, :3] = np.round(rgb * 255).astype(np.uint8)
    canvas[y0 : y0 + h, x0 : x0 + w, 3] = alpha
    canvas[canvas[..., 3] == 0, :3] = 0
    # Flower geometry is untinted: its texture keeps the photo's colour.
    return inst._png(canvas if yellow is not None else inst._neutral(canvas))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", type=Path)
    data = Path(os.environ.get("THREEDGEO_DATA_DIR", "~/3dgeo-data")).expanduser()
    ap.add_argument("--cache", type=Path, default=data / "sources" / "textures")
    a = ap.parse_args()
    spec = json.loads((HERE / "texture_sources.json").read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    records = {}
    for t in spec["textures"]:
        src = crop(fetch(t["url"], t["sha1"], a.cache), t["crop"])
        if t.get("rotate"):  # degrees anticlockwise, e.g. 180 for a leaf photographed tip-down
            src = src.rotate(t["rotate"], expand=True)
        if t["kind"] in ("needle", "cutout", "flower"):
            blob = needle(
                src,
                border=t.get("background") == "border",
                contrast=t.get("contrast", 1.0),
                fill_holes=t.get("fill_holes", False),
                green=t.get("green_key", 0.04) if t.get("background") == "green" else None,
                min_area=t.get("min_area", 0),
                hole_max=t.get("hole_max", 0),
                yellow=t.get("yellow_key", 0.3) if t.get("background") == "foliage" else None,
                mean_colour=t.get("mean_colour") if t["kind"] == "flower" else None,
            )
        elif t["kind"] == "skin":
            separable = t.get("tile") == "separable"
            blob = skin(src, t.get("contrast", 1.0), separable, t.get("mean_colour"))
        elif t["kind"].endswith("_blossom"):  # a flower card: colour kept (blossom level 2)
            blob = blossom_cards.png(blossom_cards.cutout(src, t)[0])
        else:
            blob = bark(src, t.get("tile") == "separable", t.get("mean_colour"))
        (a.out / t["file"]).write_bytes(blob)
        records[t["file"]] = {
            "sha256": hashlib.sha256(blob).hexdigest(),
            "description": t["description"],
            "source": t["page"],
            "author": t["author"],
            "licence": t["licence"],
            "licence_url": t["licence_url"],
            "processing": f"crop {t['crop']} of the upright image; make_textures.py ({t['kind']}"
            + (f", contrast {t['contrast']}" if "contrast" in t else "")
            + (", fill_holes" if t.get("fill_holes") else "")
            + (f", min_area {t['min_area']}" if t.get("min_area") else "")
            + (f", hole_max {t['hole_max']}" if t.get("hole_max") else "")
            + (f", green key {t.get('green_key', 0.04)}" if t.get("background") == "green" else "")
            + (", separable tiling" if t.get("tile") == "separable" else "")
            + (f", mean colour {t['mean_colour']}" if "mean_colour" in t else "")
            + (f", rotated {t['rotate']}°" if t.get("rotate") else "")
            + ")",
        }
        if "leaf_hue" in t:  # read by instancing.card_to_colour: these hues are leaf
            records[t["file"]]["leaf_hue"] = t["leaf_hue"]
        sys.stdout.write(f"{t['file']} {records[t['file']]['sha256'][:12]} {len(blob)}\n")
    doc = {"textures": dict(sorted(records.items()))}
    (a.out / "textures.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
