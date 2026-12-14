# SPDX-License-Identifier: AGPL-3.0-or-later
"""Job state on disk (ADR 0050): ``<root>/<job_id>/`` holds ``request.json``,
``status.json``, ``result.json`` when done, and a ``cancel`` flag file. Writes are
atomic, so the API process and the worker process can share it."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import tempfile
import time
from pathlib import Path
from typing import Any, Literal

from three_dgeo_tiles.jobs import BuildRequest, JobCancelledError, run_build
from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

State = Literal["queued", "running", "succeeded", "failed", "cancelled"]
FINAL: tuple[str, ...] = ("succeeded", "failed", "cancelled")


def request_fingerprint(req: BuildRequest) -> str:
    text = json.dumps(req.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def _write(path: Path, doc: dict[str, Any]) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
    Path(tmp).replace(path)


class JobStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    def dir(self, job_id: str) -> Path:
        if not job_id.startswith("job-") or not job_id[4:].isalnum():
            raise KeyError(job_id)
        return self.root / job_id

    def create(self, req: BuildRequest) -> dict[str, Any]:
        job_id = f"job-{secrets.token_hex(8)}"
        d = self.root / job_id
        d.mkdir()
        _write(d / "request.json", req.model_dump(mode="json"))
        status = {
            "job_id": job_id,
            "status": "queued",
            "aoi_id": req.aoi_id,
            "request_fingerprint": request_fingerprint(req),
            "step": None,
            "submitted": time.time(),
        }
        _write(d / "status.json", status)
        return status

    def status(self, job_id: str) -> dict[str, Any]:
        d = self.dir(job_id)
        if not (d / "status.json").is_file():
            raise KeyError(job_id)
        doc: dict[str, Any] = json.loads((d / "status.json").read_text(encoding="utf-8"))
        res = d / "result.json"
        if res.is_file():
            doc["result"] = json.loads(res.read_text(encoding="utf-8"))
        return doc

    def update(self, job_id: str, **fields: Any) -> None:
        d = self.dir(job_id)
        doc = json.loads((d / "status.json").read_text(encoding="utf-8"))
        doc.update(fields)
        _write(d / "status.json", doc)

    def cancel(self, job_id: str) -> dict[str, Any]:
        st = self.status(job_id)
        if st["status"] in FINAL:
            return st
        (self.dir(job_id) / "cancel").touch()
        if st["status"] == "queued":
            self.update(job_id, status="cancelled", finished=time.time())
        return self.status(job_id)

    def cancelled(self, job_id: str) -> bool:
        return (self.dir(job_id) / "cancel").exists()

    def recover(self) -> int:
        """After a restart: a job left running was interrupted (the worker is gone)."""
        n = 0
        for d in sorted(self.root.glob("job-*")):
            try:
                st = self.status(d.name)
            except (KeyError, ValueError):
                continue
            if st["status"] in ("queued", "running"):
                self.update(d.name, status="failed", error="interrupted by a restart")
                n += 1
        return n


def execute(root: str, job_id: str, workers: int | None = None) -> str:
    """Run one job (in the worker process). Returns its final state."""
    store = JobStore(Path(root))
    st = store.status(job_id)
    if st["status"] != "queued":
        return str(st["status"])
    req = BuildRequest.model_validate_json(
        (store.dir(job_id) / "request.json").read_text(encoding="utf-8")
    )
    store.update(job_id, status="running", started=time.time())

    def check(step: str) -> None:
        if store.cancelled(job_id):
            raise JobCancelledError(step)
        store.update(job_id, step=step)

    try:
        result = run_build(req, store.dir(job_id) / "work", check=check, workers=workers)
    except JobCancelledError as exc:
        store.update(job_id, status="cancelled", step=str(exc), finished=time.time())
        return "cancelled"
    except Exception as exc:  # the job records any failure
        log.warning("job failed", job_id=job_id, error=str(exc))
        store.update(job_id, status="failed", error=f"{type(exc).__name__}: {exc}",
                     finished=time.time())  # fmt: skip
        return "failed"
    _write(store.dir(job_id) / "result.json", result.model_dump(mode="json"))
    store.update(job_id, status="succeeded", step=None, finished=time.time())
    return "succeeded"
