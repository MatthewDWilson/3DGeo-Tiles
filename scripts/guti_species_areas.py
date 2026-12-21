# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write a species-area file (ADR 0104) for an AOI from GUTI, the Global Urban Tree
Inventory (ADR 0105 §5). GUTI is CC BY-NC 4.0: a build that uses the file must accept
that licence (``--accept-licence CC-BY-NC-4.0``) and its product is non-commercial.

    pixi run python scripts/guti_species_areas.py --xlsx <GUTI v1.0 .xlsx> \\
        --aoi aois/porirua.geojson --out ~/porirua-guti.geojson [--city Wellington]

Download the spreadsheet yourself from figshare (doi:10.6084/m9.figshare.12062634.v1);
the script checks it is v1.0 by its md5.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import shapely
from shapely.geometry import mapping, shape

from three_dgeo_tiles.vegetation import guti, taxa
from three_dgeo_tiles.vegetation.stage import TREE_MODELS


def _known() -> object:
    table = taxa.load_table()
    idx = taxa.model_index(TREE_MODELS)
    shapes = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}

    def known(name: str) -> bool:
        try:
            taxa.weighted({name: 1}, table, idx, shapes)
        except ValueError:
            return False
        return True

    return known


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--xlsx", type=Path, required=True, help="GUTI v1.0 spreadsheet")
    ap.add_argument("--aoi", type=Path, required=True, help="AOI GeoJSON (CRS84)")
    ap.add_argument("--out", type=Path, required=True, help="species-area GeoJSON to write")
    ap.add_argument("--city", help="a GUTI city by name (default: the nearest within 50 km)")
    a = ap.parse_args()

    doc = json.loads(a.aoi.read_text(encoding="utf-8"))
    feats = doc.get("features") or [doc]
    geom = shapely.union_all([shape(f.get("geometry", f)) for f in feats])
    c = geom.centroid
    try:
        areas, summary = guti.species_areas(
            guti.read(a.xlsx), mapping(geom), (c.x, c.y), _known(), city=a.city
        )
    except guti.GutiError as exc:
        sys.stderr.write(f"guti: {exc}\n")
        return 1
    a.out.write_text(json.dumps(areas, indent=1) + "\n", encoding="utf-8")
    snippet = {
        "vegetation": {
            "species_areas": {
                "path": str(a.out),
                "licence": guti.LICENCE,
                "attribution": guti.ATTRIBUTION,
                "title": f"GUTI v1.0 species, {summary['city']}",
            }
        }
    }
    sys.stdout.write(
        f"{summary['city']}, {summary['country']} ({summary['distance_km']} km): "
        f"{summary['used']} of {summary['species']} species are in the taxa table; "
        f"wrote {a.out}\n\nAdd to your config (the build then asks you to accept "
        f"{guti.LICENCE}; the product becomes non-commercial):\n\n"
        + json.dumps(snippet, indent=1)
        + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
