# SPDX-License-Identifier: AGPL-3.0-or-later
"""Which trees are deciduous: land cover and user species areas (ADR 0104).

A tree's leaf habit is decided by the first of these that knows:

1. its drawn taxon's leaf habit (ADR 0091 §1);
2. a user species area's ``deciduous_share``, inside the area;
3. the Copernicus forest type (CGLS-LC100, ``forest_type_grid``) at the tree, for trees
   of the class's leaf type only: an evergreen-broadleaf cell makes broadleaf trees
   evergreen and leaves conifers to the style; "mixed" and "unknown" say nothing;
4. the style's ``tree.season.deciduous_share`` for the tree's archetype.

A species area's ``species_weights`` also replace the style's for the species draw inside
it, so it can set the trees' species, and through them their leaf habit and models.

Species areas are a user file (GeoJSON, CRS84): the owner's way to add, for example, NZ
native forest, which Copernicus land cover does not separate (hub #32, 2026-12-21).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import shape

#: CGLS-LC100 forest type classes (``context.metrics.FOREST_TYPE``): leaf type and share.
FOREST_CLASS: dict[int, tuple[str, float]] = {
    1: ("needle", 0.0),  # evergreen needleleaf
    2: ("broad", 0.0),  # evergreen broadleaf
    3: ("needle", 1.0),  # deciduous needleleaf
    4: ("broad", 1.0),  # deciduous broadleaf
}
FOREST_NODATA = 255
#: Archetypes by leaf type; the others (palms, succulents, shrubs) stay with the style.
LEAF_TYPE: dict[str, str] = {
    "conifer": "needle",
    "round_broadleaf": "broad",
    "columnar": "broad",
    "desert_broadleaf": "broad",
    "mangrove": "broad",
}
#: ``attribution.json`` marks a user file a layer read (ADR 0104) with this ``kind``.
USER_FILE = "user_file"
#: Where a tree's leaf habit came from (QA counts).
SOURCES = ("taxon", "species_area", "land_cover", "style")


class SpeciesAreasError(ValueError):
    """The species-area file is not valid (ADR 0104 schema)."""


def forest_share(cls: int, kind: str) -> float | None:
    """The deciduous share a forest class gives a tree of archetype ``kind``, or None
    where the class says nothing about that tree."""
    hit = FOREST_CLASS.get(int(cls))
    if hit is None or LEAF_TYPE.get(kind) != hit[0]:
        return None
    return hit[1]


def sample_classes(
    paths: Sequence[Path], src_crs: Any, xs: np.ndarray, ys: np.ndarray
) -> np.ndarray:
    """The forest class at each point (``FOREST_NODATA`` outside every grid): the first
    grid file with a value there."""
    import rasterio

    out = np.full(len(xs), FOREST_NODATA, dtype=np.int64)
    if not len(xs):
        return out
    for path in paths:
        with rasterio.open(path) as r:
            tf = Transformer.from_crs(src_crs, r.crs, always_xy=True)
            gx, gy = tf.transform(np.asarray(xs, float), np.asarray(ys, float))
            rows, cols = rasterio.transform.rowcol(r.transform, gx, gy)
            rows, cols = np.asarray(rows), np.asarray(cols)
            inside = (rows >= 0) & (rows < r.height) & (cols >= 0) & (cols < r.width)
            todo = inside & (out == FOREST_NODATA)
            if todo.any():
                band = r.read(1)
                out[todo] = band[rows[todo], cols[todo]]
    return out


@dataclass(frozen=True)
class SpeciesArea:
    index: int
    name: str
    geom: Any  # shapely geometry in the build's horizontal CRS
    species_weights: Mapping[str, float] | None
    deciduous_share: float | None


@dataclass(frozen=True)
class SpeciesAreas:
    source_id: str
    title: str
    licence: str
    attribution: str
    sha256: str
    areas: tuple[SpeciesArea, ...]

    def at(self, xs: np.ndarray, ys: np.ndarray) -> list[SpeciesArea | None]:
        """The area containing each point (the first in file order), or None."""
        out: list[SpeciesArea | None] = [None] * len(xs)
        if not len(xs):
            return out
        pts = shapely.points(np.asarray(xs, float), np.asarray(ys, float))
        for area in reversed(self.areas):  # the first in file order wins
            for i in np.flatnonzero(shapely.contains(area.geom, pts)):
                out[int(i)] = area
        return out

    def credit(self) -> dict[str, str]:
        return {
            "kind": USER_FILE,
            "source_id": self.source_id,
            "title": self.title,
            "licence": self.licence,
            "attribution": self.attribution,
        }


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _number(v: Any, what: str, lo: float, hi: float | None) -> float:
    if isinstance(v, bool) or not isinstance(v, int | float):
        raise SpeciesAreasError(f"{what}: a number, got {v!r}")
    x = float(v)
    if x < lo or (hi is not None and x > hi) or not np.isfinite(x):
        raise SpeciesAreasError(f"{what}: {x} is out of range")
    return x


def load_species_areas(cfg: Mapping[str, Any], to_crs: Any) -> SpeciesAreas:
    """The species areas named by ``vegetation.species_areas``: ``path`` (GeoJSON
    FeatureCollection, CRS84), ``licence`` and ``attribution`` (both required: the file
    is a source of the product), and optional ``id`` and ``title``.

    Each feature is a Polygon or MultiPolygon with ``species_weights`` (taxon or group
    name to a positive weight, as in a style), ``deciduous_share`` (0 to 1), or both,
    and an optional ``name``."""
    for key in ("path", "licence", "attribution"):
        if not cfg.get(key):
            raise SpeciesAreasError(f"vegetation.species_areas.{key} is required")
    path = Path(str(cfg["path"])).expanduser()
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise SpeciesAreasError(f"{path}: {e}") from None
    if doc.get("type") != "FeatureCollection" or not isinstance(doc.get("features"), list):
        raise SpeciesAreasError(f"{path}: a GeoJSON FeatureCollection is required")
    crs = (doc.get("crs") or {}).get("properties", {}).get("name", "")
    if crs and "CRS84" not in crs and crs not in ("EPSG:4326", "urn:ogc:def:crs:EPSG::4326"):
        raise SpeciesAreasError(f"{path}: coordinates must be CRS84 (longitude, latitude)")
    tf = Transformer.from_crs("OGC:CRS84", to_crs, always_xy=True)
    areas = []
    for i, f in enumerate(doc["features"]):
        where = f"{path.name} feature {i}"
        geom_doc = (f or {}).get("geometry") or {}
        if geom_doc.get("type") not in ("Polygon", "MultiPolygon"):
            raise SpeciesAreasError(f"{where}: a Polygon or MultiPolygon is required")
        props = f.get("properties") or {}
        weights = props.get("species_weights")
        if weights is not None:
            if not isinstance(weights, dict) or not weights:
                raise SpeciesAreasError(f"{where}: species_weights must be a non-empty object")
            weights = {
                str(k): _number(v, f"{where} species_weights[{k!r}]", 0.0, None)
                for k, v in sorted(weights.items())
            }
            if not any(v > 0 for v in weights.values()):
                raise SpeciesAreasError(f"{where}: species_weights are all zero")
        share = props.get("deciduous_share")
        if share is not None:
            share = _number(share, f"{where} deciduous_share", 0.0, 1.0)
        if weights is None and share is None:
            raise SpeciesAreasError(f"{where}: give species_weights, deciduous_share or both")
        geom = shapely.transform(
            shape(geom_doc), lambda c: np.column_stack(tf.transform(c[:, 0], c[:, 1]))
        )
        if not geom.is_valid:
            geom = shapely.make_valid(geom)
        areas.append(SpeciesArea(i, str(props.get("name") or f"area {i}"), geom, weights, share))
    if not areas:
        raise SpeciesAreasError(f"{path}: no features")
    sid = str(cfg.get("id") or f"user.species_areas.{path.stem}")
    return SpeciesAreas(
        source_id=sid,
        title=str(cfg.get("title") or f"Species areas ({path.name})"),
        licence=str(cfg["licence"]),
        attribution=str(cfg["attribution"]),
        sha256=file_sha256(path),
        areas=tuple(areas),
    )
