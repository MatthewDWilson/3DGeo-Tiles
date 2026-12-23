# SPDX-License-Identifier: AGPL-3.0-or-later
"""The tree library gallery page (``viewer/gallery/``, hub #47) on a two-model library."""

from __future__ import annotations

import functools
import http.server
import os
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from three_dgeo_tiles.serve import _Handler
from three_dgeo_tiles.vegetation import gallery as gal
from three_dgeo_tiles.vegetation import instancing as inst

REPO = Path(__file__).resolve().parents[4]
# as in conftest.py: SwiftShader WebGL, and no DISPLAY (WSLg)
CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
BROWSER_ENV = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
LOAD_TIMEOUT_MS = 300_000

STYLE = {"tree": {"crown_palette": [{"colour": "#4a6b3a", "weight": 1.0}]}}


@pytest.fixture(scope="module")
def gallery_url(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    tmp = tmp_path_factory.mktemp("gallery")
    built = tmp / "built"
    inst.write_library(
        [inst.GENERATED_MODELS["cabbage_tree"](), inst.GENERATED_MODELS["stump"]()], built, "9.9.9"
    )
    catalogue = {
        "models": {
            "cabbage_tree": {"genus": "Cordyline", "family": "Asparagaceae", "size": "small",
                             "regions": ["Oceania"], "season": ["leaf_on"], "licence": "CC-BY-4.0"},
        }
    }  # fmt: skip
    out = tmp / "out"
    gal.build_gallery(
        built, out, catalogue=catalogue, models_dir=None, style=STYLE,
        tree_models=[{"name": "cabbage_tree", "source": "generated", "evergreen": True},
                     {"name": "stump", "source": "generated", "state": "cut"}],
        page_dir=REPO / "viewer" / "gallery",
    )  # fmt: skip
    handler = functools.partial(_Handler, viewer_dir=out, product_dir=out)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    srv.shutdown()
    srv.server_close()


def test_gallery_page(gallery_url: str) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(LOAD_TIMEOUT_MS)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"{gallery_url}?test=1")
        ready = "window.__gallery && window.__gallery.ready"
        page.wait_for_function(ready)
        assert page.evaluate("window.__gallery.errors") == []
        # one option per place (plus the overview), grouped by region
        assert page.locator("#model option").count() == 3
        assert page.locator("#model optgroup").count() == 2
        page.click("#grouping button[data-value=family]")
        page.click("#season button[data-value=leaf_off]")
        page.click("#lod button[data-value=mid]")
        page.wait_for_function(ready)
        assert page.evaluate("window.__gallery.state.group") == "family"
        page.select_option("#model", label="Cordyline · cabbage_tree (8 m)")
        page.wait_for_function("window.__gallery.slot !== null")
        assert "Asparagaceae" in page.inner_text("#details")
        assert "leaf_strap.png" in page.inner_text("#details")  # texture credits
        assert "group=family" in page.url and "season=leaf_off" in page.url
        assert page.evaluate("window.__gallery.errors") == [] and errors == []
        browser.close()
