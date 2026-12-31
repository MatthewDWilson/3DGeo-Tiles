# SPDX-License-Identifier: AGPL-3.0-or-later
"""The surface that marked bridge decks are measured on (register row 69).

A surface model holds the highest thing the survey saw. Over a bridge that can be a tree,
a wire or a sun sail: the footways of the Cushing Street bridge at Tucson were drawn on the
sails 6 m above them. Where the survey marks the points of a bridge, its deck is known. This
raster, on the ground model's grid, has two bands:

1. **marked:** the median height of the bridge points in the cell; the highest of them is
   often a railing. In the ASPRS list that is class 17, but not every survey follows it
   (Luxembourg's bridges are class 13), so the config gives it per source. Cells well below
   the deck around them hold its side or its arch and are left empty;
2. **surface:** the first band; nothing in the cells next to it (a railing, a sail or the
   ground below); elsewhere the highest point that is no vegetation, wire, pylon or noise,
   and never more than the surface model.

A deck uses the second band where the first covers at least half of it, and the plain
surface model otherwise (:func:`three_dgeo_tiles.transport.bridges.deck_source`). Without
marked points nothing tells a bare deck from a tree reliably: rules for that made one deck
in five worse.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pdal
import rasterio
from numpy.typing import NDArray
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from scipy.ndimage import maximum_filter

#: Noise (ASPRS), never a deck.
NOISE = (7, 18)
#: Vegetation, wires and pylons (ASPRS), which can stand over a deck.
OVER = (3, 4, 5, 13, 14, 15, 16)
#: A bridge cell this far below the median of those in the 5 x 5 cells around it is the
#: side of the bridge or what holds it up.
BELOW_M = 0.5
CHUNK = 2_000_000
NODATA = -9999.0


def deck_classes(cfg: dict[str, list[int]], source_id: str) -> list[int]:
    """The bridge classes of a LiDAR source: its own (``prepare.deck_classes``), or the
    default ones; none in a config from before the key, so that no deck is marked."""
    return [int(c) for c in cfg.get(source_id, cfg.get("default", []))]


def without_sides(deck: NDArray[np.float32]) -> NDArray[np.float32]:
    """The deck heights without the cells well below the deck around them (``BELOW_M``)."""
    rows, cols = np.nonzero(np.isfinite(deck))
    if not len(rows):
        return deck
    padded = np.pad(deck, 2, constant_values=np.nan)
    d = np.arange(-2, 3)
    around = padded[
        rows[:, None, None] + 2 + d[None, :, None], cols[:, None, None] + 2 + d[None, None, :]
    ]
    low = deck[rows, cols] < np.nanmedian(around, axis=(1, 2)) - BELOW_M
    out = deck.copy()
    out[rows[low], cols[low]] = np.nan
    return out


def tile_surface(job: dict[str, Any]) -> dict[str, Any]:
    """What one prepared tile says per cell, written to ``job["dest"]`` (npz): the bridge
    points (classes ``job["deck_classes"]``) and the highest other point that may be a deck."""
    never = [*NOISE, *(c for c in OVER if c not in job["deck_classes"])]
    reader = {"type": "readers.las", "filename": job["laz"]}
    b = pdal.Pipeline(json.dumps([reader])).quickinfo["readers.las"]["bounds"]
    with rasterio.open(job["dem"]) as dem:
        t, height, width = dem.transform, dem.height, dem.width
    c0 = max(int(np.floor((b["minx"] - t.c) / t.a)), 0)
    c1 = min(int(np.floor((b["maxx"] - t.c) / t.a)) + 1, width)
    r0 = max(int(np.floor((b["maxy"] - t.f) / t.e)), 0)
    r1 = min(int(np.floor((b["miny"] - t.f) / t.e)) + 1, height)
    if c1 <= c0 or r1 <= r0:
        return {"deck_points": 0}
    rest = np.full((r1 - r0, c1 - c0), -np.inf, dtype=np.float32)
    cells, heights = [np.empty(0, dtype=np.int64)], [np.empty(0, dtype=np.float32)]
    for a in pdal.Pipeline(json.dumps([reader])).iterator(chunk_size=CHUNK):
        col = np.floor((a["X"] - t.c) / t.a).astype(np.int64) - c0
        row = np.floor((a["Y"] - t.f) / t.e).astype(np.int64) - r0
        inside = (col >= 0) & (col < c1 - c0) & (row >= 0) & (row < r1 - r0)
        cls = a["Classification"]
        deck = inside & np.isin(cls, job["deck_classes"])
        cells.append((row[deck] + r0) * width + col[deck] + c0)
        heights.append(a["Z"][deck].astype(np.float32))
        use = inside & ~deck & ~np.isin(cls, never)
        np.maximum.at(rest, (row[use], col[use]), a["Z"][use].astype(np.float32))
    cell, z = np.concatenate(cells), np.concatenate(heights)
    np.savez_compressed(job["dest"], row=r0, col=c0, rest=rest, cell=cell, z=z)
    return {"deck_points": len(cell)}


def cell_medians(
    cell: NDArray[np.int64], z: NDArray[np.float32]
) -> tuple[NDArray[np.int64], NDArray[np.float32]]:
    """The cells that have points, and the (lower) median height of each."""
    order = np.lexsort((z, cell))
    cells, first, n = np.unique(cell[order], return_index=True, return_counts=True)
    return cells, z[order][first + (n - 1) // 2]


def merge(
    deck: NDArray[np.float32], rest: NDArray[np.float32], dsm: NDArray[np.float32]
) -> tuple[NDArray[np.float32], NDArray[np.float32]]:
    """The two bands (module docstring). ``deck`` and ``dsm`` are NaN and ``rest`` is
    ``-inf`` where there is no value."""
    has = np.isfinite(deck)
    beside = maximum_filter(has, size=3) & ~has
    marked = without_sides(deck)
    surface = np.where(np.isfinite(rest) & ~beside, np.fmin(rest, dsm), np.nan)
    return marked, np.asarray(np.where(has, marked, surface), dtype=np.float32)


def write_surface(
    parts: list[Path], dem_path: Path, dsm_path: Path, dest: Path
) -> dict[str, float]:
    """Write ``dest`` on ``dem_path``'s grid from the tiles' parts and the surface model.

    Holds the whole grid in memory several times: 29 bytes for each cell at its peak, which
    is 2.9 GB for 100 km² at 1 m. A much larger site would need this done in blocks."""
    with rasterio.open(dem_path) as dem:
        profile = dem.profile.copy()
        shape = (dem.height, dem.width)
        with rasterio.open(dsm_path) as src, WarpedVRT(
            src, crs=dem.crs, transform=dem.transform, width=dem.width, height=dem.height,
            resampling=Resampling.nearest,
        ) as vrt:  # fmt: skip
            dsm = np.ma.filled(vrt.read(1, masked=True).astype(np.float32), np.nan)
    rest = np.full(shape, -np.inf, dtype=np.float32)
    cells, heights = [np.empty(0, dtype=np.int64)], [np.empty(0, dtype=np.float32)]
    for part in sorted(parts):
        with np.load(part) as p:
            r, c, (h, w) = int(p["row"]), int(p["col"]), p["rest"].shape
            tile = np.s_[r : r + h, c : c + w]
            np.maximum(rest[tile], p["rest"], out=rest[tile])
            cells.append(p["cell"])
            heights.append(p["z"])
    at, z = cell_medians(np.concatenate(cells), np.concatenate(heights))
    deck = np.full(shape, np.nan, dtype=np.float32)
    deck.flat[at] = z
    for k in ("blockxsize", "blockysize", "tiled"):
        profile.pop(k, None)
    profile.update(count=2, dtype="float32", nodata=NODATA, compress="deflate", predictor=3)
    with rasterio.open(dest, "w", **profile) as dst:
        for band, v in enumerate(merge(deck, rest, dsm), 1):
            dst.write(np.where(np.isnan(v), NODATA, v).astype(np.float32), band)
    return {"deck_cells": len(at)}
