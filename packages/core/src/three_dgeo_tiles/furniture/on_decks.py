# SPDX-License-Identifier: AGPL-3.0-or-later
"""Street furniture on a bridge stands on its deck (ADR 0110, amendment of 31 December 2026).

Every item stood on the terrain, so the lamps of Grafton Bridge at Auckland stood on the
gully floor below it. With the decks the transport stage draws
(:func:`~three_dgeo_tiles.transport.bridges.measured_decks`) and the rule of the barriers
stage (:mod:`~three_dgeo_tiles.barriers.on_decks`), an item takes a deck's height in two
cases:

1. **It belongs to a street** (``Item.road_id``: a lamp placed by rule, a sign, a signal,
   a gate, a car in a kerbside bay). It follows that street: its height is the street's
   own deck at the nearest point of the centreline, so an item at the kerb is as high as
   the carriageway, and past the deck's end it returns to the terrain over ``blend_m``.
2. **The source puts it on a bridge** (a level of 1 or more, or a bridge tag) and its
   point lies over a mapped deck, within ``margin_m`` of its edge.

A mapped item without a level over a high deck may stand on it or below it; the map does
not say, so it stays on the terrain and is listed in QA.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.barriers.on_decks import DeckGround, FloatArray, Heights
from three_dgeo_tiles.furniture.rules import Item
from three_dgeo_tiles.transport.bridges import DeckLine, DeckProfile

ON_DECKS_VERSION = "1"

Deck = tuple[DeckLine, DeckProfile]


def over_decks(
    xs: FloatArray, ys: FloatArray, decks: Sequence[DeckLine], margin_m: float
) -> FloatArray:
    """Whether each point lies over a deck, within ``margin_m`` of its edge."""
    out = np.zeros(len(xs), dtype=bool)
    if not decks or not len(xs):
        return out
    tree = shapely.STRtree(
        [d.line.buffer(d.width_m / 2 + margin_m, cap_style="flat") for d in decks]
    )
    hit, _ = tree.query(shapely.points(xs, ys), "intersects")
    out[hit] = True
    return out


def decks_of(decks: Sequence[Deck], lines: Sequence[DeckLine]) -> list[Deck]:
    """Those of the measured ``decks`` that are the bridge parts ``lines`` of one street
    (the same centrelines)."""
    want = {d.line.wkb for d in lines}
    return [(d, p) for d, p in decks if d.line.wkb in want]


def lift(
    items: Sequence[Item],
    z: FloatArray,
    levels: Mapping[str, int],
    streets: Mapping[str, tuple[BaseGeometry, Sequence[Deck]]],
    decks: Sequence[Deck],
    ground: Heights,
    margin_m: float,
    blend_m: float,
) -> tuple[FloatArray, list[str]]:
    """``z`` with the items on a bridge at its deck, and their feature ids, sorted.

    ``levels``: the source's level of each mapped item (feature id). ``streets``: for a
    street with a bridge part (``road_id``), its centreline and its own measured decks.
    ``decks``: every measured deck near the items, for the mapped ones.
    """
    out = np.array(z, dtype=np.float64)
    raised: list[str] = []
    by_street: dict[str, list[int]] = {}
    by_level: dict[int, list[int]] = {}
    for i, it in enumerate(items):
        if it.road_id in streets:
            by_street.setdefault(it.road_id, []).append(i)
        elif not it.road_id and levels.get(it.feature_id, 0) >= 1:
            by_level.setdefault(levels[it.feature_id], []).append(i)

    def put(idx: list[int], zs: FloatArray, base: FloatArray) -> None:
        for i, zi, bi in zip(idx, zs, base, strict=True):
            if np.isfinite(zi) and (not np.isfinite(bi) or zi > bi + 1e-6):
                out[i] = zi
                raised.append(items[i].feature_id)

    for rid in sorted(by_street):
        line, own = streets[rid]
        idx = by_street[rid]
        if not own:
            continue
        # the street's height at the nearest point of its centreline: no drop at the kerb
        at = shapely.line_interpolate_point(
            line,
            shapely.line_locate_point(
                line, shapely.points([(items[i].x, items[i].y) for i in idx])
            ),
        )
        here = _fixed(out[idx])
        zs = DeckGround(own, 1, here, 0.0, blend_m)(shapely.get_x(at), shapely.get_y(at))
        put(idx, zs, out[idx])
    for level in sorted(by_level):
        idx = by_level[level]
        xs = np.array([items[i].x for i in idx])
        ys = np.array([items[i].y for i in idx])
        on = over_decks(xs, ys, [d for d, _ in decks], margin_m)
        if not on.any():
            continue
        idx = [i for i, o in zip(idx, on, strict=True) if o]
        zs = DeckGround(decks, level, ground, margin_m, blend_m)(xs[on], ys[on])
        put(idx, zs, out[idx])
    return out, sorted(raised)


def _fixed(values: FloatArray) -> Heights:
    """The terrain under some items, already known, as a height function: the item's own
    ground, not the ground at the centreline (which may be the gully under the deck)."""
    known = np.array(values, dtype=np.float64)
    return lambda x, y: known
