# SPDX-License-Identifier: AGPL-3.0-or-later
"""A roadless AOI end to end (Mamirauá, ADR 0097): with no transport features, the
transport layer is empty and the product is still built, like an AOI without water."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
import pytest
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.pipeline.build import default_pipeline


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")


def _no_roads(path: Path) -> None:
    table = pq.read_table(path)
    pq.write_table(table.slice(0, 0), path)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("roadless"), mutate={"transport": _no_roads})
    return default_pipeline().run(ctx)


def test_transport_layer_is_empty(built: dict[str, Any]) -> None:
    out = built["transport"].outputs
    assert "tileset" not in out and out["transport"] == 0


def test_product_has_no_transport_layer(built: dict[str, Any]) -> None:
    product = built["tiles"].dir
    root = json.loads((product / "tileset.json").read_text())
    uris = json.dumps(root)
    assert "layers/transport/" not in uris and "layers/terrain/" in uris
    assert not (product / "layers" / "transport").exists()
