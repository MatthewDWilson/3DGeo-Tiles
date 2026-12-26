# SPDX-License-Identifier: AGPL-3.0-or-later
"""``source_lock.json`` (plan §5.7).

The lock pins every source to a concrete version and every file to a sha256, so a
build with ``--lock`` never re-resolves "latest". URLs are stored with credentials
stripped; paths are relative to the raw cache root (``$THREEDGEO_DATA_DIR/sources``).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

from three_dgeo_tiles.licences import LicenceTerms

LOCK_VERSION = 1
#: Query parameters that may carry credentials; always removed from stored URLs.
CREDENTIAL_PARAMS = frozenset({"key", "api_key", "apikey", "token", "access_token", "sig"})


def strip_credentials(url: str) -> str:
    """Drop userinfo and credential-like query parameters from a URL."""
    parts = urlsplit(url)
    netloc = parts.hostname or ""
    if parts.port:
        netloc = f"{netloc}:{parts.port}"
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in CREDENTIAL_PARAMS]
    return urlunsplit((parts.scheme, netloc, parts.path, urlencode(query), ""))


class LockedAsset(BaseModel):
    model_config = ConfigDict(extra="forbid")
    #: Stable id within the source (tile name, STAC item id, Overture type ...).
    id: str
    url: str | None = None
    #: Cache-relative path when downloaded; None for record-only assets.
    path: str | None = None
    sha256: str | None = None
    size: int | None = None
    #: Where the expected checksum came from.
    checksum_source: Literal[
        "download", "stac_file_checksum", "publisher", "local_file", "none"
    ] = "none"
    #: STAC ``file:checksum`` (multihash) when the source publishes one.
    stac_file_checksum: str | None = None
    #: The publisher's own checksum, ``<sha1|md5|sha256>:<hex>`` (udata, ADR 0042).
    publisher_checksum: str | None = None
    role: Literal["data", "index", "metadata"] = "data"

    @field_validator("url")
    @classmethod
    def _no_credentials(cls, v: str | None) -> str | None:
        if v is not None and strip_credentials(v) != v:
            raise ValueError("lock URLs must not carry credentials")
        return v


class LockEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str
    adapter: str
    role: str
    #: Concrete version: OT collection, STAC collection id + items, Overture release ...
    version: dict[str, Any]
    crs: str | None = None
    vertical_crs: str | None = None
    licence: str
    #: Copied from the descriptor when it declares them (ADR 0105); absent otherwise.
    licence_terms: LicenceTerms | None = None
    attribution: str
    #: Grid spacing of a ground model source's own data, metres, copied from the
    #: descriptor (ADR 0128); absent in locks written before it and for other roles.
    native_res_m: float | None = None
    query: dict[str, Any] = Field(default_factory=dict)
    #: Share of the AOI area covered by this source, 0..1 (None if not computed).
    coverage: float | None = None
    retrieved_at: str
    assets: list[LockedAsset]


class SourceLock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lock_version: Literal[1] = 1
    aoi_id: str
    aoi_sha256: str
    halo_m: float
    profile: str
    generator: str
    entries: list[LockEntry]
    #: Region profile (``config/regions``, ADR 0039). Written for every region since
    #: 0.16.0 (ADR 0079); older NZ locks leave it out and are read as ``nz``.
    region: str | None = None

    def entry(self, source_id: str) -> LockEntry:
        for e in self.entries:
            if e.source_id == source_id:
                return e
        raise KeyError(source_id)

    def dumps(self) -> str:
        doc = self.model_dump(mode="json")
        doc["entries"] = sorted(doc["entries"], key=lambda e: e["source_id"])
        if doc.get("region") is None:
            doc.pop("region", None)
        for e in doc["entries"]:
            if e.get("licence_terms") is None:  # only where declared (ADR 0105)
                e.pop("licence_terms", None)
            if e.get("native_res_m") is None:  # only where declared (ADR 0128)
                e.pop("native_res_m", None)
            e["assets"] = sorted(e["assets"], key=lambda a: (a["role"], a["id"]))
        return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(self.dumps(), encoding="utf-8")
        tmp.replace(path)

    @classmethod
    def read(cls, path: Path) -> SourceLock:
        return cls.model_validate_json(path.read_text(encoding="utf-8"))


def lock_json_schema() -> dict[str, Any]:
    schema = SourceLock.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = "https://github.com/MatthewDWilson/3DGeo-Tiles/config/sources/lock.schema.json"
    return schema
