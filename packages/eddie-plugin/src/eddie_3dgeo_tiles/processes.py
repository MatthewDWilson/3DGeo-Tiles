# SPDX-License-Identifier: AGPL-3.0-or-later
"""The WPS process ``build`` (plan §7 M12), which EDDIE core namespaces to
``3dgeo_tiles.build`` on its single ``/wps`` endpoint.

The process queues the build on EDDIE's Celery worker and returns at once: the job
ID, and by reference the job's status URL and its tileset URL on the plugin's routes
(nothing serves PyWPS ``/outputs`` in EDDIE, and the build takes minutes to hours).
``supports_spatial_containment`` is not set: cache semantics are not designed yet.
"""

from __future__ import annotations

import json
import re
from typing import Any

from pywps import ComplexInput, ComplexOutput, Format, LiteralInput, LiteralOutput, Process

from eddie_3dgeo_tiles import __version__, config

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
LICENCE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]{0,63}$")
MAX_LICENCES = 16
GEOJSON = Format("application/geo+json", extension=".geojson")
GEOJSON_LEGACY = Format("application/vnd.geo+json", extension=".geojson")
JSON = Format("application/json", extension=".json")


def _literal(request: Any, name: str, default: str) -> str:
    values = request.inputs.get(name)
    if not values:
        return default
    return str(values[0].data).strip() or default


def build_request(request: Any) -> dict[str, Any]:
    """The core's ``BuildRequest`` from the WPS inputs (raises ValueError)."""
    aoi_text = request.inputs["aoi"][0].data
    aoi = json.loads(aoi_text) if isinstance(aoi_text, str | bytes) else aoi_text
    if not isinstance(aoi, dict) or "type" not in aoi:
        raise ValueError("aoi must be a GeoJSON Polygon, Feature or FeatureCollection")
    aoi_id = _literal(request, "aoi_id", "")
    if not SLUG_RE.match(aoi_id):
        raise ValueError("aoi_id must be a lower-case slug (a-z, 0-9, -)")
    profile = _literal(request, "profile", config.EnvVariable.THREEDGEO_DEFAULT_PROFILE)
    style = _literal(request, "style", "default")
    for name, value in (("profile", profile), ("style", style)):
        if not SLUG_RE.match(value):
            raise ValueError(f"{name} must be a registered ID")
    req: dict[str, Any] = {"aoi": aoi, "aoi_id": aoi_id, "profile": profile, "style": style}
    accepted = [str(v.data).strip() for v in request.inputs.get("accept_licences") or []]
    accepted = [a for a in accepted if a]
    if len(accepted) > MAX_LICENCES or not all(LICENCE_RE.match(a) for a in accepted):
        raise ValueError(f"accept_licences must be up to {MAX_LICENCES} licence IDs")
    if accepted:
        req["accept_licences"] = sorted(set(accepted))
    return req


def _handler(request: Any, response: Any) -> Any:
    from eddie_3dgeo_tiles.blueprint import _job_links, submit
    from eddie_3dgeo_tiles.tasks import TASK_NAME

    job_id = submit(build_request(request), TASK_NAME)
    links = _job_links(job_id)
    response.outputs["job_id"].data = job_id
    response.outputs["status"].url = links["status_url"]
    response.outputs["tileset"].url = links["tileset_url"]
    return response


def build_process() -> Process:
    return Process(
        _handler,
        identifier="build",
        title="Build 3D Tiles (3DGeo-Tiles)",
        abstract=(
            "Queue a 3DGeo-Tiles build for an area of interest: terrain, LOD2 buildings, "
            "transport, water and vegetation as OGC 3D Tiles 1.1 with feature metadata. "
            "Returns the job ID and, by reference, the job status and the tileset URL "
            "(available once the job has succeeded)."
        ),
        version=__version__,
        inputs=[
            ComplexInput(
                "aoi",
                "Area of interest (CRS84 GeoJSON polygon)",
                supported_formats=[GEOJSON, GEOJSON_LEGACY, JSON],
            ),
            LiteralInput("aoi_id", "AOI ID (lower-case slug)", data_type="string"),
            LiteralInput(
                "profile",
                "Source profile ID",
                data_type="string",
                min_occurs=0,
                default=config.EnvVariable.THREEDGEO_DEFAULT_PROFILE,
            ),
            LiteralInput(
                "style", "Style profile ID", data_type="string", min_occurs=0, default="default"
            ),
            LiteralInput(
                "accept_licences",
                "Restricted licence accepted for this product, e.g. CC-BY-NC-4.0 (repeat for "
                "several); a build that needs one not listed fails",
                data_type="string",
                min_occurs=0,
                max_occurs=MAX_LICENCES,
            ),
        ],
        outputs=[
            LiteralOutput("job_id", "Job ID", data_type="string"),
            ComplexOutput("status", "Job status", supported_formats=[JSON], as_reference=True),
            ComplexOutput(
                "tileset", "3D Tiles tileset", supported_formats=[JSON], as_reference=True
            ),
        ],
        store_supported=False,
        status_supported=False,
    )


#: EDDIE core collects this list and namespaces each identifier ("3dgeo_tiles.build").
processes = [build_process()]
