# SPDX-License-Identifier: AGPL-3.0-or-later
"""LINZ / NZTopo50 sheet tile names (e.g. ``BW24_10000_0402``, ``BW24_500_079029``).

LINZ elevation and imagery items, and the OpenTopography Canterbury LiDAR tiles
(``CL2_BW24_2020_1000_4015``), are named after NZTopo50 map sheets (24 x 36 km in
NZTM) subdivided by map scale. This lets an adapter compute the candidate item ids
for an AOI instead of fetching every item of a collection; each candidate is then
checked against its own STAC geometry.

Verified against live names on 2026-12-09: the AOI centre falls in sheet BW24; DEM
items BW24_10000_0402/0502; imagery BW24_500_079029; LiDAR 1000-scale rows 40-43,
columns 15-19.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SHEET_WIDTH = 24_000
SHEET_HEIGHT = 36_000
SHEET_ORIGIN_LEFT = 988_000  # NZTM x of column 00's left edge
SHEET_ORIGIN_TOP = 6_234_000  # NZTM y of row "AS"'s top edge
#: Row letter pairs from AS, skipping I and O (AS..AZ, BA..BZ, CA..CK).
_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
_FIRST_ROW = _LETTERS.index("A") * len(_LETTERS) + _LETTERS.index("S")
#: Scale -> subdivisions of a sheet per axis (1:10000 -> 5, 1:1000 -> 50, 1:500 -> 100).
SCALES = {50_000: 1, 10_000: 5, 5_000: 10, 2_000: 25, 1_000: 50, 500: 100}


def _row_code(row: int) -> str:
    n = _FIRST_ROW + row
    return _LETTERS[n // len(_LETTERS)] + _LETTERS[n % len(_LETTERS)]


def _row_index(code: str) -> int:
    return _LETTERS.index(code[0]) * len(_LETTERS) + _LETTERS.index(code[1]) - _FIRST_ROW


@dataclass(frozen=True, order=True)
class SheetTile:
    sheet: str  # e.g. BW24
    scale: int
    row: int  # 1-based within the sheet
    col: int

    @property
    def name(self) -> str:
        if self.scale == 50_000:
            return self.sheet
        width = 2 if SCALES[self.scale] < 100 else 3
        return f"{self.sheet}_{self.scale}_{self.row:0{width}d}{self.col:0{width}d}"

    def bounds(self) -> tuple[float, float, float, float]:
        sheet_row = _row_index(self.sheet[:2])
        sheet_col = int(self.sheet[2:])
        n = SCALES[self.scale]
        w, h = SHEET_WIDTH / n, SHEET_HEIGHT / n
        left = SHEET_ORIGIN_LEFT + sheet_col * SHEET_WIDTH + (self.col - 1) * w
        top = SHEET_ORIGIN_TOP - sheet_row * SHEET_HEIGHT - (self.row - 1) * h
        return (left, top - h, left + w, top)


def tile_at(x: float, y: float, scale: int) -> SheetTile:
    if scale not in SCALES:
        raise ValueError(f"unsupported scale {scale}")
    sheet_col = math.floor((x - SHEET_ORIGIN_LEFT) / SHEET_WIDTH)
    sheet_row = math.floor((SHEET_ORIGIN_TOP - y) / SHEET_HEIGHT)
    n = SCALES[scale]
    dx = x - (SHEET_ORIGIN_LEFT + sheet_col * SHEET_WIDTH)
    dy = (SHEET_ORIGIN_TOP - sheet_row * SHEET_HEIGHT) - y
    col = min(math.floor(dx / (SHEET_WIDTH / n)), n - 1) + 1
    row = min(math.floor(dy / (SHEET_HEIGHT / n)), n - 1) + 1
    return SheetTile(f"{_row_code(sheet_row)}{sheet_col:02d}", scale, row, col)


def tiles_in_bounds(
    bounds: tuple[float, float, float, float], scale: int, *, step: float | None = None
) -> list[SheetTile]:
    """Every sheet tile at ``scale`` touching an NZTM bounding box (sorted)."""
    minx, miny, maxx, maxy = bounds
    n = SCALES[scale]
    step = step or min(SHEET_WIDTH / n, SHEET_HEIGHT / n) / 2
    out: set[SheetTile] = set()
    xs = [*list(_frange(minx, maxx, step)), maxx]
    ys = [*list(_frange(miny, maxy, step)), maxy]
    for x in xs:
        for y in ys:
            out.add(tile_at(x, y, scale))
    return sorted(out)


def _frange(a: float, b: float, step: float) -> list[float]:
    count = max(0, math.floor((b - a) / step)) + 1
    return [a + i * step for i in range(count)]
