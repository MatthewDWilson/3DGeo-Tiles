# SPDX-License-Identifier: AGPL-3.0-or-later
"""End-to-end run of a user-supplied AOI through EDDIE (R5 check, issue #21).

A user's polygon (GeoJSON, as drawn or uploaded) goes to EDDIE's single ``/wps``
(``3dgeo_tiles.build``) with a registered source profile. The build runs on EDDIE's
Celery worker against live sources, and the product then appears in EDDIE's Terria
catalogue. The same request is then submitted again to measure the cache: the source
lock is reused and nothing is downloaded again.

Usage (on the development workstation, EDDIE stack up, under the heavy-job lock):

    3dgeo-heavy pixi run python scripts/eddie_user_aoi.py --aoi <aoi.geojson> \\
        --aoi-id mataura --profile nz-southland [--no-repeat]

Writes ``$THREEDGEO_DATA_DIR/m12/<aoi_id>/run-<stamp>.json``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eddie_live_test as live

live.BUILD_TIMEOUT = 4 * 3600.0
DATA = "/stored_data/3dgeo-tiles"


def du(path: str) -> int | None:
    r = subprocess.run(
        ["docker", "exec", live.WORKER, "du", "-sb", path], text=True, capture_output=True
    )
    return int(r.stdout.split()[0]) if r.returncode == 0 and r.stdout else None


def job_log_lines(job_id: str, pattern: str) -> list[str]:
    r = subprocess.run(
        [
            "docker",
            "exec",
            live.WORKER,
            "grep",
            "-E",
            pattern,
            f"{DATA}/eddie-jobs/{job_id}/build.log",
        ],
        text=True,
        capture_output=True,
    )
    return [line[:300] for line in r.stdout.splitlines()]


def one_run(client: httpx.Client, req: dict[str, Any], label: str) -> dict[str, Any]:
    t0 = time.monotonic()
    job_id = live.wps_execute(client, req)
    live.say(f"{label}: WPS accepted, job {job_id} ({time.monotonic() - t0:.1f} s)")
    doc = live.wait_job(client, job_id)
    wall = time.monotonic() - t0
    live.say(f"{label}: {doc.get('state')} in {wall:.0f} s")
    out: dict[str, Any] = {"job_id": job_id, "state": doc.get("state"), "wall_s": round(wall, 1)}
    result = doc.get("result") or {}
    out["result"] = {
        k: result.get(k)
        for k in ("product", "qa_status", "validator", "feature_counts", "tileset_url", "warnings")
    }
    if doc.get("state") != "SUCCESS":
        out["error"] = doc.get("error")
        out["log_tail"] = job_log_lines(job_id, "error|Error|failed")[-20:]
    out["cache_log"] = job_log_lines(
        job_id, "lock reused|acquire|cached|stage (skipped|cached|done)"
    )[:40]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--aoi", type=Path, required=True)
    ap.add_argument("--aoi-id", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--no-repeat", action="store_true", help="skip the second (cached) run")
    args = ap.parse_args()

    req = {"aoi": json.loads(args.aoi.read_text()), "aoi_id": args.aoi_id, "profile": args.profile}
    summary: dict[str, Any] = {"aoi_id": args.aoi_id, "profile": args.profile}
    env = {k: v for k, v in os.environ.items() if k != "THREEDGEO_REGISTRY_DIR"}
    env["THREEDGEO_REPO"] = str(live.REPO)
    live.say("bringing up backend and worker with the shipped registry")
    live.run([*live.COMPOSE, "up", "-d", "--no-build", "backend", "celery_worker"], env=env)
    client = httpx.Client(timeout=60)
    live.wait_healthy(client)

    before = {p: du(f"{DATA}/{p}") for p in ("sources", f"work/{args.aoi_id}")}
    summary["first"] = one_run(client, req, "first run")
    summary["cache_bytes"] = {
        "sources_before": before["sources"],
        "sources_after": du(f"{DATA}/sources"),
        "work": du(f"{DATA}/work/{args.aoi_id}"),
        "products": du(f"{DATA}/products/{args.aoi_id}"),
    }
    if summary["first"]["state"] == "SUCCESS":
        pid = f"{args.aoi_id}.{summary['first']['result']['product']}"
        cat = live.get(client, "/terria-catalog.json").json()
        items = [
            m
            for g in cat.get("catalog", [])
            if g.get("name") == "3D Tiles (3DGeo-Tiles)"
            for m in g.get("members", [])
        ]
        summary["catalogue_item"] = next((m for m in items if pid in m.get("id", "")), None)
        r = live.get(client, f"/3dgeo-tiles/products/{pid}/tileset.json")
        summary["tileset_http"] = r.status_code
        if not args.no_repeat:
            summary["second"] = one_run(client, req, "second run (same AOI)")
            summary["cache_bytes"]["sources_after_second"] = du(f"{DATA}/sources")

    out = (
        Path(os.environ.get("THREEDGEO_DATA_DIR", "~/3dgeo-data")).expanduser()
        / "m12"
        / args.aoi_id
    )
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    (out / f"run-{stamp}.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    live.say(f"written to $THREEDGEO_DATA_DIR/m12/{args.aoi_id}/run-{stamp}.json")
    sys.exit(0 if summary["first"]["state"] == "SUCCESS" else 1)


if __name__ == "__main__":
    main()
