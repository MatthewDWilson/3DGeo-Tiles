"""The ``transport`` stage (plan §6.7): draped road and path surfaces at L2.

1. Segments are clipped to the AOI plus halo. Segments with a non-zero ``level`` or
   flagged as bridge or tunnel, and non-road subtypes (rail, water), are skipped and
   listed in QA (bridges and tunnels are backlog).
2. Each segment is buffered by half its class width with flat caps.
3. Overlaps are removed deterministically: segments are placed in order of (class
   priority, feature_id) and each loses the union of those placed before it.
4. The surfaces are clipped to the AOI and cut along L2 cells; a feature cut into
   several pieces repeats its ``feature_id`` in every tile (§5.5).
5. Per L2 cell (a resumable worker step): boundary densified to 2 m, constrained
   Delaunay triangulation with interior Steiner points on a 3 m grid, vertices
   re-indexed, Z = bilinear DEM + 0.15 m. QA samples the clearance between the road
   surface and the rendered L3 terrain on a 0.5 m grid.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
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

from three_dgeo_tiles.crs import vertical_transformer
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.gltf.writer import MaterialSpec
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageError,
    StageResult,
    Workspace,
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
    write_json,
)

log = get_logger(__name__)
FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

LEVEL = 2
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
        "style_profile": style.ref,
    }


def width_for(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> float:
    w = row.get("width_m")
    if w is not None and not pd.isna(w) and float(w) > 0:
        return float(w)
    return float(cfg["width_by_class"].get(row.get("class"), cfg["default_width_m"]))


def colour_for(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> tuple[int, int, int, int]:
    if row.get("road_surface") in UNPAVED:
        return hex_rgba(cfg["unpaved_colour"])
    return hex_rgba(cfg["colour_by_class"].get(row.get("class"), cfg["default_colour"]))


def skip_reason(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> str | None:
    """Why a segment is not draped (None: it is)."""
    if row.get("subtype") in cfg["skip_subtypes"]:
        return f"subtype {row.get('subtype')}"
    level = row.get("level")
    if level is not None and not pd.isna(level) and int(level) != 0:
        return f"level {int(level)}"
    if row.get("is_bridge") is True:
        return "bridge"
    if row.get("is_tunnel") is True:
        return "tunnel"
    return None


def priority_key(row: Mapping[str, Any], cfg: Mapping[str, Any]) -> tuple[int, str]:
    """Placement order: listed classes first, in config order, then feature_id."""
    order = list(cfg["priority"])
    cls = row.get("class")
    return (order.index(cls) if cls in order else len(order), str(row["feature_id"]))


def road_surfaces(
    rows: list[dict[str, Any]], cfg: Mapping[str, Any], halo: BaseGeometry
) -> list[tuple[str, BaseGeometry]]:
    """Plan §6.7 steps 1-3: clip, flat-cap buffer, deterministic non-overlap."""
    shapely.prepare(halo)
    items = []
    for row in sorted(rows, key=lambda r: priority_key(r, cfg)):
        line = shapely.intersection(row["geometry"], halo)
        if line.is_empty:
            continue
        poly = shapely.buffer(line, width_for(row, cfg) / 2, cap_style="flat", join_style="round")
        items.append((str(row["feature_id"]), poly))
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
    bounds = shapely.total_bounds([g for _, g in pieces])
    dem = DemSampler(job["dem"], tuple(bounds))
    terrain = TerrainSampler(job["terrain_meshes"], job["leaf_size"])
    arrays: dict[str, Any] = {}
    clearance: list[Any] = []
    stats = []
    for i, (fid, geom) in enumerate(pieces):
        xyz, tris = drape(geom, dem, terrain, cfg)
        arrays[f"xyz{i}"] = xyz
        arrays[f"tris{i}"] = tris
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
    return {"pieces": stats}


class TransportStage:
    name = "transport"
    algorithm_version = "3"  # 2: drape against rendered terrain (ADR 0017); 3: style profile
    upstream: tuple[str, ...] = ("prepare", "features", "terrain")
    lock_roles: tuple[str, ...] = ()
    config_key = "transport"
    consumes_style = True

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = style_config(ctx.config["transport"], style_of(ctx))
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        gdf = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
        rows: dict[str, dict[str, Any]] = {}
        skipped: dict[str, str] = {}
        for rec in gdf.sort_values("feature_id").to_dict("records"):
            reason = skip_reason(rec, cfg)
            if reason is not None:
                skipped[rec["feature_id"]] = reason
                continue
            rows[rec["feature_id"]] = rec
        surfaces = road_surfaces(list(rows.values()), cfg, ctx.aoi.halo(ctx.halo_m))

        by_cell: dict[Cell, list[tuple[str, BaseGeometry]]] = {}
        placed: dict[str, list[tuple[Cell, BaseGeometry]]] = {}
        for fid, geom in surfaces:
            for cell, piece in split_by_cells(geom, grid, LEVEL, within=aoi).items():
                by_cell.setdefault(cell, []).append((fid, piece))
                placed.setdefault(fid, []).append((cell, piece))
        if not by_cell:
            raise StageError("no road surfaces inside the AOI")

        leaf = grid.max_level
        meshes = terrain_meshes(terr.dir, leaf)
        jobs: dict[str, dict[str, Any]] = {}
        for cell in sorted(by_cell):
            stem = f"{cell.ix}_{cell.iy}"
            jobs[f"cell/{stem}"] = {
                "cfg": dict(cfg),
                "pieces": [
                    (fid, shapely.to_wkb(g, hex=True))
                    for fid, g in sorted(by_cell[cell], key=lambda t: t[0])
                ],
                "dem": str(prep.dir / prep.outputs["dem"]["file"]),
                "terrain_meshes": meshes,
                "leaf_size": grid.cell_size(leaf),
                "out": str(ws.path / "_cells" / f"{stem}.npz"),
                "clearance": str(ws.path / "_cells" / f"{stem}.clearance.f32"),
            }
        results = ws.parallel_steps(jobs, transport_cell, ctx.workers)

        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        material = MaterialSpec("transport", roughness=float(cfg["roughness"]))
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
                items.append(
                    FeatureMesh(self._row(rows[fid], cfg), xyz, tris, colour_for(rows[fid], cfg))
                )
            if not items:
                continue
            uri = content_uri(cell)
            box, size = surface_glb(
                ws.path / uri, items, anchor, transformer, material, "transport", PROPERTY_KEYS
            )
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
        doc = layer_tileset(LAYERS["transport"], contents, grid, anchor)
        write_json(ws.path / "tileset.json", doc)

        companion = self._companion(rows, placed, rep_points, surface_at_point, cfg, grid)
        self._write_companion(ws.path / "_companion.parquet", companion)
        d = np.concatenate(clearance) if clearance else np.zeros(0)
        qa = self._qa(gdf, rows, skipped, surfaces, placed, companion, d, sizes)
        write_json(ws.path / "transport_qa.json", qa)
        layer_box = Box.union(c.box for c in contents.values())
        log.info("transport done", **qa["summary"])
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "transport_qa.json",
            **qa["summary"],
        }

    @staticmethod
    def _row(rec: Mapping[str, Any], cfg: Mapping[str, Any]) -> dict[str, Any]:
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
            "reconstruction_method": f"draped on DEM + {cfg['drape_offset_m']} m",
            "synthetic_appearance": 1,
            "style_profile": cfg.get("style_profile"),
        }

    @staticmethod
    def _companion(
        rows: Mapping[str, Mapping[str, Any]],
        placed: Mapping[str, list[tuple[Cell, BaseGeometry]]],
        rep_points: Mapping[str, Any],
        surface_at_point: Mapping[str, float],
        cfg: Mapping[str, Any],
        grid: Any,
    ) -> list[dict[str, Any]]:
        out = []
        for fid in sorted(placed):
            rec = rows[fid]
            parts = placed[fid]
            geom = shapely.union_all([g for _, g in parts])
            z = surface_at_point.get(fid)
            out.append(
                {
                    **TransportStage._row(rec, cfg),
                    "geometry": geom,
                    "tile_ids": sorted({grid.tile_id(c) for c, _ in parts}),
                    "surface_elev_at_point_m": None if z is None else round(z, 3),
                    "vertical_datum": "EPSG:7839",
                    "source_release": rec.get("source_release"),
                    "source_properties": rec.get("source_properties"),
                    "licence_refs": rec.get("licence_refs"),
                    "reconstruction_params": json.dumps(
                        {
                            "width_m": width_for(rec, cfg),
                            "drape_offset_m": cfg["drape_offset_m"],
                            "segment_m": cfg["segment_m"],
                            "steiner_m": cfg["steiner_m"],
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
                }
            )
        return out

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:2193")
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
    ) -> dict[str, Any]:
        pieces = [g for parts in placed.values() for _, g in parts]
        area_sum = float(sum(g.area for g in pieces))
        area_union = float(shapely.union_all(pieces).area) if pieces else 0.0
        reasons: dict[str, int] = {}
        for r in skipped.values():
            reasons[r] = reasons.get(r, 0) + 1
        named = sum(1 for c in companion if c["name"])
        n = len(d)
        summary = {
            "roads": len(companion),
            "named": named,
            "area_m2": round(area_sum, 1),
            "overlap_rel": round((area_sum - area_union) / area_union, 8) if area_union else 0.0,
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
