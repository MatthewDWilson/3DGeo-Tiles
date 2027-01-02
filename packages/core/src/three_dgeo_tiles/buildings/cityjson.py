# SPDX-License-Identifier: AGPL-3.0-or-later
"""roofer CityJSONSeq -> triangles with semantics (plan §6.6 step 4).

roofer 1.0.0 output (verified in the M6 spike, ADR 0016):

- line 1 is a ``CityJSON`` header with ``transform`` (scale, translate); its
  ``metadata.referenceDate`` is the run date, so the header is never copied anywhere;
- each further line is a ``CityJSONFeature``: a ``Building`` (id = our ``feature_id``,
  roofer attributes prefixed ``rf_``, an LoD 0 footprint) with one child
  ``BuildingPart`` holding ``Solid`` geometries at LoD 1.2 / 1.3 / 2.2, each with
  semantic surfaces ``GroundSurface``, ``WallSurface`` and ``RoofSurface``.

Each surface (a planar polygon with holes) is triangulated in its own plane: Newell
normal, projection to 2D, earcut, back to 3D. Ground surfaces are dropped.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import mapbox_earcut
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

ROOF, WALL, GROUND = "RoofSurface", "WallSurface", "GroundSurface"


class CityJSONError(ValueError):
    """A feature or surface cannot be converted."""


class DegenerateSurfaceError(CityJSONError):
    """A surface with (near-)zero area: it adds nothing to the mesh and is skipped."""


@dataclass
class Transform:
    scale: FloatArray
    translate: FloatArray

    @classmethod
    def from_header(cls, header: dict[str, Any]) -> Transform:
        t = header.get("transform")
        if not t:
            return cls(np.ones(3), np.zeros(3))
        return cls(
            np.asarray(t["scale"], dtype=np.float64), np.asarray(t["translate"], dtype=np.float64)
        )

    def apply(self, ints: Any) -> FloatArray:
        v = np.asarray(ints, dtype=np.float64).reshape(-1, 3)
        out: FloatArray = v * self.scale + self.translate
        return out


@dataclass
class Feature:
    feature_id: str
    attributes: dict[str, Any]
    vertices: FloatArray  # (n, 3) real coordinates
    #: lod string ("1.2", "2.2", ...) -> list of (semantic type, rings) surfaces
    surfaces: dict[str, list[tuple[str, list[IndexArray]]]] = field(default_factory=dict)


@dataclass
class TriMesh:
    """Triangles of one building: ``xyz`` (n, 3), ``tris`` (k, 3), ``kind`` per triangle."""

    xyz: FloatArray
    tris: IndexArray
    kind: npt.NDArray[np.str_]

    @property
    def empty(self) -> bool:
        return len(self.tris) == 0


def read_cityjsonseq(path: Path) -> tuple[dict[str, Any], Iterator[Feature]]:
    """Header and an iterator of features of a ``.city.jsonl`` file."""
    fh = path.open(encoding="utf-8")
    first = fh.readline()
    if not first:
        fh.close()
        return {}, iter(())
    header = json.loads(first)
    if header.get("type") != "CityJSON":
        fh.close()
        raise CityJSONError(f"{path.name}: first line is not a CityJSON header")
    tf = Transform.from_header(header)

    def features() -> Iterator[Feature]:
        with fh:
            for line in fh:
                if line.strip():
                    yield parse_feature(json.loads(line), tf)

    return header, features()


def parse_feature(doc: dict[str, Any], tf: Transform) -> Feature:
    if doc.get("type") != "CityJSONFeature":
        raise CityJSONError("not a CityJSONFeature")
    fid = doc["id"]
    objs = doc["CityObjects"]
    building = objs.get(fid)
    if building is None:
        raise CityJSONError(f"{fid}: no CityObject with the feature id")
    feat = Feature(fid, dict(building.get("attributes", {})), tf.apply(doc.get("vertices", [])))
    for oid in [fid, *building.get("children", [])]:
        for geom in objs[oid].get("geometry", []):
            if geom["type"] not in ("Solid", "MultiSurface", "CompositeSurface"):
                continue
            lod = str(geom["lod"])
            surfs = _surfaces(geom)
            if surfs:
                feat.surfaces.setdefault(lod, []).extend(surfs)
    return feat


def _surfaces(geom: dict[str, Any]) -> list[tuple[str, list[IndexArray]]]:
    """(semantic type, rings) for every surface of a Solid / MultiSurface."""
    if geom["type"] == "Solid":
        shells = geom["boundaries"]
        sem_values = (geom.get("semantics") or {}).get("values") or [
            [None] * len(s) for s in shells
        ]
        flat = [
            (srf, v)
            for shell, vals in zip(shells, sem_values, strict=True)
            for srf, v in zip(shell, vals, strict=True)
        ]
    else:
        vals = (geom.get("semantics") or {}).get("values") or [None] * len(geom["boundaries"])
        flat = list(zip(geom["boundaries"], vals, strict=True))
    types = [s["type"] for s in (geom.get("semantics") or {}).get("surfaces", [])]
    out = []
    for rings, v in flat:
        kind = types[v] if v is not None and v < len(types) else WALL
        out.append((kind, [np.asarray(r, dtype=np.int64) for r in rings]))
    return out


def newell_normal(ring: FloatArray) -> FloatArray:
    """Unit normal of a (near-)planar ring by Newell's method; zero if degenerate."""
    nxt = np.roll(ring, -1, axis=0)
    n = np.array(
        [
            np.sum((ring[:, 1] - nxt[:, 1]) * (ring[:, 2] + nxt[:, 2])),
            np.sum((ring[:, 2] - nxt[:, 2]) * (ring[:, 0] + nxt[:, 0])),
            np.sum((ring[:, 0] - nxt[:, 0]) * (ring[:, 1] + nxt[:, 1])),
        ]
    )
    length = float(np.linalg.norm(n))
    out: FloatArray = n / length if length > 0 else n
    return out


def triangulate_surface(rings: list[FloatArray]) -> tuple[FloatArray, IndexArray]:
    """Triangulate one planar polygon with holes (3D rings, unclosed). Returns the
    vertices (exterior then holes) and triangles wound like the exterior ring."""
    ext = rings[0]
    if len(ext) < 3:
        raise CityJSONError("surface ring has fewer than 3 vertices")
    n = newell_normal(ext)
    if not np.any(n):
        raise DegenerateSurfaceError("degenerate surface (zero area)")
    # Orthonormal basis (u, v) of the plane with u x v = n.
    helper = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(helper, n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    verts = np.concatenate(rings)
    centre = ext.mean(axis=0)
    p2 = np.column_stack([(verts - centre) @ u, (verts - centre) @ v])
    ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    tris = mapbox_earcut.triangulate_float64(p2, ends).astype(np.int64).reshape(-1, 3)
    if not len(tris):
        raise CityJSONError("earcut produced no triangles")
    # Wind every triangle like the exterior (counter-clockwise about n).
    a, b, c = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    flip = np.einsum("ij,j->i", np.cross(b - a, c - a), n) < 0
    tris[flip] = tris[flip][:, [0, 2, 1]]
    return verts, tris


def surface_area(rings: list[FloatArray]) -> float:
    """Area of a planar polygon with holes (Newell vector length), taken about the
    ring's first vertex: at map coordinates (millions of metres) the cross products
    round to a few cm2, more than the whole of a small roof sliver."""

    def ring_area(r: FloatArray) -> float:
        r = r - r[0]
        nxt = np.roll(r, -1, axis=0)
        return float(np.linalg.norm(np.cross(r, nxt).sum(axis=0)) / 2)

    return ring_area(rings[0]) - sum(ring_area(h) for h in rings[1:])


def mesh_lod(feat: Feature, lod: str, *, area_tol: float = 0.01) -> TriMesh:
    """Triangles of one LoD, ground surfaces dropped and zero-area surfaces skipped.
    Raises :class:`CityJSONError` if the LoD is missing or a surface fails to
    triangulate to its own area."""
    surfaces = feat.surfaces.get(lod)
    if not surfaces:
        raise CityJSONError(f"no LoD {lod} geometry")
    xyz: list[FloatArray] = []
    tris: list[IndexArray] = []
    kinds: list[str] = []
    base = 0
    for kind, rings in surfaces:
        if kind == GROUND:
            continue
        real = [feat.vertices[r] for r in rings]
        try:
            v, t = triangulate_surface(real)
        except DegenerateSurfaceError:
            continue
        want = surface_area(real)
        p = v[t]
        got = float(
            np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum() / 2
        )
        if want > 1e-6 and abs(got - want) > area_tol * want:
            raise CityJSONError(f"surface area {got:.3f} != {want:.3f}")
        xyz.append(v)
        tris.append(t + base)
        kinds += [kind] * len(t)
        base += len(v)
    if not tris:
        raise CityJSONError(f"LoD {lod} has no roof or wall surfaces")
    return TriMesh(np.concatenate(xyz), np.concatenate(tris), np.asarray(kinds))
