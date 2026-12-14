# SPDX-License-Identifier: AGPL-3.0-or-later
"""FastAPI app (plan §7 M11, design §13.1, ADR 0050).

- Bind to 127.0.0.1 by default (``3dgeo-tiles api``); every endpoint but ``health``
  needs ``Authorization: Bearer $THREEDGEO_API_TOKEN``. Without a token set the app
  refuses to start.
- Jobs run one at a time in a ``ProcessPoolExecutor`` (spawn), with state on disk
  (:mod:`three_dgeo_tiles.api.store`) and cancellation by a flag file checked between
  stages.
- Requests: inline CRS84 AOI (25 km² limit by default), registered profile and style
  IDs, a fixed option list; bodies over 1 MB are refused.
- Products are served from ``<data>/products`` with HTTP Range support; a static
  server or CDN in front is the production setup (docs/API.md).
"""

from __future__ import annotations

import hmac
import json
import multiprocessing
import os
from collections.abc import AsyncIterator, Callable
from concurrent.futures import Executor, ProcessPoolExecutor
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

from three_dgeo_tiles import __version__
from three_dgeo_tiles.api.store import JobStore, execute
from three_dgeo_tiles.config import data_dir
from three_dgeo_tiles.jobs import (
    ID_RE,
    MAX_AREA_KM2,
    MAX_REQUEST_BYTES,
    BuildRequest,
    RequestError,
    check_request,
    registry_root,
)

TOKEN_ENV = "THREEDGEO_API_TOKEN"
PREFIX = "/api/v1"


@dataclass
class Settings:
    token: str
    data_root: Path = field(default_factory=data_dir)
    max_area_km2: float = MAX_AREA_KM2
    max_request_bytes: int = MAX_REQUEST_BYTES
    workers: int | None = None  # pipeline workers inside a job (not jobs in parallel)
    #: Makes the job executor; one job at a time (plan §7 M11).
    executor: Callable[[], Executor] = field(
        default=lambda: ProcessPoolExecutor(
            max_workers=1, mp_context=multiprocessing.get_context("spawn")
        )
    )

    @classmethod
    def from_env(cls) -> Settings:
        token = os.environ.get(TOKEN_ENV, "")
        if not token:
            raise RuntimeError(f"set {TOKEN_ENV} to start the API")
        return cls(token=token)

    @property
    def jobs(self) -> Path:
        return self.data_root / "jobs"

    @property
    def products(self) -> Path:
        return self.data_root / "products"


def create_app(settings: Settings | None = None) -> FastAPI:
    s = settings or Settings.from_env()
    if not s.token:
        raise RuntimeError(f"set {TOKEN_ENV} to start the API")
    store = JobStore(s.jobs)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        store.recover()
        app.state.executor = s.executor()
        try:
            yield
        finally:
            app.state.executor.shutdown(wait=False, cancel_futures=True)

    app = FastAPI(title="3DGeo-Tiles", version=__version__, lifespan=lifespan)

    @app.middleware("http")
    async def limit_body(request: Request, call_next: Any) -> Any:
        size = request.headers.get("content-length")
        if size is not None and size.isdigit() and int(size) > s.max_request_bytes:
            return JSONResponse({"detail": "request body too large"}, status_code=413)
        return await call_next(request)

    def auth(authorization: Annotated[str | None, Header()] = None) -> None:
        scheme, _, given = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not hmac.compare_digest(given, s.token):
            raise HTTPException(401, "missing or wrong bearer token",
                                headers={"WWW-Authenticate": "Bearer"})  # fmt: skip

    Auth = Depends(auth)

    def public(status: dict[str, Any]) -> dict[str, Any]:
        out = {k: v for k, v in status.items() if k != "result"}
        out["status_url"] = f"{PREFIX}/jobs/{status['job_id']}"
        if "result" in status:
            res = {k: v for k, v in status["result"].items() if k != "product_dir"}
            env = res["environment_id"]
            res["environment_url"] = f"{PREFIX}/environments/{env}"
            res["tileset_url"] = f"{PREFIX}/environments/{env}/tileset.json"
            out["result"] = res
        return out

    def job(job_id: str) -> dict[str, Any]:
        try:
            return store.status(job_id)
        except (KeyError, ValueError) as exc:
            raise HTTPException(404, "no such job") from exc

    def product_dir(environment_id: str) -> Path:
        aoi_id, _, fp = environment_id.partition(".")
        if not ID_RE.match(aoi_id) or not fp.isalnum():
            raise HTTPException(404, "no such environment")
        d = s.products / aoi_id / fp
        if not (d / "manifest.json").is_file():
            raise HTTPException(404, "no such environment")
        return d

    @app.get(f"{PREFIX}/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "version": __version__}

    @app.post(f"{PREFIX}/environments", status_code=202, dependencies=[Auth])
    def submit(req: BuildRequest, request: Request) -> dict[str, Any]:
        try:
            area = check_request(req, s.max_area_km2)
        except RequestError as exc:
            raise HTTPException(422, str(exc)) from exc
        st = store.create(req)
        request.app.state.executor.submit(execute, str(s.jobs), st["job_id"], s.workers)
        return {**public(st), "aoi_area_km2": round(area, 3)}

    @app.get(f"{PREFIX}/jobs/{{job_id}}", dependencies=[Auth])
    def status(job_id: str) -> dict[str, Any]:
        return public(job(job_id))

    @app.post(f"{PREFIX}/jobs/{{job_id}}/cancel", dependencies=[Auth])
    def cancel(job_id: str) -> dict[str, Any]:
        job(job_id)
        return public(store.cancel(job_id))

    @app.get(f"{PREFIX}/environments/{{environment_id}}", dependencies=[Auth])
    def environment(environment_id: str) -> dict[str, Any]:
        d = product_dir(environment_id)
        manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        qa = d / "qa" / "qa-report.json"
        report = json.loads(qa.read_text(encoding="utf-8")) if qa.is_file() else {}
        return {
            "environment_id": environment_id,
            "tileset_url": f"{PREFIX}/environments/{environment_id}/tileset.json",
            "manifest": {k: v for k, v in manifest.items() if k != "files"},
            "qa_status": report.get("status"),
            "features": report.get("features"),
            "validator": report.get("validator"),
            "attribution": json.loads((d / "attribution.json").read_text(encoding="utf-8")),
        }

    @app.get(f"{PREFIX}/environments/{{environment_id}}/{{path:path}}", dependencies=[Auth])
    def asset(environment_id: str, path: str) -> FileResponse:
        d = product_dir(environment_id).resolve()
        f = (d / path).resolve()
        if not f.is_relative_to(d) or not f.is_file() or f.name.startswith("."):
            raise HTTPException(404, "no such file")
        return FileResponse(f)  # Starlette answers Range requests (206)

    @app.get(f"{PREFIX}/styles", dependencies=[Auth])
    def styles() -> list[dict[str, Any]]:
        out = []
        for p in sorted((registry_root() / "styles").glob("*.json")):
            if p.stem == "schema":
                continue
            doc = json.loads(p.read_text(encoding="utf-8"))
            ev = doc.get("evidence") or {}
            out.append(
                {
                    "id": p.stem,
                    "ref": f"{doc.get('id')}@{doc.get('version')}",
                    "scope": doc.get("scope"),
                    "provisional": bool(doc.get("provisional", False)),
                    "description": doc.get("description", ""),
                    "evidence": {
                        "confidence": ev.get("confidence"),
                        "sources": [x.get("source_id") for x in ev.get("sources", [])],
                        "not_observed": ev.get("not_observed", []),
                    }
                    if ev
                    else None,
                }
            )
        return out

    @app.get(f"{PREFIX}/sources", dependencies=[Auth])
    def sources(bbox: str | None = None) -> list[dict[str, Any]]:
        """Registered source profiles. With ``bbox`` (lon/lat), those whose region's
        CRS area of use contains it; per-source coverage is resolved by a job."""
        from pyproj import CRS

        from three_dgeo_tiles.crs import load_region
        from three_dgeo_tiles.sources.config import Profile, _read_yaml

        box = None
        if bbox is not None:
            try:
                box = [float(v) for v in bbox.split(",")]
                assert len(box) == 4
            except (ValueError, AssertionError) as exc:
                raise HTTPException(422, "bbox is minlon,minlat,maxlon,maxlat") from exc
        out = []
        for p in sorted((registry_root() / "config" / "sources" / "profiles").glob("*.yml")):
            prof = Profile.model_validate(_read_yaml(p))
            reg = load_region(prof.region)
            area = CRS.from_user_input(reg.horizontal_crs).area_of_use
            outside = (
                box is not None
                and area is not None
                and not (
                    area.west <= box[0] <= box[2] <= area.east
                    and area.south <= box[1] <= box[3] <= area.north
                )
            )
            if outside:
                continue
            out.append(
                {
                    "id": p.stem,
                    "description": prof.description,
                    "region": prof.region,
                    "sources": prof.sources,
                }
            )
        return out

    return app
