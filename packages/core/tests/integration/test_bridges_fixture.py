# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bridge decks end to end on a synthetic variant of the fixture (ADR 0020).

The fixture has no road bridge, so one road gets an Overture ``is_bridge`` / level 1
range over its middle fifth. The deck must be built (top plus skirt), split from the
draped ground parts, and recorded in the companion and QA.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import shapely
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.gltf.reader import read_glb, read_property_table
from three_dgeo_tiles.pipeline.build import default_pipeline


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")
BETWEEN = [0.4, 0.6]


def _bridge_one_road(path: Path) -> None:
    table = pq.read_table(path)
    rows = table.to_pylist()
    roads = [r for r in rows if r["subtype"] == "road"]
    target = max(roads, key=lambda r: shapely.from_wkb(r["geometry"]).length)
    target["level_rules"] = [{"value": 1, "between": BETWEEN}]
    target["road_flags"] = [{"values": ["is_bridge"], "between": BETWEEN}]
    pq.write_table(pa.Table.from_pylist(rows, schema=table.schema), path)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(
        tmp_path_factory.mktemp("bridges"), mutate={"transport": _bridge_one_road}
    )
    res = default_pipeline().run(ctx, until="transport")
    t = res["transport"].dir
    return {
        "qa": json.loads((t / "transport_qa.json").read_text()),
        "companion": gpd.read_parquet(t / "_companion.parquet"),
        "dir": t,
    }


def test_deck_recorded_in_qa_and_companion(built: dict[str, Any]) -> None:
    b = built["qa"]["bridges"]
    assert b["decks"] == 1 and b["decks_placed"] == 1 and b["features_with_deck"] == 1
    assert b["fallback_decks"] == []
    c = built["companion"]
    deck = c[c["structure"] == "bridge"]
    assert len(deck) == 1
    row = deck.iloc[0]
    assert row["deck_profile_source"] == "dsm_median"
    assert row["deck_length_m"] > 0
    assert "bridge deck" in row["reconstruction_method"]
    assert json.loads(row["reconstruction_params"])["bridges"]["thickness_m"] == 1.0
    (part,) = json.loads(row["deck_parts"])
    assert [part["from"], part["to"]] == pytest.approx(BETWEEN)
    assert part["length_m"] == pytest.approx(row["deck_length_m"], abs=0.01)
    assert 0 <= part["bearing_deg"] < 360 and len(part["mid"]) == 3
    # The ground parts on both sides are still built: one feature, one row.
    assert (c["feature_id"] == row["feature_id"]).sum() == 1
    s = built["qa"]["summary"]
    assert s["overlap_rel"] < 1e-3 and s["clearance_min_m"] > 0.0


def test_deck_has_skirt_in_glb(built: dict[str, Any]) -> None:
    fid = built["companion"].query("structure == 'bridge'").iloc[0]["feature_id"]
    tiles = sorted((built["dir"] / "tiles").rglob("*.glb"))
    walls = 0
    for glb in tiles:
        names = list(read_property_table(glb)["feature_id"])
        if fid not in names:
            continue
        idx = names.index(fid)
        for prim in read_glb(glb):
            assert prim.feature_ids is not None
            tri = prim.indices[(prim.feature_ids[prim.indices] == idx).all(axis=1)]
            p = prim.positions[tri].astype(np.float64)
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            walls += int((np.abs(n[:, 1]) < 1e-3).sum())  # glTF +Y is up: vertical faces
    assert walls > 0
