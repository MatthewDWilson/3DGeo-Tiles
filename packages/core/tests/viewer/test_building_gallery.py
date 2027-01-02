# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building style gallery page (``viewer/building-gallery/``, ADR 0115) on the shipped
library."""

from __future__ import annotations

import functools
import http.server
import os
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from three_dgeo_tiles.buildings import gallery as gal
from three_dgeo_tiles.serve import _Handler

REPO = Path(__file__).resolve().parents[4]
# as in conftest.py: SwiftShader WebGL, and no DISPLAY (WSLg)
CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
BROWSER_ENV = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
LOAD_TIMEOUT_MS = 300_000


@pytest.fixture(scope="module")
def gallery(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[str, dict]]:
    out = tmp_path_factory.mktemp("building-gallery")
    doc = gal.build_gallery(out, REPO / "viewer" / "building-gallery")
    handler = functools.partial(_Handler, viewer_dir=out, product_dir=out)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/index.html", doc
    srv.shutdown()
    srv.server_close()


def test_building_gallery_page(gallery: tuple[str, dict]) -> None:
    from playwright.sync_api import sync_playwright

    url, doc = gallery
    pid = sorted(doc["packs"])[0]
    key = sorted(doc["packs"][pid]["looks"])[0]
    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(LOAD_TIMEOUT_MS)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        ready = "window.__gallery && window.__gallery.ready"
        page.goto(f"{url}?test=1")
        page.wait_for_function(ready)
        assert page.evaluate("window.__gallery.state.pack") == pid
        assert page.locator("#pack option").count() == len(doc["packs"])
        page.goto(f"{url}?test=1&pack={pid}&look={key}")
        page.wait_for_function(ready)
        assert page.evaluate("window.__gallery.state.look") == key
        assert doc["packs"][pid]["looks"][key]["label"] in page.inner_text("#details")
        assert page.evaluate("window.__gallery.errors") == [] and errors == []
        browser.close()
