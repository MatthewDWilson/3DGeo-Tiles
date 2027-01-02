# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``transport`` stage (plan §6.7): draped road, path and rail surfaces at L2.

1. Segments are clipped to the AOI plus halo. Subtypes in ``skip_subtypes`` (water)
   are skipped and listed in QA; rail is built (ADR 0024). Each segment is split along
   its Overture level and flag ranges into ground, bridge-deck and tunnel parts
   (``bridges``, ADR 0020); tunnel parts are skipped.
2. Each part is buffered by half its class width with flat caps.
3. Overlaps are removed deterministically, separately for ground parts and for decks:
   parts are placed in order of (class priority, feature_id) and each loses the union
   of those placed before it. Ground parts are also cut where a deck is less than
   ``ground_cut_below_m`` above the DEM (deck ends).
4. The surfaces are clipped to the AOI and cut along L2 cells; a feature cut into
   several pieces repeats its ``feature_id`` in every tile (§5.5).
5. Per L2 cell (a resumable worker step): boundary densified to ``segment_m``,
   constrained Delaunay triangulation with interior Steiner points on a ``steiner_m``
   grid, vertices re-indexed, then :func:`drape`: Z = max(bilinear DEM, rendered L3
   terrain) + ``drape_offset_m``, with lift passes that raise triangles still too
   close to the terrain (ADR 0017, 0028). Bridge decks start from their DSM deck
   profile and rail beds from their rail profile instead of the DEM, both with a
   skirt; sleepers, rails and road markings (ADR 0032) sit on the draped surface.
   QA samples the clearance between the road surface and the rendered L3 terrain on
   a 0.5 m grid.
"""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance
from three_dgeo_tiles.crs import Anchor, vertical_transformer
from three_dgeo_tiles.detail import DETAIL_VERSION, normal_map_png, speckle_gain, speckle_png
from three_dgeo_tiles.features import overture as ov
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.gltf.writer import GltfEncoding, MaterialSpec, TextureSlot, TextureSpec
from three_dgeo_tiles.layout import (
    apply_street_widths,
    at_grade_parts,
    street_sides,
    street_widths,
)
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageResult,
    Workspace,
    _lock_inputs,
    style_of,
)
from three_dgeo_tiles.style import Style
from three_dgeo_tiles.surfaces import (
    DemSampler,
    FeatureMesh,
    TerrainSampler,
    hex_rgba,
    interior_samples,
    non_overlapping,
    polygonal,
    robust_intersection,
    split_by_cells,
    surface_glb,
    surface_height_at,
    triangulate,
)
from three_dgeo_tiles.terrain.stage import anchor_for, mesh_npz_path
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
from three_dgeo_tiles.transport import crossings as crossings_mod
from three_dgeo_tiles.transport import mapped as mapped_mod
from three_dgeo_tiles.transport import parking as parking_mod
from three_dgeo_tiles.transport.bridges import (
    BESIDE,
    DECK,
    FILLED,
    GROUND,
    OPEN_ROOFS,
    ROOFED,
    TOUCH_M,
    TUNNEL,
    DeckHeights,
    DeckLine,
    DeckProbe,
    DeckProfile,
    Part,
    deck_lines,
    is_stairs,
    low_zone,
    mapped_level,
    mark_crossings,
    open_roofs_on_decks,
    profile_sampler,
    skirt,
    split_parts,
    surface_files,
)
from three_dgeo_tiles.transport.kerbs import (
    FOOTPATH_VERSION,
    KERB_VERSION,
    SINK_M,
    edge_faces,
    kerb_bands,
    kerb_mesh,
    raised_edges,
)
from three_dgeo_tiles.transport.markings import Road, junction_marks, road_markings
from three_dgeo_tiles.transport.rail import (
    deck_profile_from_rail,
    join_profiles,
    on_surface,
    profile_stats,
    rail_profile,
    rail_strips,
    sleepers,
)
from three_dgeo_tiles.transport.rail import profile_sampler as rail_sampler
from three_dgeo_tiles.transport.stairs import STAIRS_VERSION, step_mesh, steps_of

log = get_logger(__name__)
FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

LEVEL = 2
#: Added to the reconstruction method of a road with parking strips (ADR 0129).
PARKING_NOTE = "; kerbside parking strip by rule (procedural)"
#: The same where OpenStreetMap maps parking on a side that has a strip (ADR 0131).
PARKING_NOTE_MAPPED = "; kerbside parking strip where OpenStreetMap maps parking, width by rule"


def _write_bays(
    bays: Sequence[tuple[str, str, BaseGeometry, tuple[float, float]]], path: Any
) -> None:
    """``_parking_bays.parquet`` (ADR 0134): one row per bay of a kerbside parking strip,
    sorted by ``bay``: ``bay`` (the key), ``road`` (feature id), ``facing_x`` and
    ``facing_y`` (the unit vector a parked car points along) and ``geometry`` (the
    bay's rectangle, WKB, in the processing CRS)."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    rows = sorted(bays, key=lambda b: b[0])
    table = pa.table(
        {
            "bay": pa.array([b[0] for b in rows], pa.string()),
            "road": pa.array([b[1] for b in rows], pa.string()),
            "facing_x": pa.array([round(b[3][0], 6) for b in rows], pa.float64()),
            "facing_y": pa.array([round(b[3][1], 6) for b in rows], pa.float64()),
            "geometry": pa.array(shapely.to_wkb([b[2] for b in rows]).tolist(), pa.binary()),
        }
    )
    pq.write_table(table, path, compression="zstd", write_statistics=True)


def parking_note(rec: Mapping[str, Any]) -> str:
    """What a road with a parking strip adds to its reconstruction method."""
    sides = (rec.get("parking_left"), rec.get("parking_right"))
    mapped = any(v in parking_mod.HAS_PARKING for v in sides)
    return PARKING_NOTE_MAPPED if mapped else PARKING_NOTE


#: Road-surface vs L3-terrain clearance sample spacing (m).
CLEARANCE_STEP_M = 0.5
#: Clearance below this is a z-fighting risk.
CLEARANCE_MIN_M = 0.05
UNPAVED = frozenset({"unpaved", "gravel", "dirt", "ground", "compacted", "sand", "grass"})

PROPERTY_KEYS = (
    "feature_id",
    "feature_type",
    "name",
    "class",
    "source_provider",
    "source_record_id",
    "lod",
    "reconstruction_method",
    "synthetic_appearance",
    "style_profile",
)


def terrain_meshes(terrain_dir: Path, leaf: int) -> dict[str, str]:
    """``"ix_iy"`` -> path of every leaf terrain mesh written by the terrain stage."""
    out = {}
    for p in sorted((terrain_dir / "_mesh" / str(leaf)).glob("*.npz")):
        ix, iy = map(int, p.stem.split("_"))
        out[f"{ix}_{iy}"] = str(mesh_npz_path(terrain_dir, Cell(leaf, ix, iy)))
    return out


def style_config(cfg: Mapping[str, Any], style: Style) -> dict[str, Any]:
    """The stage config with the style's ``road`` section merged in (§5.10)."""
    road = style.section("road")
    return {
        **cfg,
        "width_by_class": dict(road["width_by_class"]),
        "default_width_m": road["default_width_m"],
        "colour_by_class": {k: v["colour"] for k, v in road["surface_by_class"].items()},
        "default_colour": road["default"]["colour"],
        "unpaved_colour": road["unpaved"]["colour"],
        "roughness": road["default"]["roughness"],
        # Issue 5 (option A): every roughness in the style is used.
        "roughness_by_class": {k: v["roughness"] for k, v in road["surface_by_class"].items()},
        "unpaved_roughness": road["unpaved"]["roughness"],
        "structure_roughness": road.get("bridge_structure", {}).get("roughness"),
        "rail_roughness": road.get("rail_track", {}).get("roughness"),
        "sleeper_roughness": road.get("rail_sleeper", {}).get("roughness"),
        "structure_colour": road.get("bridge_structure", {}).get("colour", "#9c9a93"),
        "rail_colour": road.get("rail_track", {}).get("colour", "#4a4643"),
        "sleeper_colour": road.get("rail_sleeper", {}).get("colour", "#8b877f"),
        "markings": dict(road.get("markings") or {}),
        "detail": dict(road.get("detail") or {}),
        "kerb": dict(road.get("kerb") or {}),
        "footpath": dict(road.get("footpath") or {}),
        "style_profile": style.ref,
    }


def detail_material(mat: MaterialSpec, detail: Mapping[str, Any]) -> MaterialSpec:
    """``mat`` with the style's tiling road grain (ADR 0110): a grey speckle that
    multiplies the vertex colour, and a normal map. Both read UVs in units of
    ``period_m`` (:func:`detail_uv`). The name gains ``-detail``, because the markings
    keep the plain material."""
    px, seed = int(detail.get("px", 64)), int(detail.get("seed", 0))
    period = float(detail["period_m"])
    speckle = float(detail.get("speckle", 0.0))
    return dataclasses.replace(
        mat,
        name=f"{mat.name}-detail",
        texture=(
            TextureSpec(speckle_png(px, speckle, seed), "image/png", repeat=True)
            if speckle > 0
            else None
        ),
        normal_texture=TextureSlot(
            TextureSpec(
                normal_map_png(px, period, float(detail["relief_m"]), seed + 1),
                "image/png",
                repeat=True,
            )
        ),
    )


def detail_colour(
    rgba: tuple[int, int, int, int], detail: Mapping[str, Any]
) -> tuple[int, int, int, int]:
    """``rgba`` made lighter by as much as the speckle darkens it on average, so a
    road keeps the colour its style gives it."""
    speckle = float(detail.get("speckle", 0.0))
    if speckle <= 0:
        return rgba
    gain = speckle_gain(int(detail.get("px", 64)), speckle, int(detail.get("seed", 0)))
    r, g, b = (min(255, round(c * gain)) for c in rgba[:3])
    return (r, g, b, rgba[3])


#: Road detail UVs are rounded to this fraction of the map's period (about 1.6 cm for
#: a 1 m period). Rounded values leave the low bytes of each float zero, which roughly
#: halves the compressed size of the UV set.
DETAIL_UV_STEPS = 64


def detail_uv(xyz: npt.NDArray[np.floating], anchor: Anchor, period_m: float) -> FloatArray:
    """UVs of a draped surface for a map that repeats every ``period_m``: U east and V
    south of the anchor, so the map runs on unbroken from tile to tile."""
    uv = np.column_stack([(xyz[:, 0] - anchor.x) / period_m, (anchor.y - xyz[:, 1]) / period_m])
    out: FloatArray = np.rint(uv * DETAIL_UV_STEPS) / DETAIL_UV_STEPS
    return out


def width_for(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> float:
    w = row.get("width_m")
    if w is not None and not pd.isna(w) and float(w) > 0:
        return float(w)
    return float(cfg["width_by_class"].get(row.get("class"), cfg["default_width_m"]))


def colour_for(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> tuple[int, int, int, int]:
    if row.get("road_surface") in UNPAVED:
        return hex_rgba(cfg["unpaved_colour"])
    return hex_rgba(cfg["colour_by_class"].get(row.get("class"), cfg["default_colour"]))


def roughness_for(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> float:
    """A road surface's roughness: unpaved, else its class, else the default (issue 5)."""
    if row.get("road_surface") in UNPAVED:
        return float(cfg["unpaved_roughness"])
    return float(cfg["roughness_by_class"].get(row.get("class"), cfg["roughness"]))


def transport_material(roughness: float | None, cfg: Mapping[str, Any]) -> MaterialSpec:
    """The material for a roughness; the default one is called ``transport``, others
    ``transport-r<hundredths>`` (``transport-r60`` for 0.6), so equal values share one."""
    default = float(cfg["roughness"])
    r = default if roughness is None else float(roughness)
    if r == default:
        return MaterialSpec("transport", roughness=default)
    return MaterialSpec(f"transport-r{round(r * 100):02d}", roughness=r)


def skip_reason(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> str | None:
    """Why a whole segment is not built (None: it is). Levels, bridges and tunnels are
    handled per range by :func:`split_parts`."""
    if row.get("subtype") in cfg["skip_subtypes"]:
        return f"subtype {row.get('subtype')}"
    return None


def priority_key(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> tuple[int, str]:
    """Placement order: listed classes first, in config order, then feature_id."""
    order = list(cfg["priority"])
    cls = row.get("class")
    return (order.index(cls) if cls in order else len(order), str(row["feature_id"]))


def road_surfaces(
    rows: list[dict[str, Any]],
    cfg: Mapping[str, Any],
    halo: BaseGeometry,
    key: Callable[[dict[str, Any]], str] | None = None,
) -> list[tuple[str, BaseGeometry]]:
    """Plan §6.7 steps 1-3: clip, flat-cap buffer, deterministic non-overlap.

    ``key`` names each surface (default: the ``feature_id``); rows may carry their
    line in ``geometry`` (the whole segment or one part of it).
    """
    shapely.prepare(halo)
    items = []
    for row in sorted(rows, key=lambda r: (*priority_key(r, cfg), key(r) if key else "")):
        line = shapely.intersection(row["geometry"], halo)
        if line.is_empty:
            continue
        poly = shapely.buffer(line, width_for(row, cfg) / 2, cap_style="flat", join_style="round")
        items.append((key(row) if key else str(row["feature_id"]), poly))
    return non_overlapping(items)


#: Lift passes that raise road triangles still too close to the rendered terrain.
LIFT_PASSES = 3


def _probe_points(xyz: FloatArray, tris: IndexArray) -> tuple[FloatArray, IndexArray]:
    """Centroids and edge midpoints of every triangle, with the owning triangle."""
    p = xyz[tris][:, :, :2]
    pts = np.concatenate(
        [p.mean(1), (p[:, 0] + p[:, 1]) / 2, (p[:, 1] + p[:, 2]) / 2, (p[:, 2] + p[:, 0]) / 2]
    )
    return pts, np.tile(np.arange(len(tris)), 4)


def _grid_probes(
    geom: BaseGeometry, xyz: FloatArray, tris: IndexArray
) -> tuple[FloatArray, IndexArray]:
    """The clearance sample grid inside ``geom`` with the triangle that holds each
    point (none if the triangulation is one matplotlib cannot search)."""
    from matplotlib.tri import Triangulation

    pts = interior_samples(geom, CLEARANCE_STEP_M)
    empty = (np.zeros((0, 2)), np.zeros(0, dtype=np.int64))
    if not len(pts):
        return empty
    try:
        finder = Triangulation(xyz[:, 0], xyz[:, 1], tris).get_trifinder()
    except RuntimeError:
        return empty
    owner = np.asarray(finder(pts[:, 0], pts[:, 1]), dtype=np.int64)
    ok = owner >= 0
    return pts[ok], owner[ok]


def drape(
    geom: BaseGeometry,
    dem: Callable[[Any, Any], FloatArray],
    terrain: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
) -> tuple[FloatArray, IndexArray]:
    """Plan §6.7 steps 4-6, draped against the surface actually rendered (ADR 0017).

    Vertices start at max(bilinear DEM, L3 terrain) + offset. Then, up to
    ``LIFT_PASSES`` times, the terrain is probed at each triangle's centroid and edge
    midpoints; a triangle less than ``offset`` above it there has its three vertices
    raised by the shortfall. Where there is no terrain mesh the DEM alone is used.
    """
    off = float(cfg["drape_offset_m"])
    surf = triangulate(geom, segment_m=cfg["segment_m"], steiner_m=cfg["steiner_m"])
    x, y = surf.xy[:, 0], surf.xy[:, 1]
    t = terrain(x, y)
    z = np.fmax(dem(x, y), t) + off
    xyz = np.column_stack([surf.xy, z])
    tris = surf.tris
    if not len(tris):
        return xyz, tris
    pts, owner = _probe_points(xyz, tris)
    # The clearance QA grid too (ADR 0028): where the terrain rises steeply inside a
    # triangle (motorways in cuttings), the centroid and midpoints can miss it.
    grid_pts, grid_owner = _grid_probes(geom, xyz, tris)
    pts, owner = np.concatenate([pts, grid_pts]), np.concatenate([owner, grid_owner])
    t_pts = terrain(pts[:, 0], pts[:, 1])
    for _ in range(LIFT_PASSES):
        road = surface_height_at(xyz, tris, pts[:, 0], pts[:, 1])
        short = t_pts + off - road
        short = np.where(np.isfinite(short), short, 0.0)
        if short.max(initial=0.0) <= 1e-4:
            break
        need = np.zeros(len(tris))
        np.maximum.at(need, owner, short)
        lift = np.zeros(len(xyz))
        for k in range(3):
            np.maximum.at(lift, tris[:, k], need)
        xyz[:, 2] += lift
    return xyz, tris


def transport_cell(job: dict[str, Any]) -> dict[str, Any]:
    """One L2 cell (worker): drape every piece, sample the terrain clearance."""
    cfg = job["cfg"]
    pieces = [(fid, shapely.from_wkb(bytes.fromhex(w))) for fid, w in job["pieces"]]
    wide = [
        shapely.from_wkb(bytes.fromhex(s["whole"]))
        for s in job.get("stairs", {}).values()
        if s["whole"]
    ]
    bounds = shapely.total_bounds([g for _, g in pieces] + wide)
    dem = DemSampler(job["dem"], tuple(bounds))
    terrain = TerrainSampler(job["terrain_meshes"], job["leaf_size"])
    arrays: dict[str, Any] = {}
    clearance: list[Any] = []
    stats = []
    lift_max = 0.0
    decks = job.get("decks", {})
    railprof = job.get("rail_profiles", {})
    off = float(cfg["drape_offset_m"])
    for i, (fid, geom) in enumerate(pieces):
        deck = decks.get(str(i))
        prof = railprof.get(fid) if fid in job.get("rails", {}) else None
        if prof is not None:
            # Rail (ADR 0024): the bed follows the rail profile, on the ground and on
            # decks, with a skirt under it.
            # The profile already lies on or above the ground (DEM and rendered terrain),
            # so the bed is profile + offset and the terrain clamp only acts between
            # stations.
            xyz, tris = drape(geom, rail_sampler(prof["parts"]), terrain, cfg)
            outline = shapely.from_wkb(
                bytes.fromhex(deck["outline"] if deck is not None else prof["outline"])
            )
            sxyz, stris = skirt(xyz, tris, outline, float(cfg["bridges"]["thickness_m"]))
            arrays[f"sxyz{i}"] = sxyz
            arrays[f"stris{i}"] = stris
            if len(tris):
                want = rail_sampler(prof["parts"], -off)(xyz[:, 0], xyz[:, 1])
                lift_max = max(lift_max, float(np.max(xyz[:, 2] - want)))
        elif deck is None:
            xyz, tris = drape(geom, dem, terrain, cfg)
        else:
            top = profile_sampler(deck["line"], deck["stations"], deck["z"], off)
            xyz, tris = drape(geom, top, terrain, cfg)
            outline = shapely.from_wkb(bytes.fromhex(deck["outline"]))
            sxyz, stris = skirt(xyz, tris, outline, float(cfg["bridges"]["thickness_m"]))
            arrays[f"sxyz{i}"] = sxyz
            arrays[f"stris{i}"] = stris
        if fid in job.get("raised", {}) and deck is None and prof is None:
            # Raised footpath (ADR 0112): the surface goes up to kerb height, with a
            # face around its outer edge.
            up = float(cfg["footpath"]["raise_m"])
            xyz = xyz.copy()
            xyz[:, 2] += up
            src = shapely.from_wkb(bytes.fromhex(job["raised"][fid]))
            fxyz, ftris = edge_faces(src, geom, xyz, tris, up + SINK_M)
            arrays[f"fxyz{i}"] = fxyz
            arrays[f"ftris{i}"] = ftris
        arrays[f"xyz{i}"] = xyz
        arrays[f"tris{i}"] = tris
        if fid in job.get("rails", {}):
            rc = cfg["rail"]
            for key, height, seg in (
                ("sl", rc["sleeper"]["height_m"], 5.0),
                ("r", rc["rail_height_m"], 1.0),
            ):
                src = job["sleepers" if key == "sl" else "rails"][fid]
                g = polygonal(robust_intersection(shapely.from_wkb(bytes.fromhex(src)), geom))
                gxyz, gtris = on_surface(g, xyz, tris, float(height), seg)
                arrays[f"{key}xyz{i}"] = gxyz
                arrays[f"{key}tris{i}"] = gtris
        if fid in job.get("markings", {}):
            # Road markings (ADR 0032): clipped to this piece, just above its surface.
            src = shapely.from_wkb(bytes.fromhex(job["markings"][fid]))
            g = polygonal(robust_intersection(src, geom), min_area=0.0)
            lift = float(cfg["markings"]["lift_m"])
            mxyz, mtris = on_surface(g, xyz, tris, lift, 2.0)
            arrays[f"mxyz{i}"] = mxyz
            arrays[f"mtris{i}"] = mtris
        if str(i) in job.get("stairs", {}):
            # Steps on stairs: level treads on the ramp. Found on the whole ramp, so that
            # they meet where a tile edge cuts the stairs.
            st = job["stairs"][str(i)]
            line = shapely.from_wkb(bytes.fromhex(st["line"]))
            whole = (xyz, tris)
            if st["whole"]:
                sampler: Callable[[Any, Any], FloatArray] = dem
                if deck is not None:
                    sampler = profile_sampler(deck["line"], deck["stations"], deck["z"], off)
                wxyz, wtris = drape(
                    shapely.from_wkb(bytes.fromhex(st["whole"])), sampler, terrain, cfg
                )
                if fid in job.get("raised", {}) and deck is None:
                    wxyz[:, 2] += float(cfg["footpath"]["raise_m"])
                whole = (wxyz, wtris)
            treads = steps_of(line, *whole, st["width_m"], cfg["stairs"])
            txyz, ttris, vxyz, vtris = step_mesh(geom, line, treads, xyz, tris, st["width_m"])
            arrays[f"txyz{i}"], arrays[f"ttris{i}"] = txyz, ttris
            arrays[f"vxyz{i}"], arrays[f"vtris{i}"] = vxyz, vtris
        if fid in job.get("kerbs", {}) and deck is None:
            # Kerbs (ADR 0112): the strip along this piece's edge, raised on its surface.
            src = shapely.from_wkb(bytes.fromhex(job["kerbs"][fid]))
            g = polygonal(robust_intersection(src, geom), min_area=0.0)
            kxyz, ktris = kerb_mesh(g, xyz, tris, float(cfg["kerb"]["height_m"]))
            arrays[f"kxyz{i}"] = kxyz
            arrays[f"ktris{i}"] = ktris
        pts = interior_samples(geom, CLEARANCE_STEP_M)
        n_low = 0
        if len(pts) and len(tris):
            road = surface_height_at(xyz, tris, pts[:, 0], pts[:, 1])
            terr = terrain(pts[:, 0], pts[:, 1])
            d = road - terr
            d = d[np.isfinite(d)]
            clearance.append(d)
            n_low = int((d < CLEARANCE_MIN_M).sum())
        stats.append(
            {"feature_id": fid, "vertices": len(xyz), "triangles": len(tris), "low": n_low}
        )
    out = Path(job["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, **arrays)
    d_all = np.concatenate(clearance) if clearance else np.zeros(0)
    Path(job["clearance"]).write_bytes(d_all.astype(np.float32).tobytes())
    return {"pieces": stats, "rail_lift_max_m": round(lift_max, 3)}


#: How far past the ends of the bridges the rasters are read (m).
PAST_END_M = 12.0
#: A deck lowered by less than this is not listed in QA.
LOWERED_M = 0.05


def crossing_qa(lowered: Mapping[str, float]) -> dict[str, Any]:
    """QA of ``bridges.crossing``: the short bridges from ground to ground that are built,
    and those the rule lowered, by deck, with the most it took off each (m)."""
    down = {k: round(v, 2) for k, v in sorted(lowered.items()) if v >= LOWERED_M}
    return {
        "decks": len(lowered),
        "lowered": len(down),
        "lowered_max_m": max(down.values(), default=0.0),
        "lowered_median_m": round(float(np.median(list(down.values()))), 2) if down else 0.0,
        "lowered_m": down,
    }


class TransportStage:
    name = "transport"
    writes_glb = True  # ADR 0026: the gltf encoding is part of the fingerprint
    # 2: drape vs rendered terrain (ADR 0017); 3: style; 4: bridges;
    # 5: lift probes include the clearance grid (ADR 0028);
    # 6: railway, rail profile and sleepers (ADR 0024, review on #22);
    # 7: road markings (ADR 0032, issue #31); 8: edge lines on local roads, junction
    # mouths and give-way lines (issue #31); 9: bridge ends follow the DSM where the
    # DEM dips under the abutment (#18)
    # 10: licence_refs as source IDs (#62); give-way side per region
    # 11: every style roughness used, one primitive each (issue 5)
    # 12: a deck under an open roof takes the height of the deck beside it (ADR 0020)
    # 15: a short bridge from ground to ground stays out of the trees (ADR 0020)
    # 17: steps on stairs (register row 82)
    # 18: rail profiles meet at one height where segments join (ADR 0024 amendment)
    algorithm_version = "18"
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    upstream: tuple[str, ...] = ("prepare", "features", "terrain")
    lock_roles: tuple[str, ...] = ()
    config_key = "transport"
    consumes_style = True

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The road-detail code's version (ADR 0110), only where the style sets
        ``road.detail``; nothing otherwise, so default products keep their
        fingerprints."""
        road = style_of(ctx).section("road")
        extra: dict[str, Any] = {}
        roof_cfg = ctx.config["buildings"].get("bridge_roof")
        if roof_cfg:  # which open roofs stand on a bridge (ADR 0016), for the deck heights
            extra["open_roofs"] = {k: roof_cfg[k] for k in ("min_share", "margin_m")}
        if road.get("detail"):
            extra["road_detail"] = DETAIL_VERSION
        if road.get("kerb"):  # ADR 0112
            extra["road_kerb"] = KERB_VERSION
        if ctx.config["transport"].get("stairs"):
            extra["stairs"] = STAIRS_VERSION
        if (road.get("markings") or {}).get("crossings"):  # ADR 0119
            extra["crossings"] = {
                "version": crossings_mod.CROSSINGS_VERSION,
                "lock": _lock_inputs(ctx, ("infrastructure",)),
            }
        if road.get("footpath"):  # ADR 0112
            extra["road_footpath"] = FOOTPATH_VERSION
        if (road.get("markings") or {}).get("parking"):  # ADR 0129, 0134
            # the bus stops come from the infrastructure source
            extra["parking"] = {
                "version": parking_mod.PARKING_VERSION,
                "lock": _lock_inputs(ctx, ("infrastructure",)),
            }
        return extra

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = style_config(ctx.config["transport"], style_of(ctx))
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        mapped = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
        roofs = self.open_roofs(ctx, feats, mapped, cfg)
        gdf = apply_street_widths(mapped, street_widths(terr))
        rows: dict[str, dict[str, Any]] = {}
        skipped: dict[str, str] = {}
        tunnel_m: dict[str, float] = {}
        ground_rows: list[dict[str, Any]] = []
        deck_rows: list[dict[str, Any]] = []
        recs = mark_crossings(
            gdf.sort_values("feature_id").to_dict("records"), cfg, self.footprints(feats)
        )
        split = {r["feature_id"]: split_parts(r) for r in recs if skip_reason(r, cfg) is None}
        halo = ctx.aoi.halo(ctx.halo_m)
        top = grid.max_level
        rail_profiles, rail_joins = self._rail_profiles(
            [r for r in recs if r.get("subtype") == "rail" and r["feature_id"] in split],
            cfg, halo, prep,
            TerrainSampler(terrain_meshes(terr.dir, top), grid.cell_size(top)),
        )  # fmt: skip
        extend = self._deck_extender(
            [r for r in recs if any(p.kind == DECK for p in split.get(r["feature_id"], []))],
            cfg,
            prep,
            roofs,
        )
        for rec in recs:
            fid = rec["feature_id"]
            reason = skip_reason(rec, cfg)
            if reason is not None:
                skipped[fid] = reason
                continue
            # Rail decks follow the rail profile, which meets the ground on its own.
            parts = split[fid] if fid in rail_profiles else extend(rec, split[fid])
            for p in parts:
                if p.kind == TUNNEL:
                    tunnel_m[fid] = tunnel_m.get(fid, 0.0) + float(p.line.length)
            ground = [p for p in parts if p.kind == GROUND]
            decks = [p for p in parts if p.kind == DECK]
            if not ground and not decks:
                skipped[fid] = "tunnel"
                continue
            rows[fid] = rec
            if len(parts) == 1 and ground:
                ground_rows.append(rec)  # the whole segment, unchanged
            elif ground:
                line = shapely.MultiLineString([p.line for p in ground])
                ground_rows.append({**rec, "geometry": line})
            for k, p in enumerate(decks):
                deck_rows.append(
                    {
                        **rec,
                        "geometry": p.line,
                        "_deck": f"{fid}#{k}",
                        "_range": (p.start, p.end),
                        "_extended": p.extended_m,
                        "_level": max(p.level, 1),
                        "_crossing": p.crossing,
                    }
                )

        bcfg = cfg["bridges"]
        profiles, under_roof = self._profiles(deck_rows, cfg, prep, rail_profiles, roofs)
        deck_surfaces = road_surfaces(deck_rows, cfg, halo, key=lambda r: r["_deck"])
        deck_info = {r["_deck"]: r for r in deck_rows}
        low = shapely.union_all(
            [
                low_zone(
                    r["geometry"],
                    profiles[r["_deck"]],
                    width_for(r, cfg),
                    float(bcfg["ground_cut_below_m"]),
                )
                for r in deck_rows
            ]
        )
        surfaces: list[tuple[str, BaseGeometry, str | None]] = []
        for fid, g in road_surfaces(ground_rows, cfg, halo):
            if not low.is_empty:
                g = polygonal(shapely.difference(g, low))
            if not g.is_empty:
                surfaces.append((fid, g, None))
        for key, g in deck_surfaces:
            surfaces.append((str(deck_info[key]["feature_id"]), g, key))

        rail_outlines = {
            fid: shapely.to_wkb(polygonal(shapely.intersection(g, aoi)), hex=True)
            for fid, g, d in surfaces
            if d is None and fid in rail_profiles
        }
        by_cell: dict[Cell, list[tuple[str, BaseGeometry, str | None]]] = {}
        placed: dict[str, list[tuple[Cell, BaseGeometry]]] = {}
        outlines: dict[str, BaseGeometry] = {}
        for fid, geom, deck in surfaces:
            if deck is not None:
                outlines[deck] = polygonal(shapely.intersection(geom, aoi))
            for cell, piece in split_by_cells(geom, grid, LEVEL, within=aoi).items():
                by_cell.setdefault(cell, []).append((fid, piece, deck))
                placed.setdefault(fid, []).append((cell, piece))
        if not by_cell:  # a roadless AOI (Mamirauá, ADR 0097): an empty layer, as for water
            log.info("no road surfaces inside the AOI; the transport layer is empty")
            return {"transport": 0}

        rail_lines = {
            fid: shapely.intersection(rec["geometry"], halo)
            for fid, rec in rows.items()
            if rec.get("subtype") == "rail"
        }
        rails = {
            fid: shapely.to_wkb(rail_strips(ln, rows[fid], cfg), hex=True)
            for fid, ln in rail_lines.items()
        }
        ties = {
            fid: shapely.to_wkb(sleepers(ln, rows[fid], cfg), hex=True)
            for fid, ln in rail_lines.items()
        }
        crossing_points = self._crossing_points(ctx, cfg, halo)
        crossing_stats: dict[str, int] = {}
        parking_stats: dict[str, Any] = {}
        strip_fids: set[str] = set()
        parking_on = bool((cfg.get("markings") or {}).get("parking"))
        sides = street_sides(terr) if parking_on else {}
        mapped_stats: dict[str, Any] | None = None
        mapped_fids: set[str] = set()
        if parking_on and "osm_tags" in feats.outputs:  # ADR 0131: mapped tags win
            import pyarrow.parquet as pq

            t = pq.read_table(feats.dir / feats.outputs["osm_tags"]["file"]).to_pydict()
            tags_by_way = {("w", int(i)): j for i, j in zip(t["osm_id"], t["tags"], strict=True)}
            mapped_stats, mapped_fids = mapped_mod.apply(
                rows, tags_by_way, {f: width_for(r, cfg) for f, r in rows.items()}
            )
        bays: list[tuple[str, str, BaseGeometry, tuple[float, float]]] = []
        marks = self._markings(
            rows, cfg, halo, crossing_points, crossing_stats, sides, parking_stats, strip_fids,
            bays, self._stop_points(ctx, halo) if parking_on else (),
        )  # fmt: skip
        bays_out: dict[str, Any] = {}
        if parking_on:  # ADR 0134: where a parked car may stand, for the furniture stage
            dest = ws.path / "_parking_bays.parquet"  # not part of the product
            _write_bays(bays, dest)
            bays_out = {"parking_bays": {"file": dest.name, "count": len(bays)}}
        kerbs: dict[str, str] = {}
        if cfg.get("kerb"):  # ADR 0112: along paved roads of the listed classes
            kspec = cfg["kerb"]
            at_grade = [(k, g) for k, g, d in surfaces if d is None]
            kerb_classes = set(kspec["classes"])
            kerbed = {
                k
                for k, _ in at_grade
                if str(rows[k].get("class")) in kerb_classes
                and rows[k].get("subtype") in (None, "road")
                and rows[k].get("road_surface") not in UNPAVED
            }
            kerbs = {
                k: shapely.to_wkb(g, hex=True)
                for k, g in kerb_bands(at_grade, kerbed, kspec, aoi).items()
            }
        raised: dict[str, str] = {}
        if cfg.get("footpath"):  # ADR 0112: mapped, paved footpaths go up to kerb height
            fclasses = set(cfg["footpath"]["classes"])
            at_grade = [(k, g) for k, g, d in surfaces if d is None]
            lifted = {
                k
                for k, _ in at_grade
                if str(rows[k].get("class")) in fclasses
                and rows[k].get("subtype") in (None, "road")
                and rows[k].get("road_surface") not in UNPAVED
            }
            raised = {
                k: shapely.to_wkb(g, hex=True)
                for k, g in raised_edges(at_grade, lifted, aoi).items()
            }
            # a raised piece with no outer edge in a cell is still raised
            raised.update(
                {
                    k: shapely.to_wkb(shapely.MultiLineString(), hex=True)
                    for k in sorted(lifted)
                    if k not in raised
                }
            )
        # Steps on stairs: the centreline, and the whole surface where tiles cut it.
        stairs: dict[tuple[str, str | None], dict[str, Any]] = {}
        if cfg.get("stairs"):
            for fid, g, deck in surfaces:
                if str(rows[fid].get("class")) != "steps":
                    continue
                line = (deck_info[deck] if deck is not None else rows[fid])["geometry"]
                line = shapely.line_merge(line)
                if line.geom_type != "LineString":
                    continue
                n_cells = sum(
                    1 for c, ps in by_cell.items() for f, _, d in ps if (f, d) == (fid, deck)
                )
                stairs[fid, deck] = {
                    "line": shapely.to_wkb(line, hex=True),
                    "whole": shapely.to_wkb(polygonal(shapely.intersection(g, aoi)), hex=True)
                    if n_cells > 1
                    else "",
                    "width_m": width_for(rows[fid], cfg),
                }
        leaf = grid.max_level
        meshes = terrain_meshes(terr.dir, leaf)
        jobs: dict[str, dict[str, Any]] = {}
        for cell in sorted(by_cell):
            stem = f"{cell.ix}_{cell.iy}"
            cell_items = sorted(by_cell[cell], key=lambda t: (t[0], t[2] or ""))
            jobs[f"cell/{stem}"] = {
                "cfg": dict(cfg),
                "pieces": [(fid, shapely.to_wkb(g, hex=True)) for fid, g, _ in cell_items],
                "decks": {
                    str(i): {
                        "line": shapely.to_wkb(deck_info[d]["geometry"], hex=True),
                        **profiles[d].to_json(),
                        "outline": shapely.to_wkb(outlines[d], hex=True),
                    }
                    for i, (_, _, d) in enumerate(cell_items)
                    if d is not None
                },
                "rails": {fid: rails[fid] for fid, _, _ in cell_items if fid in rails},
                "sleepers": {fid: ties[fid] for fid, _, _ in cell_items if fid in ties},
                "markings": {fid: marks[fid] for fid, _, _ in cell_items if fid in marks},
                **(
                    {"kerbs": {fid: kerbs[fid] for fid, _, _ in cell_items if fid in kerbs}}
                    if kerbs
                    else {}
                ),
                **(
                    {"raised": {fid: raised[fid] for fid, _, _ in cell_items if fid in raised}}
                    if raised
                    else {}
                ),
                **(
                    {
                        "stairs": {
                            str(i): stairs[fid, d]
                            for i, (fid, _, d) in enumerate(cell_items)
                            if (fid, d) in stairs
                        }
                    }
                    if stairs
                    else {}
                ),
                "rail_profiles": {
                    fid: {"parts": rail_profiles[fid], "outline": rail_outlines.get(fid, "")}
                    for fid, _, _ in cell_items
                    if fid in rail_profiles
                },
                "dem": str(prep.dir / prep.outputs["dem"]["file"]),
                "terrain_meshes": meshes,
                "leaf_size": grid.cell_size(leaf),
                "out": str(ws.path / "_cells" / f"{stem}.npz"),
                "clearance": str(ws.path / "_cells" / f"{stem}.clearance.f32"),
            }
        results = ws.parallel_steps(jobs, transport_cell, ctx.workers)

        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        material = transport_material(None, cfg)
        structure_mat = transport_material(cfg.get("structure_roughness"), cfg)
        detail = cfg.get("detail") or {}
        rail_mat = transport_material(cfg.get("rail_roughness"), cfg)
        sleeper_mat = transport_material(cfg.get("sleeper_roughness"), cfg)
        structure_rgba = hex_rgba(cfg["structure_colour"])
        rail_rgba = hex_rgba(cfg["rail_colour"])
        sleeper_rgba = hex_rgba(cfg["sleeper_colour"])
        marking_rgba = hex_rgba(cfg["markings"].get("colour", "#e8e6df"))
        kerb_rgba = hex_rgba((cfg.get("kerb") or {}).get("colour", "#b9b6ae"))
        n_kerb_tris = 0
        n_step_tris = 0
        step_fids: set[str] = set()
        n_face_tris = 0
        n_mark_tris = 0
        deck_fids = {str(r["feature_id"]) for r in deck_rows}
        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        surface_at_point: dict[str, float] = {}
        rep_points = {
            fid: shapely.union_all([g for _, g in parts]).representative_point()
            for fid, parts in placed.items()
        }
        clearance = []
        low_by_fid: dict[str, int] = {}
        for step in sorted(jobs):
            job = jobs[step]
            cell = Cell(LEVEL, *map(int, Path(job["out"]).stem.split("_")))
            arr = np.load(job["out"])
            clearance.append(np.frombuffer(Path(job["clearance"]).read_bytes(), dtype=np.float32))
            items = []
            for i, ((fid, wkb), st) in enumerate(
                zip(job["pieces"], results[step]["pieces"], strict=True)
            ):
                xyz, tris = arr[f"xyz{i}"], arr[f"tris{i}"]
                low_by_fid[fid] = low_by_fid.get(fid, 0) + st["low"]
                if not len(tris):
                    continue
                rp = rep_points[fid]
                if fid not in surface_at_point and shapely.from_wkb(bytes.fromhex(wkb)).covers(rp):
                    z = surface_height_at(xyz, tris, np.array([rp.x]), np.array([rp.y]))[0]
                    if np.isfinite(z):
                        surface_at_point[fid] = float(z)
                row = self._row(rows[fid], cfg, fid in deck_fids, fid in rail_profiles)
                if fid in strip_fids:  # ADR 0129: a rule, not an observation
                    row["reconstruction_method"] += parking_note(rows[fid])
                surface_mat = transport_material(roughness_for(rows[fid], cfg), cfg)
                surface_uv = None
                surface_rgba = colour_for(rows[fid], cfg)
                if detail and rows[fid].get("road_surface") not in UNPAVED:
                    surface_mat = detail_material(surface_mat, detail)
                    surface_uv = detail_uv(xyz, anchor, float(detail["period_m"]))
                    surface_rgba = detail_colour(surface_rgba, detail)
                items.append(
                    FeatureMesh(row, xyz, tris, surface_rgba, uv=surface_uv, material=surface_mat)
                )
                if f"stris{i}" in arr.files and len(arr[f"stris{i}"]):
                    items.append(
                        FeatureMesh(
                            row, arr[f"sxyz{i}"], arr[f"stris{i}"], structure_rgba,
                            material=structure_mat,
                        )
                    )  # fmt: skip
                if f"sltris{i}" in arr.files and len(arr[f"sltris{i}"]):
                    items.append(
                        FeatureMesh(
                            row, arr[f"slxyz{i}"], arr[f"sltris{i}"], sleeper_rgba,
                            material=sleeper_mat,
                        )
                    )  # fmt: skip
                if f"rtris{i}" in arr.files and len(arr[f"rtris{i}"]):
                    items.append(
                        FeatureMesh(
                            row, arr[f"rxyz{i}"], arr[f"rtris{i}"], rail_rgba, material=rail_mat
                        )
                    )
                if f"ttris{i}" in arr.files and len(arr[f"ttris{i}"]):
                    n_step_tris += len(arr[f"ttris{i}"]) + len(arr[f"vtris{i}"])
                    step_fids.add(fid)
                    txyz = arr[f"txyz{i}"]
                    items.append(
                        FeatureMesh(
                            row, txyz, arr[f"ttris{i}"], surface_rgba,
                            uv=None if surface_uv is None
                            else detail_uv(txyz, anchor, float(detail["period_m"])),
                            material=surface_mat,
                        )
                    )  # fmt: skip
                    if len(arr[f"vtris{i}"]):
                        items.append(
                            FeatureMesh(
                                row, arr[f"vxyz{i}"], arr[f"vtris{i}"], colour_for(rows[fid], cfg)
                            )
                        )
                if f"mtris{i}" in arr.files and len(arr[f"mtris{i}"]):
                    n_mark_tris += len(arr[f"mtris{i}"])
                    items.append(FeatureMesh(row, arr[f"mxyz{i}"], arr[f"mtris{i}"], marking_rgba))
                if f"ftris{i}" in arr.files and len(arr[f"ftris{i}"]):
                    n_face_tris += len(arr[f"ftris{i}"])
                    items.append(
                        FeatureMesh(
                            row, arr[f"fxyz{i}"], arr[f"ftris{i}"], colour_for(rows[fid], cfg)
                        )
                    )
                if f"ktris{i}" in arr.files and len(arr[f"ktris{i}"]):
                    n_kerb_tris += len(arr[f"ktris{i}"])
                    items.append(FeatureMesh(row, arr[f"kxyz{i}"], arr[f"ktris{i}"], kerb_rgba))
            if not items:
                continue
            uri = content_uri(cell)
            box, size = surface_glb(
                ws.path / uri, items, anchor, transformer, material, "transport", PROPERTY_KEYS,
                encoding=GltfEncoding.from_config(ctx.config.get("gltf")),
            )  # fmt: skip
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
        doc = layer_tileset(LAYERS["transport"], contents, grid, anchor, tiles_version(ctx.config))
        write_json(ws.path / "tileset.json", doc)

        bridges = self._bridges(deck_rows, profiles, deck_surfaces, placed, cfg)
        companion = self._companion(
            rows, placed, rep_points, surface_at_point, cfg, grid, bridges, tunnel_m,
            frozenset(rail_profiles),
            {r: provenance.role_ids(ctx.lock, r) for r in ("dem", "dsm")},
            frozenset(strip_fids),
            (frozenset(mapped_fids), provenance.role_ids(ctx.lock, "osm_tags")),
        )  # fmt: skip
        self._write_companion(ws.path / "_companion.parquet", companion)
        d = np.concatenate(clearance) if clearance else np.zeros(0)
        kinds: dict[str, list[BaseGeometry]] = {"ground": [], "deck": []}
        for items_ in by_cell.values():
            for _, piece, deck in items_:
                kinds["ground" if deck is None else "deck"].append(piece)
        qa = self._qa(
            gdf, rows, skipped, [(f, g) for f, g, _ in surfaces], placed, companion, d, sizes,
            kinds,
        )  # fmt: skip
        qa["bridges"] = {
            "decks": len(deck_rows),
            "decks_placed": sum(1 for b in bridges.values() for _ in b["decks"]),
            "features_with_deck": len(bridges),
            "deck_length_m": round(sum(b["deck_length_m"] for b in bridges.values()), 1),
            "fallback_decks": sorted(
                k for b in bridges.values() for k in b["decks"] if profiles[k].source == "fallback"
            ),
            "under_roof": {  # decks under an open roof, by where their height comes from
                how: sorted(
                    k for b in bridges.values() for k in b["decks"] if under_roof.get(k) == how
                )
                for how in (BESIDE, FILLED, ROOFED)
            },
            "crossings": crossing_qa(
                {k: profiles[k].lowered_m for b in bridges.values() for k in b["decks"]
                 if deck_info[k]["_crossing"]}
            ),
            "max_height_m": round(max((b["deck_height_max_m"] for b in bridges.values()),
                                      default=0.0), 2),
            "tunnel_parts_skipped_m": round(sum(tunnel_m.values()), 1),
        }  # fmt: skip
        qa["summary"]["bridge_decks"] = qa["bridges"]["decks_placed"]
        qa["rail"] = {
            "segments": len(rail_profiles),
            "joins": rail_joins,
            "profile": cfg["rail"]["profile"],
            **{
                k: max((profile_stats(p)[k] for p in rail_profiles.values()), default=0.0)
                for k in ("max_grade", "max_above_ground_m")
            },
            "drape_lift_max_m": max(
                (float(r.get("rail_lift_max_m", 0.0)) for r in results.values()), default=0.0
            ),
        }
        qa["markings"] = {
            "features": len(marks),
            "area_m2": round(
                sum(shapely.from_wkb(bytes.fromhex(w)).area for w in marks.values()), 1
            ),
            "triangles": n_mark_tris,
        }
        if cfg["markings"].get("parking"):  # ADR 0129; only when on
            qa["parking_strips"] = parking_stats
            if mapped_stats is not None:
                qa["parking_strips"]["mapped_tags"] = mapped_stats
        if cfg["markings"].get("crossings"):  # ADR 0119; only when on
            qa["crossings"] = {
                "mapped": len(crossing_points),
                "by_kind": {
                    k: sum(1 for p in crossing_points if p[3] == k)
                    for k in sorted({p[3] for p in crossing_points})
                },
                "drawn": crossing_stats.get("drawn", 0),
                "roads": crossing_stats.get("roads", 0),
                "polygons": crossing_stats.get("polygons", 0),
            }
        if cfg.get("stairs"):
            qa["stairs"] = {
                "mapped": len({f for f, _ in stairs}),
                "with_steps": len(step_fids),
                "triangles": n_step_tris,
            }
        if cfg.get("kerb"):  # ADR 0112; only when on, so the default QA file is unchanged
            width = float(cfg["kerb"]["width_m"])
            area = sum(shapely.from_wkb(bytes.fromhex(w)).area for w in kerbs.values())
            qa["kerbs"] = {
                "features": len(kerbs),
                "length_m": round(area / width, 1),
                "triangles": n_kerb_tris,
            }
        if cfg.get("footpath"):  # ADR 0112; only when on
            qa["raised_footpaths"] = {
                "features": len(raised),
                "raise_m": float(cfg["footpath"]["raise_m"]),
                "face_triangles": n_face_tris,
            }
        write_json(ws.path / "transport_qa.json", qa)
        layer_box = Box.union(c.box for c in contents.values())
        log.info("transport done", **qa["summary"])
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "transport_qa.json",
            **bays_out,
            **qa["summary"],
        }

    @staticmethod
    def _stop_points(ctx: BuildContext, halo: BaseGeometry) -> list[tuple[float, float]]:
        """The mapped bus stops, which a parking strip keeps clear of; none where the
        lock has no infrastructure source."""
        entry = ctx.entry_by_role("infrastructure", required=False)
        if entry is None:
            return []
        pts = [
            (float(rec["geometry"].x), float(rec["geometry"].y))
            for rec in ov.read_records(ctx.asset_file(entry))
            if rec.get("class") == "bus_stop"
            and rec.get("geometry") is not None
            and rec["geometry"].geom_type == "Point"
            and halo.contains(rec["geometry"])
        ]
        return sorted(pts)

    @staticmethod
    def _crossing_points(
        ctx: BuildContext, cfg: Mapping[str, Any], halo: BaseGeometry
    ) -> list[tuple[str, float, float, str]]:
        """The mapped crossings to mark (ADR 0119): none unless the style sets
        ``road.markings.crossings`` and the lock has an infrastructure source."""
        if not (cfg.get("markings") or {}).get("crossings"):
            return []
        entry = ctx.entry_by_role("infrastructure", required=False)
        if entry is None:
            return []
        return crossings_mod.mapped_crossings(ov.read_records(ctx.asset_file(entry)), halo)

    @staticmethod
    def _markings(
        rows: Mapping[str, Mapping[str, Any]],
        cfg: Mapping[str, Any],
        halo: BaseGeometry,
        crossing_points: Sequence[tuple[str, float, float, str]] = (),
        crossing_stats: dict[str, int] | None = None,
        sides: Mapping[str, tuple[float, float]] | None = None,
        parking_stats: dict[str, Any] | None = None,
        strip_fids: set[str] | None = None,
        bays: list[tuple[str, str, BaseGeometry, tuple[float, float]]] | None = None,
        stops: Sequence[tuple[float, float]] = (),
    ) -> dict[str, str]:
        """WKB of each road's marking polygons (ADR 0032); roads without any are left out.
        ``sides``: the measured gutter offsets of the measured streets, for the parking
        strips (ADR 0129); ``parking_stats`` is filled with their counts."""
        spec = cfg.get("markings") or {}
        if not spec.get("by_class"):
            return {}
        lines: dict[str, BaseGeometry] = {}
        roads: list[Road] = []
        for fid in sorted(rows):
            rec = rows[fid]
            if rec.get("subtype") == "rail" or rec.get("road_surface") in UNPAVED:
                continue
            lines[fid] = robust_intersection(rec["geometry"], halo)
            ln = rec["geometry"]
            if rec.get("class") in spec["by_class"] and ln.geom_type == "LineString":
                roads.append(Road(fid, ln, width_for(rec, cfg), priority_key(rec, cfg)[0]))
        mouths, give = junction_marks(roads, spec)  # issue #31
        cross: dict[str, list[BaseGeometry]] = {}
        areas: dict[str, list[BaseGeometry]] = {}
        if crossing_points:  # ADR 0119: on the at-grade parts of marked roads only
            ground = [
                Road(r.fid, part, r.width, r.rank)
                for r in roads
                for part in at_grade_parts(rows[r.fid])
                if part.geom_type == "LineString"
            ]
            cross = crossings_mod.crossing_marks(crossing_points, ground, spec["crossings"], areas)
            if crossing_stats is not None:
                crossing_stats["drawn"] = sum(len(v) for v in areas.values())
                crossing_stats["roads"] = len(cross)
                crossing_stats["polygons"] = sum(len(v) for v in cross.values())
        clear = shapely.union_all([a for v in areas.values() for a in v]) if areas else None
        strips = TransportStage._parking_strips(
            rows, roads, cfg, mouths, sides, parking_stats, areas, bays, stops
        )
        if strip_fids is not None:
            strip_fids.update(strips)
        out = {}
        for fid, line in lines.items():
            rec = rows[fid]
            extra = [robust_intersection(g, halo) for g in give.get(fid, [])]
            reserved, strip_polys = strips.get(fid, ((0.0, 0.0), []))
            extra += [robust_intersection(g, halo) for g in strip_polys]
            g = road_markings(
                line, rec, width_for(rec, cfg), spec, mouths.get(fid), extra, reserved
            )
            # every road's lines stop at a crossing, also a neighbour's (ADR 0119)
            if clear is not None and not g.is_empty and g.intersects(clear):
                g = polygonal(shapely.difference(g, clear), min_area=0.0)
            if fid in cross:
                bars = [robust_intersection(c, halo) for c in cross[fid]]
                g = polygonal(shapely.union_all([g, *bars]), min_area=0.0)
            if not g.is_empty:
                out[fid] = shapely.to_wkb(g, hex=True)
        return out

    @staticmethod
    def _parking_strips(
        rows: Mapping[str, Mapping[str, Any]],
        roads: Sequence[Road],
        cfg: Mapping[str, Any],
        mouths: Mapping[str, BaseGeometry],
        sides: Mapping[str, tuple[float, float]] | None,
        stats: dict[str, Any] | None,
        crossings: Mapping[str, Sequence[BaseGeometry]] | None = None,
        bays: list[tuple[str, str, BaseGeometry, tuple[float, float]]] | None = None,
        stops: Sequence[tuple[float, float]] = (),
    ) -> dict[str, tuple[tuple[float, float], list[BaseGeometry]]]:
        """``road id -> ((strip width left, right), marking polygons)`` of the kerbside
        parking strips (ADR 0129): on the at-grade marked streets that were measured, by
        rule; a side without a strip has width 0. Empty unless the style has
        ``road.markings.parking``. A strip stops ``end_clear_m`` either side of a
        marked crossing on its road (``crossings``: the crossing rectangles by road id),
        ``corner_clear_m`` from the carriageway of a street that joins it (any at-grade
        road of ``rows`` whose class is not in ``corner_skip_classes``, marked or not,
        at the width the stage draws it), and ``stop_clear_m`` either way from a bus
        stop at its kerb (``stops``). ``stats`` also gets ``cleared_m``: the road
        length these two rules keep clear.

        ``stats`` gets the number of roads with strips, the road length by outcome, and
        ``lopsided_share``: of the length that would get strips (drawn plus lopsided),
        the share left without them because the two gutters are not evenly placed. It
        is None where no street was measured.

        ``bays``, when given, receives the bays of the drawn strips, for parked cars
        (ADR 0134): ``(key, road id, rectangle, facing)``."""
        spec = cfg.get("markings") or {}
        s = parking_mod.settings(spec.get("parking"))
        if s is None:
            return {}
        classes = s.get("classes") or [
            c for c, scheme in sorted(spec["by_class"].items()) if scheme != "divided"
        ]
        at_junction = parking_mod.junction_ends({r.fid: r.line for r in roads})
        skip = set(s["corner_skip_classes"])
        marked = {r.fid: r for r in roads}
        streets = [(r.fid, r.line, r.width) for r in roads]
        streets += [
            (fid, part, width_for(rec, cfg))
            for fid, rec in sorted(rows.items())
            if fid not in marked
            and rec.get("geometry") is not None
            and rec.get("subtype") in (None, "road")
            and rec.get("class") not in skip
            and rec.get("is_bridge") is not True
            and rec.get("is_tunnel") is not True
            for part in getattr(rec["geometry"], "geoms", [rec["geometry"]])
            if part.geom_type == "LineString"
        ]
        road_tree = shapely.STRtree([g for _, g, _ in streets]) if streets else None
        # an end where an unmarked street joins is a junction too
        ends_all = parking_mod.junction_ends({f"{k:08d}": g for k, (_, g, _) in enumerate(streets)})
        end_flags = {r.fid: ends_all[f"{k:08d}"] for k, r in enumerate(roads)}
        cleared = 0.0
        stop_pts = shapely.points(np.asarray(stops, dtype=np.float64).reshape(-1, 2))
        stop_tree = shapely.STRtree(stop_pts) if len(stop_pts) else None
        out: dict[str, tuple[tuple[float, float], list[BaseGeometry]]] = {}
        length: dict[str, float] = {}
        for r in roads:
            rec = rows[r.fid]
            if rec.get("is_bridge") is True or rec.get("is_tunnel") is True:
                continue
            outcome, strip, on = parking_mod.strip_plan(
                rec, r.width, (sides or {}).get(r.fid), classes, s
            )
            length[outcome] = length.get(outcome, 0.0) + float(r.line.length)
            if outcome != parking_mod.DRAWN:
                continue
            keep_out = [mouths[r.fid]] if r.fid in mouths else []
            keep_out += [
                shapely.buffer(a, float(s["end_clear_m"]), cap_style="flat", join_style="mitre")
                for a in (crossings or {}).get(r.fid, ())
            ]
            near = r.line.buffer(r.width / 2 + float(s["stop_reach_m"]))
            others = [
                (streets[int(j)][1], streets[int(j)][2])
                for j in sorted(road_tree.query(r.line, predicate="dwithin", distance=1.0))
                if streets[int(j)][0] != r.fid
            ] if road_tree is not None else []  # fmt: skip
            at_kerb = [
                (float(stop_pts[int(j)].x), float(stop_pts[int(j)].y))
                for j in sorted(stop_tree.query(near, predicate="intersects"))
            ] if stop_tree is not None else []  # fmt: skip
            clear = parking_mod.keep_clear(r.line, r.width, others, at_kerb, s, end_flags[r.fid])
            if clear is not None:
                keep_out.append(clear)
                cleared += float(shapely.intersection(r.line, clear).length)
            polys = parking_mod.strip_marks(
                r.line,
                r.width,
                strip,
                on,
                s,
                bays=rec.get("class") in s["bay_classes"],
                line_width=float(spec["line_width_m"]),
                kerb_inset=float(spec["edge_inset_m"]),
                at_junction=at_junction[r.fid],
                mouths=shapely.union_all(keep_out) if keep_out else None,
            )
            if polys:
                out[r.fid] = ((strip if on[0] else 0.0, strip if on[1] else 0.0), polys)
                if bays is not None:
                    bays += [
                        (f"{r.fid}:{key}", r.fid, rect, facing)
                        for key, rect, facing in parking_mod.strip_bays(
                            r.line,
                            r.width,
                            strip,
                            on,
                            s,
                            at_junction=at_junction[r.fid],
                            mouths=shapely.union_all(keep_out) if keep_out else None,
                            traffic_side=crs.region().traffic_side,
                        )
                    ]
        if stats is not None:
            measured = sum(v for k, v in length.items() if k != parking_mod.NOT_MEASURED)
            stats.update(
                {
                    "roads": len(out),
                    "cleared_m": round(cleared, 1),
                    "length_m": {k: round(v, 1) for k, v in sorted(length.items())},
                    "lopsided_share": round(
                        length.get(parking_mod.LOPSIDED, 0.0)
                        / max(
                            length.get(parking_mod.LOPSIDED, 0.0)
                            + length.get(parking_mod.DRAWN, 0.0),
                            1e-9,
                        ),
                        3,
                    )
                    if measured
                    else None,
                }
            )
        return out

    @staticmethod
    def _row(
        rec: Mapping[str, Any], cfg: Mapping[str, Any], deck: bool = False, rail: bool = False
    ) -> dict[str, Any]:
        def s(v: Any) -> str | None:
            return None if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)

        return {
            "feature_id": rec["feature_id"],
            "feature_type": s(rec.get("feature_type")) or "road",
            "name": s(rec.get("name")),
            "class": s(rec.get("class")),
            "source_provider": s(rec.get("source_provider")),
            "source_record_id": s(rec.get("source_record_id")),
            "lod": "n/a",
            "reconstruction_method": (
                f"rail profile from LiDAR ground (grade-limited) + {cfg['drape_offset_m']} m"
                if rail
                else f"draped on max(DEM, rendered terrain) + {cfg['drape_offset_m']} m"
                + ("; bridge deck on LiDAR DSM profile" if deck else "")
            ),
            "synthetic_appearance": 1,
            "style_profile": cfg.get("style_profile"),
        }

    @staticmethod
    def samplers(
        lines: list[BaseGeometry], prep: StageResult
    ) -> tuple[Callable[[Any, Any], Any], Callable[[Any, Any], Any]]:
        """(deck surface probe, DEM sampler) over the bounds of ``lines``, and as far past
        them as the ends of a bridge are looked at (``bridges.crossing.end_reach_m``)."""
        x0, y0, x1, y1 = (float(v) for v in shapely.total_bounds(lines))
        bounds = (x0 - PAST_END_M, y0 - PAST_END_M, x1 + PAST_END_M, y1 + PAST_END_M)
        dem = DemSampler(prep.dir / prep.outputs["dem"]["file"], bounds)
        files = surface_files(prep)
        if files:
            return DeckProbe(files, bounds), dem

        def nodsm(x: Any, y: Any) -> Any:
            return np.full(len(x), np.nan)

        return nodsm, dem

    @staticmethod
    def footprints(feats: StageResult) -> list[BaseGeometry]:
        """The mapped building outlines, for :func:`~.bridges.mark_crossings`."""
        if "buildings" not in feats.outputs:
            return []
        path = feats.dir / feats.outputs["buildings"]["file"]
        return list(gpd.read_parquet(path, columns=["geometry"]).geometry.values)

    @staticmethod
    def open_roofs(
        ctx: BuildContext, feats: StageResult, mapped: gpd.GeoDataFrame, cfg: Mapping[str, Any]
    ) -> list[BaseGeometry]:
        """Outlines of the open roofs on mapped bridges (``buildings.bridge_roof``): the
        DSM shows them, not the deck below. Also with ``mode: keep``: the deck is as low."""
        roof_cfg = ctx.config["buildings"].get("bridge_roof")
        if not roof_cfg or "buildings" not in feats.outputs:
            return []
        lines = deck_lines(
            mapped.to_dict("records"), cfg["width_by_class"], float(cfg["default_width_m"])
        )
        if not lines:
            return []
        b = gpd.read_parquet(
            feats.dir / feats.outputs["buildings"]["file"],
            columns=["feature_id", "class", "source_properties", "geometry"],
        ).sort_values("feature_id")
        b = b[b["class"].isin(OPEN_ROOFS)]
        found = open_roofs_on_decks(
            (
                (str(f), str(c), mapped_level(p), g)
                for f, c, p, g in zip(
                    b["feature_id"], b["class"], b["source_properties"], b.geometry.values,
                    strict=True,
                )
            ),
            lines,
            float(roof_cfg["min_share"]),
            float(roof_cfg["margin_m"]),
        )  # fmt: skip
        return [g for f, g in zip(b["feature_id"], b.geometry.values, strict=True) if f in found]

    @staticmethod
    def _deck_extender(
        recs: list[dict[str, Any]],
        cfg: Mapping[str, Any],
        prep: StageResult,
        roofs: Sequence[BaseGeometry] = (),
    ) -> Callable[[Mapping[str, Any], list[Part]], list[Part]]:
        """``(rec, parts) -> parts`` with deck ends moved to the abutments."""
        if not recs:
            return lambda rec, parts: parts
        dsm, dem = TransportStage.samplers([r["geometry"] for r in recs], prep)
        bcfg = cfg["bridges"]
        heights = DeckHeights(
            [
                DeckLine(p.line, width_for(r, cfg), max(p.level, 1), is_stairs(r), p.crossing)
                for r in (recs if roofs else [])
                if r.get("subtype") != "rail"
                for p in split_parts(r)
                if p.kind == DECK
            ],
            roofs, dsm, dem, bcfg, TOUCH_M,
        )  # fmt: skip

        def run(rec: Mapping[str, Any], parts: list[Part]) -> list[Part]:
            return heights.extended(rec["geometry"], parts, width_for(rec, cfg), is_stairs(rec))

        return run

    @staticmethod
    def _profiles(
        deck_rows: list[dict[str, Any]],
        cfg: Mapping[str, Any],
        prep: StageResult,
        rail_profiles: Mapping[str, list[dict[str, Any]]] | None = None,
        roofs: Sequence[BaseGeometry] = (),
    ) -> tuple[dict[str, DeckProfile], dict[str, str]]:
        """Deck profile of every bridge part, from the prepared DSM and DEM; rail decks
        follow their rail profile (ADR 0024). Second, how each of the others was found
        (:class:`DeckHeights`)."""
        if not deck_rows:
            return {}, {}
        rail_profiles = rail_profiles or {}
        dsm, dem = TransportStage.samplers([r["geometry"] for r in deck_rows], prep)
        bcfg = cfg["bridges"]
        lines = {
            r["_deck"]: DeckLine(
                r["geometry"], width_for(r, cfg), r["_level"], is_stairs(r), r["_crossing"]
            )
            for r in deck_rows
            if r["feature_id"] not in rail_profiles
        }
        heights = DeckHeights(list(lines.values()), roofs, dsm, dem, bcfg, TOUCH_M)
        out: dict[str, DeckProfile] = {}
        how: dict[str, str] = {}
        for r in deck_rows:
            k = r["_deck"]
            if k in lines:
                out[k], how[k] = heights.profile(lines[k])
            else:
                out[k] = deck_profile_from_rail(
                    r["geometry"], rail_profiles[r["feature_id"]], dem, float(bcfg["station_m"])
                )
        return out, how

    @staticmethod
    def _rail_profiles(
        recs: list[dict[str, Any]],
        cfg: Mapping[str, Any],
        halo: BaseGeometry,
        prep: StageResult,
        terrain: Callable[[Any, Any], Any],
    ) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
        """Rail profile of every rail segment (ADR 0024), over its line in the halo.

        The ground is max(DEM, rendered L3 terrain), the surface the drape keeps clear
        of (ADR 0017): a profile on the DEM alone would be lifted in places by the
        terrain, which sits up to 0.44 m above the DEM, and lose its smoothness."""
        lines = {str(r["feature_id"]): shapely.intersection(r["geometry"], halo) for r in recs}
        lines = {k: v for k, v in lines.items() if not v.is_empty}
        if not lines:
            return {}, {"joins": 0, "ends_moved": 0, "step_max_m": 0.0}
        _, dem = TransportStage.samplers(list(lines.values()), prep)

        def ground(x: Any, y: Any) -> Any:
            return np.fmax(dem(x, y), terrain(x, y))

        rows = {str(r["feature_id"]): r for r in recs}
        out = {
            fid: rail_profile(ln, width_for(rows[fid], cfg), ground, cfg["rail"]["profile"])
            for fid, ln in sorted(lines.items())
        }
        # ADR 0024 amendment: one height where segments meet
        joined, stats = join_profiles({k: v for k, v in out.items() if v}, cfg["rail"]["profile"])
        return joined, stats

    @staticmethod
    def _bridges(
        deck_rows: list[dict[str, Any]],
        profiles: Mapping[str, DeckProfile],
        deck_surfaces: list[tuple[str, BaseGeometry]],
        placed: Mapping[str, list[tuple[Cell, BaseGeometry]]],
        cfg: Mapping[str, Any],
    ) -> dict[str, dict[str, Any]]:
        """Per feature: its placed decks (key, length, max height above the DEM)."""
        kept = {k for k, _ in deck_surfaces}
        out: dict[str, dict[str, Any]] = {}
        for r in deck_rows:
            key, fid = r["_deck"], str(r["feature_id"])
            if key not in kept or fid not in placed:
                continue
            p = profiles[key]
            b = out.setdefault(
                fid,
                {
                    "decks": [],
                    "parts": [],
                    "deck_length_m": 0.0,
                    "deck_height_max_m": 0.0,
                    "sources": [],
                },
            )
            line = r["geometry"]
            half = float(line.length) / 2
            mid = line.interpolate(half)
            a = line.interpolate(max(half - 1.0, 0.0))
            c = line.interpolate(min(half + 1.0, float(line.length)))
            b["decks"].append(key)
            b["parts"].append(
                {
                    "from": round(float(r["_range"][0]), 6),
                    "to": round(float(r["_range"][1]), 6),
                    "length_m": round(float(line.length), 2),
                    "height_max_m": round(p.max_height_m, 2),
                    "mid": [
                        round(mid.x, 2),
                        round(mid.y, 2),
                        round(float(np.interp(half, p.stations, p.z)), 2),
                    ],
                    "bearing_deg": round(
                        float(np.degrees(np.arctan2(c.x - a.x, c.y - a.y)) % 360), 1
                    ),
                    "source": p.source,
                    "grade_clipped_share": p.grade_clipped_share,
                    "end_step_m": list(p.end_step_m),
                    "extended_m": list(r["_extended"]),
                }
            )
            b["deck_length_m"] += float(r["geometry"].length)
            b["deck_height_max_m"] = max(b["deck_height_max_m"], p.max_height_m)
            b["sources"].append(p.source)
        return out

    @staticmethod
    def _companion(
        rows: Mapping[str, Mapping[str, Any]],
        placed: Mapping[str, list[tuple[Cell, BaseGeometry]]],
        rep_points: Mapping[str, Any],
        surface_at_point: Mapping[str, float],
        cfg: Mapping[str, Any],
        grid: Any,
        bridges: Mapping[str, Mapping[str, Any]] | None = None,
        tunnel_m: Mapping[str, float] | None = None,
        rail_fids: frozenset[str] = frozenset(),
        sources: Mapping[str, list[str]] | None = None,
        strip_fids: frozenset[str] = frozenset(),
        mapped: tuple[frozenset[str], list[str]] = (frozenset(), []),
    ) -> list[dict[str, Any]]:
        bridges = bridges or {}
        sources = sources or {}
        tunnel_m = tunnel_m or {}
        bcfg = cfg.get("bridges", {})
        out = []
        for fid in sorted(placed):
            rec = rows[fid]
            br = bridges.get(fid)
            parts = placed[fid]
            geom = shapely.union_all([g for _, g in parts])
            z = surface_at_point.get(fid)
            base = TransportStage._row(rec, cfg, br is not None, fid in rail_fids)
            if fid in strip_fids:  # ADR 0129: a rule, not an observation
                base["reconstruction_method"] += parking_note(rec)
            out.append(
                {
                    **base,
                    "geometry": geom,
                    "tile_ids": sorted({grid.tile_id(c) for c, _ in parts}),
                    "surface_elev_at_point_m": None if z is None else round(z, 3),
                    "vertical_datum": crs.region().vertical_crs,
                    "source_release": rec.get("source_release"),
                    "source_properties": rec.get("source_properties"),
                    # draped on the DEM; a bridge deck also follows the DSM (provenance)
                    "licence_refs": provenance.refs(
                        rec.get("licence_refs"),
                        sources.get("dem"),
                        sources.get("dsm") if br is not None else None,
                        # ADR 0131: lanes or parking read from OpenStreetMap tags
                        mapped[1] if fid in mapped[0] else None,
                    ),
                    "reconstruction_params": json.dumps(
                        {
                            "width_m": width_for(rec, cfg),
                            "drape_offset_m": cfg["drape_offset_m"],
                            "segment_m": cfg["segment_m"],
                            "steiner_m": cfg["steiner_m"],
                            **({"bridges": dict(bcfg)} if br is not None else {}),
                        },
                        sort_keys=True,
                    ),
                    "algorithm_version": TransportStage.algorithm_version,
                    "style_choices": json.dumps(
                        {
                            "surface_colour": "#{:02x}{:02x}{:02x}".format(
                                *colour_for(rec, cfg)[:3]
                            ),
                            "width_m": width_for(rec, cfg),
                        },
                        sort_keys=True,
                    ),
                    "fallback_reason": "",
                    "subtype": rec.get("subtype"),
                    "road_surface": rec.get("road_surface"),
                    "width_m": width_for(rec, cfg),
                    "area_m2": round(float(geom.area), 3),
                    "structure": "bridge" if br is not None else "",
                    "deck_length_m": round(br["deck_length_m"], 2) if br else None,
                    "deck_height_max_m": round(br["deck_height_max_m"], 2) if br else None,
                    "deck_profile_source": ",".join(sorted(set(br["sources"]))) if br else None,
                    "deck_parts": json.dumps(br["parts"], sort_keys=True) if br else None,
                    "tunnel_skipped_m": round(tunnel_m[fid], 2) if fid in tunnel_m else None,
                }
            )
        return out

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")

    @staticmethod
    def _qa(
        gdf: Any,
        rows: Mapping[str, Any],
        skipped: Mapping[str, str],
        surfaces: list[tuple[str, BaseGeometry]],
        placed: Mapping[str, list[tuple[Cell, BaseGeometry]]],
        companion: list[dict[str, Any]],
        d: Any,
        sizes: Mapping[str, int],
        kinds: Mapping[str, list[BaseGeometry]] | None = None,
    ) -> dict[str, Any]:
        """``overlap_rel`` is measured within ground parts and within decks (a deck over
        a road it crosses is intended); ``deck_over_ground_m2`` reports that area."""
        pieces = [g for parts in placed.values() for _, g in parts]
        kinds = kinds or {"ground": pieces, "deck": []}
        area_sum = float(sum(g.area for g in pieces))

        def overlap(ps: list[BaseGeometry]) -> tuple[float, float]:
            tot = float(sum(g.area for g in ps))
            return tot, float(shapely.union_all(ps).area) if ps else 0.0

        gs, gu = overlap(kinds["ground"])
        ds, du = overlap(kinds["deck"])
        area_union = gu + du
        deck_over = (
            float(shapely.intersection(shapely.union_all(kinds["ground"]),
                                       shapely.union_all(kinds["deck"])).area)
            if kinds["deck"] and kinds["ground"] else 0.0
        )  # fmt: skip
        reasons: dict[str, int] = {}
        for r in skipped.values():
            reasons[r] = reasons.get(r, 0) + 1
        named = sum(1 for c in companion if c["name"])
        n = len(d)
        summary = {
            "roads": len(companion),
            "named": named,
            "area_m2": round(area_sum, 1),
            "overlap_rel": (round((gs + ds - area_union) / area_union, 8) if area_union else 0.0),
            "deck_over_ground_m2": round(deck_over, 1),
            "clearance_min_m": round(float(d.min()), 4) if n else None,
            "clearance_p01_m": round(float(np.percentile(d, 1)), 4) if n else None,
            "clearance_low_share": round(float((d < CLEARANCE_MIN_M).sum() / n), 6) if n else None,
        }
        return {
            "summary": summary,
            "segments": len(gdf),
            "draped_segments": len(rows),
            "skipped": dict(sorted(reasons.items())),
            "skipped_ids": dict(sorted(skipped.items())),
            "absorbed_by_overlap": sorted(set(rows) - {k for k, _ in surfaces}),
            "outside_aoi": sorted({k for k, _ in surfaces} - set(placed)),
            "pieces": len(pieces),
            "clearance_samples": n,
            "clearance_below_m": CLEARANCE_MIN_M,
            "tiles": len(sizes),
            "glb_bytes_max": max(sizes.values()) if sizes else 0,
            "glb_bytes_total": sum(sizes.values()),
        }
