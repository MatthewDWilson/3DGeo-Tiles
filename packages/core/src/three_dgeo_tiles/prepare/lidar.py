"""Per-tile LiDAR preparation (plan §6.2 step 3), run in worker processes.

readers.las -> filters.crop (AOI + halo) -> filters.ferry (keep the original class)
-> filters.hag_dem (prepared DEM) -> filters.overlay (footprints + 0.5 m: class 6
where class in {1, 6} and HAG > 2 m) -> writers.las (LAZ, HeightAboveGround kept).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pdal
import shapely

ORIG = "OrigClassification"


def where_clause(from_classes: list[int], hag_min: float) -> str:
    cls = " || ".join(f"Classification == {c}" for c in from_classes)
    return f"({cls}) && HeightAboveGround > {hag_min}"


def pipeline_stages(job: dict[str, Any]) -> list[dict[str, Any]]:
    rc = job["reclass"]
    return [
        {"type": "readers.las", "filename": job["src"]},
        {"type": "filters.crop", "polygon": job["crop_wkt"]},
        {"type": "filters.ferry", "dimensions": f"Classification => {ORIG}"},
        {"type": "filters.hag_dem", "raster": job["dem"]},
        {
            "type": "filters.overlay",
            "dimension": "Classification",
            "datasource": job["footprints"],
            "column": "cls",
            "where": where_clause(rc["from_classes"], rc["hag_min_m"]),
        },
        {
            "type": "writers.las",
            "filename": job["dest"],
            "compression": "laszip",
            "forward": "all",
            "extra_dims": "HeightAboveGround=float32",
        },
    ]


def _hist(values: np.ndarray) -> dict[str, int]:
    return {str(k): v for k, v in sorted(Counter(values.tolist()).items())}


def reclassify_tile(job: dict[str, Any]) -> dict[str, Any]:
    """Run one tile; return point counts and class histograms (all and inside the AOI)."""
    p = pdal.Pipeline(json.dumps(pipeline_stages(job)))
    n = int(p.execute())
    if n == 0:
        Path(job["dest"]).unlink(missing_ok=True)
        return {"points": 0}
    a = p.arrays[0]
    aoi = shapely.from_wkt(job["aoi_wkt"])
    shapely.prepare(aoi)
    inside = shapely.contains_xy(aoi, a["X"], a["Y"])
    changed = a[ORIG] != a["Classification"]
    return {
        "points": n,
        "points_in_aoi": int(inside.sum()),
        "reclassified": int(changed.sum()),
        "before": _hist(a[ORIG]),
        "after": _hist(a["Classification"]),
        "before_aoi": _hist(a[ORIG][inside]),
        "after_aoi": _hist(a["Classification"][inside]),
    }
