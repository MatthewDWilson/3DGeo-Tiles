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
