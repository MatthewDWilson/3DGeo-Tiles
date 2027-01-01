# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``terrain`` stage (plan §6.4): textured, skirted RTIN tiles at L0-L3.

Every grid cell intersecting the AOI, at every level, becomes one GLB with a single
feature ``terrain:<tile id>``. Each cell is a resumable step run in a worker process.
After the cells, the L3 meshes are checked against LiDAR ground points (class 2), an
independent check of the vertical chain (thresholds in ``terrain.qa``).
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pandas as pd
import pdal
import rasterio
import shapely
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import street_width
from three_dgeo_tiles.crs import Anchor, enu_to_gltf, make_anchor, nztm_to_enu, vertical_transformer
from three_dgeo_tiles.detail import (
    DETAIL_VERSION,
    east_tangents,
    level_normals,
    normal_map_png,
    repeats,
)
from three_dgeo_tiles.gltf.metadata import build_property_table
from three_dgeo_tiles.gltf.writer import (
    GltfEncoding,
    MaterialSpec,
    PrimitiveSpec,
    TextureSlot,
    TextureSpec,
    write_glb,
)
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageError,
    StageResult,
    Workspace,
    style_of,
)
from three_dgeo_tiles.prepare.rasters import NODATA
from three_dgeo_tiles.terrain.ground import CONTACT_SHADOW_VERSION, cell_ground, material_of
from three_dgeo_tiles.terrain.mesh import (
    Mesh,
    MeshSampler,
    add_skirts,
    clip_to_polygon,
    fill_nodata,
    lower_to_ceiling,
    martini_mesh,
    sample_nodes,
    texcoords,
)
from three_dgeo_tiles.terrain.parking import PAVED_CLASSES, bay_lines, large_vehicle
from three_dgeo_tiles.terrain.texture import cell_image, encode_jpeg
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

log = get_logger(__name__)

#: |residual| histogram for the LiDAR check: 1 mm bins up to this many metres.
HIST_MAX_M = 5.0
HIST_BINS = 5000
#: Area acceptance of the exact clip (plan §6.4 step 3).
AREA_TOL = 0.005

TERRAIN_MATERIAL = MaterialSpec("terrain", unlit=True, textured=True)
UNTEXTURED_MATERIAL = MaterialSpec("terrain", base_color=(0.6, 0.6, 0.55, 1.0), unlit=True)


def detail_material(detail: Mapping[str, Any], width_m: float, height_m: float) -> MaterialSpec:
    """The lit terrain material of a tile ``width_m`` x ``height_m``: the tile's own
    texture, and the style's tiling grain as a normal map on the same UV set, repeated
    with ``KHR_texture_transform`` (ADR 0110). ``self_lit`` shows that share of the
    texture unshaded, which makes up for lit terrain being darker than unlit."""
    period = float(detail["period_m"])
    grain = normal_map_png(
        int(detail.get("px", 64)), period, float(detail["relief_m"]), int(detail.get("seed", 0))
    )
    slot = TextureSlot(
        TextureSpec(grain, "image/png", repeat=True),
        scale=(repeats(width_m, period), repeats(height_m, period)),
    )
    lit = detail.get("self_lit")
    return MaterialSpec(
        "terrain",
        roughness=1.0,
        textured=True,
        normal_texture=slot,
        self_lit=(float(lit[0]), float(lit[1]), float(lit[2])) if lit else None,
    )


def anchor_for(ctx: BuildContext) -> Anchor:
    """The shared anchor (plan §5.1): AOI centroid at H = 0 m NZVD2016."""
    c = ctx.aoi.nztm.centroid
    return make_anchor(float(c.x), float(c.y), vertical_transformer())


def mesh_npz_path(stage_dir: Path, cell: Cell) -> Path:
    return stage_dir / "_mesh" / f"{cell.path}.npz"


def load_cell_mesh(path: Path) -> Mesh:
    """The unclipped RTIN mesh of a cell (saved for QA and tests)."""
    d = np.load(path)
    c, r = d["cr"][:, 0].astype(np.int64), d["cr"][:, 1].astype(np.int64)
    x0, y1, step = (float(v) for v in d["origin"])
    xyz = np.column_stack([x0 + c * step, y1 - r * step, d["z"].astype(np.float64)])
    return Mesh(xyz, d["tris"].astype(np.int64))


def street_corridors(
    feats: StageResult, widths: Mapping[str, float], cfg: Mapping[str, Any], aoi: BaseGeometry
) -> BaseGeometry:
    """The extra corridor of the measured streets that are wider than the fixed road
    corridor (ADR 0128): half the measured width plus a margin each side."""
    road_m = float(cfg.get("road_buffer_m", 8.0))
    wide = {
        fid: w / 2 + street_width.CORRIDOR_MARGIN_M
        for fid, w in widths.items()
        if w / 2 + street_width.CORRIDOR_MARGIN_M > road_m
    }
    if not wide or not cfg.get("enabled", True):
        return shapely.Polygon()
    gdf = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
    gdf = gdf[gdf["feature_id"].astype(str).isin(wide)]
    halo = aoi.buffer(max(wide.values()))
    parts = [
        shapely.buffer(shapely.intersection(g, halo), wide[str(fid)])
        for fid, g in zip(gdf["feature_id"], gdf.geometry.values, strict=True)
    ]
    return shapely.union_all(parts) if parts else shapely.Polygon()


def corridors(feats: StageResult, cfg: Mapping[str, Any], aoi: BaseGeometry) -> BaseGeometry:
    """Where surfaces are draped on the leaf terrain: every transport line buffered by
    ``road_buffer_m`` and every water polygon or line buffered by ``water_buffer_m``
    (generous fixed widths, so terrain does not depend on the style; ADR 0030)."""
    if not cfg.get("enabled", True):
        return shapely.Polygon()
    road_m, water_m = float(cfg.get("road_buffer_m", 8.0)), float(cfg.get("water_buffer_m", 5.0))
    halo = aoi.buffer(max(road_m, water_m))
    parts = []
    for kind, width in (("transport", road_m), ("water", water_m)):
        if kind not in feats.outputs:
            continue
        gdf = gpd.read_parquet(feats.dir / feats.outputs[kind]["file"])
        geoms = shapely.intersection(gdf.geometry.values, halo)
        geoms = geoms[~shapely.is_empty(geoms)]
        if len(geoms):
            parts.append(shapely.union_all(shapely.buffer(geoms, width)))
    return shapely.union_all(parts) if parts else shapely.Polygon()


def measured_street_widths(
    feats: StageResult, dem_path: Path, road: Mapping[str, Any], out_dir: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Measures the streets' widths from the ground model (ADR 0128), writes them to
    ``street_widths.parquet`` in ``out_dir`` and returns the rows and the summary."""
    settings = street_width.settings_of(road)
    assert settings is not None
    reach = settings["reach_m"] + 2.0
    records = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]).to_dict("records")
    with rasterio.open(dem_path) as ds:

        def sampler_for(part: Any) -> street_width.Sampler:
            x0, y0, x1, y1 = part.bounds
            win = (
                from_bounds(x0 - reach, y0 - reach, x1 + reach, y1 + reach, ds.transform)
                .round_offsets()
                .round_lengths()
            )
            z = ds.read(1, window=win, boundless=True, fill_value=NODATA).astype(np.float64)
            z[z == NODATA] = np.nan
            if ds.nodata is not None:
                z[z == ds.nodata] = np.nan
            return street_width.grid_sampler(z, ds.window_transform(win))

        rows, summary = street_width.measure_streets(records, sampler_for, road)
    cols = {
        "feature_id": "string",
        "width_m": "float64",
        "class_width_m": "float64",
        "left_m": "float64",
        "right_m": "float64",
        "parts": "int32",
        "sections": "int32",
    }
    frame = pd.DataFrame({c: [r[c] for r in rows] for c in cols}).astype(cols)
    frame.to_parquet(out_dir / street_width.FILE, index=False)
    return rows, summary


def water_burns(
    feats: StageResult, dem_path: Path, aoi: BaseGeometry
) -> list[tuple[BaseGeometry, float]]:
    """(area, height) pairs where the terrain is lowered under water that the features
    stage extended from WorldCover (ADR 0097 amendment): each body's added area, lowered
    to the median DEM under the body's mapped part (its bed). Without this the land that
    the DEM has there (GLO-30 at Mamirauá) would hide the extended river. Empty for
    products without extensions."""
    if "water_extensions" not in feats.outputs:
        return []
    from rasterio.mask import mask as raster_mask

    ext = gpd.read_parquet(feats.dir / feats.outputs["water_extensions"]["file"])
    water = gpd.read_parquet(feats.dir / feats.outputs["water"]["file"])
    bodies = dict(zip(water["feature_id"], water.geometry, strict=True))
    out = []
    with rasterio.open(dem_path) as ds:
        box = shapely.box(*ds.bounds)
        for fid, piece in sorted(zip(ext["feature_id"], ext.geometry, strict=True)):
            mapped = shapely.intersection(shapely.difference(bodies[fid], piece), box)
            if mapped.is_empty or not piece.intersects(aoi.buffer(100.0)):
                continue
            vals, _ = raster_mask(ds, [mapped], crop=True, filled=False)
            v = vals.compressed()
            v = v[np.isfinite(v) & (v != NODATA)]
            if len(v):
                out.append((piece, float(np.median(v))))
    return out


#: Cells outside a lowered extension that ramp down to it, so the bank is not a cliff.
BURN_RAMP_CELLS = 2


def burn_dem(
    dem: npt.NDArray[np.float32], valid: npt.NDArray[np.bool_], transform: Any,
    area: BaseGeometry, z: float,
) -> npt.NDArray[np.float32]:  # fmt: skip
    """``dem`` lowered to ``z`` inside ``area``, and ramped linearly back to the DEM over
    the ``BURN_RAMP_CELLS`` cells outside it; only ever lowered."""
    from scipy.ndimage import distance_transform_edt

    inside = ~geometry_mask([area], out_shape=dem.shape, transform=transform)
    if not inside.any():
        return dem
    d = np.asarray(distance_transform_edt(~inside), dtype=np.float32)
    t = np.clip(d / (BURN_RAMP_CELLS + 1), 0.0, 1.0)
    target = np.float32(z) + t * (dem - np.float32(z))
    out = np.where(valid & (t < 1.0), np.minimum(dem, target), dem)
    return out.astype(np.float32)


def _burn_job(
    burns: list[tuple[BaseGeometry, float]], bounds: tuple[float, float, float, float]
) -> dict[str, Any]:
    """The cell job's ``burn`` entry, only where an extension reaches the cell, so other
    jobs are unchanged."""
    out = [(w, z) for g, z in burns if (w := _clip_hex(g, bounds))]
    return {"burn": out} if out else {}


def _clip_hex(
    geom: BaseGeometry, bounds: tuple[float, float, float, float], margin: float = 2.0
) -> str:
    piece = shapely.intersection(geom, shapely.box(*bounds).buffer(margin))
    return "" if piece.is_empty else shapely.to_wkb(piece, hex=True)


def ground_inputs(
    feats: StageResult, spec: Mapping[str, Any], aoi: BaseGeometry
) -> tuple[list[tuple[BaseGeometry, str]], BaseGeometry]:
    """(land shapes with their material, evidence mask) for the procedural ground
    (ADR 0033). Water polygons are material ``water``; the mask covers building
    footprints, roads and water (cars, roofs, reflections)."""
    halo = aoi.buffer(float(spec["mask_road_m"]) + 50.0)
    shapes: list[tuple[BaseGeometry, str]] = []
    if "land" in feats.outputs:
        land = gpd.read_parquet(feats.dir / feats.outputs["land"]["file"])
        for sub, cls, geom in zip(land["subtype"], land["class"], land.geometry, strict=True):
            mat = material_of(sub, cls, spec["land"])
            if mat is not None:
                shapes.append((shapely.intersection(geom, halo), mat))
    parts = []
    if "water" in feats.outputs:
        water = gpd.read_parquet(feats.dir / feats.outputs["water"]["file"])
        for kind, geom in zip(water["geometry_kind"], water.geometry, strict=True):
            if kind == "polygon":
                shapes.append((shapely.intersection(geom, halo), "water"))
                parts.append(geom)
            else:
                parts.append(shapely.buffer(geom, 3.0))
    if "buildings" in feats.outputs:
        b = gpd.read_parquet(feats.dir / feats.outputs["buildings"]["file"])
        parts.extend(shapely.buffer(b.geometry.values, float(spec["mask_footprint_m"])))
    if "transport" in feats.outputs:
        t = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
        parts.extend(shapely.buffer(t.geometry.values, float(spec["mask_road_m"])))
    geoms = shapely.intersection(np.asarray(parts, dtype=object), halo) if parts else []
    mask = shapely.union_all(geoms) if len(geoms) else shapely.Polygon()
    shapes = [(g, m) for g, m in shapes if not g.is_empty]
    return shapes, mask


def car_park_bays(
    feats: StageResult, spec: Mapping[str, Any], aoi: BaseGeometry
) -> BaseGeometry | None:
    """Bay-line polygons for the car parks in ``land.parquet`` (issue #31), or None
    without a ``ground.parking`` style section."""
    park = spec.get("parking")
    if not park or "land" not in feats.outputs:
        return None
    land = gpd.read_parquet(feats.dir / feats.outputs["land"]["file"])
    sel = land["class"].isin(PAVED_CLASSES) & land.intersects(aoi.buffer(50.0))
    props = land["source_properties"] if "source_properties" in land else [None] * len(land)
    big = [large_vehicle(p) for p in props]  # #43: bus and lorry bays keep their length
    land["large"] = big
    lots = sorted(
        zip(
            land.loc[sel, "feature_id"],
            land.geometry[sel],
            land.loc[sel, "class"],
            land.loc[sel, "large"],
            strict=True,
        )
    )
    obstacles: BaseGeometry = shapely.Polygon()
    if "buildings" in feats.outputs:
        b = gpd.read_parquet(feats.dir / feats.outputs["buildings"]["file"])
        b = b[b.intersects(aoi.buffer(50.0))]
        obstacles = shapely.union_all(shapely.buffer(b.geometry.values, float(park["obstacle_m"])))
    return bay_lines([(g, str(c), bool(b)) for _, g, c, b in lots], obstacles, park)


def terrain_cell(job: dict[str, Any]) -> dict[str, Any]:
    """Build one terrain tile. Runs in a worker process."""
    bounds = tuple(job["bounds"])
    x0, y0, x1, y1 = bounds
    aoi = shapely.from_wkt(job["aoi_wkt"])
    target = aoi.intersection(shapely.box(*bounds))
    if target.area <= 0:
        return {"empty": True}

    # 1. Node grid, bilinear from the 1 m DEM (gaps filled from the nearest value).
    with rasterio.open(job["dem"]) as ds:
        res = float(ds.res[0])
        win = from_bounds(x0 - 2 * res, y0 - 2 * res, x1 + 2 * res, y1 + 2 * res, ds.transform)
        win = win.round_offsets().round_lengths()
        dem = ds.read(1, window=win, boundless=True, fill_value=NODATA).astype(np.float32)
        wt = ds.window_transform(win)
    valid = (dem != NODATA) & np.isfinite(dem)
    for wkb, z in job.get("burn", ()):  # under water extended from WorldCover (ADR 0097)
        dem = burn_dem(dem, valid, wt, shapely.from_wkb(bytes.fromhex(wkb)), float(z))
    grid = sample_nodes(fill_nodata(dem, valid), wt.c, wt.f, res, bounds, job["n"])

    # 2. RTIN mesh. A coarse (non-leaf) mesh is lowered to the DEM inside road and
    #    water corridors, so it never covers surfaces draped on the leaf (ADR 0030).
    mesh, cr = martini_mesh(grid, job["max_error"])
    lowered = 0.0
    if job.get("under_wkb"):
        under = shapely.from_wkb(bytes.fromhex(job["under_wkb"]))
        m = ~geometry_mask([under], out_shape=dem.shape, transform=wt, all_touched=True) & valid
        r_u, c_u = np.nonzero(m)
        mesh, lowered = lower_to_ceiling(
            mesh, wt.c + (c_u + 0.5) * res, wt.f - (r_u + 0.5) * res, dem[r_u, c_u].astype(float)
        )
    # Its measured error against the DEM over AOI ∩ cell (after any lowering).
    inside = ~geometry_mask([target], out_shape=dem.shape, transform=wt, all_touched=False)
    rows, cols = np.nonzero(inside & valid)
    px, py = wt.c + (cols + 0.5) * res, wt.f - (rows + 0.5) * res
    dev = np.abs(MeshSampler(mesh)(px, py) - dem[rows, cols])
    measured = float(np.nanmax(dev)) if len(dev) else 0.0

    # 3-4. Exact AOI clip, then skirts on the cell edges.
    clipped = clip_to_polygon(mesh, aoi)
    area, target_area = clipped.area_2d(), float(target.area)
    depth = max(job["skirt_min_m"], 2.0 * measured)
    final, skirt_edges = add_skirts(clipped, bounds, depth)

    # 5-6. ENU/glTF positions, UVs and texture; one feature per tile.
    enu = nztm_to_enu(final.xyz, Anchor(**job["anchor"]), vertical_transformer())
    texture = None
    ground_qa: dict[str, float] = {}
    if job.get("ground"):
        rgb, ground_qa = cell_ground(job, bounds, job["texture_px"], aoi)
        texture = encode_jpeg(rgb, job["jpeg_quality"])
    elif job["ortho"]:
        rgb = cell_image(Path(job["ortho"]), bounds, job["texture_px"], aoi)
        texture = encode_jpeg(rgb, job["jpeg_quality"])
    spec = PrimitiveSpec(
        positions=enu_to_gltf(enu),
        indices=final.tris,
        feature_ids=np.zeros(len(final.xyz), dtype=np.int64),
        texcoords=texcoords(final.xyz[:, :2], bounds) if texture else None,
        material=TERRAIN_MATERIAL if texture else UNTEXTURED_MATERIAL,
        label="terrain",
    )
    detail = (job.get("ground") or {}).get("spec", {}).get("detail")
    if detail and texture:
        # Lit terrain with a tiling normal map (ADR 0110; plan §5.4 as amended, P2-30).
        # Normals point straight up: the slopes are not shaded, as on unlit terrain,
        # and the same normal and tangent at every vertex compress to almost nothing.
        spec.normals = level_normals(len(spec.positions))
        spec.tangents = east_tangents(len(spec.positions))
        spec.material = detail_material(detail, x1 - x0, y1 - y0)
    size = write_glb(
        Path(job["glb"]),
        [spec],
        build_property_table([job["row"]]),
        texture=texture,
        # Terrain positions stay FLOAT: its texture coordinates must stay an exact
        # affine function of them (alignment QA, 0.01 px), and quantization saves ~1% on
        # a layer that is mostly JPEG (ADR 0026). meshopt still applies.
        encoding=GltfEncoding(
            quantize=False, meshopt=GltfEncoding.from_config(job.get("gltf")).meshopt
        ),
    )

    npz = Path(job["npz"])
    npz.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        npz,
        cr=cr.reshape(-1, 2),
        tris=mesh.tris.astype(np.uint32),
        z=mesh.xyz[:, 2].astype(np.float32),
        origin=np.array([grid.x0, grid.y1, grid.step]),
    )
    box = Box.from_points(enu)
    return {
        "empty": False,
        "uri": job["uri"],
        "box": [list(box.min), list(box.max)],
        "measured_error_m": round(measured, 4),
        "dev_p99_m": round(float(np.nanpercentile(dev, 99)), 4) if len(dev) else 0.0,
        "martini_max_error_m": job["max_error"],
        "lowered_max_m": round(lowered, 4),
        "skirt_depth_m": round(depth, 4),
        "skirt_edges": skirt_edges,
        "vertices": len(final.xyz),
        "triangles": len(final.tris),
        "area_m2": round(area, 3),
        "target_area_m2": round(target_area, 3),
        "glb_bytes": size,
        "texture_bytes": len(texture) if texture else 0,
        **ground_qa,
    }


def lidar_residuals(job: dict[str, Any]) -> dict[str, Any]:
    """Residuals (mesh - point) of LiDAR ground points inside the AOI against the L3
    meshes. Runs in a worker process; returns a |residual| histogram and sums."""
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": job["laz"]},
                {"type": "filters.range", "limits": "Classification[2:2]"},
            ]
        )
    )
    pipe.execute()
    a = pipe.arrays[0]
    x, y, z = (a[k].astype(np.float64) for k in ("X", "Y", "Z"))
    aoi = shapely.from_wkt(job["aoi_wkt"])
    shapely.prepare(aoi)
    keep = shapely.contains_xy(aoi, x, y)
    x, y, z = x[keep], y[keep], z[keep]
    size = job["cell_size"]
    ix, iy = np.floor(x / size).astype(np.int64), np.floor(y / size).astype(np.int64)
    hist = np.zeros(HIST_BINS + 1, dtype=np.int64)
    per_cell: dict[str, list[float]] = {}
    total = {"n": 0, "sum": 0.0, "sumsq": 0.0, "outside_mesh": 0, "n_in": 0, "sumsq_in": 0.0}
    limit = float(job.get("outlier_m", 1.0))
    for cx, cy in sorted(set(zip(ix.tolist(), iy.tolist(), strict=True))):
        key = f"{job['level']}/{cx}_{cy}"
        sel = (ix == cx) & (iy == cy)
        npz = job["meshes"].get(key)
        if npz is None:
            total["outside_mesh"] += int(sel.sum())
            continue
        r = MeshSampler(load_cell_mesh(Path(npz)))(x[sel], y[sel]) - z[sel]
        ok = np.isfinite(r)
        total["outside_mesh"] += int((~ok).sum())
        r = r[ok]
        b = np.minimum((np.abs(r) / HIST_MAX_M * HIST_BINS).astype(np.int64), HIST_BINS)
        hist += np.bincount(b, minlength=HIST_BINS + 1)
        total["n"] += len(r)
        total["sum"] += float(r.sum())
        total["sumsq"] += float((r * r).sum())
        inside = np.abs(r) <= limit
        total["n_in"] += int(inside.sum())
        total["sumsq_in"] += float((r[inside] ** 2).sum())
        per_cell[key] = [len(r), float(r.sum()), float((r * r).sum()), float((~inside).sum())]
    return {**total, "hist": hist.tolist(), "per_cell": per_cell}


def summarise_residuals(parts: list[Mapping[str, Any]], outlier_m: float = 1.0) -> dict[str, Any]:
    """All-points statistics, and (ADR 0043, #49 option B) the statistics of the points
    within ``outlier_m`` of the mesh plus the share beyond it."""
    hist = np.zeros(HIST_BINS + 1, dtype=np.int64)
    n, s, ss, outside, n_in, ss_in = 0, 0.0, 0.0, 0, 0, 0.0
    cells: dict[str, list[float]] = {}
    for p in parts:
        hist += np.asarray(p["hist"], dtype=np.int64)
        n, s, ss = n + p["n"], s + p["sum"], ss + p["sumsq"]
        n_in, ss_in = n_in + p["n_in"], ss_in + p["sumsq_in"]
        outside += p["outside_mesh"]
        for k, v in p["per_cell"].items():
            acc = cells.setdefault(k, [0, 0.0, 0.0, 0.0])
            for i in range(4):
                acc[i] += v[i]
    if n == 0:
        raise StageError("no LiDAR ground points inside the AOI for the terrain check")
    cum = np.cumsum(hist)

    def quantile(q: float) -> float:
        i = int(np.searchsorted(cum, q * n))
        return (i + 1) * HIST_MAX_M / HIST_BINS  # upper bin edge: conservative

    worst = sorted(
        ((math.sqrt(v[2] / v[0]), k, int(v[0])) for k, v in cells.items() if v[0] >= 100),
        reverse=True,
    )[:5]
    worst_share = sorted(
        ((v[3] / v[0], k, int(v[0])) for k, v in cells.items() if v[0] >= 100), reverse=True
    )[:5]
    # p95 of the points within the limit: the histogram up to the limit's bin.
    lim_bin = min(int(outlier_m / HIST_MAX_M * HIST_BINS), HIST_BINS)
    cum_in = np.cumsum(hist[: lim_bin + 1])

    def quantile_in(q: float) -> float:
        i = int(np.searchsorted(cum_in, q * max(int(cum_in[-1]), 1)))
        return (i + 1) * HIST_MAX_M / HIST_BINS

    return {
        "points": n,
        "points_outside_mesh": outside,
        "rmse_m": round(math.sqrt(ss / n), 4),
        "bias_m": round(s / n, 4),
        "p50_abs_m": round(quantile(0.50), 4),
        "p95_abs_m": round(quantile(0.95), 4),
        "p99_abs_m": round(quantile(0.99), 4),
        "over_hist_max": int(hist[-1]),
        "worst_cells_rmse": [{"tile": k, "rmse_m": round(r, 4), "points": c} for r, k, c in worst],
        "outlier_m": outlier_m,
        "rmse_within_m": round(math.sqrt(ss_in / n_in), 4) if n_in else None,
        "p95_within_m": round(quantile_in(0.95), 4),
        "outlier_share": round((n - n_in) / n, 6),
        "worst_cells_outlier_share": [
            {"tile": k, "share": round(v, 4), "points": c} for v, k, c in worst_share
        ],
    }


def terrain_qa_pass(q: Mapping[str, Any], th: Mapping[str, Any]) -> bool:
    """RMSE and p95 over the points within ``outlier_m`` of the mesh, and the share
    beyond it (ADR 0043: built ground the DEM leaves out is not a mesh error)."""
    return bool(
        q["rmse_within_m"] is not None
        and q["rmse_within_m"] <= th["rmse_m"]
        and q["p95_within_m"] <= th["p95_m"]
        and q["outlier_share"] <= th.get("outlier_share_max", 1.0)
    )


def dem_at(dem: Path, x: float, y: float) -> float:
    """Bilinear DEM height at one point."""
    with rasterio.open(dem) as ds:
        res = float(ds.res[0])
        col = (x - ds.transform.c) / res - 0.5
        row = (ds.transform.f - y) / res - 0.5
        c0, r0 = math.floor(col), math.floor(row)
        win = Window(c0, r0, 2, 2)
        a = ds.read(1, window=win).astype(np.float64)
    fc, fr = col - c0, row - r0
    top = a[0, 0] * (1 - fc) + a[0, 1] * fc
    bottom = a[1, 0] * (1 - fc) + a[1, 1] * fc
    return float(top * (1 - fr) + bottom * fr)


def ground_vs_surface(dem: Path, dsm: Path, aoi: BaseGeometry) -> dict[str, float]:
    """The medians of the ground (DEM) and surface (DSM) models inside ``aoi``, and the
    ground's height above the surface (negative: below)."""
    import rasterio
    from rasterio.mask import mask as clip

    def median(path: Path) -> float:
        with rasterio.open(path) as ds:
            a, _ = clip(ds, [aoi], crop=True, filled=False)
            v = a.compressed()
            v = v[np.isfinite(v)]
        return round(float(np.median(v)), 3) if len(v) else float("nan")

    g, s = median(dem), median(dsm)
    return {"dem_median_m": g, "dsm_median_m": s, "dem_above_dsm_m": round(g - s, 3)}


def anchor_check(stage_dir: Path, dem: Path, anchor: Anchor, ctx: BuildContext) -> dict[str, Any]:
    """Terrain height at the anchor (plan §7 M5): ellipsoidal h of the L3 mesh there
    should be the geoid separation (about 12 m) plus the DEM height."""
    cell = ctx.grid.cell_at(ctx.grid.max_level, anchor.x, anchor.y)
    npz = mesh_npz_path(stage_dir, cell)
    if not npz.is_file():
        return {"skipped": "anchor not inside an L3 terrain tile"}
    sampler = MeshSampler(load_cell_mesh(npz))
    mesh_h = float(sampler([anchor.x], [anchor.y])[0])
    dem_h = dem_at(dem, anchor.x, anchor.y)
    _, _, h = vertical_transformer().transform(anchor.x, anchor.y, mesh_h)
    return {
        "tile": ctx.grid.tile_id(cell),
        "dem_H_m": round(dem_h, 4),
        "mesh_H_m": round(mesh_h, 4),
        "geoid_N_m": round(anchor.h, 4),
        "mesh_h_ellipsoidal_m": round(float(h), 4),
        "h_minus_dem_m": round(float(h) - dem_h, 4),
        **disc_offset(sampler, dem, anchor.x, anchor.y),
    }


#: ADR 0160: the anchor check reads the vertical chain over a disc of this radius, so that
#: one steep spot (a wall, steps, a bank) under the anchor cannot fail it.
ANCHOR_DISC_M = 20.0


def disc_offset(
    sampler: MeshSampler, dem: Path, x: float, y: float, radius_m: float = ANCHOR_DISC_M
) -> dict[str, Any]:
    """The median of mesh minus DEM at the DEM's pixel centres within ``radius_m`` of
    (x, y), and how many there were (ADR 0160). A datum error moves every one of them; the
    mesh's own simplification error (up to ``martini_max_error_m`` at L3) does not move the
    median."""
    with rasterio.open(dem) as ds:
        res = float(ds.res[0])
        win = from_bounds(x - radius_m, y - radius_m, x + radius_m, y + radius_m, ds.transform)
        win = win.round_offsets().round_lengths()
        a = ds.read(1, window=win, boundless=True, fill_value=np.nan).astype(np.float64)
        wt = ds.window_transform(win)
        nodata = ds.nodata
    rows, cols = np.indices(a.shape)
    px = wt.c + (cols + 0.5) * res
    py = wt.f - (rows + 0.5) * res
    inside = np.hypot(px - x, py - y) <= radius_m
    if nodata is not None:
        inside &= a != nodata
    inside &= np.isfinite(a)
    if not inside.any():
        return {"disc_radius_m": radius_m, "disc_points": 0}
    d = sampler(px[inside], py[inside]) - a[inside]
    d = d[np.isfinite(d)]
    if not len(d):
        return {"disc_radius_m": radius_m, "disc_points": 0}
    return {
        "disc_radius_m": radius_m,
        "disc_points": len(d),
        "disc_median_m": round(float(np.median(d)), 4),
    }


def used_errors(measured: Mapping[Cell, float]) -> dict[Cell, float]:
    """geometricError per tile: its measured error, raised where needed so that no
    child exceeds its parent (3D Tiles requires parent >= child)."""
    used = dict(measured)
    for cell in sorted(measured, key=lambda c: -c.level):
        if cell.level == 0:
            continue
        parent = cell.parent()
        if parent in used and used[parent] < used[cell]:
            used[parent] = used[cell]
    return {c: round(v, 4) for c, v in used.items()}


class TerrainStage:
    name = "terrain"
    writes_glb = True  # ADR 0026: the gltf encoding is part of the fingerprint
    # 2: coarse levels lowered under road and water corridors (ADR 0030);
    # 3: procedural ground texture (ADR 0033); 4: car parks and bay lines (issue #31);
    # 5: source_provider from the DEM source (was always "linz"; ADR 0040);
    # 6: neutral anchor name in terrain_qa.json (ADR 0041); 9: canopy hillshade on
    # woodland ground (#52)
    # 11: the appearance is synthetic unless the tile is draped with the ortho (docs, #460)
    # 12: the anchor check's disc median (ADR 0160)
    algorithm_version = "12"  # 10: bus and lorry bays unsplit (#43)
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    #: Only this style section reaches the fingerprint: the mesh, which every draped
    #: layer depends on, is not rebuilt for other style changes (``ground.seed``, not
    #: ``global_seed``, seeds the ground noise).
    style_sections: tuple[str, ...] = ("ground",)
    #: No Style.seed or style_profile here, so a style version bump keeps the terrain.
    style_seeded = False
    upstream: tuple[str, ...] = ("prepare", "features")
    lock_roles: tuple[str, ...] = ()
    config_key = "terrain"

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The versions of the contact-shadow and ground-detail code (ADR 0110), each
        only where the style switches it on; nothing otherwise, so default products
        keep their fingerprints."""
        section = style_of(ctx).section("ground")
        out: dict[str, Any] = {}
        if section.get("contact_shadow"):
            out["contact_shadow"] = CONTACT_SHADOW_VERSION
        if section.get("detail"):
            out["ground_detail"] = DETAIL_VERSION
        widths = (
            street_width.fingerprint(style_of(ctx).section("road"))
            if street_width.measurable(ctx)
            else None
        )
        if widths is not None:  # ADR 0128
            out["street_widths"] = widths
        return out

    @staticmethod
    def _ground(
        ctx: BuildContext, cfg: Mapping[str, Any], feats: StageResult, prep: StageResult
    ) -> dict[str, Any] | None:
        """The procedural ground inputs, or None for the ortho texture (config
        ``texture: ortho``, or a style without a ``ground`` section)."""
        style = style_of(ctx)
        spec = style.doc.get("ground")
        if cfg.get("texture", "procedural") != "procedural" or not spec:
            return None
        shapes, mask = ground_inputs(feats, spec, ctx.aoi.nztm)
        dsm = prep.outputs.get("dsm")
        return {
            "spec": spec,
            "seed": int(spec.get("seed", 0)),
            "dsm": str(prep.dir / dsm["file"]) if dsm else "",
            "shapes": shapes,
            "mask": mask,
            "tree": shapely.STRtree([g for g, _ in shapes]),
            "bays": car_park_bays(feats, spec, ctx.aoi.nztm),
        }

    @staticmethod
    def _cell_ground(
        ground: Mapping[str, Any],
        shapes: list[tuple[BaseGeometry, str]],
        mask: BaseGeometry,
        tree: Any,
        bounds: tuple[float, float, float, float],
        pixel_m: float = math.inf,
    ) -> dict[str, Any]:
        spec = ground["spec"]
        park = spec.get("parking") or {}
        bays = ground.get("bays")
        bays_wkb = (
            _clip_hex(bays, bounds, 1.0)
            if bays is not None and park and pixel_m <= float(park["max_px_m"])
            else ""
        )
        margin = 3 * float(spec["fill_sigma_m"]) + 2 * float(spec["evidence_res_m"])
        box = shapely.box(*bounds).buffer(1.0)
        land = []
        for k in sorted(int(i) for i in tree.query(box)):
            g, m = shapes[k]
            piece = shapely.intersection(g, box)
            if not piece.is_empty:
                land.append((shapely.to_wkb(piece, hex=True), m))
        return {
            "spec": spec,
            "seed": ground["seed"],
            "dsm": ground["dsm"],
            "land": land,
            "mask_wkb": _clip_hex(mask, bounds, margin),
            "bays_wkb": bays_wkb,
        }

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = ctx.config["terrain"]
        prep, feats = upstream["prepare"], upstream["features"]
        dem = prep.dir / prep.outputs["dem"]["file"]
        under = corridors(feats, cfg.get("under_surfaces", {}), ctx.aoi.nztm)
        road = style_of(ctx).section("road")
        measured = (
            street_width.measurable(ctx)
            and street_width.settings_of(road) is not None
            and "transport" in feats.outputs
        )
        widths_summary: dict[str, Any] = {}
        if measured:  # ADR 0128: for the stages that read the road features
            widths_rows, widths_summary = measured_street_widths(feats, dem, road, ws.path)
            wide = street_corridors(
                feats,
                {r["feature_id"]: r["width_m"] for r in widths_rows},
                cfg.get("under_surfaces", {}),
                ctx.aoi.nztm,
            )
            if not wide.is_empty:
                under = shapely.union_all([under, wide])
            widths_summary["wider_than_corridor_m2"] = round(float(wide.area), 1)
        burns = water_burns(feats, dem, ctx.aoi.nztm)
        ortho = prep.dir / prep.outputs["ortho"]["file"] if "ortho" in prep.outputs else None
        ground = self._ground(ctx, cfg, feats, prep)
        # Only a tile draped with the ortho shows what is there; ground drawn from the
        # land map (even with the imagery as evidence) or no texture is synthetic (ADR 0150)
        synthetic = 0 if ground is None and ortho is not None else 1
        if ground is not None:
            shapes, mask, tree = ground["shapes"], ground["mask"], ground["tree"]
        anchor = anchor_for(ctx)
        # ADR 0145: the observed source when there are two (the record names the first)
        dem_entry = ctx.entries_by_role("dem")[0]
        aoi_wkt = ctx.aoi.nztm.wkt

        jobs: dict[str, dict[str, Any]] = {}
        cells: dict[str, Cell] = {}
        for level in ctx.grid.iter_levels():
            for cell in ctx.grid.cells_intersecting(level, ctx.aoi.nztm):
                tile_id = ctx.grid.tile_id(cell)
                step = f"cell/{cell.path}"
                cells[step] = cell
                jobs[step] = {
                    "bounds": list(ctx.grid.bounds(cell)),
                    "n": int(cfg["grid_nodes"]),
                    "max_error": float(cfg["martini_max_error_m"][level]),
                    "under_wkb": _clip_hex(under, ctx.grid.bounds(cell))
                    if level < ctx.grid.max_level
                    else "",
                    "texture_px": int(cfg["texture_px"][level]),
                    "jpeg_quality": int(cfg["jpeg_quality"]),
                    "gltf": dict(ctx.config.get("gltf") or {}),
                    "skirt_min_m": float(cfg["skirt_min_m"]),
                    "dem": str(dem),
                    **_burn_job(burns, ctx.grid.bounds(cell)),
                    "ortho": str(ortho) if ortho else "",
                    "ground": self._cell_ground(
                        ground,
                        shapes,
                        mask,
                        tree,
                        ctx.grid.bounds(cell),
                        ctx.grid.cell_size(level) / int(cfg["texture_px"][level]),
                    )
                    if ground is not None
                    else None,
                    "aoi_wkt": aoi_wkt,
                    "anchor": anchor.__dict__,
                    "uri": content_uri(cell),
                    "glb": str(ws.path / content_uri(cell)),
                    "npz": str(mesh_npz_path(ws.path, cell)),
                    "row": {
                        "feature_id": f"terrain:{tile_id}",
                        "feature_type": "terrain",
                        "source_provider": dem_entry.source_id.split(".", 1)[0],
                        "source_record_id": dem_entry.source_id,
                        "lod": "n/a",
                        "reconstruction_method": "pymartini RTIN",
                        "synthetic_appearance": synthetic,
                    },
                }
        results = ws.parallel_steps(jobs, terrain_cell, ctx.workers)

        tiles = {cells[s]: r for s, r in results.items() if not r["empty"]}
        bad_area = {
            ctx.grid.tile_id(c): (r["area_m2"], r["target_area_m2"])
            for c, r in tiles.items()
            if abs(r["area_m2"] - r["target_area_m2"]) > AREA_TOL * r["target_area_m2"]
        }
        if bad_area:
            raise StageError(f"terrain clip area outside {AREA_TOL:.1%}: {bad_area}")
        used = used_errors({c: r["measured_error_m"] for c, r in tiles.items()})
        contents = {
            c: TileContent(r["uri"], Box(tuple(r["box"][0]), tuple(r["box"][1])), used[c])
            for c, r in tiles.items()
        }
        doc = layer_tileset(
            LAYERS["terrain"], contents, ctx.grid, anchor, tiles_version(ctx.config)
        )
        write_json(ws.path / "tileset.json", doc)

        # QA: L3 meshes against LiDAR ground points (independent of the DEM).
        lidar = prep.outputs.get("lidar")
        qa: dict[str, Any] = {"thresholds": dict(cfg["qa"])}
        outlier_m = float(cfg["qa"].get("outlier_m", 1.0))
        qa["anchor_check"] = anchor_check(ws.path, dem, anchor, ctx)
        dsm_out = prep.outputs.get("dsm")
        if dsm_out:  # ADR 0153 §1: a ground model in the wrong unit or datum is caught here
            qa["ground_vs_surface"] = ground_vs_surface(
                dem, prep.dir / dsm_out["file"], ctx.aoi.nztm
            )
        if burns:  # ADR 0097 amendment: left out of the LiDAR comparison
            qa["lowered_under_water"] = [
                {"area_m2": round(g.area, 1), "height_m": round(z, 3)} for g, z in burns
            ]
        if lidar:
            leaf = ctx.grid.max_level
            meshes = {c.path: str(mesh_npz_path(ws.path, c)) for c in tiles if c.level == leaf}
            # ground points under lowered water are not the terrain any more
            # (and on the ramp beside it)
            with rasterio.open(dem) as ds:
                ramp_m = (BURN_RAMP_CELLS + 1) * float(ds.res[0])
            qa_wkt = (
                ctx.aoi.nztm.difference(shapely.union_all([g for g, _ in burns]).buffer(ramp_m)).wkt
                if burns
                else aoi_wkt
            )
            qjobs = {
                f"qa/{name}": {
                    "laz": str(prep.dir / lidar["dir"] / name),
                    "aoi_wkt": qa_wkt,
                    "level": leaf,
                    "cell_size": ctx.grid.cell_size(leaf),
                    "meshes": meshes,
                    "outlier_m": outlier_m,
                }
                for name in lidar["tiles"]
            }
            parts = ws.parallel_steps(qjobs, lidar_residuals, ctx.workers)
            qa["lidar_ground"] = summarise_residuals([parts[k] for k in sorted(parts)], outlier_m)
            qa["pass"] = terrain_qa_pass(qa["lidar_ground"], cfg["qa"])

        per_level: dict[str, dict[str, Any]] = {}
        for lv in sorted({c.level for c in tiles}):
            rs = [(c, r) for c, r in tiles.items() if c.level == lv]
            per_level[str(lv)] = {
                "tiles": len(rs),
                "measured_error_max_m": max(r["measured_error_m"] for _, r in rs),
                "measured_error_median_m": float(np.median([r["measured_error_m"] for _, r in rs])),
                "triangles": sum(r["triangles"] for _, r in rs),
                "glb_bytes_max": max(r["glb_bytes"] for _, r in rs),
                "glb_bytes_total": sum(r["glb_bytes"] for _, r in rs),
                # ADR 0030: lowering under road and water corridors (coarse levels).
                "lowered_max_m": max(r.get("lowered_max_m", 0.0) for _, r in rs),
                "lowered_tiles": sum(1 for _, r in rs if r.get("lowered_max_m", 0.0) > 0),
            }
        qa["levels"] = per_level
        leaf_rs = [r for c, r in tiles.items() if c.level == ctx.grid.max_level]
        qa["texture"] = {
            "mode": "procedural" if ground is not None else ("ortho" if ortho else "none"),
            **(
                {
                    k: round(float(np.median([r[k] for r in leaf_rs])), 4)
                    for k in ("evidence_share", "classified_share")
                }
                if ground is not None and leaf_rs
                else {}
            ),
        }
        qa["anchor"] = {"projected": [anchor.x, anchor.y], "h_ellipsoidal_at_H0": anchor.h}
        if measured:
            qa["street_widths"] = widths_summary
        write_json(ws.path / "terrain_qa.json", qa)
        layer_box = Box.union(c.box for c in contents.values())
        log.info("terrain done", tiles=len(tiles), **qa.get("lidar_ground", {}))
        return {
            "tileset": "tileset.json",
            "tiles": len(tiles),
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "qa": "terrain_qa.json",
            "lidar_rmse_m": qa.get("lidar_ground", {}).get("rmse_m"),
            "lidar_p95_m": qa.get("lidar_ground", {}).get("p95_abs_m"),
            "qa_pass": qa.get("pass"),
            **({street_width.OUTPUT: street_width.FILE} if measured else {}),
        }
