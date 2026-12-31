# SPDX-License-Identifier: AGPL-3.0-or-later
"""The OpenStreetMap coverage list agrees with the default style, and its page is current."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[4]


@pytest.fixture(scope="module")
def cov() -> Any:
    path = ROOT / "scripts/catalogue/osm_coverage.py"
    spec = importlib.util.spec_from_file_location("osm_coverage", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def doc() -> Any:
    return json.loads((ROOT / "docs/reference/osm-coverage.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def style() -> Any:
    return json.loads((ROOT / "styles/default.json").read_text(encoding="utf-8"))


def test_list_agrees_with_default_style(cov: Any, doc: Any, style: Any) -> None:
    assert cov.problems(doc, style) == []


def test_page_is_current(cov: Any, doc: Any) -> None:
    page = (ROOT / "docs/reference/osm-coverage.md").read_text(encoding="utf-8")
    assert page == cov.render(doc), "run scripts/catalogue/osm_coverage.py"


def test_disagreements_are_found(cov: Any, doc: Any, style: Any) -> None:
    changed = copy.deepcopy(style)
    changed["barrier"]["mapped"]["gate"] = "wall"
    changed["furniture"] = {
        "classes": {"bench": "bench"},
        "signs": {"classes": {"stop": "stop_sign"}},
    }
    changed["ground"]["land"]["by_class"]["glacier"] = "gravel"
    found = cov.problems(doc, changed)
    assert [f.split(":")[0] for f in found] == [
        "infrastructure/gate",
        "infrastructure/bench",
        "infrastructure/stop",
        "land/glacier",
    ]


def test_every_tag_points_to_a_listed_class(doc: Any) -> None:
    classes = {(c["type"], c["class"]): c["status"] for c in doc["overture_classes"]}
    for t in doc["tags"]:
        ov = t["overture"]
        if ov is None or "," in ov["class"]:
            continue
        assert (ov["type"], ov["class"]) in classes, t["tag"]


@pytest.fixture(scope="module")
def models(cov: Any) -> Any:
    return json.loads((ROOT / cov.FURNITURE_MODELS).read_text(encoding="utf-8"))


def test_every_furniture_model_is_in_the_list(cov: Any, doc: Any, models: Any) -> None:
    """A model added to the furniture library must be entered in the list too."""
    assert cov.model_problems(doc, models) == []
    more = copy.deepcopy(models)
    more["models"]["phone_box"] = {"class": "telephone", "variant": "default"}
    more["models"]["car_new"] = {"class": "parked_car", "variant": "default"}  # no feature
    found = cov.model_problems(doc, more)
    assert [f.split(":")[0] for f in found] == ["infrastructure/telephone"]
    assert "phone_box" in found[0]


def test_a_tag_has_its_classes_status_or_a_reason(cov: Any, doc: Any) -> None:
    assert cov.tag_problems(doc) == []
    changed = copy.deepcopy(doc)
    tag = next(t for t in changed["tags"] if t["tag"] == "amenity=bench")
    tag["status"] = "not_drawn"
    assert [f.split(":")[0] for f in cov.tag_problems(changed)] == ["amenity=bench"]


def test_features_are_counted_by_their_classes_status(cov: Any, doc: Any) -> None:
    rows = [
        ("building", None, None, 7),
        ("segment", "road", "residential", 5),
        ("segment", "road", None, 1),  # a road without a class is 'unknown'
        ("segment", "rail", "tram", 2),
        ("segment", "water", None, 3),  # a ferry route
        ("infrastructure", "barrier", "gate", 4),
        ("infrastructure", "utility", "no_such_class", 9),
    ]
    got, unlisted = cov.tally(doc, rows)
    assert got == {
        "building": {"drawn": 7},
        "segment": {"drawn": 6, "partial": 2, "not_applicable": 3},
        "infrastructure": {"optional": 4},
    }
    assert unlisted == ["infrastructure/no_such_class: 9 features, not in the JSON"]


def test_an_areas_box_is_read_from_its_aoi_file(cov: Any) -> None:
    for area in cov.AREAS:
        xmin, ymin, xmax, ymax = cov.aoi_bbox(ROOT / f"aois/{area}.geojson")
        assert -180 <= xmin < xmax <= 180 and -90 <= ymin < ymax <= 90
        assert xmax - xmin < 0.2 and ymax - ymin < 0.2


@pytest.fixture(scope="module")
def usage() -> Any:
    return json.loads((ROOT / "docs/reference/osm-usage.json").read_text(encoding="utf-8"))


def test_usage_page_is_current(cov: Any, doc: Any, usage: Any) -> None:
    page = (ROOT / "docs/reference/osm-tag-usage.md").read_text(encoding="utf-8")
    assert page == cov.render_usage(doc, usage), "run scripts/catalogue/osm_coverage.py"


def test_every_gap_is_counted_and_not_drawn_yet(doc: Any, usage: Any) -> None:
    status = {t["tag"]: t["status"] for t in doc["tags"]}
    for g in doc["gaps"]:
        for tag in g["tags"]:
            assert tag.removesuffix("=*") in usage["counts"], tag
            assert status.get(tag) != "drawn", f"{tag} is drawn: take it off the list of gaps"


def test_use_is_counted_by_key_and_by_value(cov: Any) -> None:
    asked = []

    def ask(path: str, **q: Any) -> Any:
        asked.append((path, q["key"], q.get("value")))
        if path == "key/values":
            return {"data_until": "2026-01-02T00:00:00Z", "data": [{"value": "a", "count": 7}]}
        return {"data": [{"type": "nodes", "count": 1}, {"type": "all", "count": 3}]}

    got, until = cov.count_usage(["k", "k=a", "k=rare"], ask)
    assert got == {"k": 3, "k=a": 7, "k=rare": 3}
    assert until == "2026-01-02T00:00:00Z"
    assert asked == [
        ("key/stats", "k", None),
        ("key/values", "k", None),
        ("tag/stats", "k", "rare"),
    ]
