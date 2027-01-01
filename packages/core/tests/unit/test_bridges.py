# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bridge decks (ADR 0020): linear ranges, part splitting, deck profile and skirt."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.features.overture import linear_ranges
from three_dgeo_tiles.surfaces import triangulate
from three_dgeo_tiles.transport.bridges import (
    BESIDE,
    CROSSINGS_KEY,
    DECK,
    FILLED,
    GROUND,
    MEASURED,
    ROOFED,
    TUNNEL,
    DeckHeights,
    DeckLine,
    DeckProbe,
    deck_lines,
    deck_profile,
    extend_decks,
    is_stairs,
    low_zone,
    mark_crossings,
    measured_decks,
    open_roofs_on_decks,
    profile_sampler,
    range_kind,
    reachable,
    skirt,
    split_parts,
)
from three_dgeo_tiles.transport.stage import crossing_qa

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


CROSSING = {
    "max_length_m": 20.0,
    "end_clearance_m": 0.5,
    "end_reach_m": 8.0,
    "building_clear_m": 2.0,
}
TCFG = {"skip_subtypes": ["water"], "bridges": {**BCFG, "crossing": CROSSING}}


def _creek(length: float = 10.0, **kw: object) -> list[dict[str, object]]:
    """A path from x = 0 to 100 with a bridge of ``length`` from x = 40."""
    a, b = 0.4, 0.4 + length / 100
    ranges = [
        {"from": 0.0, "to": a, "level": 0, "flags": []},
        {"from": a, "to": b, "level": 1, "flags": ["is_bridge"]},
        {"from": b, "to": 1.0, "level": 0, "flags": []},
    ]
    return [{"feature_id": "p", "subtype": "road", "class": "footway", **_rec(ranges), **kw}]


def _crossings(
    recs: list[dict[str, object]], outlines: list[shapely.Polygon] | None = None
) -> list[bool]:
    marked = mark_crossings(recs, TCFG, outlines or [])
    return [p.crossing for r in marked for p in split_parts(r) if p.kind == DECK]


def _bank(x: object, y: object) -> np.ndarray:
    """A 2 m deep creek between x = 41 and 49, banks at 10 m."""
    v = np.asarray(x, dtype=np.float64)
    return np.where((v > 41) & (v < 49), 8.0, 10.0)


def _trees(x: object, y: object) -> np.ndarray:
    return np.full(len(np.asarray(x)), 17.0)


def test_a_short_bridge_from_ground_to_ground_is_a_crossing() -> None:
    assert _crossings(_creek()) == [True]
    assert _crossings(_creek(19.9)) == [True]
    assert _crossings(_creek(21.0)) == [False]  # long enough for a real ramp
    assert _crossings(_creek(**{"class": "steps", "is_bridge": True})) == [False]
    assert _crossings(_creek(subtype="rail")) == [False]
    # an end in the air: no road part there
    ranges = [{"from": 0.0, "to": 0.1, "level": 1, "flags": ["is_bridge"]}]
    lone = [{**_creek()[0], "linear_ranges": json.dumps(ranges)}]
    assert _crossings(lone) == [False]
    # the ends of a bridge mapped in two pieces meet the other piece
    ranges = [
        {"from": 0.0, "to": 0.4, "level": 0, "flags": []},
        {"from": 0.4, "to": 0.5, "level": 1, "flags": ["is_bridge"]},
    ]
    second = {
        "feature_id": "q", "subtype": "road", "class": "footway",
        "geometry": shapely.LineString([(50, 0), (90, 0)]),
        "linear_ranges": json.dumps([
            {"from": 0.0, "to": 0.25, "level": 1, "flags": ["is_bridge"]},
            {"from": 0.25, "to": 1.0, "level": 0, "flags": []},
        ]),
    }  # fmt: skip
    assert _crossings([{**_creek()[0], "linear_ranges": json.dumps(ranges)}, second]) == [False] * 2


def test_a_bridge_that_ends_at_a_building_is_not_a_crossing() -> None:
    assert _crossings(_creek(), [shapely.box(51.5, -5, 60, 5)]) == [False]
    assert _crossings(_creek(), [shapely.box(53, -5, 60, 5)]) == [True]
    # inside the building over most of its length: the passage under it
    assert _crossings(_creek(), [shapely.box(39, -5, 49.5, 5)]) == [True]


def test_mark_crossings_leaves_the_records_alone() -> None:
    recs = _creek()
    before = dict(recs[0])
    assert mark_crossings(recs, {**TCFG, "bridges": BCFG}, []) == recs  # no such setting
    mark_crossings(recs, TCFG, [])
    assert recs[0] == before


def test_a_mark_survives_other_containers_and_rounding() -> None:
    rec = mark_crossings(_creek(), TCFG, [])[0]
    (start,) = rec[CROSSINGS_KEY]
    for marks in ([start], np.array([start]), (start + 1e-12,)):
        parts = split_parts({**rec, CROSSINGS_KEY: marks})
        assert [p.crossing for p in parts if p.kind == DECK] == [True]
    for marks in (None, float("nan"), (), (start + 0.01,)):
        assert not any(p.crossing for p in split_parts({**rec, CROSSINGS_KEY: marks}))


def test_a_crossing_stays_out_of_the_trees() -> None:
    line = shapely.LineString([(40, 0), (50, 0)])
    cfg = TCFG["bridges"]
    without = deck_profile(line, 2.0, _trees, _bank, cfg)
    assert without.z.min() == pytest.approx(17.0)
    assert without.lowered_m == 0.0
    p = deck_profile(line, 2.0, _trees, _bank, cfg, crossing=True)
    assert (p.z[0], p.z[-1]) == (10.0, 10.0)  # joined to the road
    mid = np.interp(5.0, p.stations, p.z)
    assert 10.5 < mid <= 10.5 + 0.08 * 5.0 + 1e-9  # over the creek, not in it
    assert p.lowered_m == pytest.approx(7.0)
    # a setting without the rule: as before
    old = deck_profile(line, 2.0, _trees, _bank, BCFG, crossing=True)
    np.testing.assert_array_equal(old.z, without.z)


def test_a_crossing_is_never_raised() -> None:
    line = shapely.LineString([(40, 0), (50, 0)])

    def low(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 10.1)

    cfg = TCFG["bridges"]
    plain = deck_profile(line, 2.0, low, _bank, cfg)
    p = deck_profile(line, 2.0, low, _bank, cfg, crossing=True)
    np.testing.assert_array_equal(p.z, plain.z)
    assert p.lowered_m == 0.0


def test_a_crossing_that_starts_on_the_slope_looks_past_its_end() -> None:
    """The mapped ends lie 1.5 m down the bank; the road is at 10 m from 4 m past them."""

    def slope(x: object, y: object) -> np.ndarray:
        d = np.maximum(40 - np.asarray(x, dtype=np.float64), np.asarray(x) - 50)
        return np.clip(8.5 + d * 1.5 / 4, 8.0, 10.0)

    line = shapely.LineString([(40, 0), (50, 0)])
    cfg = TCFG["bridges"]
    p = deck_profile(line, 2.0, _trees, slope, cfg, crossing=True)
    assert p.z[0] == pytest.approx(10.5)
    heights = DeckHeights([], [], _trees, slope, cfg, 2.0)
    rec = mark_crossings(_creek(), TCFG, [])[0]
    parts = heights.extended(rec["geometry"], split_parts(rec), 2.0)
    deck = next(q for q in parts if q.kind == DECK)
    assert deck.crossing and deck.extended_m[0] > 0  # moved up the bank to the road
    # without the rule the ends are in the treetops, and stay there
    assert heights.profile(DeckLine(deck.line, 2.0))[0].z[0] == pytest.approx(17.0)
    end = heights.profile(DeckLine(deck.line, 2.0, crossing=True))[0]
    assert end.end_step_m[0] == 0.0


def test_a_crossing_that_the_survey_marks_is_measured(tmp_path: Path) -> None:
    line = shapely.LineString([(10, 10), (20, 10)])
    marks = np.full((2, 20, 30), 12.0, dtype=np.float32)
    files = []
    for name, bands in (("dsm", np.full((1, 20, 30), 17.0, dtype=np.float32)), ("deck", marks)):
        path = tmp_path / f"{name}.tif"
        with rasterio.open(
            path, "w", driver="GTiff", width=30, height=20, count=len(bands), dtype="float32",
            transform=from_origin(0, 20, 1, 1), nodata=-9999.0,
        ) as ds:  # fmt: skip
            ds.write(bands)
        files.append(str(path))

    def flat(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 10.0)

    probe = DeckProbe(files, (0, 0, 30, 20))
    p = deck_profile(line, 2.0, probe, flat, TCFG["bridges"], crossing=True)
    assert p.z[2] == pytest.approx(12.0)
    assert p.lowered_m == 0.0


def test_short_stairs_that_the_survey_marks_keep_their_whole_climb(tmp_path: Path) -> None:
    """The stairs ``a958c01d`` at Basel climb 3.5 m over 5 m to a footbridge. The median over
    five stations made them almost level (register row 79)."""
    line = shapely.LineString([(10, 10), (15, 10)])
    x = np.arange(30) + 0.5
    climb = np.broadcast_to(20.0 + 0.7 * np.clip(x - 10, 0, 5), (20, 30)).astype(np.float32)
    marks = np.stack([climb, climb])

    def write(name: str, bands: np.ndarray) -> str:
        path = tmp_path / f"{name}.tif"
        with rasterio.open(
            path, "w", driver="GTiff", width=30, height=20, count=len(bands), dtype="float32",
            transform=from_origin(0, 20, 1, 1), nodata=-9999.0,
        ) as ds:  # fmt: skip
            ds.write(bands)
        return str(path)

    def flat(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 10.0)

    def heights(deck: np.ndarray, grade: float = 0.8) -> np.ndarray:
        probe = DeckProbe([write("dsm", climb[None]), write("deck", deck)], (0, 0, 30, 20))
        cfg = {**TCFG["bridges"], "max_grade_stairs": grade}
        return deck_profile(line, 2.0, probe, flat, cfg, stairs=True).z

    z = heights(marks)
    assert z[-1] - z[0] > 2.7
    # without marks the surface model may hold a tree or a railing: smoothed as before
    bare = heights(np.full_like(marks, -9999.0))
    assert bare[-1] - bare[0] < 1.5
    # the ground beside the marks is not the stairs, and must not pull them down
    beside = marks.copy()
    beside[0, :, :12] = -9999.0
    beside[1, :, :12] = 10.0
    z = heights(beside)
    assert z.min() > 21.0 and z[-1] > 23.0


def test_stairs_without_a_usable_mark_are_still_smoothed(tmp_path: Path) -> None:
    """Marks over half of the stairs, but none with a height: the rest is no better than the
    surface model, so a railing of 1.5 m in it must not become a step."""
    marked = np.full((20, 30), -9999.0, dtype=np.float32)
    marked[:, :16] = 20.0
    surface = np.full((20, 30), -9999.0, dtype=np.float32)
    surface[:, 16:] = 20.0
    surface[:, 21] = 21.5
    files = []
    for name, bands in (("dsm", surface[None]), ("deck", np.stack([marked, surface]))):
        files.append(str(tmp_path / f"{name}.tif"))
        with rasterio.open(
            files[-1], "w", driver="GTiff", width=30, height=20, count=len(bands),
            dtype="float32", transform=from_origin(0, 20, 1, 1), nodata=-9999.0,
        ) as ds:  # fmt: skip
            ds.write(bands)

    def flat(x: object, y: object) -> np.ndarray:
        return np.full(len(np.asarray(x)), 10.0)

    line = shapely.LineString([(5, 10), (25, 10)])
    probe = DeckProbe(files, (0, 0, 30, 20))
    p = deck_profile(line, 2.0, probe, flat, TCFG["bridges"], stairs=True)
    assert p.z == pytest.approx(20.0)


def test_reachable_keeps_the_marks_and_what_the_stairs_can_reach() -> None:
    st = np.arange(5) * 2.0
    z = np.array([3.0, np.nan, 5.0, 6.0, 14.0])
    marked = np.array([False, False, True, True, False])
    assert reachable(st, z, marked, 0.8).tolist() == [True, False, True, True, False]


def test_every_stage_measures_a_crossing_alike() -> None:
    """``measured_decks`` (fences and street furniture) and :class:`DeckHeights` (roads)
    agree, and the choice does not depend on which records are near."""
    recs = mark_crossings(_creek(), TCFG, [])
    decks = measured_decks(recs, lambda r: 2.0, [], _trees, _bank, TCFG["bridges"])
    assert len(decks) == 1 and decks[0][0].crossing
    assert decks[0][1].max_height_m < 3.0  # over the creek bed; 9 m in the trees
    assert deck_lines(recs, {}, 2.0)[0].crossing


def test_crossing_qa_lists_what_was_lowered() -> None:
    qa = crossing_qa({"b#0": 4.0, "a#0": 2.0, "c#0": 0.0})
    assert qa == {
        "decks": 3,
        "lowered": 2,
        "lowered_max_m": 4.0,
        "lowered_median_m": 3.0,
        "lowered_m": {"a#0": 2.0, "b#0": 4.0},
    }
    assert crossing_qa({})["lowered_max_m"] == 0.0
