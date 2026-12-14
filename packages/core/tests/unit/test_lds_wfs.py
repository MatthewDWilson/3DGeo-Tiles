# SPDX-License-Identifier: AGPL-3.0-or-later
"""LDS WFS adapter (#46): paging, deterministic output, the key only in a header."""

from __future__ import annotations

import json
import urllib.parse
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from three_dgeo_tiles.sources.config import CredentialSpec, SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError
from three_dgeo_tiles.sources.lds_wfs import PAGE, LdsWfs, collection


class FakeHttp:
    def __init__(self, n: int) -> None:
        self.n, self.urls, self.creds = n, [], []

    def get_json(self, url: str, *, credential: Any = None) -> Any:
        self.urls.append(url)
        self.creds.append(credential)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        start, count = int(q["startIndex"][0]), int(q["count"][0])
        ids = range(start, min(start + count, self.n))
        return {"features": [{"type": "Feature", "id": f"p.{i:05d}", "properties": {},
                              "geometry": None} for i in reversed(ids)]}  # fmt: skip


def _ctx(tmp_path: Path, http: FakeHttp) -> Any:
    aoi = SimpleNamespace(halo=lambda m: SimpleNamespace(bounds=(0.0, 0.0, 100.0, 100.0)))
    return SimpleNamespace(
        aoi=aoi, halo_m=50.0, http=http, now=lambda: "2026-12-13T00:00:00Z", downloads=[],
        cache_root=tmp_path,
        source_dir=lambda sid, v: tmp_path / sid / v,
        rel=lambda p: p.relative_to(tmp_path).as_posix(),
    )  # fmt: skip


def test_lds_wfs_pages_sorts_and_locks(tmp_path: Path) -> None:
    cred = CredentialSpec(env="LINZ_DATA_SERVICE_API_KEY", header="Authorization",
                          header_prefix="key ")  # fmt: skip
    desc = SourceDescriptor(
        id="linz.parcels", adapter="lds_wfs", role="parcels", title="t", licence="CC-BY-4.0",
        attribution="a", crs="EPSG:2193", required=False, credential=cred,
        params={"layer": 50772, "where": "parcel_intent <> 'Road'"},
    )  # fmt: skip
    http = FakeHttp(PAGE + 5)
    ctx = _ctx(tmp_path, http)
    a = LdsWfs()
    entry = a.resolve(desc, ctx)
    assert "BBOX(shape,0.0,0.0,100.0,100.0" in entry.query["cql_filter"]
    got = a.acquire(entry, desc, ctx)
    assert len(http.urls) == 2 and all(c is cred for c in http.creds)
    assert all("key" not in u.split("?")[0] for u in http.urls)  # never in the path
    doc = json.loads((tmp_path / got.assets[0].path).read_bytes())
    ids = [f["id"] for f in doc["features"]]
    assert ids == sorted(ids) and len(ids) == PAGE + 5
    # A cached file with the locked sha256 is reused; changed data fails the lock.
    again = a.acquire(got, desc, ctx)
    assert len(http.urls) == 2 and again.assets[0].sha256 == got.assets[0].sha256
    (tmp_path / got.assets[0].path).unlink()
    http.n = PAGE + 6
    with pytest.raises(ChecksumError, match="changed since it was locked"):
        a.acquire(got, desc, ctx)
    assert collection([], "EPSG:2193") == collection([], "EPSG:2193")


def test_header_prefix_is_applied(monkeypatch: pytest.MonkeyPatch) -> None:
    from three_dgeo_tiles.sources.http import HttpClient

    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", "abcdef123456")
    cred = CredentialSpec(env="LINZ_DATA_SERVICE_API_KEY", header="Authorization",
                          header_prefix="key ")  # fmt: skip
    params, headers = HttpClient._auth(cred)
    assert params == {} and headers == {"Authorization": "key abcdef123456"}
