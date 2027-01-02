# SPDX-License-Identifier: AGPL-3.0-or-later
"""The street-realism evidence views (ADR 0109): the viewpoint file and the camera poses."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest
from shapely.geometry import Point, shape

REPO = Path(__file__).resolve().parents[4]
SCRIPT = REPO / "scripts" / "evaluate" / "street_views.py"


@pytest.fixture(scope="module")
def sv() -> ModuleType:
    spec = importlib.util.spec_from_file_location("street_views", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules["street_views"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_viewpoint_file_is_complete(sv: ModuleType) -> None:
    doc = sv.load_viewpoints()
    assert set(doc["sites"]) == {"porirua", "christchurch", "kaiapoi"}
    assert [(e["eye_m"], e["pitch_deg"]) for e in doc["eye_heights"]] == [(1.7, 0), (20, -15)]
    for site, entry in doc["sites"].items():
        assert len(entry["views"]) >= 3, site
        aoi = json.loads((REPO / entry["aoi"]).read_text())
        poly = shape(aoi["features"][0]["geometry"])
        assert (REPO / entry["profile"]).is_file()
        for v in entry["views"]:
            assert poly.contains(Point(v["lon"], v["lat"])), f"{site}/{v['id']} outside its AOI"
            assert v["ground_h"] is not None, f"{site}/{v['id']}"


def test_poses_are_each_view_at_each_eye_height(sv: ModuleType) -> None:
    doc = sv.load_viewpoints()
    for site, entry in doc["sites"].items():
        ps = sv.poses(doc, site)
        assert len(ps) == 2 * len(entry["views"])
        assert len({p.stem for p in ps}) == len(ps)
        low, high = ps[0], ps[1]
        v = entry["views"][0]
        assert (low.view, high.view) == (v["id"], v["id"])
        assert low.height == pytest.approx(v["ground_h"] + 1.7)
        assert high.height == pytest.approx(v["ground_h"] + 20)
        assert (low.pitch_deg, high.pitch_deg) == (0, -15)
        assert low.stem == f"{site}-{v['id']}-1p7m"
        assert high.stem == f"{site}-{v['id']}-20m"


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("heading_deg", 360, "heading_deg"),
        ("lat", 91, "lon/lat"),
        ("ground_h", float("nan"), "ground_h"),
    ],
)
def test_bad_views_are_refused(
    sv: ModuleType, tmp_path: Path, field: str, value: float, message: str
) -> None:
    doc = copy.deepcopy(sv.load_viewpoints())
    doc["sites"]["kaiapoi"]["views"][0][field] = value
    path = tmp_path / "v.json"
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError, match=message):
        sv.load_viewpoints(path)


def test_duplicate_ids_and_missing_ground_are_refused(sv: ModuleType, tmp_path: Path) -> None:
    doc = copy.deepcopy(sv.load_viewpoints())
    views = doc["sites"]["kaiapoi"]["views"]
    views[0]["ground_h"] = None
    with pytest.raises(ValueError, match="no ground_h"):
        sv.poses(doc, "kaiapoi")
    views[1]["id"] = views[0]["id"]
    path = tmp_path / "v.json"
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="duplicate"):
        sv.load_viewpoints(path)
