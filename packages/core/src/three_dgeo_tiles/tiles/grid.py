# SPDX-License-Identifier: AGPL-3.0-or-later
"""Quadtree tiling grid in the processing CRS (plan §5.2).

Cell ``(level, ix, iy)`` covers ``[ix*s, (ix+1)*s) x [iy*s, (iy+1)*s)`` in the region's
projected CRS (EPSG:2193 in NZ), where ``s`` is the level's cell size. The grid
definition is config (``config/tiling/``, chosen by the region profile, ADR 0039;
``nztm-quadtree.yml`` in NZ).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import shapely
import yaml
from pydantic import BaseModel, ConfigDict, field_validator
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.config import repo_root

DEFAULT_GRID_PATH = Path("config/tiling/nztm-quadtree.yml")


class GridLevel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    level: int
    cell_size_m: float


class GridConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str
    crs: str
    origin: tuple[float, float]
    levels: tuple[GridLevel, ...]
    tile_id_format: str

    @field_validator("levels")
    @classmethod
    def _quadtree(cls, levels: tuple[GridLevel, ...]) -> tuple[GridLevel, ...]:
        for i, lv in enumerate(levels):
            if lv.level != i:
                raise ValueError("levels must be numbered 0..n-1 in order")
            if i and not math.isclose(levels[i - 1].cell_size_m, 2 * lv.cell_size_m):
                raise ValueError("each level must halve the cell size (quadtree)")
        return levels


@dataclass(frozen=True, order=True)
class Cell:
    level: int
    ix: int
    iy: int

    def parent(self) -> Cell:
        if self.level == 0:
            raise ValueError("level-0 cells have no parent")
        return Cell(self.level - 1, self.ix // 2, self.iy // 2)

    def ancestor(self, level: int) -> Cell:
        c = self
        while c.level > level:
            c = c.parent()
        return c

    def children(self) -> list[Cell]:
        x, y, lv = 2 * self.ix, 2 * self.iy, self.level + 1
        return [Cell(lv, x, y), Cell(lv, x + 1, y), Cell(lv, x, y + 1), Cell(lv, x + 1, y + 1)]

    @property
    def path(self) -> str:
        """Relative content path stem: ``<level>/<ix>_<iy>``."""
        return f"{self.level}/{self.ix}_{self.iy}"


class Grid:
    def __init__(self, config: GridConfig) -> None:
        self.config = config

    @classmethod
    def load(cls, path: Path | None = None) -> Grid:
        if path is None:
            root = repo_root()
            if root is None:
                raise FileNotFoundError("no grid path given and not running from a checkout")
            path = root / DEFAULT_GRID_PATH
        return cls(GridConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))))

    @property
    def max_level(self) -> int:
        return len(self.config.levels) - 1

    def cell_size(self, level: int) -> float:
        return self.config.levels[level].cell_size_m

    def tile_id(self, cell: Cell) -> str:
        return self.config.tile_id_format.format(level=cell.level, ix=cell.ix, iy=cell.iy)

    def cell_at(self, level: int, x: float, y: float) -> Cell:
        s = self.cell_size(level)
        ox, oy = self.config.origin
        return Cell(level, math.floor((x - ox) / s), math.floor((y - oy) / s))

    def bounds(self, cell: Cell) -> tuple[float, float, float, float]:
        s = self.cell_size(cell.level)
        ox, oy = self.config.origin
        return (ox + cell.ix * s, oy + cell.iy * s, ox + (cell.ix + 1) * s, oy + (cell.iy + 1) * s)

    def polygon(self, cell: Cell) -> BaseGeometry:
        return shapely.box(*self.bounds(cell))

    def cells_intersecting(self, level: int, geom: BaseGeometry) -> list[Cell]:
        """Cells at ``level`` whose interior intersects ``geom`` (sorted)."""
        minx, miny, maxx, maxy = geom.bounds
        lo, hi = self.cell_at(level, minx, miny), self.cell_at(level, maxx, maxy)
        out = []
        for ix in range(lo.ix, hi.ix + 1):
            for iy in range(lo.iy, hi.iy + 1):
                c = Cell(level, ix, iy)
                if self.polygon(c).intersection(geom).area > 0 or (
                    geom.area == 0 and self.polygon(c).intersects(geom)
                ):
                    out.append(c)
        return sorted(out)

    def iter_levels(self) -> Iterator[int]:
        return iter(range(len(self.config.levels)))

    def fingerprint(self) -> str:
        """sha256 of the canonical grid definition (used in stage fingerprints, §5.8)."""
        canon = json.dumps(self.config.model_dump(mode="json"), sort_keys=True)
        return hashlib.sha256(canon.encode()).hexdigest()
