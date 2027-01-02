# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write ``viewer/viewpoints.json`` from chosen target points (plan §11 item 5).

Targets were chosen in M2 from an Overture ``2026-11-18.0`` extract of ``places/place``,
``base/land_use`` and ``base/water`` over the AOI (see ``docs/evidence/m2/viewpoints.md``).
This script only turns each target into a camera pose, so the file is reproducible:

    pixi run python scripts/propose_viewpoints.py

Camera: placed ``range`` metres from the target (slant), looking along ``heading`` and
down at ``pitch``. Heights are ellipsoidal (what CesiumJS expects); the target's
ground is taken as H = 5 m NZVD2016, converted with the NZGeoid2016 grid.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from pyproj import Geod, Transformer

from three_dgeo_tiles.crs import CRS84, NZTM, vertical_transformer

REPO = Path(__file__).resolve().parents[1]
OVERTURE_RELEASE = "2026-11-18.0"
GROUND_H = 5.0  # NZVD2016, typical for Kaiapoi; refined from the DEM in M5

# id, name, type, target lon, lat, heading, pitch, range, Overture source id, note
CANDIDATES = [
    (
        "overview",
        "Overview from the south",
        "overview",
        172.6526,
        -43.3826,
        0,
        -40,
        2600,
        None,
        "Whole AOI",
    ),
    (
        "res-mansfield",
        "Mansfield Drive (south-west)",
        "residential",
        172.64901,
        -43.38915,
        30,
        -35,
        450,
        "95fe1dd9-3185-31f2-b3f1-f899d6ae9500",
        "Largest residential land_use polygon in the AOI (12.8 ha)",
    ),
    (
        "res-forrest",
        "Forrest Lane (north-east)",
        "residential",
        172.66411,
        -43.37389,
        210,
        -35,
        450,
        "94d53784-7993-3989-a1ea-ea3f18c145fc",
        "Residential land_use north of the river (6.9 ha)",
    ),
    (
        "com-williams",
        "Williams Street town centre",
        "commercial",
        172.65645,
        -43.38331,
        340,
        -20,
        250,
        "894a2262-75ab-3418-bd77-b32715d1fbff",
        "Retail land_use; 74 Overture places within 150 m (densest in the AOI)",
    ),
    (
        "com-hakarau",
        "Hakarau Road shops (north)",
        "commercial",
        172.64863,
        -43.37633,
        0,
        -35,
        450,
        "a7f621a5-7ccc-3444-8a35-e9c2cc3fe8c5",
        "Largest retail land_use polygon (7.5 ha); 8 places within 150 m",
    ),
    (
        "river-raven-quay",
        "Kaiapoi River at Raven Quay",
        "river",
        172.65636,
        -43.38163,
        135,
        -30,
        400,
        "103fdfc4-1b01-3e92-a9c0-ceaf7987cd81",
        "Kaiapoi River centreline (3.2 km in the AOI) at the town centre, looking downstream",
    ),
    (
        "river-cam",
        "Cam River / Ruataniwha confluence",
        "river",
        172.65285,
        -43.37752,
        250,
        -30,
        400,
        "6e47e9ec-c86a-372b-8c6c-c216ac35eeca",
        "Where the Cam River joins the Kaiapoi River, near Smith Street",
    ),
    (
        "park-norman-kirk",
        "Norman Kirk Park",
        "park",
        172.66500,
        -43.38387,
        300,
        -35,
        450,
        "6112bbdd-deec-3222-895b-e0aeb96560b4",
        "Largest park in the AOI (11.9 ha)",
    ),
    (
        "park-domain",
        "Kaiapoi Domain",
        "park",
        172.65851,
        -43.37417,
        180,
        -35,
        450,
        "efb22cb8-e52c-3f30-9349-4c5a67e6cd09",
        "Park (5.6 ha) beside Kaiapoi Park, north of the river",
    ),
]


def main() -> None:
    geod = Geod(ellps="GRS80")
    to_nztm = Transformer.from_crs(CRS84, NZTM, always_xy=True)
    vt = vertical_transformer()
    out = []
    for vid, name, vtype, lon, lat, heading, pitch, rng, src, note in CANDIDATES:
        x, y = to_nztm.transform(lon, lat)
        _, _, h_ground = vt.transform(x, y, GROUND_H)
        horiz = rng * math.cos(math.radians(-pitch))
        up = rng * math.sin(math.radians(-pitch))
        cam_lon, cam_lat, _ = geod.fwd(lon, lat, (heading + 180) % 360, horiz)
        vp = {
            "id": vid,
            "name": name,
            "type": vtype,
            "lon": round(cam_lon, 6),
            "lat": round(cam_lat, 6),
            "height": round(h_ground + up, 1),
            "heading": heading,
            "pitch": pitch,
            "target": {"lon": lon, "lat": lat, "h": round(h_ground, 2)},
            "note": note,
        }
        if src:
            vp["source"] = {"overture_release": OVERTURE_RELEASE, "overture_id": src}
        out.append(vp)
    doc = {
        "version": 1,
        "status": "confirmed at R2 (issue #6, 2026-12-10)",
        "height_reference": "ellipsoidal (WGS84), metres",
        "viewpoints": out,
    }
    path = REPO / "viewer" / "viewpoints.json"
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
