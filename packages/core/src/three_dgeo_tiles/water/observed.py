# SPDX-License-Identifier: AGPL-3.0-or-later
"""The colour of a water body in the build's imagery (style ``water.observed_colour``).

A mapped outline is not all water in a photo. Trees hang over the banks, and the tide or
a drought leaves mud. So the colour is read well inside the outline, and only where
nothing stands over the water:

1. Parts of one river that touch and have the same name are read together, so that the
   river has one colour across the lines where the map divides it.
2. Pixels under trees, boats and bridges are left out: where the measured surface is more
   than ``HIDDEN_HEIGHT_M`` above the ground, or, without a measured surface model, where
   the vegetation index (NDVI) of the imagery is above ``HIDDEN_NDVI``. Green water stays:
   its colour alone is no reason to leave it out.
3. The pixels at least ``inset_m`` inside the outline are used. If they are less than
   ``min_share`` of the body (a narrow river), a third of that distance is tried, then a
   tenth, then the whole outline. A few hundred pixels at one wide spot don't speak for a
   river 2 km long.
4. With too little even then, the body keeps the style's colours, and QA lists it.

``banks`` gives the lines that the shore colour follows.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import rasterio
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry.base import BaseGeometry

BoolArray = npt.NDArray[np.bool_]

#: A surface this far above the ground hides the water (trees, boats, bridges).
HIDDEN_HEIGHT_M = 2.0
#: Without a measured surface model: a vegetation index above this is a plant.
HIDDEN_NDVI = 0.3
#: The distances tried inside the outline, as shares of ``inset_m``.
INSET_STEPS = (1.0, 1 / 3, 0.1, 0.0)
#: ``min_share`` where the style gives none.
MIN_SHARE = 0.1
#: Parts of a river this close together touch.
TOUCH_M = 0.5


@dataclass(frozen=True)
class Observed:
    """What the imagery shows of one water body."""

    #: The median colour, or None with too little to see.
    rgb: tuple[int, int, int] | None
    pixels: int
    #: The distance inside the outline that was used, and the share of the body seen there.
    inset_m: float
    share: float


def hidden_pixels(
    shape: tuple[int, int], transform: Any, dem: Path, dsm: Path | None, ndvi: Path | None
) -> tuple[BoolArray | None, str]:
    """(where something stands over the ground or water, on the imagery's grid; how it was
    found: ``surface``, ``ndvi`` or ``none``)."""
    from rasterio.warp import Resampling, reproject

    def on_grid(path: Path) -> npt.NDArray[np.float32]:
        out = np.full(shape, np.nan, dtype=np.float32)
        with rasterio.open(path) as src:
            reproject(
                rasterio.band(src, 1), out, dst_transform=transform, dst_crs=src.crs,
                dst_nodata=np.nan, resampling=Resampling.average,
            )  # fmt: skip
        return out

    if dsm is not None:
        return on_grid(dsm) - on_grid(dem) > HIDDEN_HEIGHT_M, "surface"
    if ndvi is not None:
        return on_grid(ndvi) > HIDDEN_NDVI, "ndvi"
    return None, "none"


def observed_colour(
    geom: BaseGeometry,
    ortho: npt.NDArray[np.uint8] | None,
    transform: Any,
    cfg: Mapping[str, Any],
    hidden: BoolArray | None = None,
) -> Observed:
    """The median colour of ``geom`` in the imagery (module docstring), without pixels at
    0 (no data) or with any channel above ``max_value`` (cloud, glint)."""
    from rasterio.features import geometry_mask
    from rasterio.windows import Window

    none = Observed(None, 0, 0.0, 0.0)
    if ortho is None or transform is None or geom.is_empty:
        return none
    x0, y0, x1, y1 = geom.bounds
    c0, r0 = ~transform @ (x0, y1)
    c1, r1 = ~transform @ (x1, y0)
    rows = slice(max(0, int(np.floor(r0))), min(ortho.shape[1], int(np.ceil(r1))))
    cols = slice(max(0, int(np.floor(c0))), min(ortho.shape[2], int(np.ceil(c1))))
    if rows.start >= rows.stop or cols.start >= cols.stop:
        return none
    img = ortho[:3, rows, cols]
    win = Window(cols.start, rows.start, cols.stop - cols.start, rows.stop - rows.start)
    tf = rasterio.windows.transform(win, transform)
    usable = (img.max(axis=0) <= int(cfg.get("max_value", 200))) & (img.min(axis=0) > 0)
    if hidden is not None:
        usable &= ~hidden[rows, cols]
    cell = abs(transform.a * transform.e)
    least, share_min = int(cfg.get("min_pixels", 100)), float(cfg.get("min_share", MIN_SHARE))
    n, share, inset = 0, 0.0, 0.0
    for step in INSET_STEPS:
        inset = float(cfg.get("inset_m", 30.0)) * step
        inner = geom.buffer(-inset) if inset > 0 else geom
        if inner.is_empty:
            continue
        at = usable & geometry_mask([inner], out_shape=img.shape[1:], transform=tf, invert=True)
        n = int(at.sum())
        share = n * cell / geom.area
        if n >= least and share >= share_min:
            r, g, b = (round(float(v)) for v in np.median(img[:, at].astype(float), axis=1))
            return Observed((r, g, b), n, inset, share)
    return Observed(None, n, inset, share)


def _touching(geoms: Sequence[BaseGeometry]) -> tuple[Any, Any]:
    i, j = shapely.STRtree(geoms).query(geoms, predicate="dwithin", distance=TOUCH_M)
    return i, j


def banks(bodies: Sequence[tuple[str, BaseGeometry]], area: BaseGeometry) -> dict[str, Any]:
    """The lines where each water body meets land, by id: its outline and those of all the
    water connected to it. The lines where two bodies meet, and where the built ``area``
    ends, are not banks: a shore colour there drew a pale line across the harbour mouth
    at Basel."""
    geoms = [g for _, g in bodies]
    if not geoms:
        return {}
    edge = area.boundary.buffer(TOUCH_M)
    i, j = _touching(geoms)
    own = []
    for k, g in enumerate(geoms):
        others = [geoms[int(m)] for m in j[i == k] if m != k]
        away = shapely.union_all([o.buffer(TOUCH_M) for o in others] + [edge])
        own.append(shapely.difference(g.boundary, away))
    n = len(geoms)
    graph = coo_matrix((np.ones(len(i), dtype=np.int8), (i, j)), shape=(n, n))
    count, label = connected_components(graph, directed=False)
    whole = [
        shapely.union_all([own[int(k)] for k in np.flatnonzero(label == c)]) for c in range(count)
    ]
    return {fid: whole[int(label[k])] for k, (fid, _) in enumerate(bodies)}


def same_river(bodies: Sequence[tuple[str, BaseGeometry]], names: Mapping[str, Any]) -> list[Any]:
    """The ids of ``bodies`` in groups: parts that touch and have the same name."""
    if not bodies:
        return []
    i, j = _touching([g for _, g in bodies])
    name = [names.get(f) for f, _ in bodies]
    same = np.array(
        [
            a == b or (isinstance(name[a], str) and name[a] == name[b])
            for a, b in zip(i, j, strict=True)
        ],
        dtype=bool,
    )
    i, j = i[same], j[same]
    n = len(bodies)
    graph = coo_matrix((np.ones(len(i), dtype=np.int8), (i, j)), shape=(n, n))
    count, label = connected_components(graph, directed=False)
    return [[bodies[int(k)][0] for k in np.flatnonzero(label == c)] for c in range(count)]


def observed_colours(
    bodies: Sequence[tuple[str, BaseGeometry]],
    names: Mapping[str, Any],
    ortho: npt.NDArray[np.uint8] | None,
    transform: Any,
    cfg: Mapping[str, Any],
    hidden: BoolArray | None = None,
) -> dict[str, Observed]:
    """The colour of each water body, by id; parts of one river have the same."""
    geoms = dict(bodies)
    out: dict[str, Observed] = {}
    for ids in same_river(bodies, names):
        whole = shapely.union_all([geoms[f] for f in ids]) if len(ids) > 1 else geoms[ids[0]]
        found = observed_colour(whole, ortho, transform, cfg, hidden)
        out.update(dict.fromkeys(ids, found))
    return out
