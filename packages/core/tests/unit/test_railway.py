# SPDX-License-Identifier: AGPL-3.0-or-later
"""Railway: rail IDs, profile, sleepers and the two rails (ADR 0024)."""

from __future__ import annotations

import numpy as np
import shapely

from three_dgeo_tiles.features.stage import map_segment
from three_dgeo_tiles.surfaces import triangulate
from three_dgeo_tiles.transport.rail import (
    deck_profile_from_rail,
    on_surface,
    profile_sampler,
    profile_stats,
    rail_profile,
    rail_strips,
    running_median,
    sleepers,
    span_dips,
    upper_envelope,
)

CFG = {
    "rail": {
        "gauge_m": {"narrow_gauge": 1.067, "default": 1.435},
        "rail_width_m": 0.15,
        "rail_height_m": 0.14,
        "sleeper": {"spacing_m": 0.7, "width_m": 0.25, "height_m": 0.07,
                    "length_m": {"narrow_gauge": 2.1, "default": 2.6}},
        "profile": {"station_m": 2.0, "median_window": 11, "span_m": 120.0, "dip_m": 0.25,
                    "max_grade": 0.01},
    }
}  # fmt: skip


def test_rail_segments_get_rail_ids() -> None:
    rec = {"id": "abc", "subtype": "rail", "class": "standard_gauge"}
    assert map_segment(rec, "r")["feature_id"] == "rail:overture:abc"
    assert map_segment(rec, "r")["feature_type"] == "rail"
    road = {"id": "def", "subtype": "road", "class": "residential"}
    assert map_segment(road, "r")["feature_id"] == "road:overture:def"


def test_two_rails_at_gauge() -> None:
    line = shapely.LineString([(0, 0), (100, 0)])
    strips = rail_strips(line, {"class": "standard_gauge"}, CFG)
    assert len(getattr(strips, "geoms", [strips])) == 2
    assert np.isclose(strips.area, 2 * 0.15 * 100)
    ys = sorted(g.centroid.y for g in strips.geoms)
    assert np.allclose(ys, [-0.7175, 0.7175])
    narrow = rail_strips(line, {"class": "narrow_gauge"}, CFG)
    assert np.isclose(narrow.bounds[3], 1.067 / 2 + 0.075)


def test_sleepers_across_the_track() -> None:
    line = shapely.LineString([(0, 0), (70, 0)])
    sl = sleepers(line, {"class": "narrow_gauge"}, CFG)
    assert len(sl.geoms) == 100
    assert np.allclose([g.area for g in sl.geoms], 2.1 * 0.25)
    minx, miny, maxx, maxy = sl.geoms[0].bounds
    assert np.isclose(maxy - miny, 2.1) and np.isclose(maxx - minx, 0.25)
    xs = np.array([g.centroid.x for g in sl.geoms])
    assert np.allclose(np.diff(xs), 0.7)
    assert not shapely.union_all(list(sl.geoms)).area < sl.area - 1e-6  # no overlaps
    # on a bend, sleepers stay perpendicular to the local direction
    bend = shapely.LineString([(0, 0), (0, 30)])
    g = sleepers(bend, {}, CFG).geoms[5]
    minx, miny, maxx, maxy = g.bounds
    assert np.isclose(maxx - minx, 2.6) and np.isclose(maxy - miny, 0.25)


def test_on_surface_follows_the_bed() -> None:
    bed = shapely.LineString([(0, 0), (20, 0)]).buffer(1.8, cap_style="flat")
    surf = triangulate(bed, segment_m=2.0, steiner_m=3.0)
    xyz = np.column_stack([surf.xy, 5.0 + 0.1 * surf.xy[:, 0]])  # a 10% grade
    strips = rail_strips(shapely.LineString([(0, 0), (20, 0)]), {"class": "x"}, CFG)
    rxyz, rtris = on_surface(strips, xyz, surf.tris, 0.14)
    assert len(rtris)
    used = rxyz[np.unique(rtris)]
    assert np.allclose(used[:, 2], 5.0 + 0.1 * used[:, 0] + 0.14, atol=1e-6)


def test_upper_envelope_limits_grade_and_stays_above() -> None:
    st = np.arange(0.0, 200.0, 2.0)
    z = np.where(np.isclose(st, 100.0), 8.0, 6.0)  # a 2 m hump
    env = upper_envelope(st, z, 0.01)
    assert np.all(env >= z - 1e-12)
    assert np.max(np.abs(np.diff(env) / np.diff(st))) <= 0.01 + 1e-12


def test_span_dips_is_straight_between_the_banks() -> None:
    z = 10.0 + 0.005 * np.arange(0.0, 400.0, 2.0)
    river = z.copy()
    river[80:110] -= 5.0
    out = span_dips(river, 61, 0.25)
    assert np.allclose(out, z)
    assert np.allclose(span_dips(z, 61, 0.25), z)  # a steady grade is untouched
    assert np.allclose(running_median(z, 11), z)


def _dem(fn):  # type: ignore[no-untyped-def]
    return lambda x, y: fn(np.asarray(x, dtype=float), np.asarray(y, dtype=float))


def test_rail_profile_spans_dips_and_keeps_a_gentle_grade() -> None:
    # Embankment rising at 0.5 %, a 60 m river 5 m down, and an underpass 3 m down.
    def ground(x, y):  # type: ignore[no-untyped-def]
        z = 10.0 + 0.005 * x
        z = np.where((x > 300) & (x < 360), z - 5.0, z)
        z = np.where((x > 600) & (x < 610), z - 3.0, z)
        z = np.where(np.isclose(x, 500.0, atol=1.0), z + 4.0, z)  # one spike
        return z

    line = shapely.LineString([(0, 0), (1000, 0)])
    parts = rail_profile(line, 3.6, _dem(ground), CFG["rail"]["profile"])
    assert len(parts) == 1
    st, z = np.asarray(parts[0]["stations"]), np.asarray(parts[0]["z"])
    assert np.allclose(z, 10.0 + 0.005 * st, atol=0.02)  # dips spanned, spike removed
    stats = profile_stats(parts)
    assert stats["max_grade"] <= 0.01 + 1e-6
    assert stats["max_above_ground_m"] >= 4.9
    f = profile_sampler(parts, 0.15)
    assert np.allclose(f(np.array([330.0]), np.array([1.0])), 10.0 + 0.005 * 330 - 0.15, atol=0.03)
    deck = deck_profile_from_rail(
        shapely.LineString([(300, 0), (360, 0)]), parts, _dem(ground), 2.0
    )
    assert deck.source == "rail_profile"
    assert np.allclose(deck.z, 10.0 + 0.005 * (300 + deck.stations), atol=0.02)
    assert np.all((deck.z - deck.ground)[1:-1] > 4.9)  # the ends stand on the banks
