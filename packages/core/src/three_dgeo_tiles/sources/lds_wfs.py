# SPDX-License-Identifier: AGPL-3.0-or-later
"""``lds_wfs``: a LINZ Data Service vector layer over the AOI, through WFS 2.0 (#46).

The LDS is live: a layer has no release to pin, so ``resolve`` records the query
(layer, bbox in the region CRS, filter; the date is ``retrieved_at``), and ``acquire`` pages
through ``GetFeature`` (``sortBy=id``, ``startIndex``), sorts the features by id and
writes one GeoJSON file whose sha256 goes in the lock. A rebuild from the lock uses
the cached file; if it is gone and the layer has changed since, acquire fails with a
checksum error instead of building from different data.

The key (``credential``, normally ``LINZ_DATA_SERVICE_API_KEY``) goes in the
``Authorization: key <value>`` header, never in a URL (spike 2026-12-13: the header
works on the WFS; the key is not needed in the ``services;key=`` path).
"""

from __future__ import annotations

import hashlib
import json
import urllib.parse
from typing import Any

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

WFS_URL = "https://data.linz.govt.nz/services/wfs"
PAGE = 1000
MAX_PAGES = 500  # 500 000 features: far beyond any city AOI


def cql(bbox: list[float], srs: str, geometry: str, where: str | None) -> str:
    box = f"BBOX({geometry},{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]},'{srs}')"
    return f"({where}) AND {box}" if where else box


def page_url(layer: int, srs: str, flt: str, start: int, count: int = PAGE) -> str:
    q = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeNames": f"layer-{layer}",
        "outputFormat": "application/json",
        "srsName": srs,
        "sortBy": "id",
        "count": str(count),
        "startIndex": str(start),
        "cql_filter": flt,
    }
    return f"{WFS_URL}?{urllib.parse.urlencode(q)}"


def collection(features: list[dict[str, Any]], srs: str) -> bytes:
    """Deterministic GeoJSON: features sorted by id, keys sorted, compact."""
    feats = sorted(features, key=lambda f: str(f.get("id")))
    doc = {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": srs}},
        "features": feats,
    }
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


class LdsWfs:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        srs = str(p.get("srs", desc.crs or "EPSG:2193"))
        bbox = [round(v, 2) for v in ctx.aoi.halo(ctx.halo_m).bounds]
        flt = cql(bbox, srs, str(p.get("geometry_column", "shape")), p.get("where"))
        # No date here: the fingerprint uses the version, and the sha256 pins the data.
        version = {"layer": int(p["layer"])}
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "service": WFS_URL,
                    "layer": int(p["layer"]),
                    "srs": srs,
                    "cql_filter": flt,
                    "halo_m": ctx.halo_m,
                },
                "assets": [LockedAsset(id=f"layer-{int(p['layer'])}", role="data")],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        q = entry.query
        asset = entry.assets[0]
        key = hashlib.sha256(str(q["cql_filter"]).encode()).hexdigest()[:12]
        dest = ctx.source_dir(desc.id, f"layer-{q['layer']}") / f"{key}.geojson"
        if dest.is_file() and asset.sha256 and sha256_file(dest) == asset.sha256:
            return self._with(entry, ctx.rel(dest), asset.sha256, dest.stat().st_size)
        features: list[dict[str, Any]] = []
        for k in range(MAX_PAGES):
            url = page_url(int(q["layer"]), str(q["srs"]), str(q["cql_filter"]), k * PAGE)
            ctx.downloads.append(f"{WFS_URL} layer-{q['layer']} page {k}")
            page = ctx.http.get_json(url, credential=desc.credential)["features"]
            features += page
            if len(page) < PAGE:
                break
        else:
            raise RuntimeError(f"{desc.id}: more than {MAX_PAGES * PAGE} features")
        data = collection(features, str(q["srs"]))
        sha = hashlib.sha256(data).hexdigest()
        if asset.sha256 and sha != asset.sha256:
            raise ChecksumError(
                f"{desc.id}: layer {q['layer']} has changed since it was locked "
                f"(sha256 {sha[:12]}… vs {asset.sha256[:12]}…); re-resolve without --lock"
            )
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        tmp.write_bytes(data)
        tmp.replace(dest)
        log.info("lds layer", source=desc.id, layer=q["layer"], features=len(features))
        return self._with(entry, ctx.rel(dest), sha, len(data))

    @staticmethod
    def _with(entry: LockEntry, path: str, sha: str, size: int) -> LockEntry:
        a = entry.assets[0].model_copy(
            update={"path": path, "sha256": sha, "size": size, "checksum_source": "download"}
        )
        return entry.model_copy(update={"assets": [a]})
