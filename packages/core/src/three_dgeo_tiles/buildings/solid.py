# SPDX-License-Identifier: AGPL-3.0-or-later
"""Trees over a roof, in a LiDAR survey without tree classes (ADR 0016, amendment).

``prepare`` gives the building class to every unclassified point more than 2 m above the
ground inside an outline. Where a survey sorts its trees into their own classes, that is
right. Some surveys don't (USGS 3DEP in Vermont and Arizona): there a branch over a house
got the building class too, and houses 5 m high were drawn 20 m tall.

A roof is a large smooth surface; leaves are not. So at such a survey a building point is
kept only if it lies on, or just beside, a **solid surface**:

1. A point is *flat* if its pulse gave one echo and its nearest neighbours lie on one
   plane, within ``flat_m`` (RMS). Walls and steeper planes don't count.
2. Flat points that are neighbours, no more than ``link_m`` apart, form one surface.
   A surface smaller than ``min_area_m2`` is dropped: small flat patches occur in trees.
3. Every building point within ``reach_m`` of a surface is kept, so edges, ridges and
   small parts of the roof stay.
4. An outline left with fewer than ``MIN_ROOF_POINTS`` has no roof that can be seen, if at
   least ``min_multi_share`` of its points come from pulses with several echoes, as leaves
   give. With fewer, it is a small or rough roof, and keeps all its points. Where the
   ground is seen as well, only trees stand there, unless the outline is larger than
   ``only_trees_max_m2`` or mapped as something a laser passes through
   (``see_through``: a greenhouse). Those keep all their points: at Tucson, nine
   greenhouses and the open steel frame of a hall.
5. What would be left out must look like leaves (:func:`leaves`): at least
   ``min_leaf_share`` of the points that stand over the solid roof come from pulses with
   several echoes. A spire, a tower or a plant room on the roof has few, and then the
   building keeps all its points.

6. Roofer cuts an outline where it finds ground points and no building points. So where
   leaves were left out inside an outline, the ground seen between them goes too, and the
   nearest roof face is carried on to the outline. It can carry on the wrong
   face, a steep one. So if faces that reach more than ``max_beyond_m`` above or below the
   building's roof points cover more than ``max_beyond_share`` of the outline, the building
   is made again with its ground, and the model with less of such faces stays.

**In a survey with tree classes** some branches are left unclassified, and ``prepare``
gives them the building class as well. There, only a model that stands well above its
building's solid roof is looked at again (:func:`roofs_under_leaves`). What stands over
the roof must look like leaves (``min_over_leaf_share``) and be next to points the survey
does mark as a tree: a chimney or a plant room can have several echoes too, but no tree
beside it.

**Small buildings under trees** (:func:`under_trees`) are the other half, in a survey
*with* tree classes: a shed under a tree has no point of the building class, because its
roof was sorted as vegetation too, and the surface model shows the tree. The same solid
surfaces find its roof among the tree points.

The plane is fitted as z = ax + by + c, in closed form: no linear-algebra library is
involved, so the result doesn't depend on the processor.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import pdal
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs
from three_dgeo_tiles.buildings.cityjson import ROOF, Feature
from three_dgeo_tiles.buildings.lod1 import MIN_LIDAR_POINTS
from three_dgeo_tiles.buildings.roofer import LAZ_MARGIN_M
from three_dgeo_tiles.prepare.lidar import survey_has_classes

FloatArray = npt.NDArray[np.float64]
BoolArray = npt.NDArray[np.bool_]

#: Points handled at a time.
CHUNK = 50_000
#: Planes steeper than this are walls (rise over run; about 75 degrees).
MAX_SLOPE = 3.7
#: Fewer roof points than this don't give a height (``lod1.MIN_LIDAR_POINTS``).
MIN_ROOF_POINTS = MIN_LIDAR_POINTS
#: Side of the cells that a surface's area is counted in, and the ground's.
AREA_CELL_M = 0.5
GROUND_CELL_M = 1.0
#: Side of the cells in which the ground under points left out goes too, and its class
#: then (roofer reads only classes 2 and 6).
UNDER_LEAVES_M = 1.0
UNDER_LEAVES_CLASS = 1
#: Points this far above the solid roof stand over it (m).
OVER_ROOF_M = 1.0
#: Points this far around an outline are read with it, so that its roof is whole (m).
ROOF_REACH_M = 5.0
#: With a smaller share of its points on a solid surface, a roof may just be rough.
MIN_SOLID_SHARE = 0.5
#: Points of these classes are no surface to stand under: ground, noise, water.
NOT_ABOVE = (2, 7, 9, 18)
#: Lower than this above the ground is grass or a shrub, not a tree or a roof (m).
MIN_ABOVE_M = 1.5
#: How far around an outline the points are read, so that a small roof has neighbours (m).
ROOF_MARGIN_M = 1.0
#: The points this far above the lowest of a surface still belong to the roof: a higher
#: flat patch is in the tree (m).
ROOF_DEPTH_M = 2.5


def plane_fit(q: FloatArray) -> tuple[FloatArray, FloatArray]:
    """For groups of points ``q`` (groups, points, 3): the RMS distance from the group's
    best plane z = ax + by + c, and the plane's slope. Points on one line in plan have no
    plane: infinite."""
    d = q - q.mean(axis=1, keepdims=True)
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    xx, yy, xy = (x * x).sum(1), (y * y).sum(1), (x * y).sum(1)
    xz, yz, zz = (x * z).sum(1), (y * z).sum(1), (z * z).sum(1)
    det = xx * yy - xy * xy
    ok = det > 1e-4 * np.maximum(xx + yy, 1e-12) ** 2
    safe = np.where(ok, det, 1.0)
    a, b = (xz * yy - yz * xy) / safe, (yz * xx - xz * xy) / safe
    left = np.maximum(zz - a * xz - b * yz, 0.0) / q.shape[1]
    slope = np.hypot(a, b)
    rms = np.sqrt(left / (1.0 + slope * slope))
    return np.where(ok, rms, np.inf), np.where(ok, slope, np.inf)


def solid_points(xyz: FloatArray, one_echo: BoolArray, cfg: Mapping[str, Any]) -> BoolArray:
    """Which building points lie on a solid surface, or beside one (module docstring)."""
    n, k = len(xyz), int(cfg["neighbours"])
    keep = np.zeros(n, dtype=bool)
    if n < k:
        return keep
    xyz = xyz - np.floor(xyz.min(axis=0))
    tree = cKDTree(xyz)
    flat = np.zeros(n, dtype=bool)
    near = np.empty((n, k), dtype=np.int32)
    link = np.zeros((n, k), dtype=bool)
    for at in range(0, n, CHUNK):
        s = slice(at, at + CHUNK)
        dist, idx = tree.query(xyz[s], k=k)
        rms, slope = plane_fit(xyz[idx])
        flat[s] = one_echo[s] & (rms < float(cfg["flat_m"])) & (slope < MAX_SLOPE)
        near[s], link[s] = idx, dist <= float(cfg["link_m"])
    seeds = np.flatnonzero(flat)
    if not len(seeds):
        return keep
    link &= flat[:, None] & flat[near]
    i = np.repeat(np.arange(n, dtype=np.int32), link.sum(axis=1))
    graph = coo_matrix((np.ones(len(i), dtype=np.int8), (i, near[link])), shape=(n, n))
    del near, link, i
    _, label = connected_components(graph, directed=False)
    cells = np.floor(xyz[seeds, :2] / AREA_CELL_M).astype(np.int64)
    cells = np.unique(np.column_stack([label[seeds], cells]), axis=0)
    area = np.bincount(cells[:, 0], minlength=int(label.max()) + 1) * AREA_CELL_M**2
    surface = seeds[area[label[seeds]] >= float(cfg["min_area_m2"])]
    if not len(surface):
        return keep
    reach = float(cfg["reach_m"])
    dist, _ = cKDTree(xyz[surface]).query(xyz, distance_upper_bound=reach)
    out: BoolArray = np.isfinite(dist)
    return out


def leaves(z: FloatArray, one_echo: BoolArray, solid: BoolArray, cfg: Mapping[str, Any]) -> bool:
    """Whether the points of one building that are not ``solid`` are leaves (step 5 of the
    module docstring). With fewer than ``MIN_ROOF_POINTS`` over the roof, all of the points
    that are not solid are asked."""
    rest = ~solid
    if not rest.any():
        return True
    least = float(cfg["min_leaf_share"])
    several = float(np.mean(~one_echo[rest]))
    if several < least and np.mean(solid) < MIN_SOLID_SHARE:
        return False
    over = z > np.percentile(z[solid], 99.5) + OVER_ROOF_M
    if over.sum() >= MIN_ROOF_POINTS:
        several = float(np.mean(~one_echo[over]))
    return several >= least


@dataclass
class Cleaned:
    """What :func:`clean` did to one batch."""

    path: Path
    #: Building points inside the outlines.
    points: int = 0
    #: Those left out as trees, per building.
    left_out: dict[str, int] = field(default_factory=dict)
    #: Buildings with no roof that can be seen, and whether the LiDAR saw the ground
    #: there (then nothing stands there but trees).
    no_roof: dict[str, bool] = field(default_factory=dict)
    #: Buildings that keep all their points, because the rest is no leaves.
    structure: list[str] = field(default_factory=list)
    #: Buildings that lost ground points under the leaves, and of those the ones made
    #: again with them (:func:`stage.check_carried_on`).
    ground_out: list[str] = field(default_factory=list)
    ground_kept: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        """For the QA report."""
        return {
            "points": self.points,
            "points_left_out": sum(self.left_out.values()),
            "buildings": len(self.left_out),
            "no_roof": sorted(self.no_roof),
            "structure": sorted(self.structure),
            "ground_kept": sorted(self.ground_kept),
            "only_trees": sorted(f for f, ground in self.no_roof.items() if ground),
        }


def area_beyond(model: Feature, roof_z: FloatArray, margin: float) -> float:
    """The plan area of the roof faces (LoD2.2) that reach more than ``margin`` above the
    highest or below the lowest of a building's roof points (P1, for the stray ones)."""
    low, high = float(np.percentile(roof_z, 1)) - margin, float(roof_z.max()) + margin
    total = 0.0
    for kind, rings in model.surfaces.get("2.2", []):
        if kind != ROOF:
            continue
        p = model.vertices[np.asarray(rings[0])]
        if p[:, 2].min() < low or p[:, 2].max() > high:
            total += shapely.Polygon(
                p[:, :2], [model.vertices[np.asarray(r)][:, :2] for r in rings[1:]]
            ).area
    return total


def ground_back(laz: Path, path: Path) -> None:
    """A copy of what :func:`clean` wrote, with the ground under the leaves as ground."""
    stages: list[dict[str, Any]] = [
        {"type": "readers.las", "filename": str(laz)},
        {
            "type": "filters.assign",
            "value": f"Classification = 2 WHERE Classification == {UNDER_LEAVES_CLASS}",
        },
        {"type": "writers.las", "filename": str(path), "forward": "all"},
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    pdal.Pipeline(json.dumps(stages)).execute()


def ground_share(g: BaseGeometry, ground_xy: FloatArray) -> float:
    """The share of the outline's cells (1 m) that hold a ground point."""
    x0, y0, x1, y1 = np.floor(np.asarray(g.bounds) / GROUND_CELL_M)
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    centre = (np.column_stack([xs.ravel(), ys.ravel()]) + 0.5) * GROUND_CELL_M
    inside = centre[shapely.contains_xy(g, centre[:, 0], centre[:, 1])]
    if not len(inside):
        return 0.0
    want = {(int(a), int(b)) for a, b in np.floor(inside / GROUND_CELL_M)}
    seen = {(int(a), int(b)) for a, b in np.unique(np.floor(ground_xy / GROUND_CELL_M), axis=0)}
    return len(want & seen) / len(want)


def for_survey(cfg: Mapping[str, Any], histogram: Mapping[str, int]) -> Mapping[str, Any] | None:
    """``cfg`` where the survey tells no trees apart, else None: the rule is then off.
    ``histogram`` counts the survey's points by class before ``prepare`` adds any."""
    return None if survey_has_classes(histogram, cfg["tree_classes"]) else cfg


def clean(
    laz: Sequence[str],
    polys: Mapping[str, BaseGeometry],
    cfg: Mapping[str, Any],
    path: Path,
    kinds: Mapping[str, str | None] | None = None,
) -> Cleaned:
    """Write the ground points and the solid building points around ``polys`` to ``path``.
    Only classes 2 and 6 are written, and ``UNDER_LEAVES_CLASS`` for the ground under the
    leaves: nothing after this step in a batch reads another.
    ``kinds`` gives the mapped class of each building."""
    kinds = kinds or {}
    near = shapely.union_all([shapely.box(*g.buffer(LAZ_MARGIN_M).bounds) for g in polys.values()])
    parts = []
    for f in laz:
        stages: list[dict[str, Any]] = [
            {"type": "readers.las", "filename": f},
            {
                "type": "filters.expression",
                "expression": "Classification == 2 || Classification == 6",
            },
            {"type": "filters.crop", "polygon": near.wkt},
        ]
        pipe = pdal.Pipeline(json.dumps(stages))
        if pipe.execute():
            a = pipe.arrays[0]
            del pipe
            xyz = np.column_stack([a[c].astype(np.float64) for c in ("X", "Y", "Z")])
            parts.append((xyz, a["Classification"] == 6, a["NumberOfReturns"] <= 1))
            del a
    out = Cleaned(path)
    xyz = np.concatenate([p[0] for p in parts]) if parts else np.zeros((0, 3))
    roof = np.concatenate([p[1] for p in parts]) if parts else np.zeros(0, dtype=bool)
    one = np.concatenate([p[2] for p in parts]) if parts else np.zeros(0, dtype=bool)
    solid = np.zeros(len(xyz), dtype=bool)
    solid[roof] = solid_points(xyz[roof], one[roof], cfg)

    ids = sorted(polys)
    tree = shapely.STRtree([polys[i] for i in ids])
    pi, fi = tree.query(shapely.points(xyz[:, :2]), predicate="within")
    m = len(ids)
    # A point inside two outlines that overlap is in ``pi`` twice: where one of them keeps
    # all its points, the other gets the shared ones back too. Rare, and harmless.
    total = np.bincount(fi[roof[pi]], minlength=m)
    kept = np.bincount(fi[solid[pi]], minlength=m)
    several = np.bincount(fi[(roof & ~one)[pi]], minlength=m)
    for k in np.flatnonzero((total > 0) & (kept < MIN_ROOF_POINTS)):
        mine = pi[fi == k]
        if several[k] < float(cfg["min_multi_share"]) * total[k]:
            solid[mine[roof[mine]]] = True
            continue
        seen = ground_share(polys[ids[k]], xyz[mine[~roof[mine]], :2])
        gone = seen >= float(cfg["min_ground_share"])
        if gone and (
            polys[ids[k]].area > float(cfg["only_trees_max_m2"])
            or kinds.get(ids[k]) in cfg["see_through"]
        ):
            solid[mine[roof[mine]]] = True
            out.structure.append(ids[k])
            continue
        out.no_roof[ids[k]] = gone
    order = np.argsort(fi, kind="stable")
    starts = np.searchsorted(fi[order], np.arange(m + 1))
    for k in np.flatnonzero((kept >= MIN_ROOF_POINTS) & (kept < total)):
        mine = pi[order[starts[k] : starts[k + 1]]]
        mine = mine[roof[mine]]
        if not leaves(xyz[mine, 2], one[mine], solid[mine], cfg):
            solid[mine] = True
            out.structure.append(ids[k])
    dropped = np.bincount(fi[(roof & ~solid)[pi]], minlength=m)
    out.points = int(total.sum())
    out.left_out = {ids[k]: int(dropped[k]) for k in np.flatnonzero(dropped)}

    # Roofer cuts an outline where it finds ground points and no building points. Under the
    # leaves left out, that would cut a corner off the building: there the ground goes too.
    inside = np.zeros(len(xyz), dtype=bool)
    inside[pi] = True
    cell = np.floor(xyz[:, :2] / UNDER_LEAVES_M).astype(np.int64)
    cell = (cell[:, 0] << 32) + cell[:, 1]
    under = inside & ~roof & np.isin(cell, cell[inside & roof & ~solid])
    out.ground_out = [ids[k] for k in np.unique(fi[under[pi]])]
    keep = ~roof | solid
    merged = np.empty(
        int(keep.sum()),
        dtype=[("X", "<f8"), ("Y", "<f8"), ("Z", "<f8"), ("Classification", "u1")],
    )
    for c, axis in enumerate("XYZ"):
        merged[axis] = xyz[keep, c]
    merged["Classification"] = np.where(roof[keep], 6, np.where(under[keep], UNDER_LEAVES_CLASS, 2))
    path.parent.mkdir(parents=True, exist_ok=True)
    writer: dict[str, Any] = {
        "type": "writers.las",
        "filename": str(path),
        "a_srs": crs.horizontal_crs(),
    }
    for axis in "xyz":
        writer[f"scale_{axis}"], writer[f"offset_{axis}"] = 0.001, "auto"
    pdal.Pipeline(json.dumps([writer]), arrays=[merged]).execute()
    return out


def roofs_under_leaves(
    laz: Sequence[str],
    polys: Mapping[str, BaseGeometry],
    tops: Mapping[str, float],
    cfg: Mapping[str, Any],
) -> dict[str, float]:
    """Of the buildings whose model's highest point is ``tops``, those that stand more than
    ``over_m`` above their solid roof because of leaves: the height up to which their points
    are roof (``OVER_ROOF_M`` above the solid one). At least ``min_near_tree_share`` of the
    points over the roof must be within ``near_tree_m`` of a point of ``tree_classes`` that
    stands over it too."""
    fids = sorted(f for f in tops if f in polys)
    if not fids or not laz:
        return {}
    near = shapely.union_all([shapely.box(*polys[f].buffer(ROOF_REACH_M).bounds) for f in fids])
    wanted = ",".join(f"Classification[{c}:{c}]" for c in (6, *cfg["tree_classes"]))
    parts = []
    for f in laz:
        stages: list[dict[str, Any]] = [
            {"type": "readers.las", "filename": f},
            {"type": "filters.range", "limits": wanted},
            {"type": "filters.crop", "polygon": near.wkt},
        ]
        pipe = pdal.Pipeline(json.dumps(stages))
        if pipe.execute():
            a = pipe.arrays[0]
            pts = np.column_stack([a[c].astype(np.float64) for c in ("X", "Y", "Z")])
            parts.append((pts, a["NumberOfReturns"] <= 1, a["Classification"] == 6))
    if not parts:
        return {}
    every, ones, six = (np.concatenate([p[k] for p in parts]) for k in range(3))
    xyz, one, marked = every[six], ones[six], every[~six]
    if not len(xyz) or not len(marked):
        return {}
    solid = solid_points(xyz, one, cfg)
    pi, fi = shapely.STRtree([polys[f] for f in fids]).query(
        shapely.points(xyz[:, :2]), predicate="within"
    )
    out: dict[str, float] = {}
    for k, fid in enumerate(fids):
        mine = pi[fi == k]
        z, roof = xyz[mine, 2], solid[mine]
        if roof.sum() < MIN_ROOF_POINTS:
            continue
        top = float(np.percentile(z[roof], 99.5))
        if tops[fid] <= top + float(cfg["over_m"]):
            continue
        over = z > top + OVER_ROOF_M
        several = float(cfg["min_over_leaf_share"])
        if over.sum() < MIN_ROOF_POINTS or np.mean(~one[mine][over]) < several:
            continue
        tree = marked[marked[:, 2] > top]
        if not len(tree):
            continue
        dist, _ = cKDTree(tree).query(xyz[mine][over])
        if np.mean(dist < float(cfg["near_tree_m"])) >= float(cfg["min_near_tree_share"]):
            out[fid] = top + OVER_ROOF_M
    return out


@dataclass(frozen=True)
class UnderTrees:
    """What the LiDAR shows over an outline without building points."""

    #: The share of the outline's cells (1 m) with a tree point over them.
    tree_share: float
    #: The height of the roof found among the tree points (P70, absolute), or None.
    roof: float | None
    n_points: int


def _cells(xy: FloatArray) -> int:
    return len(np.unique(np.floor(xy / GROUND_CELL_M), axis=0))


def under_trees(
    laz: Sequence[str],
    polys: Mapping[str, BaseGeometry],
    ground: Mapping[str, float],
    cfg: Mapping[str, Any],
    solid_cfg: Mapping[str, Any],
) -> dict[str, UnderTrees]:
    """The outlines of ``polys`` that lie mostly under trees (``min_tree_share``), and the
    roof below the trees where one can be seen: the lowest solid surface, over at least
    ``min_roof_share`` of the outline. ``ground``: the ground height at each.

    Under leaves the roof gives a pulse's last echo, seldom its only one, so here the last
    echoes make a surface."""
    if not polys or not laz:
        return {}
    ids = sorted(polys)
    wide = [polys[i].buffer(ROOF_MARGIN_M) for i in ids]
    near = shapely.union_all([shapely.box(*g.bounds) for g in wide])
    parts = []
    for f in laz:
        stages: list[dict[str, Any]] = [
            {"type": "readers.las", "filename": f},
            {"type": "filters.crop", "polygon": near.wkt},
        ]
        pipe = pdal.Pipeline(json.dumps(stages))
        if pipe.execute():
            a = pipe.arrays[0]
            xyz = np.column_stack([a[c].astype(np.float64) for c in ("X", "Y", "Z")])
            parts.append(
                (xyz, np.asarray(a["Classification"]), a["ReturnNumber"] >= a["NumberOfReturns"])
            )
    if not parts:
        return {}
    xyz = np.concatenate([p[0] for p in parts])
    cls = np.concatenate([p[1] for p in parts])
    last = np.concatenate([p[2] for p in parts])
    order = np.lexsort((xyz[:, 2], xyz[:, 1], xyz[:, 0]))  # whatever the tiles' order
    xyz, cls, last = xyz[order], cls[order], last[order]
    pi, fi = shapely.STRtree(wide).query(shapely.points(xyz[:, :2]), predicate="within")
    own = {**solid_cfg, "min_area_m2": float(cfg["min_area_m2"])}
    out: dict[str, UnderTrees] = {}
    for k, fid in enumerate(ids):
        mine = np.sort(pi[fi == k])
        p, c = xyz[mine], cls[mine]
        inside = shapely.contains_xy(polys[fid], p[:, 0], p[:, 1])
        cells = _cells(p[inside, :2])
        if not cells:
            continue
        above = p[:, 2] - ground[fid] > MIN_ABOVE_M
        trees = above & np.isin(c, solid_cfg["tree_classes"])
        share = _cells(p[trees & inside, :2]) / cells
        if share < float(cfg["min_tree_share"]):
            continue
        up = above & ~np.isin(c, NOT_ABOVE)
        roof = p[up][solid_points(p[up], last[mine][up], own) & inside[up]]
        if len(roof):
            roof = roof[roof[:, 2] < np.percentile(roof[:, 2], 10) + ROOF_DEPTH_M]
        seen = (
            len(roof) >= MIN_ROOF_POINTS
            and _cells(roof[:, :2]) >= float(cfg["min_roof_share"]) * cells
        )
        out[fid] = UnderTrees(
            round(share, 3), float(np.percentile(roof[:, 2], 70)) if seen else None, len(roof)
        )
    return out
