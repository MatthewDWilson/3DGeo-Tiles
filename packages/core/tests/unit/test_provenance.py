# SPDX-License-Identifier: AGPL-3.0-or-later
"""Licence provenance of features (#62): ``licence_refs`` are lock source IDs."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from three_dgeo_tiles import provenance


def test_refs_sorted_unique_json_list() -> None:
    out = provenance.refs("b.src", ["a.src", None, "b.src"], None, '["c.src"]', "")
    assert json.loads(out) == ["a.src", "b.src", "c.src"]
    assert provenance.refs() == "[]"


def test_parse() -> None:
    assert provenance.parse(None) == [] and provenance.parse("") == []
    assert provenance.parse('["x", "y"]') == ["x", "y"]
    assert provenance.parse(["x"]) == ["x"]
    with pytest.raises(ValueError):
        provenance.parse('"x"')


def test_role_ids() -> None:
    lock = SimpleNamespace(
        entries=[
            SimpleNamespace(role="dem", source_id="linz.dem"),
            SimpleNamespace(role="lidar", source_id="ot.lidar"),
            SimpleNamespace(role="imagery", source_id="linz.img"),
        ]
    )
    assert provenance.role_ids(lock, "lidar", "dem") == ["linz.dem", "ot.lidar"]
    assert provenance.role_ids(lock, "dsm") == []


def test_qa_flags_refs_outside_the_lock(tmp_path) -> None:
    import pandas as pd

    from three_dgeo_tiles.qa.report import _feature_licences

    (tmp_path / "metadata").mkdir()
    pd.DataFrame(
        {"licence_refs": ['["a", "b"]', '["a"]', "", "ODbL-1.0", '["zz"]', None]}
    ).to_parquet(tmp_path / "metadata" / "features.parquet")
    out = _feature_licences(tmp_path, {"a", "b"})
    assert out == {"features": 6, "empty": 2, "invalid": 1, "unknown_ids": ["zz"]}
