# SPDX-License-Identifier: AGPL-3.0-or-later
"""Screenshots of a built building style gallery, for review on a phone (ADR 0115).

Usage (a heavy job: run it under ``3dgeo-heavy``)::

    3dgeo-heavy pixi run python scripts/catalogue/building_gallery_shots.py \
        --gallery DIR --out DIR [--pack ID ...]

For each pack: ``<pack>-overview.jpg`` and one ``<pack>-<class>-<look>.jpg`` per look, from
the page itself (headless Chromium with SwiftShader, as the viewer tests), 1280 x 800.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import sys
import threading
from pathlib import Path

from three_dgeo_tiles.serve import _Handler

CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
LOAD_TIMEOUT_MS = 300_000
READY = "window.__gallery && window.__gallery.ready"


def main(argv: list[str] | None = None) -> int:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--gallery", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pack", action="append", help="only these packs (default: all)")
    ap.add_argument("--panels", action="store_true", help="keep the side panels in the shots")
    a = ap.parse_args(argv)
    directory = a.gallery.expanduser()
    out = a.out.expanduser()
    out.mkdir(parents=True, exist_ok=True)
    doc = json.loads((directory / "gallery.json").read_text(encoding="utf-8"))
    handler = functools.partial(_Handler, viewer_dir=directory, product_dir=directory)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    extra = "" if a.panels else "&panels=0"
    written = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS, env=env)
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.set_default_timeout(LOAD_TIMEOUT_MS)
            for pid in sorted(doc["packs"]):
                if a.pack and pid not in a.pack:
                    continue
                views = [("overview", "")] + [
                    (key.replace("/", "-"), f"&look={key}")
                    for key in sorted(doc["packs"][pid]["looks"])
                ]
                for name, query in views:
                    page.goto(f"{base}?test=1&pack={pid}{query}{extra}")
                    page.wait_for_function(READY)
                    page.wait_for_timeout(1500)
                    errors = page.evaluate("window.__gallery.errors")
                    if errors:
                        sys.stderr.write(f"error: {pid} {name}: {errors}\n")
                        return 1
                    page.screenshot(path=str(out / f"{pid}-{name}.jpg"), type="jpeg", quality=88)
                    written += 1
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
    sys.stderr.write(f"{written} screenshots in {a.out}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
