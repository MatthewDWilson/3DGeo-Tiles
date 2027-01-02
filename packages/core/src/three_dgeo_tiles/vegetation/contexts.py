"""Vegetation contexts: where each tree stands (Phase 2 D1, ADR 0073).

Every LiDAR tree gets one context, by the first rule that matches, in this order:

1. ``mangrove``: inside the mapped mangrove area (ADR 0035).
2. ``wetland``: inside a mapped wetland, or in a 100 m cell that WorldCover maps mostly
   as herbaceous wetland.
3. ``riparian``: within ``riparian_m`` of a river, stream, canal, drain or ditch, or of a
   lake or pond (not pools or fountains).
4. ``park``: inside a park, sports ground, golf course, cemetery or similar land use.
5. ``woodland``: inside a mapped wood or forest, or where the context label is
   ``woodland``.
6. ``street_tree``: where the context label is built, within ``street_m`` of a
   carriageway (roads, not paths or service lanes), or in a straight row of trees (an
   avenue) within ``street_row_m`` of one.
7. ``shelterbelt``: in a long, narrow row of touching crowns where the context label is
   rural (agricultural, open green, scrub or sparse built).
8. ``garden``: elsewhere where the context label is built.
9. ``other``: anything else (paddock trees, trees in scrub, unlabelled ground).

The functions are pure: the stage reads the layers and passes plain geometry.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

CONTEXTS = (
    "mangrove",
    "wetland",
    "riparian",
    "park",
    "woodland",
    "street_tree",
    "shelterbelt",
    "garden",
    "other",
)

#: Context labels (ADR 0057) that count as built ground for street trees and gardens.
#: ``sparse_built`` (lifestyle blocks, farmsteads, low-density suburbs) is built and
#: rural: a row along its roads is an avenue, a row elsewhere a shelterbelt.
BUILT_LABELS = frozenset(
    {
        "compact_highrise",
        "compact_midrise",
        "compact_lowrise",
        "open_midrise",
        "open_lowrise",
        "large_lowrise",
        "paved_open",
        "sparse_built",
    }
)
#: Context labels that count as rural for shelterbelts.
RURAL_LABELS = frozenset({"agricultural", "green_open", "scrub_bare", "sparse_built"})

#: Overture land and land-use classes and subtypes for each mapped context.
PARK_CLASSES = frozenset(
    {
        "park",
        "pitch",
        "playground",
        "recreation_ground",
        "golf_course",
        "fairway",
        "green",
        "tee",
        "rough",
        "bunker",
        "cemetery",
        "grave_yard",
        "dog_park",
        "village_green",
        "common",
        "zoo",
        "botanical_garden",
    }
)
PARK_SUBTYPES = frozenset({"park", "golf", "cemetery"})
WOOD_CLASSES = frozenset({"wood", "forest"})
WOOD_SUBTYPES = frozenset({"forest"})
WETLAND_CLASSES = frozenset(
    {"wetland", "marsh", "swamp", "bog", "fen", "reedbed", "wet_meadow", "saltmarsh"}
)
WETLAND_SUBTYPES = frozenset({"wetland"})
#: Water classes that are not natural water: no riparian trees around a pool.
NOT_RIPARIAN = frozenset({"swimming_pool", "fountain", "reflecting_pool", "pool"})
#: Road classes whose edges hold street trees: carriageways, not paths or service lanes.
STREET_CLASSES = frozenset(
    {
        "motorway",
        "trunk",
        "primary",
        "secondary",
        "tertiary",
        "unclassified",
        "residential",
        "living_street",
        "motorway_link",
        "trunk_link",
        "primary_link",
        "secondary_link",
        "tertiary_link",
    }
)


def _union(geoms: Iterable[BaseGeometry | None]) -> BaseGeometry | None:
    gs = [g for g in geoms if g is not None and not g.is_empty]
    if not gs:
        return None
    u = shapely.union_all(shapely.make_valid(np.asarray(gs, dtype=object)))
    shapely.prepare(u)
    return u


def mapped_areas(land: Iterable[Mapping[str, Any]]) -> dict[str, BaseGeometry | None]:
    """The park, wood and wetland areas from land and land-use features
    (``class``, ``subtype``, ``geometry``); points and lines are ignored."""
    out: dict[str, list[BaseGeometry]] = {"park": [], "woodland": [], "wetland": []}
    for f in land:
        g = f["geometry"]
        if g is None or g.geom_type not in ("Polygon", "MultiPolygon"):
            continue
        c, s = f.get("class"), f.get("subtype")
        if c in PARK_CLASSES or s in PARK_SUBTYPES:
            out["park"].append(g)
        if c in WOOD_CLASSES or s in WOOD_SUBTYPES:
            out["woodland"].append(g)
        if c in WETLAND_CLASSES or s in WETLAND_SUBTYPES:
            out["wetland"].append(g)
    return {k: _union(v) for k, v in out.items()}


def water_reach(water: Iterable[Mapping[str, Any]], distance_m: float) -> BaseGeometry | None:
    """The ground within ``distance_m`` of natural water (lines and polygons)."""
    gs = [
        f["geometry"].buffer(distance_m)
        for f in water
        if f["geometry"] is not None and f.get("class") not in NOT_RIPARIAN
    ]
    return _union(gs)


def street_reach(roads: Iterable[Mapping[str, Any]], distance_m: float) -> BaseGeometry | None:
    """The ground within ``distance_m`` of a carriageway surface."""
    gs = [
        f["geometry"].buffer(distance_m)
        for f in roads
        if f["geometry"] is not None and f.get("class") in STREET_CLASSES
    ]
    return _union(gs)


def row_members(
    xy: npt.NDArray[np.float64],
    radius: npt.NDArray[np.float64],
    height: npt.NDArray[np.float64],
    *,
    gap_m: float,
    min_trees: int,
    min_length_m: float,
    max_width_m: float,
    window_m: float,
    max_spread: float,
    min_height_m: float,
) -> npt.NDArray[np.bool_]:
    """Trees in long, narrow rows of crowns: shelterbelts and hedgerows.

    Crowns closer than ``gap_m`` (edge to edge) are linked. For each linked group of at
    least ``min_trees``, the union of the crowns has area A and perimeter P; a strip of
    width w and length L has A = wL and P ~ 2L, so w ~ 2A/P and L ~ P/2. This holds
    for L-shaped belts and paddock networks too, where a bounding box would not. A
    group is a row when w <= ``max_width_m``, L >= ``min_length_m`` and the median tree
    height is at least ``min_height_m`` (windbreaks are tall; lower rows are hedges, and
    rows of 3-6 m desert trees along suburban driveways are not windbreaks).

    Chains of scrub and bush along gullies are long and narrow too, but not straight.
    So a tree of such a group is in a row only where the group is locally straight: its
    fellow members within ``window_m`` (at least three of them) have a principal-axis
    variance ratio (minor / major) of at most ``max_spread``.
    """
    from scipy.spatial import cKDTree

    n = len(xy)
    out = np.zeros(n, dtype=bool)
    if n < min_trees:
        return out
    pts = shapely.points(xy)
    discs = shapely.buffer(pts, radius + gap_m / 2.0, quad_segs=4)
    tree = shapely.STRtree(discs)
    a, b = tree.query(discs, predicate="intersects")
    # union-find over the linked pairs
    parent = np.arange(n)

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = int(parent[i])
        return i

    for i, j in zip(a.tolist(), b.tolist(), strict=True):
        if i < j:
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[max(ri, rj)] = min(ri, rj)
    roots = np.fromiter((find(i) for i in range(n)), dtype=np.int64, count=n)
    order = np.argsort(roots, kind="stable")
    bounds = np.flatnonzero(np.diff(roots[order])) + 1
    for members in np.split(order, bounds):
        if len(members) < min_trees or float(np.median(height[members])) < min_height_m:
            continue
        crowns = shapely.union_all(shapely.buffer(pts[members], radius[members], quad_segs=4))
        area, perim = float(crowns.area), float(crowns.length)
        if perim <= 0:
            continue
        if 2.0 * area / perim <= max_width_m and perim / 2.0 >= min_length_m:
            out[members] = _straight(xy[members], window_m, max_spread, cKDTree)
    return out


def _straight(
    xy: npt.NDArray[np.float64], window_m: float, max_spread: float, kdtree: Any
) -> npt.NDArray[np.bool_]:
    """For each point, whether its neighbours within ``window_m`` lie along a line."""
    kd = kdtree(xy)
    out = np.zeros(len(xy), dtype=bool)
    for i, nb in enumerate(kd.query_ball_point(xy, window_m)):
        if len(nb) < 4:  # itself and at least three others
            continue
        p = xy[nb] - xy[nb].mean(axis=0)
        ev = np.linalg.eigvalsh(p.T @ p)  # ascending
        out[i] = ev[1] > 0 and ev[0] <= max_spread * ev[1]
    return out


def _inside(area: BaseGeometry | None, xy: npt.NDArray[np.float64]) -> npt.NDArray[np.bool_]:
    if area is None or len(xy) == 0:
        return np.zeros(len(xy), dtype=bool)
    return np.asarray(shapely.contains_xy(area, xy[:, 0], xy[:, 1]), dtype=bool)


def classify(
    xy: npt.NDArray[np.float64],
    radius: npt.NDArray[np.float64],
    height: npt.NDArray[np.float64],
    labels: Sequence[str | None],
    *,
    mangrove: BaseGeometry | None,
    areas: Mapping[str, BaseGeometry | None],
    riparian: BaseGeometry | None,
    street: BaseGeometry | None,
    street_row: BaseGeometry | None,
    wet_cell: npt.NDArray[np.bool_] | None,
    cfg: Mapping[str, Any],
) -> list[str]:
    """One context per tree (see the module docstring for the rules and their order).

    ``labels`` are the context labels at the trees (None where no unit holds the tree),
    and ``wet_cell`` flags trees in cells WorldCover maps mostly as wetland.
    """
    n = len(xy)
    lab = np.asarray([x or "" for x in labels], dtype=object)
    built = np.isin(lab, list(BUILT_LABELS))
    rural = np.isin(lab, list(RURAL_LABELS))
    row = row_members(
        xy,
        radius,
        height,
        gap_m=float(cfg["row_gap_m"]),
        min_trees=int(cfg["row_min_trees"]),
        min_length_m=float(cfg["row_min_length_m"]),
        max_width_m=float(cfg["row_max_width_m"]),
        window_m=float(cfg["row_window_m"]),
        max_spread=float(cfg["row_max_spread"]),
        min_height_m=float(cfg["row_min_height_m"]),
    )
    wet = _inside(areas.get("wetland"), xy)
    if wet_cell is not None:
        wet |= wet_cell
    rules: list[tuple[str, npt.NDArray[np.bool_]]] = [
        ("mangrove", _inside(mangrove, xy)),
        ("wetland", wet),
        ("riparian", _inside(riparian, xy)),
        ("park", _inside(areas.get("park"), xy)),
        ("woodland", _inside(areas.get("woodland"), xy) | (lab == "woodland")),
        ("street_tree", (_inside(street, xy) | (row & _inside(street_row, xy))) & built),
        ("shelterbelt", row & rural),
        ("garden", built),
    ]
    out = np.full(n, "other", dtype=object)
    done = np.zeros(n, dtype=bool)
    for name, hit in rules:
        take = hit & ~done
        out[take] = name
        done |= take
    return [str(x) for x in out]
