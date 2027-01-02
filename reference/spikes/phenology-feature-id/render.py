import functools, http.server, sys, threading
from pathlib import Path
import numpy as np
from PIL import Image
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "packages/core/tests/viewer"))
from conftest import BROWSER_ENV, CHROMIUM_ARGS
from playwright.sync_api import sync_playwright
site = Path(sys.argv[1]); out = Path(sys.argv[2])
CES = REPO / "tools/node/node_modules/cesium/Build/Cesium"
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split("?")[0]
        if p.startswith("/cesium/"): return str(CES / p[len("/cesium/"):])
        if p.startswith("/data/"): return str(site / p[len("/data/"):])
        return str(site / (p.lstrip("/") or "index.html"))
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
logs = []
with sync_playwright() as p:
    b = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
    page = b.new_page(viewport={"width": 900, "height": 500})
    page.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
    page.goto(f"http://127.0.0.1:{srv.server_address[1]}/", wait_until="domcontentloaded")
    page.wait_for_function("window.__ready === true", timeout=300000)
    sys.stdout.write(f"error: {page.evaluate('window.__err')}\n")
    page.screenshot(path=str(out))
    b.close()
srv.shutdown()
for l in logs[-8:]: sys.stdout.write("%s\n" % l[:300])
a = np.asarray(Image.open(out).convert("RGB")).astype(int)
mask = (a[..., 1] < 40) & (a[..., 2] < 40) & (a[..., 0] > 20)   # reddish, no green/blue
ys, xs = np.nonzero(mask)
sys.stdout.write(f"red pixels {mask.sum()}\n")
if mask.sum():
    reds = sorted(set((a[mask][:, 0] // 8 * 8).tolist()))
    sys.stdout.write(f"distinct red levels (binned): {reds[:20]}\n")
    for lo, hi in ((0, 300), (300, 600), (600, 900)):
        sel = mask[:, lo:hi]
        if sel.sum(): sys.stdout.write(f"x {lo}-{hi}: mean red {a[:, lo:hi][sel][:, 0].mean():.0f}, n={sel.sum()}\n")
