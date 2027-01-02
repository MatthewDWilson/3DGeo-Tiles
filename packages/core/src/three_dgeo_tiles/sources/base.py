# SPDX-License-Identifier: AGPL-3.0-or-later
"""Adapter interface and shared context (plan §5.7, §6.1).

Every adapter has two steps:

- ``resolve``: discover the concrete version and the asset list (small metadata
  requests only) and return a :class:`LockEntry`;
- ``acquire``: make every data asset of a lock entry present in the raw cache, with
  verified checksums, and return the entry with ``path``/``sha256``/``size`` filled.

``acquire`` must work from the lock alone; it never re-resolves "latest".
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from three_dgeo_tiles.aoi import Aoi
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import HttpClient, sha256_file
from three_dgeo_tiles.sources.lock import LockEntry


def _utc_now() -> str:
    return dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass
class Context:
    aoi: Aoi
    halo_m: float
    cache_root: Path  # $THREEDGEO_DATA_DIR/sources
    http: HttpClient
    now: Callable[[], str] = _utc_now
    #: Counts what acquire actually fetched (used to prove a --lock rerun downloads nothing).
    downloads: list[str] = field(default_factory=list)

    def source_dir(self, source_id: str, version: str) -> Path:
        provider = source_id.split(".", 1)[0]
        safe = version.replace("/", "_")
        return self.cache_root / provider / source_id / safe

    def rel(self, path: Path) -> str:
        return path.relative_to(self.cache_root).as_posix()


class Adapter(Protocol):
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry: ...

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry: ...


class CoverageError(RuntimeError):
    """A source does not cover enough of the AOI (plan §6.1, §8.4)."""


class SourceUnavailableError(RuntimeError):
    """A locked file is missing from the cache and the remote no longer has it."""


def base_entry(
    desc: SourceDescriptor, ctx: Context, version: Mapping[str, object]
) -> dict[str, object]:
    """Fields every lock entry shares, from the descriptor."""
    return {
        "source_id": desc.id,
        "adapter": desc.adapter,
        "role": desc.role,
        "version": version,
        "crs": desc.crs,
        "vertical_crs": desc.vertical_crs,
        "licence": desc.licence,
        **({"licence_terms": desc.licence_terms} if desc.licence_terms is not None else {}),
        **({"native_res_m": desc.native_res_m} if desc.native_res_m is not None else {}),
        "attribution": " ".join(desc.attribution.split()),
        "retrieved_at": ctx.now(),
    }


def ensure_cached(
    url: str, dest: Path, ctx: Context, *, sha256: str | None, size: int | None = None
) -> tuple[str, int]:
    """Reuse a cached file whose sha256 matches; otherwise download it (and record that)."""
    if dest.is_file() and sha256 is not None and sha256_file(dest) == sha256:
        return sha256, dest.stat().st_size
    ctx.downloads.append(url)
    return ctx.http.download(url, dest, sha256=sha256, size=size)
