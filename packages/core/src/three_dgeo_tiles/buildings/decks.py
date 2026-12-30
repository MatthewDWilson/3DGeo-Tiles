# SPDX-License-Identifier: AGPL-3.0-or-later
"""Buildings under a bridge (ADR 0016, second amendment of 30 December 2026; #381).

LiDAR points on a bridge deck fall inside the outline of a building below it, and roofer
takes them for its roof: a tower up to the deck. The surface model shows the deck too,
so the surface check does not notice.

What tells a deck from a tall building is the empty space under it. At a mapped deck
(Overture's ``level`` and ``is_bridge`` ranges, with the height the ``transport`` stage's
:func:`~three_dgeo_tiles.transport.bridges.deck_profile` measures on the DSM), the points
at the deck and above it are left out when

- the source maps the building at a lower level than the bridge (a roof over the footpath on
  a bridge is mapped above it, and its points are its own);
- roofer's model reaches the deck, which is more than ``min_height_m`` above the ground;
- the ``gap_m`` below the deck is empty: it has at most ``max_gap_share`` as many points
  as the deck itself (a tower beside a bridge has points all the way up);
- at most ``max_above_share`` of the points from the deck up are more than ``above_m``
  over it (railings and masts); more, and it is a building taller than the deck;
- at least ``min_level_share`` of them are within ``level_m`` of the deck's height (a roof
  a few metres above a footbridge is the building's own);
- they lie at the deck in plan too: at most ``max_away_share`` of them are out of its reach;
- at least ``min_points`` are left below the gap to make a roof from.

Only heights of the building's own LiDAR points are used for the roof that is made
again; the mapped bridge only says where to look.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.transport.bridges import DECK, DeckProfile, split_parts

FloatArray = npt.NDArray[np.float64]


@dataclass(frozen=True)
class DeckLine:
    """The centreline of one mapped bridge part, its mapped width and level."""

    line: BaseGeometry
    width_m: float
    level: int = 1


@dataclass(frozen=True)
class Deck:
    line: BaseGeometry
    #: Points this far from the centreline may be on the deck: mapped widths are often
    #: narrower than the deck, and railings and masts stand at its edge.
    reach_m: float
    profile: DeckProfile
    level: int = 1


def mapped_level(source_properties: str | None) -> int:
    """The ``level`` Overture gives a building; 0, the ground, when it gives none."""
    return int(json.loads(source_properties or "{}").get("level") or 0)


def deck_lines(
    recs: Iterable[Mapping[str, Any]], width_by_class: Mapping[str, float], default_m: float
) -> list[DeckLine]:
    """The bridge parts of ``transport`` records, in the records' order."""
    out = []
    for r in recs:
        if r.get("geometry") is None:
            continue
        w = r.get("width_m")
        width = (
            float(w)
            if w is not None and not pd.isna(w) and float(w) > 0
            else float(width_by_class.get(str(r.get("class")), default_m))
        )
        # a part mapped as a bridge without a level is above the ground all the same
        out += [DeckLine(p.line, width, max(p.level, 1)) for p in split_parts(r) if p.kind == DECK]
    return out


def lines_near(
    lines: Sequence[DeckLine], geoms: Sequence[BaseGeometry], reach_m: float
) -> list[DeckLine]:
    """The bridge parts within reach of any of ``geoms``."""
    if not lines or not len(geoms):
        return []
    tree = shapely.STRtree(list(geoms))
    d = [d.width_m / 2 + reach_m for d in lines]
    hit, _ = tree.query([d.line for d in lines], predicate="dwithin", distance=d)
    return [lines[int(i)] for i in np.unique(hit)]


def deck_limit(
    points: FloatArray,
    ground: FloatArray,
    top: float,
    decks: Sequence[Deck],
    cfg: Mapping[str, Any],
) -> float | None:
    """The height above which the building's ``points`` (x, y, z) are a deck's; None when
    they are not. ``ground`` is the DEM at each point. ``top`` is the model's highest
    vertex, or the highest point of a building without a model. See the module docstring
    for the conditions."""
    if not len(points) or not decks:
        return None
    z = points[:, 2]
    pts = shapely.points(points[:, 0], points[:, 1])
    best = np.full(len(z), np.inf)
    level = np.full(len(z), np.nan)
    for d in decks:
        away = shapely.distance(d.line, pts)
        h = np.interp(shapely.line_locate_point(d.line, pts), d.profile.stations, d.profile.z)
        use = (away <= d.reach_m) & (away < best) & (h - ground > float(cfg["min_height_m"]))
        best[use], level[use] = away[use], h[use]
    near = np.isfinite(level)
    if not near.any():
        return None
    deck = float(np.median(level[near]))
    bottom = deck - float(cfg["below_m"])
    if top < bottom:
        return None
    high = z >= bottom
    gap = (z < bottom) & (z >= bottom - float(cfg["gap_m"]))
    low = z < bottom - float(cfg["gap_m"])
    n = int(high.sum())
    if n == 0 or int(low.sum()) < int(cfg["min_points"]):
        return None
    if gap.sum() > float(cfg["max_gap_share"]) * n:
        return None
    if (z > deck + float(cfg["above_m"])).sum() > float(cfg["max_above_share"]) * n:
        return None
    if (np.abs(z[high] - deck) <= float(cfg["level_m"])).sum() < float(cfg["min_level_share"]) * n:
        return None
    if (high & ~near).sum() > float(cfg["max_away_share"]) * n:
        return None
    return bottom - float(cfg["gap_m"])
