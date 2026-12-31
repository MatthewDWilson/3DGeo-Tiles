# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tops of tall buildings that a survey marks as noise (register row 68).

Some surveys put everything above a fixed height into the noise classes. In the USGS
survey of Tucson nearly all points above about 75 m are class 18 (high noise), and the
roofs of the three tallest towers with them. Real noise is there too, and at other sites
the noise classes hold crane jibs, overhead lines and reflections from glass roofs.

A building's noise points become building points when they are its top:

- they are joined to its ordinary points: the points inside the outline are put into
  cubes of ``cell_m``, and cubes that touch (also by a corner) are joined;
- those more than ``over_m`` above the ordinary points (their 99th percentile) number at
  least ``min_points`` and ``min_share`` of the ordinary points;
- and they lie over at least ``min_cover`` of the outline (1 m cells). A wall that the
  building shares with a tower does not.

The outlines are a little wider than the buildings. A point in that margin that is over
another building's own footprint stays noise: it would be a fin on that building's roof.

The tiles are searched while they are prepared (:class:`TopFinder`), and the decision is
made once per building over all its tiles (:func:`restore_tops`).
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pdal
import shapely
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HAG = "HeightAboveGround"
#: What :func:`restore_tops` found and which tiles it is replacing, beside the tiles.
SWAP = "noise_tops_swap.json"


def _unique_cells(x: NDArray[Any], y: NDArray[Any]) -> int:
    if not len(x):
        return 0
    return len(np.unique(np.floor(np.column_stack([x, y])).astype(np.int64), axis=0))


class TopFinder:
    """Outlines of a tile that may have their top in the noise classes, chunk by chunk.

    Counts, per outline, the noise points more than ``over_m`` above the highest ordinary
    point of their own 1 m cell, and the cells they are in."""

    def __init__(self, ids: Sequence[int], outlines: Sequence[Any], rc: Mapping[str, Any]) -> None:
        self.ids, self.outlines, self.rc = list(ids), list(outlines), rc
        self.rule = rc["noise_tops"]
        x0, y0, x1, y1 = shapely.total_bounds(self.outlines)
        self.x0, self.y0 = float(np.floor(x0)), float(np.floor(y0))
        shape = (int(np.ceil(y1 - self.y0)) + 1, int(np.ceil(x1 - self.x0)) + 1)
        self.top = np.full(shape, -np.inf, dtype=np.float32)
        self.noise: list[NDArray[np.float64]] = []

    def _cells(
        self, x: NDArray[Any], y: NDArray[Any]
    ) -> tuple[NDArray[np.int64], NDArray[np.int64], NDArray[np.bool_]]:
        col = np.floor(x - self.x0).astype(np.int64)
        row = np.floor(y - self.y0).astype(np.int64)
        ok = (row >= 0) & (row < self.top.shape[0]) & (col >= 0) & (col < self.top.shape[1])
        return row, col, ok

    def add(self, a: NDArray[Any]) -> None:
        a = a[a[HAG] > float(self.rc["hag_min_m"])]
        is_noise = np.isin(a["Classification"], self.rule["from_classes"])
        n = a[is_noise]
        n = n[self._cells(n["X"], n["Y"])[2]]  # low noise can be most of a survey's noise
        self.noise.append(np.column_stack([n[c].astype(np.float64) for c in ("X", "Y", "Z")]))
        o = a[np.isin(a["Classification"], [*self.rc["from_classes"], self.rc["to_class"]])]
        row, col, ok = self._cells(o["X"], o["Y"])
        np.maximum.at(self.top, (row[ok], col[ok]), o["Z"][ok].astype(np.float32))

    def found(self) -> dict[str, list[int]]:
        """``{outline id: [points, cells]}``, for outlines with ten such points or more."""
        xyz = np.vstack(self.noise) if self.noise else np.empty((0, 3))
        row, col, _ = self._cells(xyz[:, 0], xyz[:, 1])
        xyz = xyz[xyz[:, 2] > self.top[row, col] + float(self.rule["over_m"])]
        if not len(xyz):
            return {}
        at, which = shapely.STRtree(self.outlines).query(
            shapely.points(xyz[:, 0], xyz[:, 1]), predicate="intersects"
        )
        out = {}
        for k in np.unique(which):
            p = xyz[at[which == k]]
            if len(p) >= 10:
                out[str(self.ids[int(k)])] = [len(p), _unique_cells(p[:, 0], p[:, 1])]
        return out


def candidates(
    found: Sequence[Mapping[str, Sequence[int]]],
    areas: NDArray[np.float64],
    rule: Mapping[str, Any],
) -> list[int]:
    """The outlines worth a full look, from what :class:`TopFinder` found per tile."""
    points: Counter[int] = Counter()
    cells: Counter[int] = Counter()
    for f in found:
        for k, (p, c) in f.items():
            points[int(k)] += p
            cells[int(k)] += c
    return sorted(
        k
        for k, n in points.items()
        if n >= int(rule["min_points"]) and cells[k] >= float(rule["min_cover"]) * areas[k]
    )


def joined(xyz: NDArray[np.float64], noise: NDArray[np.bool_], cell_m: float) -> NDArray[np.bool_]:
    """The noise points in a group of touching cubes that also holds an ordinary point."""
    out = np.zeros(len(xyz), dtype=bool)
    if not noise.any() or noise.all():
        return out
    cells, cell = np.unique(
        np.floor((xyz - xyz.min(axis=0)) / cell_m).astype(np.int64), axis=0, return_inverse=True
    )
    cell = cell.reshape(-1)
    pairs = cKDTree(cells).query_pairs(1.0, p=np.inf, output_type="ndarray")
    n = len(cells)
    links = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n))
    group = connected_components(links, directed=False)[1][cell]
    good = np.zeros(int(group.max()) + 1, dtype=bool)
    good[group[~noise]] = True
    out[noise] = good[group[noise]]
    return out


def building_top(
    xyz: NDArray[np.float64], noise: NDArray[np.bool_], area: float, rule: Mapping[str, Any]
) -> NDArray[np.bool_]:
    """The noise points of one outline to take back as building points (all or none)."""
    got = joined(xyz, noise, float(rule["cell_m"]))
    if got.any():
        top = float(np.percentile(xyz[~noise, 2], 99.0)) + float(rule["over_m"])
        high = got & (xyz[:, 2] > top)
        n = int(high.sum())
        if (
            n >= int(rule["min_points"])
            and n >= float(rule["min_share"]) * int((~noise).sum())
            and _unique_cells(xyz[high, 0], xyz[high, 1]) >= float(rule["min_cover"]) * area
        ):
            return got
    return np.zeros(len(xyz), dtype=bool)


def _read(laz: Path) -> tuple[NDArray[Any], dict[str, Any]]:
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(laz)}]))
    p.execute()
    return p.arrays[0], p.metadata


def restore_tops(
    tiles: Sequence[Path],
    outlines: Sequence[Any],
    rc: Mapping[str, Any],
    aoi: Any,
    footprints: Sequence[Any],
) -> dict[str, Any]:
    """Give the tops of ``outlines`` the building class in the prepared ``tiles``.
    ``footprints``: every building's own outline, without the margin.

    Returns the outlines changed (by position) and the points changed by class, all and
    inside ``aoi``. Only a tile with a changed point is written again, and only the class
    of those points differs in it.

    The new tiles are all written before the first one replaces an old one, and ``SWAP``
    then names them with the result. A run that is killed in between is finished from that
    file, as a tile with its new class no longer shows what the decision was made on. The
    caller removes it (:func:`forget_swap`) once the result is recorded.
    """
    if not tiles:
        return _result([], {}, {}, [])
    swap = tiles[0].parent / SWAP
    if swap.exists():
        return _finish(swap)
    rule = rc["noise_tops"]
    parts: dict[int, list[tuple[Path, NDArray[np.int64], NDArray[np.float64], NDArray[Any]]]] = {}
    tree = shapely.STRtree(outlines)
    for laz in sorted(tiles):
        info = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(laz)}])).quickinfo
        b = info["readers.las"]["bounds"]
        near = np.sort(tree.query(shapely.box(b["minx"], b["miny"], b["maxx"], b["maxy"])))
        if not len(near):
            continue
        a, _ = _read(laz)
        use = np.isin(
            a["Classification"], [*rule["from_classes"], *rc["from_classes"], rc["to_class"]]
        ) & (a[HAG] > float(rc["hag_min_m"]))
        for k in near:
            x0, y0, x1, y1 = outlines[k].bounds
            at = np.flatnonzero(
                use & (a["X"] >= x0) & (a["X"] <= x1) & (a["Y"] >= y0) & (a["Y"] <= y1)
            )
            at = at[shapely.intersects_xy(outlines[k], a["X"][at], a["Y"][at])]
            xyz = np.column_stack([a[c][at].astype(np.float64) for c in ("X", "Y", "Z")])
            parts.setdefault(int(k), []).append((laz, at, xyz, a["Classification"][at].copy()))
    own = shapely.STRtree(footprints)
    inner = shapely.buffer(np.asarray(outlines, dtype=object), -float(rc["buffer_m"]))
    take: dict[Path, list[NDArray[np.int64]]] = {}
    changed = []
    for k, found in sorted(parts.items()):
        xyz = np.vstack([p[2] for p in found])
        noise = np.isin(np.concatenate([p[3] for p in found]), rule["from_classes"])
        got = building_top(xyz, noise, float(outlines[k].area), rule)
        if not got.any():
            continue
        out = np.flatnonzero(got & ~shapely.intersects_xy(inner[k], xyz[:, 0], xyz[:, 1]))
        hit, _ = own.query(shapely.points(xyz[out, :2]), predicate="intersects")
        got[out[np.unique(hit)]] = False
        changed.append(k)
        for (laz, at, _, _), part in zip(
            found, np.split(got, np.cumsum([len(p[1]) for p in found])[:-1]), strict=True
        ):
            if part.any():
                take.setdefault(laz, []).append(at[part])
    moved: Counter[str] = Counter()
    moved_aoi: Counter[str] = Counter()
    written = []
    try:
        for laz, picks in sorted(take.items()):
            a, meta = _read(laz)
            at = np.unique(np.concatenate(picks))
            was = a["Classification"][at].astype(str)
            moved.update(was.tolist())
            moved_aoi.update(was[shapely.contains_xy(aoi, a["X"][at], a["Y"][at])].tolist())
            a["Classification"][at] = rc["to_class"]
            tmp = laz.with_name(laz.name + ".tmp")
            written.append((tmp, laz))
            _write(tmp, a, meta)
    except BaseException:
        for tmp, _ in written:
            tmp.unlink(missing_ok=True)
        raise
    result = _result(changed, moved, moved_aoi, [laz.name for _, laz in written])
    if not written:
        return result
    draft = swap.with_name(SWAP + ".tmp")
    draft.write_text(json.dumps(result, sort_keys=True), encoding="utf-8")
    draft.replace(swap)
    return _finish(swap)


def _result(
    outlines: list[int], points: Mapping[str, int], in_aoi: Mapping[str, int], tiles: list[str]
) -> dict[str, Any]:
    return {
        "outlines": outlines,
        "points": dict(sorted(points.items())),
        "points_in_aoi": dict(sorted(in_aoi.items())),
        "tiles": tiles,
    }


def _finish(swap: Path) -> dict[str, Any]:
    """Put the new tiles that ``swap`` names in place, those that are not there yet."""
    got: dict[str, Any] = json.loads(swap.read_text(encoding="utf-8"))
    for name in got["tiles"]:
        tmp = swap.with_name(name + ".tmp")
        if tmp.exists():
            tmp.replace(swap.with_name(name))
    return got


def forget_swap(folder: Path) -> None:
    """Remove the file that :func:`restore_tops` leaves in the tiles' ``folder``."""
    (folder / SWAP).unlink(missing_ok=True)


def _write(dest: Path, pts: NDArray[Any], metadata: dict[str, Any]) -> None:
    """Write the points of a prepared tile with the header values it had."""
    head = metadata["metadata"]["readers.las"]
    writer: dict[str, Any] = {
        "type": "writers.las",
        "filename": str(dest),
        "compression": "laszip",
        "extra_dims": f"{HAG}=float32",
        **{k: head[k] for k in (
            "minor_version", "dataformat_id", "global_encoding", "creation_year", "creation_doy",
            "scale_x", "scale_y", "scale_z", "offset_x", "offset_y", "offset_z",
        )},
    }  # fmt: skip
    if head.get("comp_spatialreference"):
        writer["a_srs"] = head["comp_spatialreference"]
    pdal.Pipeline(json.dumps([writer]), arrays=[pts]).execute()
