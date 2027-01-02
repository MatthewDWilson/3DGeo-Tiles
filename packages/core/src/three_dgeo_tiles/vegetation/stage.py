# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``vegetation`` stage (plan §6.8): trees and canopy patches at L3, and by default
mid-level canopy surfaces at L1 and L2 (ADR 0049).

1. Vegetation points (classes 3-5) are extracted per LAZ tile (resumable steps).
2. Per L2 cell, with a margin for context (resumable steps): height above ground from
   the DEM, a 0.5 m CHM (max per cell), Gaussian smoothing (sigma 1 cell), tree tops
   with a height-dependent window, watershed crowns where the CHM is above 2 m.
   Crowns of at least 4 m² are trees; other vegetation regions of at least 10 m² are
   canopy patches. A tree belongs to the L3 cell containing its trunk, and is kept
   only if the trunk lies in the AOI (§5.2). Patches are clipped to the AOI and cut
   along L3 cells.
3. Each tree gets a code-generated archetype and colours chosen with the §5.10
   deterministic seed, is placed on the rendered terrain, and becomes one feature
   (``_FEATURE_ID_0``) in its L3 tile's merged mesh.
4. With ``vegetation.mid_canopy.enabled`` (the default), each L2 cell job also returns
   canopy blocks (``block_res_m``); per L1 and L2 tile they become one canopy
   height-field surface, and the layer refines REPLACE with the configured level
   errors, so the L3 trees and patches replace it. With it off, the layer is L3-only
   ADD (``tiles.tileset.LAYERS``).
"""

from __future__ import annotations

import base64
import dataclasses
import hashlib
import json
import math
from collections import Counter
from collections.abc import Container, Mapping, Sequence
from functools import lru_cache
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pdal
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio.features
import shapely
import shapely.geometry
from affine import Affine
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance
from three_dgeo_tiles.buildings.roofer import laz_bounds
from three_dgeo_tiles.context.lookup import labels_at
from three_dgeo_tiles.crs import vertical_transformer
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.gltf.writer import GltfEncoding, MaterialSpec, TextureSpec
from three_dgeo_tiles.landcover import reader as land_reader
from three_dgeo_tiles.landcover.mapping import PROPERTIES as LAND_PROPERTIES
from three_dgeo_tiles.layout import (
    apply_street_widths,
    off_street,
    street_surfaces,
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
from three_dgeo_tiles.prepare.lidar import survey_has_classes
from three_dgeo_tiles.style import pick_colour
from three_dgeo_tiles.surfaces import (
    DemSampler,
    FeatureMesh,
    TerrainSampler,
    hex_rgba,
    interior_samples,
    polygonal,
    split_by_cells,
    surface_glb,
)
from three_dgeo_tiles.terrain.stage import anchor_for
from three_dgeo_tiles.textures import foliage
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.grid import Cell
from three_dgeo_tiles.tiles.tileset import (
    LAYERS,
    LayerSpec,
    TileContent,
    content_uri,
    layer_tileset,
    tiles_version,
    write_json,
)
from three_dgeo_tiles.transport.stage import terrain_meshes
from three_dgeo_tiles.vegetation import archetypes as arch
from three_dgeo_tiles.vegetation import contexts as vcx
from three_dgeo_tiles.vegetation import leaf_habit, mid_tints, phenology, recorded, taxa
from three_dgeo_tiles.vegetation import mixes as mixes_mod
from three_dgeo_tiles.vegetation import ranges as ranges_mod
from three_dgeo_tiles.vegetation import season as season_mod
from three_dgeo_tiles.vegetation.chm import (
    CROWN_MASK_M,
    Raster,
    build_chm,
    canopy_patches,
    crowns,
    fill_crowns,
    shrub_points,
    smooth,
    smooth_outline,
    tree_tops,
)
from three_dgeo_tiles.vegetation.midcanopy import Mosaic, cell_blocks, surface
from three_dgeo_tiles.vegetation.model_fields import model_record, models_manifest

log = get_logger(__name__)
FloatArray = npt.NDArray[np.float64]

BATCH_LEVEL = 2
CONFIDENCE = 0.8  # LiDAR-derived height (§6.5 lidar_percentile)

PROPERTY_KEYS = (
    "feature_id",
    "feature_type",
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
    # ADR 0150 part 2: the tree's model and where its species came from (trees only)
    "species_source",
    "model_name",
    "model_version",
)
#: ADR 0150 part 2: the fields a tree's detail model sets, null in the companion where a
#: tree has no model. The tile tables carry name and version ("" without a model); the
#: digest is only in the companion and the manifest's ``models`` list (ADR 0150 note).
MODEL_FIELDS = ("model_name", "model_version", "model_sha256")


FALLBACK_REASON = (
    "no LiDAR vegetation classes in the AOI: class 1 above ground, away from buildings"
)


def drop_seam_duplicates(results: dict[Any, dict[str, Any]], lidar_source: str) -> int:
    """Drop trees whose ID another cell already gave (in step order), in place; returns
    how many. Cells segment their own windows, so one cell can keep a crown as a
    watershed tree while its neighbour fills the same crown from the lattice (ADR 0100),
    and two trees on raster centres 0.5 m apart across the seam round to one ID."""
    seen: set[str] = set()
    dropped = 0
    for step in sorted(results):
        kept = []
        for t in results[step]["trees"]:
            fid = tree_id(lidar_source, t.get("peak_x", t["x"]), t.get("peak_y", t["y"]))
            if fid in seen:
                dropped += 1
                continue
            seen.add(fid)
            kept.append(t)
        results[step]["trees"] = kept
    return dropped


def tree_id(lidar_source: str, x: float, y: float) -> str:
    """§5.5: ``tree:<lidar source id>:<E>_<N>`` with E and N rounded to 0.5 m."""
    return f"tree:{lidar_source}:{round(x * 2) / 2:.1f}_{round(y * 2) / 2:.1f}"


def vegetation_points(job: dict[str, Any]) -> dict[str, Any]:
    """Vegetation-class points of one LAZ tile within ``bounds`` (worker), as .npy."""
    x0, y0, x1, y1 = job["bounds"]
    fb = job.get("fallback")
    if fb:  # plan §6.8 step 1: class 1 above ``hag_min_m``, away from the footprints
        limits = f"Classification[{fb['from_class']}:{fb['from_class']}],"
        limits += f"HeightAboveGround({fb['hag_min_m']}:]"
        classes = [int(fb["from_class"])]
    else:
        lo, hi = min(job["classes"]), max(job["classes"])
        limits, classes = f"Classification[{lo}:{hi}]", list(job["classes"])
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": job["laz"]},
                {"type": "filters.range", "limits": limits},
                {"type": "filters.crop", "bounds": f"([{x0},{x1}],[{y0},{y1}])"},
            ]
        )
    )
    n = pipe.execute()
    a = pipe.arrays[0] if n else None
    if a is not None and len(a):
        keep = np.isin(a["Classification"], classes)
        xyz = np.column_stack([a["X"], a["Y"], a["Z"]])[keep].astype(np.float64)
        if fb and fb.get("suspended") and len(xyz):
            sp = fb["suspended"]
            hag = np.asarray(a["HeightAboveGround"], dtype=np.float64)[keep]
            xyz = xyz[
                ~suspended_points(
                    xyz[:, 0],
                    xyz[:, 1],
                    hag,
                    float(fb["hag_min_m"]),
                    sp["gap_m"],
                    sp["cell_m"],
                    int(sp["max_neighbours"]),
                )
            ]
        if fb and len(xyz):
            xyz = xyz[~_near_footprints(xyz, fb)]
        if fb and fb.get("ndvi") and len(xyz):
            xyz = xyz[_green(xyz, fb["ndvi"], float(fb["ndvi_min"]))]
    else:
        xyz = np.zeros((0, 3))
    out = Path(job["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.save(out, xyz)
    return {"points": len(xyz)}


def suspended_points(
    x: npt.NDArray[np.float64],
    y: npt.NDArray[np.float64],
    hag: npt.NDArray[np.float64],
    hag_min: float,
    gap_m: float,
    cell_m: float,
    max_neighbours: int,
) -> npt.NDArray[np.bool_]:
    """Points that hang in the air: wires, bridge decks over a sunken road (ADR 0068).

    In each ``cell_m`` column, the points above the highest vertical gap of more than
    ``gap_m`` (counted up from ``hag_min``) are *suspended*. A tree crown is suspended
    too where its trunk returns nothing, but it is dense; so a suspended point is
    dropped only if the 3 x 3 cells around it hold fewer than ``max_neighbours``
    suspended points. A wire over a tree no longer lifts the tree's height.
    """
    from scipy import ndimage

    n = len(hag)
    out = np.zeros(n, dtype=bool)
    if n == 0:
        return out
    col = np.floor((x - x.min()) / cell_m).astype(np.int64)
    row = np.floor((y - y.min()) / cell_m).astype(np.int64)
    width = int(col.max()) + 1
    key = row * width + col
    order = np.lexsort((hag, key))
    k, h = key[order], hag[order]
    first = np.r_[True, k[1:] != k[:-1]]
    below = np.where(first, hag_min, np.r_[hag_min, h[:-1]])
    pos = np.arange(n)
    gap_pos = np.where(h - below > gap_m, pos, -1)
    starts = np.flatnonzero(first)
    last_gap = np.maximum.reduceat(gap_pos, starts)
    group = np.cumsum(first) - 1
    sus_sorted = (last_gap[group] >= 0) & (pos >= last_gap[group])
    sus = np.empty(n, dtype=bool)
    sus[order] = sus_sorted
    counts = np.zeros((int(row.max()) + 1, width))
    np.add.at(counts, (row[sus], col[sus]), 1.0)
    near = ndimage.uniform_filter(counts, 3, mode="constant") * 9.0
    out = np.asarray(sus & (near[row, col] < max_neighbours - 0.5), dtype=bool)
    return out


def _near_footprints(xyz: npt.NDArray[np.float64], fb: dict[str, Any]) -> npt.NDArray[np.bool_]:
    """Points within ``fb["extra_buffer_m"]`` of the prepared (already buffered) footprints."""
    box = (
        float(xyz[:, 0].min()),
        float(xyz[:, 1].min()),
        float(xyz[:, 0].max()),
        float(xyz[:, 1].max()),
    )
    fp = gpd.read_file(fb["footprints"], bbox=box)
    if fp.empty:
        return np.zeros(len(xyz), dtype=bool)
    near = shapely.union_all(fp.geometry.buffer(float(fb["extra_buffer_m"])).values)
    shapely.prepare(near)
    return np.asarray(shapely.contains_xy(near, xyz[:, 0], xyz[:, 1]), dtype=bool)


def _green(xyz: npt.NDArray[np.float64], ndvi_path: str, ndvi_min: float) -> npt.NDArray[np.bool_]:
    """Points whose NDVI cell is at least ``ndvi_min`` (outside the raster: not green).
    In a desert, class 1 above ground is also shade sails, carports, poles and wires;
    the imagery's near-infrared tells them from plants (ADR 0065)."""
    import rasterio

    with rasterio.open(ndvi_path) as r:
        ndvi = r.read(1)
        t = r.transform
    col = np.floor((xyz[:, 0] - t.c) / t.a).astype(np.int64)
    row = np.floor((xyz[:, 1] - t.f) / t.e).astype(np.int64)
    ok = (col >= 0) & (col < ndvi.shape[1]) & (row >= 0) & (row < ndvi.shape[0])
    out = np.zeros(len(xyz), dtype=bool)
    v = ndvi[row[ok], col[ok]]
    out[ok] = np.isfinite(v) & (v >= ndvi_min)
    return out


def _hollow_crowns(
    trees: list[Any],
    tops: Any,
    labels: npt.NDArray[np.int64],
    hag: npt.NDArray[np.float64],
    x0: float,
    y1: float,
    res: float,
    min_relative_fill: float | None,
) -> set[tuple[int, int]]:
    """Peaks whose crown is hollow: poles, masts and lamp posts (ADR 0068).

    The fill of a crown is its points above half the tree's height per m² of crown. A
    tree crown is full of returns; a pole leaves a few on its shaft and top. A peak is
    hollow if its fill is below ``min_relative_fill`` times the median fill of the
    window's peaks (so it adapts to the survey's density). None: keep every peak.
    """
    if not min_relative_fill or not trees or not len(hag):
        return set()
    col = np.floor((hag[:, 0] - x0) / res).astype(np.int64)
    row = np.floor((y1 - hag[:, 1]) / res).astype(np.int64)
    ok = (col >= 0) & (col < labels.shape[1]) & (row >= 0) & (row < labels.shape[0])
    lab = np.zeros(len(hag), dtype=np.int64)
    lab[ok] = labels[row[ok], col[ok]]
    label_of = {(int(r), int(c)): k + 1 for k, (r, c) in enumerate(tops)}
    fills = {}
    for t in trees:
        k = label_of[(t.row, t.col)]
        upper = np.count_nonzero((lab == k) & (hag[:, 2] > 0.5 * t.height))
        fills[(t.row, t.col)] = upper / max(t.crown_area, 1e-6)
    median = float(np.median(list(fills.values())))
    return {rc for rc, f in fills.items() if f < min_relative_fill * median}


def vegetation_mode(histogram: dict[str, int], cfg: dict[str, Any]) -> str:
    """``classes`` if any of the vegetation classes is in the AOI, else ``fallback``
    (plan §6.8 step 1; 3DEP Tucson has none, ADR 0065)."""
    present = survey_has_classes(histogram, cfg["classes"])
    return "classes" if present or not cfg.get("fallback") else "fallback"


#: The closed-canopy code's version (ADR 0099), in the stage fingerprint when it is on.
CLOSED_CANOPY_ALGORITHM = "3"
#: The crown-fill code's version (ADR 0100), in the stage fingerprint when it is on.
CROWN_FILL_ALGORITHM = "5"  # 4: full-cell, decorrelated lattice jitter; 5: radius
#   spread, none under survey LiDAR, filled trees labelled "rule:" (amendment, 2027-01-01)
#: ADR 0106: smoothed patch outlines (``vegetation.patch_smooth_m``); in the fingerprint
#: only where the setting is on.
PATCH_SMOOTH_ALGORITHM = "1"
#: ADR 0107: patches drawn as instanced shrubs in the near tiles; in the fingerprint only
#: where ``vegetation.instancing.patch_shrubs`` is set.
PATCH_SHRUBS_ALGORITHM = "4"  # 2: low-poly twins by default; 3: also at mid range; 4: jitter
#: Closed canopy colour (ADR 0099): one palette colour per cell of this size, and the
#: lowest vertex of a patch shaded to this share of its colour.
CANOPY_COLOUR_CELL_M = 6.0
CANOPY_LOW_SHADE = 0.7


def canopy_vertex_colours(
    xyz: npt.NDArray[np.float64], palette: Sequence[Mapping[str, Any]], seed: int
) -> npt.NDArray[np.uint8]:
    """Per-vertex RGBA for a closed-canopy patch (ADR 0099): crown-palette colours at the
    corners of ``CANOPY_COLOUR_CELL_M`` cells, drawn by weight from a hash of the corner
    and ``seed`` and blended bilinearly,
    darkened towards ``CANOPY_LOW_SHADE`` where the surface lies low in the patch."""
    cols = np.array([hex_rgba(c["colour"]) for c in palette], dtype=np.float64)
    w = np.array([float(c["weight"]) for c in palette])
    cw = np.cumsum(w) / w.sum()

    def corner(ix: npt.NDArray[np.int64], iy: npt.NDArray[np.int64]) -> npt.NDArray[np.float64]:
        h = (ix * 73856093) ^ (iy * 19349663) ^ seed
        u = ((h * 2654435761) % 2**32) / 2**32
        return cols[np.minimum(np.searchsorted(cw, u), len(cols) - 1)]

    # Colours at the cell corners, blended bilinearly, so the cells don't show as tiles.
    g = xyz[:, :2] / CANOPY_COLOUR_CELL_M
    i = np.floor(g).astype(np.int64)
    f = (g - i)[:, :, None]
    ix, iy = i[:, 0], i[:, 1]
    rgba = (
        corner(ix, iy) * (1 - f[:, 0]) * (1 - f[:, 1])
        + corner(ix + 1, iy) * f[:, 0] * (1 - f[:, 1])
        + corner(ix, iy + 1) * (1 - f[:, 0]) * f[:, 1]
        + corner(ix + 1, iy + 1) * f[:, 0] * f[:, 1]
    )
    z = xyz[:, 2]
    span = float(z.max() - z.min()) if len(z) else 0.0
    lift = (z - z.min()) / span if span > 0 else np.ones(len(z))
    rgba[:, :3] *= (CANOPY_LOW_SHADE + (1 - CANOPY_LOW_SHADE) * lift)[:, None]
    return np.clip(np.rint(rgba), 0, 255).astype(np.uint8)


def closed_canopy_split(trees: list[Any], closed: Mapping[str, Any]) -> tuple[list[Any], int]:
    """Closed canopy (ADR 0099): the trees of at least ``emergent_min_m`` stay trees;
    the rest join the canopy surface. Returns the kept trees and how many merged."""
    if not closed:
        return trees, 0
    m = float(closed.get("emergent_min_m", 0.0))
    kept = [t for t in trees if t.height >= m]
    return kept, len(trees) - len(kept)


def vegetation_cell(job: dict[str, Any]) -> dict[str, Any]:
    """One L2 cell (worker): CHM, trees and patches owned by the cell."""
    cx0, cy0, cx1, cy1 = job["cell"]
    m = float(job["margin_m"])
    res = float(job["res"])
    wx0, wy0, wx1, wy1 = cx0 - m, cy0 - m, cx1 + m, cy1 + m
    parts = []
    for path, (bx0, by0, bx1, by1) in job["points"]:
        if bx1 < wx0 or bx0 > wx1 or by1 < wy0 or by0 > wy1:
            continue
        p = np.load(path)
        sel = (p[:, 0] >= wx0) & (p[:, 0] < wx1) & (p[:, 1] >= wy0) & (p[:, 1] < wy1)
        parts.append(p[sel])
    pts = np.concatenate(parts) if parts else np.zeros((0, 3))
    dem = DemSampler(job["dem"], (wx0, wy0, wx1, wy1))
    hag = pts.copy()
    if len(pts):
        hag[:, 2] = pts[:, 2] - dem(pts[:, 0], pts[:, 1])
    width = round((wx1 - wx0) / res)
    height = round((wy1 - wy0) / res)
    raw = build_chm(hag, wx0, wy1, width, height, res)
    sm = smooth(raw)
    tops = tree_tops(sm)
    trees, labels = crowns(raw, sm, tops)
    if job.get("crown_fill"):  # ADR 0100: closed forest from a smooth canopy raster
        cf = job["crown_fill"]
        trees = fill_crowns(
            trees,
            labels,
            raw,
            sm,
            float(cf["radius_per_m"]),
            float(cf.get("spacing_m", 8.0)),
            radius_spread=float(cf.get("radius_spread", 0.0)),
            observed=shapely.from_wkb(bytes.fromhex(job["observed"]))
            if job.get("observed")
            else None,
        )
    hollow = _hollow_crowns(trees, tops, labels, hag, wx0, wy1, res, job.get("min_relative_fill"))

    aoi = shapely.from_wkb(bytes.fromhex(job["aoi"]))
    core = shapely.box(cx0, cy0, cx1, cy1)
    shapely.prepare(aoi)
    terrain = TerrainSampler(job["terrain_meshes"], job["leaf_size"])
    sink = float(job["trunk_sink_m"])
    streets = shapely.from_wkb(bytes.fromhex(job["streets"])) if job.get("streets") else None
    max_move = float(job.get("max_move_m", 0.0))
    # Never inside a building polygon (#39): the footprints can be newer than the LiDAR.
    blds = shapely.from_wkb(bytes.fromhex(job["buildings"])) if job.get("buildings") else None
    if blds is not None:
        shapely.prepare(blds)
    moved = dropped = in_building = poles = 0
    out_trees = []
    tree_labels = np.zeros(len(tops) + 1, dtype=bool)
    # Closed canopy (ADR 0099): only emergents are trees, standing in a canopy surface
    # whose relief follows the CHM; low patches are dropped.
    closed = job.get("closed_canopy") or {}
    trees, merged = closed_canopy_split(trees, closed)
    for t in trees:
        tree_labels[labels[t.row, t.col]] = True
        if not (cx0 <= t.x < cx1 and cy0 <= t.y < cy1) or not shapely.contains_xy(aoi, t.x, t.y):
            continue
        if (t.row, t.col) in hollow:
            poles += 1  # a pole or a mast, not a crown (ADR 0068)
            continue
        # Trunks never stand on a public street (ADR 0035); the ID stays on the peak.
        x, y = t.x, t.y
        if streets is not None:
            spot = off_street(t.x, t.y, streets, max_move)
            if spot is None:
                dropped += 1
                continue
            x, y, d = spot
            moved += d > 0
        if blds is not None and (
            shapely.contains_xy(blds, x, y) or shapely.contains_xy(blds, t.x, t.y)
        ):
            in_building += 1
            continue
        ground = float(dem(np.array([x]), np.array([y]))[0])
        terr = float(terrain(np.array([x]), np.array([y]))[0])
        base = (min(ground, terr) if np.isfinite(terr) else ground) - sink
        out_trees.append(
            {
                "peak_x": t.x,
                "peak_y": t.y,
                "x": x,
                "y": y,
                "height": round(t.height, 3),
                "crown_area": round(t.crown_area, 3),
                "crown_radius": round(t.crown_radius, 3),
                **({"filled": True} if t.filled else {}),
                "ground": round(ground, 3),
                "base": round(base, 3),
                "top": round(ground + t.height, 3),
            }
        )
    # In closed canopy the surface also runs under the emergents, so no ground shows
    # between their crowns.
    in_tree = tree_labels[labels] if not closed else np.zeros(labels.shape, dtype=bool)
    patches = []
    relief_res = float(job.get("relief_res_m") or 0.0)
    relief_chm = (
        Raster(ndimage.gaussian_filter(sm.z, relief_res / (2 * res)), sm.x0, sm.y1, res)
        if relief_res
        else None
    )
    region = polygonal(shapely.intersection(core, aoi))
    if blds is not None:
        region = polygonal(shapely.difference(region, blds))
    patch_min = float(closed.get("patch_min_m", 0.0))
    smooth_m = float(job.get("patch_smooth_m") or 0.0)
    for p in canopy_patches(raw, sm, in_tree):
        if p.height < patch_min:
            continue
        outline = smooth_outline(p.polygon, smooth_m) if smooth_m else p.polygon  # ADR 0106
        clipped = polygonal(shapely.intersection(outline, region))
        if clipped.is_empty:
            continue
        samples = interior_samples(clipped, 1.0)
        bnd = shapely.get_coordinates(shapely.segmentize(clipped.boundary, 1.0))
        xy = np.vstack([samples, bnd]) if len(samples) else bnd
        t_z = terrain(xy[:, 0], xy[:, 1])
        d_z = dem(xy[:, 0], xy[:, 1])
        ground = float(np.median(d_z))
        low = float(np.nanmin(np.fmin(t_z, d_z)))
        patches.append(
            {
                "wkb": shapely.to_wkb(clipped, hex=True),
                "height": round(p.height, 3),
                "ground": round(ground, 3),
                "base": round(low - sink, 3),
                "top": round(ground + p.height, 3),
                **({"smooth_m": smooth_m} if smooth_m else {}),
                **(
                    {"relief": relief_grid(clipped, relief_chm, dem, relief_res)}
                    if relief_res
                    else {}
                ),
            }
        )
    mid = {}
    block = float(job.get("mid_block_m") or 0.0)
    if block:  # mid-level canopy surfaces (#52, ADR 0049)
        f = round(block / res)
        nr, nc = round((cy1 - cy0) / res), round((cx1 - cx0) / res)
        bh, bw = nr // f, nc // f
        bx = cx0 + (np.arange(bw) + 0.5) * block
        by = cy1 - (np.arange(bh) + 0.5) * block
        gx, gy = np.meshgrid(bx, by)
        keep = shapely.contains_xy(aoi, gx, gy)
        if blds is not None:
            keep &= ~shapely.contains_xy(blds, gx, gy)
        mid = cell_blocks(
            sm.z,
            (round(m / res), round(m / res), bh * f, bw * f),
            res,
            block,
            float(job["mid_min_height_m"]),
            keep,
            dem(gx.ravel(), gy.ravel()).reshape(gx.shape),
        )
    return {
        "mid": mid,
        "points": len(pts),
        "tops": len(tops),
        "crowns_too_small": len(tops) - len(trees),
        "chm_cells_over_2m": int((sm.z > 2).sum()),
        "trees": out_trees,
        "patches": patches,
        "off_street": {"moved": moved, "dropped": dropped},
        "in_building": in_building,
        "hollow_dropped": poles,
        "merged_into_canopy": merged,
    }


def relief_grid(patch: BaseGeometry, chm: Any, dem: Any, res_m: float) -> dict[str, Any]:
    """Ground and smoothed canopy height on a ``res_m`` grid over ``patch`` (#52).

    Cell centres; the ground from the DEM (float32), the canopy height from the CHM
    (float16, at least 2 m), both base64 so the step result stays JSON."""
    x0, y0, x1, y1 = patch.bounds
    x0, y1 = np.floor(x0 / res_m) * res_m - res_m, np.ceil(y1 / res_m) * res_m + res_m
    w = int(np.ceil((x1 - x0) / res_m)) + 2
    h = int(np.ceil((y1 - y0) / res_m)) + 2
    xs = x0 + (np.arange(w) + 0.5) * res_m
    ys = y1 - (np.arange(h) + 0.5) * res_m
    gx, gy = np.meshgrid(xs, ys)
    col = np.clip(((gx - chm.x0) / chm.res).astype(np.int64), 0, chm.z.shape[1] - 1)
    row = np.clip(((chm.y1 - gy) / chm.res).astype(np.int64), 0, chm.z.shape[0] - 1)
    hgt = np.maximum(chm.z[row, col], CROWN_MASK_M)
    ground = np.asarray(dem(gx.ravel(), gy.ravel()), dtype=np.float32).reshape(h, w)
    return {
        "x0": float(x0),
        "y1": float(y1),
        "res": res_m,
        "w": w,
        "h": h,
        "ground": base64.b64encode(np.ascontiguousarray(ground, "<f4").tobytes()).decode(),
        "chm": base64.b64encode(np.ascontiguousarray(hgt, "<f2").tobytes()).decode(),
    }


def relief_sampler(relief: Mapping[str, Any] | None) -> Any:
    """``xy -> (ground, canopy height)`` by bilinear interpolation, or None (flat)."""
    if not relief:
        return None
    w, h, r = int(relief["w"]), int(relief["h"]), float(relief["res"])
    ground = np.frombuffer(base64.b64decode(relief["ground"]), "<f4").reshape(h, w)
    hgt = np.frombuffer(base64.b64decode(relief["chm"]), "<f2").astype(np.float64).reshape(h, w)

    def sample(xy: npt.NDArray[np.float64]) -> tuple[Any, Any]:
        fx = np.clip((xy[:, 0] - relief["x0"]) / r - 0.5, 0, w - 1.000001)
        fy = np.clip((relief["y1"] - xy[:, 1]) / r - 0.5, 0, h - 1.000001)
        c0, r0 = fx.astype(np.int64), fy.astype(np.int64)
        tx, ty = fx - c0, fy - r0

        def bil(a: Any) -> Any:
            return (
                a[r0, c0] * (1 - tx) * (1 - ty)
                + a[r0, c0 + 1] * tx * (1 - ty)
                + a[r0 + 1, c0] * (1 - tx) * ty
                + a[r0 + 1, c0 + 1] * tx * ty
            )

        return bil(ground.astype(np.float64)), bil(hgt)

    return sample


def is_mangrove(source_properties: str | None) -> bool:
    """A land polygon mapped as mangrove (OSM ``wetland=mangrove``, as in LINZ's
    mangrove layer imported into OSM)."""
    if not source_properties:
        return False
    try:
        tags = json.loads(source_properties).get("source_tags") or {}
    except (ValueError, AttributeError):
        return False
    return tags.get("wetland") == "mangrove" or tags.get("natural") == "mangrove"


def mangrove_area(feats: StageResult) -> BaseGeometry | None:
    """The union of the mangrove polygons in the features' land, prepared; or None."""
    if "land" not in feats.outputs:
        return None
    land = gpd.read_parquet(
        feats.dir / feats.outputs["land"]["file"], columns=["source_properties", "geometry"]
    )
    sel = [is_mangrove(s) for s in land["source_properties"]]
    if not any(sel):
        return None
    area = shapely.union_all(land.geometry.values[np.asarray(sel)])
    shapely.prepare(area)
    return area


#: The default viewer (ADR 0101): CesiumJS's maximum screen-space error, and the
#: viewport height and vertical field of view the detail distance is stated for.
VIEWER_MAX_SSE = 16.0
VIEWER_HEIGHT_PX = 1080.0
VIEWER_FOV_DEG = 60.0


def distance_to_error(distance_m: float) -> float:
    """The geometric error at which a tile refines at ``distance_m`` from the camera in the
    default viewer (ADR 0101): CesiumJS refines when error x height / (distance x 2
    tan(fov / 2)) exceeds the maximum screen-space error."""
    k = VIEWER_HEIGHT_PX / (VIEWER_MAX_SSE * 2 * math.tan(math.radians(VIEWER_FOV_DEG) / 2))
    return round(distance_m / k, 3)


def detail_l3_error(inst_cfg: Mapping[str, Any]) -> float:
    """The L3 vegetation tiles' geometric error: from ``detail_distance_m`` when it is set
    (ADR 0101), otherwise ``l3_error`` (2.0, about 117 m)."""
    d = inst_cfg.get("detail_distance_m")
    return distance_to_error(float(d)) if d else float(inst_cfg.get("l3_error", 2.0))


def _nested(entries: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Detail entries and their children (the close level), depth first."""
    out: list[Mapping[str, Any]] = []
    for k in entries:
        out.append(k)
        out += _nested(k.get("children") or ())
    return out


def _detail_node(k: Mapping[str, Any]) -> dict[str, Any]:
    """A detail entry as a tileset node: geometric error 0, or with the close level its
    ``error`` and its children."""
    node: dict[str, Any] = {
        "boundingVolume": {"box": k["box"].to_3dtiles()},
        "geometricError": float(k.get("error", 0.0)),
        "contents": [{"uri": u} for u in k["uris"]],
    }
    if k.get("children"):
        node["children"] = [_detail_node(c) for c in k["children"]]
    return node


def _attach_detail(
    doc: dict[str, Any],
    detail: Mapping[str, list[dict[str, Any]]],
    l3_error: float,
    mid_error: float | None = None,
) -> None:
    """ADR 0082 spike: hang the detail tiles under the L3 nodes whose content they
    replace. The L3 node gets ``l3_error`` so that it refines near the camera. With a
    mid-range level (ADR 0101), the L3 node refines to it at ``l3_error``, and it to the
    detail tiles at ``mid_error``."""

    def walk(node: dict[str, Any]) -> None:
        uri = (node.get("content") or {}).get("uri")
        if isinstance(uri, str) and uri in detail:
            node["geometricError"] = l3_error
            kids = [k for k in detail[uri] if not k.get("mid")]
            mids = [k for k in detail[uri] if k.get("mid")]
            nodes = [_detail_node(k) for k in kids]
            if mids:
                m = mids[0]
                nodes = [
                    {
                        "boundingVolume": {
                            "box": Box.union([m["box"], *(k["box"] for k in kids)]).to_3dtiles()
                        },
                        "geometricError": float(mid_error if mid_error is not None else l3_error),
                        "contents": [{"uri": u} for u in m["uris"]],
                        "children": nodes,
                    }
                ]
            node["children"] = nodes
            return
        for c in node.get("children", ()):
            walk(c)

    walk(doc["root"])


#: The detail models, as data (``vegetation/library/models.json``, ADR 0088, 0111).
MODELS_PATH = Path(__file__).parent / "library" / "models.json"
TREE_MODELS: list[dict[str, Any]] = json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]

#: The detail models that stand in for each archetype (crown shape), in file order.
#: Archetypes not listed keep their merged mesh in the detail tiles. Models with
#: ``"by_shape": false`` are in the library but not here: only species input (a later
#: ADR) selects them (ADR 0090). Nor are the small plants (``kind`` other than "tree"):
#: no tree is ever drawn as one.
DETAIL_MODELS: dict[str, list[str]] = {}
for _m in TREE_MODELS:
    if _m.get("by_shape", True) and taxa.model_kind(_m) == "tree":
        for _shape in _m["shapes"]:
            DETAIL_MODELS.setdefault(_shape, []).append(_m["name"])

#: Models chosen only by species (``"by_shape": false``, ADR 0090).
SPECIES_ONLY: frozenset[str] = frozenset(
    m["name"] for m in TREE_MODELS if m.get("by_shape", True) is False
)


#: Evergreen models (``"evergreen": true``): never chosen for a leaf-off tree (ADR 0088).
EVERGREEN: frozenset[str] = frozenset(m["name"] for m in TREE_MODELS if m.get("evergreen"))

#: Models drawn at their own proportions, not stretched to the measured crown (ADR 0089).
NO_STRETCH: frozenset[str] = frozenset(m["name"] for m in TREE_MODELS if m.get("stretch") is False)

#: Crown colour gains (``"crown_gain"``, under 1 darker) of the models that set one:
#: a drawn taxon's crown colour is scaled by its first model's gain (yew, #126).
CROWN_GAIN: dict[str, float] = {
    m["name"]: float(m["crown_gain"]) for m in TREE_MODELS if m.get("crown_gain") is not None
}
#: Crown palettes (``"crown_palette"``, ``[{colour, weight}]``) of the models that set
#: one: a drawn taxon's crown colour comes from its first model's palette instead of the
#: style's, for species whose hue differs (blue spruce). The gain still applies after.
CROWN_PALETTE: dict[str, list[dict[str, Any]]] = {
    m["name"]: [dict(c) for c in m["crown_palette"]]
    for m in TREE_MODELS
    if m.get("crown_palette") is not None
}


def _crown_colours_sha() -> str:
    """The models' crown gains and palettes, in the fingerprint of products that draw
    species, so their crowns rebuild whenever a model's colour changes."""
    blob = json.dumps({"gain": CROWN_GAIN, "palette": CROWN_PALETTE}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def scaled_hex(colour: str, gain: float) -> str:
    """``#rrggbb`` with each channel scaled by ``gain`` (clipped)."""
    c = colour.lstrip("#")
    rgb = [min(255, round(int(c[i : i + 2], 16) * gain)) for i in (0, 2, 4)]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


#: Height ranges [min, max] (m) of the models that have one (ADR 0088).
MODEL_HEIGHTS: dict[str, list[float]] = {
    m["name"]: m["height_m"] for m in TREE_MODELS if m.get("height_m")
}


def _draws_species(tree: Mapping[str, Any]) -> bool:
    """Whether a style's tree section (or any of its context rules) has species weights."""
    rules = tree.get("context_rules") or []
    return bool(tree.get("species_weights")) or any(
        (r.get("tree") or r).get("species_weights") for r in rules if isinstance(r, Mapping)
    )


@lru_cache(maxsize=32)
def _weighted_of(key: str) -> tuple[taxa.Weighted, ...]:
    return taxa.weighted(
        json.loads(key), taxa.load_table(), taxa.model_index(TREE_MODELS),
        {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}, taxa.size_groups(TREE_MODELS),
    )  # fmt: skip


def _weighted(weights: Mapping[str, float]) -> tuple[taxa.Weighted, ...]:
    """A style's species weights resolved (ADR 0091), cached per distinct set."""
    return _weighted_of(json.dumps(weights, sort_keys=True))


@lru_cache(maxsize=16)
def _leaf_of_key(key: str) -> dict[str, str]:
    return {w.name: w.resolution.leaf for w in _weighted_of(key)}


def _leaf_of(weights: Mapping[str, float]) -> dict[str, str]:
    """Each weighted taxon's leaf habit ("E", "D" or "" unknown), cached per set."""
    return _leaf_of_key(json.dumps(weights, sort_keys=True))


#: Model name to fruit profile id, for the models in ``models.json`` with a ``fruit``
#: (§5.4 amendment, 0.118.0).
FRUIT_PROFILES: dict[str, str] = {
    m["name"]: str(m["fruit"]["profile"]) for m in TREE_MODELS if m.get("fruit")
}


#: Model name to flower profile id, for the models in ``models.json`` with a ``flower``
#: (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026).
FLOWER_PROFILES: dict[str, str] = {
    m["name"]: str(m["flower"]["profile"]) for m in TREE_MODELS if m.get("flower")
}


def _evergreen_flower_profile(models: Sequence[str]) -> str | None:
    """The flower profile of the first of ``models`` (a tree's candidates) with a flower
    part, where it has no autumn (``peak`` None): it codes a tree that has no other
    profile, so the flower node can show; an autumn profile would give the tree an
    autumn."""
    for name in models:
        pid = FLOWER_PROFILES.get(name)
        if pid is not None and phenology.profile(pid).get("peak") is None:
            return pid
    return None


def _evergreen_fruit_profile(models: Sequence[str]) -> str | None:
    """The fruit profile of the first of ``models`` (a tree's candidates) with a fruit
    part, where it is evergreen: it codes a tree that has no other profile, so the
    fruit node can show; a deciduous profile would give an evergreen tree an autumn."""
    for name in models:
        pid = FRUIT_PROFILES.get(name)
        if pid is not None and phenology.profile(pid).get("habit") == "evergreen":
            return pid
    return None


#: The library trees' town preference without the land map (biome 0): enters the
#: fingerprint of library-tree builds without ``species_from_land`` only.
TOWN_MODELS_VERSION = "1"


def candidate_models(
    tree: Mapping[str, Any], sets: Mapping[str, Sequence[str]], lib: Container[str]
) -> list[str]:
    """The models a detail tree is chosen among: a drawn taxon's (ADR 0091), else its
    archetype's; no evergreen model for a deciduous tree. Deciduous is the same in every
    season, so a tree's model is the same leaf-on and leaf-off: only the leaves differ."""
    names = [n for n in tree.get("models") or () if n in lib] or list(sets[tree["kind"]])
    if tree.get("deciduous"):
        names = [n for n in names if n not in EVERGREEN] or names
    town = tree.get("town")  # ADR 0151 amendment: a generic choice prefers local models
    if town is not None and not tree.get("models"):
        names = ranges_mod.prefer_for_town(names, town[0], int(town[1]))
    return names


#: The exported models in ``models_dir``: (name, leaf kind, bark kind).
EXPORTED_MODELS: tuple[tuple[str, str, str], ...] = tuple(
    (m["name"], m["leaf"], m["bark"]) for m in TREE_MODELS if m["source"] == "exported"
)


def library_inputs(inst_cfg: Mapping[str, Any]) -> dict[str, Any]:
    """What the tree library is made from (ADR 0088): its version, the sha256 of every
    model file and the texture records, and of the code that generates models and
    textures (ADR 0090). In the fingerprint when instancing is on, so a new library
    version, model, texture or generator rebuilds the detail tiles."""
    from three_dgeo_tiles.vegetation import flora
    from three_dgeo_tiles.vegetation import instancing as inst

    lib_cfg = inst_cfg.get("library") or {}
    mdir, tdir = flora.source_dirs(inst_cfg)
    files: dict[str, str] = {}
    for name, _leaf, _bark in EXPORTED_MODELS:
        meta = mdir / f"{name}.json"
        files[meta.name] = hashlib.sha256(meta.read_bytes()).hexdigest()
        for part in json.loads(meta.read_text(encoding="utf-8"))["parts"].values():
            for f in part["files"].values():
                files[f] = hashlib.sha256((mdir / f).read_bytes()).hexdigest()
    here = Path(__file__).parent
    generators = [*sorted(here.glob("*_models.py")), here / "instancing.py"]
    textures = (
        hashlib.sha256((tdir / "textures.json").read_bytes()).hexdigest() if tdir else "generated"
    )
    return {
        # what the stage writes about the library: 2 adds the texture credits (ADR 0088);
        # 3 copies only the files the tiles use (ADR 0149 section 4)
        "outputs": 3,
        "version": str(lib_cfg.get("version") or inst.LIBRARY_VERSION),
        "tree_models": hashlib.sha256(MODELS_PATH.read_bytes()).hexdigest(),
        "models": dict(sorted(files.items())),
        "textures": textures,
        # generated models and textures: a change to their code is a new library content
        "generators": {m.name: hashlib.sha256(m.read_bytes()).hexdigest() for m in generators},
    }


def kept_archetype(
    trees: Mapping[Any, Sequence[Mapping[str, Any]]], sets: Mapping[str, Sequence[str]]
) -> set[str]:
    """Feature IDs of the trees whose archetype has no detail model."""
    return {
        str(t["row"]["feature_id"]) for ts in trees.values() for t in ts
        if t["kind"] not in sets
    }  # fmt: skip


def _library_store(ctx: BuildContext) -> Path:
    """Where shared model libraries are kept: ``$THREEDGEO_DATA_DIR/libraries/trees``."""
    from three_dgeo_tiles.vegetation.instancing import LIBRARY_ID

    return ctx.cache_root.parent / "libraries" / LIBRARY_ID


def _tree_colours(companion: list[dict[str, Any]]) -> tuple[Any, Any, Any] | None:
    """Positions, crown colours (RGB) and crown areas of the trees in ``companion``."""
    xy, rgb, w = [], [], []
    for c in companion:
        if c.get("feature_type") != "tree":
            continue
        colour = json.loads(c["style_choices"])["crown_colour"]
        xy.append((c["geometry"].x, c["geometry"].y))
        rgb.append(hex_rgba(colour)[:3])
        w.append(float(c["crown_area_m2"]))
    if not xy:
        return None
    return np.asarray(xy), np.asarray(rgb, dtype=np.float64), np.asarray(w)


#: The season codes on merged vegetation (ADR 0095); enters seasonal fingerprints only.
FAR_SEASONS_VERSION = "1"
#: ADR 0104: leaf habit from land cover and species areas (seasonal products only).
LEAF_HABIT_VERSION = "1"


#: ADR 0151: the species-from-land draw's own version. 1: steps 5 and 6; 2: step 2,
#: recorded species.
SPECIES_FROM_LAND_ALGORITHM = "2"
#: Tree contexts that keep the city route (ADR 0151 §2: the context wins at the tree).
CITY_CONTEXTS = frozenset({"street_tree", "garden", "park"})
#: Land values read as another for the tree draw: a tree in a 10 m water cell stands at
#: the water's edge, and one in cropland in a hedge or a field corner.
LAND_FOR_TREES = {"water": "wetland", "cropland": "grassland"}
#: Land values with no natural mix: these trees keep today's choice.
LAND_WITHOUT_MIX = frozenset({"built", "unknown", "bare", "orchard"})


#: QA note when the switch is on but there is no land map to draw from (ADR 0151).
NO_LAND_MAP = "no land map: every tree keeps the style's or the generic draw"


def land_qa(
    on: bool,
    site: land_reader.Site | None,
    sources: Mapping[str, int],
    mixes: Mapping[str, int],
    no_shape: Mapping[str, int],
    recorded_part: Mapping[str, Any] | None = None,
    ranges_part: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """QA ``species_from_land`` (ADR 0151): nothing when off; a ``skipped`` note when on
    but there is no land map, so the result is never silent. ``recorded`` (step 2) is
    there when the lock has tree points."""
    if not on:
        return {}
    rec = {"recorded": dict(recorded_part)} if recorded_part else {}
    if site is None:
        counts = (
            {"species_source": _shares(sources), "trees": dict(sorted(sources.items()))}
            if sources and rec
            else {}
        )
        return {"species_from_land": {"skipped": NO_LAND_MAP, **counts, **rec}}
    return {
        "species_from_land": {
            "species_source": _shares(sources),
            "trees": dict(sorted(sources.items())),
            "mixes": dict(sorted(mixes.items())),
            "no_shape_match": dict(sorted(no_shape.items())),
            "country": site.country,
            **({"skipped": NO_LAND_MAP} if site.map_path is None else {}),
            **rec,
            **({"natural_range": dict(ranges_part)} if ranges_part else {}),
        }
    }


def ranges_qa(
    areas: ranges_mod.SiteAreas | None,
    routes: Mapping[str, int],
    dropped: Mapping[str, int],
    no_climate: set[str],
    gap_trees: Mapping[str, int] | None = None,
) -> dict[str, Any] | None:
    """QA of the natural-range filter (ADR 0151 amendment): the site's botanical
    countries, trees by route, the share of trees on natural land kept as introduced, the
    entries dropped (with the trees whose row dropped them) and the catalogue species
    left out for want of a climate."""
    if areas is None:
        return None
    total = sum(routes.values())
    return {
        "areas": {"near": list(areas.near), "home": list(areas.home)},
        "trees": {k: int(routes.get(k, 0)) for k in ranges_mod.ROUTES},
        "introduced_share": round(routes.get("introduced", 0) / total, 4) if total else 0.0,
        "dropped": dict(sorted(dropped.items())),
        "no_climate": sorted(no_climate),
        **({"gaps": dict(sorted(gap_trees.items()))} if gap_trees else {}),
        "source": ranges_mod.credit(),
    }


def _recorded_points(
    ctx: BuildContext, lidar_src: str, trees: Sequence[Mapping[str, Any]]
) -> tuple[recorded.Points, dict[int, int]]:
    """The lock's tree points and their one-to-one match to ``trees`` (ADR 0151 step 2),
    when species_from_land is on; none otherwise."""
    entries = [e for e in ctx.lock.entries if e.role == "tree_points"]
    if not species_from_land(ctx) or not entries:
        return recorded.Points(np.zeros(0), np.zeros(0), [], []), {}

    def files(e: Any) -> list[Any]:
        return [ctx.asset_file(e, i) for i, a in enumerate(e.assets) if a.role == "data"]

    pts = recorded.load(entries, files, crs.region().horizontal_crs)
    fids = [tree_id(lidar_src, t.get("peak_x", t["x"]), t.get("peak_y", t["y"])) for t in trees]
    m = recorded.match(
        [t["x"] for t in trees], [t["y"] for t in trees],
        [t["crown_radius"] for t in trees], fids, pts,
    )  # fmt: skip
    return pts, m


def recorded_qa(
    pts: recorded.Points, matched: Mapping[int, int], counts: Mapping[str, Any]
) -> dict[str, Any]:
    """QA of step 2: points read and named, the match rate, and names that resolve to
    no archetype (the 20 most common)."""
    if not pts.read:
        return {}
    unres = dict(counts.get("unresolved") or {})
    top = sorted(unres.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    return {
        "sources": dict(sorted(pts.read.items())),
        "named_points": len(pts),
        "matched": len(matched),
        "points_matched_share": round(len(matched) / len(pts), 4) if len(pts) else 0.0,
        "resolved": int(counts.get("resolved", 0)),
        "unresolved": sum(unres.values()),
        "unresolved_names": dict(top),
    }


@lru_cache(maxsize=4096)
def _recorded_of(name: str) -> taxa.Weighted | None:
    """A recorded name's taxon (ADR 0091 §1), or None when it resolves to no archetype."""
    table = taxa.load_table()
    r = taxa.resolve(
        taxa.parse(name, fixes=table.fixes), table, taxa.model_index(TREE_MODELS),
        {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}, taxa.size_groups(TREE_MODELS),
    )  # fmt: skip
    return None if r.archetype is None else taxa.Weighted(name, 1.0, r)


def species_from_land(ctx: BuildContext) -> bool:
    """The ADR 0151 switch: ``vegetation.species_from_land``."""
    return bool((ctx.config.get("vegetation") or {}).get("species_from_land", False))


def _mix_drafts(ctx: BuildContext) -> bool:
    return bool((ctx.config.get("landcover") or {}).get("drafts", False))


def _land_mix(
    site: land_reader.Site,
    table: mixes_mod.MixTable,
    vctx: str,
    props: Mapping[str, npt.NDArray[np.uint8]],
    eco: npt.NDArray[np.int64],
    biome: npt.NDArray[np.int64],
    i: int,
) -> mixes_mod.Mix | None:
    """The mix for tree ``i`` (ADR 0151 §3, steps 5 and 6), or None: city contexts and
    land without a natural mix keep today's choice."""
    if vctx in CITY_CONTEXTS:
        return None
    land = LAND_PROPERTIES["land"][int(props["land"][i])]
    land = LAND_FOR_TREES.get(land, land)
    if land in LAND_WITHOUT_MIX:
        return None
    e = int(eco[i])
    return table.pick(
        land=land,
        origin=LAND_PROPERTIES["origin"][int(props["origin"][i])],
        leaf_type=LAND_PROPERTIES["leaf_type"][int(props["leaf_type"][i])],
        eco_id=e or None,
        biome=int(biome[i]) or None,
        realm=site.realm_of(e) if e else None,
        country=site.country,
    )


def _ranged(
    mix: mixes_mod.Mix,
    props: Mapping[str, npt.NDArray[np.uint8]],
    biome: npt.NDArray[np.int64],
    areas: ranges_mod.SiteAreas,
    i: int,
    absent: frozenset[str] = frozenset(),
) -> ranges_mod.Filtered:
    """Tree ``i``'s mix row filtered by natural range (ADR 0151 amendment of 1 January
    2027), on the land and origin the row was picked for."""
    land = LAND_PROPERTIES["land"][int(props["land"][i])]
    return ranges_mod.filter_entries(
        mix.trees, kind="trees", land=LAND_FOR_TREES.get(land, land),
        origin=LAND_PROPERTIES["origin"][int(props["origin"][i])],
        biome=int(biome[i]) or None, areas=areas, absent=absent,
    )  # fmt: skip


def _mix_refs(
    site: land_reader.Site,
    mix: mixes_mod.Mix,
    props: Mapping[str, npt.NDArray[np.uint8]],
    srcs: Mapping[str, Sequence[str]],
    i: int,
) -> set[str]:
    """The sources that chose tree ``i``'s mix (ADR 0151 §9): the map source of its land,
    of its origin where known, and of its leaf type where the row asks for one; and the
    ecoregions where they picked the file or the row."""
    out = {srcs["land"][i]}
    if int(props["origin"][i]):
        out.add(srcs["origin"][i])
    if mix.by_leaf_type:
        out.add(srcs["leaf_type"][i])
    if mix.by_ecoregions and site.ecoregion_source:
        out.add(site.ecoregion_source)
    return {s for s in out if s}


def _shares(counts: Mapping[str, int]) -> dict[str, float]:
    total = sum(counts.values()) or 1
    return {k: round(v / total, 4) for k, v in sorted(counts.items())}


def species_areas_of(ctx: BuildContext) -> leaf_habit.SpeciesAreas | None:
    """The build's species areas (``vegetation.species_areas``), validated: every
    ``species_weights`` name must resolve, as in a style (ADR 0091)."""
    sa = ctx.config["vegetation"].get("species_areas")
    if not sa:
        return None
    areas = leaf_habit.load_species_areas(sa, crs.region().horizontal_crs)
    for area in areas.areas:
        if area.species_weights:
            try:
                _weighted(area.species_weights)
            except ValueError as e:
                raise leaf_habit.SpeciesAreasError(f"{area.name}: {e}") from None
    return areas


def _season_kw() -> dict[str, Any]:
    """``surface_glb`` arguments for the season set on merged vegetation (ADR 0095)."""
    return {
        "extra_label": phenology.LABEL,
        "extra_table": phenology.season_table,
        "schema": phenology.season_schema(),
    }


def season_codes_at(
    pheno: Sequence[tuple[float, float, float, int]], points: Any, res_m: float
) -> Any:
    """The season code (ADR 0092) of the nearest tree whose crown, widened by half a
    grid step, reaches each of ``points``; 0 (never changes) where none does (ADR 0095).
    The same code as that tree's instanced model, so its colour holds across the switch
    from far to near."""
    from scipy.spatial import cKDTree

    pts = np.asarray(points, dtype=np.float64)
    if not pheno:
        return np.zeros(len(pts), dtype=np.int64)
    a = np.asarray(pheno, dtype=np.float64)
    reach = a[:, 2] + 0.5 * res_m
    d, i = cKDTree(a[:, :2]).query(pts, k=1, distance_upper_bound=float(reach.max()))
    hit = np.isfinite(d)
    ok = np.zeros(len(pts), dtype=bool)
    ok[hit] = d[hit] <= reach[i[hit]]
    out = np.zeros(len(pts), dtype=np.int64)
    out[ok] = a[i[ok], 3].astype(np.int64)
    return out


def tree_mean_colour(trees: tuple[Any, Any, Any], points: Any, res_m: float) -> tuple[Any, Any]:
    """Crown-area-weighted mean tree colour around each of ``points``: the trees in
    the point's ``res_m`` grid cell and its eight neighbours. Returns the colours
    (uint8 RGB) and which points had any tree."""
    from scipy.ndimage import convolve

    xy, rgb, w = trees
    pts = np.asarray(points, dtype=np.float64)
    pk = np.floor(pts / res_m).astype(np.int64)
    lo = pk.min(axis=0) - 1
    shape = tuple((pk.max(axis=0) - lo + 2).tolist())
    tk = np.floor(xy / res_m).astype(np.int64) - lo
    ok = (tk >= 0).all(axis=1) & (tk[:, 0] < shape[0]) & (tk[:, 1] < shape[1])
    acc = np.zeros((4, *shape))
    for ch in range(3):
        np.add.at(acc[ch], (tk[ok, 0], tk[ok, 1]), rgb[ok, ch] * w[ok])
    np.add.at(acc[3], (tk[ok, 0], tk[ok, 1]), w[ok])
    k = np.ones((3, 3))
    acc = np.stack([convolve(a, k, mode="constant") for a in acc])
    q = pk - lo
    tot = acc[3][q[:, 0], q[:, 1]]
    have = tot > 0
    out = np.zeros((len(pts), 3))
    for ch in range(3):
        out[have, ch] = acc[ch][q[have, 0], q[have, 1]] / tot[have]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), have


def grass_flowers(style: Any) -> bool:
    """Whether the style gives grass tufts flowering heads (ADR 0135:
    ``groundcover.tufts.flowering_share`` with a share above 0)."""
    gc = style.doc.get("groundcover") or {}
    share = (gc.get("tufts") or {}).get("flowering_share") or {}
    return any(float(v) > 0 for v in share.values())


class VegetationStage:
    name = "vegetation"
    writes_glb = True  # ADR 0026: the gltf encoding is part of the fingerprint
    # 2: style profile (§5.10); 3: foliage texture + UVs; 4: trunks off public streets
    # (ADR 0035); 5: crown palettes per archetype (issue #31); 6: no trees in buildings
    # (#39); 7: mangroves, canopy relief (#52)
    # 8: mid-level canopy (ADR 0049); 9: tree colours, off roofs
    # 10: licence_refs as source IDs (#62); building holes kept in patches
    # 11: the class-1 fallback drops suspended points (ADR 0068)
    # 12: vegetation contexts (ADR 0073)
    # 14: seasonal palette, tree.season (ADR 0081)
    # 16: species weights (ADR 0091); 17: deciduous in every season; 18: time slider (0092)
    # 19: leaf-card gain, so detailed and far trees match (ADR 0101)
    # 21: trees keep off living streets too (review #305)
    # 22: species source and model name, version and digest on every tree (ADR 0150 part 2)
    algorithm_version = "22"
    # ADR 0151: the land map's site record, a side table read only with species_from_land
    optional_upstream_outputs: Mapping[str, str] = {"landcover": "site"}
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    upstream: tuple[str, ...] = (
        "prepare",
        "features",
        "terrain",
        "transport",
        "water",
        "context",
        "buildings",
    )
    #: ADR 0151 step 2: trees that name their species, read only with species_from_land
    lock_roles: tuple[str, ...] = ("tree_points",)
    config_key = "vegetation"
    consumes_style = True

    def lock_roles_for(self, ctx: BuildContext) -> tuple[str, ...]:
        """The tree points count only when they are read, with species_from_land on."""
        return self.lock_roles if species_from_land(ctx) else ()

    def side_tables_wanted(self, ctx: BuildContext) -> bool:
        """The land map counts only when species come from it (ADR 0151 §6)."""
        return species_from_land(ctx)

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The tree library's inputs when instancing is on (ADR 0088), the leaf-habit and
        species-area inputs of seasonal products (ADR 0104), and the closed-canopy and
        crown-fill versions when those are on (ADR 0099, 0100); nothing when all are off,
        so default products keep their fingerprints."""
        out: dict[str, Any] = {}
        season_cfg = style_of(ctx).section("tree").get("season") or {}
        # ADR 0104: only products that draw seasons or name species areas change
        if season_cfg:
            out["leaf_habit"] = LEAF_HABIT_VERSION
        if _draws_species(style_of(ctx).section("tree")):
            out["crown_colours"] = _crown_colours_sha()
        sa = ctx.config["vegetation"].get("species_areas")
        if sa:
            out["species_areas"] = leaf_habit.file_sha256(Path(str(sa["path"])).expanduser())
        inst_cfg = ctx.config["vegetation"].get("instancing") or {}
        if inst_cfg.get("enabled"):
            out["tree_library"] = library_inputs(inst_cfg)
            out["taxa_resolve"] = taxa.RESOLVE_VERSION  # ADR 0091 amendment
            if (inst_cfg.get("patch_shrubs") or {}).get("models"):
                out["patch_shrubs"] = PATCH_SHRUBS_ALGORITHM
            if (inst_cfg.get("mid_range") or {}).get("enabled"):
                out["mid_tints"] = mid_tints.VERSION  # ADR 0101 amendment: only where on
            if season_cfg.get("mode") == season_mod.TIME_SLIDER:
                out["far_seasons"] = FAR_SEASONS_VERSION  # ADR 0095: seasonal products only
        # ADR 0099, 0100: the closed-canopy and crown-fill code's own versions, only where on
        if ctx.config["vegetation"].get("closed_canopy"):
            out["closed_canopy"] = CLOSED_CANOPY_ALGORITHM
        if ctx.config["vegetation"].get("crown_fill"):
            out["crown_fill"] = CROWN_FILL_ALGORITHM
        if ctx.config["vegetation"].get("patch_smooth_m"):
            out["patch_smooth"] = PATCH_SMOOTH_ALGORITHM  # ADR 0106: only where on
        if species_from_land(ctx):  # ADR 0151: only where on
            out["species_from_land"] = {
                "algorithm": SPECIES_FROM_LAND_ALGORITHM,
                "mixes": mixes_mod.versions(drafts=_mix_drafts(ctx)),
                "taxa_resolve": taxa.RESOLVE_VERSION,
                "crown_colours": _crown_colours_sha(),
                "natural_range": {"rule": ranges_mod.RULE_VERSION, **ranges_mod.digests()},
            }
        elif (ctx.config["vegetation"].get("instancing") or {}).get("enabled"):
            # the library trees' town preference without the land map (ADR 0151 amendment)
            out["town_models"] = {
                "version": TOWN_MODELS_VERSION,
                "rule": ranges_mod.RULE_VERSION,
                **ranges_mod.digests(),
            }
        return out

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = ctx.config["vegetation"]
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        bldg = upstream["buildings"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        lidar_src = next(
            iter(e.source_id for e in ctx.entries_by_role("lidar", required=False)), None
        )
        # P2-23, ADR 0108: heights from a modelled point cloud are labelled "model"; with
        # an observed footprint (ADR 0145), by where the tree or patch stands
        observed_fp = provenance.observed_footprint(prep)

        def veg_hs(x: float, y: float) -> str:
            m = provenance.modelled_at(observed_fp, ctx.lock, "lidar", x, y)
            return provenance.height_source("lidar_percentile", m)

        if lidar_src is None:
            raise StageError("the lock has no lidar source")
        lidar = prep.outputs["lidar"]
        margin = float(cfg["margin_m"])
        ax0, ay0, ax1, ay1 = aoi.bounds
        bounds = [ax0 - margin, ay0 - margin, ax1 + margin, ay1 + margin]
        hist = json.loads((prep.dir / lidar["histogram"]).read_text(encoding="utf-8"))
        mode = vegetation_mode(hist["after_aoi"], cfg)
        fallback: dict[str, Any] | None = None
        if mode == "fallback":
            fb = dict(cfg["fallback"])
            prep_buffer = float(ctx.config["prepare"]["reclass"]["buffer_m"])
            fallback = {
                "from_class": int(fb["from_class"]),
                "hag_min_m": float(fb["hag_min_m"]),
                "footprints": str(prep.dir / prep.outputs["footprints"]["file"]),
                # the prepared footprints already carry the reclassification buffer
                "extra_buffer_m": max(0.0, float(fb["footprint_buffer_m"]) - prep_buffer),
            }
            if fb.get("suspended"):
                fallback["suspended"] = {k: float(v) for k, v in fb["suspended"].items()}
            if fb.get("ndvi_min") is not None and "ndvi" in prep.outputs:
                fallback["ndvi"] = str(prep.dir / prep.outputs["ndvi"]["file"])
                fallback["ndvi_min"] = float(fb["ndvi_min"])
            log.info("vegetation class-1 fallback", **{k: v for k, v in fb.items()})
        pjobs: dict[str, dict[str, Any]] = {}
        for n in sorted(lidar["tiles"]):
            laz = prep.dir / lidar["dir"] / n
            pjobs[f"points/{Path(n).stem}"] = {
                "laz": str(laz),
                "bounds": bounds,
                "classes": list(cfg["classes"]),
                **({"fallback": fallback} if fallback else {}),
                "out": str(ws.path / "_points" / f"{Path(n).stem}.npy"),
                "laz_bounds": list(laz_bounds(laz)),
            }
        ws.parallel_steps(pjobs, vegetation_points, ctx.workers)
        point_files = [(j["out"], j["laz_bounds"]) for j in pjobs.values()]

        leaf = grid.max_level
        meshes = terrain_meshes(terr.dir, leaf)
        aoi_hex = shapely.to_wkb(aoi, hex=True)
        off = dict(cfg.get("off_street") or {})
        streets = shapely.Polygon()
        if off and "transport" in feats.outputs:
            road = style_of(ctx).section("road")
            streets = street_surfaces(
                apply_street_widths(
                    gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]),
                    street_widths(upstream["terrain"]),
                ).to_dict("records"),
                road["width_by_class"],
                float(road["default_width_m"]),
                clip=aoi.buffer(margin),
                # living streets are left out of the layout's streets (ADR 0035), but a
                # tree must not stand in one either (review #305)
                also=frozenset({"living_street"}),
            )
        # The footprints of the buildings in the product (#39).
        comp = bldg.dir / "_companion.parquet"
        footprints = (
            shapely.union_all(gpd.read_parquet(comp, columns=["geometry"]).geometry.values)
            if comp.exists()
            else shapely.Polygon()
        )
        mid_cfg = dict(cfg.get("mid_canopy") or {})
        mid_on = bool(mid_cfg.get("enabled"))
        cjobs: dict[str, dict[str, Any]] = {}
        for cell in grid.cells_intersecting(BATCH_LEVEL, aoi):
            cb = shapely.box(*grid.bounds(cell)).buffer(1.0)
            local = shapely.intersection(streets, cb) if not streets.is_empty else streets
            cbm = shapely.box(*grid.bounds(cell)).buffer(margin)
            local_b = (
                shapely.intersection(footprints, cbm) if not footprints.is_empty else footprints
            )
            cjobs[f"cell/{cell.ix}_{cell.iy}"] = {
                "cell": list(grid.bounds(cell)),
                "margin_m": margin,
                "res": float(cfg["chm_res_m"]),
                "points": point_files,
                "dem": str(prep.dir / prep.outputs["dem"]["file"]),
                "terrain_meshes": meshes,
                "leaf_size": grid.cell_size(leaf),
                "aoi": aoi_hex,
                "trunk_sink_m": float(cfg["trunk_sink_m"]),
                "streets": "" if local.is_empty else shapely.to_wkb(local, hex=True),
                "max_move_m": float(off.get("max_move_m", 0.0)),
                "buildings": "" if local_b.is_empty else shapely.to_wkb(local_b, hex=True),
                "relief_res_m": float((cfg.get("canopy_relief") or {}).get("res_m", 0.0)),
                "patch_smooth_m": float(cfg.get("patch_smooth_m") or 0.0),
                **(
                    {"closed_canopy": dict(cfg["closed_canopy"])}
                    if cfg.get("closed_canopy")
                    else {}
                ),
                **({"crown_fill": dict(cfg["crown_fill"])} if cfg.get("crown_fill") else {}),
                # ADR 0100 amendment: no crown fill where survey LiDAR has data (ADR 0145)
                **(
                    {"observed": shapely.to_wkb(shapely.intersection(observed_fp, cbm), hex=True)}
                    if cfg.get("crown_fill") and observed_fp is not None
                    else {}
                ),
                "mid_block_m": float(mid_cfg["block_res_m"]) if mid_on else 0.0,
                "mid_min_height_m": float(mid_cfg.get("min_height_m", 2.0)),
                **(
                    {"min_relative_fill": float(cfg["fallback"]["min_relative_fill"])}
                    if fallback and cfg["fallback"].get("min_relative_fill")
                    else {}
                ),
            }
        results = ws.parallel_steps(cjobs, vegetation_cell, ctx.workers)
        seam_dups = drop_seam_duplicates(results, lidar_src)

        style = style_of(ctx)
        tree_style = style.section("tree")
        mangrove = mangrove_area(feats)
        trunk_rgba = np.asarray(hex_rgba(tree_style["trunk_colour"]), dtype=np.uint8)
        canopy_rgba = hex_rgba(tree_style["canopy_colour"])
        closed_cfg = cfg.get("closed_canopy") or {}
        ft = tree_style.get("foliage_texture")
        repeat_m = float(ft["repeat_m"]) if ft else arch.TEXTURE_M
        foliage_tex = (
            TextureSpec(foliage(int(ft["seed"]), contrast=float(ft["contrast"])), repeat=True)
            if ft
            else None
        )

        def uv_of(mesh: arch.Mesh) -> Any:
            return None if foliage_tex is None or mesh.uv is None else mesh.uv / repeat_m

        # ADR 0081: the seasonal palette, where the style asks for one.
        season_cfg = tree_style.get("season")
        season = (
            season_mod.drawn_state(season_cfg, ctx.lock, float(ctx.aoi.crs84.centroid.y))
            if season_cfg
            else None
        )
        draw_off = season is not None and season["drawn"] == season_mod.LEAF_OFF
        leaf_off_trees = 0
        # ADR 0092: one seasonal tileset; the viewer draws the season from each tree's code
        slider = season is not None and season["drawn"] == season_mod.TIME_SLIDER
        pheno_site: phenology.Site | None = None
        if slider:
            lat = float(ctx.aoi.crs84.centroid.y)
            pcfg = cfg.get("phenology") or phenology.latitude_site(lat)
            pheno_site = phenology.site(pcfg, lat)
        pheno_counts: dict[str, int] = {}

        # ADR 0082/0086: instanced detail trees below L3 (off by default); every L3 cell,
        # or only the listed ones
        inst_cfg = cfg.get("instancing") or {}
        inst_on = bool(inst_cfg.get("enabled"))
        # ADR 0095: in a seasonal product every vegetation primitive carries the season
        # set, so the far surfaces and merged trees change with the instanced ones
        far = slider and inst_on
        pheno_pts: list[tuple[float, float, float, int]] = []
        inst_cells = set(inst_cfg.get("cells") or ())
        inst_trees: dict[Cell, list[dict[str, Any]]] = {}

        by_l3: dict[Cell, list[FeatureMesh]] = {}
        companion: list[dict[str, Any]] = []
        tree_heights = []
        archetype_counts: dict[str, int] = {}
        all_trees = [t for step in sorted(results) for t in results[step]["trees"]]
        vctxs, vlabels = self._contexts(cfg.get("context") or {}, upstream, all_trees, mangrove)
        tree_ctx = iter(zip(vctxs, vlabels, strict=True))
        context_counts: dict[str, int] = {}
        rule_counts: dict[str, int] = {}
        taxa_drawn: dict[str, int] = {}
        # ADR 0104: user species areas, and the Copernicus forest type for leaf habit
        txs = np.array([t["x"] for t in all_trees], dtype=float)
        tys = np.array([t["y"] for t in all_trees], dtype=float)
        areas = species_areas_of(ctx)
        tree_area = areas.at(txs, tys) if areas else [None] * len(all_trees)
        forest_cls = None
        fe = None
        if season_cfg and (cfg.get("leaf_habit") or {}).get("land_cover", True):
            fe = ctx.entry_by_role("forest_type_grid", required=False)
            if fe is not None:
                fpaths = [
                    ctx.asset_file(fe, i) for i, a in enumerate(fe.assets) if a.role == "data"
                ]
                forest_cls = leaf_habit.sample_classes(
                    fpaths, crs.region().horizontal_crs, txs, tys
                )
        leaf_counts: dict[str, int] = {}
        area_counts: dict[str, int] = {}
        # ADR 0104, ADR 0151 §9: per tree, the sources that decided one of its
        # attributes (species, leaf habit) beyond the LiDAR and the DEM
        tree_refs: dict[str, set[str]] = {}
        # ADR 0151: species from the land map and the mixes, when the switch is on
        land_site = (
            land_reader.open_site(upstream.get("landcover")) if species_from_land(ctx) else None
        )
        land_mixes = mixes_mod.load(drafts=_mix_drafts(ctx)) if land_site is not None else None
        species_sources: dict[str, int] = {}
        all_sources: dict[str, int] = {}  # ADR 0150 part 2: every build, switch on or off
        weights_no_match = 0
        no_shape_match: dict[str, int] = {}
        mixes_used: dict[str, int] = {}
        range_routes: dict[str, int] = {}
        range_dropped: dict[str, int] = {}
        range_no_climate: set[str] = set()
        stand_ins: set[str] = set()  # trees whose species stands in for a relative
        # ADR 0151 amendment: a generic library tree prefers models of the region, also
        # without the land map (no biome then); the library trees are on in `detailed`
        site_areas = (
            ranges_mod.site_areas(ctx.aoi.crs84) if land_site is not None or inst_on else None
        )
        # genera naturally missing where a tree stands (ranges.GAPS_PATH)
        site_gaps = ranges_mod.gaps(ctx.aoi.halo_crs84(ctx.halo_m)) if land_site else ()
        tree_absent: list[frozenset[str]] = []
        if site_gaps:
            import pyproj

            to84 = pyproj.Transformer.from_crs(
                crs.region().horizontal_crs, "OGC:CRS84", always_xy=True
            )
            tree_absent = ranges_mod.gaps_at(site_gaps, *to84.transform(txs, tys))
        gap_trees: dict[str, int] = {}
        if land_site is not None:
            tree_props = land_site.properties_at(txs, tys)
            tree_eco, tree_biome = land_site.ecoregion_at(txs, tys)
            tree_srcs = land_site.sources_at(txs, tys)
        # ADR 0151 step 2: recorded species, matched one to one (ADR 0091 §2)
        rec_pts, rec_match = _recorded_points(ctx, lidar_src, all_trees)
        rec_qa: dict[str, Any] = {"resolved": 0, "unresolved": {}}
        ti = -1
        for step in sorted(results):
            for t in results[step]["trees"]:
                ti += 1
                vctx, vlabel = next(tree_ctx)
                area = tree_area[ti]
                context_counts[vctx] = context_counts.get(vctx, 0) + 1
                # ADR 0074: the style's tree section for this context
                sec, tree_rule = style.tree_section(vctx, vlabel)
                if tree_rule:
                    rule_counts[tree_rule] = rule_counts.get(tree_rule, 0) + 1
                fid = tree_id(lidar_src, t.get("peak_x", t["x"]), t.get("peak_y", t["y"]))
                rng = style.rng(fid)
                kind = arch.choose(rng, t["height"], sec["archetype_weights"])
                # After the draw, so other trees keep their choices (#52): the
                # measured shape where the style has shape rules (ADR 0068), and
                # mangrove inside mapped mangroves.
                kind = (
                    arch.shape_rule(t["height"], t["crown_radius"], sec.get("shape_rules")) or kind
                )
                if mangrove is not None and shapely.contains_xy(mangrove, t["x"], t["y"]):
                    kind = "mangrove"
                # ADR 0091: a taxon drawn from the style's species weights, within the
                # archetype; its own stream, so every other choice stays as it was.
                taxon: str | None = None
                taxon_models: tuple[str, ...] = ()
                taxon_leaf = ""
                weights = (
                    area.species_weights
                    if area is not None and area.species_weights
                    else sec.get("species_weights")
                )
                if area is not None:
                    area_counts[area.name] = area_counts.get(area.name, 0) + 1
                source = "user" if area is not None and area.species_weights else ""
                if not source and ti in rec_match:
                    name = rec_pts.names[rec_match[ti]]
                    got = _recorded_of(name)
                    if got is None:
                        rec_qa["unresolved"][name] = rec_qa["unresolved"].get(name, 0) + 1
                    else:  # taxon over shape (ADR 0091 §1): the record sets the archetype
                        rec_qa["resolved"] += 1
                        kind = str(got.resolution.archetype)
                        taxon, taxon_models = got.name, got.resolution.models
                        taxon_leaf = got.resolution.leaf
                        taxa_drawn[taxon] = taxa_drawn.get(taxon, 0) + 1
                        source = "recorded"
                        tree_refs.setdefault(fid, set()).add(rec_pts.sources[rec_match[ti]])
                if land_site is not None and land_mixes is not None and not source:
                    mix = _land_mix(
                        land_site, land_mixes, vctx, tree_props, tree_eco, tree_biome, ti
                    )
                    if mix is not None and site_areas is not None:
                        absent = tree_absent[ti] if tree_absent else frozenset()
                        rf = _ranged(mix, tree_props, tree_biome, site_areas, ti, absent)
                        if absent:
                            key = " ".join(sorted(absent))
                            gap_trees[key] = gap_trees.get(key, 0) + 1
                        for n in rf.dropped:
                            range_dropped[n] = range_dropped.get(n, 0) + 1
                        range_no_climate.update(rf.no_climate)
                        pick = taxa.draw(
                            style.rng(f"{fid}/species"), kind, t["height"],
                            _weighted(rf.weights), MODEL_HEIGHTS,
                        )  # fmt: skip
                        if pick is None:
                            no_shape_match[mix.id] = no_shape_match.get(mix.id, 0) + 1
                        else:
                            taxon, taxon_models = pick
                            taxa_drawn[taxon] = taxa_drawn.get(taxon, 0) + 1
                            taxon_leaf = _leaf_of(rf.weights).get(taxon, "")
                            route = rf.routes.get(taxon, rf.row_route)
                            range_routes[route] = range_routes.get(route, 0) + 1
                            if route == "stand_in":
                                stand_ins.add(fid)
                            mixes_used[mix.id] = mixes_used.get(mix.id, 0) + 1
                            source = "global_land_cover"
                            tree_refs.setdefault(fid, set()).update(
                                _mix_refs(land_site, mix, tree_props, tree_srcs, ti)
                            )
                if weights and taxon is None:
                    pick = taxa.draw(
                        style.rng(f"{fid}/species"), kind, t["height"],
                        _weighted(weights), MODEL_HEIGHTS,
                    )  # fmt: skip
                    if pick is not None:
                        taxon, taxon_models = pick
                        taxa_drawn[taxon] = taxa_drawn.get(taxon, 0) + 1
                        taxon_leaf = _leaf_of(weights).get(taxon, "")
                        source = source or "city"
                    else:
                        weights_no_match += 1
                species_key = source or "generic"
                if species_from_land(ctx):
                    species_sources[species_key] = species_sources.get(species_key, 0) + 1
                all_sources[species_key] = all_sources.get(species_key, 0) + 1
                palette = (sec.get("crown_palette_by_archetype") or {}).get(
                    kind, sec["crown_palette"]
                )  # issue #31: darker conifers, lighter round broadleaf
                if taxon_models and taxon_models[0] in CROWN_PALETTE:
                    palette = CROWN_PALETTE[taxon_models[0]]  # same draws as the style's
                crown_hex = pick_colour(rng, palette)
                if taxon_models and taxon_models[0] in CROWN_GAIN:  # after the draw
                    crown_hex = scaled_hex(crown_hex, CROWN_GAIN[taxon_models[0]])
                leaf_off = False
                deciduous = False
                how = ""
                if season_cfg:
                    # Its own draw, so the other choices of every tree stay as they were.
                    # Drawn in every season, so a tree is deciduous (and its model the
                    # same) whether the build draws it bare or in leaf; a drawn taxon's
                    # leaf habit decides where the table knows it (ADR 0091 §1).
                    srng = style.rng(f"{fid}/season")
                    # ADR 0104: the share from a species area, else the forest type
                    # where it knows this tree's leaf type, else the style
                    share, how = float(season_cfg["deciduous_share"].get(kind, 0.0)), "style"
                    if area is not None and area.deciduous_share is not None:
                        share, how = area.deciduous_share, "species_area"
                    elif forest_cls is not None:
                        fs = leaf_habit.forest_share(int(forest_cls[ti]), kind)
                        if fs is not None:
                            share, how = fs, "land_cover"
                    deciduous = season_mod.deciduous_of(srng, kind, {kind: share}, taxon_leaf)
                    how = "taxon" if taxon_leaf else how
                    leaf_counts[how] = leaf_counts.get(how, 0) + 1
                    if how == "land_cover" and fe is not None:
                        tree_refs.setdefault(fid, set()).add(fe.source_id)
                    if draw_off and deciduous:
                        crown_hex = pick_colour(srng, season_cfg["leaf_off_palette"])
                        leaf_off = True
                        leaf_off_trees += 1
                if (
                    areas is not None
                    and area is not None
                    and (source == "user" or how == "species_area")
                ):  # ADR 0104: only where the area decided the species or leaf habit
                    tree_refs.setdefault(fid, set()).add(areas.source_id)
                pheno_code = 0
                # an evergreen blossom or a dry-season window (phenology.steady_profile_of)
                bloom_pid = phenology.steady_profile_of(taxon) if slider and not deciduous else None
                if slider and not deciduous and bloom_pid is None:
                    # an evergreen that fruits needs a code for its fruit node (§5.4
                    # amendment, 0.118.0); its leaves never change
                    bloom_pid = phenology.fruit_profile_of(taxon) or _evergreen_fruit_profile(
                        taxon_models or DETAIL_MODELS.get(kind, ())
                    )
                if slider and not deciduous and bloom_pid is None and FLOWER_PROFILES:
                    # and one whose model has flowers, for its flower node (§5.4
                    # amendment, hub #47, 25 Dec 2026)
                    bloom_pid = _evergreen_flower_profile(
                        taxon_models or DETAIL_MODELS.get(kind, ())
                    )
                if slider and (deciduous or bloom_pid):
                    # its own stream: a tree's dates shift by a few days, nothing else moves
                    pid = bloom_pid if bloom_pid is not None else phenology.profile_of(taxon)
                    jit = style.rng(f"{fid}/phenology").integers(
                        -phenology.JITTER_DAYS, phenology.JITTER_DAYS + 1
                    )
                    pheno_code = phenology.code(pid, int(jit))
                    pheno_counts[pid] = pheno_counts.get(pid, 0) + 1
                crown = hex_rgba(crown_hex)
                detail = "high" if t["height"] >= arch.HIGH_DETAIL_MIN_M else "low"
                mesh = arch.place(
                    kind, detail, t["x"], t["y"], t["base"], t["top"], t["crown_radius"],
                    repeat_m if foliage_tex is not None else None,
                )  # fmt: skip
                colours = np.where(
                    (mesh.part == arch.TRUNK)[:, None],
                    trunk_rgba,
                    np.asarray(crown, dtype=np.uint8),
                ).astype(np.uint8)
                codes = None
                if far:  # crown vertices carry the tree's code, the trunk 0 (as bark)
                    codes = np.where(mesh.part == arch.TRUNK, 0, pheno_code).astype(np.int64)
                    pheno_pts.append((t["x"], t["y"], t["crown_radius"], pheno_code))
                cell = grid.cell_at(leaf, t["x"], t["y"])
                row = {
                    "feature_id": fid,
                    "feature_type": "tree",
                    "class": kind,
                    "source_provider": lidar_src,
                    "source_record_id": "",
                    "height_m": t["height"],
                    "height_confidence": CONFIDENCE,
                    "height_source": veg_hs(t["x"], t["y"]),
                    "lod": "n/a",
                    "reconstruction_method": (
                        f"rule: crown-fill lattice in a merged crown (ADR 0100); "
                        f"archetype {kind} ({detail})"
                        if t.get("filled")
                        else f"CHM peak + watershed crown; archetype {kind} ({detail})"
                    )
                    + (
                        f"; species {taxon} stands in for a relative not native here "
                        "(ADR 0151, natural range)"
                        if fid in stand_ins
                        else ""
                    ),
                    "synthetic_appearance": 1,
                    "style_profile": style.ref,
                    "species_source": species_key,
                }
                by_l3.setdefault(cell, []).append(
                    FeatureMesh(
                        row,
                        mesh.xyz,
                        mesh.tris,
                        crown,
                        vertex_rgba=colours,
                        uv=uv_of(mesh),
                        season_codes=codes,
                    )
                )
                if inst_on and (not inst_cells or grid.tile_id(cell) in inst_cells):
                    inst_trees.setdefault(cell, []).append(
                        {"row": row, "kind": kind, "x": t["x"], "y": t["y"], "base": t["base"],
                         "height": t["top"] - t["base"], "crown_radius": t["crown_radius"],
                         "crown": crown_hex, "leaf_off": leaf_off, "deciduous": deciduous,
                         "phenology": pheno_code,
                         "models": taxon_models,
                         **({"town": (site_areas,
                                      int(tree_biome[ti]) if land_site is not None else 0)}
                            if site_areas is not None and not taxon_models else {})}
                    )  # fmt: skip
                archetype_counts[kind] = archetype_counts.get(kind, 0) + 1
                tree_heights.append(t["height"])
                companion.append(
                    {
                        **row,
                        **dict.fromkeys(MODEL_FIELDS),  # set below for trees drawn by a model
                        "geometry": shapely.Point(t["x"], t["y"]),
                        "tile_ids": [grid.tile_id(cell)],
                        "ground_elev_m": t["ground"],
                        "base_elev_m": t["base"],
                        "top_elev_m": t["top"],
                        "surface_elev_at_point_m": t["top"],
                        "crown_radius_m": t["crown_radius"],
                        "crown_area_m2": t["crown_area"],
                        "area_m2": t["crown_area"],
                        "style_seed": str(style.seed(fid)),
                        "style_choices": json.dumps(
                            {
                                "archetype": kind,
                                "detail": detail,
                                "crown_colour": crown_hex,
                                "vegetation_context": vctx,
                                **({"context_rule": tree_rule} if tree_rule else {}),
                                **({"leaf_off": True} if leaf_off else {}),
                                # drawn from the style's weights, not observed (ADR 0091)
                                **({"taxon_drawn": taxon} if taxon else {}),
                            },
                            sort_keys=True,
                        ),
                    }
                )

        # Canopy patches: cut along L3 cells, numbered per cell by centroid (§5.5).
        pieces: dict[Cell, list[tuple[BaseGeometry, Mapping[str, Any]]]] = {}
        for step in sorted(results):
            for p in results[step]["patches"]:
                geom = shapely.from_wkb(bytes.fromhex(p["wkb"]))
                for cell, piece in split_by_cells(geom, grid, leaf).items():
                    pieces.setdefault(cell, []).append((piece, p))
        patch_area = 0.0
        n_patches = 0
        # ADR 0107: each patch piece's outline, for shrubs in the near detail tiles
        patch_shapes: dict[str, dict[str, Any]] = {}
        for cell in sorted(pieces):
            items = sorted(
                pieces[cell], key=lambda t: (round(t[0].centroid.x, 3), round(t[0].centroid.y, 3))
            )
            for n, (geom, p) in enumerate(items):
                fid = f"canopy:{lidar_src}:{grid.tile_id(cell)}:{n}"
                mesh = arch.canopy_mesh(
                    geom, p["base"], p["top"], textured=foliage_tex is not None,
                    surface=relief_sampler(p.get("relief")),
                )  # fmt: skip
                if not len(mesh.tris):
                    continue
                row = {
                    "feature_id": fid,
                    "feature_type": "canopy",
                    "class": "canopy_patch",
                    "source_provider": lidar_src,
                    "source_record_id": "",
                    "height_m": p["height"],
                    "height_confidence": CONFIDENCE,
                    "height_source": veg_hs(geom.centroid.x, geom.centroid.y),
                    "lod": "n/a",
                    "reconstruction_method": "CHM region outside crowns, P90 height, rounded"
                    + (f", outline smoothed {p['smooth_m']:g} m" if p.get("smooth_m") else ""),
                    "synthetic_appearance": 1,
                    "style_profile": style.ref,
                }
                vrgba = (
                    canopy_vertex_colours(
                        mesh.xyz, tree_style["crown_palette"], style.seed(fid) % 2**31
                    )
                    if closed_cfg
                    else None
                )
                by_l3.setdefault(cell, []).append(
                    FeatureMesh(
                        row, mesh.xyz, mesh.tris, canopy_rgba, uv=uv_of(mesh), vertex_rgba=vrgba
                    )
                )
                patch_area += geom.area
                n_patches += 1
                patch_shapes[fid] = {
                    "geom": geom,
                    "step": p,
                    "palette": [
                        str(c["colour"]) if isinstance(c, Mapping) else str(c)
                        for c in tree_style["crown_palette"]
                    ],
                }
                companion.append(
                    {
                        **row,
                        "geometry": geom,
                        "tile_ids": [grid.tile_id(cell)],
                        "ground_elev_m": p["ground"],
                        "base_elev_m": p["base"],
                        "top_elev_m": p["top"],
                        "area_m2": round(float(geom.area), 3),
                    }
                )
        if not by_l3:
            raise StageError("no vegetation inside the AOI")
        mid_rows, mid_qa = (
            self._mid_canopy(
                ctx,
                mid_cfg,
                cjobs,
                results,
                lidar_src,
                mangrove,
                _tree_colours(companion),
                footprints,
                pheno_pts if far else None,
                observed_fp,
            )
            if mid_on
            else ({}, {})
        )

        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        material = MaterialSpec(
            "vegetation", roughness=float(tree_style["roughness"]), texture=foliage_tex
        )
        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        encoding = GltfEncoding.from_config(ctx.config.get("gltf"))
        tiles = {**by_l3, **{c: [fm] for c, (fm, _) in mid_rows.items()}}
        companion += [row for _, (_, row) in sorted(mid_rows.items())]
        for cell in sorted(tiles):
            uri = content_uri(cell)
            box, size = surface_glb(
                ws.path / uri,
                tiles[cell],
                anchor,
                transformer,
                material,
                "vegetation",
                PROPERTY_KEYS,
                encoding=encoding,
                **(_season_kw() if far else {}),
            )
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
        detail_tiles: dict[Cell, list[dict[str, Any]]] = {}
        inst_qa: dict[str, Any] = {}
        chosen: dict[str, str] = {}
        if inst_trees:
            detail_tiles, inst_qa = self._instanced_detail(
                ctx, ws, inst_cfg, inst_trees, by_l3, grid, anchor, transformer, material,
                encoding, chosen, seasonal=slider, patch_shapes=patch_shapes,
            )  # fmt: skip
            for c in companion:  # the detail model drawn, queryable (ADR 0086)
                if c["feature_id"] in chosen:
                    ch = json.loads(c["style_choices"])
                    ch["detail_model"] = chosen[c["feature_id"]]
                    c["style_choices"] = json.dumps(ch, sort_keys=True)
                    c.update(model_record(chosen[c["feature_id"]]))
            extra: dict[str, list[str]] = {}
            for kids in detail_tiles.values():
                for k in _nested(kids):
                    for fid in k["features"]:
                        extra.setdefault(fid, []).append(k["tile_id"])
            for c in companion:  # the detail tile holds the feature too
                if c["feature_id"] in extra:
                    c["tile_ids"] = sorted(set(c["tile_ids"]) | set(extra[c["feature_id"]]))
            for cell, kids in detail_tiles.items():  # the parent box must hold its children
                contents[cell] = TileContent(
                    contents[cell].uri,
                    Box.union([contents[cell].box, *(k["box"] for k in kids)]),
                )
        spec = LAYERS["vegetation"]
        if mid_on:  # coarse canopy at L1-L2, replaced by the trees at L3 (ADR 0049)
            levels = {int(k): float(v["geometric_error"]) for k, v in mid_cfg["levels"].items()}
            spec = LayerSpec(
                "vegetation", "REPLACE", float(mid_cfg["root_error"]), {**levels, leaf: 0.0}
            )
        doc = layer_tileset(spec, contents, grid, anchor, tiles_version(ctx.config))
        if pheno_site is not None and detail_tiles:
            # flower_flag only where a near tree's model has flowers (§5.4 amendment)
            flowers = any(m in FLOWER_PROFILES for m in chosen.values()) if inst_trees else False
            # ADR 0135: flowering grass tufts are drawn with the same code layout, so
            # the viewer needs the flag when the style gives tufts a flowering share
            flowers = flowers or grass_flowers(style_of(ctx))
            doc["extras"]["phenology"] = phenology.viewer_table(pheno_site, flowers=flowers)
            # the style's dimming of autumn colours (owner, hub #24); absent at 1.0
            value = float((season_cfg or {}).get("autumn_value", 1.0))
            if value != 1.0:
                doc["extras"]["phenology"]["autumn_value"] = value
        if detail_tiles:
            mr = inst_cfg.get("mid_range") or {}
            _attach_detail(
                doc, {content_uri(c): k for c, k in detail_tiles.items()},
                detail_l3_error(inst_cfg),
                distance_to_error(float(mr.get("near_distance_m", 150.0)))
                if mr.get("enabled") else None,
            )  # fmt: skip
        write_json(ws.path / "tileset.json", doc)

        for c in companion:
            c["vertical_datum"] = crs.region().vertical_crs
            c["licence_refs"] = provenance.refs(
                lidar_src,
                provenance.role_ids(ctx.lock, "dem"),
                tree_refs.get(c["feature_id"], ()),
            )
            c["algorithm_version"] = self.algorithm_version
            params: dict[str, Any] = {
                "chm_res_m": cfg["chm_res_m"],
                "classes": list(cfg["classes"]),
            }
            if fallback:
                params = {"chm_res_m": cfg["chm_res_m"], "fallback": cfg["fallback"]}
            c["reconstruction_params"] = json.dumps(params, sort_keys=True)
            c["fallback_reason"] = FALLBACK_REASON if fallback else ""
        companion.sort(key=lambda c: c["feature_id"])
        ids = [c["feature_id"] for c in companion]
        if len(set(ids)) != len(ids):
            dup = sorted(i for i, n in Counter(ids).items() if n > 1)
            raise StageError(f"duplicate vegetation feature ids: {len(dup)}, e.g. {dup[:3]}")
        self._write_companion(ws.path / "_companion.parquet", companion)

        h = np.asarray(tree_heights)
        summary = {
            "trees": len(tree_heights),
            "canopy_patches": n_patches,
            "canopy_patch_area_m2": round(patch_area, 1),
            "tree_height_median_m": round(float(np.median(h)), 2) if len(h) else None,
            "tree_height_p95_m": round(float(np.percentile(h, 95)), 2) if len(h) else None,
            "tree_height_max_m": round(float(h.max()), 2) if len(h) else None,
        }
        crown_area = sum(c["crown_area_m2"] for c in companion if c["feature_type"] == "tree")
        qa = {
            "summary": summary,
            "vegetation_points": sum(r["points"] for r in results.values()),
            "point_selection": "class 1 fallback (plan §6.8)" if fallback else "classes 3-5",
            "tops_detected": sum(r["tops"] for r in results.values()),
            "crowns_below_4m2": sum(r["crowns_too_small"] for r in results.values()),
            "tree_crown_area_m2": round(crown_area, 1),
            "archetypes": dict(sorted(archetype_counts.items())),
            "contexts": {k: context_counts.get(k, 0) for k in vcx.CONTEXTS},
            "context_rules": dict(sorted(rule_counts.items())),
            **({"taxa_drawn": dict(sorted(taxa_drawn.items()))} if taxa_drawn else {}),
            # ADR 0150 part 2: where each tree's species came from, in every build
            "species_source": {
                "trees": dict(sorted(all_sources.items())),
                "share": _shares(all_sources),
                "no_shape_match": weights_no_match + sum(no_shape_match.values()),
            },
            **land_qa(
                species_from_land(ctx),
                land_site,
                species_sources,
                mixes_used,
                no_shape_match,
                recorded_qa(rec_pts, rec_match, rec_qa),
                ranges_qa(site_areas, range_routes, range_dropped, range_no_climate, gap_trees),
            ),
            **({"leaf_habit": dict(sorted(leaf_counts.items()))} if leaf_counts else {}),
            **(
                {
                    "species_areas": {
                        **areas.credit(),
                        "sha256": areas.sha256,
                        "trees": dict(sorted(area_counts.items())),
                    }
                }
                if areas
                else {}
            ),
            **({"instancing": inst_qa} if inst_qa else {}),
            **({"season": {**season, "leaf_off_trees": leaf_off_trees}} if season else {}),
            **(
                {"phenology": {**pheno_site.as_dict(), "trees": dict(sorted(pheno_counts.items()))}}
                if pheno_site is not None
                else {}
            ),
            "in_building_dropped": sum(r.get("in_building", 0) for r in results.values()),
            "hollow_dropped": sum(r.get("hollow_dropped", 0) for r in results.values()),
            "seam_duplicates_dropped": seam_dups,
            "merged_into_canopy": sum(r.get("merged_into_canopy", 0) for r in results.values()),
            "off_street": {
                "moved": sum(r.get("off_street", {}).get("moved", 0) for r in results.values()),
                "dropped": sum(r.get("off_street", {}).get("dropped", 0) for r in results.values()),
            },
            "height_bands": {
                "3-6": int(((h >= 3) & (h < 6)).sum()),
                "6-15": int(((h >= 6) & (h < 15)).sum()),
                ">=15": int((h >= 15).sum()),
            },
            "aoi_area_m2": round(float(aoi.area), 1),
            "mid_canopy": mid_qa,
            "tiles": len(sizes),
            "glb_bytes_max": max(sizes.values()) if sizes else 0,
            "glb_bytes_total": sum(sizes.values()),
        }
        write_json(ws.path / "vegetation_qa.json", qa)
        layer_box = Box.union(c.box for c in contents.values())
        log.info("vegetation done", **summary)
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "vegetation_qa.json",
            **summary,
            # Photo textures in the tree library, credited in ATTRIBUTION.md (ADR 0088)
            **(
                {
                    "asset_credits": [
                        *((inst_qa or {}).get("texture_credits") or ()),
                        *([ranges_mod.asset_credit()] if sum(range_routes.values()) else []),
                    ]
                }
                if (inst_qa and inst_qa.get("texture_credits")) or sum(range_routes.values())
                else {}
            ),
            # A user species-area file is a source of the product (ADR 0104)
            **({"user_sources": [areas.credit()]} if areas else {}),
            # ADR 0150 part 2: the library models the trees use, for the manifest
            **({"tree_models": models_manifest(set(chosen.values()))} if chosen else {}),
            # A shared library is published beside the product (ADR 0086)
            **(
                {"libraries": [{**inst_qa["library"], "store": str(_library_store(ctx))}]}
                if inst_qa and inst_qa["library"]["mode"] == "shared"
                else {}
            ),
        }

    @staticmethod
    def _mid_canopy(
        ctx: BuildContext,
        mid_cfg: Mapping[str, Any],
        cjobs: Mapping[str, Mapping[str, Any]],
        results: Mapping[str, Mapping[str, Any]],
        lidar_src: str,
        mangrove: BaseGeometry | None,
        trees: tuple[Any, Any, Any] | None = None,
        footprints: BaseGeometry | None = None,
        pheno: Sequence[tuple[float, float, float, int]] | None = None,
        observed_fp: Any = None,
    ) -> tuple[dict[Cell, tuple[FeatureMesh, dict[str, Any]]], dict[str, Any]]:
        """Canopy height fields per L1/L2 cell (#52, ADR 0049): one feature per tile,
        ``canopy:<lidar>:<tile id>:0``. With ``pheno`` (tree x, y, crown radius, season
        code), each vertex carries the code of the nearest tree whose crown reaches it
        (ADR 0095)."""

        def tile_hs(cell: Cell) -> str:
            """A canopy tile is observed when the observed footprint holds most of it
            (ADR 0145); otherwise as the lock's source."""
            if observed_fp is None:
                m = provenance.is_modelled(ctx.lock, "lidar")
            else:
                box = shapely.box(*ctx.grid.bounds(cell))
                m = observed_fp.intersection(box).area < 0.5 * box.area
            return provenance.height_source("lidar_percentile", m)

        grid, aoi = ctx.grid, ctx.aoi.nztm
        style = style_of(ctx)
        tree_style = style.section("tree")
        block = float(mid_cfg["block_res_m"])
        min_h = float(mid_cfg.get("min_height_m", 2.0))
        blocks, ext = {}, []
        for step, job in cjobs.items():
            x0, y0, x1, y1 = job["cell"]
            ext.append((x0, y0, x1, y1))
            if results[step].get("mid"):
                blocks[(x0, y1)] = results[step]["mid"]
        e = np.asarray(ext)
        mosaic = Mosaic.build(
            blocks, (e[:, 0].min(), e[:, 1].min(), e[:, 2].max(), e[:, 3].max()), block
        ).without(footprints)
        ft = tree_style.get("foliage_texture")
        repeat_m = float(ft["repeat_m"]) if ft else None
        palettes = {
            "bush": tree_style["crown_palette"],
            "mangrove": (tree_style.get("crown_palette_by_archetype") or {}).get(
                "mangrove", tree_style["crown_palette"]
            ),
        }
        cum = {
            k: (
                np.cumsum([float(c["weight"]) for c in v]) / sum(float(c["weight"]) for c in v),
                np.asarray([hex_rgba(c["colour"]) for c in v], dtype=np.uint8),
            )
            for k, v in palettes.items()
        }
        seed = style.seed("canopy-surface") & 0xFFFFFFFF
        shade = float(mid_cfg.get("shade", 1.0))
        out: dict[Cell, tuple[FeatureMesh, dict[str, Any]]] = {}
        qa: dict[str, Any] = {"levels": {}}
        for key, lv in sorted(mid_cfg["levels"].items(), key=lambda kv: int(kv[0])):
            level = int(key)
            m = mosaic.level(round(float(lv["res_m"]) / block))
            n_tiles = n_tris = 0
            area = 0.0
            for cell in grid.cells_intersecting(level, aoi):
                bounds = grid.bounds(cell)
                sm = surface(m, bounds, min_h)
                if sm is None:
                    continue
                # A colour per node, the same in every tile that shares it.
                r = sm.node[:, 0].astype(np.uint64)
                c = sm.node[:, 1].astype(np.uint64)
                hsh = (r * np.uint64(73856093)) ^ (c * np.uint64(19349663)) ^ np.uint64(seed)
                hsh = (hsh * np.uint64(2654435761)) & np.uint64(0xFFFFFFFF)
                u = hsh.astype(np.float64) / 2.0**32
                rgba = np.empty((len(u), 4), dtype=np.uint8)
                mg = (
                    shapely.contains_xy(mangrove, sm.xyz[:, 0], sm.xyz[:, 1])
                    if mangrove is not None
                    else np.zeros(len(u), dtype=bool)
                )
                for name, sel in (("bush", ~mg), ("mangrove", mg)):
                    cw, cols = cum[name]
                    rgba[sel] = cols[np.minimum(np.searchsorted(cw, u[sel]), len(cols) - 1)]
                # The trees' own crown colours where there are trees (the palette is
                # the fallback), darkened for the crowns' self-shadowing (#52).
                if trees is not None:
                    mean, have = tree_mean_colour(trees, sm.xyz[:, :2], float(lv["res_m"]))
                    rgba[have, :3] = mean[have]
                rgba[:, :3] = np.clip(rgba[:, :3] * shade, 0, 255).astype(np.uint8)
                tid = grid.tile_id(cell)
                row = {
                    "feature_id": f"canopy:{lidar_src}:{tid}:0",
                    "feature_type": "canopy",
                    "class": "canopy_surface",
                    "source_provider": lidar_src,
                    "source_record_id": "",
                    "height_m": round(sm.mean_height, 3),
                    "height_confidence": CONFIDENCE,
                    "height_source": tile_hs(cell),
                    "lod": "n/a",
                    "reconstruction_method": (
                        f"smoothed CHM on a {lv['res_m']} m grid over the DEM (L{level})"
                    ),
                    "synthetic_appearance": 1,
                    "style_profile": style.ref,
                }
                transform = Affine(m.res, 0, bounds[0], 0, -m.res, bounds[3])
                polys = [
                    shapely.geometry.shape(g)
                    for g, v in rasterio.features.shapes(
                        sm.mask.astype(np.uint8), mask=sm.mask, transform=transform
                    )
                    if v
                ]
                geom = shapely.union_all(polys)
                uv = sm.xyz[:, :2] / repeat_m if repeat_m else None
                codes = (
                    season_codes_at(pheno, sm.xyz[:, :2], float(lv["res_m"]))
                    if pheno is not None
                    else None
                )
                fm = FeatureMesh(
                    row, sm.xyz, sm.tris, rgba[0].tolist(), vertex_rgba=rgba, uv=uv,
                    season_codes=codes,
                )  # fmt: skip
                ground = float(np.nanmean(m.ground)) if np.isfinite(m.ground).any() else 0.0
                out[cell] = (
                    fm,
                    {
                        **row,
                        "geometry": geom,
                        "tile_ids": [tid],
                        "ground_elev_m": round(ground, 3),
                        "base_elev_m": round(float(sm.xyz[:, 2].min()), 3),
                        "top_elev_m": round(float(sm.xyz[:, 2].max()), 3),
                        "area_m2": round(sm.canopy_area, 3),
                    },
                )
                n_tiles += 1
                n_tris += len(sm.tris)
                area += sm.canopy_area
            qa["levels"][f"L{level}"] = {
                "res_m": float(lv["res_m"]),
                "tiles": n_tiles,
                "triangles": n_tris,
                "canopy_area_m2": round(area, 1),
            }
        return out, qa

    @staticmethod
    def _instanced_detail(
        ctx: BuildContext,
        ws: Workspace,
        cfg: Mapping[str, Any],
        trees: Mapping[Cell, list[dict[str, Any]]],
        by_l3: Mapping[Cell, list[FeatureMesh]],
        grid: Any,
        anchor: Any,
        transformer: Any,
        material: MaterialSpec,
        encoding: GltfEncoding,
        chosen: dict[str, str] | None = None,
        seasonal: bool = False,
        patch_shapes: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> tuple[dict[Cell, list[dict[str, Any]]], dict[str, Any]]:
        """Instanced detail tiles below each L3 cell (ADR 0082, 0086): its quarters, each
        with the cell's canopy patches there and its trees instanced from the library. A
        quarter over ``max_triangles`` is replaced by its own quarters, down to
        ``max_depth`` levels below L3."""
        from three_dgeo_tiles.crs import enu_to_gltf, nztm_to_enu
        from three_dgeo_tiles.vegetation import flora
        from three_dgeo_tiles.vegetation import instancing as inst

        # photo textures (A2, ADR 0088); None: generated
        mdir, tdir = flora.source_dirs(cfg)
        models = [inst.build_model(m, mdir, inst.GENERATED_MODELS) for m in TREE_MODELS]
        mr_cfg = cfg.get("mid_range") or {}
        mid_range = bool(mr_cfg.get("enabled"))
        if mid_range:  # low-poly twins for the mid-range level (ADR 0101)
            models = models + [inst.mid_model(m) for m in models]
        heights = MODEL_HEIGHTS
        sets = DETAIL_MODELS
        textures = inst.texture_files(tdir)
        if mid_range:
            textures = inst.with_mid_texture(textures)
        lib_cfg = cfg.get("library") or {}
        version = str(lib_cfg.get("version") or inst.LIBRARY_VERSION)
        if mid_range:  # a different library: the plain one stays as it was
            version += f"-mid{inst.MID_VERSION}"
        # The close level (owner, hub #65, 31 December 2026: display speed): middle
        # versions in the quarters, the full models in smaller tiles from close_m
        close_m = float(mr_cfg.get("close_distance_m") or 0.0) if mid_range else 0.0
        # the full models' tiles: the middle quarter's own quarters (1, 64 m), or the same
        # quarter (0, 128 m: a quarter of the tiles, each with more trees), split over budget
        close_split = int(mr_cfg.get("close_split", 1))
        if close_m:
            version += f"-middle{inst.MIDDLE_VERSION}"
        shared = lib_cfg.get("mode", "bundle") == "shared"
        middle_of: dict[str, str] = {}  # full model name: the name drawn at the middle level
        # middle versions kept between builds (seconds to minutes per model)
        middle_cache = ctx.cache_root.parent / "cache" / "middle" if close_m else None
        if close_m and shared:  # a stored library is whole: every middle version up front
            for m in [m for m in models if not m.name.endswith(inst.MID_SUFFIX)]:
                mm = inst.cached_middle_model(m, textures, middle_cache)
                middle_of[m.name] = m.name
                if mm is not None:
                    models.append(dataclasses.replace(mm, name=m.name + inst.MIDDLE_SUFFIX))
                    middle_of[m.name] = m.name + inst.MIDDLE_SUFFIX
        if shared:  # one copy per data dir, published beside the products (ADR 0086)
            store = _library_store(ctx) / version
            lib, digest = inst.store_library(models, store, version, textures)
            # from the layer dir (<product>/layers/vegetation) up to <output>
            lib_dir_uri = f"../../../../libraries/{inst.LIBRARY_ID}/{version}/"
        else:  # only the files the tiles use, written after them (ADR 0149 section 4)
            lib = {m.name: inst.library_model(m) for m in models}
            digest = ""
            lib_dir_uri = f"assets/{inst.LIBRARY_ID}/{version}/"

        def middle_name(name: str) -> str:
            """The model drawn for ``name`` at the middle level, made on first use (the
            reduction takes seconds per model): its middle version, or itself."""
            if name not in middle_of:
                mm = inst.cached_middle_model(lib[name].model, textures, middle_cache)
                if mm is None:
                    middle_of[name] = name
                else:
                    mm = dataclasses.replace(mm, name=name + inst.MIDDLE_SUFFIX)
                    lib[mm.name] = inst.library_model(mm)
                    middle_of[name] = mm.name
            return middle_of[name]

        used: set[str] = set()
        only = cfg.get("only")
        embed = bool(cfg.get("embed", False))
        budget = int(cfg.get("max_triangles", 2_000_000))
        max_depth = int(cfg.get("max_depth", 2))
        out: dict[Cell, list[dict[str, Any]]] = {}
        qa: dict[str, Any] = {
            "library": {"id": inst.LIBRARY_ID, "version": version, "sha256": digest,
                        "mode": "shared" if shared else "bundle"},
            "embed": embed, "max_triangles": budget, "tiles": {}, "over_budget": [],
            # Photo textures to credit with the product (CC BY, ADR 0088). A shared library
            # is whole; a bundled one is written, and credited, after the tiles
            "texture_credits": inst.texture_credits(textures) if shared else [],
        }  # fmt: skip

        def placements_of(inside: list[dict[str, Any]]) -> list[inst.Placement]:
            base = nztm_to_enu(
                np.array([[t["x"], t["y"], t["base"]] for t in inside]), anchor, transformer
            )
            pos = enu_to_gltf(base)
            out_p = []
            for k, t in enumerate(inside):
                rng = np.random.default_rng(
                    int.from_bytes(str(t["row"]["feature_id"]).encode()[-8:], "little")
                )
                names = candidate_models(t, sets, lib)
                name = str(only) if only else inst.choose_model(
                    names, lib, t["height"], t["crown_radius"], rng, heights
                )  # fmt: skip
                if chosen is not None:
                    chosen[str(t["row"]["feature_id"])] = name
                # ADR 0150 part 2: the detail tile's table names the model drawn
                rec = model_record(name)
                t["row"].update(model_name=rec["model_name"], model_version=rec["model_version"])
                out_p.append(
                    inst.Placement(
                        name,
                        (float(pos[k, 0]), float(pos[k, 1]), float(pos[k, 2])),
                        float(rng.uniform(0, 2 * np.pi)),
                        inst.placement_scale(
                            lib[name].model, t["height"], t["crown_radius"], name not in NO_STRETCH
                        ),
                        k,
                        tint=t.get("crown"),
                        leaf_off=bool(t.get("leaf_off")),
                        phenology=int(t.get("phenology") or 0),
                    )
                )
            return out_p

        # ADR 0107: low-vegetation patches drawn as instanced shrubs in the near tiles
        shrub_cfg = dict(cfg.get("patch_shrubs") or {})
        shrub_models = [str(m) for m in shrub_cfg.get("models") or ()]
        # ADR 0107: by default a shrub is its model's opaque low-poly twin (ADR 0101), whose
        # colour matches the far form; "detail" draws the full model (sparse leaf cards,
        # which at shrub size read dark: mostly bark and shaded interior)
        shrub_form = str(shrub_cfg.get("form", "twin"))
        if shrub_form not in ("twin", "detail"):
            raise ValueError("vegetation.instancing.patch_shrubs.form: twin or detail")
        if shrub_form == "twin" and shrub_models:
            if not mid_range:
                raise ValueError(
                    "vegetation.instancing.patch_shrubs: form twin needs mid_range enabled"
                )
            shrub_models = [m + inst.MID_SUFFIX for m in shrub_models]
        missing = [m for m in shrub_models if m not in lib]
        if missing:
            raise ValueError(f"vegetation.instancing.patch_shrubs: unknown models {missing}")
        shrub_spacing = float(shrub_cfg.get("spacing_m", 4.0))
        shrub_min_h = float(shrub_cfg.get("min_height_m", 1.5))
        shrub_overlap = float(shrub_cfg.get("crown_overlap", 0.6))
        # the twins also stand in the mid-range level, so the switch to the slab moves out
        # to the detail distance (ADR 0107); not with full models, which are too heavy
        shrub_mid = shrub_form == "twin" and bool(shrub_cfg.get("mid_range", True))

        def shrub_scale(model: Any, h: float, rad: float) -> tuple[float, float, float]:
            s = h / inst.REF_HEIGHT_M
            k = float(np.clip(rad / max(model.crown_radius_m * s, 1e-6), 0.7, 2.5))
            return (s * k, s, s * k)

        shapes = patch_shapes or {}
        if shrub_models:
            qa["patch_shrubs"] = {"models": shrub_models, "spacing_m": shrub_spacing,
                                  "form": shrub_form, "shrubs": 0}  # fmt: skip

        def shrub_patch(fm: FeatureMesh) -> bool:
            return (
                bool(shrub_models)
                and fm.row.get("class") == "canopy_patch"
                and (str(fm.row["feature_id"]) in shapes)
            )

        def shrubs_of(
            fms: list[FeatureMesh], bounds: tuple[float, float, float, float], first: int
        ) -> tuple[list[inst.Placement], list[Mapping[str, Any]]]:
            """Shrubs on the global lattice inside each patch and ``bounds``; each carries
            its patch's properties (row ``first + k`` of the tile's property table)."""
            pts, rows, meta = [], [], []
            for fm in fms:
                info = shapes[str(fm.row["feature_id"])]
                step = info["step"]
                xy, key = shrub_points(info["geom"], shrub_spacing, bounds)
                if not len(xy):
                    continue
                sample = relief_sampler(step.get("relief"))
                if sample is not None:
                    ground, hgt = sample(xy)
                else:
                    ground = np.full(len(xy), float(step["ground"]))
                    hgt = np.full(len(xy), float(step["height"]))
                keep = np.asarray(hgt) >= shrub_min_h
                for (x, y), k, g, h in zip(
                    xy[keep],
                    key[keep],
                    np.asarray(ground)[keep],
                    np.asarray(hgt)[keep],
                    strict=True,
                ):
                    pts.append((float(x), float(y), float(g) - 0.3))
                    meta.append((int(k), float(h), info["palette"]))
                    rows.append(fm.row)
            if not pts:
                return [], []
            pos = enu_to_gltf(nztm_to_enu(np.array(pts), anchor, transformer))
            out_p = []
            for n, (k, h, palette) in enumerate(meta):
                name = shrub_models[k % len(shrub_models)]
                # crowns a little wider than the lattice, so the cover reads as the patch
                # it stands in for; a shrub may be up to 2.5 x a tree's width at its height
                rad = shrub_overlap * shrub_spacing
                out_p.append(
                    inst.Placement(
                        name,
                        (float(pos[n, 0]), float(pos[n, 1]), float(pos[n, 2])),
                        float((k * 2654435761 % 2**32) / 2**32 * 2 * np.pi),
                        shrub_scale(lib[name].model, h, rad),
                        first + n,
                        tint=palette[(k // 7) % len(palette)] if palette else None,
                    )
                )
            return out_p, rows

        # Archetypes without a detail model (mangrove, palm, the arid forms) keep their
        # merged mesh in the detail tiles.
        kept = kept_archetype(trees, sets)
        qa["kept_archetype"] = len(kept)

        def detail(
            cell: Cell,
            q: Cell,
            bounds: tuple[float, float, float, float],
            depth: int,
            level: str = "full",
        ) -> list[dict[str, Any]]:
            """The detail tiles of ``bounds``. ``level`` "middle": the quarter with the
            middle versions, never split, and its own quarters at the full level as
            children, from ``close_m``; "full": the full models, split over budget."""
            x0, y0, x1, y1 = bounds
            inside = [
                t for t in trees[cell]
                if t["kind"] in sets and x0 <= t["x"] < x1 and y0 <= t["y"] < y1
            ]  # fmt: skip
            inside.sort(key=lambda t: str(t["row"]["feature_id"]))
            placements = placements_of(inside) if inside else []
            middle = level == "middle"
            if middle:
                placements = [
                    dataclasses.replace(p, model=middle_name(p.model)) for p in placements
                ]
            shrub_fms = sorted(
                (fm for fm in by_l3.get(cell, ()) if shrub_patch(fm)),
                key=lambda fm: str(fm.row["feature_id"]),
            )
            shrubs, shrub_rows = shrubs_of(shrub_fms, bounds, len(inside))
            tris = inst.tile_triangles(placements + shrubs, lib)
            if not middle and tris > budget and depth < max_depth:
                hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
                kids = []
                for c in q.children():
                    cx = x0 + (c.ix - 2 * q.ix) * hx
                    cy = y0 + (c.iy - 2 * q.iy) * hy
                    kids += detail(cell, c, (cx, cy, cx + hx, cy + hy), depth + 1)
                return kids
            if tris > budget:
                qa["over_budget"].append({"tile": grid.tile_id(q), "triangles": tris})
            # canopy patches, and trees whose archetype has no model, stay merged
            patches = [
                fm for fm in by_l3.get(cell, ())
                if (fm.row["feature_type"] == "canopy" or str(fm.row["feature_id"]) in kept)
                and not shrub_patch(fm)
                and x0 <= float(fm.xyz[:, 0].mean()) < x1
                and y0 <= float(fm.xyz[:, 1].mean()) < y1
            ]  # fmt: skip
            uris, boxes, sizes = [], [], {}
            tag = ".middle" if middle else ""
            if patches:
                uri = f"tiles/{q.path}{tag}.patches.glb"
                box, size = surface_glb(
                    ws.path / uri, patches, anchor, transformer, material,
                    "vegetation", PROPERTY_KEYS, encoding=encoding,
                    **(_season_kw() if seasonal else {}),
                )  # fmt: skip
                uris.append(uri)
                boxes.append(box)
                sizes[uri] = size
            if inside or shrubs:
                rows = [
                    {key: r[key] for key in PROPERTY_KEYS if r.get(key) is not None}
                    for r in [t["row"] for t in inside] + list(shrub_rows)
                ]
                uri = f"tiles/{q.path}{tag}.trees.glb"
                depth_up = "../" * (len(Path(uri).parts) - 1)
                box, size = inst.instanced_glb(
                    ws.path / uri, placements + shrubs, rows, lib,
                    library_uri=f"{depth_up}{lib_dir_uri}", embed=embed, texture_set=textures,
                    seasonal=seasonal, roughness=material.roughness,
                    blossom_cards=inst.blossom_cards(TREE_MODELS),  # near models (level 2)
                    fruits=FRUIT_PROFILES,  # near models (§5.4 amendment, 0.118.0)
                    flowers=FLOWER_PROFILES,  # near models (§5.4 amendment, hub #47)
                    used=used,
                )  # fmt: skip
                uris.append(uri)
                boxes.append(box)
                sizes[uri] = size
                qa["tiles"][uri] = {"trees": len(inside), "bytes": size, "triangles": tris}
                if middle:
                    qa["tiles"][uri]["middle"] = True
                if shrubs and not middle:
                    qa["tiles"][uri]["shrubs"] = len(shrubs)
                    qa["patch_shrubs"]["shrubs"] += len(shrubs)
            if not uris:
                return []
            fids = {str(t["row"]["feature_id"]) for t in inside}
            fids |= {str(fm.row["feature_id"]) for fm in patches}
            fids |= {str(r["feature_id"]) for r in shrub_rows}
            entry: dict[str, Any] = {
                "uris": uris,
                "box": Box.union(boxes),
                "sizes": sizes,
                "tile_id": grid.tile_id(q),
                "features": sorted(fids),
            }
            kids = []
            if middle and not close_split:  # the full models in the same quarter
                kids = detail(cell, q, bounds, depth)
            elif middle:  # the full models in its own quarters, from close_m
                hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
                for c in q.children():
                    cx = x0 + (c.ix - 2 * q.ix) * hx
                    cy = y0 + (c.iy - 2 * q.iy) * hy
                    kids += detail(cell, c, (cx, cy, cx + hx, cy + hy), depth + 1)
            if middle and kids:
                entry["children"] = kids
                entry["error"] = distance_to_error(close_m)
                entry["box"] = Box.union([entry["box"], *(k["box"] for k in kids)])
            return [entry]  # fmt: skip

        # ADR 0101 amendment: two colours per model over the whole site at mid range
        mid_tint: dict[str, dict[str, str]] = {}
        # the trees are placed once for the count and drawn from the same placements
        mid_trees: dict[Cell, tuple[list[dict[str, Any]], list[inst.Placement]]] = {}
        if mid_range:
            shades: dict[str, Counter[str]] = {}
            for cell in sorted(trees):
                own = sorted(
                    (t for t in trees[cell] if t["kind"] in sets),
                    key=lambda t: str(t["row"]["feature_id"]),
                )
                mid_trees[cell] = own, placements_of(own) if own else []
                for p in mid_trees[cell][1]:
                    if p.tint:
                        shades.setdefault(p.model, Counter())[p.tint] += 1
            mid_tint = {name: mid_tints.two_tints(n) for name, n in shades.items()}

        def mid_content(cell: Cell) -> dict[str, Any]:
            """The mid-range level of an L3 cell (ADR 0101): all its trees as low-poly
            twins, with its canopy patches and the trees kept merged."""
            inside, placed = mid_trees.pop(cell)
            placements = [
                dataclasses.replace(
                    p,
                    model=p.model + inst.MID_SUFFIX,
                    tint=mid_tint.get(p.model, {}).get(p.tint or "", p.tint),
                )
                for p in placed
            ]
            shrubs: list[inst.Placement] = []
            shrub_rows: list[Mapping[str, Any]] = []
            if shrub_mid:
                shrub_fms = sorted(
                    (fm for fm in by_l3.get(cell, ()) if shrub_patch(fm)),
                    key=lambda fm: str(fm.row["feature_id"]),
                )
                shrubs, shrub_rows = shrubs_of(shrub_fms, grid.bounds(cell), len(inside))
            patches = [
                fm for fm in by_l3.get(cell, ())
                if (fm.row["feature_type"] == "canopy" or str(fm.row["feature_id"]) in kept)
                and not (shrub_mid and shrub_patch(fm))
            ]  # fmt: skip
            uris, boxes, sizes = [], [], {}
            if patches:
                uri = f"tiles/{cell.path}.mid.patches.glb"
                box, size = surface_glb(
                    ws.path / uri, patches, anchor, transformer, material,
                    "vegetation", PROPERTY_KEYS, encoding=encoding,
                    **(_season_kw() if seasonal else {}),
                )  # fmt: skip
                uris.append(uri)
                boxes.append(box)
                sizes[uri] = size
            if inside or shrubs:
                rows = [
                    {key: r[key] for key in PROPERTY_KEYS if r.get(key) is not None}
                    for r in [t["row"] for t in inside] + list(shrub_rows)
                ]
                uri = f"tiles/{cell.path}.mid.trees.glb"
                depth_up = "../" * (len(Path(uri).parts) - 1)
                box, size = inst.instanced_glb(
                    ws.path / uri, placements + shrubs, rows, lib,
                    library_uri=f"{depth_up}{lib_dir_uri}", embed=embed, texture_set=textures,
                    seasonal=seasonal, roughness=material.roughness, used=used,
                )  # fmt: skip
                uris.append(uri)
                boxes.append(box)
                sizes[uri] = size
                qa["tiles"][uri] = {
                    "trees": len(inside), "bytes": size, "mid": True,
                    "triangles": inst.tile_triangles(placements + shrubs, lib),
                }  # fmt: skip
                if shrubs:
                    qa["tiles"][uri]["shrubs"] = len(shrubs)
                    qa["patch_shrubs"]["mid_shrubs"] = qa["patch_shrubs"].get(
                        "mid_shrubs", 0
                    ) + len(shrubs)
            fids = {str(t["row"]["feature_id"]) for t in inside}
            fids |= {str(fm.row["feature_id"]) for fm in patches}
            fids |= {str(r["feature_id"]) for r in shrub_rows}
            return {"uris": uris, "box": Box.union(boxes), "sizes": sizes, "mid": True,
                    "tile_id": grid.tile_id(cell), "features": sorted(fids)}  # fmt: skip

        for cell in sorted(trees):
            px0, py0, px1, _py1 = grid.bounds(cell)
            half = (px1 - px0) / 2  # the grid stops at L3: quarters from the parent
            kids = []
            for q in cell.children():
                x0 = px0 + (q.ix - 2 * cell.ix) * half
                y0 = py0 + (q.iy - 2 * cell.iy) * half
                kids += detail(
                    cell, q, (x0, y0, x0 + half, y0 + half), 0, "middle" if close_m else "full"
                )
            if mid_range and kids:
                kids.append(mid_content(cell))
            out[cell] = kids
        if not shared:
            qa["library"]["sha256"], qa["texture_credits"] = inst.write_used_library(
                lib, ws.path / lib_dir_uri, version, textures, used
            )
        tiles = qa["tiles"].values()
        qa["summary"] = {
            "detail_tiles": len(qa["tiles"]),
            "trees": sum(t["trees"] for t in tiles if not t.get("mid") and not t.get("middle")),
            "middle_tiles": sum(1 for t in tiles if t.get("middle")),
            "mid_tiles": sum(1 for t in tiles if t.get("mid")),
            "max_triangles_per_tile": max((t["triangles"] for t in tiles), default=0),
            "max_bytes_per_tile": max((t["bytes"] for t in tiles), default=0),
        }
        return out, qa

    @staticmethod
    def _contexts(
        cfg: Mapping[str, Any],
        upstream: Mapping[str, StageResult],
        trees: list[dict[str, Any]],
        mangrove: BaseGeometry | None,
    ) -> tuple[list[str], list[str | None]]:
        """The vegetation context (ADR 0073) and context label of each tree, in the
        order given."""
        if not trees:
            return [], []
        if not cfg:
            return ["other"] * len(trees), [None] * len(trees)
        feats, ctx_res = upstream["features"], upstream.get("context")
        xy = np.asarray(
            [[t.get("peak_x", t["x"]), t.get("peak_y", t["y"])] for t in trees], dtype=float
        )
        radius = np.asarray([t["crown_radius"] for t in trees], dtype=float)
        height = np.asarray([t["height"] for t in trees], dtype=float)

        def records(res: StageResult | None, name: str | None) -> list[dict[str, Any]]:
            if res is None or not name or not (res.dir / name).is_file():
                return []
            cols = ["class", "subtype", "geometry"]
            df = gpd.read_parquet(res.dir / name)
            rows: list[dict[str, Any]] = df[[c for c in cols if c in df.columns]].to_dict("records")
            return rows

        def feature_file(key: str) -> str | None:
            out = feats.outputs.get(key)
            return str(out["file"]) if isinstance(out, Mapping) else None

        trans = upstream.get("transport")
        roads = records(trans, str(trans.outputs.get("companion", "")) if trans else None)
        labels = labels_at(ctx_res, shapely.points(xy).tolist())
        wet_cell = None
        if ctx_res is not None and (ctx_res.dir / str(ctx_res.outputs.get("cells", ""))).is_file():
            cells = gpd.read_parquet(ctx_res.dir / str(ctx_res.outputs["cells"]))
            # without WorldCover in the lock, the cells have no WorldCover shares
            share = cells.get("wc_wetland_share")
            wet = cells[share >= float(cfg["wet_cell_share"])] if share is not None else cells[:0]
            if len(wet):
                area = shapely.union_all(wet.geometry.values)
                wet_cell = np.asarray(shapely.contains_xy(area, xy[:, 0], xy[:, 1]), dtype=bool)
        contexts = vcx.classify(
            xy,
            radius,
            height,
            labels,
            mangrove=mangrove,
            areas=vcx.mapped_areas(records(feats, feature_file("land"))),
            riparian=vcx.water_reach(
                records(feats, feature_file("water")), float(cfg["riparian_m"])
            ),
            street=vcx.street_reach(roads, float(cfg["street_m"])),
            street_row=vcx.street_reach(roads, float(cfg["street_row_m"])),
            wet_cell=wet_cell,
            cfg=cfg,
        )
        return contexts, labels

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        for name in ("species_source", *MODEL_FIELDS):  # ADR 0150 part 2: always strings
            if name not in table.column_names:
                table = table.append_column(name, pa.nulls(len(table), pa.string()))
            elif table.schema.field(name).type != pa.string():
                i = table.column_names.index(name)
                table = table.set_column(i, name, table.column(name).cast(pa.string()))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")
