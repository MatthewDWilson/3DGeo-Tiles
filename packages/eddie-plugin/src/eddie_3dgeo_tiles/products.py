# SPDX-License-Identifier: AGPL-3.0-or-later
"""Published products and plugin jobs on disk (read-only here).

The core publishes each product to ``<data>/products/<aoi_id>/<fp16>/`` and points
``<aoi_id>/latest.json`` at the one that passed QA (plan §5.6; atomic, so a failed
build never replaces a valid product). A product's ID is ``<aoi_id>.<fp16>``, as in
the standalone API. Plugin jobs live in ``<data>/eddie-jobs/<celery task id>/`` with
the core's job files (``request.json``, ``status.json``, ``result.json``, ``cancel``).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from eddie_3dgeo_tiles import config

PRODUCT_ID_RE = re.compile(r"^(?P<aoi>[a-z0-9][a-z0-9-]{0,62})\.(?P<fp>[0-9a-f]{16})$")
JOB_ID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


@dataclass(frozen=True)
class Product:
    id: str
    aoi_id: str
    fp16: str
    dir: Path
    latest: bool


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def product(product_id: str) -> Product | None:
    """The product with this ID, if it exists and has a manifest."""
    m = PRODUCT_ID_RE.match(product_id)
    if m is None:
        return None
    aoi_dir = config.products_dir() / m["aoi"]
    d = aoi_dir / m["fp"]
    if not (d / "manifest.json").is_file() or not (d / "tileset.json").is_file():
        return None
    latest = _read_json(aoi_dir / "latest.json") or {}
    return Product(product_id, m["aoi"], m["fp"], d, latest.get("product") == m["fp"])


def latest_products() -> list[Product]:
    """The product each AOI's ``latest.json`` points at (published and QA-passed),
    sorted by AOI ID."""
    root = config.products_dir()
    if not root.is_dir():
        return []
    out = []
    for aoi_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        latest = _read_json(aoi_dir / "latest.json") or {}
        fp = latest.get("product")
        if not isinstance(fp, str):
            continue
        p = product(f"{aoi_dir.name}.{fp}")
        if p is not None:
            out.append(p)
    return out


def manifest(p: Product) -> dict[str, Any]:
    return _read_json(p.dir / "manifest.json") or {}


def job_dir(job_id: str) -> Path | None:
    if JOB_ID_RE.match(job_id) is None:
        return None
    return config.jobs_dir() / job_id


def job_files(job_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """(status.json, result.json) of a plugin job; None where missing."""
    d = job_dir(job_id)
    if d is None:
        return None, None
    return _read_json(d / "status.json"), _read_json(d / "result.json")


def job_product(job_id: str) -> Product | None:
    """The product a succeeded job published."""
    _, result = job_files(job_id)
    if not result or not isinstance(result.get("environment_id"), str):
        return None
    return product(result["environment_id"])


def public_result(result: dict[str, Any]) -> dict[str, Any]:
    """A job result for HTTP responses: no server paths, plus the product's URLs."""
    out = {k: v for k, v in result.items() if k != "product_dir"}
    pid = result.get("environment_id")
    if isinstance(pid, str):
        out["product_url"] = config.plugin_url(f"/products/{pid}")
        out["tileset_url"] = config.plugin_url(
            f"/products/{pid}/{result.get('tileset', 'tileset.json')}"
        )
    return out
