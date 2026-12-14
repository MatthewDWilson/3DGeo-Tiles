# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the tilesets compared in ADR 0025 from a product's buildings layer.

usage: python variants.py <product dir> <out dir> <viewpoints.json> <viewpoint id>

- collapsed.json: the layer as built (L1 -> L3, ADR 0016 item 13);
- strict.json: an empty L2 node per quadrant, geometricError equal to its L1 parent;
- stricthalf.json: the same with half the L1 error (the control that must fail);
- view.json: the viewpoint camera and target in EPSG:4978.
Content URIs are rewritten to ``bld/...``: link ``<out>/bld`` to the layer directory.
"""

import copy
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

product, out = Path(sys.argv[1]), Path(sys.argv[2])
doc = json.loads((product / "layers" / "buildings" / "tileset.json").read_text())


def fix(n: dict) -> None:
    if "content" in n:
        n["content"]["uri"] = "bld/" + n["content"]["uri"]
    for c in n.get("children", []):
        fix(c)


def union(boxes: list[list[float]]) -> list[float]:
    lo = np.min(
        [np.array(b[:3]) - np.abs(np.array(b[3:12]).reshape(3, 3)).sum(0) for b in boxes], 0
    )
    hi = np.max(
        [np.array(b[:3]) + np.abs(np.array(b[3:12]).reshape(3, 3)).sum(0) for b in boxes], 0
    )
    c, h = (lo + hi) / 2, (hi - lo) / 2
    return [*c.tolist(), h[0], 0, 0, 0, h[1], 0, 0, 0, h[2]]


fix(doc["root"])
out.mkdir(parents=True, exist_ok=True)
(out / "collapsed.json").write_text(json.dumps(doc))
for name, factor in (("strict", 1.0), ("stricthalf", 0.5)):
    st = copy.deepcopy(doc)
    for l1 in st["root"]["children"]:
        groups: dict[tuple[int, int], list[dict]] = {}
        for ch in l1.get("children", []):
            _, _, ix, iy = ch["extras"]["tile_id"].split("/")
            groups.setdefault((int(ix) // 2, int(iy) // 2), []).append(ch)
        l1["children"] = [
            {"boundingVolume": {"box": union([c["boundingVolume"]["box"] for c in cs])},
             "geometricError": l1["geometricError"] * factor, "children": cs,
             "extras": {"tile_id": f"nztm-q/2/{k[0]}/{k[1]}"}}
            for k, cs in sorted(groups.items())
        ]  # fmt: skip
    (out / f"{name}.json").write_text(json.dumps(st))
vps = json.loads(Path(sys.argv[3]).read_text())
vps = vps["viewpoints"] if isinstance(vps, dict) else vps
vp = next(v for v in vps if v["id"] == sys.argv[4])
t = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)
view = {
    "cam": t.transform(vp["lon"], vp["lat"], vp["height"]),
    "tgt": t.transform(vp["target"]["lon"], vp["target"]["lat"], vp["target"]["h"]),
}
(out / "view.json").write_text(json.dumps(view))
