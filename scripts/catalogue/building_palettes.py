# SPDX-License-Identifier: AGPL-3.0-or-later
"""Palette sheets of building style packs: every colour of every look, at its share.

Usage (light: no browser, no GPU, no heavy-job lock)::

    pixi run python scripts/catalogue/building_palettes.py --out DIR [--pack ID ...]
        [--library DIR]

For each pack it writes ``<pack>-palettes.png``: one row per look (and per landmark look),
grouped by class, with the look's label and three bars whose segments are as wide as each
colour's share: the wall palette, the roof's fallback palette and the door palette. The
contact sheets (``building_gallery_shots.py --sheets``) draw only each look's two heaviest
wall colours, so a change that keeps those two on top does not show there; it shows here.

``--library`` reads another copy of the library (for example a checkout of an older
version), so two runs give a before and after of a palette change.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from three_dgeo_tiles.buildings import packs
from three_dgeo_tiles.buildings.gallery import ARCHETYPE_LABELS, rgb_of

WIDTH = 1200
LABEL_W = 420
BAR_W = (WIDTH - LABEL_W - 40) // 3
ROW_H = 26
HEAD_H = 30
BARS = (("wall", "Wall"), ("roof", "Roof (fallback)"), ("door", "Door"))


def segments(palette: Sequence[Mapping[str, Any]], width: int) -> list[tuple[str, int]]:
    """``(colour, pixels)`` for each palette entry, heaviest first (ties by colour), with
    widths in proportion to the weights that add up to exactly ``width``."""
    pal = sorted(palette, key=lambda c: (-float(c["weight"]), str(c["colour"])))
    total = sum(float(c["weight"]) for c in pal) or 1.0
    raw = [float(c["weight"]) / total * width for c in pal]
    px = [int(r) for r in raw]
    # largest remainders take the pixels that rounding down left over
    for i in sorted(range(len(raw)), key=lambda i: (px[i] - raw[i], i))[: width - sum(px)]:
        px[i] += 1
    return [(str(c["colour"]).lower(), p) for c, p in zip(pal, px, strict=True)]


def look_bars(look: Mapping[str, Any]) -> dict[str, list[Mapping[str, Any]]]:
    """The look's wall, roof-fallback and door palettes (an empty list when absent)."""
    return {
        "wall": list((look.get("wall") or {}).get("palette") or []),
        "roof": list((look.get("roof") or {}).get("fallback_palette") or []),
        "door": list((look.get("door") or {}).get("palette") or []),
    }


def rows_of(pack: Mapping[str, Any]) -> list[tuple[str, str, Mapping[str, Any] | None]]:
    """``(kind, text, look)`` rows in order: ``head`` for a class heading (look None), then
    ``look`` for each of its looks; landmark looks last under their own heading."""
    out: list[tuple[str, str, Mapping[str, Any] | None]] = []
    keys = [k for k in ARCHETYPE_LABELS if k in pack["looks"]]
    keys += sorted(k for k in pack["looks"] if k not in ARCHETYPE_LABELS)
    for key in keys:
        out.append(("head", ARCHETYPE_LABELS.get(key, key), None))
        for look in pack["looks"][key]:
            out.append(("look", f"{look['label']}  ({float(look['weight']):.2f})", look))
    landmarks = pack.get("landmark_looks") or []
    if landmarks:
        out.append(("head", "Landmark looks (by OSM tag, ADR 0133)", None))
        for entry in landmarks:
            out.append(("look", f"{entry['look']['label']}  [{entry['id']}]", entry["look"]))
    return out


def _font(size: int) -> Any:
    from PIL import ImageFont

    try:
        from matplotlib import font_manager

        path = font_manager.findfont("DejaVu Sans", fallback_to_default=False)
        return ImageFont.truetype(path, size)
    except (ImportError, OSError, ValueError):
        return ImageFont.load_default(size)


def _hex(colour: str) -> tuple[int, int, int]:
    r, g, b = rgb_of(colour)
    return (round(r * 255), round(g * 255), round(b * 255))


def draw(pack: Mapping[str, Any], out: Path) -> Path:
    """Write ``<pack>-palettes.png`` into ``out`` and return its path."""
    from PIL import Image, ImageDraw

    rows = rows_of(pack)
    height = 50 + sum(HEAD_H if kind == "head" else ROW_H for kind, _, _ in rows) + 10
    img = Image.new("RGB", (WIDTH, height), (245, 245, 242))
    d = ImageDraw.Draw(img)
    small, label, title = _font(12), _font(13), _font(16)
    d.text(
        (10, 8), f"{pack['id']} {pack['version']}: {pack['name']}", fill=(20, 20, 20), font=title
    )
    for i, (_, name) in enumerate(BARS):
        d.text((LABEL_W + i * (BAR_W + 10), 32), name, fill=(70, 70, 70), font=small)
    y = 50
    for kind, text, look in rows:
        if kind == "head" or look is None:
            d.text((10, y + 9), text, fill=(20, 20, 20), font=label)
            d.line((10, y + HEAD_H - 3, WIDTH - 10, y + HEAD_H - 3), fill=(190, 190, 186))
            y += HEAD_H
            continue
        shown = text if len(text) <= 58 else text[:56] + "…"
        d.text((18, y + 5), shown, fill=(40, 40, 40), font=small)
        for i, (part, _) in enumerate(BARS):
            x = LABEL_W + i * (BAR_W + 10)
            for colour, px in segments(look_bars(look)[part], BAR_W):
                if px:
                    d.rectangle((x, y + 3, x + px - 1, y + ROW_H - 4), fill=_hex(colour))
                x += px
        y += ROW_H
    path = out / f"{pack['id']}-palettes.png"
    img.save(path, "PNG", optimize=True)
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pack", action="append", help="only these packs (default: all)")
    ap.add_argument("--library", type=Path, default=packs.LIBRARY_DIR)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    ids = a.pack or packs.pack_ids(a.library)
    for pid in ids:
        draw(packs.load_pack(pid, a.library), a.out)
    sys.stderr.write(f"{len(ids)} palette sheets in {a.out}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
