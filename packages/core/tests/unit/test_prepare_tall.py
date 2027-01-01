# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tops of tall buildings that a survey marks as noise (register row 68)."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np
import pdal
import pytest
import rasterio
import shapely

from three_dgeo_tiles.buildings.surface_check import surface_tops
from three_dgeo_tiles.prepare.dsm import lidar_dsm
from three_dgeo_tiles.prepare.stage import PrepareStage, _moved
from three_dgeo_tiles.prepare.tall import (
    SWAP,
    TopFinder,
    building_top,
    candidates,
    forget_swap,
    joined,
    restore_tops,
)

RULE = {"from_classes": [7, 18], "cell_m": 1.5, "over_m": 3.0, "min_points": 50,
        "min_share": 0.15, "min_cover": 0.1}  # fmt: skip
RC = {"from_classes": [1, 6], "to_class": 6, "hag_min_m": 2.0, "buffer_m": 0.5,
      "noise_tops": RULE}  # fmt: skip
AOI = shapely.box(0, 0, 110, 1000)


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
    assert np.array_equal(building_top(xyz, noise, 400.0, RULE), noise)


def test_a_building_measured_to_its_top_is_left_alone() -> None:
    xyz, _ = _tower(0.0, 40.0, 40.0)
    noise = np.zeros(len(xyz), dtype=bool)
    noise[::7] = True  # noise points on the walls and the roof, not above them
    assert not building_top(xyz, noise, 400.0, RULE).any()


def test_a_jib_or_a_reflection_is_no_top() -> None:
    """Few points against the building's own, though joined and over much of it."""
    xyz, noise = _tower(0.0, 20.0, 20.0)
    jib = np.array([(a / 2, a / 2, 21.0 + a / 4) for a in range(40)] * 2)
    all_noise = np.concatenate([noise, np.ones(len(jib), dtype=bool)])
    both = np.vstack([xyz, jib])
    assert joined(both, all_noise, 1.5).sum() > 50
    assert not building_top(both, all_noise, 400.0, RULE).any()


def test_a_wall_shared_with_a_tower_is_no_top() -> None:
    """Many points, but over a small part of the outline."""
    roof = np.array([(a, b, 9.0) for a in np.arange(0.5, 40.0) for b in np.arange(0.5, 40.0)])
    wall = np.array([(0.5, b, z) for b in np.arange(0.5, 40.0) for z in np.arange(9.0, 80.0)])
    noise = np.concatenate([np.zeros(len(roof), dtype=bool), wall[:, 2] > 40.0])
    xyz = np.vstack([roof, wall])
    assert joined(xyz, noise, 1.5).sum() > RULE["min_share"] * (~noise).sum()
    assert not building_top(xyz, noise, 1600.0, RULE).any()


def test_candidates_add_up_over_the_tiles() -> None:
    found = [{"0": [30, 25], "1": [30, 5], "2": [900, 3]}, {"0": [25, 20], "1": [10, 2]}]
    assert candidates(found, np.array([400.0, 400.0, 400.0]), RULE) == [0]


def _points() -> np.ndarray:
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
    return pts


OUTLINES = np.array([shapely.box(99.5, -0.5, 120.5, 20.5), shapely.box(199.5, -0.5, 209.5, 9.5)])


HOMES = shapely.buffer(OUTLINES, -0.5)


def _laz(path: Path, pts: np.ndarray) -> Path:
    writer = {"type": "writers.las", "filename": str(path), "minor_version": 4,
              "dataformat_id": 6, "extra_dims": "HeightAboveGround=float32",
              "scale_x": 0.01, "scale_y": 0.01, "scale_z": 0.01}  # fmt: skip
    pdal.Pipeline(json.dumps([writer]), arrays=[pts]).execute()
    return path


def _read(laz: Path) -> np.ndarray:
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(laz)}]))
    p.execute()
    return p.arrays[0]


def test_top_finder_names_the_tower_and_the_house_below_noise() -> None:
    f = TopFinder([4, 9], OUTLINES.tolist(), RC)
    pts = _points()
    for part in np.array_split(pts, 3):
        f.add(part)
    assert max(n[:, 0].max() for n in f.noise if len(n)) < 212  # those outside are not kept
    found = f.found()
    assert set(found) == {"4", "9"} and found["4"][1] == 400 and found["9"] == [100, 100]


def test_restore_tops_decides_over_all_tiles(tmp_path: Path) -> None:
    """A tower on a tile edge: 5 m of it in the second tile, too little to count alone."""
    pts = _points()
    west = pts["X"] < 115.0
    tiles = [_laz(tmp_path / "a.laz", pts[west]), _laz(tmp_path / "b.laz", pts[~west])]
    before = [_read(t) for t in tiles]
    got = restore_tops(tiles, OUTLINES, RC, AOI, HOMES)
    n = int(((pts["Classification"] == 18) & (pts["X"] < 125)).sum())
    assert got["outlines"] == [0] and got["points"] == {"18": n}
    assert got["tiles"] == ["a.laz", "b.laz"] and 0 < got["points_in_aoi"]["18"] < n
    changed = 0
    for old, tile in zip(before, tiles, strict=True):
        new = _read(tile)
        diff = old["Classification"] != new["Classification"]
        changed += int(diff.sum())
        assert old["X"][diff].max() < 121 and old["Z"][diff].min() > 75
        for dim in old.dtype.names or ():
            assert dim == "Classification" or np.array_equal(old[dim], new[dim]), dim
    assert changed == n
    forget_swap(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.laz", "b.laz"]


def test_a_low_building_beside_a_tower_gets_no_fin(tmp_path: Path) -> None:
    """251f6444 at Tucson, 10 m high: the margin of the tower beside it reached over its
    edge, and the wall's points there made a fin of 79 m."""
    tile = _laz(tmp_path / "a.laz", _points())
    shop = shapely.box(100.0, -20.0, 120.0, 0.6)  # the tower's south wall is at y = 0.5
    tower = shapely.box(100.0, 0.8, 120.0, 20.0)
    outline = np.array([tower.buffer(0.5)])
    assert outline[0].intersects(shapely.Point(110.0, 0.5)) and not shop.intersects(tower)
    got = restore_tops([tile], outline, RC, AOI, np.array([tower, shop]))
    a = _read(tile)
    roof = a["Classification"][(a["Y"] > 0.8) & (a["X"] < 121) & (a["Z"] > 75)]
    edge = a["Classification"][(a["Y"] < 0.8) & (a["X"] < 121) & (a["Z"] > 75)]
    assert got["outlines"] == [0] and (roof == 6).all() and (edge == 18).all()
    assert len(edge) > 100


def test_a_tower_inside_a_larger_footprint_keeps_its_top(tmp_path: Path) -> None:
    tile = _laz(tmp_path / "a.laz", _points())
    podium = shapely.box(80.0, -30.0, 140.0, 50.0)
    got = restore_tops([tile], OUTLINES[:1], RC, AOI, np.array([HOMES[0], podium]))
    a = _read(tile)
    inside = shapely.intersects_xy(HOMES[0], a["X"], a["Y"]) & (a["Z"] > 75)
    assert got["outlines"] == [0] and (a["Classification"][inside] == 6).all()


@pytest.mark.parametrize("done", [0, 1])
def test_a_killed_swap_is_finished(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, done: int
) -> None:
    """Killed before or after the first of two tiles: a new decision would see only the
    points in the other one, and leave the tower half restored."""
    pts = _points()
    west = pts["X"] < 115.0
    whole = tmp_path / "whole"
    whole.mkdir()
    parts = {"a.laz": pts[west], "b.laz": pts[~west]}
    want = restore_tops([_laz(whole / n, p) for n, p in parts.items()], OUTLINES, RC, AOI, HOMES)
    tiles = [_laz(tmp_path / n, p) for n, p in parts.items()]
    real, count = Path.replace, []

    def replace(self: Path, target: Path) -> Path:
        if target.suffix == ".laz":
            if len(count) == done:
                raise KeyboardInterrupt
            count.append(target)
        return real(self, target)

    with monkeypatch.context() as m:
        m.setattr(Path, "replace", replace)
        with pytest.raises(KeyboardInterrupt):
            restore_tops(tiles, OUTLINES, RC, AOI, HOMES)
    assert restore_tops(tiles, OUTLINES, RC, AOI, HOMES) == want
    for t in tiles:
        assert np.array_equal(_read(t), _read(whole / t.name))
    assert sorted(p.name for p in tmp_path.glob("*.*")) == ["a.laz", "b.laz", SWAP]


def test_a_failed_write_leaves_the_tiles(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tile = _laz(tmp_path / "a.laz", _points())
    data = tile.read_bytes()

    def fail(dest: Path, *_: object) -> None:
        dest.write_bytes(b"part")
        raise OSError("disk full")

    monkeypatch.setattr("three_dgeo_tiles.prepare.tall._write", fail)
    with pytest.raises(OSError, match="disk full"):
        restore_tops([tile], OUTLINES, RC, AOI, HOMES)
    assert [p.name for p in tmp_path.iterdir()] == ["a.laz"] and tile.read_bytes() == data


def test_a_surface_model_from_the_points_holds_the_top(tmp_path: Path) -> None:
    """Made before the tops come back, it would end at 75 m, and the surface check of the
    buildings stage (3 m) would take the new top for a crane."""
    tile = _laz(tmp_path / "a.laz", _points())
    dem = tmp_path / "dem.tif"
    kind = {"driver": "GTiff", "dtype": "float32", "crs": "EPSG:32612", "nodata": -9999.0}
    t = rasterio.transform.from_origin(90.0, 30.0, 1.0, 1.0)
    with rasterio.open(dem, "w", height=40, width=40, count=1, transform=t, **kind) as ds:
        ds.write(np.zeros((40, 40), dtype=np.float32), 1)
    top = []
    for name in ("before.tif", "after.tif"):
        lidar_dsm([tile], dem, tmp_path / name)
        with rasterio.open(tmp_path / name) as ds:
            top.append(surface_tops(ds, {"t": OUTLINES[0]})["t"])
        restore_tops([tile], OUTLINES, RC, AOI, HOMES)
    assert top[0] <= 75.0 and top[1] == pytest.approx(97.0)
    run = inspect.getsource(PrepareStage.run)
    assert 0 < run.index("self.noise_tops(") < run.index("make_lidar_dsm")


def test_restore_tops_leaves_other_files_alone(tmp_path: Path) -> None:
    tile = _laz(tmp_path / "a.laz", _points())
    data = tile.read_bytes()
    got = restore_tops([tile], OUTLINES[1:], RC, AOI, HOMES)
    assert got == {"outlines": [], "points": {}, "points_in_aoi": {}, "tiles": []}
    assert tile.read_bytes() == data


def test_moved_points_in_the_histogram() -> None:
    assert _moved({"2": 5, "6": 3, "18": 4}, {"18": 4}, 6) == {"2": 5, "6": 7}
