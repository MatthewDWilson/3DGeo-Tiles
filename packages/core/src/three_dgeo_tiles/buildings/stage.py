# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``buildings`` stage (plan §6.5, §6.6): LoD2.2 by roofer with fallbacks.

Ownership (§5.2): a building belongs to the L3 cell containing its footprint's
``representative_point()``, and is built only if that point lies inside the AOI.

Each batch (the buildings of one L2 cell) is a resumable step run in a worker:

1. roofer on the batch (LoD 1.2 and 2.2);
2. the LOD1 baseline heights (§6.5) from class-6 points, the DEM and the DSM;
3. the roof colour from the ortho;
4. the fallback chain per building: roofer LoD2.2 if valid, else roofer LoD1.2, else
   our LOD1 extrusion, recording ``reconstruction_method`` and ``fallback_reason``;
   roofer's floor is snapped to our DEM-based ground so buildings meet the terrain;
5. QA samples: LoD2.2 roof against DSM cells, and the base gap against the L3 terrain.

Then L3 tiles get each building's chosen geometry and L1 tiles a LoD1.2 block of every
building owned by their L3 descendants (REPLACE refinement, §5.3).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pandas as pd
import pdal
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio
import shapely
import shapely.affinity
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, detail, provenance, textures
from three_dgeo_tiles.barriers import porches as barrier_porches
from three_dgeo_tiles.buildings import archetypes as arch_mod
from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import colour, decks, landmarks, looks_colour, solid, surface_check
from three_dgeo_tiles.buildings import door as door_mod
from three_dgeo_tiles.buildings import eaves as eaves_mod
from three_dgeo_tiles.buildings import geography as geo_mod
from three_dgeo_tiles.buildings import lookwin as lookwin_mod
from three_dgeo_tiles.buildings import parapet as parapet_mod
from three_dgeo_tiles.buildings import plinth as plinth_mod
from three_dgeo_tiles.buildings import porch as porch_mod
from three_dgeo_tiles.buildings import roofs as roofs_mod
from three_dgeo_tiles.buildings import templates as tpl_mod
from three_dgeo_tiles.buildings import walls as walls_mod
from three_dgeo_tiles.buildings.cityjson import (
    ROOF,
    WALL,
    CityJSONError,
    Feature,
    TriMesh,
    mesh_lod,
    read_cityjsonseq,
)
from three_dgeo_tiles.buildings.lod1 import (
    CONFIDENCE,
    MIN_LIDAR_POINTS,
    Heights,
    below_cover,
    extrude,
    lod1_heights,
    raster_cells,
    record_height_modelled,
)
from three_dgeo_tiles.buildings.official import (
    OfficialBuilding,
    covered_share,
    load_entry,
    pack_atlas,
    roof_top_at,
    texture_colour,
    to_trimesh,
    triangle_kinds,
)
from three_dgeo_tiles.buildings.roofer import (
    ROOFER_VERSION,
    laz_bounds,
    laz_for,
    roofer_path,
    roofer_version,
    run_batch,
)
from three_dgeo_tiles.context.lookup import labels_at
from three_dgeo_tiles.crs import Anchor, enu_to_gltf, nztm_to_enu, vertical_transformer
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.gltf.metadata import build_property_table
from three_dgeo_tiles.gltf.writer import (
    GltfEncoding,
    MaterialSpec,
    PrimitiveSpec,
    TextureSlot,
    TextureSpec,
    write_glb,
)
from three_dgeo_tiles.layout import (
    apply_street_widths,
    door_edge,
    street_pieces,
    street_share,
    street_widths,
)
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageError,
    StageResult,
    Workspace,
    style_of,
)
from three_dgeo_tiles.style import (
    Style,
    building_pack,
    jitter_colour,
    pick_colour,
    pick_look,
    pick_variant,
    tone_rgba,
)
from three_dgeo_tiles.surfaces import hex_rgba
from three_dgeo_tiles.terrain.mesh import MeshSampler
from three_dgeo_tiles.terrain.stage import anchor_for, load_cell_mesh, mesh_npz_path
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.grid import Cell
from three_dgeo_tiles.tiles.tileset import (
    LAYERS,
    TileContent,
    content_uri,
    layer_tileset,
    tiles_version,
    write_json,
)
from three_dgeo_tiles.transport.bridges import DeckProbe, RasterProbe, deck_profile, surface_files

log = get_logger(__name__)
FloatArray = npt.NDArray[np.float64]

KIND_CODE = {ROOF: 0}  # anything else is wall
#: roofer attributes that vary between identical runs (timings): never stored.
VOLATILE = frozenset({"rf_t_run"})
MATERIAL = MaterialSpec("buildings", roughness=0.85)
DOOR_MATERIAL = MaterialSpec("buildings-doors", roughness=0.6)
#: Overture ``subtype``/``class`` -> facade palette group (§5.10); anything else: other.
FACADE_GROUPS = {
    "residential": "residential",
    "house": "residential",
    "terrace": "residential",
    "detached": "residential",
    "apartments": "residential",
    "commercial": "commercial",
    "retail": "commercial",
    "office": "commercial",
    "industrial": "industrial",
    "warehouse": "industrial",
    # Review on #28: stadiums and stands were drawn as offices.
    "stadium": "stadium",
    "grandstand": "stadium",
}


def facade_group(subtype: str | None, cls: str | None) -> str:
    for v in (subtype, cls):
        if v in FACADE_GROUPS:
            return FACADE_GROUPS[v]
    return "other"


def appearance(
    style: Style,
    feature_id: str,
    group: str,
    roof_rgba: tuple[int, ...],
    roof_observed: bool,
    context: str | None = None,
    archetype: tuple[str, float, str] | None = None,
    tags: Mapping[str, str] | None = None,
    year: int | None = None,
) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int], dict[str, Any]]:
    """Facade colour from the style; the roof keeps its ortho colour when observed,
    else a fallback from the style (§5.10 measured-first rule). ``context`` is the
    building's context label: a matching ``context_rules`` entry overrides the building
    section (ADR 0072). ``archetype`` is ``(archetype, confidence, evidence)`` (ADR 0075),
    recorded and available to the rules. ``tags``: the footprint's OSM tags, for the
    pack's landmark looks (ADR 0133); ``year``: its built year, for those with
    ``built_years`` (row 47). Returns (facade, roof, style_choices)."""
    group = style.facade_group(group, archetype)  # ADR 0077 (opt-in per style)
    b, rule = style.building_section(context, group, archetype[0] if archetype else None)
    rng = style.rng(feature_id)
    pal = b["facade_palette"]
    facade = pick_colour(rng, pal.get(group) or pal["other"])
    choices: dict[str, Any] = {"facade_group": group}
    if context is not None:
        choices["context"] = context
    if rule is not None:
        choices["context_rule"] = rule
    if archetype is not None:
        choices["archetype"] = archetype[0]
        choices["archetype_confidence"] = archetype[1]
        choices["archetype_evidence"] = archetype[2]
    if b.get("facade_jitter"):  # issue #31: no two houses quite the same colour
        choices["facade_palette_colour"] = facade
        facade = jitter_colour(rng, facade, b["facade_jitter"])
    choices["facade_colour"] = facade
    variants = facade_variants(b.get("facade_texture"), group)
    if len(variants) > 1:
        choices["facade_variant"] = pick_variant(rng, variants)
    if b.get("door"):  # issue #31: a door on the side facing the street
        choices["door_colour"] = pick_colour(rng, b["door"]["palette"])
    roof = tuple(int(v) for v in roof_rgba)
    if roof_observed and b.get("roof_tone"):  # issue #31: ortho roofs read pale
        roof = tone_rgba(roof, b["roof_tone"])
    if not roof_observed:
        fallback = pick_colour(rng, b["roof_fallback_palette"])
        roof = hex_rgba(fallback)
        choices["roof_fallback_colour"] = fallback
    doors: list[Mapping[str, Any]] = list(b["door"]["palette"]) if b.get("door") else []
    if style.pack_id is not None:  # ADR 0115: a look from the style's pack (opt-in)
        facade, roof = _pack_look(style, feature_id, b, group, context, archetype, roof_observed,
                                  facade, roof, choices, tags, doors, year)  # fmt: skip
    if "door_colour" in choices:
        # Against the wall as drawn, once, after any pack look: a door almost the colour
        # of its wall takes another of the palette it came from (review on #327).
        choices["door_colour"] = door_mod.colour_clear_of_wall(
            choices["door_colour"], facade, doors
        )
    return hex_rgba(facade), roof, choices  # type: ignore[return-value]


def _pack_look(
    style: Style,
    feature_id: str,
    b: Mapping[str, Any],
    group: str,
    context: str | None,
    archetype: tuple[str, float, str] | None,
    roof_observed: bool,
    facade: str,
    roof: tuple[int, ...],
    choices: dict[str, Any],
    tags: Mapping[str, str] | None = None,
    doors: list[Mapping[str, Any]] | None = None,
    year: int | None = None,
) -> tuple[str, tuple[int, ...]]:
    """The facade colour and roof colour with a look from the style's pack (ADR 0115),
    updating ``choices``; unchanged when the pack has no list for the building.

    Every pack draw comes from its own named stream of the building's seed
    (``<feature_id>/pack-look``, ``/pack-wall``, ``/pack-door``, ``/pack-roof``, as the
    tree species stream does), never from the section's generator, whose draws
    :func:`appearance` has already made: so the facade variant and every draw of a
    building the pack does not cover stay as without the pack. ``facade_jitter`` is
    applied to the look's colour from the ``pack-wall`` stream, after its palette draw.
    The roof follows ADR 0115 section 4: an observed colour stays; else a calibrated
    profile's measured palette (the section's draw, already made); else the look's
    ``fallback_palette``. The door colour comes from the look only where the section
    draws a door and the look gives a palette.

    A landmark look (ADR 0133) comes first: a footprint whose OSM ``tags`` match an
    entry of the pack's ``landmark_looks`` takes that entry's look with no draw (the
    ``pack-look`` stream is not used), whatever its class list; its colours are drawn
    as for any look. Recorded as ``look_by`` ``"landmark"`` with the entry's index, and
    the look's ``parapet`` is passed on for the facade code. The library's generic
    landmark looks (ADR 0136) are tried after the pack's own; ``landmark_source`` says
    which (``"pack"`` or ``"generic"``), and the index counts within it."""
    landmark = style.pack_landmark(tags, year)
    if landmark is not None:
        source, index, entry = landmark
        look = entry["look"]
        choices["look_by"] = "landmark"
        choices["landmark_source"] = source
        choices["landmark_index"] = index
        choices["landmark_id"] = str(entry["id"])
        if entry.get("built_years") is not None and year is not None:
            choices["landmark_built_year"] = year  # the year that chose it (row 47)
        if look.get("parapet"):
            choices["parapet"] = dict(look["parapet"])
    else:
        looks = style.pack_looks(archetype, group, context)
        if not looks:
            return facade, roof
        look = pick_look(style.rng(f"{feature_id}/pack-look"), looks)
    wall_rng = style.rng(f"{feature_id}/pack-wall")
    facade = pick_colour(wall_rng, look["wall"]["palette"])
    if b.get("facade_jitter"):
        choices["facade_palette_colour"] = facade
        facade = jitter_colour(wall_rng, facade, b["facade_jitter"])
    choices["facade_colour"] = facade
    if "door_colour" in choices and look.get("door"):
        door_rng = style.rng(f"{feature_id}/pack-door")
        choices["door_colour"] = pick_colour(door_rng, look["door"]["palette"])
        if doors is not None:  # the palette the door came from, for the caller
            doors[:] = look["door"]["palette"]
    glass = look_roof_pattern(look) is not None
    if glass:
        # A glass roof is seen through from above, so the colour observed there is what
        # stands under it: the look's own colour is used instead.
        choices["roof_material"] = look_roof_pattern(look)
    if glass or (not roof_observed and not style.roof_palette_measured(b)):
        fallback = pick_colour(
            style.rng(f"{feature_id}/pack-roof"), look["roof"]["fallback_palette"]
        )
        roof = hex_rgba(fallback)
        choices["roof_fallback_colour"] = fallback
    balcony = look.get("balcony")
    if balcony and float(balcony.get("share", 0)) > 0:  # ADR 0139
        # Its own stream, used only for a look that has balconies, so no other draw moves.
        brng = style.rng(f"{feature_id}/pack-balcony")
        if float(brng.random()) < float(balcony["share"]):
            colour = (
                pick_colour(brng, balcony["palette"])
                if balcony.get("palette")
                else balcony_fallback_colour(facade)
            )
            choices["balcony"] = {"form": str(balcony.get("form", "open")), "colour": colour}
    base = look.get("base")
    if base:  # ADR 0148: the plinth band; its own stream, used only for a palette
        choices["base"] = base_choice(base, facade, style.rng(f"{feature_id}/pack-base"))
    porch = look.get("porch")
    if porch and porch.get("kind") in porch_mod.KINDS:  # ADR 0143; no draw, so no stream
        choices["porch"] = porch_choice(porch, look.get("trim"), facade, roof)
    choices["pack"] = style.pack_id
    choices["pack_version"] = style.pack_version  # ADR 0149: the exact pack
    choices["look"] = str(look["id"])
    choices["wall_material"] = str(look["wall"]["material"])
    return facade, roof


def roof_colour_seen(observed: bool, choices: Mapping[str, Any]) -> bool:
    """Whether a building's roof colour is the aerial photo's: the photo gave one and
    the look did not replace it (a glass roof takes the look's colour, ADR 0161). It is
    what ``roof_colour_observed`` records, and so whether the photo is credited."""
    return observed and choices.get("roof_material") not in textures.LOOK_ROOF_PATTERNS


def look_roof_pattern(look: Mapping[str, Any]) -> str | None:
    """The roof pattern a look gives by itself: the material with the largest share of
    its ``roof.materials`` when that is one of :data:`textures.LOOK_ROOF_PATTERNS`
    (``glass``, for a glasshouse); None for every other look, whose roof pattern comes
    from the style's ``roof_patterns`` as before."""
    table = (look.get("roof") or {}).get("materials") or {}
    if not table:
        return None
    top = min(table, key=lambda m: (-float(table[m]), m))
    return str(top) if top in textures.LOOK_ROOF_PATTERNS else None


def base_choice(base: Mapping[str, Any], facade: str, rng: Any) -> dict[str, Any]:
    """What a building records of its look's ``base`` (ADR 0148): the band's height and
    its colour. The colour is the look's fixed ``colour``, else one of its ``palette``
    (the only draw, from ``rng``), else the wall colour with its lightness shifted by
    ``lightness`` (:data:`plinth.DEFAULT_LIGHTNESS` without one)."""
    if "colour" in base:
        colour = str(base["colour"])
    elif base.get("palette"):
        colour = pick_colour(rng, base["palette"])
    else:
        shift = float(base.get("lightness", plinth_mod.DEFAULT_LIGHTNESS))
        colour = looks_colour.hex_of(looks_colour.shifted(looks_colour.rgb_of(facade), shift))
    return {"height_m": float(base["height_m"]), "colour": colour[:7]}


def porch_choice(
    porch: Mapping[str, Any], trim: Mapping[str, Any] | None, facade: str, roof: tuple[int, ...]
) -> dict[str, Any]:
    """What a building records of its look's porch (ADR 0143): the kind, the look's
    numbers where it gives them, and the two colours. The slab of a porch or veranda is
    the roof colour, and of a canopy or arcade the trim; posts are the trim, and an
    arcade's piers the wall colour. Trim is the gallery's (ADR 0115): a fixed colour, or
    the wall colour with its lightness shifted."""
    kind = str(porch["kind"])
    wall_rgb = looks_colour.rgb_of(facade)
    trim_hex = looks_colour.hex_of(looks_colour.tone(trim, wall_rgb, looks_colour.TRIM_DEFAULT))
    roof_hex = "#{:02x}{:02x}{:02x}".format(*(int(v) for v in roof[:3]))
    out: dict[str, Any] = {
        "kind": kind,
        "slab": roof_hex if kind in ("porch", "veranda") else trim_hex,
        "post": facade[:7] if kind == "arcade" else trim_hex,
    }
    for key in ("depth_m", "width_share"):
        if key in porch:
            out[key] = float(porch[key])
    return out


#: Footprints within this distance of a building may be in the way of its balconies (m).
BALCONY_REACH_M = 2.0
#: The same for porches, whose canopies and arcades reach further (m).
PORCH_REACH_M = 6.5
#: Neighbouring footprints are shrunk by this before the test (m).
BALCONY_OVERLAP_M = 0.3
#: A balcony without a palette is the wall colour times this (ADR 0139).
BALCONY_FALLBACK_SHADE = 0.72


def balcony_fallback_colour(facade: str) -> str:
    """The colour of a balcony whose look gives no palette: the wall colour darkened."""
    r, g, b, _ = hex_rgba(facade)
    return "#{:02x}{:02x}{:02x}".format(*(round(v * BALCONY_FALLBACK_SHADE) for v in (r, g, b)))


#: roofer's floor ring is flat (at rf_h_ground, mm-rounded): its lowest vertices.
SNAP_TOL_M = 0.01
#: A LoD2.2 model is rejected if it reaches this far above its ground or below it.
MAX_HEIGHT_M = 150.0
MIN_BELOW_GROUND_M = 5.0
#: Base-gap samples along the footprint outline (m).
GAP_STEP_M = 1.0
#: The wall base reaches this far below the lowest terrain along the outline.
BASE_BELOW_TERRAIN_M = 0.1


# ---------------------------------------------------------------- geometry helpers


def snap_ground(mesh: TriMesh, ground: float) -> TriMesh:
    """Move the floor ring (roofer's lowest vertices, at its ``h_ground``) to ``ground``."""
    xyz = mesh.xyz.copy()
    floor = xyz[:, 2] < xyz[:, 2].min() + SNAP_TOL_M
    xyz[floor, 2] = ground
    return TriMesh(xyz, mesh.tris, mesh.kind)


def roof_height_at(mesh: TriMesh, x: FloatArray, y: FloatArray) -> FloatArray:
    """Highest roof-triangle height above each (x, y); NaN where no roof covers it."""
    roof = mesh.tris[mesh.kind == ROOF]
    out = np.full(len(x), np.nan)
    if not len(roof):
        return out
    p = mesh.xyz[roof]
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(det) > 1e-12
    a, b, c, det = a[ok], b[ok], c[ok], det[ok]
    for i in range(0, len(x), 2048):
        xs, ys = x[i : i + 2048, None], y[i : i + 2048, None]
        l1 = ((b[:, 1] - c[:, 1]) * (xs - c[:, 0]) + (c[:, 0] - b[:, 0]) * (ys - c[:, 1])) / det
        l2 = ((c[:, 1] - a[:, 1]) * (xs - c[:, 0]) + (a[:, 0] - c[:, 0]) * (ys - c[:, 1])) / det
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        z = l1 * a[:, 2] + l2 * b[:, 2] + l3 * c[:, 2]
        z = np.where(inside, z, -np.inf)
        best = z.max(axis=1)
        out[i : i + 2048] = np.where(np.isfinite(best), best, np.nan)
    return out


def outline_samples(footprint: BaseGeometry, step: float = GAP_STEP_M) -> FloatArray:
    pts = []
    for poly in getattr(footprint, "geoms", [footprint]):
        ring = poly.exterior
        n = max(4, math.ceil(ring.length / step))
        d = np.linspace(0, ring.length, n, endpoint=False)
        pts.append(np.array([[p.x, p.y] for p in (ring.interpolate(v) for v in d)]))
    out: FloatArray = np.concatenate(pts)
    return out


def validate_lod22(mesh: TriMesh, ground: float) -> str | None:
    """None if the snapped LoD2.2 mesh is plausible, else the reason."""
    if not np.any(mesh.kind == ROOF):
        return "no roof surfaces"
    if not np.isfinite(mesh.xyz).all():
        return "non-finite vertices"
    top, bottom = float(mesh.xyz[:, 2].max()), float(mesh.xyz[:, 2].min())
    if top > ground + MAX_HEIGHT_M:
        return f"roof {top - ground:.1f} m above ground"
    if bottom < ground - MIN_BELOW_GROUND_M:
        return f"geometry {ground - bottom:.1f} m below ground"
    return None


# ---------------------------------------------------------------- batch worker


UNOBSERVED_MODES = ("drop", "flag", "procedural")
#: buildings.street_conflict.mode (ADR 0035).
STREET_CONFLICT_MODES = ("drop", "keep")


def is_unobserved(rec: Mapping[str, Any], max_height_m: float) -> bool:
    """A footprint with no building in the LiDAR (ADR 0016 item 14).

    roofer produced nothing, there are too few class-6 points for a percentile
    height, and the DSM inside the footprint stands less than ``max_height_m``
    above the ground: the building is demolished, not yet built at capture time,
    or never existed.
    """
    return bool(
        rec["lod"] == "LoD1" and rec["lod1_source"] == "dsm" and rec["lod1_height_m"] < max_height_m
    )


def unobserved_reason(rec: Mapping[str, Any], unobs: Mapping[str, Any]) -> str | None:
    """Why the LiDAR and DSM do not confirm a footprint, or None (ADR 0016 item 14,
    ADR 0042): ``no_building`` (nothing there at capture time) or ``dsm_conflict``
    (a roofer roof the DSM disagrees with by more than ``dsm_conflict_m``, median:
    under tree canopy, under a bridge, or a building site)."""
    if is_unobserved(rec, float(unobs["max_height_m"])):
        return "no_building"
    limit = unobs.get("dsm_conflict_m")
    med = rec.get("roof_dsm_median_abs_m")
    if limit is not None and rec["lod"] == "LoD2.2" and med is not None and med > float(limit):
        return "dsm_conflict"
    return None


def modelled_unobserved(rec: Mapping[str, Any], unobs: Mapping[str, Any]) -> bool:
    """Whether a building measured only on a modelled surface (``height_source`` "model",
    ADR 0097 and 0108) counts as not observed. A 30 m surface model and canopy heights
    can't show a building: what they measure is terrain noise or trees, which made most
    buildings at a no-LiDAR site under 2.5 m tall (docs, 29 December 2026). Only with
    ``mode: procedural``, where the pack's storeys or real neighbours give a better
    height; under ``drop`` the measured value is kept rather than losing the building.
    A record height that a model estimated (Microsoft, Google) also says "model", and
    gives way the same way: such estimates miss by metres (review on #467)."""
    return unobs["mode"] == "procedural" and rec.get("height_source") == "model"


def procedural_height(
    fp: BaseGeometry, observed: list[tuple[float, float, float]], radius_m: float
) -> tuple[float, int]:
    """Median height of the observed buildings within ``radius_m`` of ``fp`` (all of
    them when none is that close), and how many were used."""
    c = fp.centroid
    pts = np.asarray(observed, dtype=np.float64).reshape(-1, 3)
    if not len(pts):
        return 6.0, 0
    near = np.hypot(pts[:, 0] - c.x, pts[:, 1] - c.y) <= radius_m
    use = pts[near] if near.any() else pts
    return float(np.median(use[:, 2])), len(use)


#: ADR 0115 step 3: the largest share of a template's rectangle that may lie outside the
#: mapped footprint (into a neighbour or the road); above it the building stays a block.
TEMPLATE_MAX_OVERHANG = 0.08
#: Version of the template wiring below; in the fingerprint only when a style names a pack.
TEMPLATE_VERSION = "3"  # 2: the ridge cap (tpl_mod.fitted_pitch); 3: the eaves overhang


def template_mesh(t: tpl_mod.Template, strips: FloatArray | None = None) -> TriMesh:
    """A placed template's walls and roof as one mesh (no floor, like :func:`extrude`),
    with its overhang ``strips`` drawn as roof (ADR 0115 amendment)."""
    roof = t.roof if strips is None or not len(strips) else np.concatenate([t.roof, strips])
    tris = np.concatenate([t.walls, roof]).reshape(-1, 3)
    kind = np.asarray([WALL] * len(t.walls) + [ROOF] * len(roof))
    return TriMesh(tris.astype(np.float64), np.arange(len(tris)).reshape(-1, 3), kind)


#: A rectangle edge whose middle comes this close to another footprint is a party wall.
PARTY_WALL_M = 0.5


def party_edges(fit: tpl_mod.RectFit, others: BaseGeometry | None) -> tuple[bool, ...]:
    """Which of the rectangle's edges (s, e, n, w) are party walls: the middle half of
    the edge comes within :data:`PARTY_WALL_M` of ``others``."""
    if others is None or others.is_empty:
        return (False, False, False, False)
    c = fit.corners()
    out = []
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        mid = shapely.LineString([a + 0.25 * (b - a), a + 0.75 * (b - a)])
        out.append(bool(mid.distance(others) <= PARTY_WALL_M))
    return tuple(out)


#: How a building's recorded look is found again for drawing (:func:`_look_of`).
#: 2: landmark looks, the pack's own and the library's generic ones, are found too.
LOOK_OF_VERSION = "2"


def _look_of(style: Style, sc: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The look recorded in ``sc``, with its shared look filled in: a landmark look
    (ADR 0133, 0136) by its source and index, else a class look of the pack by id."""
    look_id = sc.get("look")
    if style.pack_id is None or look_id is None:
        return None
    pack = building_pack(style.pack_id, style.pack_sha256)
    if sc.get("look_by") == "landmark":
        key = {"pack": "landmark_looks", "generic": "generic_landmarks"}.get(
            str(sc.get("landmark_source"))
        )
        entries = list(pack.get(key) or ()) if key else []
        i = int(sc.get("landmark_index", -1))
        if 0 <= i < len(entries) and entries[i]["look"].get("id") == look_id:
            return dict(entries[i]["look"])
        return None
    for group in (pack.get("looks") or {}).values():
        for lk in group:
            if lk.get("id") == look_id:
                return dict(lk)
    return None


def look_windows(style: Style, sc: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The ``windows`` block of the look recorded in ``sc`` (class or landmark look),
    for the facade code to draw that look's own windows; None without one."""
    look = _look_of(style, sc)
    w = (look or {}).get("windows")
    return dict(w) if w else None


def look_eaves_m(style: Style, sc: Mapping[str, Any]) -> float:
    """The eaves overhang (m) of the look recorded in ``sc`` (``roof.eaves_m``), or 0."""
    look = _look_of(style, sc)
    return float(((look or {}).get("roof") or {}).get("eaves_m", 0.0))


def template_parapet(style: Style, sc: Mapping[str, Any], fid: str) -> dict[str, Any] | None:
    """The parapet a template building draws from its class look (ADR 0138), or None.

    A landmark look's parapet is already recorded and always drawn (ADR 0133), so it is
    left alone. Otherwise the look's ``parapet`` is drawn with probability ``share``
    (default 1) from the ``<fid>/pack-parapet`` stream, which no other draw uses; the
    recorded value leaves ``share`` out."""
    if sc.get("look_by") == "landmark":
        return None
    look = _look_of(style, sc)
    spec = (look or {}).get("parapet")
    if not spec:
        return None
    share = float(spec.get("share", 1.0))
    if share < 1.0 and float(style.rng(f"{fid}/pack-parapet").random()) >= share:
        return None
    out = {k: v for k, v in spec.items() if k != "share"}
    if spec.get("form") == "plain" and (look or {}).get("trim"):
        out["trim"] = dict((look or {})["trim"])  # the coping's tone (ADR 0138)
    return out


def pack_template(
    style: Style,
    no_lidar: Mapping[str, Any],
    row: Mapping[str, Any],
    base: float,
    neighbour_m: float | None,
    why: str,
    others: BaseGeometry | None = None,
) -> tuple[TriMesh, dict[str, Any]] | None:
    """An unobserved footprint as its pack's typical building (ADR 0115 step 3), or None
    when the pack's ``no_lidar`` has no entry for it (the caller keeps today's block).

    - **Class:** the building's archetype when its confidence reaches the style's
      ``pack_min_confidence`` and ``no_lidar`` has it; its facade group only when the
      archetype is not confidently known.
    - **Draws:** storeys from ``<feature_id>/pack-storeys``, roof form and pitch from
      ``<feature_id>/pack-roof-form`` (:func:`templates.draw_no_lidar`), so no existing
      draw moves.
    - **Height:** the median of observed neighbours within the radius (``neighbour_m``)
      wins as for every unobserved footprint, with the eaves half the roof's rise below
      it; with none that close, the pack's storeys x storey height
      (:func:`templates.template_eaves`).
    - **Solid:** a pitched template on the footprint's rectangle scaled to its area
      (LoD2), or a flat block on the footprint (LoD1) when the form is flat, the
      footprint is not one polygon without holes, it fills less than
      :data:`templates.MIN_RECTANGULARITY` of its rectangle, or the rectangle would
      stand more than :data:`TEMPLATE_MAX_OVERHANG` outside it.

    - **Overhang:** a pitched template's roof is carried past its walls by its look's
      ``roof.eaves_m`` (:func:`templates.overhang`), except along a wall that touches
      ``others`` (the neighbouring footprints: a party wall). The strips are drawn with
      the roof; the solid, and so the city model, stays the walls' (ADR 0115 amendment).

    Returns the mesh and the record's new values; a template's ``roofer`` value (written
    to the companion as ``reconstruction_params``) becomes ``{"template": {form,
    pitch_deg, eaves_m, overhang_m, overhang_kinds}}``: the city model rebuilds the solid
    from the first three, and the facade detail reads the overhang per rectangle edge."""
    sc = json.loads(row["style_choices"]) if row.get("style_choices") else {}
    name, conf = sc.get("archetype"), sc.get("archetype_confidence")
    threshold = style.pack_min_confidence
    confident = name is not None and conf is not None and float(conf) >= threshold
    if confident and name in no_lidar:
        key = str(name)
    elif not confident and sc.get("facade_group") in no_lidar:
        # only when the archetype is not known: a confident outbuilding the pack does
        # not list must not get its group's house
        key = str(sc["facade_group"])
    else:
        return None
    fid = str(row["feature_id"])
    draw = tpl_mod.draw_no_lidar(
        no_lidar[key], style.rng(f"{fid}/pack-storeys"), style.rng(f"{fid}/pack-roof-form")
    )
    fp = row["geometry"]
    fit = tpl_mod.fit_rectangle(fp)
    flat_why = None
    if draw.form == "flat":
        flat_why = "a flat roof"
    elif fit is None:
        flat_why = "not one polygon without holes"
    elif fit.rectangularity < tpl_mod.MIN_RECTANGULARITY:
        flat_why = f"rectangularity {fit.rectangularity:.2f}"
    else:
        fit = fit.scaled_to(float(fp.area))
        over = fit.overhang(fp)
        if over > TEMPLATE_MAX_OVERHANG:
            flat_why = f"overhang {over:.2f}"
    pitch, pitch_fitted = draw.pitch_deg, False
    if flat_why is None and fit is not None:
        # a deep footprint keeps the form with a lower pitch, a very deep one goes flat
        cap = float(no_lidar[key].get("max_ridge_rise_m", tpl_mod.MAX_RIDGE_RISE_M))
        fitted, pitch_fitted = tpl_mod.fitted_pitch(fit, draw.form, draw.pitch_deg, key, cap)
        if fitted is None:
            flat_why = f"a {cap:g} m roof would be under {tpl_mod.MIN_FITTED_PITCH_DEG:g}°"
        else:
            pitch = fitted
    height_from = (
        "the neighbours' median height" if neighbour_m is not None
        else f"{draw.storeys} storeys of {draw.storey_m:g} m"
    )  # fmt: skip
    pack = f"pack {style.pack_id}, no_lidar.{key}"
    form = draw.form if flat_why is None else "flat"
    choices = {**sc, "storeys": draw.storeys, "roof_form": form}
    parapet = template_parapet(style, sc, fid)
    if parapet is not None:  # ADR 0138: a class look's parapet, on templates only
        choices["parapet"] = parapet
    if pitch_fitted:
        choices["roof_pitch_fitted"] = True
    if flat_why is not None:
        eaves = tpl_mod.template_eaves(draw, neighbour_m, 0.0)
        mesh = extrude(fp, base, base + eaves)
        top = base + eaves
        values: dict[str, Any] = {
            "lod": "LoD1",
            "reconstruction_method": (
                f"procedural block: flat roof ({flat_why}); height from {height_from} "
                f"({pack}; {why})"
            ),
        }
    else:
        assert fit is not None
        rise = tpl_mod.roof_rise(fit, draw.form, pitch)
        eaves = tpl_mod.template_eaves(draw, neighbour_m, rise)
        t = tpl_mod.placed_solid(fit, base, eaves, draw.form, pitch)
        party = party_edges(fit, others)
        ov = tpl_mod.placed_overhang(
            fit, base, eaves, draw.form, pitch, look_eaves_m(style, sc), party
        )
        mesh = template_mesh(t, ov.strips)
        top = t.height_m
        choices["roof_pitch_deg"] = round(pitch, 3)
        # exactly what the city model needs to rebuild this solid (citymodel.objects),
        # and the overhang per rectangle edge (s, e, n, w) for the facade detail
        params = {
            "form": draw.form, "pitch_deg": pitch, "eaves_m": eaves,
            "overhang_m": [round(v, 3) for v in ov.overhang_m],
            "overhang_kinds": list(ov.kinds),
        }  # fmt: skip
        lowered = f", lowered from {draw.pitch_deg:.0f}° to fit" if pitch_fitted else ""
        values = {
            "lod": "LoD2",
            "reconstruction_method": (
                f"procedural template: {draw.form} {pitch:.0f}°{lowered} on the footprint's "
                f"rectangle; height from {height_from} ({pack}; {why})"
            ),
            # the companion writes this as reconstruction_params: the parameters used,
            # in place of roofer's, which built nothing here
            "roofer": {"template": params},
        }
    values.update(
        {
            "height_source": "procedural",
            "height_m": round(top - base, 3),
            "roof_elev_max_m": round(top, 3),
            "synthetic_appearance": 1,
            "style_choices": json.dumps(choices, sort_keys=True),
        }
    )
    return mesh, values


def lidar_capture_end(entries: Any) -> str | None:
    """Latest capture end date (ISO) of the lock's LiDAR, DEM and DSM sources, if any
    publishes one (the LINZ STAC collections do)."""
    ends = [
        str(e.version.get("capture_end"))[:10]
        for e in entries
        if e.role in ("lidar", "dem", "dsm")
        and isinstance(e.version, dict)
        and e.version.get("capture_end")
    ]
    return max(ends) if ends else None


def newer_footprint_height(
    rec: Mapping[str, Any], capture_end: str | None, min_ratio: float
) -> tuple[float, str] | None:
    """Latest source wins (#39): (height, edit date) when the footprint's record was
    edited after the LiDAR was captured and gives a height at least ``min_ratio`` times
    what the LiDAR measured: a building finished after the survey (the Christchurch
    stadium). Else None. Lower record heights never win: tags that miss a building's
    upper floors or a mast are common, and the LiDAR measured the building as it was."""
    if capture_end is None:
        return None
    try:
        props = json.loads(rec.get("source_properties") or "{}")
    except (TypeError, ValueError):
        return None
    h = props.get("height")
    edited = max((str(s.get("update_time") or "") for s in props.get("sources") or []), default="")
    if not h or edited[:10] <= capture_end:
        return None
    measured = float(rec.get("height_m") or 0.0)
    if float(h) < min_ratio * max(measured, 0.1):
        return None
    return float(h), edited[:10]


def _pack(meshes: list[tuple[TriMesh, tuple[int, int, int, int]]]) -> dict[str, Any]:
    """Concatenate per-building meshes for an .npz."""
    xyz, tris, kind, vstart, tstart, rgba = [], [], [], [0], [0], []
    for m, roof in meshes:
        xyz.append(m.xyz)
        tris.append(m.tris)
        kind.append(np.array([KIND_CODE.get(k, 1) for k in m.kind], dtype=np.uint8))
        vstart.append(vstart[-1] + len(m.xyz))
        tstart.append(tstart[-1] + len(m.tris))
        rgba.append(roof)
    return {
        "xyz": np.concatenate(xyz) if xyz else np.zeros((0, 3)),
        "tris": np.concatenate(tris).astype(np.int32) if tris else np.zeros((0, 3), np.int32),
        "kind": np.concatenate(kind) if kind else np.zeros(0, np.uint8),
        "vstart": np.asarray(vstart, dtype=np.int64),
        "tstart": np.asarray(tstart, dtype=np.int64),
        "roof_rgba": np.asarray(rgba, dtype=np.uint8).reshape(-1, 4),
    }


def _unpack(d: Mapping[str, Any], i: int) -> tuple[TriMesh, tuple[int, ...]]:
    v0, v1 = int(d["vstart"][i]), int(d["vstart"][i + 1])
    t0, t1 = int(d["tstart"][i]), int(d["tstart"][i + 1])
    kind = np.where(d["kind"][t0:t1] == 0, ROOF, "WallSurface")
    mesh = TriMesh(np.asarray(d["xyz"][v0:v1]), np.asarray(d["tris"][t0:t1], dtype=np.int64), kind)
    return mesh, tuple(int(v) for v in d["roof_rgba"][i])


def _class6_by_building(laz: list[str], polys: dict[str, BaseGeometry]) -> dict[str, FloatArray]:
    """The class-6 points (x, y, z) inside each footprint."""
    if not polys:
        return {}
    ids = list(polys)
    geoms = [polys[i] for i in ids]
    x0, y0, x1, y1 = shapely.total_bounds(geoms)
    tree = shapely.STRtree(geoms)
    zs: dict[str, list[FloatArray]] = {}
    for path in laz:
        pipe = pdal.Pipeline(
            json.dumps(
                [
                    {"type": "readers.las", "filename": path},
                    {"type": "filters.range", "limits": "Classification[6:6]"},
                    {"type": "filters.crop", "bounds": f"([{x0},{x1}],[{y0},{y1}])"},
                ]
            )
        )
        if not pipe.execute():
            continue
        a = pipe.arrays[0]
        pi, fi = tree.query(shapely.points(a["X"], a["Y"]), predicate="within")
        xyz = np.column_stack([a[k].astype(np.float64) for k in ("X", "Y", "Z")])
        for f in np.unique(fi):
            zs.setdefault(ids[int(f)], []).append(xyz[pi[fi == f]])
    return {k: np.concatenate(v) for k, v in zs.items()}


def _boundary_pieces(
    ctx: BuildContext, style: Style, feats: StageResult
) -> list[tuple[Any, dict[str, Any]]]:
    """The boundary pieces ``--style auto`` places buildings by (P2-57, ADR 0144), as
    ``(polygon, codes)``: the features stage's OSM boundaries table (ADR 0142), or with
    ``boundaries: naturalearth`` the Natural Earth admin-1 areas meeting the AOI and its
    halo. Without the source the build stops: an auto style needs it."""
    if style.pack_boundaries == "naturalearth":
        return naturalearth_pieces(ctx)
    out = feats.outputs.get("osm_boundaries")
    if out is None:
        raise StageError(
            "--style auto needs the osm.boundaries source in the lock (ADR 0142); "
            "add it to the profile and acquire again"
        )
    t = gpd.read_parquet(feats.dir / out["file"])
    cols = [c for c in geo_mod.CODE_COLUMNS if c in t.columns]
    return [
        (g, {c: (None if pd.isna(v) else str(v)) for c, v in zip(cols, vals, strict=True)})
        for g, *vals in zip(t.geometry.values, *(t[c] for c in cols), strict=True)
    ]


def naturalearth_pieces(ctx: BuildContext) -> list[tuple[Any, dict[str, Any]]]:
    """Natural Earth admin-1 areas (the ``admin_boundaries`` source, ADR 0144) meeting the
    AOI and its halo, clipped to that box, in the processing CRS, sorted by their
    representative points: ``iso_a2`` is the country (from ``iso_3166_2`` where Natural
    Earth gives none) and ``iso_3166_2`` the subdivision (departments in France)."""
    entry = ctx.entry_by_role("admin_boundaries", required=False)
    if entry is None:
        raise StageError(
            "--style auto with boundaries naturalearth needs the naturalearth.admin1_10m "
            "source in the lock (ADR 0144); add it to the profile and acquire again"
        )
    box84 = ctx.aoi.halo_crs84(ctx.halo_m)
    t = gpd.read_file(f"zip://{ctx.asset_file(entry)}", bbox=tuple(box84.bounds))
    if t.crs is not None and t.crs.to_epsg() != 4326:
        t = t.to_crs(4326)
    frame = shapely.box(*ctx.aoi.nztm.buffer(ctx.halo_m).bounds)
    t = t.to_crs(crs.horizontal_crs())
    out = []
    for g, a2, sub in zip(t.geometry.values, t["iso_a2"], t["iso_3166_2"], strict=True):
        piece = g.intersection(frame)
        if piece.is_empty or piece.area == 0:
            continue
        sub_s = str(sub) if isinstance(sub, str) and "-" in sub else None
        a2_s = str(a2) if isinstance(a2, str) and len(a2) == 2 and a2.isalpha() else None
        country = a2_s or (sub_s.split("-", 1)[0] if sub_s else None)
        out.append((piece, {"iso3166_1": country, "iso3166_2": sub_s}))
    out.sort(key=lambda p: tuple(p[0].representative_point().coords[0]))
    return out


@dataclass
class SurfaceChecked:
    """What the surface check (``surface_check``) did to one batch."""

    #: Building points left out before roofer ran again.
    removed: dict[str, int] = field(default_factory=dict)
    #: Kept: most of the building is above the DSM, so it is newer.
    newer: list[str] = field(default_factory=list)
    rejected: dict[str, str] = field(default_factory=dict)
    #: The height each checked model may reach.
    limits: dict[str, float] = field(default_factory=dict)


def roofer_again(
    job: Mapping[str, Any],
    work: Path,
    features: dict[str, Feature],
    polys: Mapping[str, BaseGeometry],
    limits: Mapping[str, float],
) -> None:
    """Run roofer on ``polys`` without their building points above ``limits``, and put
    the new models in ``features`` (none where roofer gives none)."""
    if not polys:
        return
    path = work / "points.laz"
    surface_check.write_clean_laz(job["laz"], polys, limits, path)
    res = run_batch(
        {
            "dir": str(work / "roofer"),
            "footprints": {fid: shapely.to_wkb(g, hex=True) for fid, g in polys.items()},
            "laz": [str(path)],
            "jobs": 1,
            "roofer": job["roofer"],
        }
    )
    for fid in polys:
        features.pop(fid, None)
    if res["cityjsonseq"]:
        _, it = read_cityjsonseq(work / res["cityjsonseq"])
        features.update({f.feature_id: f for f in it})
    path.unlink()


def _has_model(feat: Feature) -> bool:
    """Whether roofer made a building model; when it skips one, the feature is only the
    flat footprint at the ground."""
    a = feat.attributes
    standard = bool(a.get("rf_success")) and a.get("rf_extrusion_mode") == "standard"
    return standard and len(feat.vertices) > 0


def check_decks(
    job: Mapping[str, Any],
    batch_dir: Path,
    features: dict[str, Feature],
    polys: Mapping[str, BaseGeometry],
    class6: dict[str, FloatArray],
) -> dict[str, int]:
    """Leave a bridge deck's points out of the buildings below it (``decks``) and make
    those roofs again. Returns the number of points left out per building."""
    cfg = job["deck_check"]
    lines = [decks.DeckLine(shapely.from_wkb(bytes.fromhex(w)), *m) for w, *m in job["decks"]]
    box = (
        shapely.union_all([d.line for d in lines] + list(polys.values()))
        .buffer(decks.PAST_END_M)
        .bounds
    )
    dsm, dem = DeckProbe(job["deck_surfaces"], box), RasterProbe(job["dem"], box)
    all_decks = [
        decks.Deck(
            d.line,
            d.width_m / 2 + float(cfg["reach_m"]),
            deck_profile(d.line, d.width_m, dsm, dem, job["deck_profile"], d.stairs, d.crossing),
            d.level,
        )
        for d in lines
    ]
    limits: dict[str, float] = {}
    removed: dict[str, int] = {}
    for fid in sorted(polys):
        pts = class6.get(fid)
        if pts is None or not len(pts):
            continue
        level = job["levels"].get(fid, 0)
        at = [
            d
            for d in all_decks
            if d.level > level and shapely.dwithin(d.line, polys[fid], d.reach_m)
        ]
        # Without a model the building is a block, whose height comes from these points.
        feat = features.get(fid)
        top = float((feat.vertices if feat and _has_model(feat) else pts)[:, 2].max())
        limit = decks.deck_limit(pts, dem(pts[:, 0], pts[:, 1]), top, at, cfg)
        if limit is not None:
            limits[fid] = limit
            removed[fid] = int((pts[:, 2] > limit).sum())
            class6[fid] = pts[pts[:, 2] <= limit]
    roofer_again(job, batch_dir / "deck_check", features, {f: polys[f] for f in limits}, limits)
    return removed


def check_surface(
    job: Mapping[str, Any],
    batch_dir: Path,
    features: dict[str, Feature],
    polys: Mapping[str, BaseGeometry],
    class6: dict[str, FloatArray],
    dsm: Any,
) -> SurfaceChecked:
    """Look again at the models that stand far above the DSM (``surface_check``).
    Replaces the reconstructed ones in ``features`` and their points in ``class6``."""
    cfg = job["surface_check"]
    over, margin = float(cfg["over_m"]), float(cfg["margin_m"])
    out = SurfaceChecked()
    tops = surface_check.surface_tops(dsm, {fid: polys[fid] for fid in features if fid in polys})
    for fid in surface_check.too_high(features, tops, over):
        pts = class6.get(fid, np.zeros((0, 3)))
        high = surface_check.high_points(pts, tops[fid], margin)
        if len(pts) and high.mean() > float(cfg["max_point_share"]):
            out.newer.append(fid)
            continue
        out.limits[fid] = tops[fid] + over
        if high.any():
            out.removed[fid] = int(high.sum())
            class6[fid] = pts[~high]
    roofer_again(
        job,
        batch_dir / "surface_check",
        features,
        {fid: polys[fid] for fid in sorted(out.removed)},
        {fid: tops[fid] + margin for fid in out.removed},
    )
    left = {fid: features[fid] for fid in out.limits if fid in features}
    for fid in surface_check.too_high(left, tops, over):
        z = float(features[fid].vertices[:, 2].max()) - tops[fid]
        out.rejected[fid] = f"roof {z:.1f} m above the surface model"
    return out


def check_leaves(
    job: Mapping[str, Any],
    batch_dir: Path,
    features: dict[str, Feature],
    polys: Mapping[str, BaseGeometry],
    class6: dict[str, FloatArray],
    skip: Collection[str] = (),
) -> dict[str, int]:
    """Look again at the models that stand above their solid roof because of leaves, in a
    survey with tree classes (``solid_roofs``, ADR 0016). Replaces them in ``features`` and
    their points in ``class6``; returns how many points were left out of each. ``skip``:
    buildings left alone, as those under a bridge, whose points above are the deck."""
    tops = {
        fid: float(f.vertices[:, 2].max())
        for fid, f in features.items()
        if fid in polys and fid not in skip and _has_model(f)
    }
    limits = solid.roofs_under_leaves(job["laz"], polys, tops, job["leaves"])
    removed: dict[str, int] = {}
    for fid, limit in sorted(limits.items()):
        high = class6[fid][:, 2] > limit
        removed[fid] = int(high.sum())
        class6[fid] = class6[fid][~high]
    roofer_again(job, batch_dir / "leaves", features, {f: polys[f] for f in removed}, limits)
    return removed


#: ``reconstruction_method`` of a block whose roof was found under the leaves (ADR 0016).
UNDER_TREES_METHOD = "lod1 extrusion (P70 of a roof seen under trees)"


def hidden_heights(
    job: Mapping[str, Any],
    features: Mapping[str, Feature],
    polys: Mapping[str, BaseGeometry],
    class6: Mapping[str, FloatArray],
    dem: Any,
    dsm: Any,
    under_deck: Collection[str],
    only: Collection[str] | None = None,
) -> tuple[dict[str, Heights], set[str]]:
    """The heights of the buildings that would be as tall as the trees over them (ADR 0016):
    those with neither a roof from roofer nor enough building points, whose height would
    come from the DSM, under trees for the most part.

    The roof found among the tree points gives the height. Without one, it is the mapped
    height or storeys, else the default, but never above the DSM: a building can't stand
    higher than the trees that hide it. Also returns those that this limit lowered.

    ``only``: at a survey without tree classes, the buildings whose roof can't be seen
    (:func:`solid.clean`). No others are looked at there."""
    tall: dict[str, Heights] = {}
    for b in job["buildings"]:
        fid = b["feature_id"]
        feat = features.get(fid)
        c6 = class6.get(fid, np.zeros((0, 3)))
        made = feat is not None and feat.attributes.get("rf_success", False)
        made = made and feat is not None and feat.attributes.get("rf_extrusion_mode") == "standard"
        if made or len(c6) >= MIN_LIDAR_POINTS or fid in under_deck:
            continue
        if only is not None and fid not in only:
            continue
        h = lod1_heights(polys[fid], dem, dsm, c6[:, 2], b["height_m"], b["num_floors"])
        if h.source == "dsm" and h.roof - h.ground > solid.MIN_ABOVE_M:
            tall[fid] = h
    cfg = job["under_trees"]
    found = solid.under_trees(
        job["laz"], {f: polys[f] for f in tall}, {f: h.ground for f, h in tall.items()},
        cfg, cfg["solid"],
    )  # fmt: skip
    record = {b["feature_id"]: b for b in job["buildings"]}
    out: dict[str, Heights] = {}
    capped: set[str] = set()
    for fid, seen in found.items():
        top = tall[fid]
        if seen.roof is not None:
            out[fid] = Heights(
                top.ground, seen.roof, "lidar_percentile", CONFIDENCE["dsm"], seen.n_points
            )
            continue
        b = record[fid]
        h = lod1_heights(
            polys[fid], dem, None, np.zeros(0), b["height_m"], b["num_floors"],
            record_height_modelled=bool(b.get("height_modelled")),
        )  # fmt: skip
        if h.source == "default" and polys[fid].area < float(cfg["small_m2"]):
            h = replace(h, roof=h.ground + float(cfg["small_height_m"]))  # a shed, not a house
        out[fid] = below_cover(h, polys[fid], dsm)
        if out[fid].roof < h.roof:
            capped.add(fid)
    return out, capped


def check_carried_on(
    job: Mapping[str, Any],
    batch_dir: Path,
    features: dict[str, Feature],
    polys: Mapping[str, BaseGeometry],
    class6: Mapping[str, FloatArray],
    trees: solid.Cleaned,
) -> None:
    """Make the models again in which roofer carried a face on, under leaves, to far above
    or below the building's roof points (``solid_roofs.max_beyond_share``, ADR 0016): now
    with the ground that was left out there. The model with less of that stays."""
    cfg = job["solid_roofs"]

    def beyond(fid: str) -> float:
        f = features.get(fid)
        if f is None or not _has_model(f):
            return math.inf
        area = solid.area_beyond(f, class6[fid][:, 2], float(cfg["max_beyond_m"]))
        return float(area / max(polys[fid].area, 1e-9))

    wild = {
        fid: beyond(fid)
        for fid in trees.ground_out
        if fid in features
        and _has_model(features[fid])
        and len(class6.get(fid, ())) >= MIN_LIDAR_POINTS
    }
    first = {f: features[f] for f, w in wild.items() if w > float(cfg["max_beyond_share"])}
    if not first:
        return
    laz = batch_dir / "carried_on" / "ground.laz"
    solid.ground_back(trees.path, laz)
    roofer_again(
        {**job, "laz": [str(laz)]},
        batch_dir / "carried_on",
        features,
        {fid: polys[fid] for fid in sorted(first)},
        dict.fromkeys(first, math.inf),
    )
    laz.unlink()
    for fid, feat in first.items():
        if beyond(fid) < wild[fid]:
            trees.ground_kept.append(fid)
        else:
            features[fid] = feat


def observed_heights(records: Sequence[Mapping[str, Any]]) -> list[tuple[float, float, float]]:
    """(x, y, height) of the buildings whose height others near them may take. A height
    measured on a modelled surface is none (it is terrain noise or canopy: docs, 29 December
    2026), and neither is the default height (Basel, row 65: 40 buildings got 6.0 m)."""
    return [
        (r["geometry"].centroid.x, r["geometry"].centroid.y, float(r["height_m"]))
        for r in records
        if r["height_source"] not in ("not_observed", "model", "default") and r.get("height_m")
    ]


def process_batch(job: dict[str, Any]) -> dict[str, Any]:
    """One L2-cell batch (runs in a worker process). See the module docstring."""
    base_style = Style(job["style"], "")
    by_pack = {pid: Style(doc, "") for pid, doc in (job.get("styles") or {}).items()}
    batch_dir = Path(job["dir"])
    polys = {b["feature_id"]: shapely.from_wkb(bytes.fromhex(b["wkb"])) for b in job["buildings"]}
    trees: solid.Cleaned | None = None
    survey = job["laz"]
    if job.get("solid_roofs") and job["laz"]:
        # A survey without tree classes: everything below sees only the solid points.
        kinds = {b["feature_id"]: b["mapped_class"] for b in job["buildings"]}
        trees = solid.clean(job["laz"], polys, job["solid_roofs"], batch_dir / "solid.laz", kinds)
        job = {**job, "laz": [str(trees.path)]}
    roofer_out = run_batch(
        {
            "dir": str(batch_dir / "roofer"),
            "footprints": {b["feature_id"]: b["wkb"] for b in job["buildings"]},
            "laz": job["laz"],
            "jobs": 1,
            "roofer": job["roofer"],
        }
    )
    features: dict[str, Feature] = {}
    if roofer_out["cityjsonseq"]:
        _, it = read_cityjsonseq(batch_dir / roofer_out["cityjsonseq"])
        features = {f.feature_id: f for f in it}

    class6 = _class6_by_building(job["laz"], polys)
    if trees is not None:
        check_carried_on(job, batch_dir, features, polys, class6, trees)
    dem = rasterio.open(job["dem"])
    dsm = rasterio.open(job["dsm"]) if job["dsm"] else None
    under_deck = (
        check_decks(job, batch_dir, features, polys, class6)
        if dsm is not None and job.get("decks")
        else {}
    )
    checked = SurfaceChecked()
    if dsm is not None and job.get("surface_check"):
        checked = check_surface(job, batch_dir, features, polys, class6, dsm)
    under_leaves = (
        check_leaves(job, batch_dir, features, polys, class6, under_deck)
        if job.get("leaves")
        else {}
    )
    left_out = {
        fid: under_deck.get(fid, 0) + checked.removed.get(fid, 0) + under_leaves.get(fid, 0)
        for fid in under_deck.keys() | checked.removed.keys() | under_leaves.keys()
    }
    hidden: dict[str, Heights] = {}
    capped: set[str] = set()
    if dsm is not None and job.get("under_trees"):
        only = None if trees is None else {f for f, gone in trees.no_roof.items() if not gone}
        hidden, capped = hidden_heights(
            {**job, "laz": survey}, features, polys, class6, dem, dsm, under_deck, only
        )
    ortho = rasterio.open(job["ortho"]) if job["ortho"] else None
    terrain_at = TerrainAt(job["terrain_meshes"], job["l3_size"])

    records: list[dict[str, Any]] = []
    l3_meshes: list[tuple[TriMesh, tuple[int, int, int, int]]] = []
    l1_meshes: list[tuple[TriMesh, tuple[int, int, int, int]]] = []
    roof_dsm_diffs: list[float] = []
    roof_dsm_idx: list[int] = []  # the record each diff belongs to
    for b in job["buildings"]:
        fid = b["feature_id"]
        fp = polys[fid]
        auto = b.get("auto")  # P2-57: under --style auto, the building's own pack
        style = by_pack.get(str(auto.get("pack")), base_style) if auto else base_style
        c6 = class6.get(fid, np.zeros((0, 3)))
        # Under a bridge the DSM shows the deck, not this building.
        own_dsm = None if fid in under_deck else dsm
        if trees is not None and fid in trees.no_roof:  # the DSM shows the trees over it
            own_dsm = None
        h: Heights = lod1_heights(
            fp, dem, own_dsm, c6[:, 2], b["height_m"], b["num_floors"], lidar_xy=c6[:, :2],
            record_height_modelled=bool(b.get("height_modelled")),
        )  # fmt: skip
        if dsm is not None and own_dsm is None and fid not in under_deck:
            h = below_cover(h, fp, dsm)
        h = hidden.get(fid, h)
        rgba, n_px, spread = (
            colour.roof_evidence(ortho, fp) if ortho else (colour.ROOF_FALLBACK_RGBA, 0, 0.0)
        )
        tall = h.roof - h.ground >= roofs_mod.TALL_M
        layover = tall and spread > roofs_mod.TALL_MAX_SPREAD
        roof_observed = n_px >= colour.MIN_PIXELS and not layover
        arch = None
        if b.get("arch") is not None:  # ADR 0075: archetype once the height is known
            a = b["arch"]
            form = arch_mod.Form(a["area_m2"], h.roof - h.ground, a["adjacency"], b["num_floors"])
            arch = arch_mod.classify(
                [form], [tuple(a["classes"])], [a["land"]], [b.get("context")], job["arch_cfg"],
                [a.get("register")],
            )[0]  # fmt: skip
        reg = (b.get("arch") or {}).get("register") or {}
        year = landmarks.built_year(reg.get("year"), b.get("tags"))  # row 47
        facade_rgba, rgba, choices = appearance(
            style, fid, b["group"], rgba, roof_observed, b.get("context"), arch, b.get("tags"),
            year,
        )  # fmt: skip
        if b.get("arch") is not None:
            choices.update(register_choices(b["arch"].get("register")))
        if auto:
            choices.update(auto)
        feat = features.get(fid)
        attrs = feat.attributes if feat else {}
        # Wall base: our DEM ground, lowered to meet the rendered (L3) terrain wherever
        # it dips below along the outline, so sloping sites show no gap (ADR 0016).
        outline = outline_samples(fp)
        terr = terrain_at(outline)
        base = h.ground
        if np.isfinite(terr).any():
            base = min(base, float(np.nanmin(terr)) - BASE_BELOW_TERRAIN_M)
        lod1_block = extrude(fp, base, h.roof)
        reason = ""
        high = checked.rejected.get(fid)
        chosen: TriMesh | None = None
        block: TriMesh | None = None
        lod, method, source, conf = "LoD1", "lod1 extrusion (P70)", h.source, h.confidence
        if fid in hidden and h.source == "lidar_percentile":
            method = UNDER_TREES_METHOD
        if feat is None:
            reason = "not in roofer output"
        elif not attrs.get("rf_success", False):
            reason = "roofer success=false"
        elif attrs.get("rf_extrusion_mode") != "standard":
            reason = f"roofer extrusion_mode={attrs.get('rf_extrusion_mode')}"
        else:
            try:
                block = snap_ground(mesh_lod(feat, "1.2"), base)
            except CityJSONError as e:
                reason = f"LoD1.2: {e}"
            try:
                m22 = snap_ground(mesh_lod(feat, "2.2"), base)
                bad = validate_lod22(m22, base) or high
                if bad is None:
                    chosen = m22
                    lod, method = "LoD2.2", f"roofer {ROOFER_VERSION} LoD2.2"
                else:
                    reason = f"LoD2.2 rejected: {bad}"
            except CityJSONError as e:
                reason = f"LoD2.2: {e}"
            if high and block is not None and block.xyz[:, 2].max() > checked.limits[fid]:
                block = None  # roofer's block stands that high too: use our own
            if chosen is None and block is not None:
                chosen = block
                lod, method = "LoD1.2", f"roofer {ROOFER_VERSION} LoD1.2"
            if chosen is not None:
                source = "lidar_roofer"
                rmse = attrs.get(f"rf_rmse_lod{lod[3:].replace('.', '')}")
                conf = 0.9 if rmse is not None and rmse < 0.5 else 0.7
        if chosen is None:
            chosen = lod1_block
        if block is None:
            block = lod1_block

        roof_top = (
            float(chosen.xyz[chosen.tris[chosen.kind == ROOF]][..., 2].max())
            if np.any(chosen.kind == ROOF)
            else h.roof
        )
        rp = fp.representative_point()
        at_rp = roof_height_at(chosen, np.array([rp.x]), np.array([rp.y]))[0]
        # QA: LoD2.2 roof vs DSM cells inside the footprint shrunk by 0.5 m.
        dsm_med = None
        if lod == "LoD2.2" and own_dsm is not None:
            inner = fp.buffer(-0.5)
            if not inner.is_empty:
                cells = raster_cells(own_dsm, inner)
                if len(cells):
                    rz = roof_height_at(chosen, cells[:, 0], cells[:, 1])
                    ok = np.isfinite(rz)
                    if ok.any():
                        d = np.abs(rz[ok] - cells[ok, 2])
                        roof_dsm_diffs.extend(d.tolist())
                        roof_dsm_idx.extend([len(records)] * len(d))
                        dsm_med = float(np.median(d))
        if layover:
            choices["roof_colour_rejected"] = f"tall building, luminance spread {spread:.3f}"
        group = str(choices.get("facade_group", b["group"]))  # ADR 0077
        rt = style.building_section(b.get("context"), group, choices.get("archetype"))[0].get(
            "roof_texture"
        )
        if rt:
            slope = roofs_mod.roof_slope_deg(chosen.xyz, chosen.tris, chosen.kind == ROOF)
            rng = np.random.Generator(np.random.PCG64([style.seed(fid), 31]))
            choices["roof_pattern"] = roofs_mod.roof_pattern(rng, rt, slope, group, rgba)
            if choices.get("roof_material") in textures.LOOK_ROOF_PATTERNS:
                choices["roof_pattern"] = choices["roof_material"]  # after the draw
        # Measured on the geometry written, not on ``base``: > 0 means it floats.
        gap = float(chosen.xyz[:, 2].min()) - terr
        gap_max = float(np.nanmax(gap)) if np.isfinite(gap).any() else None
        records.append(
            {
                "feature_id": fid,
                "lod": lod,
                "reconstruction_method": method,
                # P2-23, ADR 0108: heights measured on a modelled source say "model"
                "height_source": provenance.height_source(
                    source,
                    bool(b["modelled"])
                    if "modelled" in b  # ADR 0145: by where the building stands
                    else bool(job.get("modelled_dsm" if source == "dsm" else "modelled_lidar")),
                ),
                "height_confidence": conf,
                "fallback_reason": reason,
                "ground_elev_m": round(h.ground, 3),
                "base_elev_m": round(base, 3),
                "roof_elev_max_m": round(roof_top, 3),
                "roof_elev_at_point_m": round(float(at_rp), 3) if np.isfinite(at_rp) else None,
                "height_m": round(roof_top - h.ground, 3),
                "lod1_source": h.source,
                "lod1_height_m": round(h.roof - h.ground, 3),
                "lod1_points": h.n_points,
                "lod1_reach": h.reach,
                "roof_rgba": list(rgba),
                "facade_rgba": list(facade_rgba),
                "roof_colour_observed": roof_colour_seen(roof_observed, choices),
                "style_profile": style.ref,
                "style_seed": str(style.seed(fid)),
                "style_choices": json.dumps(choices, sort_keys=True),
                "roof_pixels": n_px,
                "roof_spread": spread,
                "roof_dsm_median_abs_m": None if dsm_med is None else round(dsm_med, 4),
                "base_gap_max_m": None if gap_max is None else round(gap_max, 4),
                "roofer": {
                    k: v for k, v in attrs.items() if k.startswith("rf_") and k not in VOLATILE
                }
                # provenance: the LiDAR points left out as a crane's or a bridge deck's
                # (ADR 0016, amended)
                | ({"points_left_out": left_out[fid]} if fid in left_out else {}),
            }
        )
        l3_meshes.append((chosen, rgba))
        l1_meshes.append((block, rgba))
    dem.close()
    for ds in (dsm, ortho):
        if ds is not None:
            ds.close()
    if trees is not None:
        trees.path.unlink(missing_ok=True)
    np.savez_compressed(batch_dir / "l3.npz", **_pack(l3_meshes))
    np.savez_compressed(batch_dir / "l1.npz", **_pack(l1_meshes))
    diffs = np.asarray(roof_dsm_diffs)
    (batch_dir / "roof_dsm_abs.npy").write_bytes(diffs.astype(np.float32).tobytes())
    idx = np.asarray(roof_dsm_idx, dtype=np.int32)
    (batch_dir / "roof_dsm_idx.npy").write_bytes(idx.tobytes())
    return {
        "roofer": roofer_out,
        "records": records,
        "surface_check": {
            "points_left_out": sorted(checked.removed),
            "newer_than_dsm": checked.newer,
            "rejected": sorted(checked.rejected),
        },
        "under_deck": sorted(under_deck),
        "solid_roofs": None if trees is None else trees.summary(),
        "under_leaves": sorted(under_leaves),
        "under_trees": {fid: h.source for fid, h in sorted(hidden.items())},
        "under_trees_capped": sorted(capped),
    }


# ---------------------------------------------------------------- tiles


@dataclass(frozen=True)
class WallTexture:
    """A facade texture: u along each wall in bays of ``bay_m``, v up in storeys of
    ``storey_m``."""

    material: MaterialSpec
    bay_m: float
    storey_m: float
    #: A texture coordinate on plain wall (ADR 0078): party walls and narrow faces.
    blank: tuple[float, float] | None = None
    #: How far up a storey the texture's windows reach (ADR 0146): a gable end's row
    #: is plain where its windows would reach above the eaves.
    window_head: float = 0.83
    #: The part of a bay's width the texture's window takes (ADR 0146): the plain area
    #: of a gable ends beside a window, not across one.
    window_span: tuple[float, float] = (0.0, 1.0)
    #: How far up a storey the texture's windows start (ADR 0146).
    window_sill: float = 0.0
    #: The texture's pattern and window contrast: the door's bay and a glass door
    #: follow them (ADR 0143 amendment).
    pattern: str = "punched"
    contrast: float = 0.5


@dataclass(frozen=True)
class RoofTexture:
    """A procedural roof texture (ADR 0031), ``tile_m`` metres per repeat, and the
    mean brightness that COLOR_0 is divided by."""

    material: MaterialSpec
    tile_m: float
    mean: float


@dataclass(frozen=True)
class Texturing:
    """Textures of an L3 building tile: the shared facade texture, per-group facade
    textures (ADR 0029; ``groups``) and the procedural roof textures by pattern
    (ADR 0031; ``roofs``; empty for untextured roofs)."""

    walls: MaterialSpec
    roof_material: MaterialSpec
    bay_m: float
    storey_m: float
    groups: Mapping[str, WallTexture] = field(default_factory=dict)
    roofs: Mapping[str, RoofTexture] = field(default_factory=dict)
    blank: tuple[float, float] | None = None  # of the shared facade texture (ADR 0078)
    #: ``buildings.walls`` (ADR 0078): fit the facade to the walls; None = metres.
    walls_cfg: Mapping[str, Any] | None = None
    #: Gains one QA entry per building with a plinth band (ADR 0148); None draws none.
    plinths: list[dict[str, Any]] | None = None
    #: Gains one QA entry per building with a soffit and fascia (ADR 0147).
    eaves: list[dict[str, Any]] | None = None
    #: Gains one QA entry per building with a gable end cut at its eaves (ADR 0146).
    gables: list[dict[str, Any]] | None = None
    #: Gains one QA entry per building with a shared wall, or a window its top cuts.
    shared: list[dict[str, Any]] | None = None
    #: Gains one QA entry per building with a door: on its wall face, or why not.
    doors: list[dict[str, Any]] | None = None

    def wall_for(
        self, group: str | None, variant: int | None = None, look: str | None = None
    ) -> tuple[str, WallTexture]:
        """(primitive key, texture) of a building's walls: its look's own windows
        (``look``: a key of :func:`look_walls`, ADR 0157), else its group's variant
        (issue #31), else its group's texture (ADR 0029), else the shared one."""
        if look is not None and look in self.groups:
            return f"walls-{look}", self.groups[look]
        if group is not None and variant is not None and f"{group}-v{variant}" in self.groups:
            key = f"{group}-v{variant}"
            return f"walls-{key}", self.groups[key]
        if group is not None and group in self.groups:
            return f"walls-{group}", self.groups[group]
        return "walls", WallTexture(self.walls, self.bay_m, self.storey_m, self.blank)


#: Pixels a side of each roof normal map (ADR 0118). Gravel is noise, which PNG
#: cannot compress, so it is coarser (5 KB against 26 KB at 128 px).
ROOF_NORMAL_PX: Mapping[str, int] = {"corrugated": 128, "tile": 128, "membrane": 128, "gravel": 64}


#: Roughness of a glass roof: smoother than any other roof, so it catches the sun.
GLASS_ROOF_ROUGHNESS = 0.2


def roof_normal_px(pattern: str, rt: Mapping[str, Any]) -> int:
    """Pixels a side of a pattern's normal map: the style's ``relief_px`` (gravel at
    half of it), or the default of :data:`ROOF_NORMAL_PX`."""
    px = rt.get("relief_px")
    if px is None:
        return ROOF_NORMAL_PX[pattern]
    return int(px) // 2 if pattern == "gravel" else int(px)


def roof_textures(rt: Mapping[str, Any] | None, roughness: float) -> dict[str, RoofTexture]:
    """The style's roof textures, by pattern (none without ``roof_texture``)."""
    if not rt:
        return {}
    seed = int(rt["seed"])
    relief = rt.get("relief") or {}  # ADR 0118: a normal map for the patterns listed

    def normal(p: str) -> TextureSlot | None:
        if p not in relief:
            return None
        png = detail.roof_normal_png(
            p, roof_normal_px(p, rt), float(rt["tile_m"][p]), float(relief[p]), seed
        )
        return TextureSlot(TextureSpec(png, "image/png", repeat=True))

    return {
        p: RoofTexture(
            MaterialSpec(
                f"buildings-roofs-{p}",
                roughness=roughness,
                texture=TextureSpec(textures.roof(p, seed), repeat=True),
                normal_texture=normal(p),
            ),
            float(rt["tile_m"][p]),
            textures.roof_mean(p, seed),
        )
        for p in roofs_mod.ROOF_PATTERNS
    } | {
        # A look's own roof (a glasshouse): used only by a building whose look gives
        # it, so a tile without one is written as before.
        p: RoofTexture(
            MaterialSpec(
                f"buildings-roofs-{p}",
                roughness=GLASS_ROOF_ROUGHNESS,
                texture=TextureSpec(textures.roof(p, seed), repeat=True),
            ),
            textures.GLASS_ROOF_TILE_M,
            textures.roof_mean(p, seed),
        )
        for p in textures.LOOK_ROOF_PATTERNS
    }


def _style_choice(row: Mapping[str, Any], key: str) -> str | None:
    sc = row.get("style_choices")
    if not sc:
        return None
    v = (json.loads(sc) if isinstance(sc, str) else sc).get(key)
    return None if v is None else str(v)


def facade_group_of(row: Mapping[str, Any]) -> str | None:
    """The facade group recorded in a building's ``style_choices``."""
    return _style_choice(row, "facade_group")


FACADE_GROUP_NAMES = ("residential", "commercial", "industrial", "stadium", "other")


def facade_variants(ft: Mapping[str, Any] | None, group: str) -> list[dict[str, Any]]:
    """The facade texture variants of a group (issue #31): ``by_group.<g>.variants``,
    else the shared ``variants``; each merged over the group's texture. One entry (the
    group's texture) when there are none."""
    if not ft:
        return [{}]
    base = {k: v for k, v in ft.items() if k not in ("by_group", "variants")}
    over = dict((ft.get("by_group") or {}).get(group) or {})
    variants = over.pop("variants", None) or ft.get("variants") or [{}]
    spec = {**base, **over}
    out = []
    for k, v in enumerate(variants):
        merged = {**spec, **{x: y for x, y in v.items() if x != "weight"}}
        merged.setdefault("seed", 0)
        merged["seed"] = int(merged["seed"]) + 101 * k  # a different render per variant
        out.append({**merged, "weight": float(v.get("weight", 1.0))})
    return out


def wall_textures(
    ft: Mapping[str, Any], roughness: float
) -> tuple[WallTexture, dict[str, WallTexture]]:
    """The shared facade texture, the per-group ones (``by_group``, ADR 0029) and the
    per-group variants (``<group>-v<k>``, issue #31)."""

    def make(name: str, p: Mapping[str, Any]) -> WallTexture:
        extra: dict[str, Any] = {}
        if p.get("pattern", "punched") != "punched":
            extra["pattern"] = str(p["pattern"])
        if "window_h" in p:
            extra["window_h"] = float(p["window_h"])
        tex = textures.facade(
            int(p["seed"]), window=float(p["window"]), contrast=float(p["contrast"]), **extra
        )
        mat = MaterialSpec(name, roughness=roughness, texture=TextureSpec(tex, repeat=True))
        blank = walls_mod.blank_uv(
            str(p.get("pattern", "punched")), float(p["window"]), float(p.get("window_h", 0.5))
        )
        head = walls_mod.window_head(
            str(p.get("pattern", "punched")), float(p["window"]), float(p.get("window_h", 0.5))
        )
        span = walls_mod.window_span(str(p.get("pattern", "punched")), float(p["window"]))
        sill = walls_mod.window_sill(str(p.get("pattern", "punched")), float(p["window"]))
        return WallTexture(
            mat, float(p["bay_m"]), float(p["storey_m"]), blank,
            window_head=head, window_span=span, window_sill=sill,
            pattern=str(p.get("pattern", "punched")), contrast=float(p["contrast"]),
        )  # fmt: skip

    base = {k: v for k, v in ft.items() if k not in ("by_group", "variants")}
    groups: dict[str, WallTexture] = {}
    for g, over in sorted((ft.get("by_group") or {}).items()):
        spec = {k: v for k, v in over.items() if k != "variants"}
        groups[g] = make(f"buildings-walls-{g}", {**base, **spec})
    for g in FACADE_GROUP_NAMES:
        variants = facade_variants(ft, g)
        if len(variants) > 1:
            for k, v in enumerate(variants):
                groups[f"{g}-v{k}"] = make(f"buildings-walls-{g}-v{k}", v)
    return make("buildings-walls", base), groups


#: Where a building's look has windows of its own, the key of their texture (a key of
#: ``Texturing.groups``), set on the record for the drawing.
LOOK_WALL = "_look_wall"


def look_walls(
    records: Sequence[dict[str, Any]], style: Style, ft: Mapping[str, Any], roughness: float
) -> dict[str, WallTexture]:
    """The facade textures of the landmark looks' own windows (ADR 0157), by key, for
    the buildings in ``records``; each such record gains its key as ``LOOK_WALL``.
    Class looks, and looks whose windows are not drawn this way, keep their group's."""
    out: dict[str, WallTexture] = {}
    styles: dict[str, Style] = {}
    contrast = float(ft["contrast"])
    for r in records:
        sc = r.get("style_choices")
        sc = json.loads(sc) if isinstance(sc, str) else (sc or {})
        if sc.get("look_by") != "landmark" or sc.get("pack") is None:
            continue
        pid = str(sc["pack"])
        if pid not in styles:
            styles[pid] = style if style.pack_id == pid else style.with_pack(pid)
        windows = look_windows(styles[pid], sc)
        if windows is None or not lookwin_mod.drawn(windows):
            continue
        lw = lookwin_mod.wall(windows, int(ft["seed"]), contrast)
        r[LOOK_WALL] = lw.key
        if lw.key not in out:
            mat = MaterialSpec(
                f"buildings-walls-{lw.key}", roughness=roughness,
                texture=TextureSpec(lw.jpeg, repeat=True),
            )  # fmt: skip
            out[lw.key] = WallTexture(
                mat, lw.bay_m, lw.storey_m, lw.blank, window_head=lw.window_head,
                window_span=lw.window_span, window_sill=lw.window_sill,
                pattern="punched", contrast=contrast,
            )  # fmt: skip
    return dict(sorted(out.items()))


def _wall_uv(tri_xyz: FloatArray, base: float, bay_m: float, storey_m: float) -> FloatArray:
    """(k, 3, 2) texture coordinates of wall triangles (k, 3, 3) in the region CRS: u along the
    face's horizontal tangent, v up from ``base``; v is negated so that, with REPEAT,
    the storey's floor is the bottom of the image."""
    n = np.cross(tri_xyz[:, 1] - tri_xyz[:, 0], tri_xyz[:, 2] - tri_xyz[:, 0])
    t = np.column_stack([-n[:, 1], n[:, 0]])
    length = np.linalg.norm(t, axis=1, keepdims=True)
    t = np.where(length > 1e-9, t / np.where(length > 1e-9, length, 1.0), [1.0, 0.0])
    u = np.einsum("kvi,ki->kv", tri_xyz[:, :, :2], t) / bay_m
    v = -(tri_xyz[:, :, 2] - base) / storey_m
    return np.stack([u, v], axis=-1)


class TerrainAt:
    """Heights of the rendered (L3) terrain at region-CRS points; NaN off the meshes. Keeps
    the ``keep`` most recently used cell meshes."""

    def __init__(self, meshes: Mapping[str, str], size: float, keep: int = 64) -> None:
        self.meshes, self.size, self.keep = meshes, size, keep
        self.cache: dict[str, MeshSampler] = {}

    def __call__(self, xy: FloatArray) -> FloatArray:
        out = np.full(len(xy), np.nan)
        cx = np.floor(xy[:, 0] / self.size).astype(int)
        cy = np.floor(xy[:, 1] / self.size).astype(int)
        for key in sorted(set(zip(cx.tolist(), cy.tolist(), strict=True))):
            path = self.meshes.get(f"{key[0]}_{key[1]}")
            if path is None:
                continue
            sampler = self.cache.pop(path, None) or MeshSampler(load_cell_mesh(Path(path)))
            self.cache[path] = sampler  # most recent last
            while len(self.cache) > self.keep:
                self.cache.pop(next(iter(self.cache)))
            sel = (cx == key[0]) & (cy == key[1])
            out[sel] = sampler(xy[sel, 0], xy[sel, 1])
        return out


def door_ground(edge: tuple[float, float, float, float], terrain: TerrainAt) -> float | None:
    """Terrain height just outside the middle of a door edge (outside: right)."""
    x0, y0, x1, y1 = edge
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    p = np.array([[(x0 + x1) / 2 + ty * 0.3, (y0 + y1) / 2 - tx * 0.3]])
    z = float(terrain(p)[0])
    return z if math.isfinite(z) else None


def mesh_outline(mesh: TriMesh) -> BaseGeometry:
    """The plan outline of a building mesh: its triangles projected to the ground,
    merged, the largest part, with sub-5 cm detail removed. roofer's walls do not
    always follow the footprint (it leaves out parts such as carports), so doors are
    placed on this outline."""
    t = mesh.xyz[mesh.tris][:, :, :2]
    polys = shapely.polygons(t)
    polys = polys[shapely.area(polys) > 1e-6]
    if not len(polys):
        return shapely.Polygon()
    u = shapely.make_valid(shapely.union_all(polys, grid_size=0.001))
    parts = [g for g in getattr(u, "geoms", [u]) if g.geom_type == "Polygon"]
    if not parts:
        return shapely.Polygon()
    return max(parts, key=lambda g: g.area).simplify(0.05)


def door_quad(row: Mapping[str, Any], door: Mapping[str, Any] | None) -> FloatArray | None:
    """(2, 3, 3) region-CRS triangles of the building's door (issue #31), facing outwards,
    ``offset_m`` proud of the wall on ``row["door_edge"]``; None without one."""
    edge = row.get("door_edge")
    if not door or edge is None or _style_choice(row, "door_colour") is None:
        return None
    width, height = float(door["width_m"]), float(door["height_m"])
    ground = float(
        row["ground_elev_m"] if row.get("door_ground_m") is None else row["door_ground_m"]
    )
    if float(row["roof_elev_max_m"]) - ground < height + 0.4:
        return None
    x0, y0, x1, y1 = edge
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    off = float(door["offset_m"])
    mx, my = (x0 + x1) / 2 + ty * off, (y0 + y1) / 2 - tx * off  # outside: right
    w = min(width, length - 0.4) / 2
    a = (mx - tx * w, my - ty * w)
    c = (mx + tx * w, my + ty * w)
    z0, z1 = ground, ground + height
    q = np.array([[*a, z0], [*c, z0], [*c, z1], [*a, z1]])
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _door_parts(
    row: Mapping[str, Any], door: Mapping[str, Any] | None, anchor: Anchor, transformer: Any
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions (6, 3), normals (6, 3) and colours (6, 4) of the door, or None."""
    quad = door_quad(row, door)
    if quad is None:
        return None
    p = nztm_to_enu(quad.reshape(-1, 3), anchor, transformer).reshape(2, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    rgba = np.asarray(hex_rgba(str(_style_choice(row, "door_colour"))), dtype=np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.tile(rgba, (6, 1))


def _door_place(
    row: Mapping[str, Any],
    door: Mapping[str, Any] | None,
    walls: FloatArray,
    origin: FloatArray,
    base: float,
    wall: WallTexture,
    cfg: Mapping[str, Any] | None,
    stats: list[dict[str, Any]] | None = None,
) -> tuple[door_mod.Placement, float, float] | None:
    """Where the building's door stands on its fitted wall (ADR 0143 amendment): the
    placement, the door's foot and the head of the ground storey; None where the
    building has no door or the facade fit finds no bay for it (the door is then drawn
    on the footprint edge, as before). ``stats`` (the stage's QA) gains one entry per
    building with a door: on its wall, or why not."""
    edge = row.get("door_edge")
    if not door or edge is None or _style_choice(row, "door_colour") is None:
        return None

    def note(why: str | None, **more: Any) -> None:
        if stats is not None:
            stats.append(
                {"feature_id": row["feature_id"], "on_wall": why is None, "why": why, **more}
            )

    if cfg is None:
        note("no fit")
        return None
    ground = float(
        row["ground_elev_m"] if row.get("door_ground_m") is None else row["door_ground_m"]
    )
    if float(row["roof_elev_max_m"]) - ground < float(door["height_m"]) + 0.4:
        return None
    local = (edge[0] - origin[0], edge[1] - origin[1], edge[2] - origin[0], edge[3] - origin[1])
    fit = door_mod.fit_of(walls, base, wall.bay_m, wall.storey_m, cfg)
    place = door_mod.place(
        fit, local, float(door["width_m"]), wall.pattern,
        walls=walls, ground=ground, height=float(door["height_m"]),
    )  # fmt: skip
    if fit is None or place is None:
        note("no bay where the door is on the wall")
        return None
    note(None, glass=place.glass)
    return place, ground, base + fit.eaves_m / fit.storeys


def _to_enu(tris: FloatArray, origin: FloatArray, anchor: Anchor, transformer: Any) -> Any:
    """ENU positions (3k, 3) and normals (3k, 3) of building-local triangles."""
    world = tris.reshape(-1, 3) + np.array([origin[0], origin[1], 0.0])
    p = nztm_to_enu(world, anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0)


def _door_on_wall_parts(
    row: Mapping[str, Any],
    door: Mapping[str, Any],
    placed: tuple[door_mod.Placement, float, float],
    walls: FloatArray,
    origin: FloatArray,
    base: float,
    wall: WallTexture,
    anchor: Anchor,
    transformer: Any,
) -> tuple[
    tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]],
    tuple[FloatArray, FloatArray, FloatArray] | None,
]:
    """The door at its place on the wall, as :func:`_door_parts` (a glass double door
    on a glazed facade, in the glazing's tones), and, on a punched facade, the ENU
    positions, normals and texture coordinates of its bay drawn again as plain wall."""
    place, ground, storey_top = placed
    tris, part = door_mod.door_triangles(
        place, ground, float(door["height_m"]), float(door["offset_m"])
    )
    pos, nrm = _to_enu(tris, origin, anchor, transformer)
    if place.glass:
        wall_rgba = row.get("facade_rgba") or colour.FACADE_RGBA
        palette = np.asarray(door_mod.glass_colours(wall_rgba, wall.contrast), dtype=np.uint8)
    else:
        rgba = hex_rgba(str(_style_choice(row, "door_colour")))
        palette = np.asarray([rgba, rgba], dtype=np.uint8)
    col = np.repeat(palette[part], 3, axis=0)
    panel = None
    if wall.pattern in door_mod.PLAIN_BAY_PATTERNS:
        ptris, puv = door_mod.bay_panel(
            place, ground, base, storey_top,
            walls=walls, door_top=ground + float(door["height_m"]),
        )  # fmt: skip
        if len(ptris):
            panel = (*_to_enu(ptris, origin, anchor, transformer), puv.reshape(-1, 2))
    return (pos, nrm, col), panel


def parapet_spec(row: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The parapet recorded in a building's ``style_choices`` (ADR 0133), or None."""
    sc = row.get("style_choices")
    if not sc:
        return None
    v = (json.loads(sc) if isinstance(sc, str) else sc).get("parapet")
    return v if isinstance(v, Mapping) and v.get("form") in ("crenellated", "plain") else None


def _parapet_parts(
    row: Mapping[str, Any],
    mesh: TriMesh,
    anchor: Anchor,
    transformer: Any,
    stats: list[dict[str, Any]] | None,
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions (3k, 3), normals (3k, 3) and colours (3k, 4) of the building's
    parapet (ADR 0137), or None: the wall colour, and a plain parapet's coping (its last
    ``coping_triangles``) in the look's trim tone (ADR 0138). Drawing only: the mesh,
    the companion and the city model are unchanged. ``stats`` (the stage's QA) gains one
    entry per building that asked for one."""
    spec = parapet_spec(row)
    if stats is None or spec is None or row.get("_official"):
        return None
    tris, st = parapet_mod.parapet_triangles(mesh, mesh_outline(mesh), spec, row.get("_party"))
    stats.append({"feature_id": row["feature_id"], **st})
    if not len(tris):
        return None
    p = nztm_to_enu(tris.reshape(-1, 3), anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    wall = np.asarray(row.get("facade_rgba") or colour.FACADE_RGBA, dtype=np.uint8)
    rgba = np.tile(wall, (len(p), 1))
    coping = int(st.get("coping_triangles", 0))
    if coping:
        rgb = looks_colour.tone(
            spec.get("trim"), tuple(float(v) / 255.0 for v in wall[:3]), looks_colour.TRIM_DEFAULT
        )
        rgba[len(p) - coping :, :3] = np.round(np.asarray(rgb) * 255.0).astype(np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.repeat(rgba, 3, axis=0)


def balcony_spec(row: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The balcony recorded in a building's ``style_choices`` (ADR 0139), or None."""
    sc = row.get("style_choices")
    if not sc:
        return None
    v = (json.loads(sc) if isinstance(sc, str) else sc).get("balcony")
    return v if isinstance(v, Mapping) and v.get("form") in balcony_mod.FORMS else None


def porch_spec(row: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The porch recorded in a building's ``style_choices`` (ADR 0143), or None."""
    sc = row.get("style_choices")
    if not sc:
        return None
    v = (json.loads(sc) if isinstance(sc, str) else sc).get("porch")
    return v if isinstance(v, Mapping) and v.get("kind") in porch_mod.KINDS else None


def _porch_parts(
    row: Mapping[str, Any],
    walls: FloatArray,
    origin: FloatArray,
    base: float,
    wall: WallTexture,
    cfg: Mapping[str, Any] | None,
    anchor: Anchor,
    transformer: Any,
    stats: list[dict[str, Any]] | None,
    door: Mapping[str, Any] | None = None,
    placed: tuple[door_mod.Placement, float, float] | None = None,
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions, normals and colours of the building's porch (ADR 0143), or None;
    as :func:`_balcony_parts`, with the slab and the posts each in its recorded colour.
    ``door`` is the style's door, whose height sets how high a canopy or porch sits;
    ``placed`` (:func:`_door_place`) is where the door was drawn, which the porch is
    centred on and measured from."""
    spec = porch_spec(row)
    if stats is None or spec is None or row.get("_official"):
        return None
    edge = row.get("door_edge")
    if edge is not None:
        edge = (edge[0] - origin[0], edge[1] - origin[1], edge[2] - origin[0], edge[3] - origin[1])
    clear = row.get("_porch_clear")
    if clear is not None:
        clear = shapely.affinity.translate(clear, -origin[0], -origin[1])
    height = float(door["height_m"]) if door and "height_m" in door else None
    width = float(door["width_m"]) if door and "width_m" in door else None
    door_s = foot = None
    if placed is not None:
        place, foot, _ = placed
        door_s, width = place.centre, place.width
        if place.glass:
            height = door_mod.DOUBLE_HEIGHT_M
    elif row.get("door_ground_m") is not None:
        foot = float(row["door_ground_m"])
    tris, part, st = porch_mod.porch_triangles(
        walls, base, wall.bay_m, wall.storey_m, edge, spec,
        keep_clear=clear, cfg=cfg or walls_mod.DEFAULTS,
        door_height_m=height, door_width_m=width, door_s=door_s, door_ground_m=foot,
    )  # fmt: skip
    if st.get("plan"):  # in the processing CRS, as every other recorded place
        st["plan"] = [
            [round(x + float(origin[0]), 3), round(y + float(origin[1]), 3)] for x, y in st["plan"]
        ]
    stats.append({"feature_id": row["feature_id"], **st})
    if not len(tris):
        return None
    world = tris.reshape(-1, 3) + np.array([origin[0], origin[1], 0.0])
    p = nztm_to_enu(world, anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    palette = np.asarray([hex_rgba(str(spec["slab"])), hex_rgba(str(spec["post"]))], dtype=np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.repeat(palette[part], 3, axis=0)


def base_spec(row: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The plinth band recorded in a building's ``style_choices`` (ADR 0148), or None."""
    sc = row.get("style_choices")
    if not sc:
        return None
    v = (json.loads(sc) if isinstance(sc, str) else sc).get("base")
    return v if isinstance(v, Mapping) and "height_m" in v and "colour" in v else None


def _plinth_parts(
    row: Mapping[str, Any],
    walls: FloatArray,
    origin: FloatArray,
    base: float,
    wall: WallTexture,
    cfg: Mapping[str, Any] | None,
    door: Mapping[str, Any] | None,
    anchor: Anchor,
    transformer: Any,
    stats: list[dict[str, Any]] | None,
    placed: tuple[door_mod.Placement, float, float] | None = None,
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions, normals and colours of the building's plinth band (ADR 0148), or
    None; as :func:`_balcony_parts`, in the band's recorded colour. ``placed`` is the
    door as it is drawn on its wall face (:func:`_door_place`); the band stops at it."""
    spec = base_spec(row)
    if stats is None or spec is None or row.get("_official"):
        return None
    edge = row.get("door_edge")
    if edge is not None:
        edge = (edge[0] - origin[0], edge[1] - origin[1], edge[2] - origin[0], edge[3] - origin[1])
    party = row.get("_party")
    if party is not None:
        party = shapely.affinity.translate(party, -origin[0], -origin[1])
    tris, st = plinth_mod.plinth_triangles(
        walls, base, wall.bay_m, wall.storey_m, spec,
        door_edge=edge, door_width_m=float((door or {}).get("width_m", 1.0)),
        door_span=None if placed is None else (
            placed[0].face.normal, placed[0].face.offset, placed[0].s0, placed[0].s1
        ),
        party=party, cfg=cfg or walls_mod.DEFAULTS,
    )  # fmt: skip
    stats.append({"feature_id": row["feature_id"], **st})
    if not len(tris):
        return None
    world = tris.reshape(-1, 3) + np.array([origin[0], origin[1], 0.0])
    p = nztm_to_enu(world, anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    rgba = np.asarray(hex_rgba(str(spec["colour"])), dtype=np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.tile(rgba, (3 * len(p), 1))


def _plain_qa(
    tx: Texturing, feature_id: str, tri: FloatArray, src: npt.NDArray[np.int64],
    why: npt.NDArray[np.int8],
) -> None:  # fmt: skip
    """The QA entries of a building's plain walls (:func:`walls.split_walls`): the area
    and triangles by reason, and the triangles its cuts added."""
    if not why.any():
        return
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    added = len(tri) - len(np.unique(src))

    def entry(*reasons: int) -> dict[str, Any]:
        on = np.isin(why, reasons)
        return {"plain_triangles": int(on.sum()), "plain_m2": round(float(area[on].sum()), 2)}

    if tx.gables is not None and (why == walls_mod.PLAIN_GABLE).any():
        tx.gables.append(
            {"feature_id": feature_id, **entry(walls_mod.PLAIN_GABLE), "triangles_added": added}
        )
    if tx.shared is not None and (why > walls_mod.PLAIN_GABLE).any():
        tx.shared.append(
            {
                "feature_id": feature_id,
                "party": entry(walls_mod.PLAIN_PARTY),
                "tops": entry(walls_mod.PLAIN_TOP),
                "fitted_tops": entry(walls_mod.FITTED_TOP),
                "triangles_added": added,
            }
        )


def _eaves_parts(
    row: Mapping[str, Any],
    anchor: Anchor,
    transformer: Any,
    stats: list[dict[str, Any]] | None = None,
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions, normals and colours of the soffit and fascia under a template
    building's roof overhang (ADR 0147), or None. The overhang is rebuilt from the
    building's record (``reconstruction_params.template``: ``overhang_m`` and
    ``overhang_kinds`` per rectangle edge), as the city model rebuilds the solid.
    Drawing only, in the trim tone of the wall colour."""
    # in the stage the record is the row's ``roofer`` value (written to the companion
    # as ``reconstruction_params``); a row read back from the table has the JSON text
    raw = row.get("roofer") or row.get("reconstruction_params")
    params = json.loads(raw) if isinstance(raw, str) and raw else (raw or {})
    t = params.get("template") if isinstance(params, Mapping) else None
    amounts = [float(v) for v in (t or {}).get("overhang_m") or ()]
    if not t or len(amounts) != 4 or max(amounts) <= 0.0 or row.get("_official"):
        return None
    fit = tpl_mod.fit_rectangle(row["geometry"])
    if fit is None:
        return None
    fit = fit.scaled_to(float(row["geometry"].area))
    base, form, pitch = float(row["base_elev_m"]), str(t["form"]), float(t["pitch_deg"])
    party = [k == "party" for k in t.get("overhang_kinds") or ("none",) * 4]
    ov = tpl_mod.placed_overhang(fit, base, float(t["eaves_m"]), form, pitch, max(amounts), party)
    roof = tpl_mod.placed_solid(fit, base, float(t["eaves_m"]), form, pitch).roof
    tris, part = eaves_mod.eaves_triangles(ov.strips, roof)
    if not len(tris):
        return None
    if stats is not None:
        stats.append(
            {
                "feature_id": row["feature_id"],
                "soffit_triangles": int((part == eaves_mod.SOFFIT).sum()),
                "fascia_triangles": int((part == eaves_mod.FASCIA).sum()),
            }
        )
    p = nztm_to_enu(tris.reshape(-1, 3), anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    wall_rgba = row.get("facade_rgba") or colour.FACADE_RGBA
    trim = looks_colour.shifted([v / 255 for v in wall_rgba[:3]], looks_colour.TRIM_DEFAULT)
    rgba = np.asarray([*(round(255 * v) for v in trim), 255], dtype=np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.tile(rgba, (3 * len(p), 1))


def _balcony_parts(
    row: Mapping[str, Any],
    walls: FloatArray,
    origin: FloatArray,
    base: float,
    wall: WallTexture,
    cfg: Mapping[str, Any] | None,
    anchor: Anchor,
    transformer: Any,
    stats: list[dict[str, Any]] | None,
) -> tuple[FloatArray, FloatArray, npt.NDArray[np.uint8]] | None:
    """ENU positions (3k, 3), normals (3k, 3) and colours (3k, 4) of the building's
    balconies (ADR 0139), or None. ``walls`` are its wall triangles in the building's
    local frame (region CRS less ``origin``), with the ``base`` and the ``wall``
    texture of the facade fit. Drawing only, as the parapet. ``stats`` (the stage's
    QA) gains one entry per building that asked for balconies."""
    spec = balcony_spec(row)
    if stats is None or spec is None or row.get("_official"):
        return None
    edge = row.get("door_edge")
    if edge is not None:
        edge = (edge[0] - origin[0], edge[1] - origin[1], edge[2] - origin[0], edge[3] - origin[1])
    clear = row.get("_balcony_clear")
    if clear is not None:
        clear = shapely.affinity.translate(clear, -origin[0], -origin[1])
    tris, st = balcony_mod.balcony_triangles(
        walls, base, wall.bay_m, wall.storey_m, edge, spec,
        keep_clear=clear, cfg=cfg or walls_mod.DEFAULTS,
    )  # fmt: skip
    stats.append({"feature_id": row["feature_id"], **st})
    if not len(tris):
        return None
    world = tris.reshape(-1, 3) + np.array([origin[0], origin[1], 0.0])
    p = nztm_to_enu(world, anchor, transformer).reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    rgba = np.asarray(hex_rgba(str(spec["colour"])), dtype=np.uint8)
    return p.reshape(-1, 3), np.repeat(n, 3, axis=0), np.tile(rgba, (3 * len(p), 1))


def _tile_glb(
    path: Path,
    items: list[tuple[dict[str, Any], TriMesh, tuple[int, ...]]],
    anchor: Anchor,
    transformer: Any,
    material: MaterialSpec = MATERIAL,
    texturing: Texturing | None = None,
    encoding: GltfEncoding | None = None,
    door: Mapping[str, Any] | None = None,
    parapets: list[dict[str, Any]] | None = None,
    balconies: list[dict[str, Any]] | None = None,
    porches: list[dict[str, Any]] | None = None,
) -> tuple[Box, int]:
    """Flat-shaded GLB of ``items`` (record, mesh, roof RGBA), sorted by feature_id.

    With ``parapets`` (a list that gains one QA entry per building), buildings whose
    look has a parapet get it drawn in the wall colour (ADR 0137). With ``balconies``
    (likewise) and ``texturing``, buildings that drew balconies get them on the street
    front (ADR 0139); they need the facade fit, so an untextured tile has none. ``porches``
    likewise, for the porch at the door (ADR 0143).

    With ``texturing``, walls carry the facade texture of their group over the facade
    colour, and roofs the procedural texture of their pattern over the roof colour
    divided by the texture's mean brightness, so the average stays the roof colour
    (ADR 0031). One primitive per material.
    """
    items = sorted(items, key=lambda t: t[0]["feature_id"])
    if texturing is not None:
        return _textured_tile_glb(
            path,
            items,
            anchor,
            transformer,
            texturing,
            encoding,
            door,
            parapets,
            balconies,
            porches,
        )
    pos, nrm, col, fids = [], [], [], []
    for i, (row, mesh, roof) in enumerate(items):
        if row.get("_official"):
            continue
        enu = nztm_to_enu(mesh.xyz, anchor, transformer)
        p = enu[mesh.tris]  # (k, 3, 3)
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        length = np.linalg.norm(n, axis=1, keepdims=True)
        n = np.where(length > 0, n / np.where(length > 0, length, 1), [0.0, 0.0, 1.0])
        rgba = np.where(
            (mesh.kind == ROOF)[:, None],
            np.asarray(roof),
            np.asarray(row.get("facade_rgba") or colour.FACADE_RGBA),
        )
        pos.append(p.reshape(-1, 3))
        nrm.append(np.repeat(n, 3, axis=0))
        col.append(np.repeat(rgba, 3, axis=0).astype(np.uint8))
        fids.append(np.full(3 * len(mesh.tris), i, dtype=np.int64))
        dp = _door_parts(row, door, anchor, transformer)
        if dp is not None:
            pos.append(dp[0])
            nrm.append(dp[1])
            col.append(dp[2])
            fids.append(np.full(6, i, dtype=np.int64))
        pa = _parapet_parts(row, mesh, anchor, transformer, parapets)
        if pa is not None:
            pos.append(pa[0])
            nrm.append(pa[1])
            col.append(pa[2])
            fids.append(np.full(len(pa[0]), i, dtype=np.int64))
    specs, boxes = _official_specs(items, anchor, transformer, material.roughness)
    if pos:
        enu_all = np.concatenate(pos)
        boxes.append(Box.from_points(enu_all))
        specs.insert(
            0,
            PrimitiveSpec(
                positions=enu_to_gltf(enu_all),
                normals=enu_to_gltf(np.concatenate(nrm)),
                indices=np.arange(len(enu_all), dtype=np.int64).reshape(-1, 3),
                feature_ids=np.concatenate(fids),
                colors=np.concatenate(col),
                material=material,
                label="buildings",
            ),
        )
    rows = [_property_row(r) for r, _, _ in items]
    size = write_glb(path, specs, build_property_table(rows), encoding=encoding)
    return Box.union(boxes), size


def _textured_tile_glb(
    path: Path,
    items: list[tuple[dict[str, Any], TriMesh, tuple[int, ...]]],
    anchor: Anchor,
    transformer: Any,
    tx: Texturing,
    encoding: GltfEncoding | None = None,
    door: Mapping[str, Any] | None = None,
    parapets: list[dict[str, Any]] | None = None,
    balconies: list[dict[str, Any]] | None = None,
    porches: list[dict[str, Any]] | None = None,
) -> tuple[Box, int]:
    keys = [
        "walls", *(f"walls-{g}" for g in sorted(tx.groups)),
        "roofs", *(f"roofs-{p}" for p in sorted(tx.roofs)),
        "doors",
    ]  # fmt: skip
    parts: dict[str, dict[str, list[Any]]] = {
        k: {"pos": [], "nrm": [], "col": [], "fid": [], "uv": []} for k in keys
    }
    for i, (row, mesh, roof) in enumerate(items):
        if row.get("_official"):
            continue
        enu = nztm_to_enu(mesh.xyz, anchor, transformer)
        p = enu[mesh.tris]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        length = np.linalg.norm(n, axis=1, keepdims=True)
        n = np.where(length > 0, n / np.where(length > 0, length, 1), [0.0, 0.0, 1.0])
        # Region CRS relative to the building (float32 UVs lose precision at projected magnitudes).
        origin = mesh.xyz[:, :2].min(axis=0)
        local = mesh.xyz - np.array([*origin, 0.0])
        q = local[mesh.tris]
        is_roof = mesh.kind == ROOF
        variant = _style_choice(row, "facade_variant")
        wall_key, wall = tx.wall_for(
            facade_group_of(row), None if variant is None else int(variant), row.get(LOOK_WALL)
        )
        pattern = _style_choice(row, "roof_pattern")
        roof_tex = tx.roofs.get(pattern) if pattern else None
        roof_key = f"roofs-{pattern}" if roof_tex else "roofs"
        for name, sel in ((wall_key, ~is_roof), (roof_key, is_roof)):
            if not sel.any():
                continue
            k = int(sel.sum())
            d = parts[name]
            pos, nrm, wq, plain, fitted = p[sel], n[sel], q[sel], None, None
            base = float(mesh.xyz[:, 2].min())
            if name == wall_key and tx.walls_cfg is not None:
                # ADR 0078: shared walls plain in whole bays. ADR 0146, with a style pack:
                # walls cut at the eaves of a gable end. Drawing only.
                party = row.get("_party")
                if party is not None:
                    party = shapely.affinity.translate(party, -origin[0], -origin[1])
                wq, src, why, fitted = walls_mod.split_walls(
                    wq, base, wall.bay_m, wall.storey_m, party=party,
                    window_head=wall.window_head, window_span=wall.window_span,
                    window_sill=wall.window_sill,
                    cfg=tx.walls_cfg,
                )  # fmt: skip
                if len(wq) != k:
                    world = wq.reshape(-1, 3) + np.array([*origin, 0.0])
                    pos = nztm_to_enu(world, anchor, transformer).reshape(-1, 3, 3)
                    nrm, k = nrm[src], len(wq)
                plain = (why > 0) & (why != walls_mod.FITTED_TOP)
                _plain_qa(tx, str(row["feature_id"]), wq, src, why)
            d["pos"].append(pos.reshape(-1, 3))
            d["nrm"].append(np.repeat(nrm, 3, axis=0))
            d["fid"].append(np.full(3 * k, i, dtype=np.int64))
            if name == wall_key:
                rgba = np.asarray(row.get("facade_rgba") or colour.FACADE_RGBA)
                if tx.walls_cfg is not None:  # ADR 0078: whole bays and storeys, plain party walls
                    uv, _ = walls_mod.fitted_wall_uv(
                        wq, base, wall.bay_m, wall.storey_m,
                        blank=wall.blank, plain=plain, fitted=fitted, cfg=tx.walls_cfg,
                    )  # fmt: skip
                else:
                    uv = _wall_uv(wq, base, wall.bay_m, wall.storey_m)
                d["uv"].append(uv.reshape(-1, 2))
            elif roof_tex is not None:
                rgb = np.minimum(np.rint(np.asarray(roof[:3]) / roof_tex.mean), 255)
                rgba = np.asarray([*rgb, 255])
                axis = roofs_mod.main_axis(row["geometry"])
                d["uv"].append(roofs_mod.roof_uv(q[sel], axis, roof_tex.tile_m).reshape(-1, 2))
            else:
                rgba = np.asarray(roof)
            d["col"].append(np.tile(rgba.astype(np.uint8), (3 * k, 1)))
        pa = _parapet_parts(row, mesh, anchor, transformer, parapets)
        if pa is not None:  # plain wall: the facade colour at the texture's blank spot
            d = parts[wall_key]
            d["pos"].append(pa[0])
            d["nrm"].append(pa[1])
            d["fid"].append(np.full(len(pa[0]), i, dtype=np.int64))
            d["uv"].append(np.tile(np.asarray(wall.blank or (0.0, 0.0)), (len(pa[0]), 1)))
            d["col"].append(pa[2])
        ba = _balcony_parts(
            row, q[~is_roof], origin, float(mesh.xyz[:, 2].min()), wall, tx.walls_cfg,
            anchor, transformer, balconies,
        )  # fmt: skip
        if ba is not None:  # plain: its own colour at the wall texture's blank spot
            d = parts[wall_key]
            d["pos"].append(ba[0])
            d["nrm"].append(ba[1])
            d["fid"].append(np.full(len(ba[0]), i, dtype=np.int64))
            d["uv"].append(np.tile(np.asarray(wall.blank or (0.0, 0.0)), (len(ba[0]), 1)))
            d["col"].append(ba[2])
        wbase = float(mesh.xyz[:, 2].min())
        placed = _door_place(row, door, q[~is_roof], origin, wbase, wall, tx.walls_cfg, tx.doors)
        po = _porch_parts(
            row, q[~is_roof], origin, wbase, wall, tx.walls_cfg,
            anchor, transformer, porches, door, placed,
        )  # fmt: skip
        if po is not None:
            d = parts[wall_key]
            d["pos"].append(po[0])
            d["nrm"].append(po[1])
            d["fid"].append(np.full(len(po[0]), i, dtype=np.int64))
            d["uv"].append(np.tile(np.asarray(wall.blank or (0.0, 0.0)), (len(po[0]), 1)))
            d["col"].append(po[2])
        pl = _plinth_parts(
            row, q[~is_roof], origin, float(mesh.xyz[:, 2].min()), wall, tx.walls_cfg, door,
            anchor, transformer, tx.plinths, placed,
        )  # fmt: skip
        if pl is not None:  # ADR 0148: plain, its own colour at the blank spot
            d = parts[wall_key]
            d["pos"].append(pl[0])
            d["nrm"].append(pl[1])
            d["fid"].append(np.full(len(pl[0]), i, dtype=np.int64))
            d["uv"].append(np.tile(np.asarray(wall.blank or (0.0, 0.0)), (len(pl[0]), 1)))
            d["col"].append(pl[2])
        ea = _eaves_parts(row, anchor, transformer, tx.eaves)
        if ea is not None:  # ADR 0147: soffit and fascia, plain, in the trim tone
            d = parts[wall_key]
            d["pos"].append(ea[0])
            d["nrm"].append(ea[1])
            d["fid"].append(np.full(len(ea[0]), i, dtype=np.int64))
            d["uv"].append(np.tile(np.asarray(wall.blank or (0.0, 0.0)), (len(ea[0]), 1)))
            d["col"].append(ea[2])
        if placed is None or door is None:
            dp = _door_parts(row, door, anchor, transformer)
        else:
            dp, panel = _door_on_wall_parts(
                row, door, placed, q[~is_roof], origin, wbase, wall, anchor, transformer
            )
            if panel is not None:  # the door's bay as plain wall, in the wall's texture
                d = parts[wall_key]
                d["pos"].append(panel[0])
                d["nrm"].append(panel[1])
                d["fid"].append(np.full(len(panel[0]), i, dtype=np.int64))
                d["uv"].append(panel[2])
                wall_rgba = np.asarray(row.get("facade_rgba") or colour.FACADE_RGBA, dtype=np.uint8)
                d["col"].append(np.tile(wall_rgba, (len(panel[0]), 1)))
        if dp is not None:
            d = parts["doors"]
            d["pos"].append(dp[0])
            d["nrm"].append(dp[1])
            d["col"].append(dp[2])
            d["fid"].append(np.full(len(dp[0]), i, dtype=np.int64))
    specs = []
    boxes = []
    mats = {"walls": tx.walls, "roofs": tx.roof_material, "doors": DOOR_MATERIAL}
    mats.update({f"walls-{g}": w.material for g, w in tx.groups.items()})
    mats.update({f"roofs-{p}": r.material for p, r in tx.roofs.items()})
    for name in keys:
        mat = mats[name]
        d = parts[name]
        if not d["pos"]:
            continue
        enu_all = np.concatenate(d["pos"])
        boxes.append(Box.from_points(enu_all))
        nrm_all = np.concatenate(d["nrm"])
        uv_all = np.concatenate(d["uv"]) if d["uv"] else None
        tangents = None
        if mat.normal_texture is not None and uv_all is not None:  # ADR 0118
            tangents = detail.uv_tangents(enu_all, uv_all, nrm_all)
            tangents[:, :3] = enu_to_gltf(tangents[:, :3])
        specs.append(
            PrimitiveSpec(
                positions=enu_to_gltf(enu_all),
                normals=enu_to_gltf(nrm_all),
                indices=np.arange(len(enu_all), dtype=np.int64).reshape(-1, 3),
                feature_ids=np.concatenate(d["fid"]),
                colors=np.concatenate(d["col"]),
                texcoords=uv_all,
                tangents=tangents,
                material=mat,
                label="buildings",
                name=f"buildings-{name}",
            )
        )
    off_specs, off_boxes = _official_specs(items, anchor, transformer, tx.walls.roughness)
    specs += off_specs
    boxes += off_boxes
    rows = [_property_row(r) for r, _, _ in items]
    size = write_glb(path, specs, build_property_table(rows), encoding=encoding)
    return Box.union(boxes), size


# ------------------------------------------------------- official 3D buildings (ADR 0042)


def official_in_aoi(
    ctx: BuildContext, aoi: BaseGeometry, transformer: Any
) -> tuple[dict[str, tuple[bytes, str]], list[tuple[Any, OfficialBuilding, BaseGeometry]]]:
    """Buildings of every ``buildings_3d`` source near the AOI, by priority.

    A building of a later source mostly under an earlier source's buildings is left
    out (the human on #48: several building sources, the first given wins).
    """
    entries = sorted(
        (e for e in ctx.lock.entries if e.role == "buildings_3d"),
        key=lambda e: (int(e.query.get("priority", 1)), e.source_id),
    )
    near = aoi.buffer(float(ctx.lock.halo_m))
    images: dict[str, tuple[bytes, str]] = {}
    out: list[tuple[Any, OfficialBuilding, BaseGeometry]] = []
    for entry in entries:
        files = [
            (a.id, ctx.asset_file(entry, i)) for i, a in enumerate(entry.assets) if a.role == "data"
        ]
        imgs, found = load_entry(entry, files, transformer)
        earlier = [fp for _, _, fp in out]
        mine = []
        for bid in sorted(found):
            fp = found[bid].footprint()
            if fp.is_empty or not fp.intersects(near):
                continue
            mine.append((entry, found[bid], fp))
        if earlier:
            share = covered_share([fp for _, _, fp in mine], earlier)
            mine = [m for m, v in zip(mine, share, strict=True) if v < 0.5]
        out.extend(mine)
        images.update(imgs)
    return images, out


def _licence_refs(r: Mapping[str, Any], lock: Any) -> str:
    """Sources of a building (``provenance``): its footprint or 3D source and the DEM
    (ground and base); for a reconstructed building also the LiDAR (roofer, class 6,
    observation) and the DSM (LoD1 heights, conflict checks); and the imagery when the
    roof colour was observed; and the OpenStreetMap tags when they chose its landmark
    look (ADR 0133)."""
    ids = [*provenance.parse(r["licence_refs"]), *provenance.role_ids(lock, "dem")]
    if r.get("height_source") != "official":
        ids += provenance.role_ids(lock, "lidar", "dsm")
    if r.get("roof_colour_observed"):
        ids += provenance.role_ids(lock, "imagery")
    sc = r.get("style_choices")
    if sc and json.loads(sc).get("look_by") == "landmark":  # its look came from OSM tags
        ids += provenance.role_ids(lock, "osm_tags")
    return provenance.refs(ids)


def register_choices(reg: Mapping[str, Any] | None) -> dict[str, Any]:
    """The building-register fields a building records in ``style_choices`` (ADR 0076)."""
    if not reg:
        return {}
    keys = {"egid": "register_egid", "gklas": "register_class", "storeys": "register_storeys",
            "period": "built_period", "year": "built_year"}  # fmt: skip
    return {out: reg[k] for k, out in keys.items() if reg.get(k) is not None}


def _register_table(ctx: BuildContext) -> Any:
    """The locked building register's points (``x``, ``y`` in the processing CRS, and
    its attribute columns), or None without one (ADR 0076)."""
    import zipfile

    entry = ctx.entry_by_role("building_register", required=False)
    if entry is None:
        return None
    pts = dict(entry.query.get("points") or {})
    if not pts:
        raise StageError(f"{entry.source_id}: building_register needs query.points")
    path = ctx.asset_file(entry, 0)
    cols = ["EGID", "GSTAT", "GKLAS", "GKAT", "GASTW", "GBAUP", "GBAUJ", "GAREA"]
    with zipfile.ZipFile(path) as z, z.open(str(pts["member"])) as f:
        head = pd.read_csv(f, sep=str(pts.get("sep", "\t")), nrows=0).columns
    with zipfile.ZipFile(path) as z, z.open(str(pts["member"])) as f:
        df = pd.read_csv(
            f, sep=str(pts.get("sep", "\t")), low_memory=False,
            usecols=[c for c in [*cols, str(pts["x"]), str(pts["y"])] if c in head],
        )  # fmt: skip
    df = df.rename(columns={str(pts["x"]): "x", str(pts["y"]): "y"}).dropna(subset=["x", "y"])
    if entry.crs and entry.crs != crs.horizontal_crs():
        t = crs.to_projected(entry.crs)
        df["x"], df["y"] = t.transform(df["x"].to_numpy(float), df["y"].to_numpy(float))
    x0, y0, x1, y1 = ctx.aoi.halo(ctx.halo_m).bounds
    return df[df["x"].between(x0, x1) & df["y"].between(y0, y1)].reset_index(drop=True)


def official_record(
    entry: Any,
    b: OfficialBuilding,
    fp: BaseGeometry,
    images: Mapping[str, tuple[bytes, str]],
    cell: Cell,
    terrain: TerrainAt,
    style: Any,
    dsm: Any = None,
    ortho: Any = None,
    context: str | None = None,
    arch_in: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], TriMesh, TriMesh, tuple[int, ...]]:
    """Companion row, L3 mesh, LoD1.2 block and roof colour of an official building.

    An untextured building (swissBUILDINGS3D) takes its roof colour from ``ortho`` and
    its facade colour from the style, as a roofer building does (ADR 0044).

    With ``dsm``, the row's ``_dsm_d`` holds |roof − DSM| for the DSM cells inside the
    footprint shrunk by 0.5 m, as for the roofer buildings (§6.6)."""
    mesh = to_trimesh(b)
    z = mesh.xyz[:, 2]
    base, top = float(z.min()), float(z.max())
    terr = terrain(outline_samples(fp))
    gap = base - terr
    gap_max = float(np.nanmax(gap)) if np.isfinite(gap).any() else None
    ground = float(np.nanmin(terr)) if np.isfinite(terr).any() else base
    roof = texture_colour(b, images, ROOF) or tuple(colour.FACADE_RGBA)
    wall = texture_colour(b, images, WALL) or tuple(colour.FACADE_RGBA)
    med = b.properties.get("ZMed")
    block_top = float(med) if med not in (None, "") else top
    provider = entry.source_id.split(".", 1)[0]
    fid = f"bldg:{provider}:{b.building_id}"
    textured = [p for p in b.parts if p.image is not None]
    choices: dict[str, Any] = {}
    observed = bool(textured)
    if not textured:
        rgba, n_px, _ = (
            colour.roof_evidence(ortho, fp) if ortho else (colour.ROOF_FALLBACK_RGBA, 0, 0.0)
        )
        observed = n_px >= colour.MIN_PIXELS
        arch = None
        if arch_in is not None:  # ADR 0075
            form = arch_mod.Form(arch_in["area_m2"], top - base, arch_in["adjacency"], None)
            arch = arch_mod.classify(
                [form], [tuple(arch_in["classes"])], [arch_in["land"]], [context], arch_in["cfg"],
                [arch_in.get("register")],
            )[0]  # fmt: skip
        wall, roof, choices = appearance(
            style, fid, facade_group(None, None), rgba, observed, context, arch
        )
        if arch_in is not None:
            choices.update(register_choices(arch_in.get("register")))
    dsm_d = None
    inner = fp.buffer(-0.5)
    if dsm is not None and not inner.is_empty:
        cells = raster_cells(dsm, inner)
        if len(cells):
            rz = roof_top_at(mesh.xyz, mesh.tris, cells[:, 0], cells[:, 1])
            ok = np.isfinite(rz)
            dsm_d = np.abs(rz[ok] - cells[ok, 2]) if ok.any() else None
    row: dict[str, Any] = {
        "feature_id": fid,
        "feature_type": "building",
        "name": None,
        "class": None,
        "source_provider": provider,
        "source_record_id": b.building_id,
        "source_release": str(entry.version.get("tileset_version")),
        "source_properties": json.dumps(b.properties, sort_keys=True, default=str),
        "licence_refs": provenance.refs(entry.source_id),
        "synthetic_appearance": 0 if textured else 1,
        "area_m2": float(fp.area),
        "geometry": fp,
        "l3": cell,
        "lod": "LoD2.2",
        "reconstruction_method": f"official 3D buildings ({entry.source_id})",
        "height_source": "official",
        "height_confidence": 1.0,
        "fallback_reason": None,
        "ground_elev_m": round(ground, 3),
        "base_elev_m": round(base, 3),
        "roof_elev_max_m": round(top, 3),
        "roof_elev_at_point_m": None,
        "height_m": round(top - base, 3),
        "roof_rgba": list(roof),
        "facade_rgba": list(wall),
        "roof_colour_observed": observed,
        "style_profile": style.ref,
        "style_seed": str(style.seed(fid)),
        "style_choices": json.dumps(choices, sort_keys=True),
        "roof_dsm_median_abs_m": None if dsm_d is None else round(float(np.median(dsm_d)), 4),
        "base_gap_max_m": None if gap_max is None else round(gap_max, 4),
        "_dsm_d": dsm_d,
        "roofer": {},
        "_official": [(p, images.get(p.image) if p.image else None) for p in b.parts],
    }
    block = extrude(fp, base, max(block_top, base + 1.0))
    return row, mesh, block, tuple(roof)


def _official_specs(
    items: list[tuple[dict[str, Any], TriMesh, tuple[int, ...]]],
    anchor: Anchor,
    transformer: Any,
    roughness: float,
) -> tuple[list[PrimitiveSpec], list[Box]]:
    """Official buildings' triangles: one primitive per source image, one untextured."""
    groups: dict[str, dict[str, Any]] = {}
    for i, (row, _mesh, _roof) in enumerate(items):
        for part, image in row.get("_official") or []:
            key = part.image if image is not None and part.uv is not None else ""
            g = groups.setdefault(
                key, {"pos": [], "nrm": [], "uv": [], "fid": [], "col": [], "img": image}
            )
            enu = nztm_to_enu(part.xyz, anchor, transformer)
            p = enu[part.tris]
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            length = np.linalg.norm(n, axis=1, keepdims=True)
            n = np.where(length > 0, n / np.where(length > 0, length, 1), [0.0, 0.0, 1.0])
            k = 3 * len(part.tris)
            g["pos"].append(p.reshape(-1, 3))
            g["nrm"].append(np.repeat(n, 3, axis=0))
            g["fid"].append(np.full(k, i, dtype=np.int64))
            if key:
                g["uv"].append(part.uv[part.tris].reshape(-1, 2))
                g["col"].append(np.full((k, 4), 255, dtype=np.uint8))
            else:
                wall = np.asarray(row.get("facade_rgba") or colour.FACADE_RGBA, dtype=np.uint8)
                roof_c = np.asarray(row.get("roof_rgba") or wall, dtype=np.uint8)
                is_roof = triangle_kinds(part.xyz, part.tris) == ROOF
                g["col"].append(np.repeat(np.where(is_roof[:, None], roof_c, wall), 3, axis=0))
    # All textured parts share one atlas per tile (the used windows of the source
    # atlases), so a tile carries one image and one textured primitive (ADR 0042).
    textured = sorted(k for k in groups if k)
    if textured:
        atlas, mapped, _ = pack_atlas([(groups[k]["img"][0], groups[k]["uv"]) for k in textured])
        merged: dict[str, Any] = {"pos": [], "nrm": [], "uv": [], "fid": [], "col": []}
        for src_key, uvs in zip(textured, mapped, strict=True):
            g = groups.pop(src_key)
            for f in ("pos", "nrm", "fid", "col"):
                merged[f] += g[f]
            merged["uv"] += uvs
        groups["atlas"] = {**merged, "img": (atlas, "image/jpeg")}
    specs, boxes = [], []
    for key in sorted(groups):
        g = groups[key]
        if key:
            data, mime = g["img"]
            mat = MaterialSpec(
                "buildings-official-atlas",
                roughness=roughness,
                texture=TextureSpec(data, mime, repeat=False),
            )
        else:
            mat = MaterialSpec("buildings-official", roughness=roughness)
        enu_all = np.concatenate(g["pos"])
        boxes.append(Box.from_points(enu_all))
        specs.append(
            PrimitiveSpec(
                positions=enu_to_gltf(enu_all),
                normals=enu_to_gltf(np.concatenate(g["nrm"])),
                indices=np.arange(len(enu_all), dtype=np.int64).reshape(-1, 3),
                feature_ids=np.concatenate(g["fid"]),
                colors=np.concatenate(g["col"]),
                texcoords=np.concatenate(g["uv"]) if key else None,
                material=mat,
                label="buildings",
                name="buildings-official-atlas" if key else "buildings-official",
            )
        )
    return specs, boxes


PROPERTY_KEYS = (
    "feature_id",
    "feature_type",
    "name",
    "class",
    "source_provider",
    "source_record_id",
    "height_m",
    "height_confidence",
    "height_source",
    "lod",
    "reconstruction_method",
    "synthetic_appearance",
    "style_profile",
)


def _property_row(r: Mapping[str, Any]) -> dict[str, Any]:
    from three_dgeo_tiles.evidence import evidence_of

    # the evidence is derived from the whole record, which also knows whether the roof
    # colour was observed (ADR 0150 §3); the table itself carries only PROPERTY_KEYS
    return {**evidence_of(r), **{k: r[k] for k in PROPERTY_KEYS if r.get(k) is not None}}


# ---------------------------------------------------------------- stage


def _str_or_none(v: Any) -> str | None:
    """Parquet nulls arrive from pandas as NaN/None; never write them as "nan"."""
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else str(v)


class BuildingsStage:
    name = "buildings"
    writes_glb = True  # ADR 0026: the gltf encoding is part of the fingerprint
    # 2: style profile (§5.10); 3: procedural roofs (ADR 0031); 4: LOD1 drops LiDAR noise
    # above the DSM (#38); 5: facade colour jitter and window variants (issue #31);
    # 6: public streets win over footprints mostly on them (ADR 0035); 7: roof tone
    # (issue #31); 8: doors (issue #31); 9: doors on the mesh outline, not the
    # footprint; 10: door base at the terrain in front of it (review on #31); 11: official
    # 3D buildings first, Overture footprints under them dropped (ADR 0042)
    # 19: merge of swissBUILDINGS3D (16, ADR 0044) with the #50 fixes (18, ADR 0045)
    # 20: stadium facade without windows (#28)
    # 21: licence_refs list every source (provenance, #62); 22: context rules (ADR 0072)
    # 23: archetypes (ADR 0075)
    # 24: the building register (ADR 0076)
    # 25: roof texture rule matched with the archetype (ADR 0077)
    # 26: facades fitted to the walls (ADR 0078); 27: modelled heights not observed
    # under mode procedural, nor neighbours; 28: style_choices.pack_version (ADR 0149)
    # 29: a block's height must be reached by enough of the footprint (issue #335)
    # 30: 29 with a 2 m floor, so that a cache from that version is not used
    # 31: the area check no longer rejects a model for rounding (ADR 0016)
    # 32: roofer 1.1.0-beta.2, and the surface check against cranes (ADR 0016)
    # 33: a bridge deck's points are left out of the buildings below it (ADR 0016, #381)
    # 34: open roofs that stand on a bridge are left out (ADR 0016)
    # 35: estimated record heights say "model"
    # 36: stairs on a bridge keep their slope, and the deck height with it (ADR 0020)
    # 37: decks that the survey marks are measured on their own points (ADR 0020)
    # 38: a short bridge from ground to ground stays out of the trees (ADR 0020)
    # 39: stairs that the survey marks climb all the way (ADR 0020)
    # 40: trees over a roof are left out where the survey has no tree classes (ADR 0016)
    # 41: and the ground under them, so that roofer doesn't cut the building there
    # 42: also over single roofs where it has them (ADR 0016)
    # 43: a small building under trees is not as tall as the trees (ADR 0016)
    # 44: a glass roof for glasshouses, in styled builds (ADR 0161)
    algorithm_version = "44"
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    # context (ADR 0072): each building's context label selects its style rule
    upstream: tuple[str, ...] = ("prepare", "features", "terrain", "context")
    # ``admin_boundaries`` (ADR 0144) is optional: a lock without it keeps the fingerprint
    lock_roles: tuple[str, ...] = ("buildings_3d", "building_register", "admin_boundaries")
    config_key = "buildings"
    consumes_style = True

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The roof normal maps' version and size, only when the style sets roof
        relief (ADR 0118); the relief values are in the style section itself. The
        building style pack's id and content hash, only when the style names one (ADR
        0115 section 6): the pack is library data, not style, so without this a pack
        edit would not rebuild. Without either, None: the fingerprint is unchanged."""
        style = style_of(ctx)
        extra: dict[str, Any] = {}
        bcfg = ctx.config["buildings"]
        if bcfg.get("deck_check") or bcfg.get("bridge_roof"):
            # the deck heights are measured with the transport stage's own settings
            extra["deck_profile"] = dict(ctx.config["transport"]["bridges"])
        rt = style.section("building").get("roof_texture") or {}
        if rt.get("relief"):
            # the default sizes are code, not style: a change to them must change the fingerprint
            extra["roof_normal"] = detail.ROOF_NORMAL_VERSION
            extra["roof_normal_px"] = dict(ROOF_NORMAL_PX)
        bstyle = style.section("building")
        if bstyle.get("facade_texture"):
            extra["walls"] = walls_mod.WALLS_VERSION  # ADR 0078: the fit and shared walls
        if bstyle.get("door") and bstyle.get("facade_texture"):
            # the door on its wall face with a plain surround (ADR 0143 amendment)
            extra["door"] = door_mod.DOOR_VERSION
        elif bstyle.get("door"):
            # Without a facade texture only the door's colour depends on the door code
            # (held clear of the wall's, review on #327), so only that version counts.
            extra["door_colour"] = door_mod.DOOR_COLOUR_VERSION
        if style.pack_auto:  # P2-57, ADR 0144: any pack may be chosen, so the whole library
            from three_dgeo_tiles.buildings import packs

            extra["building_pack"] = {
                "id": "auto",
                "boundaries": style.pack_boundaries,
                "library": hashlib.sha256(packs.lock_text().encode()).hexdigest(),
            }
        if style.pack_id is not None or style.pack_auto:
            if style.pack_id is not None:
                extra["building_pack"] = {"id": style.pack_id, "sha256": style.pack_sha256}
            extra["building_templates"] = {  # ADR 0115 step 3
                "version": TEMPLATE_VERSION,
                "max_overhang": TEMPLATE_MAX_OVERHANG,
                "min_rectangularity": tpl_mod.MIN_RECTANGULARITY,
            }
            extra["plinth"] = {  # ADR 0148: a look's base band
                "version": plinth_mod.PLINTH_VERSION,
                "max_triangles": plinth_mod.MAX_TRIANGLES,
                "default_lightness": plinth_mod.DEFAULT_LIGHTNESS,
            }
            extra["eaves"] = {  # ADR 0147: soffit and fascia under a template's overhang
                "version": eaves_mod.EAVES_VERSION,
                "fascia_m": eaves_mod.FASCIA_M,
                "trim_default": looks_colour.TRIM_DEFAULT,
            }
            extra["gable"] = walls_mod.GABLE_VERSION  # ADR 0146: gable ends, with a pack
            extra["look_of"] = LOOK_OF_VERSION  # landmark looks found for drawing too
            if bstyle.get("facade_texture"):  # ADR 0157: a landmark look's own windows
                extra["look_windows"] = lookwin_mod.LOOKWIN_VERSION
            if style.pack_has_porch:  # ADR 0143: only where a look of the pack has one
                extra["porch"] = {
                    "version": porch_mod.PORCH_VERSION,
                    "reach_m": PORCH_REACH_M,
                    "overlap_m": BALCONY_OVERLAP_M,
                    "trim_default": looks_colour.TRIM_DEFAULT,
                }
            if style.pack_has_balcony:  # ADR 0139: only where a look of the pack has them
                extra["balcony"] = {
                    "version": balcony_mod.BALCONY_VERSION,
                    "max_triangles": balcony_mod.MAX_TRIANGLES,
                    "fallback_shade": BALCONY_FALLBACK_SHADE,
                    "reach_m": BALCONY_REACH_M,
                    "overlap_m": BALCONY_OVERLAP_M,
                }
            if style.pack_has_parapet:  # ADR 0137: only where a look of the pack has one
                extra["parapet"] = {
                    "version": parapet_mod.PARAPET_VERSION,
                    "max_triangles": parapet_mod.MAX_TRIANGLES,
                }
        return extra or None

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = ctx.config["buildings"]
        style = style_of(ctx)
        if cfg.get("roofer_version") != ROOFER_VERSION:
            raise StageError(f"config buildings.roofer_version must be {ROOFER_VERSION}")
        unobs = {"conflict_mode": "flag", **cfg["unobserved"]}
        newer_cfg = {"mode": "off", "min_ratio": 2.0, **(cfg.get("newer_footprint") or {})}
        capture_end = lidar_capture_end(ctx.lock.entries) if newer_cfg["mode"] == "use" else None
        newer: dict[str, dict[str, Any]] = {}
        for key in ("mode", "conflict_mode"):
            if unobs[key] not in UNOBSERVED_MODES:
                raise StageError(f"buildings.unobserved.{key} must be one of {UNOBSERVED_MODES}")
        conflict = dict(cfg.get("street_conflict") or {"mode": "keep", "min_share": 1.0})
        if conflict["mode"] not in STREET_CONFLICT_MODES:
            raise StageError(
                f"buildings.street_conflict.mode must be one of {STREET_CONFLICT_MODES}"
            )
        bridge_roof = dict(cfg.get("bridge_roof") or {"mode": "keep"})
        if bridge_roof["mode"] not in decks.BRIDGE_ROOF_MODES:
            raise StageError(f"buildings.bridge_roof.mode must be one of {decks.BRIDGE_ROOF_MODES}")
        roofer = roofer_path()
        found = roofer_version(roofer)
        if found != ROOFER_VERSION:
            raise StageError(f"roofer {found} installed; {ROOFER_VERSION} is pinned (ADR 0016)")
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        leaf = grid.max_level
        shapely.prepare(aoi)

        gdf = gpd.read_parquet(feats.dir / feats.outputs["buildings"]["file"])
        # Public streets win over footprints mostly on them (ADR 0035).
        road = style.section("road")
        pieces = (
            street_pieces(
                apply_street_widths(
                    gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]),
                    street_widths(upstream["terrain"]),
                ).to_dict("records"),
                road["width_by_class"],
                float(road["default_width_m"]),
                clip=aoi.buffer(100.0),
            )
            if "transport" in feats.outputs
            else []
        )
        clip = aoi.buffer(100.0)
        streets = (
            shapely.intersection(shapely.union_all([g for _, g in pieces]), clip)
            if pieces
            else shapely.Polygon()
        )
        street_tree = shapely.STRtree([g for _, g in pieces]) if pieces else None
        door_spec = style.section("building").get("door")
        gdf = gdf.sort_values("feature_id")
        shares = dict(
            zip(gdf["feature_id"], street_share(gdf.geometry.values, streets), strict=True)
        )
        # Official 3D buildings first (ADR 0042; the human on #48): written as the
        # publisher made them; Overture footprints mostly under one are dropped.
        off_cfg = dict(cfg.get("official") or {"replace_min_share": 0.5})
        transformer = vertical_transformer()
        off_images, official = official_in_aoi(ctx, aoi, transformer)
        replace_share = dict(
            zip(
                gdf["feature_id"],
                covered_share(gdf.geometry.values, [fp for _, _, fp in official]),
                strict=True,
            )
        )
        replaced = sorted(
            f for f, v in replace_share.items() if v >= float(off_cfg["replace_min_share"])
        )
        replaced_set = set(replaced)
        official = [o for o in official if aoi.contains(o[2].representative_point())]
        # ADR 0072: the context label at each footprint (block, else cell).
        context_res = upstream.get("context")
        context_of = dict(
            zip(
                gdf["feature_id"],
                labels_at(context_res, list(gdf.geometry.representative_point())),
                strict=True,
            )
        )
        official_context = labels_at(
            context_res, [fp.representative_point() for *_, fp in official]
        )
        # ADR 0075: archetype inputs known before the LiDAR heights: shared walls, the
        # land use under each footprint, and the mapped class.
        arch_cfg = cfg.get("archetypes")
        arch_of: dict[str, dict[str, Any]] = {}
        official_arch: list[dict[str, Any] | None] = [None] * len(official)
        if arch_cfg:
            all_fp = list(gdf.geometry.values) + [fp for *_, fp in official]
            adj = arch_mod.adjacency_shares(all_fp, float(arch_cfg["adjacency_tol_m"]))
            regs = arch_mod.register_records(all_fp, _register_table(ctx))  # ADR 0076
            land = (
                gpd.read_parquet(feats.dir / feats.outputs["land"]["file"])
                if "land" in feats.outputs
                else None
            )
            land_rows = (
                []
                if land is None
                else land[
                    [c for c in ("class", "subtype", "geometry") if c in land.columns]
                ].to_dict("records")
            )
            uses = arch_mod.land_use_at([g.representative_point() for g in all_fp], land_rows)
            n_g = len(gdf)
            for i, (fid, g, c, st) in enumerate(
                zip(gdf["feature_id"], gdf.geometry.values, gdf["class"],
                    gdf["subtype"] if "subtype" in gdf.columns else [None] * n_g, strict=True)
            ):  # fmt: skip
                arch_of[fid] = {
                    "area_m2": float(g.area),
                    "adjacency": adj[i],
                    "land": uses[i],
                    "classes": [_str_or_none(c), _str_or_none(st)],
                    "register": regs[i],
                }
            for k, (*_, fp) in enumerate(official):
                official_arch[k] = {
                    "area_m2": float(fp.area),
                    "adjacency": adj[n_g + k],
                    "land": uses[n_g + k],
                    "classes": [None, None],
                    "cfg": dict(arch_cfg),
                    "register": regs[n_g + k],
                }
        # ADR 0133, 0136: OSM tags for landmark looks, only when the pack or the
        # library's generic list has any and the features stage has an OSM areas table
        tags_of: dict[str, dict[str, str]] = {}
        if (style.pack_auto or style.pack_has_landmarks()) and "osm_areas" in feats.outputs:
            areas = gpd.read_parquet(feats.dir / feats.outputs["osm_areas"]["file"])
            props = (
                gdf["source_properties"]
                if "source_properties" in gdf.columns
                else [None] * len(gdf)
            )
            footprints = zip(gdf["feature_id"], gdf.geometry.values, props, strict=True)
            area_rows = list(
                zip(
                    areas["osm_type"],
                    areas["osm_id"],
                    areas["tags"],
                    areas.geometry.values,
                    strict=True,
                )
            )
            tags_of = landmarks.tags_for(footprints, area_rows)
        # P2-57, ADR 0144: under ``--style auto`` each building's pack by where it stands
        bounds = _boundary_pieces(ctx, style, feats) if style.pack_auto else []
        pidx = geo_mod.library_index() if style.pack_auto else None
        points = {
            f: g.representative_point()
            for f, g in zip(gdf["feature_id"], gdf.geometry.values, strict=True)
        }
        auto_of = geo_mod.assign(points, bounds, pidx) if pidx is not None else {}
        # ADR 0145: inside the observed footprint a building's heights are measured
        observed_fp = provenance.observed_footprint(prep)
        pack_styles: dict[str, Style] = {}

        def style_by(auto: Mapping[str, Any] | None) -> Style:
            """The style a building's own pack gives under ``--style auto`` (P2-57)."""
            pid = (auto or {}).get("pack")
            if pid is None:
                return style
            if pid not in pack_styles:
                pack_styles[pid] = style.with_pack(str(pid))
            return pack_styles[pid]

        deck_cfg = cfg.get("deck_check")
        bridge_lines = (
            decks.deck_lines(
                decks.mark_crossings(
                    gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]).to_dict(
                        "records"
                    ),
                    ctx.config["transport"],
                    list(gdf.geometry.values),
                ),
                road["width_by_class"],
                float(road["default_width_m"]),
            )
            if (deck_cfg or bridge_roof["mode"] == "drop") and "transport" in feats.outputs
            else []
        )
        on_bridge: dict[str, float] = {}
        deck_files = surface_files(prep)
        if bridge_lines and bridge_roof["mode"] == "drop" and deck_files:
            dem_file = prep.dir / prep.outputs["dem"]["file"]
            on_bridge = decks.roofs_on_bridges(
                (
                    (str(f), _str_or_none(c), decks.mapped_level(p), g)
                    for f, c, p, g in zip(
                        gdf["feature_id"],
                        gdf["class"],
                        gdf["source_properties"],
                        gdf.geometry.values,
                        strict=True,
                    )
                ),
                bridge_lines,
                lambda box: (DeckProbe(deck_files, box), RasterProbe(dem_file, box)),
                ctx.config["transport"]["bridges"],
                bridge_roof,
            )
        bridge_roofs: dict[str, float] = {}
        on_street: list[str] = []
        owned: dict[Cell, list[dict[str, Any]]] = {}
        base_rows: dict[str, dict[str, Any]] = {}
        for _, row in gdf.iterrows():
            if row.get("is_underground") is True:
                continue
            rp = row.geometry.representative_point()
            if not aoi.contains(rp):
                continue
            if row["feature_id"] in replaced_set:
                continue
            if row["feature_id"] in on_bridge:
                bridge_roofs[row["feature_id"]] = on_bridge[row["feature_id"]]
                continue
            if shares[row["feature_id"]] >= float(conflict["min_share"]):
                on_street.append(row["feature_id"])
                if conflict["mode"] == "drop":
                    continue
            cell = grid.cell_at(leaf, rp.x, rp.y)
            fid = row["feature_id"]
            hm = row["height_m"]
            nf = row["num_floors"]
            owned.setdefault(cell.ancestor(2), []).append(
                {
                    "feature_id": fid,
                    "wkb": shapely.to_wkb(row.geometry, hex=True),
                    "height_m": None if pd.isna(hm) else float(hm),
                    "num_floors": None if pd.isna(nf) else int(nf),
                    "mapped_class": _str_or_none(row["class"]),
                    # a height that Microsoft or Google estimated says "model" (row 65 review)
                    "height_modelled": record_height_modelled(
                        _str_or_none(row.get("source_properties"))
                    ),
                    "l3": [cell.ix, cell.iy],
                    "group": facade_group(
                        _str_or_none(row.get("subtype")), _str_or_none(row["class"])
                    ),
                    "context": context_of.get(fid),
                    "arch": arch_of.get(fid),
                    # only where a landmark entry could use them (ADR 0133)
                    **({"tags": tags_of[fid]} if fid in tags_of else {}),
                    **({"auto": auto_of[fid]} if fid in auto_of else {}),
                    **(
                        {
                            "modelled": observed_fp.intersection(row.geometry).area
                            < 0.5 * row.geometry.area
                        }
                        if observed_fp is not None
                        else {}
                    ),
                }
            )
            base_rows[fid] = {
                "feature_id": fid,
                "feature_type": "building",
                "name": _str_or_none(row["name"]),
                "class": _str_or_none(row["class"]),
                "source_provider": _str_or_none(row["source_provider"]),
                "source_record_id": _str_or_none(row["source_record_id"]),
                "source_release": _str_or_none(row["source_release"]),
                "source_properties": _str_or_none(row["source_properties"]),
                "licence_refs": _str_or_none(row["licence_refs"]),
                "synthetic_appearance": 1,
                "area_m2": float(row.geometry.area),
                "geometry": row.geometry,
                "l3": cell,
            }
        if not owned and not official:
            raise StageError("no buildings owned inside the AOI")

        lidar = prep.outputs["lidar"]
        laz_tiles = {
            str(prep.dir / lidar["dir"] / n): list(laz_bounds(prep.dir / lidar["dir"] / n))
            for n in lidar["tiles"]
        }
        terrain_meshes = {
            f"{c.ix}_{c.iy}": str(mesh_npz_path(terr.dir, c))
            for c in (
                Cell(leaf, *map(int, p.stem.split("_")))
                for p in (terr.dir / "_mesh" / str(leaf)).glob("*.npz")
            )
        }
        door_terrain = TerrainAt(terrain_meshes, grid.cell_size(leaf))
        # Trees over a roof, only at a survey that doesn't tell trees apart (ADR 0016).
        # A small building under trees, at a survey that does (ADR 0016).
        solid_cfg = cfg.get("solid_roofs")
        leaves_cfg = None  # at one that does: only models above their solid roof
        under_cfg = None
        if solid_cfg:
            hist = json.loads((prep.dir / lidar["histogram"]).read_text(encoding="utf-8"))
            solid_cfg = solid.for_survey(solid_cfg, hist["before_aoi"])
            if solid_cfg is None and cfg["solid_roofs"].get("over_m") is not None:
                leaves_cfg = cfg["solid_roofs"]
            if cfg.get("under_trees"):
                under_cfg = {**cfg["under_trees"], "solid": cfg["solid_roofs"]}
                if solid_cfg is not None:
                    # No tree classes: the trees are among the building points and, less
                    # than 2 m up, the unclassified ones. ``clean`` has found them there.
                    under_cfg["solid"] = {**solid_cfg, "tree_classes": [1, 6]}
                    under_cfg["min_tree_share"] = 0.0
        jobs: dict[str, dict[str, Any]] = {}
        for l2 in sorted(owned):
            bl = owned[l2]
            geoms = shapely.from_wkb([bytes.fromhex(b["wkb"]) for b in bl])
            jobs[f"batch/{l2.ix}_{l2.iy}"] = {
                "dir": str(ws.path / "_batches" / f"{l2.ix}_{l2.iy}"),
                "buildings": bl,
                "laz": laz_for(tuple(shapely.total_bounds(geoms)), laz_tiles),
                "roofer": str(roofer),
                "surface_check": cfg.get("surface_check"),
                "solid_roofs": solid_cfg,
                "leaves": leaves_cfg,
                "under_trees": under_cfg,
                "decks": [
                    (shapely.to_wkb(d.line, hex=True), d.width_m, d.level, d.stairs, d.crossing)
                    for d in decks.lines_near(
                        bridge_lines, list(geoms), float(deck_cfg["reach_m"]) if deck_cfg else 0.0
                    )
                ],
                "levels": {
                    b["feature_id"]: decks.mapped_level(
                        base_rows[b["feature_id"]]["source_properties"]
                    )
                    for b in bl
                }
                if bridge_lines
                else {},
                "deck_check": deck_cfg,
                "deck_profile": ctx.config["transport"]["bridges"],
                "style": dict(style.doc),
                "styles": {  # P2-57: the style each chosen pack gives, under auto
                    pid: dict(style.with_pack(pid).doc)
                    for pid in sorted(
                        {str(b["auto"]["pack"]) for b in bl if "pack" in b.get("auto", {})}
                    )
                },
                "dem": str(prep.dir / prep.outputs["dem"]["file"]),
                "dsm": str(prep.dir / prep.outputs["dsm"]["file"]) if "dsm" in prep.outputs else "",
                "deck_surfaces": surface_files(prep),
                "modelled_lidar": provenance.is_modelled(ctx.lock, "lidar"),
                "modelled_dsm": provenance.is_modelled(ctx.lock, "dsm"),
                "ortho": str(prep.dir / prep.outputs["ortho"]["file"])
                if "ortho" in prep.outputs
                else "",
                "terrain_meshes": terrain_meshes,
                "l3_size": grid.cell_size(leaf),
                "arch_cfg": dict(arch_cfg or {}),
            }
        # One roofer thread per batch, batches in parallel. roofer 1.1 gives the same
        # output on every run (ADR 0016, amended), so building GLBs are byte-identical.
        results = ws.parallel_steps(jobs, process_batch, ctx.workers) if jobs else {}

        # Gather records and meshes per tile.
        anchor = anchor_for(ctx)
        by_l3: dict[Cell, list[tuple[dict[str, Any], TriMesh, tuple[int, ...]]]] = {}
        by_l1: dict[Cell, list[tuple[dict[str, Any], TriMesh, tuple[int, ...]]]] = {}
        records: list[dict[str, Any]] = []
        unobserved: list[str] = []
        unobserved_why: dict[str, str] = {}
        # (row, roof colour) of unobserved footprints to rebuild from their neighbours
        pending_procedural: list[tuple[dict[str, Any], tuple[int, ...]]] = []
        roofer_seconds = 0.0
        diffs: list[FloatArray] = []
        for step in sorted(results):
            res = results[step]
            bdir = Path(jobs[step]["dir"])
            roofer_seconds += res["roofer"]["seconds"]
            l3 = dict(np.load(bdir / "l3.npz"))
            l1 = dict(np.load(bdir / "l1.npz"))
            d_all = np.frombuffer((bdir / "roof_dsm_abs.npy").read_bytes(), dtype=np.float32)
            d_idx = np.frombuffer((bdir / "roof_dsm_idx.npy").read_bytes(), dtype=np.int32)
            left_out: set[int] = set()
            only_trees = set((res["solid_roofs"] or {}).get("only_trees", ()))
            for i, rec in enumerate(res["records"]):
                row = {**base_rows[rec["feature_id"]], **rec}
                reason = unobserved_reason(row, unobs)
                if reason is None and row["feature_id"] in only_trees:
                    reason = "only_trees"
                if reason is None and modelled_unobserved(row, unobs):
                    reason = "modelled_surface"
                mode = None
                if reason is not None:
                    left_out.add(i)
                    mode = unobs["conflict_mode"] if reason == "dsm_conflict" else unobs["mode"]
                    unobserved.append(row["feature_id"])
                    unobserved_why[row["feature_id"]] = reason
                    if mode == "drop":
                        continue
                    row["height_source"] = "not_observed"
                    row["reconstruction_method"] = (
                        f"not_observed ({reason}): " + row["reconstruction_method"]
                    )
                l3cell: Cell = row["l3"]
                m3, roof = _unpack(l3, i)
                m1, _ = _unpack(l1, i)
                if mode == "procedural":
                    pending_procedural.append((row, roof))
                    continue
                won = newer_footprint_height(row, capture_end, float(newer_cfg["min_ratio"]))
                if won is not None:
                    height, edited = won
                    base = float(row["base_elev_m"])
                    m3 = m1 = extrude(row["geometry"], base, base + height)
                    left_out.add(i)  # its roofer roof is not the building now
                    newer[row["feature_id"]] = {
                        "measured_m": row["height_m"],
                        "record_m": height,
                        "edited": edited,
                    }
                    row.update(
                        {
                            "lod": "LoD1",
                            "height_source": "overture",  # the record's height (schema value)
                            "height_m": round(height, 3),
                            "roof_elev_max_m": round(base + height, 3),
                            "reconstruction_method": (
                                f"footprint record edited {edited}, after the LiDAR "
                                f"({capture_end}): its height wins (#39)"
                            ),
                        }
                    )
                if door_spec:  # on the walls drawn, not the footprint (review on #31)
                    edge = door_edge(
                        mesh_outline(m3), pieces, street_tree, float(door_spec["street_reach_m"])
                    )
                    row["door_edge"] = edge
                    # At the terrain in front of it: sloping sites (review on #31).
                    row["door_ground_m"] = door_ground(edge, door_terrain) if edge else None
                by_l3.setdefault(l3cell, []).append((row, m3, roof))
                block_row = {**row, "lod": "LoD1.2" if rec["lod"] != "LoD1" else "LoD1"}
                by_l1.setdefault(l3cell.ancestor(1), []).append((block_row, m1, roof))
                records.append(row)
            # The §6.6 roof check covers the roofs we keep as reconstructed.
            keep = ~np.isin(d_idx, np.fromiter(left_out, dtype=np.int32))
            diffs.append(d_all[keep].astype(np.float64))
        dsm_path = prep.outputs.get("dsm")
        off_dsm = rasterio.open(prep.dir / dsm_path["file"]) if official and dsm_path else None
        ortho_out = prep.outputs.get("ortho")
        off_ortho = rasterio.open(prep.dir / ortho_out["file"]) if official and ortho_out else None
        off_diffs: list[FloatArray] = []
        for (entry, b, fp), label, a_in in zip(
            official, official_context, official_arch, strict=True
        ):
            o_auto = (
                geo_mod.assign({"o": fp.representative_point()}, bounds, pidx)["o"]
                if pidx is not None
                else None
            )
            row, m3, m1, roof = official_record(
                entry, b, fp, off_images, grid.cell_at(leaf, *fp.representative_point().coords[0]),
                door_terrain, style_by(o_auto), off_dsm, off_ortho, label, a_in,
            )  # fmt: skip
            if o_auto:  # P2-57: the official building records its pack too
                sc = json.loads(row["style_choices"])
                row["style_choices"] = json.dumps({**sc, **o_auto}, sort_keys=True)
            dsm_d = row.pop("_dsm_d")
            if dsm_d is not None:
                off_diffs.append(dsm_d)
            by_l3.setdefault(row["l3"], []).append((row, m3, roof))
            block_row = {**row, "lod": "LoD1.2", "_official": None}
            by_l1.setdefault(row["l3"].ancestor(1), []).append((block_row, m1, roof))
            records.append(row)
        # On request (mode procedural), an unobserved footprint becomes a block as tall
        # as the observed buildings around it (#54).
        if pending_procedural:
            radius = float(unobs.get("procedural_radius_m", 150.0))
            observed = observed_heights(records)
            # every footprint of the build, for the party walls of templates
            fp_rows = [r for r in records] + [r for r, _ in pending_procedural]
            fp_geoms = np.asarray([r["geometry"] for r in fp_rows], dtype=object)
            fp_ids = [r["feature_id"] for r in fp_rows]
            fp_tree = shapely.STRtree(fp_geoms)
            for row, roof in pending_procedural:
                fp = row["geometry"]
                # ADR 0115 step 3: with a pack, its typical building for that class; under
                # --style auto (P2-57) the building's own pack
                r_style = style_by(auto_of.get(row["feature_id"]))
                no_lidar = (
                    building_pack(r_style.pack_id, r_style.pack_sha256).get("no_lidar") or {}
                    if r_style.pack_id is not None
                    else {}
                )
                height, n_used = procedural_height(fp, observed, radius)
                base = float(row["base_elev_m"])
                why = unobserved_why[row["feature_id"]]
                # neighbours within the radius only: the site-wide median fallback is
                # weaker evidence than the pack's storeys
                c = fp.centroid
                near = any(math.hypot(x - c.x, y - c.y) <= radius for x, y, _ in observed)
                others = None
                if no_lidar:  # ADR 0115 amendment: party walls get no overhang
                    near_fp = [
                        fp_geoms[int(j)]
                        for j in fp_tree.query(fp, predicate="dwithin", distance=2.0)
                        if fp_ids[int(j)] != row["feature_id"]
                    ]
                    others = shapely.union_all(near_fp) if near_fp else None
                made = (
                    pack_template(
                        r_style, no_lidar, row, base, height if near else None, why, others
                    )
                    if no_lidar
                    else None
                )
                if made is not None:
                    block, values = made
                    row.update(values)
                    by_l3.setdefault(row["l3"], []).append((row, block, roof))
                    by_l1.setdefault(row["l3"].ancestor(1), []).append((row, block, roof))
                    records.append(row)
                    continue
                block = extrude(fp, base, base + height)
                how = (
                    f"median height of {n_used} observed buildings within {radius:g} m"
                    if near
                    else f"site median of {n_used} observed buildings, none within {radius:g} m"
                    if n_used
                    else f"{height:g} m default, no observed building"
                )
                row.update(
                    {
                        "height_source": "procedural",
                        "lod": "LoD1",
                        "height_m": round(height, 3),
                        "roof_elev_max_m": round(base + height, 3),
                        "synthetic_appearance": 1,
                        "reconstruction_method": f"procedural: {how} ({why})",
                    }
                )
                by_l3.setdefault(row["l3"], []).append((row, block, roof))
                by_l1.setdefault(row["l3"].ancestor(1), []).append((row, block, roof))
                records.append(row)

        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        bstyle = style.section("building")
        material = MaterialSpec("buildings", roughness=float(bstyle["facade_roughness"]))
        ft = bstyle.get("facade_texture")
        textured = bool(ft)
        wall_tex = wall_textures(ft, float(bstyle["facade_roughness"])) if ft else None
        if wall_tex is not None and ft and (style.pack_id is not None or style.pack_auto):
            # ADR 0157: a landmark look's own windows (a church's lancets)
            own = look_walls(records, style, ft, float(bstyle["facade_roughness"]))
            wall_tex = (wall_tex[0], {**wall_tex[1], **own})
        roof_tex = roof_textures(bstyle.get("roof_texture"), float(bstyle["roof_roughness"]))
        roof_plain = MaterialSpec("buildings-roofs", roughness=float(bstyle["roof_roughness"]))
        # ADR 0078: facades fitted to the walls, with plain party walls (near LOD only).
        # ADR 0146: gable ends without window rows, with a style pack (opt-in)
        walls_cfg: dict[str, Any] | None = {
            **walls_mod.DEFAULTS,
            "gable_plain": style.pack_id is not None or style.pack_auto,
            **(cfg.get("walls") or {}),
        }
        if textured and walls_cfg is not None and walls_cfg["fit"]:
            shared = walls_mod.party_lines(
                [r["geometry"] for r in records], float(walls_cfg["party_tol_m"])
            )
            for r, line in zip(records, shared, strict=True):
                if line is not None:
                    r["_party"] = line
        else:
            walls_cfg = None

        plinth_qa: list[dict[str, Any]] = []
        eaves_qa: list[dict[str, Any]] = []
        gable_qa: list[dict[str, Any]] | None = (
            [] if walls_cfg is not None and walls_cfg["gable_plain"] else None
        )
        shared_qa: list[dict[str, Any]] = []
        door_qa: list[dict[str, Any]] = []

        def texturing(cell: Cell) -> Texturing | None:
            if wall_tex is None or cell.level != leaf:
                return None
            wall, groups = wall_tex
            return Texturing(
                wall.material, roof_plain, wall.bay_m, wall.storey_m, groups, roof_tex,
                wall.blank, walls_cfg, gables=gable_qa, doors=door_qa, plinths=plinth_qa,
                eaves=eaves_qa, shared=shared_qa,
            )  # fmt: skip

        # ADR 0137: parapets are drawn in the near tiles only, and only where a look asks.
        parapet_qa: list[dict[str, Any]] | None = (
            [] if any(parapet_spec(r) for r in records) else None
        )
        # ADR 0139: balconies likewise. One that would touch another footprint is dropped.
        balcony_qa: list[dict[str, Any]] | None = None
        asking = [i for i, r in enumerate(records) if balcony_spec(r)]
        if asking and textured:
            balcony_qa = []
            geoms = np.asarray([r["geometry"] for r in records], dtype=object)
            tree = shapely.STRtree(geoms)
            for i in asking:
                close_by = [
                    int(j)
                    for j in tree.query(geoms[i], predicate="dwithin", distance=BALCONY_REACH_M)
                    if int(j) != i
                ]
                if close_by:
                    # Shrunk a little: mapped footprints that touch often overlap by a few
                    # centimetres, which must not count as being in the way.
                    blocked = shapely.buffer(
                        shapely.union_all(geoms[sorted(close_by)]), -BALCONY_OVERLAP_M
                    )
                    if not blocked.is_empty:
                        records[i]["_balcony_clear"] = blocked
        # ADR 0143: porches likewise, with a longer reach.
        porch_qa: list[dict[str, Any]] | None = None
        wanting = [i for i, r in enumerate(records) if porch_spec(r)]
        if wanting and textured:
            porch_qa = []
            pgeoms = np.asarray([r["geometry"] for r in records], dtype=object)
            ptree = shapely.STRtree(pgeoms)
            for i in wanting:
                around = [
                    int(j)
                    for j in ptree.query(pgeoms[i], predicate="dwithin", distance=PORCH_REACH_M)
                    if int(j) != i
                ]
                in_the_way = (
                    shapely.buffer(shapely.union_all(pgeoms[sorted(around)]), -BALCONY_OVERLAP_M)
                    if around
                    else shapely.Polygon()
                )
                # A porch keeps out of the carriageway too (review on #327).
                roads = porch_mod.roads_in_reach(pgeoms[i], pieces, street_tree, PORCH_REACH_M)
                if roads is not None:
                    in_the_way = shapely.union(in_the_way, roads)
                if not in_the_way.is_empty:
                    records[i]["_porch_clear"] = in_the_way
        for tiles in (by_l1, by_l3):
            for cell in sorted(tiles):
                uri = content_uri(cell)
                box, size = _tile_glb(
                    ws.path / uri, tiles[cell], anchor, transformer, material, texturing(cell),
                    encoding=GltfEncoding.from_config(ctx.config.get("gltf")),
                    door=bstyle.get("door") if cell.level == leaf else None,
                    parapets=parapet_qa if cell.level == leaf else None,
                    balconies=balcony_qa if cell.level == leaf else None,
                    porches=porch_qa if cell.level == leaf else None,
                )  # fmt: skip
                contents[cell] = TileContent(uri, box)
                sizes[uri] = size
        doc = layer_tileset(LAYERS["buildings"], contents, grid, anchor, tiles_version(ctx.config))
        write_json(ws.path / "tileset.json", doc)

        self._write_companion(ws.path / "_companion.parquet", records, grid, ctx.lock)
        for ds in (off_dsm, off_ortho):
            if ds is not None:
                ds.close()
        roofer_d = np.concatenate(diffs) if diffs else np.zeros(0)
        official_d = np.concatenate(off_diffs) if off_diffs else np.zeros(0)
        # §6.6 applies to the roofs roofer reconstructs; official roofs get their own row
        # and limit (the human, #54: keep them as published, report the difference).
        qa = self._qa(records, roofer_d, cfg, sizes)
        if parapet_qa is not None:
            qa["parapets"] = {
                "buildings": len(parapet_qa),
                "drawn": sum(e["triangles"] > 0 for e in parapet_qa),
                "length_m": round(sum(e["length_m"] for e in parapet_qa), 2),
                "merlons": sum(e["merlons"] for e in parapet_qa),
                "plain_runs": sum(e["plain"] for e in parapet_qa),
                "capped": sum(bool(e["capped"]) for e in parapet_qa),
                "triangles": sum(e["triangles"] for e in parapet_qa),
                "by_building": sorted(parapet_qa, key=lambda e: e["feature_id"]),
            }
        if porch_qa is not None:
            no_porch: dict[str, int] = {}
            kinds: dict[str, int] = {}
            for e in porch_qa:
                if e["why_none"]:
                    no_porch[e["why_none"]] = no_porch.get(e["why_none"], 0) + 1
                else:
                    kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
            qa["porches"] = {
                "buildings": len(porch_qa),
                "drawn": sum(e["triangles"] > 0 for e in porch_qa),
                "by_kind": dict(sorted(kinds.items())),
                "fitted": sum(bool(e.get("fitted")) for e in porch_qa),
                "posts": sum(e["posts"] for e in porch_qa),
                "none_because": dict(sorted(no_porch.items())),
                "triangles": sum(e["triangles"] for e in porch_qa),
                "triangles_max": max((e["triangles"] for e in porch_qa), default=0),
                "by_building": sorted(porch_qa, key=lambda e: e["feature_id"]),
            }
        if plinth_qa:  # ADR 0148
            qa["plinths"] = {
                "buildings": len(plinth_qa),
                "drawn": sum(e["triangles"] > 0 for e in plinth_qa),
                "length_m": round(sum(e["length_m"] for e in plinth_qa), 1),
                "capped": sum(e["capped"] for e in plinth_qa),
                "triangles": sum(e["triangles"] for e in plinth_qa),
                "triangles_max": max((e["triangles"] for e in plinth_qa), default=0),
            }
        if eaves_qa:  # ADR 0147
            qa["eaves"] = {
                "buildings": len(eaves_qa),
                "soffit_triangles": sum(e["soffit_triangles"] for e in eaves_qa),
                "fascia_triangles": sum(e["fascia_triangles"] for e in eaves_qa),
            }
        if shared_qa:  # ADR 0078: shared walls; ADR 0146: windows cut by a wall's top
            qa["plain_walls"] = {
                "buildings": len(shared_qa),
                **{
                    kind: {
                        "buildings": sum(e[kind]["plain_triangles"] > 0 for e in shared_qa),
                        "m2": round(sum(e[kind]["plain_m2"] for e in shared_qa), 1),
                    }
                    for kind in ("party", "tops", "fitted_tops")
                },
                "triangles_added": sum(e["triangles_added"] for e in shared_qa),
            }
        if gable_qa is not None:  # ADR 0146
            qa["gables"] = {
                "buildings": len(gable_qa),
                "plain_triangles": sum(e["plain_triangles"] for e in gable_qa),
                "plain_m2": round(sum(e["plain_m2"] for e in gable_qa), 1),
                "triangles_added": sum(e["triangles_added"] for e in gable_qa),
                "by_building": sorted(gable_qa, key=lambda e: e["feature_id"]),
            }
        if door_qa:  # ADR 0143 amendment: doors on the wall face, in a window bay
            fallback: dict[str, int] = {}
            for e in door_qa:
                if e["why"]:
                    fallback[e["why"]] = fallback.get(e["why"], 0) + 1
            qa["doors"] = {
                "buildings": len(door_qa),
                "on_wall": sum(e["on_wall"] for e in door_qa),
                "glass": sum(bool(e.get("glass")) for e in door_qa),
                "on_footprint_edge_because": dict(sorted(fallback.items())),
                "not_on_wall": sorted(e["feature_id"] for e in door_qa if not e["on_wall"]),
            }
        if balcony_qa is not None:
            no_balcony: dict[str, int] = {}
            for e in balcony_qa:
                if e["why_none"]:
                    no_balcony[e["why_none"]] = no_balcony.get(e["why_none"], 0) + 1
            qa["balconies"] = {
                "buildings": len(balcony_qa),
                "drawn": sum(e["triangles"] > 0 for e in balcony_qa),
                "balconies": sum(e["balconies"] for e in balcony_qa),
                "continuous": sum(e["continuous"] for e in balcony_qa),
                "dropped": sum(e["dropped"] for e in balcony_qa),
                "none_because": dict(sorted(no_balcony.items())),
                "triangles": sum(e["triangles"] for e in balcony_qa),
                "triangles_max": max((e["triangles"] for e in balcony_qa), default=0),
            }
        oq = cfg["qa"].get("roof_dsm_official_median_abs_m", 1.0)
        off_med = float(np.median(official_d)) if len(official_d) else None
        qa["summary"]["roof_dsm_official_median_abs_m"] = (
            None if off_med is None else round(off_med, 4)
        )
        qa["summary"]["roof_dsm_official_pass"] = off_med is None or off_med <= oq
        qa["roof_dsm_by_source"] = {
            name: {
                "samples": len(d),
                "median_abs_m": round(float(np.median(d)), 4) if len(d) else None,
                "p90_abs_m": round(float(np.percentile(d, 90)), 4) if len(d) else None,
            }
            for name, d in (("roofer", roofer_d), ("official", official_d))
        }
        qa["official"] = {
            **off_cfg,
            "sources": sorted({e.source_id for e, _, _ in official}),
            "buildings": len(official),
            "replaced_overture": len(replaced),
            "replaced_feature_ids": replaced,
        }
        qa["bridge_roof"] = {  # open roofs on a bridge: id, and the deck's height (m)
            **bridge_roof,
            "count": len(bridge_roofs),
            "deck_above_ground_m": dict(sorted(bridge_roofs.items())),
        }
        qa["street_conflict"] = {
            **conflict,
            "count": len(on_street),
            "action": "dropped" if conflict["mode"] == "drop" else "kept",
            "feature_ids": sorted(on_street),
        }
        qa["newer_footprint"] = {
            **newer_cfg,
            "lidar_capture_end": capture_end,
            "count": len(newer),
            "buildings": dict(sorted(newer.items())),
        }
        qa["unobserved"] = {
            **unobs,
            "count": len(unobserved),
            "by_reason": {
                r: sum(v == r for v in unobserved_why.values())
                for r in sorted(set(unobserved_why.values()))
            },
            "action": {
                "no_building": unobs["mode"],
                **({"only_trees": unobs["mode"]} if solid_cfg else {}),
                "dsm_conflict": unobs["conflict_mode"],
                "modelled_surface": unobs["mode"],
            },
            "feature_ids": sorted(unobserved),
        }
        heights = np.asarray([float(r["height_m"]) for r in records if r.get("height_m")])
        qa["heights"] = {  # a low median flags heights taken from noise (modelled surfaces)
            "median_m": round(float(np.median(heights)), 2) if len(heights) else None,
            "share_under_2_5m": round(float((heights < 2.5).mean()), 3) if len(heights) else None,
        }
        if textured:
            patterns: dict[str, int] = {}
            for r in records:
                p = _style_choice(r, "roof_pattern") or "none"
                patterns[p] = patterns.get(p, 0) + 1
            qa["roofs"] = {
                "patterns": dict(sorted(patterns.items())),
                "colour_rejected_layover": sum(
                    _style_choice(r, "roof_colour_rejected") is not None for r in records
                ),
            }
        qa["roofer"] = {  # roofer runs only for buildings no official source has
            "version": ROOFER_VERSION,
            "sha256": cfg["roofer_sha256"],
            "seconds": round(roofer_seconds, 1),
            "batches": len(jobs),
            "hung_at_exit": sum(bool(r["roofer"].get("hung_at_exit")) for r in results.values()),
        }
        if cfg.get("surface_check") and results:
            checks = [r["surface_check"] for r in results.values()]
            qa["surface_check"] = {
                k: sorted(fid for c in checks for fid in c[k])
                for k in ("points_left_out", "newer_than_dsm", "rejected")
            }
        cleaned = [r["solid_roofs"] for r in results.values() if r["solid_roofs"]]
        if cleaned:  # a survey without tree classes: what was taken for trees
            qa["solid_roofs"] = {
                "points": sum(c["points"] for c in cleaned),
                "points_left_out": sum(c["points_left_out"] for c in cleaned),
                "buildings": sum(c["buildings"] for c in cleaned),
                **{
                    k: sorted(f for c in cleaned for f in c[k])
                    for k in ("no_roof", "only_trees", "structure", "ground_kept")
                },
            }
        if leaves_cfg and results:
            qa["under_leaves"] = sorted(f for r in results.values() for f in r["under_leaves"])
        if under_cfg and results:  # small buildings under trees, by where the height is from
            hidden = {f: s for r in results.values() for f, s in r["under_trees"].items()}
            qa["under_trees"] = {
                "count": len(hidden),
                "by_height_source": {
                    s: sorted(f for f, v in hidden.items() if v == s)
                    for s in sorted(set(hidden.values()))
                },
                # a mapped or default height lowered to the top of the trees
                "capped": sorted(f for r in results.values() for f in r["under_trees_capped"]),
            }
        if bridge_lines and results:
            qa["under_deck"] = sorted(fid for r in results.values() for fid in r["under_deck"])
        write_json(ws.path / "buildings_qa.json", qa)
        # Where a porch stands, for the barriers stage (review on #327): written only
        # when one is drawn, so that a product without porches keeps its barriers.
        plans = sorted(
            (
                (str(e["feature_id"]), shapely.Polygon(e["plan"]))
                for e in porch_qa or []
                if e["triangles"] > 0 and e.get("plan")
            ),
            key=lambda r: r[0],
        )
        porches_out: dict[str, Any] = {}
        if plans:
            barrier_porches.write(plans, ws.path / barrier_porches.FILE)
            porches_out = {
                barrier_porches.OUTPUT: {"file": barrier_porches.FILE, "count": len(plans)}
            }
        layer_box = Box.union(c.box for c in contents.values())
        log.info("buildings done", buildings=len(records), **qa["summary"])
        return {
            **porches_out,
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "buildings_qa.json",
            "buildings": len(records),
            "unobserved": len(unobserved),
            **qa["summary"],
        }

    @staticmethod
    def _qa(
        records: list[dict[str, Any]],
        diffs: FloatArray,
        cfg: Mapping[str, Any],
        sizes: Mapping[str, int],
    ) -> dict[str, Any]:
        q = cfg["qa"]
        big = [r for r in records if r["area_m2"] > q["min_area_m2"]]
        lod22 = sum(r["lod"] == "LoD2.2" for r in big)
        share = lod22 / len(big) if big else 0.0
        gaps = np.array([r["base_gap_max_m"] for r in records if r["base_gap_max_m"] is not None])
        by_lod: dict[str, int] = {}
        reasons: dict[str, int] = {}
        for r in records:
            by_lod[r["lod"]] = by_lod.get(r["lod"], 0) + 1
            if r["fallback_reason"]:
                key = r["fallback_reason"].split(":")[0]
                reasons[key] = reasons.get(key, 0) + 1
        med = float(np.median(diffs)) if len(diffs) else None
        status = (
            "pass"
            if share >= q["lod22_share_min"]
            else ("warn" if share >= q["lod22_share_warn"] else "blocker")
        )
        observed = sum(bool(r["roof_colour_observed"]) for r in records)
        return {
            "summary": {
                "lod22_share_over_min_area": round(share, 4),
                "lod22_status": status,
                "roof_dsm_median_abs_m": None if med is None else round(med, 4),
                "roof_dsm_pass": med is not None and med <= q["roof_dsm_median_abs_m"],
                "base_gap_over_0_3m": int((gaps > 0.3).sum()),
                "base_gap_p95_m": round(float(np.percentile(gaps, 95)), 4) if len(gaps) else None,
            },
            "buildings": len(records),
            "buildings_over_min_area": len(big),
            "by_lod": dict(sorted(by_lod.items())),
            "fallback_reasons": dict(sorted(reasons.items())),
            "height_source": {
                s: sum(r["height_source"] == s for r in records)
                for s in sorted({r["height_source"] for r in records})
            },
            # plain blocks whose LiDAR height most of the footprint does not reach (#335)
            "lod1_reach": {
                k: sum(r["lod"] == "LoD1" and r.get("lod1_reach") == k for r in records)
                for k in ("replaced", "kept")
            },
            "roof_dsm_samples": len(diffs),
            "roof_dsm_p90_abs_m": round(float(np.percentile(diffs, 90)), 4) if len(diffs) else None,
            "base_gap_max_m": round(float(gaps.max()), 4) if len(gaps) else None,
            "roof_colour_observed": observed,
            "tiles": len(sizes),
            "glb_bytes_max": max(sizes.values()) if sizes else 0,
            "glb_bytes_total": sum(sizes.values()),
            "thresholds": dict(q),
        }

    @staticmethod
    def _write_companion(path: Path, records: list[dict[str, Any]], grid: Any, lock: Any) -> None:
        rows = []
        for r in sorted(records, key=lambda r: r["feature_id"]):
            cell: Cell = r["l3"]
            rows.append(
                {
                    **{k: r.get(k) for k in PROPERTY_KEYS},
                    "geometry": r["geometry"],
                    "tile_ids": [grid.tile_id(cell.ancestor(1)), grid.tile_id(cell)],
                    "ground_elev_m": r["ground_elev_m"],
                    "base_elev_m": r["base_elev_m"],
                    "roof_elev_max_m": r["roof_elev_max_m"],
                    "roof_elev_at_point_m": r["roof_elev_at_point_m"],
                    "vertical_datum": crs.region().vertical_crs,
                    "source_release": r["source_release"],
                    "source_properties": r["source_properties"],
                    "licence_refs": _licence_refs(r, lock),
                    "reconstruction_params": json.dumps(r["roofer"], sort_keys=True),
                    "algorithm_version": BuildingsStage.algorithm_version,
                    "fallback_reason": r["fallback_reason"],
                    "roof_colour": "#{:02x}{:02x}{:02x}".format(*r["roof_rgba"][:3]),
                    "roof_colour_observed": bool(r["roof_colour_observed"]),
                    "style_seed": r["style_seed"],
                    "style_choices": r["style_choices"],
                    "roof_dsm_median_abs_m": r["roof_dsm_median_abs_m"],
                    "base_gap_max_m": r["base_gap_max_m"],
                    "area_m2": r["area_m2"],
                }
            )
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")
