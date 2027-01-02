# SPDX-License-Identifier: AGPL-3.0-or-later
"""``stac_api`` adapter (ADR 0040): search paging, one item per tile, asset choice."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import respx

from three_dgeo_tiles.sources.base import CoverageError
from three_dgeo_tiles.sources.stac_api import latest_per_tile, search


def _item(iid: str) -> dict[str, Any]:
    return {"id": iid}


def test_latest_per_tile_respects_max_year() -> None:
    items = [
        _item("swissalti3d_2019_2683-1247"),
        _item("swissalti3d_2020_2682-1247"),
        _item("swissalti3d_2026_2682-1247"),
        _item("swissalti3d_2019_2682-1247"),
    ]
    pattern = r"_(?P<year>\d{4})_(?P<tile>[^_]+)$"
    got = [i["id"] for i in latest_per_tile(items, pattern, 2020)]
    assert got == ["swissalti3d_2020_2682-1247", "swissalti3d_2019_2683-1247"]
    newest = [i["id"] for i in latest_per_tile(items, pattern, None)]
    assert newest == ["swissalti3d_2026_2682-1247", "swissalti3d_2019_2683-1247"]


def test_unmatched_item_id_fails() -> None:
    with pytest.raises(CoverageError, match="tile_pattern"):
        latest_per_tile([_item("odd")], r"_(?P<year>\d{4})_(?P<tile>[^_]+)$", None)


class _Http:
    def __init__(self, pages: dict[str, dict[str, Any]]) -> None:
        self.pages = pages
        self.urls: list[str] = []

    def get_json(self, url: str) -> dict[str, Any]:
        self.urls.append(url)
        return self.pages[url.split("?")[0] if "cursor" not in url else url]


class _Ctx:
    def __init__(self, http: _Http) -> None:
        self.http = http
        self.cache_root = Path("/nonexistent")


def test_search_follows_next_links() -> None:
    nxt = "https://api.test/search?cursor=2"
    http = _Http(
        {
            "https://api.test/search": {
                "features": [_item("a_2018_1-1")],
                "links": [{"rel": "next", "href": nxt}],
            },
            nxt: {"features": [_item("a_2018_1-2")], "links": []},
        }
    )
    got = search(_Ctx(http), "https://api.test/", "c", (8.5, 47.3, 8.6, 47.4), 10)  # type: ignore[arg-type]
    assert [i["id"] for i in got] == ["a_2018_1-1", "a_2018_1-2"]
    assert "collections=c" in http.urls[0] and "bbox=8.5000000%2C47.3000000" in http.urls[0]


@respx.mock
def test_acquire_reuses_a_complete_asset_from_an_interrupted_run(tmp_path: Path) -> None:
    """The first acquire stopped after this file (no checksum locked yet): the server's
    size says it is complete, so it is hashed and reused, not downloaded again."""
    import hashlib

    import httpx
    from sources_helpers import make_context

    from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
    from three_dgeo_tiles.sources.stac_api import StacApi

    ctx = make_context(tmp_path)
    url = "https://stac.example.org/naip/m_4407330_se_18.tif"
    body = b"II*\x00" + b"\x01" * 4000
    entry = LockEntry(
        source_id="usda.test", adapter="stac_api", role="ortho",
        version={"collection_id": "naip"}, licence="public domain", attribution="USDA",
        query={"download": True}, retrieved_at="2026-01-01T00:00:00Z",
        assets=[LockedAsset(id="m_4407330_se_18", url=url)],
    )  # fmt: skip
    dest = ctx.source_dir("usda.test", "naip") / "m_4407330_se_18.tif"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    head = respx.head(url).mock(
        return_value=httpx.Response(200, headers={"content-length": str(len(body))})
    )
    get = respx.get(url).mock(return_value=httpx.Response(200, content=body))
    desc: Any = SimpleNamespace(id="usda.test")
    out = StacApi().acquire(entry, desc, ctx)
    assert head.call_count == 1 and get.call_count == 0
    assert out.assets[0].sha256 == hashlib.sha256(body).hexdigest()
    assert out.assets[0].size == len(body)
