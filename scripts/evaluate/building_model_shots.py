# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pictures of a single-building model (ADR 0156) in a real product, through the viewer.

For each camera it renders two pictures: the product as built, and the same view with
the named features hidden and the model standing at its recorded anchor. The product's
files aren't changed: both happen in the browser. A heavy job::

    3dgeo-heavy pixi run python scripts/evaluate/building_model_shots.py <out-dir> \\
        --model sky_tower --product build/auckland-central/<fingerprint> \\
        --hide bldg:overture:<id> [--hide ...] --camera street:215:420:2:12 [--camera ...]

A camera is ``name:bearing:distance:height:pitch``: where it stands from the model
(degrees clockwise from north, metres), its height above the anchor, and its pitch.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 1100, 1100

_ADD = """async (a) => {
  const C = Cesium, t = window.__test, bin = Uint8Array.from(atob(a.glb), (c) => c.charCodeAt(0));
  const url = URL.createObjectURL(new Blob([bin], {type: "model/gltf-binary"}));
  const at = C.Cartesian3.fromDegrees(a.lon, a.lat, a.height);
  const m = await C.Model.fromGltfAsync({url, upAxis: C.Axis.Y, forwardAxis: C.Axis.X, modelMatrix:
    C.Transforms.headingPitchRollToFixedFrame(at,
      new C.HeadingPitchRoll(C.Math.toRadians(a.heading), 0, 0))});
  m.show = false;
  t.viewer.scene.primitives.add(m);
  window.__model = m;
  await new Promise((r) => m.ready ? r() : m.readyEvent.addEventListener(r));
}"""
_SHOW = """(a) => {
  const ps = window.__test.viewer.scene.primitives;
  window.__model.show = a.on;
  for (let i = 0; i < ps.length; i++) if (ps.get(i) instanceof Cesium.Cesium3DTileset)
    ps.get(i).style = a.on && a.hide.length ? new Cesium.Cesium3DTileStyle({
      show: a.hide.map((h) => "${feature_id} !== '" + h + "'").join(" && ")}) : undefined;
}"""


def place(name: str) -> tuple[float, float, float, float]:
    """Longitude, latitude, ellipsoidal height and grid convergence (degrees) of a model."""
    from pyproj import Proj

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.buildings import models

    a = models.record(name).anchor
    crs.set_region(a.region)
    lon, lat, h = crs.vertical_transformer().transform(a.easting, a.northing, a.height_m)
    factors = Proj(a.horizontal_crs).get_factors(lon, lat)
    return lon, lat, h, float(factors.meridian_convergence)


def shoot(args: argparse.Namespace) -> None:
    from PIL import Image

    from three_dgeo_tiles.buildings import models

    sys.path.insert(0, str(REPO / "scripts" / "evaluate"))
    import street_views as sv

    lon, lat, h, convergence = place(args.model)
    sv.WIDTH, sv.HEIGHT = WIDTH, HEIGHT
    srv, pw, browser, page = sv._open(args.product.resolve())
    try:
        page.evaluate(_ADD, {"glb": base64.b64encode(models.glb(args.model)).decode(), "lon": lon,
                             "lat": lat, "height": h, "heading": convergence})  # fmt: skip
        args.out.mkdir(parents=True, exist_ok=True)
        for spec in args.camera:
            name, bearing, dist, up, pitch = spec.split(":")
            b, d = math.radians(float(bearing)), float(dist)
            pose = {"lon": lon + d * math.sin(b) / (111_320 * math.cos(math.radians(lat))),
                    "lat": lat + d * math.cos(b) / 110_950, "height": h + float(up),
                    "heading_deg": (float(bearing) + 180) % 360,
                    "pitch_deg": float(pitch)}  # fmt: skip
            pair = []
            for on in (False, True):
                page.evaluate(_SHOW, {"on": on, "hide": args.hide})
                page.evaluate(sv._SET_VIEW, pose)
                loaded = page.evaluate("window.__test.waitForTiles(600000)")
                page.evaluate(sv._FRAME_MS, 6)
                png = args.out / f"{args.model}-{name}-{'model' if on else 'block'}.png"
                page.screenshot(path=str(png))
                pair.append(Image.open(png).convert("RGB"))
                png.unlink()
                sys.stdout.write(f"{png.stem}: loaded={loaded}\n")
            both = Image.new("RGB", (2 * WIDTH + 10, HEIGHT), "white")
            both.paste(pair[0], (0, 0))
            both.paste(pair[1], (WIDTH + 10, 0))
            both.save(args.out / f"{args.model}-{name}.jpg", quality=86)
        sys.stdout.write(json.dumps(page.evaluate("window.__test.errors")) + "\n")
    finally:
        sv._close(srv, pw, browser)


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--model", required=True)
    ap.add_argument("--product", type=Path, required=True)
    ap.add_argument("--hide", action="append", default=[], metavar="FEATURE_ID")
    ap.add_argument("--camera", action="append", required=True)
    shoot(ap.parse_args())


if __name__ == "__main__":
    main()
