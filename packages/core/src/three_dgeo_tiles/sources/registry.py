# SPDX-License-Identifier: AGPL-3.0-or-later
"""Resolve and acquire every source of a profile (plan §6.1); coverage report.

Optional sources (``required: false``) that fail to resolve, or need a key that
is not set, are skipped with a warning; required ones fail the run.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from three_dgeo_tiles import __version__
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.secrets import redact
from three_dgeo_tiles.sources.arcgis_image import ArcgisImage
from three_dgeo_tiles.sources.base import Adapter, Context
from three_dgeo_tiles.sources.cog_window import CogWindow
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor
from three_dgeo_tiles.sources.ept import Ept
from three_dgeo_tiles.sources.grid_tiles import GridTiles
from three_dgeo_tiles.sources.http import MissingCredentialError
from three_dgeo_tiles.sources.http_bulk_tiles import HttpBulkTiles
from three_dgeo_tiles.sources.http_file import HttpFile
from three_dgeo_tiles.sources.lds_wfs import LdsWfs
from three_dgeo_tiles.sources.local_file import LocalFile
from three_dgeo_tiles.sources.lock import LockEntry, SourceLock
from three_dgeo_tiles.sources.modelled_terrain import ModelledTerrain
from three_dgeo_tiles.sources.overpass import Overpass
from three_dgeo_tiles.sources.overture import Overture
from three_dgeo_tiles.sources.stac_api import StacApi
from three_dgeo_tiles.sources.stac_series import StacSeries
from three_dgeo_tiles.sources.stac_static import StacStatic
from three_dgeo_tiles.sources.tiles3d import Tiles3d
from three_dgeo_tiles.sources.tnm import Tnm
from three_dgeo_tiles.sources.udata import Udata
from three_dgeo_tiles.sources.url_cog import UrlCog
from three_dgeo_tiles.sources.zenodo_cog import ZenodoCog

log = get_logger(__name__)

ADAPTERS: dict[str, Adapter] = {
    "http_bulk_tiles": HttpBulkTiles(),
    "stac_static": StacStatic(),
    "stac_api": StacApi(),
    "stac_series": StacSeries(),
    "udata": Udata(),
    "tiles3d": Tiles3d(),
    "overture": Overture(),
    "overpass": Overpass(),
    "local_file": LocalFile(),
    "lds_wfs": LdsWfs(),
    "grid_tiles": GridTiles(),
    "zenodo_cog": ZenodoCog(),
    "ept": Ept(),
    "tnm": Tnm(),
    "http_file": HttpFile(),
    "cog_window": CogWindow(),
    "arcgis_image": ArcgisImage(),
    "url_cog": UrlCog(),
    "modelled_terrain": ModelledTerrain(),
}


class SourceError(RuntimeError):
    pass


@dataclass
class ResolveResult:
    lock: SourceLock
    skipped: dict[str, str] = field(default_factory=dict)  # source id -> reason


def _adapter(desc: SourceDescriptor) -> Adapter:
    if desc.adapter not in ADAPTERS:
        raise SourceError(f"{desc.id}: adapter {desc.adapter!r} is not implemented yet")
    return ADAPTERS[desc.adapter]


def resolve_sources(profile: Profile, descs: list[SourceDescriptor], ctx: Context) -> ResolveResult:
    entries: list[LockEntry] = []
    skipped: dict[str, str] = {}
    for desc in descs:
        try:
            if desc.credential is not None and not desc.required:
                # Fail fast (and quietly) on a missing optional key.
                from three_dgeo_tiles.secrets import is_set

                if not is_set(desc.credential.env):
                    raise MissingCredentialError(f"{desc.credential.env} is not set")
            entry = _adapter(desc).resolve(desc, ctx)
        except Exception as exc:
            reason = redact(f"{type(exc).__name__}: {exc}")
            if desc.required:
                raise SourceError(f"{desc.id}: {reason}") from None
            log.warning("optional source skipped", source=desc.id, reason=reason)
            skipped[desc.id] = reason
            continue
        log.info("resolved", source=desc.id, assets=len(entry.assets), coverage=entry.coverage)
        entries.append(entry)
    lock = SourceLock(
        aoi_id=ctx.aoi.aoi_id,
        aoi_sha256=ctx.aoi.sha256,
        halo_m=ctx.halo_m,
        profile=profile.id,
        generator=f"3dgeo-tiles {__version__}",
        entries=entries,
        region=profile.region,
    )
    return ResolveResult(lock, skipped)


def acquire_sources(
    lock: SourceLock, descs: Mapping[str, SourceDescriptor], ctx: Context
) -> SourceLock:
    """Make every locked asset present and verified. Never re-resolves."""
    if lock.aoi_sha256 != ctx.aoi.sha256:
        raise SourceError("the lock was made for a different AOI (sha256 mismatch)")
    out = []
    for entry in lock.entries:
        desc = descs.get(entry.source_id)
        if desc is None:
            raise SourceError(f"lock names {entry.source_id}, which the profile does not define")
        if desc.adapter != entry.adapter:
            raise SourceError(f"{entry.source_id}: lock adapter {entry.adapter} != {desc.adapter}")
        out.append(_adapter(desc).acquire(entry, desc, ctx))
    return lock.model_copy(update={"entries": out})


def resolve_and_acquire(
    profile: Profile, descs: list[SourceDescriptor], ctx: Context
) -> ResolveResult:
    """A new lock: resolve, then acquire. An optional source that resolves but then fails
    to download (an HTTP 504, a timeout) is left out of the lock with a warning, as one
    that fails to resolve already is; a required source still stops the run. Acquiring
    an existing lock (:func:`acquire_sources`) stays strict: the lock pins the product."""
    res = resolve_sources(profile, descs, ctx)
    by_id = {d.id: d for d in descs}
    skipped = dict(res.skipped)
    kept = []
    for entry in res.lock.entries:
        one = res.lock.model_copy(update={"entries": [entry]})
        try:
            kept.extend(acquire_sources(one, by_id, ctx).entries)
        except Exception as exc:
            if by_id[entry.source_id].required:
                raise
            reason = redact(f"{type(exc).__name__}: {exc}")
            log.warning("optional source skipped", source=entry.source_id, reason=reason)
            skipped[entry.source_id] = reason
    return ResolveResult(res.lock.model_copy(update={"entries": kept}), skipped)


def add_sources(
    lock: SourceLock,
    profile: Profile,
    descs: Mapping[str, SourceDescriptor],
    source_ids: list[str],
    ctx: Context,
) -> SourceLock:
    """``lock`` with ``source_ids`` resolved, acquired and added; the other entries are
    untouched. An Overture source is pinned to the release the lock already uses, so
    every Overture extract of a build comes from one release."""
    if lock.aoi_sha256 != ctx.aoi.sha256:
        raise SourceError("the lock was made for a different AOI (sha256 mismatch)")
    have = {e.source_id for e in lock.entries}
    releases = sorted(
        {str(e.version.get("release")) for e in lock.entries if e.adapter == "overture"}
    )
    picked = []
    for sid in source_ids:
        if sid in have:
            raise SourceError(f"{sid} is already in the lock")
        desc = descs.get(sid)
        if desc is None or sid not in profile.sources:
            raise SourceError(f"{sid} is not a source of profile {profile.id}")
        if desc.adapter == "overture" and len(releases) == 1:
            desc = desc.model_copy(update={"params": {**desc.params, "release": releases[0]}})
        picked.append(desc)
    added = resolve_sources(profile, picked, ctx)
    if added.skipped:
        raise SourceError(f"could not resolve: {added.skipped}")
    extra = acquire_sources(added.lock.model_copy(update={"aoi_id": lock.aoi_id}),
                            {d.id: d for d in picked}, ctx)  # fmt: skip
    return lock.model_copy(update={"entries": [*lock.entries, *extra.entries]})


def coverage_markdown(result: ResolveResult) -> str:
    lock = result.lock
    lines = [
        f"# Source coverage: {lock.aoi_id}",
        "",
        f"Profile `{lock.profile}`, halo {lock.halo_m:g} m. Coverage is the share of the AOI "
        "polygon's area inside the source's footprint (tile index or STAC capture area); "
        "`n/a` where the source publishes no footprint (Overture is global).",
        "",
        "| Source | Role | Version | Assets | Coverage |",
        "|---|---|---|---|---|",
    ]
    for e in sorted(lock.entries, key=lambda e: e.source_id):
        version = (
            e.version.get("release")
            or e.version.get("collection_id")
            or e.version.get("collection")
            or e.version.get("version")
            or e.version.get("dataset")
            or e.version.get("tileset_version")
        )
        data = [a for a in e.assets if a.role == "data"]
        cov = "n/a" if e.coverage is None else f"{100 * e.coverage:.2f}%"
        lines.append(f"| `{e.source_id}` | {e.role} | `{version}` | {len(data)} | {cov} |")
    if result.skipped:
        lines += ["", "Skipped optional sources:", ""]
        lines += [f"- `{k}`: {v}" for k, v in sorted(result.skipped.items())]
    return "\n".join(lines) + "\n"


def merge_into(existing: SourceLock, new: SourceLock) -> SourceLock:
    """``existing`` with ``new``'s entries added, replacing entries of the same source.

    Every other entry is kept exactly as locked, so adding one source (``acquire
    --only``) re-resolves nothing else, and stages that do not read it keep their
    fingerprints (ADR 0057)."""
    if (existing.aoi_id, existing.aoi_sha256) != (new.aoi_id, new.aoi_sha256):
        raise SourceError("acquire --only: the existing lock is for another AOI")
    replaced = {e.source_id for e in new.entries}
    kept = [e for e in existing.entries if e.source_id not in replaced]
    return existing.model_copy(update={"entries": [*kept, *new.entries]})


def write_outputs(result: ResolveResult, out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    lock_path = out_dir / "source_lock.json"
    result.lock.write(lock_path)
    cov = out_dir / "coverage.md"
    cov.write_text(coverage_markdown(result), encoding="utf-8")
    return lock_path, cov
