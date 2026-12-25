# SPDX-License-Identifier: AGPL-3.0-or-later
"""Water bodies and wet banks from ESA WorldCover 2021 (ADR 0097 amendment, hub #24).

Opt-in per site (``features.worldcover_water`` in the profile's pipeline section), for
places whose mapped water is coarse, such as Mamirauá, where Overture draws the
Solimões' north bank as a few straight lines and lacks the oxbow lake. WorldCover
(10 m, CC BY 4.0) class 80, permanent water bodies, is traced as polygons and smoothed;
then, against the mapped water polygons (their holes counted as mapped land):

1. **Extensions.** WorldCover water that touches mapped water (within ``gap_m``) is
   added to that water body, so a coarse river reaches WorldCover's bank. It is cut to
   ``max_extend_m`` from the mapped water, and never fills a hole in the mapped
   polygon: the map's islands and sand bars stay land even where WorldCover (a 2021
   composite) has water over them. The added area is also written on its own
   (``water_extensions.parquet``), so the terrain stage can lower the ground there to
   the body's bed (:func:`three_dgeo_tiles.terrain.stage.water_burns`).
2. **Lakes.** WorldCover water that keeps clear of mapped water becomes a new water
   body (provider ``worldcover``) when it is at least ``lake_min_area_m2``.
3. **Wet banks.** Land within ``wet_bank_m`` of the resulting water, and WorldCover
   class 90 (herbaceous wetland) anywhere, becomes ``land`` polygons of class
   ``wet_bank``, except where WorldCover maps it built up. The ground draws them with
   the style's ``wet_bank`` material where the style has one.

Everything here is a pure function of the polygons, the WorldCover grid and the
parameters; nothing reads the clock or a global random state.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from affine import Affine
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import provenance

#: The rule's version: in the features fingerprint only where the site opts in.
VERSION = "1"
#: WorldCover 2021 v200 classes used here (product user manual v2).
TREE, BUILT, WATER, WETLAND = 10, 50, 80, 90
#: Defaults; the profile's ``features.worldcover_water`` mapping may override each.
DEFAULTS: dict[str, float] = {
    "smooth_m": 10.0,  # opening and closing radius: one WorldCover pixel
    "simplify_m": 1.0,  # outline simplification after smoothing
    "gap_m": 10.0,  # WorldCover water this close to mapped water extends it
    "sliver_m": 5.0,  # strips narrower than 2 x this along a mapped bank are dropped
    "max_extend_m": 500.0,  # an extension stops this far from the mapped water
    "extend_min_area_m2": 500.0,  # smaller extension pieces are dropped
    "lake_min_area_m2": 2500.0,  # smaller unmapped parts are not lakes (25 pixels)
    "wet_bank_m": 30.0,  # the wet bank's width along every water body
    "wet_bank_min_area_m2": 200.0,  # smaller wet-bank pieces are dropped
}
LAKE_METHOD = "ESA WorldCover 2021 class 80 (ADR 0097)"
WET_BANK_METHOD = "within wet_bank_m of water, or ESA WorldCover 2021 class 90 (ADR 0097)"


def settings(value: Any) -> dict[str, float] | None:
    """The rule's parameters from ``features.worldcover_water`` (``true`` or a mapping of
    overrides), or None when the site has not opted in."""
    if not value:
        return None
    over = dict(value) if isinstance(value, Mapping) else {}
    unknown = set(over) - set(DEFAULTS) - {"enabled"}
    if unknown:
        raise ValueError(f"features.worldcover_water: unknown keys {sorted(unknown)}")
    if over.pop("enabled", True) is False:
        return None
    return {**DEFAULTS, **{k: float(v) for k, v in over.items()}}


def mask_polygons(
    mask: npt.NDArray[np.bool_], transform: Affine, smooth_m: float, simplify_m: float
) -> BaseGeometry:
    """The cells of ``mask`` as one (multi)polygon, closed and opened by ``smooth_m`` so
    the 10 m stair steps round off and strips narrower than ``2 x smooth_m`` go, then
    simplified by ``simplify_m``."""
    from rasterio.features import shapes

    if not mask.any():
        return shapely.Polygon()
    parts = [
        shapely.geometry.shape(g)
        for g, v in shapes(mask.astype(np.uint8), mask=mask, transform=transform)
        if v == 1
    ]
    merged = shapely.union_all(parts)
    if smooth_m > 0:
        merged = merged.buffer(smooth_m).buffer(-2 * smooth_m).buffer(smooth_m)
    if simplify_m > 0:
        merged = shapely.simplify(merged, simplify_m)
    return shapely.make_valid(merged)


def _polygons(geom: BaseGeometry, min_area: float) -> list[BaseGeometry]:
    """The polygon parts of ``geom`` of at least ``min_area``, normalised and sorted by
    their lower-left corner (deterministic IDs)."""
    out = [
        g.normalize()
        for g in shapely.get_parts(geom)
        if g.geom_type == "Polygon" and not g.is_empty and g.area >= min_area
    ]
    return sorted(out, key=lambda g: (round(g.bounds[0], 3), round(g.bounds[1], 3)))


def apply_water(
    water: BaseGeometry,
    mapped: Sequence[dict[str, Any]],
    halo: BaseGeometry,
    p: Mapping[str, float],
    source_id: str,
    release: str,
) -> tuple[list[dict[str, Any]], dict[str, float], list[tuple[str, BaseGeometry]]]:
    """Extend ``mapped`` water rows (in place) and return (new lake rows, numbers,
    extensions). ``extensions``: (feature ID, the area added) per extended body, sorted.

    ``water``: WorldCover's smoothed water polygons. Only polygon rows are extended; an
    extension piece joins the mapped polygon it lies closest to."""
    polys = [r for r in mapped if r.get("geometry_kind") == "polygon"]
    reach = halo.buffer(p["max_extend_m"] + p["gap_m"])
    clipped = [shapely.intersection(r["geometry"], reach) for r in polys]
    union = shapely.union_all(clipped) if clipped else shapely.Polygon()
    # holes count as mapped: WorldCover never fills the map's islands and sand bars
    filled = shapely.union_all(
        [shapely.polygons(shapely.get_exterior_ring(g)) for c in clipped
         for g in shapely.get_parts(c) if g.geom_type == "Polygon"]
    ) if clipped else shapely.Polygon()  # fmt: skip
    rest = shapely.difference(shapely.intersection(water, halo), filled)
    s = p["sliver_m"]
    if s > 0:  # strips along a mapped bank that is already about right
        rest = rest.buffer(-s).buffer(s)
    near = union.buffer(p["gap_m"]) if not union.is_empty else union
    cap = union.buffer(p["max_extend_m"]) if not union.is_empty else union
    lakes: list[dict[str, Any]] = []
    added: dict[int, list[BaseGeometry]] = {}
    nums = {"lakes": 0, "lake_area_m2": 0.0, "extended_bodies": 0, "extension_area_m2": 0.0}
    for part in _polygons(rest, 0.0):
        if not near.is_empty and near.intersects(part):
            piece = shapely.intersection(part, cap)
            for g in _polygons(piece, p["extend_min_area_m2"]):
                best = max(
                    range(len(polys)),
                    key=lambda i: (shapely.intersection(clipped[i].buffer(p["gap_m"]), g).area,
                                   -i),
                )  # fmt: skip
                added.setdefault(best, []).append(g)
            continue
        if part.area < p["lake_min_area_m2"]:
            continue
        rid = str(nums["lakes"])
        lakes.append(
            {
                "feature_id": f"water:worldcover:{rid}",
                "feature_type": "water",
                "name": None,
                "class": "water",  # WorldCover does not say lake, river or pond
                "subtype": "water",
                "source_provider": "worldcover",
                "source_dataset": source_id,
                "source_record_id": rid,
                "source_release": release,
                "source_properties": json.dumps({"method": LAKE_METHOD}, sort_keys=True),
                "licence_refs": provenance.refs(source_id),
                "is_intermittent": None,
                "is_salt": False,
                "repaired": False,
                "geometry_kind": "polygon",
                "area_m2": part.area,
                "length_m": None,
                "geometry": part,
            }
        )
        nums["lakes"] += 1
        nums["lake_area_m2"] += part.area
    extensions = []
    for i, pieces in sorted(added.items()):
        r = polys[i]
        extensions.append((str(r["feature_id"]), shapely.union_all(pieces)))
        before = r["geometry"].area
        geom = shapely.union_all([r["geometry"], *pieces])
        # the map's holes stay holes (a piece can only touch them)
        r["geometry"] = geom
        r["area_m2"] = geom.area
        r["licence_refs"] = provenance.refs(r.get("licence_refs"), source_id)
        nums["extended_bodies"] += 1
        nums["extension_area_m2"] += geom.area - before
    nums = {k: round(v, 1) if isinstance(v, float) else v for k, v in nums.items()}
    return lakes, nums, sorted(extensions, key=lambda e: e[0])


def wet_bank(
    water: Sequence[BaseGeometry],
    grid: npt.NDArray[np.uint8],
    transform: Affine,
    halo: BaseGeometry,
    p: Mapping[str, float],
) -> list[BaseGeometry]:
    """Wet-bank polygons: land within ``wet_bank_m`` of ``water`` and WorldCover class 90
    (herbaceous wetland), less WorldCover's built-up cells and the water itself, smoothed
    like the water, inside ``halo``."""
    wet = shapely.union_all(list(water)) if len(water) else shapely.Polygon()
    band = wet.buffer(p["wet_bank_m"]) if not wet.is_empty else wet
    marsh = mask_polygons(grid == WETLAND, transform, p["smooth_m"], p["simplify_m"])
    zone = shapely.union_all([band, marsh])
    built = grid == BUILT
    if built.any() and not zone.is_empty:
        cells = mask_polygons(built, transform, 0.0, 0.0)
        zone = shapely.difference(zone, cells)
    zone = shapely.difference(shapely.intersection(zone, halo), wet)
    return _polygons(zone, p["wet_bank_min_area_m2"])


def wet_bank_rows(
    parts: Sequence[BaseGeometry], source_id: str, release: str
) -> list[dict[str, Any]]:
    """``land`` rows (class and subtype ``wet_bank``) for :func:`wet_bank` polygons."""
    return [
        {
            "feature_id": f"land:worldcover:wet_bank.{k}",
            "feature_type": "land",
            "name": None,
            "class": "wet_bank",
            "subtype": "wet_bank",
            "source_provider": "worldcover",
            "source_dataset": source_id,
            "source_record_id": f"wet_bank.{k}",
            "source_release": release,
            "source_properties": json.dumps({"method": WET_BANK_METHOD}, sort_keys=True),
            "licence_refs": provenance.refs(source_id),
            "theme_type": "land",
            "repaired": False,
            "area_m2": g.area,
            "geometry": g,
        }
        for k, g in enumerate(parts)
    ]
