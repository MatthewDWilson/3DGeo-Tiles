# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seasons time slider renders (ADR 0092): one view of a time_slider product on several
days, as a labelled strip.

The view looks at the densest cluster of detail trees with an autumn profile (the 60 m
cell with the most trees whose drawn taxon has one), or at ``--lon --lat --height``.
Days default to the site's own calendar: summer, colour start, peak, a week after, leaf
fall, winter, spring.
CPU-rendered (SwiftShader, as the viewer tests), so pictures, not frame rates.

    pixi run python scripts/evaluate/season_renders.py <product-dir> <out-dir> \\
        [--days 15 110 121 128 140 200 290] [--range 70] [--pitch -14] [--reuse]
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
from io import BytesIO
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "packages" / "core" / "tests" / "viewer"))
DAY0 = np.datetime64("2001-01-01")


def _label(day: int) -> str:
    d = (DAY0 + np.timedelta64(int(day), "D")).astype(object)
    return f"{d.day} {d.strftime('%b')}"


def target(product: Path, cell_m: float = 60.0) -> dict[str, Any]:
    """The densest cell of detail trees with an autumn profile (by drawn taxon)."""
    from three_dgeo_tiles import crs
    from three_dgeo_tiles.vegetation import phenology as ph

    lock = json.loads((product / "source_lock.json").read_text())
    crs.set_region(lock.get("region") or "nz")
    comp = gpd.read_parquet(product / "metadata" / "features.parquet")
    trees = comp[comp["feature_type"] == "tree"]
    ch = trees["style_choices"].map(json.loads)

    def autumn(c: dict[str, Any]) -> bool:
        return bool(c.get("detail_model")) and ph.profile_of(c.get("taxon_drawn")) != ph.GENERIC

    dec = trees[ch.map(autumn)]
    if dec.empty:
        raise SystemExit("no deciduous detail trees in this product")
    ix = np.floor(dec.geometry.x / cell_m).astype(int)
    iy = np.floor(dec.geometry.y / cell_m).astype(int)
    key = ix * 100_000 + iy
    best = key.value_counts().index[0]
    sub = dec[key == best]
    x, y = float(sub.geometry.x.median()), float(sub.geometry.y.median())
    base = float(sub["base_elev_m"].median())
    lon, lat, h = crs.vertical_transformer().transform(x, y, base + 6.0)
    return {"lon": lon, "lat": lat, "h": h, "trees": len(sub)}


def main() -> None:
    from conftest import BROWSER_ENV, CHROMIUM_ARGS
    from playwright.sync_api import sync_playwright

    from three_dgeo_tiles.serve import make_server

    ap = argparse.ArgumentParser()
    ap.add_argument("product", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--days", type=int, nargs="*")
    ap.add_argument("--lon", type=float)
    ap.add_argument("--lat", type=float)
    ap.add_argument("--height", type=float, help="ellipsoidal height of the look-at point")
    ap.add_argument("--range", type=float, default=70.0)
    ap.add_argument("--heading", type=float, default=0.0)
    ap.add_argument("--pitch", type=float, default=-14.0)
    ap.add_argument("--reuse", action="store_true", help="keep frames already in <out-dir>")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    veg = json.loads((a.product / "layers" / "vegetation" / "tileset.json").read_text())
    table = veg.get("extras", {}).get("phenology")
    if not table:
        raise SystemExit("not a time_slider product (no extras.phenology)")
    site = table["site"]
    if a.lon is not None and a.lat is not None and a.height is not None:
        t = {"lon": a.lon, "lat": a.lat, "h": a.height, "trees": None}
    else:
        t = target(a.product)
    peak, spring = site["peak_day"], site["spring_day"]
    days = a.days or (
        [(peak + d) % 365 for d in (-105, -20, -8, 0, 7, 16, 60)]
        + ([spring + 20] if spring is not None else [])
    )

    srv = make_server(a.product, REPO / "viewer", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    frames = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 960, "height": 600})
        page.set_default_timeout(900_000)
        page.goto(f"{base}/?test=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__test && window.__test.ready")
        page.evaluate("document.getElementById('panel').style.display = 'none'")
        page.evaluate(
            f"""() => {{
            const v = window.__test.viewer;
            v.camera.lookAt(Cesium.Cartesian3.fromDegrees({t["lon"]}, {t["lat"]}, {t["h"]}),
              new Cesium.HeadingPitchRange(Cesium.Math.toRadians({a.heading}),
                Cesium.Math.toRadians({a.pitch}), {a.range}));
            }}"""
        )
        page.evaluate("window.__test.waitForTiles(900000)")
        for d in days:
            done = a.out / f"day{d:03d}.png"
            if a.reuse and done.is_file():
                frames.append((d, Image.open(done).convert("RGB")))
                continue
            page.evaluate(f"window.__test.setSeasonDay({d})")
            page.evaluate("window.__test.waitForTiles(900000)")
            png = page.locator("#cesiumContainer canvas").first.screenshot()
            (a.out / f"day{d:03d}.png").write_bytes(png)
            frames.append((d, Image.open(BytesIO(png)).convert("RGB")))
        errors = page.evaluate("window.__test.errors")
        browser.close()
    srv.shutdown()

    # strip: two rows, labelled
    w, h = frames[0][1].size
    sw, sh = w // 2, h // 2
    cols = (len(frames) + 1) // 2
    strip = Image.new("RGB", (cols * sw, 2 * sh), "white")
    for k, (d, im) in enumerate(frames):
        tile = im.resize((sw, sh), Image.LANCZOS)
        dr = ImageDraw.Draw(tile)
        dr.rectangle((0, 0, 120, 26), fill=(0, 0, 0))
        dr.text((8, 6), _label(d), fill=(255, 255, 255))
        strip.paste(tile, ((k % cols) * sw, (k // cols) * sh))
    strip.save(a.out / "season-strip.jpg", quality=88)
    report = {"site": site, "target": t, "days": days, "errors": errors}
    (a.out / "report.json").write_text(json.dumps(report, indent=2))
    sys.stdout.write(json.dumps(report) + "\n")


if __name__ == "__main__":
    main()
