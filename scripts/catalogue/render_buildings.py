# SPDX-License-Identifier: AGPL-3.0-or-later
"""Renders for the buildings catalogue (``docs/catalogue/buildings.md``).

Each entry of the spec (``scripts/catalogue/buildings.yml``) names a product (by product id), a
building (``feature_id``) and one of two fixed cameras. The camera looks at the building's
representative point, 40% of the way up the building, heading north. Sun, exposure and renderer
are those of the E3 render comparisons (ADR 0085, ``scripts/evaluate/render_compare.py``): the
viewer's fixed March-equinox sun at 11:00 local solar time, no HDR, no shadows, headless
Chromium (SwiftShader). Images are 1280x720 JPEGs, re-encoded until under 300 KB.

Entries may give ``look_from`` (another product id) to render the *same place* in a second
product, for side-by-side comparisons (official against reconstructed buildings).

    3dgeo-heavy pixi run python scripts/catalogue/render_buildings.py \\
        scripts/catalogue/buildings.yml docs/catalogue/img/buildings \\
        --products <dir> [<dir> ...] [--only <id> ...]

``--products`` lists directories searched (to depth 4) for ``<product id>/manifest.json``.
"""

from __future__ import annotations

import argparse
import io
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import yaml
from PIL import Image
from shapely import wkb

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "evaluate"))

import render_compare  # noqa: E402

from three_dgeo_tiles.stylecal.review import View  # noqa: E402

WIDTH, HEIGHT = 1280, 720
MAX_BYTES = 300_000
#: Fixed cameras: (range m, pitch degrees), heading north.
CAMERAS = {"detail": (70.0, -30.0), "block": (260.0, -35.0)}


def find_product(roots: list[Path], pid: str) -> Path:
    for root in roots:
        for depth in range(5):
            for cand in root.glob("/".join(["*"] * depth + [pid])):
                if (cand / "manifest.json").exists():
                    return cand
    raise SystemExit(f"product {pid} not found under --products")


def target(product: Path, fid: str) -> tuple[float, float, float]:
    cols = ["feature_id", "geometry", "base_elev_m", "ground_elev_m", "height_m"]
    d = pd.read_parquet(product / "metadata" / "features.parquet", columns=cols)
    row = d[d.feature_id == fid]
    if row.empty:
        raise SystemExit(f"{fid} not in {product.name}")
    r = row.iloc[0]
    p = wkb.loads(r.geometry).representative_point()
    base = r.ground_elev_m if pd.notna(r.ground_elev_m) else r.base_elev_m
    return p.x, p.y, float(base) + 0.4 * float(r.height_m or 0.0)


def save_small(src: Path, dest: Path) -> int:
    img = Image.open(src).convert("RGB")
    for q in (85, 80, 75, 70, 65, 60):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= MAX_BYTES:
            break
    dest.write_bytes(buf.getvalue())
    return buf.tell()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--products", type=Path, nargs="+", required=True)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    spec = yaml.safe_load(a.spec.read_text())
    a.out.mkdir(parents=True, exist_ok=True)
    tmp = a.out / "_raw"
    tmp.mkdir(exist_ok=True)
    render_compare.WIDTH, render_compare.HEIGHT = WIDTH, HEIGHT

    jobs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in spec["renders"]:
        if a.only and e["id"] not in a.only:
            continue
        src = find_product(a.products, e["product"])
        x, y, z = target(src, e["feature"])
        rng, pitch = CAMERAS[e.get("camera", "detail")]
        view = View("building", e["id"], "", x, y, z, 1, rng, pitch)
        jobs[e.get("look_from") or e["product"]].append({"id": e["id"], "view": view, "src": src})

    for pid, items in sorted(jobs.items()):
        product = find_product(a.products, pid)
        views = [it["view"] for it in items]
        targets = render_compare.lonlat(items[0]["src"], views)
        shots, info = render_compare.render(product, targets, views, tmp, pid)
        for it, shot in zip(items, shots, strict=True):
            n = save_small(shot, a.out / f"{it['id']}.jpg")
            sun, hdr = info.get("sunTime"), info.get("hdr")
            render_compare._out(f"{it['id']}: {n // 1000} KB  (sun {sun}, hdr {hdr})")
            shot.unlink()
    tmp.rmdir()


if __name__ == "__main__":
    main()
