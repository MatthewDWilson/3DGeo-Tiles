# SPDX-License-Identifier: AGPL-3.0-or-later
"""The OpenStreetMap side tables of the features stage (ADR 0131)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import geopandas as gpd
import pyarrow.parquet as pq
import pytest

from three_dgeo_tiles import crs
from three_dgeo_tiles.features import osm
from three_dgeo_tiles.features.stage import FeaturesStage, _osm_tables
from three_dgeo_tiles.sources import overpass

RING = [[172.65, -43.38], [172.66, -43.38], [172.66, -43.39], [172.65, -43.38]]
HOLE = [[172.656, -43.382], [172.658, -43.382], [172.658, -43.384], [172.656, -43.382]]
ROADS = [
    {"type": "w", "id": 7, "version": 3, "tags": {"lanes": "2", "highway": "residential"}},
    {"type": "w", "id": 5, "version": 1, "tags": {"highway": "footway"}},
]
AREAS = [
    {"type": "w", "id": 11, "version": 2, "tags": {"building": "yes"}, "geometry": RING},
    {"type": "w", "id": 12, "version": 1, "tags": {"barrier": "city_wall"},
     "geometry": RING[:3]},
    {"type": "r", "id": 3, "version": 4, "tags": {"historic": "castle"},
     "relation": "multipolygon",
     "members": [{"role": "outer", "geometry": RING[:3]},
                 {"role": "outer", "geometry": [RING[2], RING[3]]},
                 {"role": "inner", "geometry": HOLE}]},
    {"type": "r", "id": 4, "version": 1, "tags": {"historic": "castle"}, "relation": "site",
     "members": []},
    {"type": "w", "id": 13, "version": 1, "tags": {"building": "yes"}, "geometry": []},
]  # fmt: skip


def _sp(ref: str | None) -> str:
    sources = [{"dataset": "OpenStreetMap", "record_id": ref}] if ref else [{"dataset": "Esri"}]
    return json.dumps({"id": "x", "sources": sources}, sort_keys=True, separators=(",", ":"))


def test_the_reference_of_an_overture_record() -> None:
    assert osm.osm_ref(_sp("w1014538528@8")) == ("w", 1014538528, 8)
    assert osm.osm_ref(_sp("r42@1")) == ("r", 42, 1)
    assert osm.osm_ref(_sp(None)) is None and osm.osm_ref(None) is None
    # a road segment may name a route relation first, and more than one way
    several = json.dumps({"sources": [{"record_id": r} for r in ("r19@2", "w5@1", "w7@3")]})
    assert osm.osm_refs(several) == [("r", 19, 2), ("w", 5, 1), ("w", 7, 3)]
    assert osm.osm_ref(several, types="w") == ("w", 5, 1)
    assert osm.osm_ref(several, {("w", 7): 3}, "w") == ("w", 7, 3)
    assert osm.osm_ref(several, {}, "w") is None


def test_the_tags_table_is_sorted_with_sorted_keys() -> None:
    t = osm.tags_table(ROADS).to_pydict()
    assert t == {
        "osm_id": [5, 7],
        "osm_version": [1, 3],
        "tags": ['{"highway":"footway"}', '{"highway":"residential","lanes":"2"}'],
    }


def test_areas_become_polygons_lines_and_assembled_multipolygons() -> None:
    rows, left_out = osm.area_rows(AREAS)
    assert [(r["osm_type"], r["osm_id"]) for r in rows] == [("r", 3), ("w", 11), ("w", 12)]
    castle, building, wall = (r["geometry"] for r in rows)
    assert building.geom_type == "Polygon" and wall.geom_type == "LineString"
    assert castle.geom_type == "Polygon" and len(castle.interiors) == 1
    assert castle.area < building.area  # the same ring, less the hole
    assert left_out == {"relation_site": 1, "way_without_geometry": 1}


def test_join_counts_and_version_differences() -> None:
    versions = {("w", 7): 3, ("w", 5): 1, ("w", 9): 2}
    props = [_sp("w7@3"), _sp("w5@2"), _sp("w9@1"), _sp("w99@1"), _sp(None)]
    assert osm.join_stats(props, versions) == {
        "records": 5,
        "with_osm_id": 4,
        "found": 3,
        "found_share": 0.75,
        "fetched_newer": 1,  # way 9 was edited after the Overture release
        "fetched_older": 1,  # way 5: the fetch is older than the release
    }
    assert osm.join_stats([], {})["found_share"] is None


def _ctx(tmp: Path, entry: Any) -> Any:
    return SimpleNamespace(
        entry_by_role=lambda role, required=True: entry,
        asset_file=lambda e, i=0: tmp / e.assets[i].path,
    )


def test_the_stage_writes_both_tables_when_the_source_is_locked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("THREEDGEO_REGION", "nz")
    crs.set_region("nz")
    for kind, elements in (("roads", ROADS), ("areas", AREAS)):
        (tmp_path / f"{kind}.json").write_bytes(
            overpass.dumps({"kind": kind, "elements": elements})
        )
    entry = SimpleNamespace(
        assets=[SimpleNamespace(id=k, path=f"{k}.json") for k in ("roads", "areas")],
        query={"date": "2026-01-01T00:00:00Z"},
    )
    ws = SimpleNamespace(path=tmp_path / "ws")
    ws.path.mkdir()
    props = {"transport": [_sp("w7@2"), _sp(None)], "buildings": [_sp("w11@2"), _sp("r3@4")]}
    out = _osm_tables(_ctx(tmp_path, entry), ws, props)

    assert out["osm_tags"]["count"] == 2 and out["osm_tags"]["date"] == "2026-01-01T00:00:00Z"
    assert out["osm_tags"]["join"]["found"] == 1 and out["osm_tags"]["join"]["fetched_newer"] == 1
    assert out["osm_areas"]["count"] == 3 and out["osm_areas"]["join"]["found"] == 2
    assert out["osm_areas"]["left_out"] == {"relation_site": 1, "way_without_geometry": 1}

    tags = pq.read_table(ws.path / "osm_tags.parquet")
    assert tags.column_names == ["osm_id", "osm_version", "tags"]
    areas = gpd.read_parquet(ws.path / "osm_areas.parquet")
    assert list(areas.columns) == ["osm_type", "osm_id", "osm_version", "tags", "geometry"]
    assert areas.crs.to_epsg() == 2193  # the site's projected CRS, as the other tables
    assert sorted(areas.geom_type) == ["LineString", "Polygon", "Polygon"]
    assert json.loads(areas.tags[0]) == {"historic": "castle"}
    first = (ws.path / "osm_areas.parquet").read_bytes()
    _osm_tables(_ctx(tmp_path, entry), ws, props)
    assert (ws.path / "osm_areas.parquet").read_bytes() == first  # deterministic


def test_without_the_source_nothing_is_written_and_the_fingerprint_is_unchanged(
    tmp_path: Path,
) -> None:
    from three_dgeo_tiles.pipeline.runner import _lock_inputs

    assert _osm_tables(_ctx(tmp_path, None), SimpleNamespace(path=tmp_path), {}) == {}
    assert list(tmp_path.iterdir()) == []

    def entry(role: str) -> Any:
        doc = {"source_id": f"s.{role}", "role": role, "assets": []}
        return SimpleNamespace(source_id=doc["source_id"], role=role, model_dump=lambda mode: doc)

    plain = SimpleNamespace(lock=SimpleNamespace(entries=[entry("buildings"), entry("transport")]))
    before = tuple(r for r in FeaturesStage.lock_roles if r != "osm_tags")
    assert _lock_inputs(plain, FeaturesStage.lock_roles) == _lock_inputs(plain, before)
    locked = SimpleNamespace(lock=SimpleNamespace(entries=[*plain.lock.entries, entry("osm_tags")]))
    assert len(_lock_inputs(locked, FeaturesStage.lock_roles)) == 3
