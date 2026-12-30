# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cranes and stray points on a roof (ADR 0016, amendment of 30 December 2026)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.buildings import stage, surface_check
from three_dgeo_tiles.buildings.cityjson import Feature

X, Y = 1_570_000.0, 5_180_000.0
CFG = {"over_m": 5.0, "margin_m": 1.0, "max_point_share": 0.25}


def _box(k: int) -> Any:
    return shapely.box(X + 20 * k, Y, X + 20 * k + 10, Y + 10)


def _dsm(path: Path) -> Any:
    """A surface of 10 m on the first four boxes, bare ground (0 m) everywhere else."""
    z = np.zeros((30, 200), dtype=np.float32)
    for k in range(4):
        z[10:20, 10 + 20 * k : 20 + 20 * k] = 10.0
    with rasterio.open(
        path, "w", driver="GTiff", height=30, width=200, count=1, dtype="float32",
        crs="EPSG:2193", transform=from_origin(X - 10, Y + 20, 1, 1), nodata=-9999.0,
    ) as ds:  # fmt: skip
        ds.write(z, 1)
    return rasterio.open(path)


def _feature(fid: str, k: int, top: float) -> Feature:
    xy = np.asarray(_box(k).exterior.coords)[:4]
    ring = [np.column_stack([xy, np.full(4, z)]) for z in (0.0, top)]
    return Feature(fid, {}, np.concatenate(ring), {})


def _points(k: int, heights: list[tuple[int, float]]) -> Any:
    rng = np.random.default_rng(k)
    z = np.concatenate([np.full(n, h) for n, h in heights])
    return np.column_stack(
        [X + 20 * k + rng.uniform(1, 9, len(z)), Y + rng.uniform(1, 9, len(z)), z]
    )


@pytest.fixture
def batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Five buildings: ordinary, with a crane, newer than the DSM, bent up by roofer, and
    one whose second model is as high as the first."""
    polys = {
        f: _box(k) for f, k in (("ok", 0), ("crane", 1), ("bent", 2), ("stuck", 3), ("new", 5))
    }
    features = {
        "ok": _feature("ok", 0, 12.0),  # 2 m above: a chimney
        "crane": _feature("crane", 1, 50.0),
        "bent": _feature("bent", 2, 18.0),
        "stuck": _feature("stuck", 3, 45.0),
        "new": _feature("new", 5, 30.0),
    }
    class6 = {
        "ok": _points(0, [(200, 9.8)]),
        "crane": _points(1, [(200, 9.8), (10, 48.0)]),
        "bent": _points(2, [(200, 9.8)]),
        "stuck": _points(3, [(200, 9.8), (10, 44.0)]),
        "new": _points(5, [(20, 3.0), (200, 29.0)]),
    }
    calls: list[dict[str, Any]] = []

    def clean(laz: Any, near: Any, limits: Any, path: Path) -> None:
        path.parent.mkdir(parents=True)
        path.write_bytes(b"")
        calls.append({"limits": dict(limits)})

    def again(job: dict[str, Any]) -> dict[str, Any]:
        calls[-1]["footprints"] = sorted(job["footprints"])
        return {"cityjsonseq": "again.city.jsonl"}

    monkeypatch.setattr(surface_check, "write_clean_laz", clean)
    monkeypatch.setattr(stage, "run_batch", again)
    monkeypatch.setattr(
        stage,
        "read_cityjsonseq",
        lambda _p: ({}, iter([_feature("crane", 1, 10.0), _feature("stuck", 3, 45.0)])),
    )
    job = {"surface_check": CFG, "laz": [], "roofer": "roofer"}
    with _dsm(tmp_path / "dsm.tif") as dsm:
        out = stage.check_surface(job, tmp_path, features, polys, class6, dsm)
    return {"out": out, "features": features, "class6": class6, "calls": calls}


def test_a_crane_is_left_out_and_the_roof_made_again(batch: dict[str, Any]) -> None:
    out = batch["out"]
    assert out.removed == {"crane": 10, "stuck": 10}
    assert batch["calls"] == [
        {"limits": {"crane": 11.0, "stuck": 11.0}, "footprints": ["crane", "stuck"]}
    ]
    assert batch["features"]["crane"].vertices[:, 2].max() == 10.0
    assert "crane" not in out.rejected
    assert batch["class6"]["crane"][:, 2].max() == pytest.approx(9.8)  # for our own block too


def test_a_building_newer_than_the_surface_model_is_kept(batch: dict[str, Any]) -> None:
    out = batch["out"]
    assert out.newer == ["new"]
    assert "new" not in out.rejected and "new" not in out.limits
    assert len(batch["class6"]["new"]) == 220


def test_a_model_that_stays_too_high_is_rejected(batch: dict[str, Any]) -> None:
    out = batch["out"]
    assert sorted(out.rejected) == ["bent", "stuck"]  # no point is that high; still that high
    assert out.rejected["bent"] == "roof 8.0 m above the surface model"
    assert "ok" not in out.limits


def test_no_surface_cell_means_no_check(tmp_path: Path) -> None:
    far = shapely.box(X + 5000, Y, X + 5010, Y + 10)
    with _dsm(tmp_path / "dsm.tif") as dsm:
        tops = surface_check.surface_tops(dsm, {"far": far, "near": _box(0)})
    assert tops == {"near": 10.0}


def test_points_between_two_footprints_are_held_to_the_higher_limit() -> None:
    low, tall = shapely.box(0, 0, 10, 10), shapely.box(10, 0, 20, 10)
    rows = [
        (5.0, 5.0, 30.0, 6),  # above the low building: a crane
        (9.8, 5.0, 18.0, 6),  # the tall neighbour's wall, inside the low outline's edge
        (15.0, 5.0, 18.0, 6),
        (5.0, 5.0, 30.0, 5),  # not a building point
        (40.0, 5.0, 90.0, 6),  # outside both
    ]
    dt = [("X", "<f8"), ("Y", "<f8"), ("Z", "<f8"), ("Classification", "u1")]
    (kept,) = surface_check.without_high_points(
        [np.array(rows, dtype=dt)], {"low": low, "tall": tall}, {"low": 11.0, "tall": 21.0}
    )
    assert kept["Z"].tolist() == [18.0, 18.0, 30.0, 90.0]


def test_clean_laz_round_trip(tmp_path: Path) -> None:
    import json

    import pdal

    dt = [("X", "<f8"), ("Y", "<f8"), ("Z", "<f8"), ("Classification", "u1")]
    rows = [
        (X + 5, Y + 5, 9.5, 6), (X + 6, Y + 5, 48.0, 6), (X - 5, Y + 5, 0.0, 2),
        (X + 6, Y + 6, 7.0, 1), (X + 500, Y + 5, 0.0, 2),
    ]  # fmt: skip
    src, dst = tmp_path / "in.laz", tmp_path / "sub" / "out.laz"
    pdal.Pipeline(
        json.dumps([{"type": "writers.las", "filename": str(src), "a_srs": "EPSG:2193",
                     "offset_x": "auto", "offset_y": "auto", "scale_z": 0.001}]),
        arrays=[np.array(rows, dtype=dt)],
    ).execute()  # fmt: skip
    surface_check.write_clean_laz([str(src)], {"a": _box(0)}, {"a": 11.0}, dst)
    pipe = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(dst)}]))
    pipe.execute()
    a = pipe.arrays[0]
    assert sorted(zip(a["Z"].round(3).tolist(), a["Classification"].tolist(), strict=True)) == [
        (0.0, 2),
        (9.5, 6),
    ]
