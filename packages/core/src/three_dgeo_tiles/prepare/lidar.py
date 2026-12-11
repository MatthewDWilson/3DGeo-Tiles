"""Per-tile LiDAR preparation (plan §6.2 step 3), run in worker processes.

readers.las -> filters.crop (AOI + halo) -> filters.ferry (keep the original class)
-> filters.hag_dem (prepared DEM) -> filters.overlay (footprints + 0.5 m: class 6
where class in {1, 6} and HAG > 2 m) -> writers.las (LAZ, HeightAboveGround kept).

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
from collections import Counter
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pdal
import shapely

ORIG = "OrigClassification"
CHUNK = 1_000_000


def where_clause(from_classes: list[int], hag_min: float) -> str:
    cls = " || ".join(f"Classification == {c}" for c in from_classes)
    return f"({cls}) && HeightAboveGround > {hag_min}"


def pipeline_stages(job: dict[str, Any], footprints: str | None = None) -> list[dict[str, Any]]:
    """The PDAL stages; ``footprints`` overrides ``job["footprints"]``, and an empty
    string drops the overlay (no footprint near the tile)."""
    rc = job["reclass"]
    fp = job["footprints"] if footprints is None else footprints
    stages = [
        {"type": "readers.las", "filename": job["src"]},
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
    gdf = gpd.read_file(job["footprints"], bbox=(b["minx"], b["miny"], b["maxx"], b["maxy"]))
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

    def result(self) -> dict[str, Any]:
        return {
            "points": self.points,
            "points_in_aoi": self.inside,
            "reclassified": self.changed,
            **{k: {str(c): n for c, n in sorted(v.items())} for k, v in self.h.items()},
        }


def reclassify_tile(job: dict[str, Any]) -> dict[str, Any]:
    """Run one tile; return point counts and class histograms (all and inside the AOI)."""
    sub = Path(job["dest"] + ".footprints.fgb")
    stats = _Stats(job["aoi_wkt"])
    try:
        p = pdal.Pipeline(json.dumps(pipeline_stages(job, tile_footprints(job, sub))))
        if p.streamable:
            for chunk in p.iterator(chunk_size=CHUNK):
                stats.add(chunk)
        else:
            p.execute()
            for arr in p.arrays:
                stats.add(arr)
    finally:
        sub.unlink(missing_ok=True)
    if stats.points == 0:
        Path(job["dest"]).unlink(missing_ok=True)
        return {"points": 0}
    return stats.result()
