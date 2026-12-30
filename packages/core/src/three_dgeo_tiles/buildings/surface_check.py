# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cranes and stray points on a roof (ADR 0016, amendment of 30 December 2026).

LiDAR points on a crane above a building carry the building class, and roofer turns
them into a tower up to 50 m tall. The surface model (DSM) is the check: a model that
stands more than ``over_m`` above the highest DSM cell of its footprint is looked at
again.

- A small part of its points is that high (a crane): those points are left out and
  roofer runs again on the rest, so the roof still comes from the LiDAR alone.
- Many of its points are that high (built after the DSM): the model is kept.
- None is, or the second model is still that high: the model is rejected.

A DSM made from the same points can hold the crane too; then nothing is found.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import pdal
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs
from three_dgeo_tiles.buildings.cityjson import Feature
from three_dgeo_tiles.buildings.lod1 import raster_cells
from three_dgeo_tiles.buildings.roofer import LAZ_MARGIN_M

FloatArray = npt.NDArray[np.float64]

#: DSM cells this far outside the outline count too: a cell is 1 m.
CELL_MARGIN_M = 1.0
#: The building class reaches this far outside the outline (prepare's overlay).
CLASS_MARGIN_M = 0.5


def surface_tops(dsm: Any, polys: Mapping[str, BaseGeometry]) -> dict[str, float]:
    """The highest DSM cell in and just around each footprint; none where it has no cell."""
    out = {}
    for fid, g in polys.items():
        cells = raster_cells(dsm, g.buffer(CELL_MARGIN_M))
        if len(cells):
            out[fid] = float(cells[:, 2].max())
    return out


def too_high(
    features: Mapping[str, Feature], tops: Mapping[str, float], over_m: float
) -> list[str]:
    """The features whose highest vertex is more than ``over_m`` above their DSM top."""
    return sorted(
        fid
        for fid, f in features.items()
        if fid in tops and len(f.vertices) and float(f.vertices[:, 2].max()) > tops[fid] + over_m
    )


def high_points(points: FloatArray, top: float, margin_m: float) -> npt.NDArray[np.bool_]:
    """Which of the building ``points`` (x, y, z) stand above the surface at ``top``."""
    out: npt.NDArray[np.bool_] = points[:, 2] > top + margin_m
    return out


def without_high_points(
    arrays: Sequence[Any], polys: Mapping[str, BaseGeometry], limits: Mapping[str, float]
) -> list[Any]:
    """``arrays`` (LAS points) without the building points of each footprint above its
    limit. A point between two footprints is held to the higher limit."""
    ids = sorted(polys)
    lim = np.array([limits[i] for i in ids])
    tree = shapely.STRtree([polys[i].buffer(CLASS_MARGIN_M) for i in ids])
    out = []
    for a in arrays:
        pi, fi = tree.query(shapely.points(a["X"], a["Y"]), predicate="within")
        most = np.full(len(a), -np.inf)
        np.maximum.at(most, pi, lim[fi])
        drop = (a["Classification"] == 6) & np.isfinite(most) & (a["Z"] > most)
        out.append(a[~drop])
    return out


def write_clean_laz(
    laz: Sequence[str], polys: Mapping[str, BaseGeometry], limits: Mapping[str, float], path: Path
) -> None:
    """Ground and building points around ``polys``, without the points above ``limits``."""
    near = shapely.union_all([shapely.box(*g.buffer(LAZ_MARGIN_M).bounds) for g in polys.values()])
    arrays = []
    for f in laz:
        pipe = pdal.Pipeline(
            json.dumps(
                [
                    {"type": "readers.las", "filename": f},
                    {
                        "type": "filters.expression",
                        "expression": "Classification == 2 || Classification == 6",
                    },
                    {"type": "filters.crop", "polygon": near.wkt},
                ]
            )
        )
        if pipe.execute():
            arrays.append(pipe.arrays[0])
    keep = ("X", "Y", "Z", "Classification")
    clean = without_high_points(arrays, polys, limits)
    n = sum(len(a) for a in clean)
    merged = np.empty(n, dtype=[("X", "<f8"), ("Y", "<f8"), ("Z", "<f8"), ("Classification", "u1")])
    for k in keep:
        merged[k] = np.concatenate([a[k] for a in clean]) if clean else []
    path.parent.mkdir(parents=True, exist_ok=True)
    writer: dict[str, Any] = {
        "type": "writers.las",
        "filename": str(path),
        "a_srs": crs.horizontal_crs(),
    }
    for axis in "xyz":
        writer[f"scale_{axis}"], writer[f"offset_{axis}"] = 0.001, "auto"
    pdal.Pipeline(json.dumps([writer]), arrays=[merged]).execute()
