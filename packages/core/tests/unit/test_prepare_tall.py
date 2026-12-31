# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tops of tall buildings that a survey marks as noise (register row 68)."""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pdal
import pytest
import shapely

from three_dgeo_tiles.prepare.lidar import _Stats
from three_dgeo_tiles.prepare.tall import building_tops, joined, restore_tops

RULE = {"from_classes": [7, 18], "cell_m": 1.5, "over_m": 3.0, "min_points": 50}
RC = {"from_classes": [1, 6], "to_class": 6, "hag_min_m": 2.0, "noise_tops": RULE}


def _tower(x0: float, height: float, cut: float) -> tuple[np.ndarray, np.ndarray]:
    """A 20 m square tower: one wall and a roof each metre; noise above ``cut``."""
    u = np.arange(0.5, 20.0)
    z = np.arange(3.0, height)
    wall = np.array([(x0 + a, 0.5, c) for a in u for c in z])
    roof = np.array([(x0 + a, b, height) for a in u for b in u])
    xyz = np.vstack([wall, roof])
    return xyz, xyz[:, 2] > cut


def test_a_gap_separates_noise_from_the_building() -> None:
    column = np.array([(0.0, 0.0, z) for z in (3.0, 4.0, 5.0, 6.0, 7.0, 20.0, 21.0)])
    noise = np.array([False, False, False, True, True, True, True])
    assert joined(column, noise, 1.5).tolist() == [False, False, False, True, True, False, False]


def test_nothing_to_join() -> None:
    xyz = np.zeros((3, 3))
    assert not joined(xyz, np.zeros(3, dtype=bool), 1.5).any()
    assert not joined(xyz, np.ones(3, dtype=bool), 1.5).any()


def test_the_top_of_a_tower_comes_back() -> None:
    xyz, noise = _tower(0.0, 97.0, 75.0)
    assert np.array_equal(building_tops(xyz, noise, RULE), noise)


def test_a_building_measured_to_its_top_is_left_alone() -> None:
    xyz, _ = _tower(0.0, 40.0, 40.0)
    noise = np.zeros(len(xyz), dtype=bool)
    noise[::7] = True  # noise points on the walls and the roof, not above them
    assert not building_tops(xyz, noise, RULE).any()


def test_a_few_points_over_a_roof_are_left_alone() -> None:
    xyz, noise = _tower(0.0, 20.0, 20.0)
    mast = np.array([(10.0, 10.0, z) for z in np.arange(21.0, 41.0)])
    noise = np.concatenate([noise, np.ones(len(mast), dtype=bool)])
    assert not building_tops(np.vstack([xyz, mast]), noise, RULE).any()


@pytest.fixture
def tile(tmp_path: Path) -> tuple[Path, str, np.ndarray]:
    """A cut-off tower, a house with noise far above it, and noise outside the outlines."""
    tower, top = _tower(100.0, 97.0, 75.0)
    house = np.array([(200 + a, b, 5.0) for a in range(10) for b in range(10)], dtype=float)
    far = house + np.array([0.0, 0.0, 1620.0])
    outside = tower[top] + np.array([300.0, 0.0, 0.0])
    xyz = np.vstack([tower, house, far, outside])
    pts = np.zeros(
        len(xyz),
        dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1"),
               ("HeightAboveGround", "f4")],
    )  # fmt: skip
    pts["X"], pts["Y"], pts["Z"] = xyz.T
    pts["HeightAboveGround"] = xyz[:, 2]
    pts["Classification"] = np.concatenate(
        [np.where(top, 18, 6), np.full(len(house), 6), np.full(len(far) + len(outside), 18)]
    )
    laz = tmp_path / "t.laz"
    writer = {"type": "writers.las", "filename": str(laz), "minor_version": 4,
              "dataformat_id": 6, "extra_dims": "HeightAboveGround=float32",
              "scale_x": 0.01, "scale_y": 0.01, "scale_z": 0.01}  # fmt: skip
    pdal.Pipeline(json.dumps([writer]), arrays=[pts]).execute()
    fp = tmp_path / "fp.fgb"
    gpd.GeoDataFrame(
        {"cls": [6, 6]},
        geometry=[shapely.box(99.5, -0.5, 120.5, 20.5), shapely.box(199.5, -0.5, 209.5, 9.5)],
        crs="EPSG:32612",
    ).to_file(fp, driver="FlatGeobuf", SPATIAL_INDEX="NO")
    return laz, str(fp), pts


def _read(laz: Path) -> np.ndarray:
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(laz)}]))
    p.execute()
    return p.arrays[0]


def test_restore_tops_changes_only_the_class(tile: tuple[Path, str, np.ndarray]) -> None:
    laz, fp, pts = tile
    before = _read(laz)
    was, outlines = restore_tops(laz, fp, RC)
    after = _read(laz)
    assert outlines == 1 and was is not None
    changed = before["Classification"] != after["Classification"]
    assert changed.sum() == len(was) == ((pts["Classification"] == 18) & (pts["X"] < 125)).sum()
    assert before["X"][changed].max() < 121 and before["Z"][changed].min() > 75
    for dim in before.dtype.names or ():
        if dim != "Classification":
            assert np.array_equal(before[dim], after[dim]), dim
    assert [p.name for p in laz.parent.glob("*.laz")] == ["t.laz"]


@pytest.mark.parametrize("off", ["no rule", "no outline"])
def test_restore_tops_leaves_the_file_alone(tile: tuple[Path, str, np.ndarray], off: str) -> None:
    laz, fp, _ = tile
    data = laz.read_bytes()
    rc = {**RC, "noise_tops": {}} if off == "no rule" else RC
    assert restore_tops(laz, "" if off == "no outline" else fp, rc) == (None, 0)
    assert laz.read_bytes() == data


def test_stats_move() -> None:
    s = _Stats("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))")
    s.h["after"].update([18, 18, 6])
    s.h["after_aoi"].update([18, 6])
    was = np.array(
        [(5.0, 5.0, 18), (50.0, 5.0, 18)],
        dtype=[("X", "f8"), ("Y", "f8"), ("Classification", "u1")],
    )
    s.move(was, 6)
    assert s.result()["after"] == {"6": 3} and s.result()["after_aoi"] == {"6": 2}
    assert s.changed == 2
