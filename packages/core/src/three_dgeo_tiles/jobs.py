# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build jobs (plan §7 M11, ADR 0050): one request in, one published product out.

:func:`run_build` is the single entry point that the standalone API (``api/``) and the
EDDIE plugin (M12) both call. A request names its AOI inline (CRS84 GeoJSON) and its
source profile and style by **registered ID** only, never by path; the options are a
fixed list of pipeline settings. The job then:

1. writes the AOI into its job directory;
2. reuses the AOI's source lock when it was made for the same AOI and profile and
   every asset is in the cache with its checksum; otherwise resolves and acquires;
3. runs the pipeline, calling ``check`` before each stage (cancellation, progress);
4. publishes the product (QA and validator) and returns its :class:`BuildResult`.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal

import shapely
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pyproj import Geod

from three_dgeo_tiles import licences
from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
#: Default AOI area limit (plan §7 M11).
MAX_AREA_KM2 = 25.0
#: The request body limit the API enforces (an inline AOI is the only large part).
MAX_REQUEST_BYTES = 1_000_000


class JobCancelledError(Exception):
    """Raised between stages when the job's cancel flag is set."""


class RequestError(ValueError):
    """A request that names something unknown or breaks a limit."""


class BuildOptions(BaseModel):
    """The pipeline settings a request may change (the human, #50: options such as
    parcel boundaries and building sources). Sources themselves come from the profile."""

    model_config = ConfigDict(extra="forbid")
    gpkg: bool = False
    validate_tiles: bool = True  # run the 3D Tiles validator (publish gate)
    mid_canopy: bool | None = None  # coarse canopy at L1-L2 (ADR 0049)
    unobserved_mode: Literal["drop", "flag", "procedural"] | None = None
    conflict_mode: Literal["drop", "flag", "procedural"] | None = None

    def overrides(self) -> dict[str, Any]:
        """Pipeline config overrides, deep-merged after the profile's."""
        out: dict[str, Any] = {}
        if self.gpkg:
            out["tiles"] = {"gpkg": True}
        if self.mid_canopy is not None:
            out["vegetation"] = {"mid_canopy": {"enabled": self.mid_canopy}}
        unobs: dict[str, Any] = {}
        if self.unobserved_mode is not None:
            unobs["mode"] = self.unobserved_mode
        if self.conflict_mode is not None:
            unobs["conflict_mode"] = self.conflict_mode
        if unobs:
            out["buildings"] = {"unobserved": unobs}
        return out


class BuildRequest(BaseModel):
    """Design §13.2, restricted: an inline AOI and registered IDs."""

    model_config = ConfigDict(extra="forbid")
    aoi: dict[str, Any] = Field(description="CRS84 GeoJSON: Polygon, Feature or collection")
    aoi_id: str = Field(description="Lower-case slug naming the AOI and its products")
    profile: str = Field(description="Registered source profile ID")
    style: str = Field("default", description="Registered style profile ID")
    options: BuildOptions = Field(default_factory=lambda: BuildOptions())
    accept_licences: list[str] = Field(
        default_factory=list,
        max_length=16,
        description=(
            "Restricted licences (non-commercial, share-alike, no derivatives) the "
            "requester accepts for this product, e.g. CC-BY-NC-4.0 (ADR 0105). A build "
            "that would use one not listed fails."
        ),
    )

    @field_validator("aoi_id", "profile", "style")
    @classmethod
    def _slug(cls, v: str) -> str:
        if not ID_RE.match(v):
            raise ValueError("must be a lower-case slug (a-z, 0-9, '-')")
        return v


class BuildResult(BaseModel):
    """Design §13.3, on completion."""

    environment_id: str  # <aoi_id>.<product fingerprint> (a slug has no dot)
    aoi_id: str
    product: str
    product_dir: str  # server-side path; the API leaves it out of responses
    tileset: str  # relative to the product directory
    qa_status: str
    validator: dict[str, Any]
    feature_counts: dict[str, int]
    attribution: list[dict[str, Any]]
    #: The product's restricted output licence (ADR 0105), absent when there is none.
    output_licence: dict[str, Any] | None = None
    warnings: list[str] = Field(default_factory=list)


REGISTRY_ENV = "THREEDGEO_REGISTRY_DIR"


def registry_root() -> Path:
    """Where registered profiles (``config/sources/profiles``) and styles (``styles``)
    live: ``$THREEDGEO_REGISTRY_DIR``, else the repository."""
    env = os.environ.get(REGISTRY_ENV)
    if env:
        return Path(env)
    root = repo_root()
    if root is None:
        raise RequestError("no registry: run inside the repository")
    return root


def profile_path(profile_id: str, root: Path | None = None) -> Path:
    p = (root or registry_root()) / "config" / "sources" / "profiles" / f"{profile_id}.yml"
    if not p.is_file():
        raise RequestError(f"unknown profile {profile_id!r}")
    return p


def style_path(style_id: str, root: Path | None = None) -> Path:
    from three_dgeo_tiles.style import AUTO_STYLES

    if style_id in AUTO_STYLES:  # P2-57: a pack per building (load_style knows the name)
        return Path(style_id)
    p = (root or registry_root()) / "styles" / f"{style_id}.json"
    if style_id == "schema" or not p.is_file():
        raise RequestError(f"unknown style {style_id!r}")
    return p


def aoi_area_km2(doc: dict[str, Any]) -> float:
    """Geodesic area of the request's AOI (WGS84)."""
    from three_dgeo_tiles.aoi import _polygon

    poly = _polygon(doc)
    area, _ = Geod(ellps="WGS84").geometry_area_perimeter(shapely.geometry.shape(poly))
    return abs(area) / 1e6


def check_request(req: BuildRequest, max_area_km2: float = MAX_AREA_KM2) -> float:
    """Raise :class:`RequestError` for unknown IDs or an AOI over the limit; returns
    the AOI's area in km²."""
    from three_dgeo_tiles.aoi import AoiError

    profile_path(req.profile)
    style_path(req.style)
    try:
        area = aoi_area_km2(req.aoi)
    except (AoiError, ValueError, KeyError, TypeError) as exc:
        raise RequestError(f"invalid AOI: {exc}") from exc
    if area > max_area_km2:
        raise RequestError(f"AOI is {area:.1f} km², over the {max_area_km2:g} km² limit")
    return area


def _cached(lock: Any, cache_root: Path) -> bool:
    """Every locked asset is in the cache with its recorded checksum."""
    from three_dgeo_tiles.sources.http import sha256_file
    from three_dgeo_tiles.sources.local_file import asset_path

    for e in lock.entries:
        for a in e.assets:
            p = asset_path(e, a, cache_root)
            if p is None:
                continue  # record-only: read over HTTP in prepare, never cached
            if not p.is_file() or not a.sha256 or sha256_file(p) != a.sha256:
                return False
    return True


def run_build(
    req: BuildRequest,
    job_dir: Path,
    *,
    check: Callable[[str], None] | None = None,
    workers: int | None = None,
    output_root: Path | None = None,
) -> BuildResult:
    """Run one build request to a published product (see module doc).

    ``check(step)`` is called before source resolution and before each stage; it may
    raise :class:`JobCancelledError`."""
    from three_dgeo_tiles import crs
    from three_dgeo_tiles.aoi import load_aoi
    from three_dgeo_tiles.pipeline.build import build_context, default_pipeline
    from three_dgeo_tiles.publish import publish
    from three_dgeo_tiles.sources.base import Context
    from three_dgeo_tiles.sources.config import _deep_merge, resolve_profile, style_sources
    from three_dgeo_tiles.sources.http import HttpClient
    from three_dgeo_tiles.sources.lock import SourceLock
    from three_dgeo_tiles.sources.registry import (
        acquire_sources,
        resolve_and_acquire,
        write_outputs,
    )

    def step(name: str) -> None:
        if check is not None:
            check(name)

    check_request(req)
    job_dir.mkdir(parents=True, exist_ok=True)
    aoi_path = job_dir / "aoi.geojson"
    aoi_path.write_text(json.dumps(req.aoi, sort_keys=True), encoding="utf-8")
    profile, descs = resolve_profile(profile_path(req.profile), extra=style_sources(req.style))
    profile = profile.model_copy(update={"aoi_id": req.aoi_id})
    crs.set_region(profile.region)
    aoi = load_aoi(aoi_path, req.aoi_id)
    cache = data_dir() / "sources"
    resolve_dir = data_dir() / "work" / req.aoi_id / "resolve"
    lock_path = resolve_dir / "source_lock.json"

    step("sources")
    lock = SourceLock.read(lock_path) if lock_path.is_file() else None
    if (
        lock is not None
        and lock.aoi_sha256 == aoi.sha256
        and lock.profile == profile.id
        and _cached(lock, cache)
    ):
        log.info("job: lock reused", aoi_id=req.aoi_id, sources=len(lock.entries))
    else:
        ctx = Context(aoi, profile.halo_m, cache, HttpClient())
        by_id = {d.id: d for d in descs}
        with ctx.http:
            if lock is not None and lock.aoi_sha256 == aoi.sha256 and lock.profile == profile.id:
                lock = acquire_sources(lock, by_id, ctx)
                lock.write(lock_path)
            else:
                res = resolve_and_acquire(profile, descs, ctx)
                write_outputs(res, resolve_dir)

    overrides = _deep_merge(profile.pipeline, req.options.overrides())
    bctx = build_context(
        aoi_path,
        lock_path,
        workers=workers,
        style_path=style_path(req.style),
        aoi_id=req.aoi_id,
        overrides=overrides,
    )
    try:
        bctx = licences.gate(bctx, req.accept_licences)
    except licences.LicenceGateError as exc:
        raise RequestError(f"licence not accepted: {exc}") from exc
    results = default_pipeline().run(bctx, before_stage=step)
    step("publish")
    product, report = publish(
        bctx, results, output_root or data_dir() / "products", validate=req.options.validate_tiles
    )
    return result_of(product, report)


def result_of(product: Path, report: dict[str, Any]) -> BuildResult:
    manifest = json.loads((product / "manifest.json").read_text(encoding="utf-8"))
    attribution = json.loads((product / "attribution.json").read_text(encoding="utf-8"))
    fp = product.name
    features = report.get("features", {})
    val = report.get("validator") or {}
    return BuildResult(
        environment_id=f"{manifest['aoi_id']}.{fp}",
        aoi_id=manifest["aoi_id"],
        product=fp,
        product_dir=str(product),
        tileset="tileset.json",
        qa_status=str(report.get("status", "unknown")),
        validator={k: val[k] for k in ("errors", "warnings", "infos") if k in val},
        feature_counts={str(k): int(v) for k, v in (features.get("by_type") or {}).items()},
        attribution=list(attribution.get("sources", [])),
        output_licence=attribution.get("output_licence"),
        warnings=[
            f"{t['id']}: {t['value']} vs {t['limit']}"
            for t in report.get("thresholds", [])
            if t.get("status") == "warn"
        ],
    )
