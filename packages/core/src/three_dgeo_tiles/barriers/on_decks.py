# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapped walls and fences that stand on a bridge (ADR 0038, amendment of 31 December 2026).

Every barrier is draped on the terrain, so the walls along the edges of Grafton Bridge at
Auckland ran along the gully floor, 20 m below the deck. A mapped barrier stands on a deck
when all three hold:

1. the source puts it there: its level is 1 or more, or it is tagged as on a bridge
   (:func:`source_level`);
2. it is not a retaining wall, which holds the ground;
3. at least ``min_share`` of its length lies over mapped decks, within ``margin_m`` of
   their edges.

Its height is then the deck's, from the transport stage's own profiles
(:func:`~three_dgeo_tiles.transport.bridges.measured_decks`). Past the end of the deck it
returns to the terrain over ``blend_m``. A barrier without a level that lies over a high
deck may stand on it or run below it; the map does not say, so it stays on the terrain and
is listed in QA.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.transport.bridges import DeckLine, DeckProfile

FloatArray = npt.NDArray[np.float64]
Heights = Callable[[Any, Any], FloatArray]

RETAINING = "retaining_wall"
#: A barrier over a deck, without a level: listed in QA where the surface is this far
#: above the ground.
UNSURE_ABOVE_M = 2.0


def source_level(rec: Mapping[str, Any]) -> int:
    """The level the source gives a barrier: Overture's ``level``, or OpenStreetMap's
    ``layer`` or ``level`` tag, whichever is highest; at least 1 with a ``bridge`` tag.
    0, the ground, when it gives none."""
    tags = rec.get("source_tags") or {}
    found = [0.0]
    for v in (rec.get("level"), tags.get("layer"), tags.get("level")):
        for part in str("" if v is None else v).split(";"):
            try:
                x = float(part)
            except ValueError:
                continue
            if np.isfinite(x):
                found.append(x)
    if tags.get("bridge") not in (None, "", "no"):
        found.append(1.0)
    return int(max(found))


def deck_share(line: BaseGeometry, decks: Sequence[DeckLine], margin_m: float) -> float:
    """The share of ``line`` over the decks, within ``margin_m`` of their edges."""
    if not decks or line.length <= 0:
        return 0.0
    area = shapely.union_all(
        [d.line.buffer(d.width_m / 2 + margin_m, cap_style="flat") for d in decks]
    )
    return float(line.intersection(area).length / line.length)


class DeckIndex:
    """The site's mapped decks, found by place."""

    def __init__(self, decks: Sequence[DeckLine], margin_m: float) -> None:
        self.decks, self.margin_m = list(decks), margin_m
        self._tree = shapely.STRtree(
            [d.line.buffer(d.width_m / 2 + margin_m, cap_style="flat") for d in self.decks]
        )

    def share(self, line: BaseGeometry) -> float:
        """The share of ``line`` over decks."""
        near = [self.decks[int(i)] for i in np.sort(self._tree.query(line, "intersects"))]
        return deck_share(line, near, self.margin_m)


class DeckGround:
    """What a barrier at ``level`` stands on: the deck, else the terrain.

    Over several decks it is the highest one that is not above the barrier's level, else the
    lowest one, and of those the nearest. The levels only choose between decks: walls and
    roads do not always count alike (on a bridge at Luxembourg the road is at level 2 and
    its walls are at level 1). Beyond a deck's edge plus ``margin_m`` the height goes over to the
    terrain within ``blend_m``. It is never below the terrain.
    """

    def __init__(
        self,
        decks: Sequence[tuple[DeckLine, DeckProfile]],
        level: int,
        terrain: Heights,
        margin_m: float,
        blend_m: float,
    ) -> None:
        # in the order of preference: at the level or lower, highest first, then upwards
        self.decks = [(-d.level if d.level <= level else d.level, d, p) for d, p in decks]
        self.terrain, self.margin_m, self.blend_m = terrain, margin_m, blend_m

    def __call__(self, x: Any, y: Any) -> FloatArray:
        ground = np.asarray(self.terrain(x, y), dtype=np.float64)
        at = shapely.points(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
        n = len(at)
        z, away = np.full(n, np.nan), np.full(n, np.inf)
        rank, near = np.full(n, np.inf), np.full(n, np.inf)
        for order, d, prof in self.decks:
            far = shapely.distance(d.line, at)
            out = np.maximum(far - d.width_m / 2 - self.margin_m, 0.0)
            better = (out < away) | (
                (out == away) & ((order < rank) | ((order == rank) & (far < near)))
            )
            better &= out < self.blend_m
            s = shapely.line_locate_point(d.line, at)
            z[better] = np.interp(s, prof.stations, prof.z)[better]
            away[better], rank[better], near[better] = out[better], order, far[better]
        on = np.isfinite(z)
        w = np.where(on, away / self.blend_m, 1.0)
        base = np.where(np.isfinite(ground), ground, z)
        mixed = np.where(on, (1 - w) * np.where(on, z, 0.0) + w * base, base)
        return np.asarray(np.fmax(mixed, base), dtype=np.float64)
