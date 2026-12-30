# SPDX-License-Identifier: AGPL-3.0-or-later
"""Recorded species (ADR 0151 step 2; ADR 0091 §2): tree points matched to trees."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from three_dgeo_tiles.vegetation import recorded
from three_dgeo_tiles.vegetation import stage as vs


def _pts(xy: list[tuple[float, float]], names: list[str] | None = None) -> recorded.Points:
    return recorded.Points(
        x=np.array([p[0] for p in xy], float),
        y=np.array([p[1] for p in xy], float),
        ids=[f"s:{i}" for i in range(len(xy))],
        names=names or ["Quercus robur"] * len(xy),
        read={"s": {"points": len(xy), "no_name": 0}},
    )


def test_matching_is_one_to_one_greedy_by_distance() -> None:
    # two trees 3 m apart, two points: the point between them goes to the nearer tree
    pts = _pts([(1.0, 0.0), (3.4, 0.0)])
    m = recorded.match([0.0, 3.0], [0.0, 0.0], [2.0, 2.0], ["tree:a", "tree:b"], pts)
    assert m == {0: 0, 1: 1}
    # one point, two trees within reach: only the nearer gets it
    m = recorded.match([0.0, 3.0], [0.0, 0.0], [2.0, 2.0], ["tree:a", "tree:b"], _pts([(1.0, 0)]))
    assert m == {0: 0}


def test_reach_is_the_crown_radius_but_at_least_1_5_m() -> None:
    pts = _pts([(1.4, 0.0)])
    assert recorded.match([0.0], [0.0], [0.5], ["tree:a"], pts) == {0: 0}
    assert recorded.match([0.0], [0.0], [0.5], ["tree:a"], _pts([(1.6, 0.0)])) == {}
    assert recorded.match([0.0], [0.0], [3.0], ["tree:a"], _pts([(2.9, 0.0)])) == {0: 0}


def test_ties_go_to_the_first_feature_id_and_points_add_no_trees() -> None:
    pts = _pts([(0.0, 0.0), (50.0, 50.0)])  # one point between two trees; one far away
    m = recorded.match([-1.0, 1.0], [0.0, 0.0], [2.0, 2.0], ["tree:b", "tree:a"], pts)
    assert m == {1: 0}  # tree:a before tree:b at the same distance
    assert recorded.match([], [], [], [], pts) == {}


def test_osm_and_user_points_are_read_and_unnamed_ones_counted(tmp_path: Path) -> None:
    osm = tmp_path / "trees.json"
    osm.write_text(json.dumps({"kind": "trees", "elements": [
        {"type": "n", "id": 7, "version": 1, "lon": 172.65, "lat": -43.38,
         "tags": {"natural": "tree", "genus": "Pinus"}},
        {"type": "n", "id": 5, "version": 1, "lon": 172.651, "lat": -43.381,
         "tags": {"natural": "tree", "species": "Quercus robur", "genus": "Quercus"}},
    ]}))  # fmt: skip
    user = tmp_path / "inventory.geojson"
    user.write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"species": "Platanus x acerifolia"},
         "geometry": {"type": "Point", "coordinates": [172.652, -43.382]}},
        {"type": "Feature", "properties": {"species": None, "genus": ""},
         "geometry": {"type": "Point", "coordinates": [172.653, -43.383]}},
    ]}))  # fmt: skip
    entries = [
        SimpleNamespace(source_id="user.trees", adapter="local_file", path=user),
        SimpleNamespace(source_id="osm.trees", adapter="overpass", path=osm),
    ]
    pts = recorded.load(entries, lambda e: [e.path], "EPSG:2193")
    assert pts.read == {"osm.trees": {"points": 2, "no_name": 0},
                        "user.trees": {"points": 2, "no_name": 1}}  # fmt: skip
    assert pts.ids == ["osm.trees:n5", "osm.trees:n7", "user.trees:0"]
    assert pts.names == ["Quercus robur", "Pinus", "Platanus x acerifolia"]
    # each point keeps its source, for the matched tree's licence_refs (ADR 0151 §9)
    assert pts.sources == ["osm.trees", "osm.trees", "user.trees"]
    assert 1.5e6 < pts.x[0] < 1.6e6 and 5.1e6 < pts.y[0] < 5.2e6  # NZTM


def test_a_recorded_name_sets_the_taxon_and_qa_reports_the_match() -> None:
    got = vs._recorded_of("Quercus robur")
    assert got is not None and got.resolution.archetype
    assert vs._recorded_of("Notagenus imaginarius") is None
    pts = _pts([(0, 0), (5, 0), (9, 0)], ["Quercus robur", "Notagenus imaginarius", "Pinus"])
    qa = vs.recorded_qa(
        pts, {0: 0, 1: 1}, {"resolved": 1, "unresolved": {"Notagenus imaginarius": 1}}
    )
    assert qa["named_points"] == 3 and qa["matched"] == 2 and qa["points_matched_share"] == 0.6667
    assert qa["resolved"] == 1 and qa["unresolved_names"] == {"Notagenus imaginarius": 1}
    assert vs.recorded_qa(recorded.Points(np.zeros(0), np.zeros(0), [], []), {}, {}) == {}
    out = vs.land_qa(True, None, {"recorded": 1, "generic": 1}, {}, {}, qa)["species_from_land"]
    assert out["skipped"] == vs.NO_LAND_MAP and out["recorded"] == qa
    assert out["trees"] == {"generic": 1, "recorded": 1}


def test_vegetation_reads_tree_points_from_the_lock() -> None:
    assert "tree_points" in vs.VegetationStage.lock_roles


def test_a_locked_tree_points_entry_counts_only_with_the_switch_on() -> None:
    from three_dgeo_tiles.pipeline import runner

    st = vs.VegetationStage()
    off = SimpleNamespace(config={"vegetation": {}})
    on = SimpleNamespace(config={"vegetation": {"species_from_land": True}})
    assert runner._lock_roles(st, off) == ()  # type: ignore[arg-type]
    assert runner._lock_roles(st, on) == ("tree_points",)  # type: ignore[arg-type]


def test_switch_off_a_lock_with_tree_points_fingerprints_as_one_without() -> None:
    from three_dgeo_tiles.pipeline import runner
    from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

    def entry(source_id: str, role: str) -> LockEntry:
        return LockEntry(
            source_id=source_id, adapter="overpass", role=role, version={"date": "x"},
            licence="ODbL-1.0", attribution="a", retrieved_at="2026-01-01T00:00:00Z",
            assets=[LockedAsset(id="trees", sha256="0" * 64)],
        )  # fmt: skip

    lidar = entry("x.lidar", "lidar")
    without = [lidar]
    with_trees = [lidar, entry("osm.trees", "tree_points")]
    st = vs.VegetationStage()

    def lock_part(entries: list[LockEntry], on: bool) -> list[dict]:
        ctx = SimpleNamespace(
            lock=SimpleNamespace(entries=entries),
            config={"vegetation": {"species_from_land": on}},
        )
        return runner._lock_inputs(ctx, runner._lock_roles(st, ctx))  # type: ignore[arg-type]

    assert lock_part(with_trees, False) == lock_part(without, False) == []
    assert lock_part(with_trees, True) != lock_part(without, True)
