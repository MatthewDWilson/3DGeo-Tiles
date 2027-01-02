# SPDX-License-Identifier: AGPL-3.0-or-later
"""The land map from source grids and their mappings (ADR 0151 §1-2): a pure function.

Sources are given in order of preference (national first, global last). Each property
is filled one at a time: a later source fills only the cells an earlier one left
unknown. A source with ``where_land`` is used only in cells whose land, from every
source, is one of those classes, and never sets the land itself.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.landcover.mapping import PROPERTIES, SourceMapping, code

Grid = npt.NDArray[np.integer[Any]]


@dataclass(frozen=True)
class LandMap:
    """The four property grids (uint8 codes, 0 unknown), and what each source did."""

    grids: dict[str, npt.NDArray[np.uint8]]
    #: source id -> property -> cells it filled
    filled: dict[str, dict[str, int]] = field(default_factory=dict)
    #: source id -> class code -> cells, for codes the mapping does not list
    unmapped: dict[str, dict[int, int]] = field(default_factory=dict)
    #: the sources in order, and per property which one gave each cell (1-based index
    #: into ``order``, 0 none): a tree credits the sources that chose it (ADR 0151 §9)
    order: list[str] = field(default_factory=list)
    source_of: dict[str, npt.NDArray[np.uint8]] = field(default_factory=dict)

    def at(self, rows: npt.NDArray[np.int64], cols: npt.NDArray[np.int64]) -> dict[str, list[str]]:
        """Each property's value name at the given cells; cells off the map are unknown."""
        h, w = self.grids["land"].shape
        inside = (rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)
        r, c = np.where(inside, rows, 0), np.where(inside, cols, 0)
        out = {}
        for prop, grid in self.grids.items():
            names = PROPERTIES[prop]
            codes = np.where(inside, grid[r, c], 0)
            out[prop] = [names[int(k)] for k in codes]
        return out

    def shares(self) -> dict[str, dict[str, float]]:
        """The share of cells with each value, for each property (QA)."""
        out = {}
        for prop, grid in self.grids.items():
            counts = np.bincount(grid.ravel(), minlength=len(PROPERTIES[prop]))
            total = max(int(counts.sum()), 1)
            out[prop] = {
                PROPERTIES[prop][k]: round(int(n) / total, 4) for k, n in enumerate(counts) if n
            }
        return out


def _lut(lookup: Mapping[int, int], size: int) -> npt.NDArray[np.uint8]:
    lut = np.zeros(size, dtype=np.uint8)
    for k, v in lookup.items():
        if 0 <= k < size:
            lut[k] = v
    return lut


def build(layers: Sequence[tuple[SourceMapping, Grid]]) -> LandMap:
    """The land map from ``(mapping, class-code grid)`` pairs, most preferred first.
    Every grid has the same shape. A source's nodata cells say nothing."""
    if not layers:
        raise ValueError("no land cover source")
    shape = layers[0][1].shape
    for m, g in layers:
        if g.shape != shape:
            raise ValueError(f"{m.source_id}: grid shape {g.shape}, expected {shape}")
    grids = {p: np.zeros(shape, dtype=np.uint8) for p in PROPERTIES}
    source_of = {p: np.zeros(shape, dtype=np.uint8) for p in PROPERTIES}
    filled: dict[str, dict[str, int]] = {m.source_id: {} for m, _ in layers}
    unmapped: dict[str, dict[int, int]] = {}
    for m, g in layers:
        g64 = g.astype(np.int64)
        valid = g64 >= 0
        if m.nodata is not None:
            valid &= g64 != m.nodata
        codes, counts = np.unique(g64[valid], return_counts=True)
        missing = {
            int(k): int(n) for k, n in zip(codes, counts, strict=True) if int(k) not in m.classes
        }
        if missing:
            unmapped[m.source_id] = missing
    for prop in PROPERTIES:  # land first: where_land reads it
        for n, (m, g) in enumerate(layers, start=1):
            if prop == "land" and m.where_land is not None:
                continue
            lookup = m.lookup(prop)
            if not lookup:
                continue
            g64 = g.astype(np.int64)
            size = max(max(lookup), int(g64.max(initial=0))) + 1
            values = _lut(lookup, size)[np.clip(g64, 0, size - 1)]
            take = (grids[prop] == 0) & (values > 0) & (g64 >= 0)
            if m.nodata is not None:
                take &= g64 != m.nodata
            if m.where_land is not None:
                take &= np.isin(grids["land"], [code("land", v) for v in m.where_land])
            grids[prop][take] = values[take]
            source_of[prop][take] = n
            filled[m.source_id][prop] = int(take.sum())
    return LandMap(
        grids=grids, filled=filled, unmapped=unmapped,
        order=[m.source_id for m, _ in layers], source_of=source_of,
    )  # fmt: skip
