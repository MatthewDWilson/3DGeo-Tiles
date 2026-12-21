# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Celery build task (plan §7 M12), registered on EDDIE's own Celery app.

The worker runs Celery with ``-P threads`` and the build is CPU- and memory-heavy,
and the core needs its own GDAL/PDAL stack (ADR 0060). So the task runs the core as
a subprocess, ``3dgeo-tiles build --request <json> --job-dir <dir>``, in the core's
own environment, one build at a time per data directory (a file lock). Task arguments
and results are JSON only.
"""

from __future__ import annotations

import fcntl
import json
import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Any

from eddie.tasks import OnFailureStateTask, app

from eddie_3dgeo_tiles import config, products
from eddie_3dgeo_tiles.logs import get_logger, redact

log = get_logger(__name__)

TASK_NAME = "eddie_3dgeo_tiles.build"
#: Request fields the core accepts (``three_dgeo_tiles.jobs.BuildRequest``); the core
#: validates them fully. ``accept_licences`` lists the restricted licences the requester
#: accepts (ADR 0105); a build that needs another fails with "licence not accepted: ...".
REQUEST_FIELDS = ("aoi", "aoi_id", "profile", "style", "options", "accept_licences")
#: Environment passed to the core: nothing else from the worker's environment (which
#: holds EDDIE's database, broker and GeoServer credentials) reaches the subprocess.
PASS_ENV = ("PATH", "LANG", "LC_ALL", "TZ", "TMPDIR")
PASS_ENV_PREFIXES = ("THREEDGEO_", "LINZ_")
BLOCK_ENV = ("THREEDGEO_API_TOKEN",)
POLL_SECONDS = 5.0


class BuildFailedError(RuntimeError):
    """The core reported a failed, cancelled or timed-out build."""


def core_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k in PASS_ENV}
    env.update(
        {
            k: v
            for k, v in os.environ.items()
            if k.startswith(PASS_ENV_PREFIXES) and k not in BLOCK_ENV
        }
    )
    env["THREEDGEO_DATA_DIR"] = str(config.data_dir())
    # The worker user's home may not exist or be writable (the EDDIE images' system
    # user), and DuckDB, matplotlib and npm write caches there.
    home = config.data_dir() / "home"
    home.mkdir(parents=True, exist_ok=True)
    env["HOME"] = str(home)
    return env


def write_request(job: Path, request: dict[str, Any]) -> Path:
    unknown = sorted(set(request) - set(REQUEST_FIELDS))
    if unknown:
        raise ValueError(f"unknown request fields: {unknown}")
    job.mkdir(parents=True, exist_ok=True)
    path = job / "request.json"
    path.write_text(json.dumps(request, sort_keys=True), encoding="utf-8")
    return path


def _read_status(job: Path) -> dict[str, Any]:
    status, _ = products.job_files(job.name)
    return status or {}


def run_core(
    job: Path, request_path: Path, progress: Any = None, timeout: float | None = None
) -> dict[str, Any]:
    """Run one build in the core's environment; returns its public result."""
    cmd = [
        config.EnvVariable.THREEDGEO_CLI,
        "build",
        "--request",
        str(request_path),
        "--job-dir",
        str(job),
    ]
    if config.EnvVariable.THREEDGEO_BUILD_WORKERS:
        cmd += ["--workers", str(int(config.EnvVariable.THREEDGEO_BUILD_WORKERS))]
    timeout = timeout or config.EnvVariable.THREEDGEO_BUILD_TIMEOUT
    lock_path = config.data_dir() / "build.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+", encoding="utf-8") as lock:
        if progress:
            progress({"step": "waiting"})
        fcntl.flock(lock, fcntl.LOCK_EX)  # one build at a time per data directory
        log.info("build started", job=job.name)
        with (job / "build.log").open("ab") as out:
            proc = subprocess.Popen(
                cmd,
                stdout=out,
                stderr=subprocess.STDOUT,
                env=core_env(),
                cwd=job,
                start_new_session=True,
            )
            deadline = time.monotonic() + timeout
            last_step = None
            while True:
                try:
                    rc = proc.wait(timeout=POLL_SECONDS)
                    break
                except subprocess.TimeoutExpired:
                    pass
                step = _read_status(job).get("step")
                if progress and step != last_step:
                    progress({"step": step})
                    last_step = step
                if time.monotonic() > deadline:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                    raise BuildFailedError(f"build timed out after {timeout:.0f} s")
    status = _read_status(job)
    _, result = products.job_files(job.name)
    if rc == 0 and result:
        log.info("build succeeded", job=job.name, product=result.get("environment_id"))
        return products.public_result(result)
    state = status.get("status") or f"exit {rc}"
    error = redact(str(status.get("error") or ""))
    log.warning("build did not succeed", job=job.name, state=state, error=error)
    raise BuildFailedError(f"build {state}: {error}" if error else f"build {state}")


@app.task(base=OnFailureStateTask, name=TASK_NAME, bind=True)
def build(self: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Build a 3DGeo-Tiles product from a request (``BuildRequest`` JSON).

    The Celery task ID is the job ID; the result is the core's ``BuildResult``
    without server paths, plus ``product_url`` and ``tileset_url``."""
    job_id = self.request.id
    job = products.job_dir(job_id)
    if job is None:
        raise ValueError("task ID is not a UUID")
    request_path = write_request(job, request)

    def progress(meta: dict[str, Any]) -> None:
        if not self.request.is_eager:
            self.update_state(state="PROGRESS", meta=meta)

    return run_core(job, request_path, progress)
