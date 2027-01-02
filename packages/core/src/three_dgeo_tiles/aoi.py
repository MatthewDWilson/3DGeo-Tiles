# SPDX-License-Identifier: AGPL-3.0-or-later
"""Area of interest: validation, processing-CRS geometry and halo (plan §5.2, §6.1 step 1)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.crs import CRS84, horizontal_crs, to_projected

DEFAULT_HALO_M = 50.0


class AoiError(ValueError):
    """The AOI file is not a single valid CRS84 polygon."""


@dataclass(frozen=True)
class Aoi:
    aoi_id: str
    path: Path
    sha256: str
    crs84: shapely.Polygon
    #: The polygon in the active region's processing CRS (NZTM in NZ, LV95 in
    #: Switzerland, LUREF in Luxembourg; ADR 0039). The name predates region profiles.
    nztm: shapely.Polygon

    def halo(self, metres: float = DEFAULT_HALO_M) -> BaseGeometry:
        """The processing-CRS polygon buffered by ``metres`` (mitred corners)."""
        return self.nztm.buffer(metres, join_style="mitre")

    def halo_crs84(self, metres: float = DEFAULT_HALO_M) -> BaseGeometry:
        to_geo = Transformer.from_crs(horizontal_crs(), CRS84, always_xy=True)
        return shapely.transform(
            self.halo(metres), lambda xy: np.column_stack(to_geo.transform(xy[:, 0], xy[:, 1]))
        )


def _polygon(doc: dict[str, object]) -> shapely.Polygon:
    kind = doc.get("type")
    if kind == "FeatureCollection":
        feats = doc.get("features")
        if not isinstance(feats, list) or len(feats) != 1:
            raise AoiError("a FeatureCollection AOI must hold exactly one feature")
        return _polygon(feats[0])
    if kind == "Feature":
        geom = doc.get("geometry")
        if not isinstance(geom, dict):
            raise AoiError("feature has no geometry")
        return _polygon(geom)
    geom = shapely.geometry.shape(doc)
    if not isinstance(geom, shapely.Polygon):
        raise AoiError(f"AOI must be a single Polygon, got {geom.geom_type}")
    return geom


def load_aoi(path: Path, aoi_id: str) -> Aoi:
    """Read and validate a CRS84 GeoJSON polygon AOI."""
    raw = path.read_bytes()
    doc = json.loads(raw)
    crs = doc.get("crs")
    if isinstance(crs, dict):
        name = str(crs.get("properties", {}).get("name", ""))
        if name and "CRS84" not in name and "4326" not in name:
            raise AoiError(f"AOI must be CRS84, got {name}")
    poly = _polygon(doc)
    if not poly.is_valid or poly.is_empty:
        raise AoiError(f"AOI polygon is invalid: {shapely.is_valid_reason(poly)}")
    minx, miny, maxx, maxy = poly.bounds
    if not (-180 <= minx <= maxx <= 180 and -90 <= miny <= maxy <= 90):
        raise AoiError("AOI coordinates are not longitude/latitude degrees")
    to_nztm = to_projected(CRS84)
    nztm = shapely.transform(
        poly, lambda xy: np.column_stack(to_nztm.transform(xy[:, 0], xy[:, 1]))
    )
    return Aoi(aoi_id, path, hashlib.sha256(raw).hexdigest(), poly, nztm)
