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
- kind ``card`` (grass heads and stalks, close-view tufts): the subject cut from a plain
  sky (``background`` ``border`` or ``dark``), its colour kept, fitted into a ``size``
  card anchored at its ``top`` or ``bottom`` edge, with a hard alpha cut;
- ``bark*.png``: the crop with its lighting gradient removed, made tileable (half-offset
  and cross-faded seams), 512 px;
- ``textures.json``: every file's sha256 with its source, its title, author, credit and
  licence. ``credit`` is the credit as the source words it (``credit_of``), and ``title``
  the source's own title: CC BY 2.0 and 3.0 ask for both. The library copies these
  records into ``library.json``, and products credit them in their attribution.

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
    fit: str | None = None,
) -> bytes:
    """A leaf or needle cutout. ``border``: the background is the crop's edge colour (use
    it for a scan on pure white, where the sheet estimate finds nothing). ``contrast`` < 1
    tones a dark, high-contrast scan down toward its mean before it is made neutral.
    ``green`` (entry ``"background": "green"``, ``green_key``): fresh foliage against a
    mixed, blurred, non-green background: a texel is leaf where green exceeds red by more
    than ``green`` and blue by half of it; specks are removed by a 3 px median.
    ``min_area`` with the sheet or ``border`` key drops specks such as a herbarium label's
    text. ``fit`` ``bottom``: the cutout is cropped to its subject, scaled (up if need be)
    to fill the card, and set on the card's bottom edge, where the spray's stem meets the
    twig; by default it is centred at the crop's own scale."""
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
    if min_area and green is None and yellow is None:  # opt-in: e.g. a herbarium label's text
        from scipy.ndimage import label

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
    if fit == "bottom":  # opt-in: subject only, filling the card, on its bottom edge
        ys, xs = np.nonzero(alpha)
        sub_rgb = np.round(rgb[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1] * 255)
        sub_a = alpha[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        k = SIZE / max(sub_a.shape)
        size = (max(1, round(sub_a.shape[1] * k)), max(1, round(sub_a.shape[0] * k)))
        rgb_im = Image.fromarray(sub_rgb.astype(np.uint8), "RGB").resize(
            size, Image.Resampling.LANCZOS
        )
        a_im = Image.fromarray(sub_a, "L").resize(size, Image.Resampling.LANCZOS)
        rgb = np.asarray(rgb_im, dtype=np.float64) / 255
        alpha = np.where(np.asarray(a_im) >= 128, 255, 0).astype(np.uint8)
        h, w = alpha.shape
        y0, x0 = SIZE - h, (SIZE - w) // 2
    elif fit is not None:
        raise SystemExit(f"unknown fit {fit!r}")
    else:
        h, w = alpha.shape
        y0, x0 = (SIZE - h) // 2, (SIZE - w) // 2
    canvas[y0 : y0 + h, x0 : x0 + w, :3] = np.round(rgb * 255).astype(np.uint8)
    canvas[y0 : y0 + h, x0 : x0 + w, 3] = alpha
    canvas[canvas[..., 3] == 0, :3] = 0
    # Flower geometry is untinted: its texture keeps the photo's colour.
    return inst._png(canvas if yellow is not None else inst._neutral(canvas))


def card(
    im: Image.Image,
    size: list[int],
    anchor: str = "top",
    key: str = "border",
    threshold: float = 0.18,
    min_area: int = 0,
    mean_colour: list[int] | None = None,
) -> bytes:
    """A grass head or stalk card (kind ``card``): the subject cut from a plain sky by
    ``key`` (``border``: texels differing from the crop's edge colour by more than
    ``threshold``; ``dark``: a silhouette, texels darker than ``threshold`` luminance),
    specks smaller than ``min_area`` texels dropped, its colour kept (optionally scaled
    to ``mean_colour``), and fitted into a ``size`` = [w, h] card with the subject at its
    ``anchor`` edge (``top``: a head with its stem below; ``bottom``: a clump or stalk
    standing on the card's base). Heads are untinted, so the photo's colour is drawn."""
    from scipy.ndimage import label

    w, h = size
    im = im.copy()
    im.thumbnail((2 * w, 2 * h), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=np.float64) / 255
    if key == "dark":
        mask = rgb @ np.array([0.2126, 0.7152, 0.0722]) < threshold
    else:
        edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        mask = np.linalg.norm(rgb - np.median(edge, axis=0), axis=-1) > threshold
    mask = (
        np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MedianFilter(3)))
        > 127
    )
    if min_area:
        lab, _ = label(mask)
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        mask = sizes[lab] >= min_area
    if not mask.any() or mask.all():
        raise SystemExit("card cutout found no subject (or no background): set key or crop")
    if mean_colour is not None:
        mean = rgb[mask].mean(axis=0)
        rgb = np.clip(rgb * (np.asarray(mean_colour) / 255) / np.maximum(mean, 1e-6), 0, 1)
    ys, xs = np.nonzero(mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([np.round(rgb * 255), mask * 255.0]).astype(np.uint8)[y0:y1, x0:x1]
    sub = Image.fromarray(rgba, "RGBA")
    scale = min(w / sub.width, h / sub.height)
    sub = sub.resize(
        (max(1, round(sub.width * scale)), max(1, round(sub.height * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(sub, ((w - sub.width) // 2, 0 if anchor == "top" else h - sub.height))
    out = np.asarray(canvas).copy()
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)  # a hard cut for alphaMode MASK
    out[out[..., 3] == 0, :3] = 0
    return inst._png(out)


def credit_of(t: dict) -> str:
    """The credit as the source words it: the source's ``attribution`` where it names
    the author (iNaturalist's "(c) Name, some rights reserved (CC BY)", a herbarium's
    specimen line), the author followed by it where it is only the rights phrase ("no
    rights reserved (CC0)"), and the author alone where there is none."""
    author, attribution = t["author"], t.get("attribution")
    if not attribution:
        return author
    if attribution.startswith("(c)") or author.split(" (")[0] in attribution:
        return attribution
    return f"{author}, {attribution}"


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
                fit=t.get("fit"),
            )
        elif t["kind"] == "card":  # a grass head or stalk card, colour kept
            blob = card(
                src,
                t["size"],
                anchor=t.get("anchor", "top"),
                key=t.get("background", "border"),
                threshold=t.get("threshold", 0.18),
                min_area=t.get("min_area", 0),
                mean_colour=t.get("mean_colour"),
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
            "title": t["title"],
            "author": t["author"],
            "credit": credit_of(t),
            "licence": t["licence"],
            "licence_url": t["licence_url"],
            "processing": f"crop {t['crop']} of the upright image; make_textures.py ({t['kind']}"
            + (f", contrast {t['contrast']}" if "contrast" in t else "")
            + (", fill_holes" if t.get("fill_holes") else "")
            + (f", min_area {t['min_area']}" if t.get("min_area") else "")
            + (f", hole_max {t['hole_max']}" if t.get("hole_max") else "")
            + (f", fit {t['fit']}" if t.get("fit") else "")
            + (f", green key {t.get('green_key', 0.04)}" if t.get("background") == "green" else "")
            + (", separable tiling" if t.get("tile") == "separable" else "")
            + (f", card {t['size']} {t.get('anchor', 'top')}" if t["kind"] == "card" else "")
            + (
                f", {t.get('background', 'border')} key {t.get('threshold', 0.18)}"
                if t["kind"] == "card"
                else ""
            )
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
