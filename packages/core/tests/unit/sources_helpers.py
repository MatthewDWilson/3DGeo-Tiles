# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared synthetic inputs for source tests (no network, no real data)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer

from three_dgeo_tiles.aoi import Aoi, load_aoi
from three_dgeo_tiles.crs import CRS84, NZTM
from three_dgeo_tiles.sources.base import Context
from three_dgeo_tiles.sources.http import HttpClient

#: A 200 m square in Kaiapoi (NZTM), inside NZTopo50 sheet BW24.
SQUARE_NZTM = (1571000.0, 5197300.0, 1571200.0, 5197500.0)
_TO_GEO = Transformer.from_crs(NZTM, CRS84, always_xy=True)


def nztm_to_crs84(geom: shapely.Geometry) -> shapely.Geometry:
    return shapely.transform(
        geom, lambda xy: np.column_stack(_TO_GEO.transform(xy[:, 0], xy[:, 1]))
    )


def write_aoi(tmp: Path, bounds: tuple[float, float, float, float] = SQUARE_NZTM) -> Path:
    poly = nztm_to_crs84(shapely.box(*bounds))
    path = tmp / "aoi.geojson"
    feature = {"type": "Feature", "properties": {}, "geometry": shapely.geometry.mapping(poly)}
    path.write_text(json.dumps({"type": "FeatureCollection", "features": [feature]}))
    return path


def make_aoi(tmp: Path) -> Aoi:
    return load_aoi(write_aoi(tmp), "test-aoi")


def make_context(tmp: Path, *, halo_m: float = 10.0) -> Context:
    return Context(
        make_aoi(tmp),
        halo_m,
        tmp / "cache" / "sources",
        HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )
