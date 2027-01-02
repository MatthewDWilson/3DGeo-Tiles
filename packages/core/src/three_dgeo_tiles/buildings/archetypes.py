# SPDX-License-Identifier: AGPL-3.0-or-later
"""Building archetypes from form, use and context (Phase 2 C2, ADR 0075).

Each building gets one archetype and a confidence, by the first rule that matches:

1. **Mapped use** (``class`` or ``subtype`` from the source, or a register): civic
   (schools, churches, hospitals ...), industrial, commercial, residential and
   outbuilding classes map directly; form then splits residential into detached,
   attached and apartments, and commercial into low-rise, mid-rise and towers.
   Confidence 0.9.
2. **Land use under the footprint** (Overture): residential, commercial or retail,
   industrial, farmyard or farmland, education, religious or medical land. Confidence 0.7.
3. **Form and context label alone.** Confidence 0.5.
4. Otherwise ``unknown``, confidence 0.2.

Small buildings (under ``outbuilding_max_m2`` and ``outbuilding_max_h_m``) are
outbuildings unless a mapped class says otherwise (evidence ``form``, confidence 0.5);
``tower`` needs ``tower_min_h_m``.

The functions are pure: the stage passes plain attributes.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

ARCHETYPES = (
    "detached_house",
    "attached_house",
    "apartment_block",
    "shop_office_lowrise",
    "commercial_midrise",
    "tower",
    "industrial_shed",
    "farm_building",
    "civic",
    "outbuilding",
    "unknown",
)

#: Mapped classes and subtypes (Overture buildings, OSM ``building=*``) per use.
USE_OF_CLASS: dict[str, str] = {
    **dict.fromkeys(
        (
            "residential",
            "house",
            "detached",
            "semidetached_house",
            "terrace",
            "apartments",
            "bungalow",
            "dormitory",
            "cabin",
            "static_caravan",
            "houseboat",
        ),
        "residential",
    ),
    **dict.fromkeys(
        ("commercial", "retail", "office", "supermarket", "kiosk", "hotel", "shop"),
        "commercial",
    ),
    **dict.fromkeys(
        (
            "industrial",
            "warehouse",
            "factory",
            "manufacture",
            "storage_tank",
            "hangar",
            "service",
            "transportation",
            "digester",
        ),
        "industrial",
    ),
    **dict.fromkeys(
        (
            "farm",
            "farm_auxiliary",
            "barn",
            "cowshed",
            "stable",
            "sty",
            "greenhouse",
            "silo",
            "agricultural",
        ),
        "farm",
    ),
    **dict.fromkeys(
        (
            "school",
            "education",
            "university",
            "college",
            "kindergarten",
            "church",
            "chapel",
            "cathedral",
            "mosque",
            "temple",
            "synagogue",
            "religious",
            "hospital",
            "medical",
            "civic",
            "government",
            "public",
            "fire_station",
            "police",
            "library",
            "museum",
            "train_station",
            "sports_hall",
            "sports_centre",
            "stadium",
            "grandstand",
            "pavilion",
            "entertainment",
        ),
        "civic",
    ),
    **dict.fromkeys(
        ("garage", "garages", "shed", "carport", "hut", "roof", "outbuilding", "toilets", "bunker"),
        "outbuilding",
    ),
}
#: Overture land-use classes and subtypes under a footprint, per use.
USE_OF_LAND: dict[str, str] = {
    "residential": "residential",
    "commercial": "commercial",
    "retail": "commercial",
    "industrial": "industrial",
    "farmyard": "farm",
    "farmland": "farm",
    "agriculture": "farm",
    "education": "civic",
    "school": "civic",
    "university": "civic",
    "college": "civic",
    "religious": "civic",
    "medical": "civic",
    "hospital": "civic",
}
#: Context labels (ADR 0057) suggesting a use where nothing is mapped.
USE_OF_LABEL: dict[str, str] = {
    "open_lowrise": "residential",
    "compact_lowrise": "residential",
    "sparse_built": "residential",
    "open_midrise": "residential",
    "compact_midrise": "commercial",
    "compact_highrise": "commercial",
    "large_lowrise": "industrial",
    "agricultural": "farm",
}
#: Swiss GWR building classes (GKLAS, ADR 0076) per use. 1274 ("other buildings, not
#: elsewhere classified") and unknown codes give no use.
USE_OF_GKLAS: dict[int, str] = {
    **dict.fromkeys((1110, 1121, 1122, 1130, 1275), "residential"),
    **dict.fromkeys((1211, 1212, 1220, 1230, 1231), "commercial"),
    **dict.fromkeys((1251, 1252), "industrial"),
    **dict.fromkeys((1271, 1276, 1277, 1278), "farm"),
    **dict.fromkeys((1241, 1261, 1262, 1263, 1264, 1265, 1272, 1273), "civic"),
    1242: "outbuilding",
}
#: GKLAS codes of residential buildings with three or more dwellings, or communal ones.
GKLAS_FLATS = frozenset({1122, 1130, 1275})
#: GWR construction periods (GBAUP).
GBAUP_PERIOD: dict[int, str] = {
    8011: "before 1919", 8012: "1919-1945", 8013: "1946-1960", 8014: "1961-1970",
    8015: "1971-1980", 8016: "1981-1985", 8017: "1986-1990", 8018: "1991-1995",
    8019: "1996-2000", 8020: "2001-2005", 8021: "2006-2010", 8022: "2011-2015",
    8023: "after 2015",
}  # fmt: skip
CONFIDENCE = {
    "register": 0.95,
    "class": 0.9,
    "land": 0.7,
    "label": 0.5,
    "form": 0.5,
    "none": 0.2,
}


@dataclass(frozen=True)
class Form:
    """What the footprint and LiDAR say about one building."""

    area_m2: float
    height_m: float
    adjacency: float  # share of the outline shared with other buildings
    floors: int | None = None


def adjacency_shares(footprints: Sequence[BaseGeometry], tol_m: float = 0.5) -> list[float]:
    """For each footprint, the share of its outline within ``tol_m`` of another
    footprint: about 0 for a detached house, 0.2-0.5 for a terrace or semi."""
    n = len(footprints)
    out = [0.0] * n
    if not n:
        return out
    geoms = np.asarray(footprints, dtype=object)
    tree = shapely.STRtree(geoms)
    pairs = tree.query(geoms, predicate="dwithin", distance=tol_m)
    nbrs: dict[int, list[int]] = {}
    for i, j in zip(pairs[0].tolist(), pairs[1].tolist(), strict=True):
        if i != j:
            nbrs.setdefault(i, []).append(j)
    for i, js in nbrs.items():
        g = geoms[i]
        ring = g.boundary
        if ring.length <= 0:
            continue
        near = shapely.union_all([shapely.buffer(geoms[j], tol_m) for j in js])
        out[i] = float(min(shapely.intersection(ring, near).length / ring.length, 1.0))
    return out


def _floors(form: Form, storey_m: float) -> float:
    return float(form.floors) if form.floors else form.height_m / storey_m


def _by_form(use: str, form: Form, cfg: Mapping[str, Any]) -> str:
    """The archetype for a known use, from the building's form."""
    h, a = form.height_m, form.area_m2
    floors = _floors(form, float(cfg["storey_m"]))
    if use == "outbuilding":
        return "outbuilding"
    if use == "civic":
        return "civic"
    if use == "farm":
        return "farm_building"
    if use == "industrial":
        return "tower" if h >= float(cfg["tower_min_h_m"]) and a < 2000 else "industrial_shed"
    if h >= float(cfg["tower_min_h_m"]):
        return "tower"
    if use == "commercial":
        return (
            "commercial_midrise"
            if floors >= float(cfg["midrise_min_floors"])
            else ("shop_office_lowrise")
        )
    # residential
    if floors >= float(cfg["apartment_min_floors"]) or a >= float(cfg["house_max_m2"]):
        return "apartment_block"
    if form.adjacency >= float(cfg["attached_min_share"]):
        return "attached_house"
    return "detached_house"


def classify(
    forms: Sequence[Form],
    classes: Sequence[Iterable[str | None]],
    land_uses: Sequence[str | None],
    labels: Sequence[str | None],
    cfg: Mapping[str, Any],
    registers: Sequence[Mapping[str, Any] | None] | None = None,
) -> list[tuple[str, float, str]]:
    """``(archetype, confidence, evidence)`` per building, where evidence is ``class``,
    ``land``, ``label``, ``form`` (a small building) or ``none``. ``classes`` are the
    mapped class and subtype (any may be None), ``land_uses`` the land-use class under
    each footprint. ``registers`` are building-register records (``gklas``,
    ``storeys``) or None; a register class ranks first (evidence ``register``), and a
    house class (one or two dwellings) stays a house whatever its size."""
    out: list[tuple[str, float, str]] = []
    regs = list(registers) if registers is not None else [None] * len(forms)
    small_a, small_h = float(cfg["outbuilding_max_m2"]), float(cfg["outbuilding_max_h_m"])
    for form, cls, land, label, reg in zip(forms, classes, land_uses, labels, regs, strict=True):
        use, evidence = None, "none"
        if reg is not None:
            code = reg.get("gklas")
            if reg.get("storeys"):
                form = Form(form.area_m2, form.height_m, form.adjacency, int(reg["storeys"]))
            if code in USE_OF_GKLAS:
                use, evidence = USE_OF_GKLAS[int(code)], "register"
                if use == "residential" and code not in GKLAS_FLATS:
                    kind = (
                        "attached_house"
                        if form.adjacency >= float(cfg["attached_min_share"])
                        else "detached_house"
                    )
                    out.append((kind, CONFIDENCE[evidence], evidence))
                    continue
                if code in GKLAS_FLATS:
                    out.append(("apartment_block", CONFIDENCE[evidence], evidence))
                    continue
        if use is None:
            use = next((USE_OF_CLASS[c] for c in cls if c and c in USE_OF_CLASS), None)
            evidence = "class" if use else "none"
        small = form.area_m2 < small_a and form.height_m < small_h
        if use is None and small:
            use, evidence = "outbuilding", "form"
        if use is None and land in USE_OF_LAND:
            use, evidence = USE_OF_LAND[str(land)], "land"
        # A label describes the neighbourhood, not a 30,000 m2 station hall: it decides
        # only footprints up to label_max_m2.
        if use is None and label in USE_OF_LABEL and form.area_m2 <= float(cfg["label_max_m2"]):
            use, evidence = USE_OF_LABEL[str(label)], "label"
        if use is None:
            out.append(("unknown", CONFIDENCE["none"], "none"))
            continue
        out.append((_by_form(use, form, cfg), CONFIDENCE[evidence], evidence))
    return out


def land_use_at(
    points: Sequence[shapely.Point], land: Iterable[Mapping[str, Any]]
) -> list[str | None]:
    """The land-use class (or subtype) under each point, from polygons whose class
    or subtype is in ``USE_OF_LAND``; the smallest such polygon wins."""
    polys: list[tuple[float, BaseGeometry, str]] = []
    for f in land:
        g = f["geometry"]
        if g is None or g.geom_type not in ("Polygon", "MultiPolygon"):
            continue
        key = next((k for k in (f.get("class"), f.get("subtype")) if k in USE_OF_LAND), None)
        if key:
            polys.append((float(g.area), g, str(key)))
    out: list[str | None] = [None] * len(points)
    if not polys or not len(points):
        return out
    polys.sort(key=lambda t: t[0], reverse=True)  # small last, so they win
    geoms = np.asarray([p[1] for p in polys], dtype=object)
    tree = shapely.STRtree(geoms)
    pts = np.asarray(points, dtype=object)
    ip, ig = tree.query(pts, predicate="within")
    best: dict[int, int] = {}
    for i, g in zip(ip.tolist(), ig.tolist(), strict=True):
        if i not in best or g > best[i]:
            best[i] = g
    for i, g in best.items():
        out[i] = polys[g][2]
    return out


def floors_of(source_properties: str | None) -> int | None:
    """OSM / Overture ``num_floors`` from a building's source properties, if any."""
    import json

    if not source_properties:
        return None
    try:
        v = json.loads(source_properties).get("num_floors")
    except (ValueError, AttributeError):
        return None
    return int(v) if isinstance(v, int | float) and v > 0 else None


def register_records(footprints: Sequence[BaseGeometry], table: Any) -> list[dict[str, Any] | None]:
    """The building-register record of each footprint: the record with the largest
    footprint area (``GAREA``) among the existing buildings (``GSTAT`` 1004) whose
    coordinates (``x``, ``y`` in the processing CRS) fall inside it; None if none."""
    out: list[dict[str, Any] | None] = [None] * len(footprints)
    if table is None or not len(table) or not len(footprints):
        return out
    import pandas as pd

    t = table[table["GSTAT"] == 1004] if "GSTAT" in table.columns else table
    if not len(t):
        return out
    geoms = np.asarray(footprints, dtype=object)
    tree = shapely.STRtree(geoms)
    pts = shapely.points(t["x"].to_numpy(float), t["y"].to_numpy(float))
    ip, ig = tree.query(pts, predicate="within")
    area = (
        pd.to_numeric(t["GAREA"], errors="coerce").fillna(0.0).to_numpy()
        if "GAREA" in t
        else (np.zeros(len(t)))
    )
    best: dict[int, int] = {}
    for i, g in zip(ip.tolist(), ig.tolist(), strict=True):
        if g not in best or area[i] > area[best[g]]:
            best[g] = i
    cols = {
        c: t[c].to_numpy() for c in ("EGID", "GKLAS", "GKAT", "GASTW", "GBAUP", "GBAUJ") if c in t
    }

    def num(c: str, i: int) -> int | None:
        v = cols[c][i] if c in cols else None
        return int(v) if v is not None and v == v else None

    for g, i in best.items():
        out[g] = {
            "egid": num("EGID", i),
            "gklas": num("GKLAS", i),
            "gkat": num("GKAT", i),
            "storeys": num("GASTW", i),
            "period": GBAUP_PERIOD.get(num("GBAUP", i) or 0),
            "year": num("GBAUJ", i),
        }
    return out
