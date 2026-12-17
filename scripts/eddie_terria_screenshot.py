# SPDX-License-Identifier: AGPL-3.0-or-later
"""Screenshots of a plugin product in the EDDIE Terria frontend (plan §7 M12; design
§15.4: tileset and content URLs load in the target viewer).

    [TERRIA_ZOOM_STEPS=n] pixi run python scripts/eddie_terria_screenshot.py [PRODUCT_ID]

Opens Terria (``http://localhost:3001``) headless with the product's catalogue item
(``3dgeo-tiles-<product id>``, from EDDIE's ``/terria-catalog.json``) on the
workbench, waits for the tiles, and writes PNGs to
``$THREEDGEO_DATA_DIR/m12/screenshots/``. It also records the tile requests Terria made
to the plugin's routes and any failed ones. Without PRODUCT_ID it takes the first
product the plugin lists. Uses full Chromium in new-headless mode with SwiftShader
WebGL (the headless shell
has no WebGL on the development workstation).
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
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

TERRIA = os.environ.get("EDDIE_TERRIA_URL", "http://localhost:3001")
BACKEND = os.environ.get("EDDIE_BACKEND_URL", "http://localhost:5000")
WEBGL_PROBE = "() => !!document.createElement('canvas').getContext('webgl2')"
MAX_ATTEMPTS = 25
#: Without DISPLAY and WAYLAND_DISPLAY: with DISPLAY set, ANGLE's Vulkan back end calls
#: xcb_connect(), and WebGL fails whenever WSLg's X server is not up.
BROWSER_ENV = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
#: Wheel steps for the close-up after "Ideal zoom" (0: none); $TERRIA_ZOOM_STEPS.
ZOOM_STEPS = int(os.environ.get("TERRIA_ZOOM_STEPS", "0"))
CHROMIUM_ARGS = [
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
]


def wait_settled(requests: list[str], timeout: float = 240) -> None:
    """Wait until the tile requests stop growing (at least one GLB)."""
    deadline = time.monotonic() + timeout
    last = -1
    while time.monotonic() < deadline:
        time.sleep(10)
        n = len(requests)
        if n == last and any(".glb" in r for r in requests):
            return
        last = n


def cesium_failed(page: Any, console_errors: list[str], timeout: float = 90) -> bool:
    """Wait for Terria's 3D viewer; True if Cesium could not start."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        time.sleep(5)
        if any("Error constructing CesiumWidget" in e for e in console_errors):
            return True
        if page.locator(".cesium-widget canvas").count() > 0:
            time.sleep(10)  # an error may still follow the canvas
            return any("Error constructing CesiumWidget" in e for e in console_errors)
    return True


def main() -> None:
    products = httpx.get(f"{BACKEND}/3dgeo-tiles/products", timeout=30).json()["products"]
    pid = sys.argv[1] if len(sys.argv) > 1 else products[0]["id"]
    out = Path(os.environ.get("THREEDGEO_DATA_DIR", "~/3dgeo-data")).expanduser() / "m12"
    shots = out / "screenshots" / pid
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
    attempts = 0
    with sync_playwright() as p:
        while True:
            attempts += 1
            tile_requests.clear()
            failed.clear()
            console_errors.clear()
            # Full Chromium (new headless): the headless shell has no WebGL here. On the
            # development workstation SwiftShader's EGL start fails at random for some
            # launches ("eglInitialize SwANGLE failed"), so relaunch until a probe
            # context works.
            browser = p.chromium.launch(channel="chromium", args=CHROMIUM_ARGS, env=BROWSER_ENV)
            try:
                page = browser.new_page(viewport={"width": 1600, "height": 1000})
                page.goto("about:blank")
                webgl = bool(page.evaluate(WEBGL_PROBE))
            except PlaywrightError:  # the browser itself can die when the GPU start fails
                webgl = False
            if not webgl:
                browser.close()
                if attempts < MAX_ATTEMPTS:
                    continue
                raise RuntimeError(f"no WebGL in {attempts} browser launches")

            def on_response(r: Any) -> None:
                if "/3dgeo-tiles/" in r.url:
                    tile_requests.append(f"{r.status} {r.url}")

            page.on("response", on_response)
            page.on("requestfailed", lambda r: failed.append(r.url))
            page.on(
                "console", lambda m: console_errors.append(m.text) if m.type == "error" else None
            )
            page.goto(url, wait_until="domcontentloaded", timeout=120_000)
            # SwiftShader WebGL sometimes fails to start (Terria then falls back to 2D);
            # try again in a new browser.
            if cesium_failed(page, console_errors) and attempts < MAX_ATTEMPTS:
                browser.close()
                continue
            break
        # Without a Cesium ion token Terria reports that its terrain server is not
        # responding (expected on this instance) and uses the ellipsoid.
        for _ in range(3):
            ok = page.locator(".tjs-notification-window__wrapper").get_by_role("button", name="OK")
            if ok.count() == 0:
                break
            ok.first.click(timeout=10_000)
            time.sleep(2)
        page.get_by_role("button", name="Ideal zoom").first.click(timeout=30_000)
        wait_settled(tile_requests)
        page.screenshot(path=str(shots / "terria-product.png"))
        names = ["terria-product.png"]
        if ZOOM_STEPS:
            # Closer view: wheel-zoom towards the middle of the map (the AOI's centre after
            # "Ideal zoom"); Cesium zooms towards the cursor.
            page.mouse.move(985, 520)
            for _ in range(ZOOM_STEPS):
                page.mouse.wheel(0, -400)
                time.sleep(0.5)
            wait_settled(tile_requests)
            page.screenshot(path=str(shots / "terria-closeup.png"))
            names.append("terria-closeup.png")
        page.mouse.click(1000, 500)  # pick near the centre of the map: feature info
        time.sleep(10)
        page.screenshot(path=str(shots / "terria-pick.png"))
        names.append("terria-pick.png")
        browser.close()
    summary = {
        "product": pid,
        "terria": TERRIA,
        "start_url_item": item_id,
        "browser_attempts": attempts,
        "plugin_requests": len(tile_requests),
        "plugin_non_2xx": [r for r in tile_requests if not r.startswith(("200", "206", "304"))],
        "glb_requests": sum(".glb" in r for r in tile_requests),
        "failed_requests": failed[:20],
        "console_errors": console_errors[:20],
        "screenshots": [f"screenshots/{pid}/{n}" for n in names],
    }
    (shots / "terria-summary.json").write_text(json.dumps(summary, indent=1))
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
