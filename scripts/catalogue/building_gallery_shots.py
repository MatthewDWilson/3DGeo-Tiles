# SPDX-License-Identifier: AGPL-3.0-or-later
"""Screenshots of a built building style gallery, for review on a phone (ADR 0115).

Usage (a heavy job: run it under ``3dgeo-heavy``)::

    3dgeo-heavy pixi run python scripts/catalogue/building_gallery_shots.py \
        --gallery DIR --out DIR [--pack ID ...]

For each pack: ``<pack>-overview.jpg`` and one ``<pack>-<class>-<look>.jpg`` per look, from
the page itself (headless Chromium with SwiftShader, as the viewer tests), 1280 x 800.

``--sheets`` writes contact sheets instead of the per-look shots: ``<pack>-sheet-<n>.jpg``,
each a stack of strips of three looks (two wall colours each) under a line naming them.
The page is loaded once per pack, so this is the quick way to see a whole pack.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import sys
import threading
from pathlib import Path
from typing import Any

from three_dgeo_tiles.serve import _Handler

CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
LOAD_TIMEOUT_MS = 300_000
READY = "window.__gallery && window.__gallery.ready"


STRIP_LOOKS = 3
SHEET_MAX_PX = 2600


def _strip(png: bytes, title: str) -> Any:
    """The band of a row shot that holds buildings, under a title line."""
    import io

    import numpy as np
    from PIL import Image, ImageDraw

    img = Image.open(io.BytesIO(png)).convert("RGB")
    a = np.asarray(img).astype(np.int16)[: img.height - 70]  # leave the logo out
    # A building pixel is neither ground (the colour of the bottom rows), nor sky (blue),
    # nor the pale haze at the horizon.
    ground = np.median(a[-40:].reshape(-1, 3), axis=0)
    is_ground = np.abs(a - ground).max(axis=2) < 26
    is_sky = (a[..., 2] > a[..., 0] + 8) & (a[..., 2] > 150) | (a.min(axis=2) > 185)
    # The sky is the run of mostly-sky rows from the top of the frame. Below it nothing is
    # sky: pale walls and roofs there are buildings, whatever their colour.
    not_sky_row = np.flatnonzero(is_sky.mean(axis=1) <= 0.5)
    below = int(not_sky_row[0]) + 8 if not_sky_row.size else 0
    solid = ~is_ground
    solid[:below] = False
    rows = np.flatnonzero(solid.sum(axis=1) > 3)
    # The top is set by the buildings in the middle of the frame, not by a neighbour that
    # the frame's edge cuts.
    edge = img.width // 10
    mid = np.flatnonzero(solid[:, edge:-edge].sum(axis=1) > 3)
    top = int(mid[0]) - 14 if len(mid) else (int(rows[0]) - 14 if len(rows) else 300)
    bottom = int(rows[-1]) + 14 if len(rows) else 480
    band = img.crop((0, max(below - 6, top, 0), img.width, min(img.height - 70, bottom)))
    out = Image.new("RGB", (img.width, band.height + 34), (245, 245, 242))
    out.paste(band, (0, 34))
    ImageDraw.Draw(out).text((10, 6), title, fill=(20, 20, 20), font=_label_font())
    return out


def _label_font() -> Any:
    """DejaVu Sans, which has the accented letters of look names (Pillow's built-in font
    draws a box for them); the built-in font when DejaVu Sans is missing."""
    from PIL import ImageFont

    try:
        from matplotlib import font_manager

        path = font_manager.findfont("DejaVu Sans", fallback_to_default=False)
        return ImageFont.truetype(path, 15)
    except (ImportError, OSError, ValueError):
        return ImageFont.load_default(16)


def _sheets(strips: list[Any], out: Path, pid: str) -> int:
    from PIL import Image

    groups: list[list[Any]] = [[]]
    for s in strips:
        if groups[-1] and sum(x.height for x in groups[-1]) + s.height > SHEET_MAX_PX:
            groups.append([])
        groups[-1].append(s)
    for k, group in enumerate(groups, 1):
        sheet = Image.new("RGB", (group[0].width, sum(x.height for x in group)))
        y = 0
        for s in group:
            sheet.paste(s, (0, y))
            y += s.height
        sheet.save(out / f"{pid}-sheet-{k}.jpg", "JPEG", quality=86)
    return len(groups)


def main(argv: list[str] | None = None) -> int:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--gallery", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pack", action="append", help="only these packs (default: all)")
    ap.add_argument(
        "--rows",
        action="store_true",
        help="one or two shots per class row, not one per look (far fewer shots)",
    )
    ap.add_argument("--sheets", action="store_true", help="contact sheets, not per-look shots")
    ap.add_argument("--panels", action="store_true", help="keep the side panels in the shots")
    a = ap.parse_args(argv)
    directory = a.gallery.expanduser()
    out = a.out.expanduser()
    out.mkdir(parents=True, exist_ok=True)
    doc = json.loads((directory / "gallery.json").read_text(encoding="utf-8"))
    handler = functools.partial(_Handler, viewer_dir=directory, product_dir=directory)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    extra = "" if a.panels else "&panels=0"
    written = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS, env=env)
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.set_default_timeout(LOAD_TIMEOUT_MS)
            for pid in sorted(doc["packs"]):
                if a.pack and pid not in a.pack:
                    continue
                views = [("overview", "")]
                if a.sheets:
                    page.goto(f"{base}?test=1&pack={pid}&panels=0&labels=0")
                    page.wait_for_function(READY)
                    pack = doc["packs"][pid]
                    order = list(dict.fromkeys(s["key"] for s in pack["slots"]))
                    strips = []
                    for row in order:
                        # the page orders a row's looks as the pack does
                        ids = list(
                            dict.fromkeys(s["look"] for s in pack["slots"] if s["key"] == row)
                        )
                        names = [pack["looks"][f"{row}/{i}"]["label"] for i in ids]
                        parts = -(-len(ids) // STRIP_LOOKS)
                        for k in range(1, parts + 1):
                            page.evaluate(f"window.__gallery.view({row!r}, {k}, {parts})")
                            page.wait_for_timeout(1800)
                            per = -(-len(ids) // parts)
                            shown = names[(k - 1) * per : k * per]
                            title = f"{doc['archetype_labels'][row]}:  " + "  |  ".join(
                                n if len(n) < 40 else n[:38] + "…" for n in shown
                            )
                            strips.append(_strip(page.screenshot(type="png"), title))
                    errors = page.evaluate("window.__gallery.errors")
                    if errors:
                        sys.stderr.write(f"error: {pid}: {errors}\n")
                        return 1
                    written += _sheets(strips, out, pid)
                    views = [("overview", "")]
                elif a.rows:
                    counts: dict[str, int] = {}
                    for key in doc["packs"][pid]["looks"]:
                        counts[key.split("/")[0]] = counts.get(key.split("/")[0], 0) + 1
                    for row, n in counts.items():
                        parts = 2 if n > 4 else 1
                        views += [
                            (f"{row}-{k}", f"&row={row}&part={k}/{parts}")
                            for k in range(1, parts + 1)
                        ]
                else:
                    views += [
                        (key.replace("/", "-"), f"&look={key}")
                        for key in sorted(doc["packs"][pid]["looks"])
                    ]
                for name, query in views:
                    page.goto(f"{base}?test=1&pack={pid}{query}{extra}")
                    page.wait_for_function(READY)
                    page.wait_for_timeout(1500)
                    errors = page.evaluate("window.__gallery.errors")
                    if errors:
                        sys.stderr.write(f"error: {pid} {name}: {errors}\n")
                        return 1
                    page.screenshot(path=str(out / f"{pid}-{name}.jpg"), type="jpeg", quality=88)
                    written += 1
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
    sys.stderr.write(f"{written} screenshots in {a.out}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
