# SPDX-License-Identifier: AGPL-3.0-or-later
"""Per-tile LiDAR preparation (plan §6.2 step 3), run in worker processes.

readers.las -> filters.crop (AOI + halo) -> filters.ferry (keep the original class)
-> filters.hag_dem (prepared DEM) -> filters.overlay (footprints + 0.5 m: class 6
where class in {1, 6} and HAG > 2 m) -> writers.las (LAZ, HeightAboveGround kept).
Then the tops of tall buildings that the survey marks as noise are taken back (``tall``).

``filters.overlay`` tests every polygon of its datasource against the points, so each
tile gets only the footprints whose bounding boxes meet the tile's bounds (a few
hundred instead of the whole AOI's, 24,661 in Christchurch). A polygon outside the
tile's bounds contains none of its points, so the result is the same.

The pipeline runs in PDAL's streaming mode, in chunks of ``CHUNK`` points, so a worker
holds one chunk rather than a whole tile (Christchurch's largest tile, 23 M points:
peak 417 MB instead of 3.6 GB, with byte-identical output; ADR 0028).
"""

from __future__ import annotations

import json
import shutil
import zipfile
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pdal
import shapely

from three_dgeo_tiles.prepare.tall import restore_tops

ORIG = "OrigClassification"
CHUNK = 1_000_000


def laz_name(name: str) -> str:
    """Output tile name: ``x.las.zip`` and ``x.las`` become ``x.laz``; ``x.laz`` stays."""
    name = name.removesuffix(".zip")
    return name[: -len(".las")] + ".laz" if name.lower().endswith(".las") else name


def assigned_srs(entry: Any) -> str | None:
    """``crs+vertical`` for a lock entry whose query asks to assign it (``assign_crs``)."""
    if not entry.query.get("assign_crs"):
        return None
    if not entry.crs or not entry.vertical_crs:
        raise ValueError(f"{entry.source_id}: assign_crs needs crs and vertical_crs")
    return f"{entry.crs}+{entry.vertical_crs.split(':')[1]}"


def lidar_inputs(entry: Any, sources: list[str]) -> list[tuple[str, str | None]]:
    """``(source, zip member)`` pairs, one per tile.

    A lock entry with ``query.members`` (udata tile index, ADR 0042) names the tiles it
    needs; each zip contributes those of its members (several 500 m tiles per zip in
    Luxembourg). Otherwise each source is one tile (a zip with a single member).
    """
    wanted = entry.query.get("members")
    if not wanted:
        return [(s, None) for s in sources]
    names = set(wanted)
    out: list[tuple[str, str | None]] = []
    for s in sources:
        if not s.endswith(".zip"):
            out.append((s, None))
            continue
        with zipfile.ZipFile(s) as z:
            out += [(s, m) for m in sorted(z.namelist()) if Path(m).name in names]
    found = {Path(m).name for _, m in out if m}
    missing = sorted(names - found)
    if missing:
        raise ValueError(f"{entry.source_id}: tiles not in the zips: {missing[:5]}")
    return out


def _unzipped(src: str, dest: Path, member: str | None = None) -> Path:
    """Extract ``member`` (default: the single LAS/LAZ member) of a zip to ``dest``."""
    with zipfile.ZipFile(src) as z:
        if member is None:
            members = [m for m in z.namelist() if m.lower().endswith((".las", ".laz"))]
            if len(members) != 1:
                raise ValueError(f"{src}: expected one LAS/LAZ member, found {members}")
            member = members[0]
        with z.open(member) as f, dest.open("wb") as out:
            shutil.copyfileobj(f, out, 1 << 20)
    return dest


def where_clause(from_classes: list[int], hag_min: float) -> str:
    cls = " || ".join(f"Classification == {c}" for c in from_classes)
    return f"({cls}) && HeightAboveGround > {hag_min}"


def pipeline_stages(job: dict[str, Any], footprints: str | None = None) -> list[dict[str, Any]]:
    """The PDAL stages; ``footprints`` overrides ``job["footprints"]``, and an empty
    string drops the overlay (no footprint near the tile)."""
    rc = job["reclass"]
    fp = job["footprints"] if footprints is None else footprints
    reader: dict[str, Any] = {"type": "readers.las", "filename": job["src"]}
    if job.get("srs"):
        reader["override_srs"] = job["srs"]
    stages: list[dict[str, Any]] = [reader]
    if job.get("reproject"):  # ADR 0145: a source in another CRS or vertical datum
        src, dst = job["reproject"]
        stages.append({"type": "filters.reprojection", "in_srs": src, "out_srs": dst})
    stages += [
        {"type": "filters.crop", "polygon": job["crop_wkt"]},
        {"type": "filters.ferry", "dimensions": f"Classification => {ORIG}"},
        {"type": "filters.hag_dem", "raster": job["dem"]},
    ]
    if fp:
        stages.append(
            {
                "type": "filters.overlay",
                "dimension": "Classification",
                "datasource": fp,
                "column": "cls",
                "where": where_clause(rc["from_classes"], rc["hag_min_m"]),
            }
        )
    stages.append(
        {
            "type": "writers.las",
            "filename": job["dest"],
            "compression": "laszip",
            "forward": "all",
            "extra_dims": "HeightAboveGround=float32",
        }
    )
    return stages


def tile_footprints(job: dict[str, Any], dest: Path) -> str:
    """Write the footprints near the tile to ``dest``; return its path, or "" if none."""
    info = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": job["src"]}])).quickinfo
    b = info["readers.las"]["bounds"]
    box = (b["minx"], b["miny"], b["maxx"], b["maxy"])
    if job.get("reproject"):  # the tile's bounds in the build's CRS (ADR 0145)
        from pyproj import Transformer

        src, dst = job["reproject"]
        t = Transformer.from_crs(src.split("+")[0], dst.split("+")[0], always_xy=True)
        box = t.transform_bounds(*box)
    gdf = gpd.read_file(job["footprints"], bbox=box)
    if gdf.empty:
        return ""
    gdf.to_file(dest, driver="FlatGeobuf", SPATIAL_INDEX="NO")
    return str(dest)


class _Stats:
    """Point counts and class histograms, accumulated chunk by chunk."""

    def __init__(self, aoi_wkt: str) -> None:
        self.aoi = shapely.from_wkt(aoi_wkt)
        shapely.prepare(self.aoi)
        self.points = self.inside = self.changed = 0
        self.h: dict[str, Counter[int]] = {
            k: Counter() for k in ("before", "after", "before_aoi", "after_aoi")
        }

    def add(self, a: np.ndarray) -> None:
        inside = shapely.contains_xy(self.aoi, a["X"], a["Y"])
        self.points += len(a)
        self.inside += int(inside.sum())
        self.changed += int((a[ORIG] != a["Classification"]).sum())
        for key, values in (
            ("before", a[ORIG]),
            ("after", a["Classification"]),
            ("before_aoi", a[ORIG][inside]),
            ("after_aoi", a["Classification"][inside]),
        ):
            self.h[key].update(values.tolist())

    def move(self, was: np.ndarray, to_class: int) -> None:
        """Count points that got the class ``to_class`` after they were added."""
        inside = shapely.contains_xy(self.aoi, was["X"], was["Y"])
        for key, old in (
            ("after", was["Classification"]),
            ("after_aoi", was["Classification"][inside]),
        ):
            self.h[key].subtract(old.tolist())
            self.h[key][to_class] += len(old)
            self.h[key] = +self.h[key]
        self.changed += len(was)

    def result(self) -> dict[str, Any]:
        return {
            "points": self.points,
            "points_in_aoi": self.inside,
            "reclassified": self.changed,
            **{k: {str(c): n for c, n in sorted(v.items())} for k, v in self.h.items()},
        }


def verify_pdal(src_srs: str, dst_srs: str, xy: Sequence[float]) -> None:
    """In this worker, put the grids on PROJ's path and check that PDAL applies the
    vertical step at ``xy`` (in ``src_srs``) as PROJ's grid does (ADR 0145)."""
    from three_dgeo_tiles.prepare import vertical

    vertical.use_grids()
    a = np.zeros(1, dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8")])
    a["X"], a["Y"], a["Z"] = xy[0], xy[1], 100.0
    stage = {"type": "filters.reprojection", "in_srs": src_srs, "out_srs": dst_srs}
    p = pdal.Pipeline(json.dumps([stage]), arrays=[a])
    p.execute()
    vertical.check_shift(src_srs, float(xy[0]), float(xy[1]), 100.0, float(p.arrays[0]["Z"][0]))


def reclassify_tile(job: dict[str, Any]) -> dict[str, Any]:
    """Run one tile; return point counts and class histograms (all and inside the AOI)."""
    sub = Path(job["dest"] + ".footprints.fgb")
    member = job.get("member")
    unzipped = Path(
        job["dest"] + (".src.laz" if member and member.endswith(".laz") else ".src.las")
    )
    if job["src"].endswith(".zip"):
        job = {**job, "src": str(_unzipped(job["src"], unzipped, member))}
    if job.get("reproject"):
        verify_pdal(job["reproject"][0], job["reproject"][1], job["probe_xy"])
    stats = _Stats(job["aoi_wkt"])
    tops: dict[str, int] = {}
    try:
        near = tile_footprints(job, sub)
        p = pdal.Pipeline(json.dumps(pipeline_stages(job, near)))
        if p.streamable:
            for chunk in p.iterator(chunk_size=CHUNK):
                stats.add(chunk)
        else:
            p.execute()
            for arr in p.arrays:
                stats.add(arr)
        if stats.points:
            was, outlines = restore_tops(Path(job["dest"]), near, job["reclass"])
            if was is not None:
                stats.move(was, int(job["reclass"]["to_class"]))
                tops = {"points": len(was), "outlines": outlines}
    finally:
        sub.unlink(missing_ok=True)
        unzipped.unlink(missing_ok=True)
    if stats.points == 0:
        Path(job["dest"]).unlink(missing_ok=True)
        return {"points": 0}
    return {**stats.result(), **({"noise_tops": tops} if tops else {})}
