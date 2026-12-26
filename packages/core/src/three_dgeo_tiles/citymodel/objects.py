# SPDX-License-Identifier: AGPL-3.0-or-later
"""City objects from the stage outputs (ADR 0053, ADR 0054).

Every function here reads what a mesh stage wrote (its companion, roofer's own
CityJSONSeq, the terrain meshes) and returns CityJSON objects keyed by feature ID, so
the city model shows what the tiles show:

- **Buildings:** roofer's solids (LoD1.2, and LoD2.2 where the stage kept it) with the
  floor moved to the stage's ``base_elev_m`` (``snap_ground``); our LoD1 extrusion as a
  closed solid for the others; official 3D buildings decoded again from the locked
  source as a ``MultiSurface`` LoD2.2 beside a cleaned LoD1.2 block.
- **Water:** one ``WaterBody`` per water feature, a flat ``WaterSurface`` at the stage's
  level plus its offset, repaired where a narrow channel's polygon is invalid.
- **Terrain:** one ``TINRelief`` per level-3 terrain mesh (before skirts), keyed by the
  tiles' terrain feature ID.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.polygon import orient

from three_dgeo_tiles.buildings import templates as tpl_mod
from three_dgeo_tiles.citymodel.cityjson import Vertices, hex_colour

#: roofer floor ring: vertices within 1 cm of the lowest are the floor (snap_ground).
SNAP_TOL_M = 0.01
#: An official triangle less than 2 mm high (over its longest edge) is a line.
SLIVER_M = 0.002
#: Companion attributes every object carries when set.
ATTRS = (
    "height_m", "height_source", "height_confidence", "lod", "reconstruction_method",
    "fallback_reason", "source_provider", "source_record_id", "source_release",
    "ground_elev_m", "base_elev_m", "roof_elev_max_m", "synthetic_appearance",
)  # fmt: skip
SURFACE_KINDS = ("GroundSurface", "RoofSurface", "WallSurface")


def clean_value(v: Any) -> Any:
    if isinstance(v, (np.floating, float)):
        return None if math.isnan(float(v)) else round(float(v), 3)
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.bool_):
        return bool(v)
    return v


def attributes(row: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {"feature_id": row["feature_id"]}
    for k in ATTRS:
        v = clean_value(row.get(k))
        if v not in (None, ""):
            out[k] = v
    refs = row.get("licence_refs")
    if refs:
        out["licence_refs"] = json.loads(refs) if isinstance(refs, str) else list(refs)
    out["procedural"] = row.get("height_source") == "procedural"
    return out


def polygons(geom: Any) -> list[shapely.Polygon]:
    if geom is None or geom.is_empty:
        return []
    if geom.geom_type == "Polygon":
        return [geom]
    return [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon" and not g.is_empty]


# ------------------------------------------------------------------------ buildings


class RooferIndex:
    """roofer's CityJSONSeq features in a buildings stage directory, by parent ID.

    Holds the text lines and parses one feature when asked, so a large AOI does not
    hold every parsed feature at once."""

    def __init__(self, stage_dir: Path) -> None:
        self.lines: dict[str, tuple[int, str]] = {}
        self.transforms: list[tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]] = []
        for f in sorted(stage_dir.glob("_batches/*/roofer/out/*.city.jsonl")):
            lines = f.read_text(encoding="utf-8").splitlines()
            if not lines:
                continue
            tr = json.loads(lines[0])["transform"]
            k = len(self.transforms)
            self.transforms.append((np.asarray(tr["scale"]), np.asarray(tr["translate"])))
            for line in lines[1:]:
                # the parent ID is the first "id" in the line ({"type":..,"id":..})
                fid = json.loads(line)["id"] if '"id"' in line else None
                if fid is not None:
                    self.lines[fid] = (k, line)

    def __contains__(self, fid: object) -> bool:
        return fid in self.lines

    def geometries(self, fid: str) -> dict[str, tuple[npt.NDArray[np.float64], dict[str, Any]]]:
        """LoD -> (vertices (n, 3) float, geometry) of the building's parts."""
        k, line = self.lines[fid]
        sc, tl = self.transforms[k]
        feat = json.loads(line)
        verts = np.asarray(feat["vertices"], dtype=np.float64) * sc + tl
        out: dict[str, tuple[npt.NDArray[np.float64], dict[str, Any]]] = {}
        for obj in feat["CityObjects"].values():
            if obj["type"] != "BuildingPart":
                continue
            for g in obj.get("geometry", []):
                out[str(g["lod"])] = (verts, g)
        return out


def roofer_solid(
    verts: npt.NDArray[np.float64], g: Mapping[str, Any], base: float, vx: Vertices
) -> dict[str, Any] | None:
    """roofer's Solid with its floor moved to ``base`` (``snap_ground``), re-indexed.

    A surface that collapses once the floor moves (a sliver wall between floor
    vertices less than 1 cm apart in height) is dropped, not the solid."""
    used = sorted({i for shell in g["boundaries"] for srf in shell for ring in srf for i in ring})
    if not used:
        return None
    v = verts.copy()
    zmin = v[used, 2].min()
    v[np.isclose(v[:, 2], zmin, atol=SNAP_TOL_M), 2] = base
    shells: list[list[Any]] = []
    kept: list[list[int]] = []
    for shell in g["boundaries"]:
        surfaces, keep = [], []
        for j, srf in enumerate(shell):
            rings = [vx.ring(v[ring]) for ring in srf]
            if len(rings[0]) < 3:
                continue
            surfaces.append([r for r in rings if len(r) >= 3])
            keep.append(j)
        shells.append(surfaces)
        kept.append(keep)
    if not any(shells):
        return None
    geom: dict[str, Any] = {"type": "Solid", "lod": str(g["lod"]), "boundaries": shells}
    sem = g.get("semantics")
    if sem:
        surfaces_doc = [
            {k: x for k, x in s.items() if not k.startswith("rf_")} for s in sem["surfaces"]
        ]
        values = [[vals[j] for j in keep] for vals, keep in zip(sem["values"], kept, strict=True)]
        geom["semantics"] = {"surfaces": surfaces_doc, "values": values}
    return geom


def extrusion(
    poly: shapely.Polygon, base: float, top: float, vx: Vertices, lod: str = "1"
) -> dict[str, Any]:
    """A prism as a closed Solid: ground (down), roof (up), one wall per edge."""
    poly = orient(poly, 1.0)  # exterior CCW, holes CW
    rings = [np.asarray(poly.exterior.coords)[:-1]] + [
        np.asarray(r.coords)[:-1] for r in poly.interiors
    ]
    ground = [vx.ring([(x, y, base) for x, y in r[::-1]]) for r in rings]
    roof = [vx.ring([(x, y, top) for x, y in r]) for r in rings]
    surfaces: list[Any] = [ground, roof]
    values = [0, 1]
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
        "lod": lod,
        "boundaries": [surfaces],
        "semantics": {"surfaces": [{"type": k} for k in SURFACE_KINDS], "values": [values]},
    }


def template_solid(row: Mapping[str, Any], vx: Vertices) -> dict[str, Any] | None:
    """The buildings stage's template building (ADR 0115 step 3) as a closed LoD2 Solid,
    rebuilt from the footprint and ``reconstruction_params.template`` exactly as the
    stage placed it: the floor (down), then one surface per wall and roof triangle.
    None when the record carries no template."""
    raw = row.get("reconstruction_params")
    params = json.loads(raw) if isinstance(raw, str) and raw else {}
    t = params.get("template") if isinstance(params, dict) else None
    fit = tpl_mod.fit_rectangle(row["geometry"]) if t else None
    if t is None or fit is None:
        return None
    fit = fit.scaled_to(float(row["geometry"].area))
    base = float(row["base_elev_m"])
    solid = tpl_mod.placed_solid(
        fit, base, float(t["eaves_m"]), str(t["form"]), float(t["pitch_deg"])
    )
    corners = fit.corners()[::-1]  # clockwise from above: the floor faces down
    surfaces: list[Any] = [[vx.ring([(float(x), float(y), base) for x, y in corners])]]
    values = [0]
    for kind, tris in ((2, solid.walls), (1, solid.roof)):
        for tri in tris:
            ring = vx.ring(tri.tolist())
            if len(ring) >= 3:
                surfaces.append([ring])
                values.append(kind)
    return {
        "type": "Solid",
        "lod": "2",
        "boundaries": [surfaces],
        "semantics": {"surfaces": [{"type": k} for k in SURFACE_KINDS], "values": [values]},
    }


def slivers(t: npt.NDArray[np.float64]) -> npt.NDArray[np.bool_]:
    """(k, 3, 3) triangles -> True where less than ``SLIVER_M`` high over the longest edge."""
    e = np.stack([t[:, 1] - t[:, 0], t[:, 2] - t[:, 1], t[:, 0] - t[:, 2]], axis=1)
    longest = np.linalg.norm(e, axis=2).max(axis=1)
    area2 = np.linalg.norm(np.cross(e[:, 0], -e[:, 2]), axis=1)
    out: npt.NDArray[np.bool_] = (longest == 0) | (area2 < SLIVER_M * longest)
    return out


def clean_footprint(fp: Any) -> list[shapely.Polygon]:
    """An official footprint (the union of the triangles seen from above) has vertices
    less than 1 mm apart and slivers: on a 1 cm grid, simplified by 2 cm, parts of at
    least 1 m², for the LoD1.2 block."""
    g = shapely.make_valid(shapely.set_precision(shapely.simplify(fp, 0.02), 0.01))
    return [x for x in polygons(g) if x.area >= 1.0]


def official_surfaces(b: Any, vx: Vertices) -> tuple[dict[str, Any], int]:
    """The publisher's triangles as a MultiSurface LoD2.2, one surface per triangle,
    typed by its normal as the tiles do (roof up, ground down, else wall). Returns the
    geometry and the number of triangles dropped (collapsed at 1 mm, or slivers)."""
    from three_dgeo_tiles.buildings.official import triangle_kinds

    surfaces: list[Any] = []
    values: list[int] = []
    dropped = 0
    for part in b.parts:
        if len(part.tris) == 0:
            continue
        ids = [vx.add(*p) for p in part.xyz]
        kind = triangle_kinds(part.xyz, part.tris)
        thin = slivers(vx.coords(ids)[part.tris])
        for (a, c, d), k, bad in zip(part.tris, kind, thin, strict=True):
            t = [ids[a], ids[c], ids[d]]
            if len(set(t)) < 3 or bad:
                dropped += 1
                continue
            surfaces.append([t])
            values.append(SURFACE_KINDS.index(str(k)))
    geom = {
        "type": "MultiSurface",
        "lod": "2.2",
        "boundaries": surfaces,
        "semantics": {"surfaces": [{"type": k} for k in SURFACE_KINDS], "values": values},
    }
    return geom, dropped


def colours(row: Mapping[str, Any]) -> tuple[str | None, str | None]:
    """(roof, facade) as the tiles chose them: the companion's roof colour and the
    style's facade colour (``style_choices``)."""
    raw = row.get("style_choices")
    choices = json.loads(raw) if isinstance(raw, str) and raw else {}
    roof = row.get("roof_colour")
    return (roof if isinstance(roof, str) and roof else None), choices.get("facade_colour")


@dataclass
class Official:
    """Official 3D buildings decoded again from the locked source (the buildings stage
    keeps their triangles only in its GLBs)."""

    buildings: dict[str, Any] = field(default_factory=dict)
    images: dict[str, Any] = field(default_factory=dict)


def official_building(
    row: Mapping[str, Any], b: Any, images: Mapping[str, Any], vx: Vertices
) -> tuple[list[dict[str, Any]], str | None, str | None, int]:
    """Geometries (LoD1.2 blocks, then the LoD2.2 surfaces), roof and facade colours,
    and the triangles dropped, of an official building."""
    from three_dgeo_tiles.buildings.official import texture_colour

    base = float(row["base_elev_m"])
    raw = row.get("source_properties")
    props = json.loads(raw) if isinstance(raw, str) and raw else {}
    med = props.get("ZMed")
    top = float(med) if med not in (None, "") else float(row["roof_elev_max_m"])
    geoms = [
        extrusion(p, base, max(top, base + 1.0), vx, "1.2")
        for p in clean_footprint(row["geometry"])
    ]
    surf, dropped = official_surfaces(b, vx)
    geoms.append(surf)
    roof_c, wall_c = colours(row)
    if not wall_c:  # textured: the stage's mean texture colours (not stored)
        wall_c = hex_colour(texture_colour(b, images, "WallSurface"))
        roof_c = hex_colour(texture_colour(b, images, "RoofSurface")) or roof_c
    return geoms, roof_c, wall_c, dropped


def building(
    row: Mapping[str, Any],
    vx: Vertices,
    roofer: RooferIndex,
    official: Official,
) -> tuple[dict[str, Any], str, str | None, str | None, int]:
    """One building: (object, kind, roof colour, facade colour, triangles dropped)."""
    fid = str(row["feature_id"])
    method = str(row.get("reconstruction_method") or "")
    base = float(row["base_elev_m"])
    roof_c, wall_c = colours(row)
    geoms: list[dict[str, Any]] = []
    dropped = 0
    rid = row.get("source_record_id")
    if row.get("height_source") == "official" and rid in official.buildings:
        geoms, roof_c, wall_c, dropped = official_building(
            row, official.buildings[rid], official.images, vx
        )
        kind = "official"
    elif method.startswith("roofer") and fid in roofer:
        lods = roofer.geometries(fid)
        keep = ("1.2", "2.2") if row.get("lod") == "LoD2.2" else ("1.2",)
        for lod in keep:  # the stage rejected roofer's LoD2.2 unless lod is LoD2.2
            if lod in lods:
                g = roofer_solid(*lods[lod], base, vx)
                if g is not None:
                    geoms.append(g)
        kind = "roofer_lod22" if row.get("lod") == "LoD2.2" else "roofer_lod12"
    elif row.get("lod") == "LoD2" and (solid := template_solid(row, vx)) is not None:
        geoms.append(solid)
        kind = "template"
    else:
        top = float(row["roof_elev_max_m"])
        for poly in polygons(row["geometry"]):
            geoms.append(extrusion(poly, base, max(top, base + 0.5), vx))
        kind = "extrusion"
    obj = {"type": "Building", "attributes": attributes(row), "geometry": geoms}
    return obj, kind, roof_c, wall_c, dropped


# ---------------------------------------------------------------------------- water


def water_body(row: Mapping[str, Any], vx: Vertices) -> dict[str, Any] | None:
    """A flat WaterSurface at the stage's level plus offset; ``None`` without a level.

    Narrow channels (water lines buffered, ADR 0023) can give invalid polygons: they
    are repaired with ``make_valid`` and made valid on the 1 mm vertex grid before
    writing."""
    level = clean_value(row.get("water_level_m"))
    if level is None:
        return None
    raw = row.get("reconstruction_params")
    params = json.loads(raw) if isinstance(raw, str) and raw else {}
    z = float(level) + float(params.get("surface_offset_m", 0.0))
    geom = row["geometry"]
    if geom is None or geom.is_empty:
        return None
    # Valid on the files' 1 mm vertex grid: make_valid alone can leave rings that touch
    # or cross once rounded (val3dity 104 in Luxembourg and Zurich).
    geom = shapely.set_precision(shapely.make_valid(geom), 0.001)
    surfaces = []
    for p in polygons(geom):
        p = orient(p, 1.0)
        rings = [np.asarray(p.exterior.coords)[:-1]] + [
            np.asarray(r.coords)[:-1] for r in p.interiors
        ]
        outer = vx.ring([(x, y, z) for x, y in rings[0]])
        if len(outer) < 3:
            continue
        holes = [vx.ring([(x, y, z) for x, y in r]) for r in rings[1:]]
        surfaces.append([outer, *[h for h in holes if len(h) >= 3]])
    if not surfaces:
        return None
    attrs = attributes(row)
    for k in ("class", "name", "level_source"):
        v = clean_value(row.get(k))
        if v not in (None, ""):
            attrs[k] = v
    return {
        "type": "WaterBody",
        "attributes": attrs,
        "geometry": [
            {
                "type": "MultiSurface",
                "lod": "1",
                "boundaries": surfaces,
                "semantics": {
                    "surfaces": [{"type": "WaterSurface"}],
                    "values": [0] * len(surfaces),
                },
            }
        ],
    }


# -------------------------------------------------------------------------- terrain


def terrain_meshes(stage_dir: Path) -> tuple[int, list[Path]]:
    """The finest level of the terrain stage's meshes and its ``<ix>_<iy>.npz`` files."""
    mesh = stage_dir / "_mesh"
    levels = [int(p.name) for p in mesh.iterdir() if p.name.isdigit()] if mesh.is_dir() else []
    if not levels:
        return -1, []
    level = max(levels)
    return level, sorted((mesh / str(level)).glob("*.npz"))


def tin_relief(path: Path, fid: str, level: int, vx: Vertices) -> tuple[dict[str, Any], int]:
    """One TINRelief from a terrain mesh file: (object, triangles)."""
    d = np.load(path)
    x0, y1, step = (float(v) for v in d["origin"])
    cr = d["cr"].astype(np.float64)
    xyz = np.column_stack([x0 + cr[:, 0] * step, y1 - cr[:, 1] * step, d["z"]])
    ids = [vx.add(*p) for p in xyz]
    tris = []
    for a, b, c in d["tris"]:
        t = [ids[a], ids[b], ids[c]]
        if len(set(t)) == 3:
            tris.append([t])
    obj = {
        "type": "TINRelief",
        "attributes": {"feature_id": fid, "tile_level": level},
        "geometry": [{"type": "CompositeSurface", "lod": "1", "boundaries": tris}],
    }
    return obj, len(tris)


def mesh_cell(path: Path) -> tuple[int, int]:
    ix, iy = path.stem.split("_")
    return int(ix), int(iy)


def iter_rows(gdf: Any) -> Iterator[dict[str, Any]]:
    """Rows of a GeoDataFrame as plain dicts, sorted by feature ID."""
    cols = list(gdf.columns)
    for values in gdf.sort_values("feature_id").itertuples(index=False, name=None):
        yield dict(zip(cols, values, strict=True))


def representative_xy(geom: Any) -> tuple[float, float]:
    p = geom.representative_point()
    return float(p.x), float(p.y)


def materials_for(geoms: Iterable[dict[str, Any]], roof: int | None, wall: int | None) -> None:
    from three_dgeo_tiles.citymodel.cityjson import paint

    for g in geoms:
        paint(g, roof, wall)
