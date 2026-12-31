# SPDX-License-Identifier: AGPL-3.0-or-later
"""The page of validation results (v1.0 plan, V5(f)), on made-up reports."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[4]
_spec = importlib.util.spec_from_file_location(
    "results_table", REPO / "scripts" / "evaluate" / "results_table.py"
)
assert _spec and _spec.loader
rt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rt)


def _product(root: Path, aoi: str, lidar: bool = True, status: str = "pass") -> Path:
    dem = "linz.dem" if lidar else "model.dtm"
    report = {
        "product": {"aoi_id": aoi, "generator": "3dgeo-tiles 1.2.3", "product_fp16": "ab"},
        "sources": [{"role": "imagery", "source_id": "x"}, {"role": "dem", "source_id": dem}],
        "modelled_sources": [] if lidar else [dem],
        "status": status,
        "thresholds": [
            {"id": "terrain.rmse", "value": 0.0598},
            {"id": "buildings.roof_dsm", "value": 0.0475 if lidar else None},
        ],
        "features": {
            "by_type": {"building": 4642, "tree": 16760},
            "buildings": {
                "count": 4642,
                "roof_lidar_share": 0.9485 if lidar else 0.0,
                "height_observed_share": 0.6 if lidar else 0.0,
                "height_official_share": 0.3 if lidar else 0.0,
            },
        },
    }
    out = root / aoi
    (out / "qa").mkdir(parents=True)
    (out / "qa" / "qa-report.json").write_text(json.dumps(report))
    return out


E = {"n": 9, "median": -0.5, "rmse": 1.25, "p95": 3.0}


@pytest.fixture
def run(tmp_path: Path) -> Any:
    def go(*args: object) -> int:
        files = ["--data", str(tmp_path / "v.json"), "--page", str(tmp_path / "v.md")]
        return int(rt.main([*files, *map(str, args)]))

    return go


def test_sites_with_and_without_lidar(tmp_path: Path, run: Any) -> None:
    run("site", _product(tmp_path, "town"), _product(tmp_path, "far", lidar=False))
    page = (tmp_path / "v.md").read_text()
    assert "| town | 1.2.3 | `linz.dem` | 0.06 | 4,642 | 94.8% | 0.05 | 90.0% | 16,760 |" in page
    # a modelled ground scored against itself says nothing: dashes, not figures
    assert "| far | 1.2.3 | `model.dtm` | – | 4,642 | 0.0% | – | 0.0% | 16,760 |" in page
    assert page.index("| far |") < page.index("| town |")
    assert rt.INDEPENDENT not in page


def test_a_product_that_failed_qa_is_refused(tmp_path: Path, run: Any) -> None:
    with pytest.raises(SystemExit, match="fail"):
        run("site", _product(tmp_path, "town", status="fail"))
    assert not (tmp_path / "v.json").exists()


def test_checks(tmp_path: Path, run: Any) -> None:
    run("site", _product(tmp_path, "town"), _product(tmp_path, "far", lidar=False))
    b, t, g = (tmp_path / f"{k}.json" for k in "btg")
    b.write_text(json.dumps({"all": {"official": 4985, "found_share": 0.968, "height_m": E}}))
    t.write_text(
        json.dumps({"registered": 1234, "found_share": 0.5, "found_by_chance": 0.12, "height_m": E})
    )
    g.write_text(json.dumps({"error_m": {"gedtm30": {"cells": {"all": E, "forest": {}}}}}))
    v = ("--version", "1.2.3", "--against")
    run("check", "town", "--trees", t, *v, "Register")
    run("check", "town", "--buildings", b, *v, "Official")
    run("check", "far", "--terrain", g, "--candidate", "gedtm30", *v, "LiDAR")
    page = (tmp_path / "v.md").read_text()
    end = "1.2.3 | 1,234 | 50.0% (12.0% by chance) | −0.50 / 1.25 |  |"
    assert f"| town | Trees | Register | {end}" in page
    assert "| Official | 1.2.3 | 4,985 | 96.8% | −0.50 / 1.25 |  |" in page
    assert "| far | Ground | LiDAR | 1.2.3 | 9 | – | −0.50 / 1.25 |  |" in page
    # the same check again replaces its row
    run("check", "town", "--trees", t, "--version", "1.3.0", "--against", "Register")
    page = (tmp_path / "v.md").read_text()
    assert page.count("| Register |") == 1 and "| Register | 1.3.0 |" in page
    with pytest.raises(SystemExit, match="built from LiDAR"):
        run("check", "town", "--terrain", g, "--candidate", "gedtm30", *v, "LiDAR")
    with pytest.raises(SystemExit, match="gedtm30"):
        run("check", "far", "--terrain", g, "--candidate", "glo30", *v, "LiDAR")
    with pytest.raises(SystemExit, match="first"):
        run("check", "elsewhere", "--buildings", b, *v, "Official")


def test_page_check(tmp_path: Path, run: Any) -> None:
    run("site", _product(tmp_path, "town"))
    assert run("page", "--check") == 0
    (tmp_path / "v.md").write_text("edited")
    assert run("page", "--check") == 1
    assert run("page") == 0
    assert run("page", "--check") == 0


def test_the_committed_page_is_up_to_date() -> None:
    if rt.DATA.exists() or rt.PAGE.exists():
        assert rt.PAGE.read_text(encoding="utf-8") == rt.render(rt.load(rt.DATA))
