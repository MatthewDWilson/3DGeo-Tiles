# SPDX-License-Identifier: AGPL-3.0-or-later
"""Static server: MIME types, CORS, single-range 206, traversal, no caching (plan §5.9)."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from collections.abc import Iterator
from email.message import Message
from pathlib import Path

import pytest

from three_dgeo_tiles.serve import make_server
from three_dgeo_tiles.tiles.tileset import DEFAULT_TILES_VERSION as TILES_VERSION


@pytest.fixture
def base(tmp_path: Path) -> Iterator[str]:
    prod, view = tmp_path / "prod", tmp_path / "viewer"
    (prod / "layers").mkdir(parents=True)
    view.mkdir()
    (prod / "tileset.json").write_text(json.dumps({"asset": {"version": TILES_VERSION}}))
    (prod / "layers" / "a.glb").write_bytes(bytes(range(100)))
    (view / "index.html").write_text("<html></html>")
    (tmp_path / "secret.txt").write_text("nope")
    srv = make_server(prod, view, port=0)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def get(url: str, **headers: str) -> tuple[int, Message, bytes]:
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, b""


def test_routes_and_mime(base: str) -> None:
    status, h, body = get(base + "/")
    assert status == 200 and body == b"<html></html>"
    status, h, _ = get(base + "/tiles/tileset.json")
    assert status == 200 and h["Content-Type"] == "application/json"
    assert h["Access-Control-Allow-Origin"] == "*"
    status, h, body = get(base + "/tiles/layers/a.glb")
    assert h["Content-Type"] == "model/gltf-binary" and len(body) == 100


def test_ranges(base: str) -> None:
    status, h, body = get(base + "/tiles/layers/a.glb", Range="bytes=10-19")
    assert status == 206 and body == bytes(range(10, 20))
    assert h["Content-Range"] == "bytes 10-19/100"
    status, _, body = get(base + "/tiles/layers/a.glb", Range="bytes=90-")
    assert status == 206 and body == bytes(range(90, 100))
    status, _, body = get(base + "/tiles/layers/a.glb", Range="bytes=-5")
    assert status == 206 and body == bytes(range(95, 100))
    status, h, _ = get(base + "/tiles/layers/a.glb", Range="bytes=200-300")
    assert status == 416 and h["Content-Range"] == "bytes */100"


def test_no_traversal(base: str) -> None:
    for path in ["/tiles/../secret.txt", "/tiles/%2e%2e/secret.txt", "/../secret.txt"]:
        status, _, body = get(base + path)
        assert body != b"nope" and status == 404, path


def test_requires_tileset(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        make_server(tmp_path, tmp_path, port=0)


def test_never_cached_and_never_304(base: str) -> None:
    status, h, body = get(base + "/tiles/tileset.json")
    assert status == 200 and h["Cache-Control"] == "no-store"
    assert h["Last-Modified"] is None
    # A browser that cached a newer file from another product sends a later date.
    for hdrs in (
        {"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"},
        {"If-None-Match": '"x"'},
        {"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT", "Range": "bytes=0-9"},
    ):
        status, h, body = get(base + "/tiles/layers/a.glb", **hdrs)
        assert status in (200, 206), hdrs
        assert body == bytes(range(len(body))) and len(body) in (100, 10)
        assert h["Cache-Control"] == "no-store"
    status, _, body = get(base + "/", **{"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
    assert status == 200 and body == b"<html></html>"
