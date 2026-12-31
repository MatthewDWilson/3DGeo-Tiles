# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bridge decks (ADR 0020): linear ranges, part splitting, deck profile and skirt."""

from __future__ import annotations

import json

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.features.overture import linear_ranges
from three_dgeo_tiles.surfaces import triangulate
from three_dgeo_tiles.transport.bridges import (
    BESIDE,
    DECK,
    FILLED,
    GROUND,
    MEASURED,
    ROOFED,
    TUNNEL,
    DeckHeights,
    DeckLine,
    deck_lines,
    deck_profile,
    extend_decks,
    is_stairs,
    low_zone,
    open_roofs_on_decks,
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
    "max_grade_marked": 0.12,
    "max_grade_stairs": 0.8,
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


def test_extend_decks_follows_the_dsm_where_the_dem_dips() -> None:
    """Review on #18 (Hopetoun Street): the DEM dips under the abutment, so it never
    meets the deck within reach; the DSM shows the road ramping down to the ground."""
    line = shapely.LineString([(0, 0), (100, 0)])
    rec = _rec(linear_ranges([{"between": [0.3, 0.7], "value": 1}], None))
    parts = split_parts(rec)

    def dem(x: object, y: object) -> np.ndarray:  # ground 50 m; dips to 47 m by the deck
        xa = np.asarray(x, dtype=float)
        return np.where((xa > 8) & (xa < 92), 47.0, 50.0)

    def dsm(x: object, y: object) -> np.ndarray:  # the ramp: 50 m at x <= 8, 52 m at 30
        xa = np.asarray(x, dtype=float)
        up = np.clip((xa - 8) / 22, 0, 1) * 2.0
        down = np.clip((92 - xa) / 22, 0, 1) * 2.0
        return 50.0 + np.minimum(up, down)

    ends = lambda p: (52.0, 52.0, 5.0, 5.0)  # noqa: E731
    assert extend_decks(line, parts, ends, dem, BCFG)[1].extended_m == (0.0, 0.0)
    out = extend_decks(line, parts, ends, dem, BCFG, dsm=dsm)
    deck = out[1]
    # The first on-ground point with a ramp no steeper than 8%: x = 5 (2 m over 25 m).
    assert deck.line.coords[0][0] == pytest.approx(5) and deck.extended_m[0] == 25.0
    assert deck.line.coords[-1][0] == pytest.approx(95)


def test_rail_tunnel_flags_come_from_rail_flags() -> None:
    """Review on #22: Overture puts a railway's is_tunnel in rail_flags (the City Rail
    Link, levels -2 and -3, was draped on the surface)."""
    from three_dgeo_tiles.features.stage import map_segment

    rec = {
        "id": "18a89c79", "subtype": "rail", "class": "standard_gauge",
        "geometry": shapely.LineString([(0, 0), (100, 0)]),
        "level_rules": [{"between": [0.0, 0.925], "value": -2},
                        {"between": [0.925, 1.0], "value": -3}],
        "road_flags": None,
        "rail_flags": [{"between": None, "values": ["is_passenger", "is_tunnel"]}],
    }  # fmt: skip
    row = map_segment(rec, "2026-11-18.0")
    assert row["is_tunnel"] is True
    ranges = json.loads(row["linear_ranges"])
    assert all("is_tunnel" in r["flags"] for r in ranges)
    parts = split_parts({**row, "geometry": rec["geometry"]})
    assert {p.kind for p in parts} == {TUNNEL}


ROAD = DeckLine(shapely.LineString([(0, 0), (100, 0)]), 8.0, 1)
PATH = DeckLine(shapely.LineString([(0, 5), (100, 5)]), 2.0, 1)


def _heights(decks: list[DeckLine], roofs: list[shapely.Geometry]) -> DeckHeights:
    """A deck rising from 30 m to 34 m over ground at 0 m, with roofs 3 m above it."""

    def deck(x: np.ndarray) -> np.ndarray:
        return 30.0 + 0.04 * np.asarray(x)

    def dsm(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        z = deck(x)
        for r in roofs:
            z = np.where(shapely.contains_xy(r, x, y), deck(x) + 3.0, z)
        return z

    def dem(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.zeros(len(np.asarray(x)))

    return DeckHeights(decks, roofs, dsm, dem, BCFG, 2.0)


def test_a_roofed_footpath_takes_the_height_of_the_road_beside_it() -> None:
    """Grafton Bridge: the whole footpath is under a shelter, so the DSM is its roof."""
    h = _heights([ROAD, PATH], [shapely.box(-1, 4, 101, 6)])
    plain = deck_profile(PATH.line, PATH.width_m, h.dsm, h.dem, BCFG)
    assert np.allclose(plain.z, 33.0 + 0.04 * plain.stations, atol=0.1)  # the fault
    prof, how = h.profile(PATH)
    assert how == BESIDE
    # the smoothing moves the ends of a sloping deck by up to 0.12 m
    assert np.allclose(prof.z, 30.0 + 0.04 * prof.stations, atol=0.15)
    assert np.allclose(prof.z[4:-4], 30.0 + 0.04 * prof.stations[4:-4], atol=1e-6)


def test_a_roof_over_part_of_a_lone_deck_is_filled_in() -> None:
    h = _heights([PATH], [shapely.box(30, 4, 60, 6)])
    prof, how = h.profile(PATH)
    assert how == FILLED
    assert np.allclose(prof.z, 30.0 + 0.04 * prof.stations, atol=0.1)


def test_a_roof_without_surface_values_and_no_deck_beside_it_is_bridged() -> None:
    """The DSM itself has no value under the roof: the gap is interpolated."""
    roof = shapely.box(30, 4, 60, 6)
    h = _heights([PATH], [roof])
    with_roof = h.dsm
    h.dsm = lambda x, y: np.where(shapely.contains_xy(roof, x, y), np.nan, with_roof(x, y))
    prof, how = h.profile(PATH)
    assert how == FILLED
    assert np.isfinite(prof.z).all()
    under = (prof.stations > 30) & (prof.stations < 60)
    assert under.sum() > 10
    assert np.allclose(prof.z[under], 30.0 + 0.04 * prof.stations[under], atol=0.1)


def test_a_roofed_deck_with_nothing_to_go_by_stays_as_measured() -> None:
    roof = shapely.box(-1, 4, 101, 6)
    level_2 = DeckLine(ROAD.line, ROAD.width_m, 2)  # another bridge, not this one
    far = DeckLine(shapely.LineString([(0, 30), (100, 30)]), 8.0, 1)
    short = DeckLine(shapely.LineString([(0, 0), (20, 0)]), 8.0, 1)  # not along it
    crossing = DeckLine(shapely.LineString([(50, -50), (50, 50)]), 8.0, 1)
    for others in ([], [level_2], [far], [short], [crossing]):
        h = _heights([*others, PATH], [roof])
        prof, how = h.profile(PATH)
        assert how == ROOFED
        assert np.array_equal(prof.z, deck_profile(PATH.line, 2.0, h.dsm, h.dem, BCFG).z)


def test_a_deck_without_a_roof_is_exactly_the_plain_profile() -> None:
    roof = shapely.box(-1, 4, 101, 6)
    for h in (_heights([ROAD, PATH], [roof]), _heights([ROAD, PATH], [])):
        prof, how = h.profile(ROAD)  # the shelter beside the road does not touch it
        assert how == MEASURED
        assert np.array_equal(prof.z, deck_profile(ROAD.line, 8.0, h.dsm, h.dem, BCFG).z)


def test_open_roofs_on_decks_goes_by_class_level_and_share() -> None:
    on, half = shapely.box(20, 4, 60, 6), shapely.box(20, 4, 60, 14)
    found = open_roofs_on_decks(
        [
            ("a", "roof", 1, on),
            ("b", None, 1, on),  # a building may have walls
            ("c", "shelter", 0, on),  # on the ground, under the bridge
            ("d", "carport", 2, half),
        ],
        [ROAD, PATH],
        0.8,
        2.0,
    )
    assert found == {"a": [0, 1]}
    assert open_roofs_on_decks([("a", "roof", 1, on)], [], 0.8, 2.0) == {}


def test_stairs_keep_their_slope() -> None:
    """The stairs of Onslow Footbridge at Auckland rise 5.6 m over 14 m (register row 70).
    With a road's limit they lay on the ground."""
    line = shapely.LineString([(0, 0), (14, 0)])

    def dsm(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.asarray(0.5 + 0.36 * np.asarray(x))

    def dem(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.zeros(len(np.atleast_1d(x)))

    road = deck_profile(line, 2.0, dsm, dem, BCFG)
    stairs = deck_profile(line, 2.0, dsm, dem, BCFG, stairs=True)
    assert road.max_height_m < 2.0
    assert stairs.max_height_m > 4.5 and stairs.grade_clipped_share == 0.0
    old = {k: v for k, v in BCFG.items() if k != "max_grade_stairs"}  # a config without the key
    assert deck_profile(line, 2.0, dsm, dem, old, stairs=True).to_json() == road.to_json()


@pytest.mark.parametrize(
    ("cls", "bridge", "stairs"),
    [
        ("steps", True, True),
        ("steps", False, False),  # inside a building at Auckland: up to its roof
        ("steps", None, False),
        ("footway", True, False),
        ("path", True, False),
        (None, True, False),
    ],
)
def test_only_stairs_on_a_bridge_are_steeper_than_a_road(
    cls: str | None, bridge: bool | None, stairs: bool
) -> None:
    """The same slope mapped as a footway ramp keeps the limit of 8%. Overture carries no
    ``step_count``, so the class is all there is to tell stairs by."""
    line = shapely.LineString([(0, 0), (14, 0)])
    rec = {"class": cls, "geometry": line, "level": 1, "is_bridge": bridge, "level_rules": None}
    deck = deck_lines([rec], {}, 2.0)[0]
    heights = DeckHeights(
        [deck],
        [],
        lambda x, y: 0.5 + 0.36 * np.asarray(x),
        lambda x, y: np.zeros(len(x)),
        BCFG,
        0.5,
    )
    prof, _ = heights.profile(deck)
    slope = np.abs(np.diff(prof.z) / np.diff(prof.stations)).max()
    assert is_stairs(rec) is stairs and deck.stairs is stairs
    assert slope > 0.3 if stairs else slope <= 0.08 + 1e-9
