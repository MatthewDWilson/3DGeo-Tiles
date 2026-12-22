# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fixed ground-level renders of the street-realism views (workstream H, ADR 0109).

Renders every view in ``docs/evidence/street-realism/viewpoints.json`` at each eye
height (1.7 m looking level, 20 m looking 15° down) with the viewer's fixed sun (March
equinox, 11:00 local solar time), no HDR, at 1280×800 in headless Chromium, as the
viewer tests do. The camera is set from the file alone, so two products of one site
are rendered from exactly the same poses. Writes into ``<out>/<label>/``:

- ``<site>-<view>-<eye>.jpg``: one render per view and eye height, viewer panel hidden;
- ``<site>-sheet.jpg``: a contact sheet per site, rows = views, columns = eye heights;
- ``report.json``: the poses, the render settings and, per site, the product's
  fingerprint, version, size and each view's median frame time.

With ``--compare <other-label>`` it also writes ``<out>/compare-<other>-<label>/``:
one sheet per site with the other label's renders on the left and this label's on the
right. Frame times are from software rendering, so compare them only between runs on
the same machine.

    3dgeo-heavy pixi run python scripts/evaluate/street_views.py <out-dir> --label before \\
        --product porirua=<product> --product kaiapoi=<product>

``--sample-ground`` prints each view's ground height (ellipsoidal) as the loaded tiles
give it, for filling in the viewpoint file, and renders nothing.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import threading
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
VIEWPOINTS = REPO / "docs" / "evidence" / "street-realism" / "viewpoints.json"
WIDTH, HEIGHT = 1280, 800
THUMB_W = 640
FRAMES = 40


@dataclass(frozen=True)
class Pose:
    """One camera pose: a view at one eye height. Heights are ellipsoidal metres."""

    site: str
    view: str
    name: str
    eye_m: float
    lon: float
    lat: float
    height: float
    heading_deg: float
    pitch_deg: float

    @property
    def stem(self) -> str:
        eye = f"{self.eye_m:g}".replace(".", "p")
        return f"{self.site}-{self.view}-{eye}m"


def _out(text: str) -> None:
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def load_viewpoints(path: Path = VIEWPOINTS) -> dict[str, Any]:
    """Read and check the viewpoint file."""
    doc = json.loads(path.read_text())
    eyes = doc["eye_heights"]
    if not eyes or any(e["eye_m"] <= 0 or not -90 <= e["pitch_deg"] <= 90 for e in eyes):
        raise ValueError("eye_heights: need eye_m > 0 and pitch_deg within ±90")
    for site, entry in doc["sites"].items():
        ids = [v["id"] for v in entry["views"]]
        if len(set(ids)) != len(ids):
            raise ValueError(f"{site}: duplicate view ids")
        for v in entry["views"]:
            if not (-180 <= v["lon"] <= 180 and -90 <= v["lat"] <= 90):
                raise ValueError(f"{site}/{v['id']}: lon/lat out of range")
            if not 0 <= v["heading_deg"] < 360:
                raise ValueError(f"{site}/{v['id']}: heading_deg must be in [0, 360)")
            if v.get("ground_h") is not None and not math.isfinite(v["ground_h"]):
                raise ValueError(f"{site}/{v['id']}: ground_h must be finite")
    return doc


def poses(doc: dict[str, Any], site: str) -> list[Pose]:
    """The site's camera poses, in file order: each view at each eye height."""
    out = []
    for v in doc["sites"][site]["views"]:
        if v.get("ground_h") is None:
            raise ValueError(f"{site}/{v['id']}: no ground_h (run --sample-ground)")
        for e in doc["eye_heights"]:
            out.append(
                Pose(
                    site=site,
                    view=v["id"],
                    name=v["name"],
                    eye_m=float(e["eye_m"]),
                    lon=float(v["lon"]),
                    lat=float(v["lat"]),
                    height=float(v["ground_h"]) + float(e["eye_m"]),
                    heading_deg=float(v["heading_deg"]),
                    pitch_deg=float(e["pitch_deg"]),
                )
            )
    return out


_SET_VIEW = """(p) => {
  const t = window.__test, C = Cesium;
  t.viewer.camera.setView({
    destination: C.Cartesian3.fromDegrees(p.lon, p.lat, p.height),
    orientation: {heading: C.Math.toRadians(p.heading_deg),
                  pitch: C.Math.toRadians(p.pitch_deg), roll: 0},
  });
  t.tilesLoaded = false;
}"""

_FRAME_MS = """async (n) => {
  const dt = [];
  let last = await new Promise((r) => requestAnimationFrame(r));
  for (let i = 0; i < n; i++) {
    const now = await new Promise((r) => requestAnimationFrame(r));
    dt.push(now - last);
    last = now;
  }
  dt.sort((a, b) => a - b);
  return dt[Math.floor(dt.length / 2)];
}"""

_SAMPLE = """async (p) => {
  const t = window.__test, C = Cesium;
  const out = await t.viewer.scene.sampleHeightMostDetailed(
    [C.Cartographic.fromDegrees(p.lon, p.lat)]);
  return out[0] ? out[0].height : null;
}"""


def _open(product: Path) -> tuple[Any, Any, Any, Any]:
    """Serve the product and open the viewer; returns (server, playwright, browser, page)."""
    sys.path.insert(0, str(REPO / "packages" / "core" / "tests" / "viewer"))
    from conftest import BROWSER_ENV, CHROMIUM_ARGS
    from playwright.sync_api import sync_playwright

    from three_dgeo_tiles.serve import make_server

    srv = make_server(product, REPO / "viewer", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    pw = sync_playwright().start()
    browser = pw.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
    page.set_default_timeout(900_000)
    page.goto(f"http://127.0.0.1:{srv.server_address[1]}/?test=1", wait_until="domcontentloaded")
    page.wait_for_function("window.__test && window.__test.ready")
    page.add_style_tag(content="#panel{display:none !important}")
    page.evaluate("window.__test.waitForTiles(600000)")
    return srv, pw, browser, page


def _close(srv: Any, pw: Any, browser: Any) -> None:
    browser.close()
    pw.stop()
    srv.shutdown()


def render(product: Path, site_poses: list[Pose], dest: Path) -> dict[str, Any]:
    """Render the poses from one product; returns the render settings and frame times."""
    from PIL import Image

    srv, pw, browser, page = _open(product)
    info: dict[str, Any] = page.evaluate(
        "({sun_time: window.__test.sunTime,"
        " hdr: window.__test.viewer.scene.highDynamicRange,"
        " shadows: window.__test.viewer.shadows})"
    )
    info["views"] = {}
    for p in site_poses:
        page.evaluate(_SET_VIEW, asdict(p))
        loaded = page.evaluate("window.__test.waitForTiles(600000)")
        frame_ms = page.evaluate(_FRAME_MS, FRAMES)
        png = dest / f"{p.stem}.png"
        page.screenshot(path=str(png))
        Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=88)
        png.unlink()
        info["views"][p.stem] = {"tiles_loaded": bool(loaded), "frame_ms": round(frame_ms, 1)}
        _out(f"{p.stem}: loaded={loaded} frame={frame_ms:.0f} ms")
    info["errors"] = page.evaluate("window.__test.errors")
    _close(srv, pw, browser)
    return info


def sample_ground(product: Path, views: list[dict[str, Any]]) -> dict[str, float | None]:
    """Each view's ground height (ellipsoidal) from the product's loaded tiles."""
    srv, pw, browser, page = _open(product)
    out: dict[str, float | None] = {}
    for v in views:
        # Look straight down from 150 m first, so the tiles under the point are loaded.
        page.evaluate(f"window.__test.lookAt({v['lon']}, {v['lat']}, 0, 150, -90)")
        page.evaluate("window.__test.waitForTiles(600000)")
        h = page.evaluate(_SAMPLE, {"lon": v["lon"], "lat": v["lat"]})
        out[v["id"]] = None if h is None else round(h, 2)
    _close(srv, pw, browser)
    return out


def product_summary(product: Path) -> dict[str, Any]:
    """Fingerprint, version and size of a product folder."""
    manifest = json.loads((product / "manifest.json").read_text())
    files = [f for f in product.rglob("*") if f.is_file()]
    return {
        "fingerprint": product.name,
        "generator": manifest.get("generator"),
        "style_profile": (manifest.get("style_profile") or {}).get("id")
        if isinstance(manifest.get("style_profile"), dict)
        else manifest.get("style_profile"),
        "size_bytes": sum(f.stat().st_size for f in files),
        "files": len(files),
    }


def sheet(rows: list[tuple[str, list[Path]]], columns: list[str], title: str, path: Path) -> None:
    """A contact sheet: one captioned row of thumbnails per entry."""
    from PIL import Image, ImageDraw

    th = int(THUMB_W * HEIGHT / WIDTH)
    pad, head = 8, 26
    n = len(columns)
    img = Image.new(
        "RGB", (n * THUMB_W + (n + 1) * pad, head + len(rows) * (th + head) + pad), "white"
    )
    d = ImageDraw.Draw(img)
    d.text((pad, 6), title, fill=(0, 0, 0))
    for r, (caption, shots) in enumerate(rows):
        y = head + r * (th + head)
        d.text((pad, y + 6), f"{caption}   |   " + "   |   ".join(columns), fill=(40, 40, 40))
        for c, src in enumerate(shots):
            im = Image.open(src).convert("RGB").resize((THUMB_W, th))
            img.paste(im, (pad + c * (THUMB_W + pad), y + head - 4))
    img.save(path, quality=86)


def _products(args: list[str]) -> dict[str, Path]:
    out = {}
    for a in args:
        site, _, path = a.partition("=")
        p = Path(path).expanduser()
        if not (p / "tileset.json").is_file():
            raise SystemExit(f"--product {site}: no tileset.json in {path}")
        out[site] = p
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--product", action="append", default=[], metavar="SITE=PATH", required=True)
    ap.add_argument("--label", default="before")
    ap.add_argument("--compare", metavar="LABEL", help="also pair with this label's renders")
    ap.add_argument("--viewpoints", type=Path, default=VIEWPOINTS)
    ap.add_argument("--sample-ground", action="store_true")
    a = ap.parse_args()
    doc = load_viewpoints(a.viewpoints)
    products = _products(a.product)
    unknown = sorted(set(products) - set(doc["sites"]))
    if unknown:
        raise SystemExit(f"not in {a.viewpoints.name}: {', '.join(unknown)}")

    if a.sample_ground:
        heights = {s: sample_ground(p, doc["sites"][s]["views"]) for s, p in products.items()}
        _out(json.dumps(heights, indent=1))
        return

    dest = a.out / a.label
    dest.mkdir(parents=True, exist_ok=True)
    eyes = [f"{e['eye_m']:g} m, pitch {e['pitch_deg']:g}°" for e in doc["eye_heights"]]
    report: dict[str, Any] = {
        "label": a.label,
        "render": {"size": [WIDTH, HEIGHT], "renderer": "headless Chromium (SwiftShader)"},
        "eye_heights": doc["eye_heights"],
        "sites": {},
    }
    for site, product in products.items():
        site_poses = poses(doc, site)
        info = render(product, site_poses, dest)
        by_view: dict[str, list[Pose]] = {}
        for p in site_poses:
            by_view.setdefault(p.view, []).append(p)
        rows = [
            (f"{ps[0].view}: {ps[0].name}", [dest / f"{p.stem}.jpg" for p in ps])
            for ps in by_view.values()
        ]
        title = f"{site} ({a.label}): fixed street views, fixed sun {info['sun_time']}"
        sheet(rows, eyes, title, dest / f"{site}-sheet.jpg")
        report["sites"][site] = {
            "product": product_summary(product),
            "poses": [asdict(p) for p in site_poses],
            **info,
        }
        if a.compare:
            other = a.out / a.compare
            cmp_dir = a.out / f"compare-{a.compare}-{a.label}"
            cmp_dir.mkdir(exist_ok=True)
            pairs = [
                (f"{p.view} at {p.eye_m:g} m: {p.name}",
                 [other / f"{p.stem}.jpg", dest / f"{p.stem}.jpg"])
                for p in site_poses
            ]  # fmt: skip
            sheet(pairs, [a.compare, a.label], f"{site}: {a.compare} vs {a.label}",
                  cmp_dir / f"{site}-sheet.jpg")  # fmt: skip
    (dest / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    _out(f"{sum(len(s['poses']) for s in report['sites'].values())} renders -> {dest}")


if __name__ == "__main__":
    main()
