# SPDX-License-Identifier: AGPL-3.0-or-later
"""``http_file``: one file at a fixed URL that the publisher replaces in place, e.g. the
Swiss building register's daily cantonal extract (ADR 0076).

There is no release to pin, so the cached file and its sha256 are the replay record
(as for the LDS layers and udata datasets; METHODS §1). ``resolve`` downloads the file
(it is the version) and records its sha256 and size; ``acquire`` reuses the cached
file when the sha256 matches and otherwise downloads it again and checks the sha256
against the lock, so a changed upstream file fails loudly instead of changing a build.

Coverage: with ``params.points`` (``member``, ``x``, ``y``, optional ``sep``), the
file is a zip holding a delimited table of points (one per feature) in the source CRS;
coverage is the share of the AOI inside the convex hull of the points in the halo.
Without it, coverage is not measured and recorded as 1.0.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Any

import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)


def zip_points(
    path: Path, member: str, x: str, y: str, sep: str = "\t", src_crs: str | None = None
) -> tuple[Any, Any]:
    """The x and y columns of a delimited table inside a zip, in the processing CRS."""
    import numpy as np
    import pandas as pd

    with zipfile.ZipFile(path) as z, z.open(member) as f:
        df = pd.read_csv(f, sep=sep, usecols=[x, y], low_memory=False)
    df = df.dropna()
    xs, ys = df[x].to_numpy(float), df[y].to_numpy(float)
    if src_crs and src_crs != crs.horizontal_crs():
        t = crs.to_projected(src_crs)
        xs, ys = t.transform(xs, ys)
    return np.asarray(xs), np.asarray(ys)


def points_coverage(xs: Any, ys: Any, aoi: Any, halo: Any) -> float:
    """Share of ``aoi`` inside the convex hull of the points within ``halo``."""
    inside = shapely.contains_xy(halo, xs, ys)
    if inside.sum() < 3:
        return 0.0
    hull = shapely.multipoints(list(zip(xs[inside], ys[inside], strict=True))).convex_hull
    return float(hull.intersection(aoi).area / aoi.area)


class HttpFile:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        url = str(p["url"])
        name = url.rstrip("/").rsplit("/", 1)[-1]
        folder = ctx.source_dir(desc.id, "current")
        dest = folder / name
        sha, size = ensure_cached(url, dest, ctx, sha256=None)
        coverage = 1.0
        pts = p.get("points")
        if pts:
            xs, ys = zip_points(
                dest, str(pts["member"]), str(pts["x"]), str(pts["y"]),
                str(pts.get("sep", "\t")), desc.crs,
            )  # fmt: skip
            coverage = points_coverage(xs, ys, ctx.aoi.nztm, ctx.aoi.halo(ctx.halo_m))
        minimum = float(p.get("min_coverage", 0.9))
        if coverage < minimum:
            raise CoverageError(
                f"{desc.id}: covers {coverage:.1%} of the AOI (minimum {minimum:.0%})"
            )
        asset = LockedAsset(
            id=name, url=url, size=size, sha256=sha, path=ctx.rel(dest),
            checksum_source="download", role="data",
        )  # fmt: skip
        version = {"url": url, "sha256": sha, "retrieved": ctx.now()[:10]}
        log.info("http_file resolved", source=desc.id, size=size, coverage=round(coverage, 4))
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, **({"points": dict(pts)} if pts else {})},
                "coverage": round(coverage, 6),
                "assets": [asset],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        folder = ctx.source_dir(desc.id, "current")
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            dest = folder / a.url.rstrip("/").rsplit("/", 1)[-1]
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=a.size)
            out.append(a.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size}))
        return entry.model_copy(update={"assets": out})
