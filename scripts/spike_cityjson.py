# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spike (issue 12): export a built product's buildings, water and terrain as CityJSON 2.0.

Not part of the pipeline, and changes no product. It reads the stage outputs a product
was built from (``$THREEDGEO_DATA_DIR/work/<aoi>/<stage>/<fp16>/``, named in the
product's manifest), *before* tiling:

- **Buildings:** roofer's own CityJSONSeq (``_batches/*/roofer/out/*.city.jsonl``) for
  buildings the stage built from roofer, with its semantic surfaces, and the floor
  moved to the stage's ``base_elev_m`` as ``snap_ground`` does; our LoD1 extrusion as a
  closed solid for the others. Attributes from the buildings companion, so the
  ``feature_id`` is the tiles' feature ID.
- **Water:** one ``WaterBody`` per water polygon, a flat ``WaterSurface`` at the
  stage's surface height (level + offset).
- **Terrain:** one ``TINRelief`` from the level-3 terrain meshes (before skirts).

    pixi run python scripts/spike_cityjson.py build/kaiapoi-poc/<product> out/ \\
        [--layers buildings,water,terrain]

Heights are NZVD2016 (the region's vertical CRS); the reference system is the compound
CRS. Writes ``<aoi>.city.json`` and a summary JSON.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import shapely
from shapely.geometry.polygon import orient

from three_dgeo_tiles.config import data_dir
from three_dgeo_tiles.logging import get_logger

log = get_logger("spike_cityjson")

SCALE = 0.001
EXTENSION = json.loads((Path(__file__).parent / "cityjson" / "3dgeo-tiles.ext.json").read_text())
SNAP_FLOOR = True  # --no-snap: roofer's floor as written (to test what the snap changes)
TERRAIN_PER_TILE = True  # --terrain-single-tin turns it off
SNAP_TOL_M = 0.01  # roofer floor ring: vertices within 1 cm of the lowest (snap_ground)
ATTRS = [
    "height_m", "height_source", "height_confidence", "lod", "reconstruction_method",
    "fallback_reason", "source_provider", "source_record_id", "source_release",
    "ground_elev_m", "base_elev_m", "roof_elev_max_m", "synthetic_appearance",
]  # fmt: skip


class Vertices:
    """Integer vertices (CityJSON ``transform``), de-duplicated."""

    def __init__(self, translate: tuple[float, float, float]) -> None:
        self.translate = translate
        self.index: dict[tuple[int, int, int], int] = {}
        self.items: list[list[int]] = []

    def add(self, x: float, y: float, z: float) -> int:
        k = (
            round((x - self.translate[0]) / SCALE),
            round((y - self.translate[1]) / SCALE),
            round((z - self.translate[2]) / SCALE),
        )
        i = self.index.get(k)
        if i is None:
            i = self.index[k] = len(self.items)
            self.items.append(list(k))
        return i

    def ring(self, pts: Any) -> list[int]:
        out = [self.add(*p) for p in pts]
        # drop consecutive duplicates after quantisation (and a closing repeat)
        ring = [v for j, v in enumerate(out) if j == 0 or v != out[j - 1]]
        if len(ring) > 1 and ring[0] == ring[-1]:
            ring.pop()
        return ring


def _clean(v: Any) -> Any:
    if isinstance(v, (np.floating, float)):
        return None if math.isnan(float(v)) else round(float(v), 3)
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.bool_):
        return bool(v)
    return v


def _attributes(row: Any) -> dict[str, Any]:
    out = {k: _clean(row[k]) for k in ATTRS if k in row and row[k] is not None}
    out = {"feature_id": row["feature_id"]} | {k: v for k, v in out.items() if v not in (None, "")}
    if row.get("licence_refs"):
        out["licence_refs"] = json.loads(row["licence_refs"])
    out["procedural"] = row.get("height_source") == "procedural"
    return out


def _stage_dir(work: Path, product: Path, stage: str) -> Path:
    fp = json.loads((product / "manifest.json").read_text())["stages"][stage]
    return work / stage / fp[:16]


# ------------------------------------------------------------------------- buildings
def _roofer_features(stage: Path) -> dict[str, dict[str, Any]]:
    """feature_id -> {lod: (vertices float (n,3), boundaries, semantics)} from roofer."""
    out: dict[str, dict[str, Any]] = {}
    for f in sorted(stage.glob("_batches/*/roofer/out/*.city.jsonl")):
        lines = f.read_text().splitlines()
        tr = json.loads(lines[0])["transform"]
        sc, tl = np.array(tr["scale"]), np.array(tr["translate"])
        for line in lines[1:]:
            feat = json.loads(line)
            verts = np.asarray(feat["vertices"], dtype=np.float64) * sc + tl
            parent = feat["id"]
            for obj in feat["CityObjects"].values():
                if obj["type"] != "BuildingPart":
                    continue
                for g in obj.get("geometry", []):
                    out.setdefault(parent, {})[g["lod"]] = (verts, g)
    return out


def _roofer_solid(
    verts: np.ndarray, g: dict[str, Any], base: float, vx: Vertices
) -> dict[str, Any] | None:
    """roofer's Solid with its floor moved to ``base`` (snap_ground), re-indexed."""
    used = sorted({i for shell in g["boundaries"] for srf in shell for ring in srf for i in ring})
    zmin = verts[used, 2].min()
    v = verts.copy()
    floor = np.isclose(v[:, 2], zmin, atol=SNAP_TOL_M)
    if SNAP_FLOOR:
        v[floor, 2] = base
    shells, kept = [], []
    for shell in g["boundaries"]:
        surfaces, keep = [], []
        for j, srf in enumerate(shell):
            rings = [vx.ring(v[ring]) for ring in srf]
            if len(rings[0]) < 3:
                # zero-area once the floor moves (a sliver wall between floor vertices
                # less than 1 cm apart in height): drop the surface, not the solid
                continue
            surfaces.append([r for r in rings if len(r) >= 3])
            keep.append(j)
        shells.append(surfaces)
        kept.append(keep)
    if not any(shells):
        return None
    geom = {"type": "Solid", "lod": g["lod"], "boundaries": shells}
    if g.get("semantics"):
        surfaces = [
            {k: val for k, val in s.items() if not k.startswith("rf_")}
            for s in g["semantics"]["surfaces"]
        ]
        values = [
            [vals[j] for j in keep]
            for vals, keep in zip(g["semantics"]["values"], kept, strict=True)
        ]
        geom["semantics"] = {"surfaces": surfaces, "values": values}
    return geom


def _extrusion(poly: shapely.Polygon, base: float, top: float, vx: Vertices) -> dict[str, Any]:
    """Our LoD1 prism as a closed Solid: ground (down), roof (up), one wall per edge."""
    poly = orient(poly, 1.0)  # exterior CCW, holes CW
    rings = [np.asarray(poly.exterior.coords)[:-1]] + [
        np.asarray(r.coords)[:-1] for r in poly.interiors
    ]
    ground = [vx.ring([(x, y, base) for x, y in r[::-1]]) for r in rings]
    roof = [vx.ring([(x, y, top) for x, y in r]) for r in rings]
    surfaces, values = [ground, roof], [0, 1]
    for r in rings:
        n = len(r)
        for j in range(n):
            (x0, y0), (x1, y1) = r[j], r[(j + 1) % n]
            wall = vx.ring([(x0, y0, base), (x1, y1, base), (x1, y1, top), (x0, y0, top)])
            if len(wall) >= 3:
                surfaces.append([wall])
                values.append(2)
    return {
        "type": "Solid",
        "lod": "1",
        "boundaries": [surfaces],
        "semantics": {
            "surfaces": [{"type": "GroundSurface"}, {"type": "RoofSurface"},
                         {"type": "WallSurface"}],
            "values": [values],
        },
    }  # fmt: skip


def buildings(product: Path, work: Path, vx: Vertices, objs: dict[str, Any]) -> dict[str, Any]:
    stage = _stage_dir(work, product, "buildings")
    comp = gpd.read_parquet(stage / "_companion.parquet")
    roofer = _roofer_features(stage)
    stats: dict[str, int] = {}
    for _, row in comp.sort_values("feature_id").iterrows():
        fid = row["feature_id"]
        geoms: list[dict[str, Any]] = []
        method = str(row["reconstruction_method"])
        base = float(row["base_elev_m"])
        if method.startswith("roofer") and fid in roofer:
            chosen = "2.2" if row["lod"] == "LoD2.2" else "1.2"
            for lod in ("1.2", "2.2"):
                if lod == "2.2" and chosen == "1.2":
                    continue  # the stage rejected roofer's LoD2.2
                if lod in roofer[fid]:
                    g = _roofer_solid(*roofer[fid][lod], base, vx)
                    if g is not None:
                        geoms.append(g)
            kind = f"roofer LoD{chosen}"
        else:
            top = float(row["roof_elev_max_m"])
            polys = (
                list(row.geometry.geoms)
                if row.geometry.geom_type == "MultiPolygon"
                else [row.geometry]
            )
            for p in polys:
                geoms.append(_extrusion(p, base, max(top, base + 0.5), vx))
            kind = "LoD1 extrusion"
        stats[kind] = stats.get(kind, 0) + 1
        objs[fid] = {"type": "Building", "attributes": _attributes(row), "geometry": geoms}
    return {"buildings": len(comp), "by_kind": stats}


# ----------------------------------------------------------------------------- water
def water(product: Path, work: Path, vx: Vertices, objs: dict[str, Any]) -> dict[str, Any]:
    stage = _stage_dir(work, product, "water")
    comp = gpd.read_parquet(stage / "_companion.parquet")
    n = 0
    for _, row in comp.sort_values("feature_id").iterrows():
        offset = json.loads(row["reconstruction_params"] or "{}").get("surface_offset_m", 0.0)
        level = row.get("water_level_m")
        if level is None or (isinstance(level, float) and math.isnan(level)):
            continue
        z = float(level) + float(offset)
        polys = (
            list(row.geometry.geoms) if row.geometry.geom_type == "MultiPolygon" else [row.geometry]
        )
        surfaces = []
        for p in polys:
            p = orient(p, 1.0)
            rings = [np.asarray(p.exterior.coords)[:-1]] + [
                np.asarray(r.coords)[:-1] for r in p.interiors
            ]
            surfaces.append([vx.ring([(x, y, z) for x, y in r]) for r in rings])
        attrs = _attributes(row)
        attrs.update({k: _clean(row[k]) for k in ("class", "name", "level_source") if row.get(k)})
        objs[row["feature_id"]] = {
            "type": "WaterBody",
            "attributes": attrs,
            "geometry": [{
                "type": "MultiSurface", "lod": "1", "boundaries": surfaces,
                "semantics": {"surfaces": [{"type": "WaterSurface"}],
                              "values": [0] * len(surfaces)},
            }],
        }  # fmt: skip
        n += 1
    return {"water_bodies": n}


# --------------------------------------------------------------------------- terrain
def terrain(product: Path, work: Path, vx: Vertices, objs: dict[str, Any]) -> dict[str, Any]:
    """One TINRelief, or with ``TERRAIN_PER_TILE`` one per level-3 tile (``terrain:<tile id>``,
    the tiles' terrain feature IDs): neighbouring tiles are meshed on their own and their
    seam vertices do not match."""
    stage = _stage_dir(work, product, "terrain")
    grid_id = json.loads((product / "manifest.json").read_text())["grid"]["id"]
    level = max(int(p.name) for p in (stage / "_mesh").iterdir() if p.name.isdigit())
    tris: list[list[list[int]]] = []
    n = 0
    for f in sorted((stage / "_mesh" / str(level)).glob("*.npz")):
        d = np.load(f)
        x0, y1, step = (float(v) for v in d["origin"])
        cr = d["cr"].astype(np.float64)
        xyz = np.column_stack([x0 + cr[:, 0] * step, y1 - cr[:, 1] * step, d["z"]])
        ids = [vx.add(*p) for p in xyz]
        cell_tris = []
        for a, b, c in d["tris"]:
            t = [ids[a], ids[b], ids[c]]
            if len(set(t)) == 3:
                cell_tris.append([t])
        n += len(cell_tris)
        if TERRAIN_PER_TILE:
            ix, iy = f.stem.split("_")
            fid = f"terrain:{grid_id}/{level}/{ix}/{iy}"
            objs[fid] = _tin(fid, level, cell_tris)
        else:
            tris.extend(cell_tris)
    if not TERRAIN_PER_TILE:
        objs["terrain:tin"] = _tin("terrain:tin", level, tris)
    return {"terrain_triangles": n, "terrain_level": level}


def _tin(fid: str, level: int, tris: list[list[list[int]]]) -> dict[str, Any]:
    return {
        "type": "TINRelief",
        "attributes": {"feature_id": fid, "tile_level": level},
        "geometry": [{"type": "CompositeSurface", "lod": "1", "boundaries": tris}],
    }


def _compact(objs: dict[str, Any], items: list[list[int]]) -> list[list[int]]:
    """Keep only the vertices a boundary uses (rings dropped as degenerate leave some)."""
    used: dict[int, int] = {}

    def remap(b: Any) -> Any:
        if isinstance(b, int):
            return used.setdefault(b, len(used))
        return [remap(x) for x in b]

    for obj in objs.values():
        for g in obj["geometry"]:
            g["boundaries"] = remap(g["boundaries"])
    out = [[0, 0, 0]] * len(used)
    for old, new in used.items():
        out[new] = items[old]
    return out


def ncname(feature_id: str) -> str:
    """Reversible NCName for ``gml:id``: every character but ASCII letters, digits, ``.``
    and ``-`` (and ``_`` itself) becomes ``_xHHHH_`` (the XML name-escaping convention).
    ``bldg:overture:<uuid>`` -> ``bldg_x003A_overture_x003A_<uuid>``."""
    out = "".join(
        c if (c.isascii() and c.isalnum()) or c in ".-" else f"_x{ord(c):04X}_" for c in feature_id
    )
    if not out[0].isalpha():  # every feature ID starts with its type (bldg:, water:, ...)
        raise ValueError(f"feature ID does not start with a letter: {feature_id}")
    return out


def _crs_code(hcrs: str, vcrs: str) -> str:
    """The EPSG compound CRS of ``hcrs`` + ``vcrs`` if EPSG has one, else ``hcrs``.

    Luxembourg has one (9897, LUREF + NG95); NZTM + NZVD2016 and LV95 + LN02 do not, so
    their files name the horizontal CRS and carry ``+verticalReferenceSystem``.
    """
    from pyproj import CRS
    from pyproj.database import query_crs_info
    from pyproj.enums import PJType

    for info in query_crs_info(auth_name="EPSG", pj_types=PJType.COMPOUND_CRS):
        parts = CRS.from_epsg(int(info.code)).sub_crs_list
        if [p.to_epsg() for p in parts] == [int(hcrs), int(vcrs)]:
            return info.code
    return hcrs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("product", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--layers", default="buildings,water,terrain")
    ap.add_argument("--no-snap", action="store_true", help="keep roofer's floor height")
    ap.add_argument(
        "--terrain-single-tin", action="store_true", help="one TINRelief, not one per tile"
    )
    ap.add_argument("--xml-ids", action="store_true", help="NCName-safe object keys (gml:id)")
    args = ap.parse_args()
    global SNAP_FLOOR, TERRAIN_PER_TILE
    SNAP_FLOOR = not args.no_snap
    TERRAIN_PER_TILE = not args.terrain_single_tin
    manifest = json.loads((args.product / "manifest.json").read_text())
    aoi = manifest["aoi_id"]
    work = data_dir() / "work" / aoi
    x, y = manifest["anchor"]["projected"]
    vx = Vertices((math.floor(x) - 5000.0, math.floor(y) - 5000.0, -100.0))
    objs: dict[str, Any] = {}
    summary: dict[str, Any] = {"product": args.product.name, "aoi_id": aoi, "seconds": {}}
    for layer in args.layers.split(","):
        t0 = time.monotonic()
        summary[layer] = {"buildings": buildings, "water": water, "terrain": terrain}[layer](
            args.product, work, vx, objs
        )
        summary["seconds"][layer] = round(time.monotonic() - t0, 1)
        log.info("exported", layer=layer, **summary[layer])
    hcrs = manifest["anchor"]["projected_crs"].split(":")[1]
    vcrs = manifest["anchor"]["vertical_crs"].split(":")[1]
    attribution = json.loads((args.product / "attribution.json").read_text())
    doc = {
        "type": "CityJSON",
        "version": "2.0",
        "transform": {"scale": [SCALE] * 3, "translate": list(vx.translate)},
        "metadata": {
            "identifier": f"{aoi}.{args.product.name}",  # CityGML: an NCName after "ID_"
            # The CityJSON 2.0 schema takes one CRS URL; the OGC crs-compound form fails it.
            "referenceSystem": f"https://www.opengis.net/def/crs/EPSG/0/{_crs_code(hcrs, vcrs)}",
            "title": f"3DGeo-Tiles {aoi}, product {args.product.name} (spike export)",
        },
        "extensions": {"3DGeoTiles": {"url": EXTENSION["url"], "version": EXTENSION["version"]}},
        "+verticalReferenceSystem": f"https://www.opengis.net/def/crs/EPSG/0/{vcrs}",
        "+sources": attribution["sources"],
        "CityObjects": dict(sorted((ncname(k) if args.xml_ids else k, v) for k, v in objs.items())),
        "vertices": _compact(objs, vx.items),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{aoi}.city.json"
    path.write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8")
    summary["file"] = path.name
    summary["bytes"] = path.stat().st_size
    summary["vertices"] = len(doc["vertices"])
    summary["city_objects"] = len(objs)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    log.info("written", path=str(path), bytes=summary["bytes"], objects=len(objs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
