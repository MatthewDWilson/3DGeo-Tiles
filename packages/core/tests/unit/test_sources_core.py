# SPDX-License-Identifier: AGPL-3.0-or-later
"""AOI loading, NZTopo50 sheet names, lock model and source config merging."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import shapely
import yaml
from pydantic import ValidationError
from sources_helpers import SQUARE_NZTM, make_aoi, write_aoi

from three_dgeo_tiles.aoi import AoiError, load_aoi
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.sources.config import SourceConfigError, resolve_profile
from three_dgeo_tiles.sources.lock import (
    LockedAsset,
    LockEntry,
    SourceLock,
    lock_json_schema,
    strip_credentials,
)
from three_dgeo_tiles.sources.nztiles import tile_at, tiles_in_bounds

# --- AOI -------------------------------------------------------------------


def test_aoi_loads_and_halo(tmp_path: Path) -> None:
    aoi = make_aoi(tmp_path)
    assert aoi.aoi_id == "test-aoi"
    assert len(aoi.sha256) == 64
    assert aoi.nztm.area == pytest.approx(200 * 200, rel=1e-6)
    assert aoi.halo(50).area == pytest.approx(300 * 300, rel=1e-6)  # mitred corners
    assert aoi.halo_crs84(50).contains(aoi.crs84)


def test_aoi_rejects_multipolygon(tmp_path: Path) -> None:
    p = tmp_path / "bad.geojson"
    p.write_text(
        json.dumps(
            {
                "type": "MultiPolygon",
                "coordinates": [[[[172, -43], [172.1, -43], [172.1, -43.1], [172, -43]]]],
            }
        )
    )
    with pytest.raises(AoiError):
        load_aoi(p, "x")


def test_aoi_rejects_projected_coordinates(tmp_path: Path) -> None:
    p = tmp_path / "nztm.geojson"
    ring = shapely.box(*SQUARE_NZTM).exterior.coords
    p.write_text(json.dumps({"type": "Polygon", "coordinates": [list(ring)]}))
    with pytest.raises(AoiError):
        load_aoi(p, "x")


def test_real_aoi_loads() -> None:
    root = repo_root()
    assert root is not None
    aoi = load_aoi(root / "aoi.geojson", "kaiapoi-poc")
    assert 4e6 < aoi.nztm.area < 6e6  # ~2.2 x 2.2 km


# --- NZTopo50 sheet tiles (names verified against LINZ/OT listings, STATUS M3) ---


def test_sheet_names_known_items() -> None:
    root = repo_root()
    assert root is not None
    aoi = load_aoi(root / "aoi.geojson", "kaiapoi-poc")
    dem = [t.name for t in tiles_in_bounds(aoi.nztm.bounds, 10000)]
    assert dem == ["BW24_10000_0402", "BW24_10000_0502"]
    lidar = [t.name for t in tiles_in_bounds(aoi.nztm.bounds, 1000)]
    assert len(lidar) == 20 and lidar[0] == "BW24_1000_4015" and lidar[-1] == "BW24_1000_4319"
    imagery = [t.name for t in tiles_in_bounds(aoi.nztm.bounds, 500)]
    assert len(imagery) == 70
    assert imagery[0] == "BW24_500_079029" and imagery[-1] == "BW24_500_085038"


def test_sheet_tile_bounds_round_trip() -> None:
    t = tile_at(1570800.0, 5197500.0, 1000)
    assert t.name == "BW24_1000_4015"
    assert t.bounds() == (1570720.0, 5197200.0, 1571200.0, 5197920.0)
    xmin, _, _, ymax = t.bounds()
    assert tile_at(xmin + 0.01, ymax - 0.01, 1000) == t


# --- lock ------------------------------------------------------------------


def test_strip_credentials() -> None:
    url = "https://user:pw@example.com:8443/a/b.json?key=SECRET&layer=1&token=X"
    assert strip_credentials(url) == "https://example.com:8443/a/b.json?layer=1"
    assert strip_credentials("https://e.com/x") == "https://e.com/x"


def test_lock_rejects_credential_urls() -> None:
    with pytest.raises(ValidationError):
        LockedAsset(id="a", url="https://e.com/x?api_key=abc")


def _entry(sid: str, assets: list[LockedAsset]) -> LockEntry:
    return LockEntry(
        source_id=sid,
        adapter="local_file",
        role="geoid",
        version={"version": "v"},
        licence="CC-BY-4.0",
        attribution="a",
        retrieved_at="2026-01-01T00:00:00Z",
        assets=assets,
    )


def test_lock_dumps_sorted_and_round_trips(tmp_path: Path) -> None:
    lock = SourceLock(
        aoi_id="a",
        aoi_sha256="0" * 64,
        halo_m=50,
        profile="p",
        generator="g",
        entries=[
            _entry("z.src", [LockedAsset(id="b"), LockedAsset(id="a")]),
            _entry("a.src", []),
        ],
    )
    doc = json.loads(lock.dumps())
    assert [e["source_id"] for e in doc["entries"]] == ["a.src", "z.src"]
    assert [a["id"] for a in doc["entries"][1]["assets"]] == ["a", "b"]
    path = tmp_path / "lock.json"
    lock.write(path)
    assert SourceLock.read(path).dumps() == lock.dumps()


def test_lock_schema_file_in_sync() -> None:
    root = repo_root()
    assert root is not None
    on_disk = json.loads((root / "config" / "sources" / "lock.schema.json").read_text())
    assert on_disk == lock_json_schema(), "regenerate with scripts/gen_source_schemas.py"


# --- config ----------------------------------------------------------------


def _defaults(tmp: Path) -> Path:
    p = tmp / "defaults.yml"
    p.write_text(
        yaml.safe_dump(
            {
                "sources": [
                    {
                        "id": "x.a",
                        "adapter": "stac_static",
                        "role": "dem",
                        "title": "A",
                        "licence": "CC-BY-4.0",
                        "attribution": "A",
                        "params": {"collection_url": "https://e/c.json", "min_coverage": 0.99},
                    },
                    {
                        "id": "x.k",
                        "adapter": "lds_wfs",
                        "role": "building_outlines",
                        "title": "K",
                        "licence": "CC-BY-4.0",
                        "attribution": "K",
                        "required": False,
                        "credential": {"env": "SOME_API_KEY", "query_param": "key"},
                    },
                ]
            }
        )
    )
    return p


def test_profile_and_user_overrides_merge(tmp_path: Path) -> None:
    prof = tmp_path / "p.yml"
    prof.write_text(
        yaml.safe_dump(
            {
                "id": "p",
                "aoi_id": "a",
                "region": "nz",
                "sources": ["x.a"],
                "overrides": {"x.a": {"params": {"min_coverage": 0.5}}},
            }
        )
    )
    _, descs = resolve_profile(prof, _defaults(tmp_path), tmp_path / "none.yml")
    assert descs[0].params == {"collection_url": "https://e/c.json", "min_coverage": 0.5}

    user = tmp_path / "user.yml"
    user.write_text(
        yaml.safe_dump(
            {"overrides": {"x.a": {"adapter": "local_file", "params": {"paths": ["/d/x.tif"]}}}}
        )
    )
    _, descs = resolve_profile(prof, _defaults(tmp_path), user)
    assert descs[0].adapter == "local_file"
    assert descs[0].params == {"paths": ["/d/x.tif"]}  # adapter swap replaces params


def test_profile_unknown_source_fails(tmp_path: Path) -> None:
    prof = tmp_path / "p.yml"
    prof.write_text(yaml.safe_dump({"id": "p", "aoi_id": "a", "region": "nz", "sources": ["nope"]}))
    with pytest.raises(SourceConfigError):
        resolve_profile(prof, _defaults(tmp_path), tmp_path / "none.yml")


def test_repo_profile_loads() -> None:
    root = repo_root()
    assert root is not None
    profile, descs = resolve_profile(root / "config/sources/profiles/nz-poc.yml")
    assert profile.aoi_id == "kaiapoi-poc"
    assert {d.role for d in descs} >= {"lidar", "dem", "imagery", "buildings", "water"}
    for d in descs:  # no credential values in descriptors, only env names
        assert d.credential is None or d.credential.env.isupper()


def test_sources_schema_file_in_sync() -> None:
    from three_dgeo_tiles.sources.config import sources_json_schema

    root = repo_root()
    assert root is not None
    on_disk = json.loads((root / "config" / "sources" / "schema.json").read_text())
    assert on_disk == sources_json_schema(), "regenerate with scripts/gen_source_schemas.py"


def test_write_aoi_helper_is_valid(tmp_path: Path) -> None:
    assert load_aoi(write_aoi(tmp_path), "t").nztm.is_valid


def test_merge_into_adds_one_source_and_keeps_the_rest() -> None:
    """``acquire --only`` (ADR 0057): other entries stay exactly as locked."""
    from three_dgeo_tiles.sources.registry import SourceError, merge_into

    def lock(entries: list[LockEntry], aoi: str = "a") -> SourceLock:
        return SourceLock(aoi_id=aoi, aoi_sha256="0" * 64, halo_m=50, profile="p",
                          generator="g", entries=entries)  # fmt: skip

    old = lock([_entry("a.src", [LockedAsset(id="1")]), _entry("b.src", [])])
    new = lock([_entry("b.src", [LockedAsset(id="2")]), _entry("c.src", [])], aoi="a")
    merged = merge_into(old, new)
    assert [e.source_id for e in merged.entries] == ["a.src", "b.src", "c.src"]
    assert merged.entry("a.src") == old.entry("a.src")
    assert [a.id for a in merged.entry("b.src").assets] == ["2"]
    with pytest.raises(SourceError):
        merge_into(old, lock([], aoi="other"))
