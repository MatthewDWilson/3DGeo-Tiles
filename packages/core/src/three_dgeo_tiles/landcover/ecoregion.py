# SPDX-License-Identifier: AGPL-3.0-or-later
"""Ecoregions and biomes at a site (ADR 0151 §3): the scopes of the species mixes.

The source is RESOLVE Ecoregions 2017 (Dinerstein et al. 2017, *BioScience* 67(6):
534-545, doi:10.1093/biosci/bix014; CC BY 4.0), role ``ecoregion``: one global shapefile
in a zip, 846 ecoregions in 14 biomes. Only the polygons meeting the AOI and its halo
are read (a bounding-box read takes 1 to 3 s).

The mixes are keyed by ecoregion (``ECO_ID``), then country, then biome (``BIOME_NUM``),
so this module gives each piece of the site its ecoregion and biome, clipped to the
site's frame in the processing CRS.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

#: The fields read from the shapefile, and their names here.
FIELDS: dict[str, str] = {
    "ECO_ID": "eco_id",
    "ECO_NAME": "eco_name",
    "BIOME_NUM": "biome",
    "BIOME_NAME": "biome_name",
    "REALM": "realm",
}
#: ECO_ID 0 is "Rock and Ice" in RESOLVE: no ecoregion, so no mix.
ROCK_AND_ICE = 0


@dataclass(frozen=True)
class Piece:
    """One ecoregion's part of the site's frame."""

    eco_id: int
    eco_name: str
    biome: int
    biome_name: str
    realm: str
    geometry: Any  # shapely geometry in the processing CRS

    def record(self) -> dict[str, Any]:
        return {
            "eco_id": self.eco_id,
            "eco_name": self.eco_name,
            "biome": self.biome,
            "biome_name": self.biome_name,
            "realm": self.realm,
        }


def pieces(
    zip_path: Path, box84: tuple[float, float, float, float], frame: Any, to_crs: Any
) -> list[Piece]:
    """The ecoregions meeting ``frame`` (a shapely polygon in ``to_crs``), read from the
    RESOLVE zip by the CRS84 box ``box84``, clipped to ``frame``, one piece per
    ecoregion (parts merged), sorted by ``eco_id``."""
    import geopandas as gpd
    import shapely

    t = gpd.read_file(f"zip://{zip_path}", bbox=box84)
    if t.empty:
        return []
    if t.crs is not None and t.crs.to_epsg() != 4326:
        t = t.to_crs(4326)
    t = t.to_crs(to_crs)
    by_id: dict[int, list[Any]] = {}
    attrs: dict[int, dict[str, Any]] = {}
    for row in t.itertuples(index=False):
        piece = shapely.make_valid(row.geometry).intersection(frame)
        if piece.is_empty or piece.area == 0:
            continue
        eco = int(row.ECO_ID)
        by_id.setdefault(eco, []).append(piece)
        attrs[eco] = {
            "eco_name": str(row.ECO_NAME),
            "biome": int(row.BIOME_NUM),
            "biome_name": str(row.BIOME_NAME),
            "realm": str(row.REALM),
        }
    return [
        Piece(eco_id=k, geometry=shapely.union_all(by_id[k]), **attrs[k]) for k in sorted(by_id)
    ]


def shares(ps: list[Piece], frame: Any) -> list[dict[str, Any]]:
    """Each piece's record with its share of the frame's area (rounded to 4 places)."""
    total = float(frame.area) or 1.0
    return [p.record() | {"share": round(float(p.geometry.area) / total, 4)} for p in ps]


def to_geojson(ps: list[Piece]) -> dict[str, Any]:
    """The pieces as a GeoJSON FeatureCollection (in the processing CRS), for the
    vegetation and ground cover stages to sample."""
    import shapely

    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": p.record(),
                "geometry": shapely.geometry.mapping(shapely.set_precision(p.geometry, 0.01)),
            }
            for p in ps
        ],
    }
