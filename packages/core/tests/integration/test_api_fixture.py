# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plan §7 M11 exit: the fixture build runs through the API (a real process pool)."""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from fixture_ctx import FIX, fixture_lock

from three_dgeo_tiles.api.app import Settings, create_app
from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.tiles.tileset import DEFAULT_TILES_VERSION


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")
AUTH = {"Authorization": "Bearer t"}


def test_fixture_build_through_the_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = repo_root()
    assert root is not None
    data = tmp_path / "data"
    data.mkdir()
    (data / "proj").symlink_to(data_dir() / "proj")  # the geoid grid (fetch-geoid)
    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(data))
    # A registry with a "fixture" profile and the shipped styles.
    reg = tmp_path / "registry"
    (reg / "config" / "sources" / "profiles").mkdir(parents=True)
    (reg / "config" / "sources" / "profiles" / "fixture.yml").write_text(
        "id: fixture\naoi_id: kaiapoi-small\nregion: nz\nsources: []\n"
    )
    shutil.copytree(root / "styles", reg / "styles")
    monkeypatch.setenv("THREEDGEO_REGISTRY_DIR", str(reg))
    # The fixture's lock and cache, as if a first job had resolved them. The job writes
    # the AOI as canonical JSON, so the lock records that file's sha256.
    aoi = json.loads((FIX / "window.geojson").read_text())
    canonical = json.dumps(aoi, sort_keys=True).encode()
    lock = fixture_lock(data / "sources").model_copy(
        update={"aoi_sha256": hashlib.sha256(canonical).hexdigest()}
    )
    lock.write(data / "work" / "kaiapoi-small" / "resolve" / "source_lock.json")

    app = create_app(Settings(token="t", data_root=data, workers=2))
    with TestClient(app) as client:
        r = client.post(
            "/api/v1/environments",
            json={"aoi": aoi, "aoi_id": "kaiapoi-small", "profile": "fixture"},
            headers=AUTH,
        )
        assert r.status_code == 202, r.text
        url = r.json()["status_url"]
        deadline = time.monotonic() + 900
        while True:
            st = client.get(url, headers=AUTH).json()
            if st["status"] in ("succeeded", "failed", "cancelled"):
                break
            assert time.monotonic() < deadline, st
            time.sleep(2)
        assert st["status"] == "succeeded", st
        res = st["result"]
        assert res["qa_status"] == "pass" and res["validator"]["errors"] == 0
        assert res["feature_counts"]["building"] > 0 and "product_dir" not in res
        env = client.get(res["environment_url"], headers=AUTH).json()
        assert env["manifest"]["aoi_id"] == "kaiapoi-small"
        ts = client.get(res["tileset_url"], headers=AUTH)
        assert ts.status_code == 200 and ts.json()["asset"]["version"] == DEFAULT_TILES_VERSION
        child = ts.json()["root"]["children"][0]["content"]["uri"]
        sub = client.get(res["tileset_url"].rsplit("/", 1)[0] + "/" + child, headers=AUTH)
        assert sub.status_code == 200
