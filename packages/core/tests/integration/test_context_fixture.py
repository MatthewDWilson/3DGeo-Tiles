# SPDX-License-Identifier: AGPL-3.0-or-later
"""The context layer (Phase 2 plan B1, ADR 0055) on the kaiapoi_small fixture. Needs roofer."""

from __future__ import annotations

import json
from typing import Any

import geopandas as gpd
import pytest
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.context.labels import LABELS
from three_dgeo_tiles.context.stage import context_pipeline


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("context"))
    res = context_pipeline().run(ctx)
    return {"ctx": ctx, "res": res, "dir": res["context"].dir}


def test_outputs(built: dict[str, Any]) -> None:
    d = built["dir"]
    for name in ("context_cells.parquet", "context_blocks.parquet", "context_cells.gpkg",
                 "context_report.md", "context_sheet.png", "context_qa.json"):  # fmt: skip
        assert (d / name).is_file(), name
    qa = json.loads((d / "context_qa.json").read_text())
    assert qa["summary"]["cells_units"] > 0
    # ADR 0072: the output names survive the QA summary (they used to be overwritten)
    assert built["res"]["context"].outputs["cells"] == "context_cells.parquet"
    assert built["res"]["context"].outputs["blocks"] == "context_blocks.parquet"


def test_cells_cover_aoi_and_mixtures_sum(built: dict[str, Any]) -> None:
    cells = gpd.read_parquet(built["dir"] / "context_cells.parquet")
    aoi = built["ctx"].aoi.nztm
    # cells under a quarter of 100 m x 100 m along the edge are left out
    assert 0.9 * aoi.area <= cells.union_all().area <= aoi.area * (1 + 1e-9)
    p = cells[[f"p_{k}" for k in LABELS]].sum(axis=1)
    known = cells["label"] != "unknown"
    assert ((p[known] - 1).abs() < 1e-3).all()
    assert cells["confidence"].between(0, 1).all()
    assert set(cells["label"]) <= {*LABELS, "unknown"}


def test_in_the_build_before_buildings(built: dict[str, Any]) -> None:
    """ADR 0072: the build runs context before buildings (whose styles read it), and
    re-running the context pipeline changes nothing."""
    from three_dgeo_tiles.pipeline.build import default_pipeline

    names = [s.name for s in default_pipeline().stages]
    assert names.index("context") < names.index("buildings")
    res = context_pipeline().run(built["ctx"])
    assert all(r.skipped for r in res.values())
