# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plan §7 M12 test 4 and design §15.4: the plugin in the running EDDIE stack.

Heavy (it rebuilds nothing, but runs a build on the EDDIE worker): run it under
``3dgeo-heavy`` through ``scripts/eddie_plugin_tests.sh live``, after
``scripts/eddie_plugin_tests.sh build``.

1. Brings up the backend and worker with the overlay (``docker/compose.eddie.yml``),
   with a test registry that holds the fixture profile.
2. Seeds the fixture sources and lock into ``/stored_data/3dgeo-tiles``.
3. Queues the fixture build through EDDIE's ``/wps`` (``3dgeo_tiles.build``): a job ID
   comes back at once; the job runs on the existing worker.
4. Fetches the tileset, a layer tileset and a GLB (Range) through the backend, and the
   Terria catalogue.
5. Queues a build that fails (same AOI ID, a different AOI) and checks the valid
   product is still the published one.
6. Restarts the worker and checks the product is still served.
7. Scans every response and the backend and worker logs for the stack's credentials
   (inside the backend container; only counts are printed).
8. Checks the overlay adds no Redis or PostGIS.

Prints a result block and writes it as JSON to ``$THREEDGEO_DATA_DIR/m12/``.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx

from three_dgeo_tiles.pipeline.runner import load_pipeline_config
from three_dgeo_tiles.tiles.tileset import tiles_version

REPO = Path(__file__).resolve().parents[1]
EDDIE_DIR = Path(os.environ.get("EDDIE_DIR", "~/src/eddie")).expanduser()
BASE = os.environ.get("EDDIE_BACKEND_URL", "http://localhost:5000")
TERRIA_ORIGIN = "http://localhost:3001"
WORKER = "celery_worker_digital_twin"
BACKEND = "backend_digital_twin"
REGISTRY = "/stored_data/3dgeo-tiles/test-registry"
DATA = "/stored_data/3dgeo-tiles"
SEED = REPO / "packages" / "eddie-plugin" / "tests" / "seed_fixture.py"
BUILD_TIMEOUT = 3600.0

COMPOSE = [
    "docker",
    "compose",
    "-f",
    str(EDDIE_DIR / "docker-compose.yml"),
    "-f",
    str(REPO / "docker" / "compose.eddie.yml"),
    "--project-directory",
    str(EDDIE_DIR),
]

responses: list[str] = []
results: dict[str, Any] = {"checks": {}}


def say(msg: str) -> None:
    sys.stdout.write(f"[live] {msg}\n")
    sys.stdout.flush()


def check(name: str, ok: bool, detail: Any = None) -> None:
    results["checks"][name] = {"ok": bool(ok), "detail": detail}
    say(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail is not None else ""))
    if not ok:
        finish(1)


def finish(code: int) -> None:
    results["passed"] = code == 0 and all(c["ok"] for c in results["checks"].values())
    out = Path(os.environ.get("THREEDGEO_DATA_DIR", "~/3dgeo-data")).expanduser() / "m12"
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    (out / f"live-{stamp}.json").write_text(json.dumps(results, indent=1, sort_keys=True))
    say(
        f"result: {'PASSED' if results['passed'] else 'FAILED'} "
        f"({sum(c['ok'] for c in results['checks'].values())}/{len(results['checks'])} checks); "
        f"written to $THREEDGEO_DATA_DIR/m12/live-{stamp}.json"
    )
    sys.exit(code)


def run(cmd: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


def get(client: httpx.Client, path: str, **kw: Any) -> httpx.Response:
    r = client.get(path if path.startswith("http") else BASE + path, **kw)
    if "json" in r.headers.get("content-type", "") or "xml" in r.headers.get("content-type", ""):
        responses.append(r.text)
    return r


def wait_healthy(client: httpx.Client, timeout: float = 300) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if client.get(BASE + "/health-check").status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(3)
    raise TimeoutError("EDDIE backend not healthy")


def wait_job(client: httpx.Client, job_id: str) -> dict[str, Any]:
    deadline = time.monotonic() + BUILD_TIMEOUT
    last = None
    while time.monotonic() < deadline:
        doc = get(client, f"/3dgeo-tiles/jobs/{job_id}").json()
        if (doc.get("state"), doc.get("step")) != last:
            last = (doc.get("state"), doc.get("step"))
            say(f"job {job_id[:8]}: {doc.get('state')} {doc.get('step') or ''}")
        if doc.get("state") in ("SUCCESS", "FAILURE", "REVOKED"):
            return doc
        time.sleep(5)
    raise TimeoutError(job_id)


def wps_execute(client: httpx.Client, req: dict[str, Any]) -> str:
    inputs = (
        f"aoi={quote(json.dumps(req['aoi']))}@mimeType=application/geo%2Bjson;"
        f"aoi_id={req['aoi_id']};profile={req['profile']}"
    )
    r = get(
        client,
        "/wps?service=WPS&version=1.0.0&request=Execute"
        f"&identifier=3dgeo_tiles.build&DataInputs={inputs}",
    )
    m = re.search(r"<wps:LiteralData[^>]*>([0-9a-f-]{36})</wps:LiteralData>", r.text)
    if r.status_code != 200 or m is None:
        raise RuntimeError(f"WPS execute failed: {r.status_code} {r.text[:500]}")
    return m.group(1)


def scan_for_credentials(text: str) -> dict[str, int]:
    """Count occurrences of each credential-like variable's value (inside the backend
    container, which has the stack's env files); returns {name: count}."""
    code = (
        "import os, re, sys, json\n"
        "t = sys.stdin.read()\n"
        "pat = re.compile('(PASSWORD|SECRET|TOKEN|KEY)', re.I)\n"
        "print(json.dumps({k: t.count(v) for k, v in os.environ.items()"
        " if pat.search(k) and v and len(v) >= 4}))\n"
    )
    out = run(["docker", "exec", "-i", BACKEND, "/venv/bin/python", "-c", code], input=text)
    counts: dict[str, int] = json.loads(out.stdout)
    return counts


def _outer_ring(doc: dict[str, Any]) -> list[list[float]]:
    if doc.get("type") == "FeatureCollection":
        doc = doc["features"][0]
    if doc.get("type") == "Feature":
        doc = doc["geometry"]
    ring: list[list[float]] = doc["coordinates"][0]
    return ring


def main() -> None:
    t0 = time.monotonic()
    since = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    env = {**os.environ, "THREEDGEO_REPO": str(REPO), "THREEDGEO_REGISTRY_DIR": REGISTRY}
    say("bringing up backend and worker with the plugin overlay")
    run([*COMPOSE, "up", "-d", "--no-build", "backend", "celery_worker"], env=env)
    client = httpx.Client(timeout=60)
    wait_healthy(client)
    head = run(["git", "-C", str(EDDIE_DIR), "rev-parse", "--short", "HEAD"]).stdout.strip()
    results["eddie_checkout"] = head
    results["eddie_version"] = run(
        [
            "docker",
            "exec",
            BACKEND,
            "/venv/bin/python",
            "-c",
            "import eddie; print(eddie.__version__)",
        ]
    ).stdout.strip()

    # Overlay adds no Redis or PostGIS; one of each is running.
    services = run([*COMPOSE, "config", "--services"], env=env).stdout.split()
    images = run(["docker", "ps", "--format", "{{.Image}}"]).stdout.split()
    check(
        "no duplicate Redis or PostGIS",
        sum("redis" in i for i in images) == 1
        and sum("postgis" in i for i in images) == 1
        and sorted(
            s
            for s in services
            if s
            not in {
                "backend",
                "celery_worker",
                "db_postgres",
                "message_broker",
                "geoserver",
                "terria_map",
            }
        )
        == ["threedgeo_init"],
        {"services": services},
    )

    say("seeding the fixture sources and lock")
    seed = run(
        [
            "docker",
            "exec",
            "-i",
            WORKER,
            "bash",
            "-c",
            f"source /opt/3dgeo-tiles/activate.sh && python - {DATA} {REGISTRY}",
        ],
        input=SEED.read_text(),
    )
    req = json.loads(seed.stdout.strip().splitlines()[-1])

    # §15.4: a fixture request queues on the existing worker and returns a job ID (WPS).
    t_submit = time.monotonic()
    job_id = wps_execute(client, req)
    check(
        "WPS 3dgeo_tiles.build returns a job ID",
        True,
        {"job_id": job_id, "seconds": round(time.monotonic() - t_submit, 2)},
    )
    doc = wait_job(client, job_id)
    build_s = round(time.monotonic() - t_submit, 1)
    res = doc.get("result") or {}
    check(
        "fixture build succeeded on the EDDIE worker",
        doc["state"] == "SUCCESS"
        and res.get("qa_status") == "pass"
        and res.get("validator", {}).get("errors") == 0,
        {
            "seconds": build_s,
            "qa": res.get("qa_status"),
            "validator": res.get("validator"),
            "features": res.get("feature_counts"),
        },
    )
    results["build_seconds"] = build_s
    pid = res["environment_id"]
    results["product"] = pid

    # Tileset and content through the backend (plain and with Range), and CORS for Terria.
    ts_url = res["tileset_url"]
    ts = get(client, ts_url, headers={"Origin": TERRIA_ORIGIN})
    tileset = ts.json()
    child = tileset["root"]["children"][0]["content"]["uri"]
    layer_url = ts_url.rsplit("/", 1)[0] + "/" + child
    layer = get(client, layer_url).json()
    node = layer["root"]
    while "content" not in node:
        node = node["children"][0]
    glb_url = layer_url.rsplit("/", 1)[0] + "/" + node["content"]["uri"]
    glb = client.get(glb_url, headers={"Range": "bytes=0-11", "Origin": TERRIA_ORIGIN})
    check(
        "tileset, layer and GLB served through /3dgeo-tiles",
        ts.status_code == 200
        and tileset["asset"]["version"] == tiles_version(load_pipeline_config())
        and glb.status_code == 206
        and glb.content[:4] == b"glTF"
        and glb.headers["content-type"] == "model/gltf-binary",
        {
            "tileset": ts_url,
            "glb_status": glb.status_code,
            "cors": ts.headers.get("access-control-allow-origin"),
        },
    )
    results["cors_allow_origin"] = ts.headers.get("access-control-allow-origin")
    alias = get(client, f"/3dgeo-tiles/jobs/{job_id}/tileset.json")
    check("job tileset URL (WPS output) serves the product", alias.status_code == 200)
    cat = get(client, "/terria-catalog.json").json()["catalog"]
    urls = [
        m.get("url")
        for g in cat
        for m in g.get("members", [])
        if g.get("name", "").startswith("3D Tiles")
    ]
    check("Terria catalogue lists the product", ts_url in urls, {"urls": urls})

    # §15.4: failed builds do not overwrite a valid product.
    bad = json.loads(json.dumps(req))
    ring = _outer_ring(bad["aoi"])
    ring[1] = [ring[1][0] + 0.0005, ring[1][1]]
    r = client.post(BASE + "/3dgeo-tiles/jobs", json=bad)
    responses.append(r.text)
    bad_doc = wait_job(client, r.json()["job_id"])
    listed = [p["id"] for p in get(client, "/3dgeo-tiles/products").json()["products"]]
    still = get(client, ts_url).status_code
    check(
        "a failed build leaves the valid product published",
        bad_doc["state"] == "FAILURE" and pid in listed and still == 200,
        {"failed_job_error": (bad_doc.get("error") or "")[:200], "listed": listed},
    )

    # Test 4: restart the worker; the product persists (named volume).
    say("restarting the worker")
    run([*COMPOSE, "restart", "celery_worker"], env=env)
    wait_healthy(client)
    after = get(client, ts_url)
    job_after = get(client, f"/3dgeo-tiles/jobs/{job_id}").json()
    check(
        "product persists after a worker restart",
        after.status_code == 200 and job_after.get("state") == "SUCCESS",
        {"job_state_after_restart": job_after.get("state")},
    )

    # §15.4: credentials do not appear in responses or logs.
    logs = "".join(
        run(["docker", "logs", "--since", since, c]).stdout
        + run(["docker", "logs", "--since", since, c]).stderr
        for c in (BACKEND, WORKER)
    )
    job_files = run(
        [
            "docker",
            "exec",
            WORKER,
            "bash",
            "-c",
            f"cat {DATA}/eddie-jobs/*/build.log {DATA}/eddie-jobs/*/status.json",
        ]
    ).stdout
    counts = scan_for_credentials("\n".join(responses) + logs + job_files)
    check(
        "no credentials in responses or logs",
        all(v == 0 for v in counts.values()) and len(counts) > 0,
        {
            "variables_checked": sorted(counts),
            "matches": sum(counts.values()),
            "bytes_scanned": len("\n".join(responses) + logs + job_files),
        },
    )
    results["seconds"] = round(time.monotonic() - t0, 1)
    finish(0)


if __name__ == "__main__":
    main()
