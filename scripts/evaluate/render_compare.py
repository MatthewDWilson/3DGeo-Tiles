# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fixed-camera, fixed-sun render comparison of two products, per context (plan E3, ADR 0085).

Renders the same review views (``stylecal.review.pick_views``, chosen from the first
product's companion layer) in both products with the viewer's fixed sun (March equinox,
11:00 local solar time), heading north, no HDR, at 1280×800 in headless Chromium, as the
viewer tests do. Writes:

- ``<out>/views/<label>-<k>.jpg``: one render per view and product, viewer panel hidden;
- ``<out>/sheets/<kind>-<context>.jpg``: one contact sheet per context, rows = views,
  columns = the two products, for human review;
- ``<out>/report.json`` and ``report.md``: views, render settings, and per product the
  per-context variants and fallbacks, product size and build time.

    3dgeo-heavy pixi run python scripts/evaluate/render_compare.py \\
        <before-product> <after-product> <out-dir> --labels default canterbury
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
from pathlib import Path
from typing import Any

import geopandas as gpd
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "packages" / "core" / "tests" / "viewer"))

WIDTH, HEIGHT = 1280, 800
THUMB_W = 640


def _out(text: str) -> None:
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def lonlat(product: Path, views: list[Any]) -> list[dict[str, Any]]:
    """Each view's target as lon, lat and ellipsoidal height (the viewer's frame)."""
    from three_dgeo_tiles import crs

    lock = json.loads((product / "source_lock.json").read_text())
    crs.set_region(lock.get("region") or "nz")
    tf = crs.vertical_transformer()
    out = []
    for v in views:
        lon, lat, h = tf.transform(v.x, v.y, v.z)
        out.append({"lon": lon, "lat": lat, "h": h})
    return out


def render(product: Path, targets: list[dict[str, Any]], views: list[Any], dest: Path,
           label: str) -> tuple[list[Path], dict[str, Any]]:  # fmt: skip
    from conftest import BROWSER_ENV, CHROMIUM_ARGS
    from playwright.sync_api import sync_playwright

    from three_dgeo_tiles.serve import make_server

    srv = make_server(product, REPO / "viewer", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    shots: list[Path] = []
    info: dict[str, Any] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        page.set_default_timeout(900_000)
        page.goto(f"{base}/?test=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__test && window.__test.ready")
        page.add_style_tag(content="#panel{display:none !important}")
        page.evaluate("window.__test.waitForTiles(600000)")
        info = page.evaluate(
            "({sunTime: window.__test.sunTime,"
            " hdr: window.__test.viewer.scene.highDynamicRange,"
            " shadows: window.__test.viewer.shadows})"
        )
        for k, (t, v) in enumerate(zip(targets, views, strict=True)):
            args = f"{t['lon']}, {t['lat']}, {t['h']}, {v.range_m}, {v.pitch_deg}"
            page.evaluate(f"window.__test.lookAt({args})")
            loaded = page.evaluate("window.__test.waitForTiles(600000)")
            path = dest / f"{label}-{k:02d}.jpg"
            page.screenshot(path=str(path.with_suffix(".png")))
            Image.open(path.with_suffix(".png")).convert("RGB").save(path, quality=88)
            path.with_suffix(".png").unlink()
            shots.append(path)
            _out(f"{label} view {k} ({v.kind}/{v.context}): loaded={loaded}")
        browser.close()
    srv.shutdown()
    return shots, info


def sheet(rows: list[tuple[str, Path, Path]], labels: tuple[str, str], title: str,
          path: Path) -> None:  # fmt: skip
    th = int(THUMB_W * HEIGHT / WIDTH)
    pad, head = 8, 26
    img = Image.new("RGB", (2 * THUMB_W + 3 * pad, head + len(rows) * (th + head) + pad), "white")
    d = ImageDraw.Draw(img)
    d.text((pad, 6), title, fill=(0, 0, 0))
    for r, (caption, a, b) in enumerate(rows):
        y = head + r * (th + head)
        d.text(
            (pad, y + 6),
            f"{caption}   |   left: {labels[0]}   right: {labels[1]}",
            fill=(40, 40, 40),
        )
        for c, src in enumerate((a, b)):
            im = Image.open(src).convert("RGB").resize((THUMB_W, th))
            img.paste(im, (pad + c * (THUMB_W + pad), y + head - 4))
    img.save(path, quality=86)


def write_report(out: Path, labels: tuple[str, str], report: dict[str, Any]) -> None:
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    lines = [f"# Render comparison: {labels[0]} vs {labels[1]}", ""]
    for lab in labels:
        s = report["products"][lab]
        size, secs = s["size_bytes"] / 1e6, s["build_seconds"]
        lines.append(f"- **{lab}:** `{s['product']}`, style `{s['style_profile']}`, "
                     f"{size:.1f} MB, build {secs:.0f} s")  # fmt: skip
    head = (
        "| Kind | Context | Features | Distinct variants (before → after) "
        "| Fallbacks (before → after) |"
    )
    lines += ["", head, "|---|---|---|---|---|"]
    pa, pb = report["products"][labels[0]]["contexts"], report["products"][labels[1]]["contexts"]
    for kind in ("building", "tree"):
        for ctx in sorted(set(pa.get(kind, {})) | set(pb.get(kind, {}))):
            ea, eb = pa.get(kind, {}).get(ctx, {}), pb.get(kind, {}).get(ctx, {})
            dv = ", ".join(f"{k} {ea.get('distinct_variants', {}).get(k, 0)}→{n}"
                           for k, n in eb.get("distinct_variants", {}).items())  # fmt: skip
            fb = ", ".join(f"{k} {ea.get('fallbacks', {}).get(k, 0)}→{n}"
                           for k, n in eb.get("fallbacks", {}).items()) or "none"  # fmt: skip
            lines.append(
                f"| {kind} | {ctx} | {eb.get('features', ea.get('features', 0))} | {dv} | {fb} |"
            )
    (out / "report.md").write_text("\n".join(lines) + "\n")


def main() -> None:
    from three_dgeo_tiles.stylecal.review import pick_views, summarise, views_json

    ap = argparse.ArgumentParser()
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--labels", nargs=2, default=("before", "after"))
    ap.add_argument("--per-context", type=int, default=2)
    keep = "Keep the renders in <out>; recompute only the product summaries."
    ap.add_argument("--report-only", action="store_true", help=keep)
    a = ap.parse_args()
    labels = (a.labels[0], a.labels[1])
    (a.out / "views").mkdir(parents=True, exist_ok=True)
    (a.out / "sheets").mkdir(parents=True, exist_ok=True)

    comp_a = gpd.read_parquet(a.before / "metadata" / "features.parquet")
    comp_b = gpd.read_parquet(a.after / "metadata" / "features.parquet")
    if a.report_only:
        report = json.loads((a.out / "report.json").read_text())
        report["products"] = {
            labels[0]: summarise(a.before, comp_a),
            labels[1]: summarise(a.after, comp_b),
        }
        write_report(a.out, labels, report)
        return
    views = pick_views(comp_a, a.per_context)
    targets = lonlat(a.before, views)
    shots_a, info_a = render(a.before, targets, views, a.out / "views", labels[0])
    shots_b, info_b = render(a.after, targets, views, a.out / "views", labels[1])

    by_ctx: dict[tuple[str, str], list[tuple[str, Path, Path]]] = {}
    for k, v in enumerate(views):
        cap = f"{v.kind} / {v.context}: cell {v.cell}, {v.n} features"
        by_ctx.setdefault((v.kind, v.context), []).append((cap, shots_a[k], shots_b[k]))
    sheets = []
    for (kind, ctx), rows in sorted(by_ctx.items()):
        p = a.out / "sheets" / f"{kind}-{ctx}.jpg"
        sheet(rows, labels, f"{kind} context '{ctx}': fixed camera (heading north), fixed sun", p)
        sheets.append(p.name)

    report = {
        "labels": list(labels),
        "render": {
            "size": [WIDTH, HEIGHT],
            "sun_time": [info_a.get("sunTime"), info_b.get("sunTime")],
            "hdr": [info_a.get("hdr"), info_b.get("hdr")],
            "heading_deg": 0,
            "renderer": "headless Chromium (SwiftShader)",
        },
        "views": views_json(views),
        "sheets": sheets,
        "products": {labels[0]: summarise(a.before, comp_a), labels[1]: summarise(a.after, comp_b)},
    }
    write_report(a.out, labels, report)
    _out(f"{len(views)} views, {len(sheets)} sheets -> {a.out}")


if __name__ == "__main__":
    main()
