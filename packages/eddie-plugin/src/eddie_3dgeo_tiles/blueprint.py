# SPDX-License-Identifier: AGPL-3.0-or-later
"""HTTP routes under ``/3dgeo-tiles`` (plan §7 M12).

EDDIE core has no static file server and no 3D Tiles support (C11), so the plugin
serves products itself: explicit MIME types (``.glb`` is unknown to Python's
``mimetypes`` before 3.14), conditional and Range responses (``send_file``). Behind an
ingress the backend is at ``<EDDIE_PUBLIC_URL>/api``, so browsers use
``/api/3dgeo-tiles/...``. Responses carry no server paths.

Routes:

- ``GET  /3dgeo-tiles/products``: the published products (latest per AOI).
- ``GET  /3dgeo-tiles/products/<id>``: a product's manifest and URLs.
- ``GET  /3dgeo-tiles/products/<id>/<path>``: a product file (tileset, tiles, metadata, QA).
- ``POST /3dgeo-tiles/jobs``: queue a build request on the EDDIE worker; returns the job ID.
- ``GET  /3dgeo-tiles/jobs/<job_id>``: job state, step and result.
- ``POST /3dgeo-tiles/jobs/<job_id>/cancel``: stop the job before its next stage.
- ``GET  /3dgeo-tiles/jobs/<job_id>/<path>``: the files of the product the job published,
  so a job's tileset URL is known when the job is queued (the WPS output).
"""

from __future__ import annotations

import json
from http import HTTPStatus
from pathlib import Path
from typing import Any

from flask import Blueprint, Response, abort, jsonify, request, send_from_directory

from eddie_3dgeo_tiles import config, products
from eddie_3dgeo_tiles.logs import get_logger

log = get_logger(__name__)

blueprint = Blueprint("eddie_3dgeo_tiles", __name__, url_prefix=config.URL_PREFIX)

MAX_REQUEST_BYTES = 1_000_000
MIME_TYPES = {
    ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json",
    ".json": "application/json",
    ".geojson": "application/geo+json",
    ".parquet": "application/vnd.apache.parquet",
    ".gpkg": "application/geopackage+sqlite3",
    ".md": "text/markdown; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ktx2": "image/ktx2",
    ".bin": "application/octet-stream",
    ".subtree": "application/octet-stream",
}
#: Products are immutable (their directory name is their content fingerprint).
IMMUTABLE = "public, max-age=86400, immutable"


def _send(directory: Path, path: str, cache_control: str | None) -> Response:
    parts = Path(path).parts
    if not parts or any(p.startswith(".") for p in parts):
        abort(HTTPStatus.NOT_FOUND)
    mimetype = MIME_TYPES.get(Path(path).suffix.lower(), "application/octet-stream")
    resp = send_from_directory(directory, path, mimetype=mimetype, conditional=True)
    if cache_control:
        resp.headers["Cache-Control"] = cache_control
    return resp


def _product_doc(p: products.Product) -> dict[str, Any]:
    return {
        "id": p.id,
        "aoi_id": p.aoi_id,
        "product": p.fp16,
        "latest": p.latest,
        "tileset_url": config.plugin_url(f"/products/{p.id}/tileset.json"),
        "manifest": products.manifest(p),
    }


@blueprint.route("/products", methods=["GET"])
def list_products() -> Response:
    return jsonify({"products": [_product_doc(p) for p in products.latest_products()]})


@blueprint.route("/products/<product_id>", methods=["GET"])
def get_product(product_id: str) -> Response:
    p = products.product(product_id)
    if p is None:
        abort(HTTPStatus.NOT_FOUND)
    return jsonify(_product_doc(p))


@blueprint.route("/products/<product_id>/<path:path>", methods=["GET"])
def get_product_file(product_id: str, path: str) -> Response:
    p = products.product(product_id)
    if p is None:
        abort(HTTPStatus.NOT_FOUND)
    return _send(p.dir, path, IMMUTABLE)


def _celery() -> Any:
    from eddie.tasks import app

    return app


@blueprint.route("/jobs", methods=["POST"])
def submit_job() -> tuple[Response, int]:
    if (request.content_length or 0) > MAX_REQUEST_BYTES:
        abort(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not {"aoi", "aoi_id"} <= set(body):
        return jsonify({"error": "expected a JSON build request with aoi and aoi_id"}), 400
    from eddie_3dgeo_tiles.tasks import REQUEST_FIELDS, TASK_NAME

    unknown = sorted(set(body) - set(REQUEST_FIELDS))
    if unknown:
        return jsonify({"error": f"unknown request fields: {unknown}"}), 400
    body.setdefault("profile", config.EnvVariable.THREEDGEO_DEFAULT_PROFILE)
    job_id = submit(body, TASK_NAME)
    return jsonify(_job_links(job_id) | {"job_id": job_id, "state": "PENDING"}), 202


def submit(body: dict[str, Any], task_name: str) -> str:
    """Queue a build on EDDIE's worker; returns the job (task) ID."""
    result = _celery().send_task(task_name, args=[body])
    log.info("job queued", job=result.id, aoi_id=body.get("aoi_id"))
    return str(result.id)


def _job_links(job_id: str) -> dict[str, str]:
    return {
        "status_url": config.plugin_url(f"/jobs/{job_id}"),
        "tileset_url": config.plugin_url(f"/jobs/{job_id}/tileset.json"),
    }


@blueprint.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id: str) -> Response:
    if products.job_dir(job_id) is None:
        abort(HTTPStatus.NOT_FOUND)
    res = _celery().AsyncResult(job_id)
    state = str(res.state)
    status, result = products.job_files(job_id)
    doc: dict[str, Any] = {"job_id": job_id, "state": state, **_job_links(job_id)}
    if status:
        doc["step"] = status.get("step")
        doc["status"] = status.get("status")
        if status.get("error"):
            doc["error"] = status["error"]
    if result:
        doc["result"] = products.public_result(result)
    elif state == "FAILURE":
        doc["error"] = doc.get("error") or str(type(res.result).__name__)
    return jsonify(doc)


@blueprint.route("/jobs/<job_id>/cancel", methods=["POST"])
def cancel_job(job_id: str) -> tuple[Response, int]:
    d = products.job_dir(job_id)
    if d is None:
        abort(HTTPStatus.NOT_FOUND)
    if d.is_dir():
        (d / "cancel").touch()  # the core stops before its next stage
    _celery().control.revoke(job_id)  # a job still queued never starts
    return jsonify({"job_id": job_id, "cancel_requested": True}), 202


@blueprint.route("/jobs/<job_id>/<path:path>", methods=["GET"])
def get_job_file(job_id: str, path: str) -> Response:
    if products.job_dir(job_id) is None:
        abort(HTTPStatus.NOT_FOUND)
    p = products.job_product(job_id)
    if p is None:
        status, _ = products.job_files(job_id)
        body = json.dumps({"job_id": job_id, "status": (status or {}).get("status", "queued")})
        return Response(body, HTTPStatus.CONFLICT, mimetype="application/json")
    return _send(p.dir, path, None)
