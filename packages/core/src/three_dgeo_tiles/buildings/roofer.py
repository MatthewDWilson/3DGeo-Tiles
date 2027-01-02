# SPDX-License-Identifier: AGPL-3.0-or-later
"""roofer batch runner (plan §6.6 steps 1-3, ADR 0016).

roofer 1.1.0-beta.2 is a pinned release binary (``scripts/install_roofer.sh``), run as a
separate program. Each batch is the footprints owned by one L2 cell, written to a
GeoPackage in the region's horizontal CRS (``crs.horizontal_crs()``) with
``feature_id``, plus the reclassified LAZ tiles that overlap them; roofer writes
CityJSONSeq (LoD 1.2 and 2.2) to the batch directory.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import geopandas as gpd
import pdal
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

ROOFER_VERSION = "1.1.0-beta.2"
#: sha256 of the release tarball (GitHub asset digest); see scripts/install_roofer.sh.
ROOFER_SHA256 = "d9535d349c20ec87e2b7525e9bbe48b84a5913d67c65e77005a855eecb1b17a1"
#: Context around a batch when choosing LAZ tiles (roofer uses a 4 m ground buffer).
LAZ_MARGIN_M = 20.0
#: A batch that takes longer than base + per-building seconds + the largest-footprint
#: term is an error. roofer's time grows faster than linearly with a footprint's area:
#: a 33,738 m2 Christchurch building alone took 574 s, its 163 batch-mates 28 s.
BATCH_TIMEOUT_BASE_S = 300.0
BATCH_TIMEOUT_PER_BUILDING_S = 2.0
BATCH_TIMEOUT_PER_LARGEST_M2_S = 0.03


def batch_timeout(areas_m2: list[float]) -> float:
    """Seconds a batch of footprints with these areas may take."""
    largest = max(areas_m2, default=0.0)
    return (
        BATCH_TIMEOUT_BASE_S
        + BATCH_TIMEOUT_PER_BUILDING_S * len(areas_m2)
        + BATCH_TIMEOUT_PER_LARGEST_M2_S * largest
    )


#: Seconds roofer gets to exit after logging "Finished serialization" (ADR 0016).
EXIT_GRACE_S = 30.0


class RooferError(RuntimeError):
    pass


def roofer_path() -> Path:
    env = os.environ.get("THREEDGEO_ROOFER")
    if env:
        return Path(env)
    root = repo_root()
    if root is not None and (root / "tools" / "bin" / "roofer").exists():
        return root / "tools" / "bin" / "roofer"
    found = shutil.which("roofer")
    if found:
        return Path(found)
    raise RooferError("roofer not found: run scripts/install_roofer.sh (pixi run install-roofer)")


def roofer_version(path: Path | None = None) -> str:
    with tempfile.TemporaryDirectory(prefix="roofer-") as cwd:  # roofer writes a log here
        out = subprocess.run(
            [str(path or roofer_path()), "--version"],
            capture_output=True,
            text=True,
            check=True,
            cwd=cwd,
        ).stdout
    # "roofer 1.1.0-beta.2 (4c7e18312c4e...)"
    parts = out.split()
    return parts[1] if len(parts) > 1 else out.strip()


def laz_bounds(path: Path) -> tuple[float, float, float, float]:
    q = pdal.Reader.las(filename=str(path)).pipeline().quickinfo["readers.las"]["bounds"]
    return (q["minx"], q["miny"], q["maxx"], q["maxy"])


def run_batch(job: dict[str, Any]) -> dict[str, Any]:
    """Run roofer on one batch. ``job``: ``dir``, ``footprints`` ({feature_id: WKB hex}),
    ``laz`` (paths), ``jobs`` (threads), ``roofer``. Returns the output file and timing."""
    out_dir = Path(job["dir"])
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    ids = sorted(job["footprints"])
    gdf = gpd.GeoDataFrame(
        {"feature_id": ids},
        geometry=shapely.from_wkb([bytes.fromhex(job["footprints"][i]) for i in ids]),
        crs=crs.horizontal_crs(),
    )
    fp = out_dir / "footprints.gpkg"
    gdf.to_file(fp, driver="GPKG", layer="footprints")
    cmd = [
        job["roofer"],
        "--lod12",
        "--lod22",
        "--no-lod13",
        "--id-attribute",
        "feature_id",
        "--bld-class",
        "6",
        "--grnd-class",
        "2",
        "-j",
        str(job["jobs"]),
        *job["laz"],
        str(fp),
        str(out_dir / "out"),
    ]
    t0 = time.monotonic()
    timeout = job.get("timeout_s") or batch_timeout(gdf.geometry.area.tolist())
    code, output, wrote, hung = _run_roofer(
        cmd, out_dir, timeout, job.get("exit_grace_s", EXIT_GRACE_S)
    )
    seconds = time.monotonic() - t0
    (out_dir / "roofer.log").write_text(output, encoding="utf-8")
    if code != 0 and not hung:
        raise RooferError(f"roofer exited {code} for {out_dir.name}; see roofer.log")
    files = sorted((out_dir / "out").glob("*.city.jsonl"))
    if len(files) > 1:
        raise RooferError(f"{out_dir.name}: expected one CityJSONSeq file, got {len(files)}")
    if hung:
        # Killed after "Finished serialization": accept only a complete output.
        n = 0
        if files:
            with files[0].open(encoding="utf-8") as fh:
                n = sum(1 for line in fh if line.strip()) - 1
        if n != wrote:
            raise RooferError(f"{out_dir.name}: roofer hung with {n} of {wrote} buildings")
        log.warning("roofer hung at exit; killed", batch=out_dir.name, buildings=wrote)
    return {
        "cityjsonseq": str(files[0].relative_to(out_dir.parent)) if files else None,
        "buildings": len(ids),
        "laz_tiles": len(job["laz"]),
        "seconds": round(seconds, 2),
        "hung_at_exit": hung,
    }


_FINISHED = re.compile(r"Finished serialization: wrote (\d+) buildings")


def _run_roofer(
    cmd: list[str], cwd: Path, timeout: float, exit_grace: float
) -> tuple[int, str, int | None, bool]:
    """Run roofer, streaming its output. roofer 1.0.0 occasionally deadlocks on exit
    after writing everything (ADR 0016): once it has logged "Finished serialization"
    it gets ``exit_grace`` seconds, then it is killed. Returns (exit code, log,
    buildings written, killed-after-finishing)."""
    # roofer writes roofer.log.json into its working directory.
    proc = subprocess.Popen(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    lines: list[str] = []
    finished = threading.Event()
    wrote: list[int] = []

    def reader() -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            lines.append(line)
            m = _FINISHED.search(line)
            if m:
                wrote.append(int(m.group(1)))
                finished.set()

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    deadline = time.monotonic() + timeout
    hung = False
    while True:
        try:
            code = proc.wait(timeout=1.0)
            break
        except subprocess.TimeoutExpired:
            pass
        if finished.is_set():
            try:
                code = proc.wait(timeout=exit_grace)
                break
            except subprocess.TimeoutExpired:
                proc.kill()
                code = proc.wait()
                hung = True
                break
        if time.monotonic() > deadline:
            proc.kill()
            proc.wait()
            t.join(timeout=5)
            raise RooferError(f"roofer timed out after {timeout:.0f} s in {cwd.name}")
    t.join(timeout=5)
    return code, "".join(lines), (wrote[0] if wrote else None), hung


def laz_for(bounds: tuple[float, float, float, float], tiles: dict[str, list[float]]) -> list[str]:
    """LAZ paths whose bounds overlap ``bounds`` grown by ``LAZ_MARGIN_M``."""
    x0, y0, x1, y1 = bounds
    m = LAZ_MARGIN_M
    return sorted(
        p
        for p, b in tiles.items()
        if b[0] <= x1 + m and b[2] >= x0 - m and b[1] <= y1 + m and b[3] >= y0 - m
    )


def dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True)
