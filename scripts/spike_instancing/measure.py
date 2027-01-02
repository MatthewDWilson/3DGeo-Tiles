# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measure instanced detail trees in CesiumJS (ADR 0082 spike).

Serves a product, opens the viewer in headless Chromium (as the viewer tests do), and
for street-level views of trees in the given L3 cells records:

- every request and its size, so shared library files can be checked for one fetch;
- the tileset's ``totalMemoryUsageInBytes`` and the JS heap;
- frames drawn over a few seconds (SwiftShader: a lower bound, CPU-rendered);
- a pick at each target tree's crown, compared with its ``feature_id``;
- a screenshot per view.

    pixi run python scripts/spike_instancing/measure.py <product-dir> <out-dir> \\
        --cells nztm-q/3/6130/20234 nztm-q/3/6136/20233
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
import threading
import time
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "packages" / "core" / "tests" / "viewer"))


def hedge_targets(product: Path, cells: list[str], per_cell: int) -> list[dict[str, Any]]:
    """Per L3 cell, the midpoints of its longest hedges (ADR 0102: street-level views)."""
    from three_dgeo_tiles import crs

    lock = json.loads((product / "source_lock.json").read_text())
    crs.set_region(lock.get("region") or "nz")
    comp = gpd.read_parquet(product / "metadata" / "features.parquet")
    hedges = comp[(comp["feature_type"] == "barrier") & (comp["class"] == "hedge")]
    tf = crs.vertical_transformer()
    out = []
    for cell in cells:
        sub = hedges[hedges["tile_ids"].map(lambda t, c=cell: c in list(t))]
        sub = sub.assign(length=sub.geometry.length).sort_values(["length", "feature_id"])
        for t in list(sub.iloc[::-1].itertuples())[:per_cell]:
            mid = t.geometry.interpolate(0.5, normalized=True)
            base = float(t.ground_elev_m)
            lon, lat, h = tf.transform(mid.x, mid.y, base + 0.6 * float(t.height_m))
            _, _, hb = tf.transform(mid.x, mid.y, base)
            out.append({"cell": cell, "feature_id": t.feature_id, "lon": lon, "lat": lat,
                        "crown_h": h, "base_h": hb, "height_m": float(t.height_m)})  # fmt: skip
    return out


def targets(product: Path, cells: list[str], per_cell: int) -> list[dict[str, Any]]:
    """Per L3 cell, trees spread over its four quarters (tallest in each quarter first)."""
    from three_dgeo_tiles import crs

    lock = json.loads((product / "source_lock.json").read_text())
    crs.set_region(lock.get("region") or "nz")
    comp = gpd.read_parquet(product / "metadata" / "features.parquet")
    trees = comp[comp["feature_type"] == "tree"]
    tf = crs.vertical_transformer()
    out = []
    for cell in cells:
        sub = trees[trees["tile_ids"].map(lambda t, c=cell: c in list(t))]
        if sub.empty:
            continue
        x, y = sub.geometry.x.to_numpy(), sub.geometry.y.to_numpy()
        mx, my = np.median(x), np.median(y)
        quarter = (x >= mx).astype(int) * 2 + (y >= my).astype(int)
        picks = []
        for q in range(4):
            s = sub[quarter == q].sort_values("height_m", ascending=False)
            picks += list(s.head(max(1, per_cell // 4)).itertuples())
        for t in picks[:per_cell]:
            crown = float(t.base_elev_m) + 0.7 * float(t.height_m)
            lon, lat, h = tf.transform(t.geometry.x, t.geometry.y, crown)
            _, _, hb = tf.transform(t.geometry.x, t.geometry.y, float(t.base_elev_m))
            out.append({"cell": cell, "feature_id": t.feature_id, "lon": lon, "lat": lat,
                        "crown_h": h, "base_h": hb, "height_m": float(t.height_m)})  # fmt: skip
    return out


def main() -> None:
    from conftest import BROWSER_ENV, CHROMIUM_ARGS  # the viewer tests' browser setup
    from playwright.sync_api import sync_playwright

    from three_dgeo_tiles.serve import make_server

    ap = argparse.ArgumentParser()
    ap.add_argument("product", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--cells", nargs="+", required=True)
    ap.add_argument("--per-cell", type=int, default=4)
    ap.add_argument("--range", type=float, default=45.0)
    ap.add_argument("--pitch", type=float, default=-12.0)
    ap.add_argument("--fps-seconds", type=float, default=5.0)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    tg = targets(a.product, a.cells, a.per_cell)

    srv = make_server(a.product, REPO / "viewer", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    requests: collections.Counter[str] = collections.Counter()
    sizes: dict[str, int] = {}
    report: dict[str, Any] = {"product": a.product.name, "views": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(600_000)

        def on_response(r: Any) -> None:
            if not r.url.startswith(base):
                return
            u = r.url[len(base) :].split("?")[0]
            requests[u] += 1
            try:
                sizes[u] = len(r.body())
            except Exception:  # a failed body read is not a measurement
                sizes.setdefault(u, -1)

        page.on("response", on_response)
        page.goto(f"{base}/?test=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__test && window.__test.ready")
        page.evaluate("window.__test.waitForTiles(600000)")
        for k, t in enumerate(tg):
            look = f"{t['lon']}, {t['lat']}, {t['crown_h']}, {a.range}, {a.pitch}"
            page.evaluate(f"window.__test.lookAt({look})")
            t0 = time.monotonic()
            loaded = page.evaluate("window.__test.waitForTiles(600000)")
            load_s = time.monotonic() - t0
            frames = page.evaluate(
                """async (ms) => {
                  const s = window.__test.viewer.scene; let n = 0;
                  const f = () => { n++; }; s.postRender.addEventListener(f);
                  const t0 = performance.now();
                  while (performance.now() - t0 < ms) {
                    s.requestRender(); await new Promise(r => requestAnimationFrame(r));
                  }
                  s.postRender.removeEventListener(f);
                  return n / ((performance.now() - t0) / 1000);
                }""",
                a.fps_seconds * 1000,
            )
            mem = page.evaluate(
                "({tileset: window.__test.tileset.totalMemoryUsageInBytes,"
                " heap: performance.memory ? performance.memory.usedJSHeapSize : null})"
            )
            pick = page.evaluate(f"window.__test.pick({t['lon']}, {t['lat']}, {t['crown_h']})")
            got = ((pick or {}).get("properties") or {}).get("feature_id")
            shot = a.out / f"view-{k:02d}.png"
            page.screenshot(path=str(shot))
            report["views"].append(
                {
                    **t,
                    "loaded": loaded,
                    "load_s": round(load_s, 1),
                    "fps": round(frames, 2),
                    "memory": mem,
                    "picked": got,
                    "pick_ok": got == t["feature_id"],
                    "screenshot": shot.name,
                }
            )
            sys.stdout.write(f"view {k}: fps {frames:.1f} pick {got == t['feature_id']} ({got})\n")
        browser.close()
    srv.shutdown()

    lib = {u: n for u, n in requests.items() if "/assets/spike/" in u}
    detail = {u: sizes.get(u, -1) for u in requests if u.endswith((".trees.glb", ".patches.glb"))}
    report["library_requests"] = dict(sorted(lib.items()))
    report["library_fetched_once"] = bool(lib) and all(n == 1 for n in lib.values())
    report["library_bytes_fetched"] = sum(max(sizes.get(u, 0), 0) for u in lib)
    report["detail_tiles"] = dict(sorted(detail.items()))
    report["repeated_requests"] = {u: n for u, n in requests.items() if n > 1}
    report["total_bytes"] = sum(max(v, 0) for v in sizes.values())
    (a.out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    sys.stdout.write(
        f"library fetched once: {report['library_fetched_once']} "
        f"({len(lib)} files, {report['library_bytes_fetched']} B); "
        f"detail tiles: {len(detail)}; total {report['total_bytes']} B\n"
    )


if __name__ == "__main__":
    main()
