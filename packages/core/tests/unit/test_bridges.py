"""Bridge decks (ADR 0020): linear ranges, part splitting, deck profile and skirt."""

from __future__ import annotations

import json

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.features.overture import linear_ranges
from three_dgeo_tiles.surfaces import triangulate
from three_dgeo_tiles.transport.bridges import (
    DECK,
    GROUND,
    TUNNEL,
    deck_profile,
    extend_decks,
    low_zone,
    profile_sampler,
    range_kind,
    skirt,
    split_parts,
)

BCFG = {
    "station_m": 2.0,
    "sample_half_width_m": 1.5,
    "median_window": 5,
    "max_extend_m": 15.0,
    "max_grade": 0.08,
    "end_pin_m": 1.0,
}


def test_linear_ranges_partition_and_merge() -> None:
    lv = [{"between": [0.2, 0.4], "value": 1}]
    fl = [{"between": [0.2, 0.4], "values": ["is_bridge"]}, {"between": None, "values": ["x"]}]
    r = linear_ranges(lv, fl)
    assert [(a["from"], a["to"], a["level"], a["flags"]) for a in r] == [
        (0.0, 0.2, 0, ["x"]),
        (0.2, 0.4, 1, ["is_bridge", "x"]),
        (0.4, 1.0, 0, ["x"]),
    ]
    assert linear_ranges(None, None) == [{"from": 0.0, "to": 1.0, "level": 0, "flags": []}]
    whole = linear_ranges([{"between": None, "value": -1}], None)
    assert whole == [{"from": 0.0, "to": 1.0, "level": -1, "flags": []}]


def test_range_kinds() -> None:
    assert range_kind(0, []) == GROUND
    assert range_kind(-1, ["is_covered"]) == GROUND  # underpass: draped on the DEM
    assert range_kind(1, []) == DECK
    assert range_kind(0, ["is_bridge"]) == DECK
    assert range_kind(-1, ["is_tunnel"]) == TUNNEL


def _rec(ranges: list[dict[str, object]] | None, **kw: object) -> dict[str, object]:
    return {
        "geometry": shapely.LineString([(0, 0), (100, 0)]),
        "linear_ranges": None if ranges is None else json.dumps(ranges),
        **kw,
    }


def test_split_parts_cuts_only_the_bridge_range() -> None:
    rec = _rec(linear_ranges([{"between": [0.4, 0.5], "value": 1}], None))
    parts = split_parts(rec)
    assert [p.kind for p in parts] == [GROUND, DECK, GROUND]
    assert [round(p.line.length, 6) for p in parts] == [40, 10, 50]
    assert parts[1].line.coords[0] == pytest.approx((40, 0))


def test_split_parts_merges_adjacent_deck_ranges_and_falls_back_to_scalars() -> None:
    lv = [{"between": [0.4, 0.5], "value": 1}]
    fl = [{"between": [0.45, 0.6], "values": ["is_bridge"]}]
    parts = split_parts(_rec(linear_ranges(lv, fl)))
    assert [(p.kind, round(p.line.length, 6)) for p in parts] == [
        (GROUND, 40), (DECK, 20), (GROUND, 40)
    ]  # fmt: skip
    old = split_parts(_rec(None, level=1, is_bridge=True))
    assert [(p.kind, p.line.length) for p in old] == [(DECK, 100)]


def test_deck_profile_follows_dsm_and_pins_ends_to_ground() -> None:
    line = shapely.LineString([(0, 0), (40, 0)])

    def dem(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 1.0)

    def dsm(x: object, y: object) -> np.ndarray:
        xa = np.asarray(x, dtype=float)
        z = np.where((xa > 4) & (xa < 36), 6.0, 1.0)
        z[(xa > 18) & (xa < 20)] = 15.0  # a lamp post: removed by the medians
        return z

    p = deck_profile(line, 8.0, dsm, dem, {**BCFG, "max_grade": 10.0})
    assert p.source == "dsm_median" and p.dsm_share == 1.0
    assert p.z[0] == 1.0 and p.z[-1] == 1.0
    assert np.all(p.z[4:-4] == 6.0)
    assert p.max_height_m == 5.0


def test_deck_profile_without_dsm_is_flat_fallback() -> None:
    line = shapely.LineString([(0, 0), (10, 0)])

    def dem(x: object, y: object) -> np.ndarray:
        return np.asarray(x, dtype=float) * 0.1

    def nodsm(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), np.nan)

    p = deck_profile(line, 4.0, nodsm, dem, BCFG)
    assert p.source == "fallback" and p.dsm_share == 0.0
    assert p.z == pytest.approx(p.ground)


def test_low_zone_covers_only_low_deck_ends() -> None:
    line = shapely.LineString([(0, 0), (40, 0)])

    def dem(x: object, y: object) -> np.ndarray:  # embankments meet the deck ends
        xa = np.asarray(x, dtype=float)
        return np.where((xa < 1) | (xa > 39), 5.0, 0.0)

    def dsm(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 5.0)

    p = deck_profile(line, 6.0, dsm, dem, {**BCFG, "max_grade": 10.0})
    z = low_zone(line, p, 6.0, below_m=2.0)
    x0, _, x1, _ = z.bounds
    assert not z.is_empty and x0 == pytest.approx(0) and x1 == pytest.approx(40)
    assert not z.contains(shapely.Point(20, 0))  # the high middle stays open
    assert z.contains(shapely.Point(0.5, 0)) and z.contains(shapely.Point(39.5, 0))


def test_profile_sampler_projects_onto_centreline() -> None:
    line = shapely.LineString([(0, 0), (10, 0)])
    f = profile_sampler(shapely.to_wkb(line, hex=True), [0.0, 10.0], [2.0, 4.0], 0.15)
    assert f(np.array([5.0, 10.0]), np.array([3.0, -1.0])) == pytest.approx([2.85, 3.85])


def test_skirt_closes_the_deck_with_outward_walls() -> None:
    deck = shapely.box(0, 0, 10, 4)
    surf = triangulate(deck, segment_m=2.0)
    top = np.column_stack([surf.xy, np.full(len(surf.xy), 5.0)])
    xyz, tris = skirt(top, surf.tris, deck, depth=1.0)
    p = xyz[tris]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    walls = np.abs(n[:, 2]) < 1e-9
    centre = p[walls].mean(axis=1)[:, :2] - [5.0, 2.0]
    assert np.all((n[walls][:, :2] * centre).sum(axis=1) > 0)  # outward
    assert np.all(n[~walls][:, 2] < 0)  # underside faces down
    wall_area = np.linalg.norm(n[walls], axis=1).sum() / 2
    assert wall_area == pytest.approx(2 * (10 + 4) * 1.0)
    # A piece cut along x = 5: no wall on the cut edge.
    half = shapely.box(0, 0, 5, 4)
    s2 = triangulate(half, segment_m=2.0)
    t2 = np.column_stack([s2.xy, np.full(len(s2.xy), 5.0)])
    x2, tr2 = skirt(t2, s2.tris, deck, depth=1.0)
    q = x2[tr2]
    n2 = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    w2 = np.abs(n2[:, 2]) < 1e-9
    assert np.linalg.norm(n2[w2], axis=1).sum() / 2 == pytest.approx(5 + 4 + 5)


def test_grade_limit_removes_structure_seen_above_the_deck() -> None:
    line = shapely.LineString([(0, 0), (60, 0)])

    def dem(x: object, y: object) -> np.ndarray:  # embankments at both ends
        xa = np.asarray(x, dtype=float)
        return np.where((xa < 2) | (xa > 58), 3.0, 0.0)

    def dsm(x: object, y: object) -> np.ndarray:
        xa = np.asarray(x, dtype=float)
        z = np.full(len(xa), 3.0)
        z[(xa > 40) & (xa < 56)] = 12.0  # an overpass above the deck
        return z

    p = deck_profile(line, 4.0, dsm, dem, BCFG)
    slope = np.abs(np.diff(p.z)) / np.diff(p.stations)
    assert slope.max() <= 0.08 + 1e-9
    assert p.z.max() <= 3.0 + 1e-9  # the overpass is gone
    assert p.grade_clipped_share > 0
    assert p.z[10] == pytest.approx(3.0)  # the real deck is kept


def test_high_ends_are_kept_when_the_range_starts_mid_span() -> None:
    line = shapely.LineString([(0, 0), (16, 0)])

    def dem(x: object, y: object) -> np.ndarray:
        return np.zeros(len(np.asarray(x)))

    def dsm(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 4.0)

    p = deck_profile(line, 3.0, dsm, dem, BCFG)
    assert p.z == pytest.approx(np.full(len(p.z), 4.0))
    assert p.end_step_m == (4.0, 4.0)


def test_extend_decks_moves_short_ends_to_the_abutment() -> None:
    line = shapely.LineString([(0, 0), (100, 0)])
    rec = _rec(linear_ranges([{"between": [0.4, 0.6], "value": 1}], None))
    parts = split_parts(rec)

    def dem(x: object, y: object) -> np.ndarray:  # bank top 4.5 m, river 0 m from 35 to 65
        xa = np.asarray(x, dtype=float)
        return np.where((xa < 35) | (xa > 65), 4.5, 0.0)

    out = extend_decks(line, parts, lambda p: (5.0, 5.0, 5.0, 5.0), dem, BCFG)
    assert [p.kind for p in out] == [GROUND, DECK, GROUND]
    deck = out[1]
    assert deck.line.coords[0][0] == pytest.approx(34) and deck.line.coords[-1][0] == pytest.approx(
        66
    )
    assert deck.extended_m == (6.0, 6.0)
    assert out[0].line.length == pytest.approx(34) and out[2].line.length == pytest.approx(34)
    # Never past max_extend_m: no abutment within 15 m keeps the end.
    out2 = extend_decks(line, parts, lambda p: (9.0, 9.0, 9.0, 9.0), dem, BCFG)
    assert out2[1].line.length == pytest.approx(20) and out2[1].extended_m == (0.0, 0.0)
