# SPDX-License-Identifier: AGPL-3.0-or-later
"""GPU check of the instancing spike views in Windows Edge (ADR 0082, owner's question 1).

Chromium inside WSL renders on the CPU (SwiftShader). This script serves the product from
WSL, launches the Windows Edge on the same machine (WSL2 forwards ``localhost``) with a
fresh temporary profile, and lets ``harness.html`` drive the viewer through the same
views as ``measure.py``. The page reports its WebGL renderer, frame rate, memory, picks
and canvas screenshots; the server counts requests per URL. Only the Edge processes that
use this run's temporary profile are stopped afterwards.

    pixi run python scripts/spike_instancing/measure_windows.py <product-dir> <out-dir> \\
        --cells nztm-q/3/6130/20234 nztm-q/3/6136/20233 --port 8790
"""

from __future__ import annotations

import argparse
import base64
import collections
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from functools import partial
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from measure import REPO, hedge_targets, targets

CMD = "/mnt/c/Windows/System32/cmd.exe"
POWERSHELL = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
EDGE_ARGS = (
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
    "--window-size=1320,900",
    "--new-window",
)


def _win(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=False).stdout.strip()


def main() -> None:
    from three_dgeo_tiles import serve

    ap = argparse.ArgumentParser()
    ap.add_argument("product", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--cells", nargs="+", required=True)
    ap.add_argument("--per-cell", type=int, default=4)
    ap.add_argument("--range", type=float, default=45.0)
    ap.add_argument("--pitch", type=float, default=-12.0)
    ap.add_argument("--fps-seconds", type=float, default=8.0)
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--timeout", type=float, default=1800.0)
    ap.add_argument("--uncapped", action="store_true", help="No vsync or frame-rate limit.")
    ap.add_argument("--query", default="", help="Viewer URL options, e.g. season=off.")
    ap.add_argument("--hedges", action="store_true", help="Aim at hedges, not trees.")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    pick = hedge_targets if a.hedges else targets
    views = {"views": pick(a.product, a.cells, a.per_cell), "range": a.range,
             "pitch": a.pitch, "fps_seconds": a.fps_seconds}  # fmt: skip

    viewer = Path(tempfile.mkdtemp(prefix="gpu-viewer-"))
    shutil.copytree(REPO / "viewer", viewer, dirs_exist_ok=True)
    shutil.copy(Path(__file__).with_name("harness.html"), viewer / "harness.html")
    (viewer / "__views.json").write_text(json.dumps(views))

    requests: collections.Counter[str] = collections.Counter()
    done = threading.Event()
    result: dict[str, Any] = {}

    class Handler(serve._Handler):  # type: ignore[name-defined,misc]
        def log_request(self, code: Any = "-", size: Any = "-") -> None:
            requests[self.path.split("?")[0]] += 1

        def do_POST(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            doc = json.loads(body or b"{}")
            if self.path == "/__shot":
                png = base64.b64decode(doc["png"].split(",", 1)[1])
                (a.out / f"view-{int(doc['k']):02d}.png").write_bytes(png)
            elif self.path == "/__report":
                result.update(doc)
                done.set()
            self.send_response(204)
            self.end_headers()

    handler = partial(Handler, viewer_dir=viewer.resolve(), product_dir=a.product.resolve())
    srv = serve._Server(("127.0.0.1", a.port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    tmp_win = _win([CMD, "/c", "echo %TEMP%"]).splitlines()[-1]
    profile = f"{tmp_win}\\3dgeo-gpu-check-{int(time.time())}"
    url = f"http://localhost:{a.port}/harness.html" + (f"?{a.query}" if a.query else "")
    extra = ("--disable-gpu-vsync", "--disable-frame-rate-limit") if a.uncapped else ()
    subprocess.Popen([EDGE, f"--user-data-dir={profile}", *EDGE_ARGS, *extra, url],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # fmt: skip
    ok = done.wait(a.timeout)
    # Stop only the Edge processes started with this run's own profile directory.
    tag = profile.rsplit("\\", 1)[-1]
    ps = (
        "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | "
        f"Where-Object {{ $_.CommandLine -like '*{tag}*' }} | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
    )
    _win([POWERSHELL, "-NoProfile", "-Command", ps])
    srv.shutdown()
    if not ok:
        sys.stderr.write("timed out waiting for the harness report\n")
        sys.exit(2)
    if "error" in result:
        sys.stderr.write(f"harness error: {result['error']}\n")
        sys.exit(3)

    lib_paths = ("/assets/spike/", "/assets/trees/", "/libraries/")  # spike, ADR 0086
    lib = {u: n for u, n in requests.items() if any(k in u for k in lib_paths)}
    result["product"] = a.product.name
    result["uncapped"] = a.uncapped
    result["library_requests"] = dict(sorted(lib.items()))
    result["library_fetched_once"] = bool(lib) and all(n == 1 for n in lib.values())
    result["detail_requests"] = sum(
        n for u, n in requests.items() if u.endswith((".trees.glb", ".patches.glb"))
    )
    result["repeated_requests"] = {u: n for u, n in requests.items() if n > 1}
    (a.out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    fps = [v["fps"] for v in result["views"]]
    sys.stdout.write(f"renderer: {result.get('renderer')}\n")
    for k, v in enumerate(result["views"]):
        sys.stdout.write(
            f"view {k}: fps {v['fps']} (p95 frame {v['frame_ms_p95']} ms) "
            f"pick {v['pick_ok']} mem {v['memory']['tileset'] / 1e6:.0f} MB\n"
        )
    sys.stdout.write(
        f"median fps {sorted(fps)[len(fps) // 2]}; min {min(fps)}; "
        f"library fetched once: {result['library_fetched_once']} ({len(lib)} files)\n"
    )
    shutil.rmtree(viewer, ignore_errors=True)


if __name__ == "__main__":
    main()
