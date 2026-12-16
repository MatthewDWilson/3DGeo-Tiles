# SPDX-License-Identifier: AGPL-3.0-or-later
"""Screenshots of a plugin product in the EDDIE Terria frontend (plan §7 M12; design
§15.4: tileset and content URLs load in the target viewer).

    pixi run python scripts/eddie_terria_screenshot.py [PRODUCT_ID]

Opens Terria (``http://localhost:3001``) headless with the product's catalogue item
(``3dgeo-tiles-<product id>``, from EDDIE's ``/terria-catalog.json``) on the
workbench, waits for the tiles, and writes PNGs to
``$THREEDGEO_DATA_DIR/m12/screenshots/``. It also records the tile requests Terria made
to the plugin's routes and any failed ones. Without PRODUCT_ID it takes the first
product the plugin lists. Uses the viewer suite's Chromium flags (SwiftShader WebGL).
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx
from playwright.sync_api import sync_playwright

TERRIA = os.environ.get("EDDIE_TERRIA_URL", "http://localhost:3001")
BACKEND = os.environ.get("EDDIE_BACKEND_URL", "http://localhost:5000")
CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]


def main() -> None:
    products = httpx.get(f"{BACKEND}/3dgeo-tiles/products", timeout=30).json()["products"]
    pid = sys.argv[1] if len(sys.argv) > 1 else products[0]["id"]
    out = Path(os.environ.get("THREEDGEO_DATA_DIR", "~/3dgeo-data")).expanduser() / "m12"
    shots = out / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    item_id = f"3dgeo-tiles-{pid}"
    start = {
        "version": "8.0.0",
        "initSources": [{"workbench": [item_id], "viewerMode": "3d", "focusWorkbenchItems": True}],
    }
    url = f"{TERRIA}/#start={quote(json.dumps(start))}"
    tile_requests: list[str] = []
    failed: list[str] = []
    console_errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})

        def on_response(r: Any) -> None:
            if "/3dgeo-tiles/" in r.url:
                tile_requests.append(f"{r.status} {r.url}")

        page.on("response", on_response)
        page.on("requestfailed", lambda r: failed.append(r.url))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        deadline = time.monotonic() + 180
        last = -1
        while time.monotonic() < deadline:  # until the tile requests settle
            time.sleep(10)
            n = len(tile_requests)
            if n == last and n > 0:
                break
            last = n
        page.screenshot(path=str(shots / "terria-product.png"))
        # The workbench item's info panel names the product and its attribution.
        page.keyboard.press("Escape")
        page.mouse.click(800, 520)  # pick near the centre: Terria's feature info
        time.sleep(8)
        page.screenshot(path=str(shots / "terria-pick.png"))
        browser.close()
    summary = {
        "product": pid,
        "terria": TERRIA,
        "start_url_item": item_id,
        "plugin_requests": len(tile_requests),
        "plugin_non_2xx": [r for r in tile_requests if not r.startswith(("200", "206", "304"))],
        "glb_requests": sum(".glb" in r for r in tile_requests),
        "failed_requests": failed[:20],
        "console_errors": console_errors[:20],
        "screenshots": ["terria-product.png", "terria-pick.png"],
    }
    (out / "terria-summary.json").write_text(json.dumps(summary, indent=1))
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
