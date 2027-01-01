# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``water`` stage (plan §6.7): flat, alpha-blended water surfaces at L2.

- Overture water **polygons** are clipped to the AOI and made non-overlapping (in
  ``feature_id`` order). Water **lines** (streams, ditches, drains) become narrow
  channels (ADR 0023): each line is buffered to its class width from the config and
  loses whatever polygons or earlier channels already cover, so channels join the
  polygons they flow into. Channels are draped on the terrain (``dem_drape``).
- Level per polygon: the median Z of LiDAR class-9 (water) points inside it; with
  fewer than ``min_class9_points``, the DEM P5 inside it, with a lower confidence.
- Mesh: flat at level + 0.05 m, cut along L2 cells; the feature ID repeats in every
  tile it reaches. Where the rendered terrain stands above the level (banks inside the
  polygon, or a DEM interpolated over the water) the surface follows the terrain at
  + 0.05 m instead of vanishing under it: Z = max(level, L3 terrain) + 0.05 m on a
  3 m vertex grid, with the transport lift pass (ADR 0017).
- QA: how much of each surface the rendered terrain covers (water hidden) or comes
  within 0.05 m of (z-fighting risk), class-9 points more than ``gap_line_buffer_m``
  (3 m) from every water surface (polygons and channels), and the length of each
  water line in the AOI beyond that distance from every surface.
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pdal
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance, textures
from three_dgeo_tiles.buildings.lod1 import raster_values
from three_dgeo_tiles.crs import vertical_transformer
from three_dgeo_tiles.detail import wave_normal_png
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.gltf.writer import GltfEncoding, MaterialSpec, TextureSlot, TextureSpec
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageError,
    StageResult,
    Workspace,
    style_of,
)
from three_dgeo_tiles.surfaces import (
    DemSampler,
    FeatureMesh,
    TerrainSampler,
    hex_rgba,
    interior_samples,
    non_overlapping,
    polygonal,
    split_by_cells,
    surface_glb,
)
from three_dgeo_tiles.terrain.stage import anchor_for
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
from three_dgeo_tiles.transport.stage import drape, terrain_meshes
from three_dgeo_tiles.water.dryness import (
    DRY,
    PointCounts,
    bed_colours,
    decide,
    imagery_evidence,
)
from three_dgeo_tiles.water.levels import connected_levels
from three_dgeo_tiles.water.observed import Observed, banks, hidden_pixels, observed_colours
from three_dgeo_tiles.water.satellite import WaterFrequency, scene_jobs, scene_water

log = get_logger(__name__)
FloatArray = npt.NDArray[np.float64]

LEVEL = 2
#: Terrain-vs-water sample spacing (m).
SAMPLE_STEP_M = 1.0
CONFIDENCE = {"lidar_class9_median": 0.8, "dem_p5": 0.4, "dem_drape": 0.3}
#: Channel pieces smaller than this are dropped (slivers left by the polygons).
MIN_CHANNEL_AREA_M2 = 2.0
#: Raise this when ``channels`` gives another shape for the same input. It is in the
#: fingerprint of every stage that calls it (water, and barriers for its rule lines).
CHANNELS_VERSION = 1


def channel_width(cls: Any, widths: Mapping[str, float]) -> float:
    """The channel width (m) of a water line of class ``cls`` (else ``default``)."""
    key = cls if isinstance(cls, str) and cls in widths else "default"
    return float(widths[key])


def channels(
    recs: Mapping[str, Mapping[str, Any]], aoi: BaseGeometry, widths: Mapping[str, float]
) -> list[tuple[str, BaseGeometry]]:
    """(feature_id, polygon) of every water line in the AOI, buffered to its class
    width with flat ends, in ``feature_id`` order (not yet made non-overlapping)."""
    out = []
    for fid in sorted(recs):
        g = recs[fid]["geometry"]
        if g.geom_type not in ("LineString", "MultiLineString"):
            continue
        inside = shapely.intersection(g, aoi)
        if inside.is_empty or inside.length == 0:
            continue
        w = channel_width(recs[fid].get("class"), widths)
        poly = shapely.intersection(inside.buffer(w / 2, cap_style="flat", join_style="round"), aoi)
        poly = polygonal(poly)
        if not poly.is_empty:
            out.append((fid, poly))
    return out


PROPERTY_KEYS = (
    "feature_id",
    "feature_type",
    "name",
    "class",
    "source_provider",
    "source_record_id",
    "height_m",
    "height_confidence",
    "lod",
    "reconstruction_method",
    "synthetic_appearance",
    "style_profile",
)


def _constant(level: float) -> Any:
    def f(x: Any, y: Any) -> FloatArray:
        return np.full(len(np.asarray(x)), level, dtype=np.float64)

    return f


def class9_points(job: dict[str, Any]) -> dict[str, Any]:
    """Class-9 (water) points of one LAZ tile inside ``bounds`` (worker), as .npy."""
    x0, y0, x1, y1 = job["bounds"]
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": job["laz"]},
                {"type": "filters.range", "limits": "Classification[9:9]"},
                {"type": "filters.crop", "bounds": f"([{x0},{x1}],[{y0},{y1}])"},
            ]
        )
    )
    n = pipe.execute()
    a = pipe.arrays[0] if n else None
    xyz = (
        np.column_stack([a["X"], a["Y"], a["Z"]]).astype(np.float64)
        if a is not None and len(a)
        else np.zeros((0, 3))
    )
    out = Path(job["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.save(out, xyz)
    return {"points": len(xyz)}


def point_counts(job: dict[str, Any]) -> dict[str, Any]:
    """First returns per ``cell_m`` cell of one LAZ tile on the grid ``origin`` /
    ``shape`` (worker): all of them and those in class 9, streamed in chunks, saved as
    .npz (ADR 0066). First returns count pulses, so a ring of trees or walls (several
    returns per pulse) does not inflate the reference density."""
    x0, y0 = job["origin"]  # top-left corner
    rows, cols = job["shape"]
    cell = float(job["cell_m"])
    total = np.zeros((rows, cols), np.int32)
    c9 = np.zeros((rows, cols), np.int32)
    x1, y1 = x0 + cols * cell, y0 - rows * cell
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": job["laz"]},
                {"type": "filters.range", "limits": "ReturnNumber[1:1]"},
                {"type": "filters.crop", "bounds": f"([{x0},{x1}],[{y1},{y0}])"},
            ]
        )
    )
    for a in pipe.iterator(chunk_size=2_000_000):
        if not len(a):
            continue
        c = np.floor((a["X"] - x0) / cell).astype(np.int64)
        r = np.floor((y0 - a["Y"]) / cell).astype(np.int64)
        ok = (r >= 0) & (r < rows) & (c >= 0) & (c < cols)
        flat = r[ok] * cols + c[ok]
        total += np.bincount(flat, minlength=rows * cols).reshape(rows, cols).astype(np.int32)
        w = flat[np.asarray(a["Classification"])[ok] == 9]
        c9 += np.bincount(w, minlength=rows * cols).reshape(rows, cols).astype(np.int32)
    out = Path(job["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, total=total, c9=c9)
    return {"points": int(total.sum()), "class9": int(c9.sum())}


def _blurred_ortho(path: Path, sigma_m: float) -> tuple[npt.NDArray[np.uint8], Any]:
    """The prepared ortho, Gaussian-blurred by ``sigma_m`` (bed colour, not detail)."""
    from rasterio.enums import Resampling
    from scipy import ndimage

    with rasterio.open(path) as src:  # at 1 m: the bed colour needs no more
        f = max(1.0, 1.0 / abs(src.transform.a))
        shape = (3, max(1, round(src.height / f)), max(1, round(src.width / f)))
        img = src.read([1, 2, 3], out_shape=shape, resampling=Resampling.average)
        tf = src.transform * src.transform.scale(src.width / shape[2], src.height / shape[1])
    sigma = sigma_m / abs(tf.a)
    out = np.stack([ndimage.gaussian_filter(b.astype(np.float32), sigma) for b in img])
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), tf


RGBA = tuple[int, int, int, int]


def shifted(colour: RGBA | None, by: npt.NDArray[np.float64]) -> RGBA | None:
    """``colour`` (RGBA) with ``by`` added to its RGB, clipped; alpha kept."""
    if colour is None:
        return None
    r, g, b = (int(v) for v in np.clip(np.rint(np.asarray(colour[:3], float) + by), 0, 255))
    return (r, g, b, colour[3])


def solve_render(
    observed: npt.NDArray[np.float64], samples: Sequence[Mapping[str, Sequence[int]]]
) -> npt.NDArray[np.float64]:
    """The colour (0-255 RGB) whose render shows ``observed``, interpolated per channel
    from measured (built colour, rendered colour) samples. Raises if a channel's samples
    are not increasing (the viewer's response is).

    An observed colour outside the rendered range is first moved into it by the same
    amount on every channel (ADR 0097 amendment, WorldCover water), so its hue survives:
    clamping each channel on its own turned Mamirauá's dark green oxbow lake, (33, 47,
    38), into a bright olive, because blue was in range and red and green were not."""
    built = np.asarray([s["colour"] for s in samples], float)
    shown = np.asarray([s["rendered"] for s in samples], float)
    observed = np.asarray(observed, float)
    lo, hi = shown.min(axis=0), shown.max(axis=0)
    up, down = float(np.max(lo - observed)), float(np.max(observed - hi))
    if up > 0 and down <= 0:
        observed = observed + min(up, float(np.min(hi - observed)))
    elif down > 0 and up <= 0:
        observed = observed - min(down, float(np.min(observed - lo)))
    out = np.empty(3)
    for c in range(3):
        order = np.argsort(shown[:, c], kind="stable")
        xs, ys = shown[order, c], built[order, c]
        if (np.diff(xs) <= 0).any() or (np.diff(ys) <= 0).any():
            msg = f"water.observed_colour.render: channel {'RGB'[c]} samples are not increasing"
            raise ValueError(msg)
        out[c] = np.interp(float(observed[c]), xs, ys)
    return out


def water_level(
    poly: BaseGeometry, pts: FloatArray, dem: Any, min_points: int
) -> tuple[float, str, int]:
    """(level, source, n class-9 points): class-9 median, else the DEM P5 (§6.7)."""
    n = 0
    if len(pts):
        shapely.prepare(poly)
        inside = shapely.contains_xy(poly, pts[:, 0], pts[:, 1])
        n = int(inside.sum())
        if n >= min_points:
            return float(np.median(pts[inside, 2])), "lidar_class9_median", n
    vals = raster_values(dem, poly)
    if not len(vals):
        raise StageError("water polygon has neither class-9 points nor DEM cells")
    return float(np.percentile(vals, 5)), "dem_p5", n


def shore_tree(shore: BaseGeometry) -> shapely.STRtree | None:
    """The segments of a polygon's boundary (banks and islands), or of the bank lines
    themselves (``observed.banks``), for ``shore_distance``; None without any."""
    lines_of = shapely.boundary(shore) if shore.area > 0 else shore
    segs = []
    for line in shapely.get_parts(shapely.get_parts(lines_of)):  # also in a collection
        c = np.asarray(line.coords)[:, :2]
        if len(c) > 1:
            segs.append(np.stack([c[:-1], c[1:]], axis=1))
    return shapely.STRtree(shapely.linestrings(np.concatenate(segs))) if segs else None


def shore_distance(shore: BaseGeometry | shapely.STRtree | None, xy: FloatArray) -> FloatArray:
    """Distance (m) from each point to ``shore``, a geometry or its ``shore_tree``; infinite
    without one."""
    tree = shore_tree(shore) if isinstance(shore, BaseGeometry) else shore
    if tree is None:
        return np.full(len(xy), np.inf)
    pts = shapely.points(xy[:, 0], xy[:, 1])
    _, dist = tree.query_nearest(pts, return_distance=True, all_matches=False)
    return np.asarray(dist, dtype=np.float64)


def graded_colours(
    dist: FloatArray,
    deep: tuple[int, ...],
    shore: tuple[int, ...],
    gradient_m: float,
    far: tuple[int, ...] | None = None,
    far_gradient_m: float = 0.0,
) -> npt.NDArray[np.uint8]:
    """Per-vertex RGBA (review on #13): the shore colour at the bank, the deep colour
    ``gradient_m`` out, eased so the change is quick near the bank. With ``far``
    (#52), the colour goes on from deep to ``far`` over the next ``far_gradient_m``,
    so open water darkens away from the shore."""
    t = np.clip(dist / max(gradient_m, 1e-6), 0.0, 1.0) ** 0.6
    d, sh = np.asarray(deep, dtype=float), np.asarray(shore, dtype=float)
    rgba = sh[None, :] + (d - sh)[None, :] * t[:, None]
    if far is not None and far_gradient_m > 0:
        t2 = np.clip((dist - gradient_m) / far_gradient_m, 0.0, 1.0)
        rgba = rgba + (np.asarray(far, dtype=float) - d)[None, :] * t2[:, None]
    out: npt.NDArray[np.uint8] = np.clip(np.rint(rgba), 0, 255).astype(np.uint8)
    return out


#: Water lines whose mouths carry sediment (#52).
SEDIMENT_LINE_CLASSES = ("river", "stream")
#: Water bodies that do not take a sediment tint: the rivers themselves.
SEDIMENT_SKIP_SUBTYPES = ("river", "stream", "canal")


def outlets(recs: Mapping[str, Mapping[str, Any]], geom: BaseGeometry) -> FloatArray:
    """Points where rivers and streams meet ``geom``: river lines crossing or ending
    on its boundary, and river polygons touching it, sampled every 10 m."""
    edge = geom.boundary
    pts: list[FloatArray] = []
    for r in recs.values():
        g = r["geometry"]
        if r.get("subtype") not in SEDIMENT_LINE_CLASSES and r.get("class") not in (
            SEDIMENT_LINE_CLASSES
        ):
            continue
        if g.geom_type in ("LineString", "MultiLineString"):
            if not g.intersects(geom):
                continue
            hit = shapely.intersection(g, edge)
            ends = [p for p in shapely.get_parts(shapely.boundary(g)) if geom.contains(p)]
            for q in [hit, *ends]:
                if not q.is_empty:
                    pts.append(shapely.get_coordinates(q))
        elif g.geom_type in ("Polygon", "MultiPolygon") and g.intersects(geom.buffer(1.0)):
            shared = shapely.intersection(g.boundary, geom.buffer(1.0))
            if not shared.is_empty and shared.length > 0:
                pts.append(shapely.get_coordinates(shapely.segmentize(shared, 10.0)))
    if not pts:
        return np.zeros((0, 2))
    out = np.unique(np.round(np.concatenate(pts)[:, :2], 2), axis=0)
    return out


def sediment_tint(
    rgba: npt.NDArray[np.uint8],
    xy: FloatArray,
    mouths: FloatArray,
    colour: tuple[int, ...],
    reach_m: float,
    strength: float,
) -> npt.NDArray[np.uint8]:
    """Blend toward ``colour`` near river mouths (#52): ``strength`` at a mouth,
    fading to nothing ``reach_m`` away (eased, so the plume has a soft edge)."""
    if not len(mouths) or not len(xy):
        return rgba
    tree = shapely.STRtree(shapely.points(mouths))
    _, d = tree.query_nearest(shapely.points(xy[:, 0], xy[:, 1]), return_distance=True,
                              all_matches=False)  # fmt: skip
    w = strength * (1.0 - np.clip(np.asarray(d) / max(reach_m, 1e-6), 0.0, 1.0)) ** 1.5
    c = np.asarray(colour[:3], dtype=float)
    rgb = rgba[:, :3].astype(float) * (1 - w[:, None]) + c[None, :] * w[:, None]
    out = rgba.copy()
    out[:, :3] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    return out


def sentinel2_check(states: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """How the Sentinel-2 decisions (alone, and with the LiDAR) compare with the build's
    own decisions (ADR 0067): agreement and the confusion counts, overall and for
    features the build decided from the imagery (the reference where there is NAIP)."""

    def table(rows: list[Mapping[str, Any]], key: str) -> dict[str, Any]:
        pairs = Counter(f"{r['state']}->{r[key]}" for r in rows)
        agree = pairs.get("wet->wet", 0) + pairs.get("dry->dry", 0)
        return {
            "features": len(rows),
            "agree": agree,
            "agree_share": round(agree / len(rows), 4) if rows else None,
            **{k: pairs.get(k, 0) for k in ("wet->wet", "wet->dry", "dry->dry", "dry->wet")},
        }

    rows = [st for st in states.values() if "s2_only" in st]
    ref = [r for r in rows if r["imagery"] is not None]
    return {
        "s2_only": table(rows, "s2_only"),
        "s2_lidar": table(rows, "s2_lidar"),
        "s2_only_vs_imagery": table(ref, "s2_only"),
        "s2_lidar_vs_imagery": table(ref, "s2_lidar"),
    }


#: Pixels a side of the wave normal map (ADR 0117): half the ripple texture's, which
#: looks the same and is a third of the bytes (20 KB a tile).
WAVE_PX = 128


class WaterStage:
    name = "water"
    writes_glb = True  # ADR 0026: the gltf encoding is part of the fingerprint
    # 2: never under the terrain; 3: level normals (ADR 0017); 4: style; 5: channels;
    # 6: shore-to-deep colour gradient and a ripple texture (review on #13);
    # 7: far colour and river-mouth sediment (#52)
    # 10: Sentinel-2 water evidence (ADR 0067); 9: dry beds (ADR 0066);
    # 8: licence_refs list every source (#62); 11: the layer root always refines (hub
    # #24); 12: observed colour (hub #24 item 3); 13: not under trees, from a fair share of
    # the body, and one for the parts of a river (register row 58); no shore colour where two
    # bodies meet, nor along the edge of the area
    # 14: a body with hardly any water points takes the connected water's level (row 63)
    algorithm_version = "14"
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    upstream: tuple[str, ...] = ("prepare", "features", "terrain")
    lock_roles: tuple[str, ...] = ("satellite_series",)
    config_key = "water"
    consumes_style = True

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The channels' version, and the wave normal map's size only when the style asks
        for waves (ADR 0117)."""
        water = style_of(ctx).section("water")
        extra: dict[str, Any] = {"channels": CHANNELS_VERSION}
        if water.get("waves") and water.get("ripple"):
            extra["wave_px"] = WAVE_PX
        return extra

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        style = style_of(ctx)
        cfg = {**ctx.config["water"], **style.section("water"), "style_profile": style.ref}
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        gdf = gpd.read_parquet(feats.dir / feats.outputs["water"]["file"])
        recs = {r["feature_id"]: r for r in gdf.sort_values("feature_id").to_dict("records")}
        shapely.prepare(aoi)
        polys = []
        for fid, r in recs.items():
            if r["geometry"].geom_type in ("Polygon", "MultiPolygon"):
                g = polygonal(shapely.intersection(r["geometry"], aoi))
                if not g.is_empty:
                    polys.append((fid, g))
        n_polys = len(non_overlapping(polys))
        widths = ctx.config["water"]["channel_width_m"]
        lines = channels(recs, aoi, widths)
        placed = non_overlapping(polys + lines)
        surfaces = [
            (fid, g)
            for fid, g in placed
            if recs[fid]["geometry"].geom_type in ("Polygon", "MultiPolygon")
            or g.area >= MIN_CHANNEL_AREA_M2
        ]
        is_channel = {fid for fid, _ in lines}
        assert sum(fid not in is_channel for fid, _ in surfaces) == n_polys

        # Class-9 points over the AOI, one resumable step per LAZ tile.
        lidar = prep.outputs["lidar"]
        bounds = list(aoi.bounds)
        jobs: dict[str, dict[str, Any]] = {
            f"class9/{Path(n).stem}": {
                "laz": str(prep.dir / lidar["dir"] / n),
                "bounds": bounds,
                "out": str(ws.path / "_class9" / f"{Path(n).stem}.npy"),
            }
            for n in sorted(lidar["tiles"])
        }
        ws.parallel_steps(jobs, class9_points, ctx.workers)
        parts = [np.load(j["out"]) for j in jobs.values()]
        c9 = np.concatenate(parts) if parts else np.zeros((0, 3))
        c9 = c9[shapely.contains_xy(aoi, c9[:, 0], c9[:, 1])] if len(c9) else c9

        states = self._states(ctx, prep, recs, surfaces, ws) if cfg.get("dry") else {}

        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        terrain = TerrainSampler(
            terrain_meshes(terr.dir, grid.max_level), grid.cell_size(grid.max_level)
        )
        rgba = hex_rgba(cfg["colour"], float(cfg["alpha"]))
        shore = (
            hex_rgba(cfg["shore_colour"], float(cfg["alpha"])) if cfg.get("shore_colour") else None
        )
        gradient_m = float(cfg.get("gradient_m", 30.0))
        far = hex_rgba(cfg["far_colour"], float(cfg["alpha"])) if cfg.get("far_colour") else None
        far_m = float(cfg.get("far_gradient_m", 0.0))
        sed = cfg.get("sediment")
        sed_rgba = hex_rgba(sed["colour"]) if sed else None
        sed_reach = float(sed["reach_m"]) if sed else 0.0
        sed_strength = float(sed["strength"]) if sed else 0.0
        ripple = cfg.get("ripple")
        texture, tile_m, scale = None, 1.0, 1.0
        if ripple:
            seed, contrast = int(ripple["seed"]), float(ripple["contrast"])
            texture = TextureSpec(textures.water(seed, contrast=contrast), repeat=True)
            tile_m = float(ripple["tile_m"])
            scale = 1.0 / textures.water_mean(seed, contrast=contrast)
        # ADR 0117: a normal map of the same ripples, and its own roughness; only
        # with the style's water.waves key (which needs water.ripple)
        waves = cfg.get("waves") if ripple else None
        normal = None
        if ripple and waves:
            png = wave_normal_png(WAVE_PX, tile_m, float(waves["relief_m"]), int(ripple["seed"]))
            normal = TextureSlot(TextureSpec(png, "image/png", repeat=True))
        material = MaterialSpec(
            "water",
            roughness=float((waves or {}).get("roughness", cfg["roughness"])),
            alpha_blend=True,
            double_sided=False,
            texture=texture,
            normal_texture=normal,
        )

        def shade(
            shoreline: shapely.STRtree | None,
            xyz: FloatArray,
            channel: bool,
            mouths: FloatArray,
            rgba: RGBA = rgba,
            shore: RGBA | None = shore,
            far: RGBA | None = far,
        ) -> tuple[Any, Any]:
            """(vertex RGBA or None, UV or None) for one piece, from the given colours."""
            vrgba = None
            if shore is not None or texture is not None:
                if shore is not None and not channel:
                    vrgba = graded_colours(
                        shore_distance(shoreline, xyz), rgba, shore, gradient_m, far, far_m
                    )
                elif shore is not None:  # narrow channels: halfway between
                    mid = tuple(round((a + b) / 2) for a, b in zip(rgba, shore, strict=True))
                    vrgba = np.tile(np.asarray(mid, dtype=np.uint8), (len(xyz), 1))
                else:
                    vrgba = np.tile(np.asarray(rgba, dtype=np.uint8), (len(xyz), 1))
                if sed_rgba is not None and len(mouths):
                    vrgba = sediment_tint(
                        vrgba, xyz[:, :2], mouths, sed_rgba,
                        sed_reach, sed_strength,
                    )  # fmt: skip
                if texture is not None:  # the texture darkens on average: lift COLOR_0
                    rgb = np.minimum(vrgba[:, :3].astype(float) * scale, 255)
                    vrgba = np.concatenate([np.rint(rgb).astype(np.uint8), vrgba[:, 3:]], axis=1)
            uv = None
            if texture is not None:  # whole-tile shift: seamless, and float32-safe
                uv = xyz[:, :2] / tile_m
                uv = uv - np.floor(uv.min(axis=0)) if len(uv) else uv
            return vrgba, uv

        bed_cfg = cfg.get("dry_bed") or {}
        bed_material = MaterialSpec(
            "dry_bed", roughness=float(bed_cfg.get("roughness", 1.0)), double_sided=False
        )
        bed_rgb = hex_rgba(bed_cfg.get("colour", "#c9b38a"))[:3]
        bed_weight = float(bed_cfg.get("ortho_weight", 0.8))
        ortho, ortho_tf = (
            _blurred_ortho(
                prep.dir / prep.outputs["ortho"]["file"], float(bed_cfg.get("blur_m", 2.0))
            )
            if any(st["state"] == DRY for st in states.values()) and "ortho" in prep.outputs
            else (None, None)
        )
        # Hub #24 item 3: each water body tinted towards its observed colour (opt-in)
        obs_cfg = cfg.get("observed_colour")
        obs_img, obs_tf = (
            _blurred_ortho(prep.dir / prep.outputs["ortho"]["file"], 0.0)
            if obs_cfg and "ortho" in prep.outputs
            else (None, None)
        )
        open_water = [
            (fid, g)
            for fid, g in surfaces
            if fid not in is_channel and (states.get(fid) or {}).get("state") != DRY
        ]
        shorelines = banks(open_water, aoi)
        # Connected bodies share their bank lines, and a body has many pieces: one tree.
        shore_trees = {id(g): shore_tree(g) for g in shorelines.values()}
        observed: dict[str, Observed] = {}
        hidden_by = "none"
        if obs_cfg and obs_img is not None:
            covered, hidden_by = self._hidden(ctx, prep, obs_img, obs_tf)
            names = {fid: recs[fid].get("name") for fid, _ in open_water}
            observed = observed_colours(open_water, names, obs_img, obs_tf, obs_cfg, covered)

        off = float(cfg["surface_offset_m"])
        drape_cfg = {
            "drape_offset_m": off,
            "segment_m": cfg["segment_m"],
            "steiner_m": cfg["steiner_m"],
        }
        by_cell: dict[Cell, list[FeatureMesh]] = {}
        companion = []
        coverage = []
        n_mouths = 0
        dem_path = prep.dir / prep.outputs["dem"]["file"]
        any_dry = any(st["state"] == DRY for st in states.values())
        dem_bilinear = DemSampler(dem_path, tuple(aoi.bounds)) if lines or any_dry else None
        with rasterio.open(dem_path) as dem:
            own = {
                fid: water_level(g, c9, dem, int(cfg["min_class9_points"])) for fid, g in open_water
            }
            joined, doubtful = (
                connected_levels(open_water, own, cfg["connected_level"])
                if cfg.get("connected_level")
                else ({}, {})
            )
            for fid, geom in surfaces:
                rec = recs[fid]
                channel = fid in is_channel
                state: dict[str, Any] = states.get(fid) or {}
                dry = state.get("state") == DRY
                if dry:
                    level, source = float("nan"), "dry_bed"
                    n9 = state["lidar"]["class9_points"] if state.get("lidar") else 0
                    assert dem_bilinear is not None
                    flat = dem_bilinear
                elif channel:
                    assert dem_bilinear is not None
                    level, source, n9 = float("nan"), "dem_drape", 0
                    flat = dem_bilinear
                else:
                    level, source, n9 = own[fid]
                    level = joined.get(fid, level)
                    flat = _constant(level)
                width = channel_width(rec.get("class"), widths) if channel else None
                row = self._row(
                    rec, level, source, cfg["style_profile"], width,
                    state["confidence"] if dry else None,
                )  # fmt: skip
                pieces = split_by_cells(geom, grid, LEVEL)
                mouths = (
                    outlets(recs, geom)
                    if sed_rgba is not None
                    and not channel
                    and rec.get("subtype") not in SEDIMENT_SKIP_SUBTYPES
                    else np.zeros((0, 2))
                )
                n_mouths += len(mouths) > 0
                f_rgba, f_shore, f_far = rgba, shore, far
                seen = observed.get(fid)
                obs = seen.rgb if seen else None
                if obs_cfg and obs is not None:
                    target = np.asarray(obs, float)
                    rend = obs_cfg.get("render")
                    if rend:  # solve so the rendered water shows the observed colour
                        target = solve_render(target, rend["samples"])
                    by = float(obs_cfg["strength"]) * (target - np.asarray(rgba[:3], float))
                    f_rgba = shifted(rgba, by) or rgba
                    f_shore, f_far = shifted(shore, by), shifted(far, by)
                shoreline = None
                if shore is not None and not channel:
                    bank = shorelines.get(fid)
                    shoreline = shore_tree(geom) if bank is None else shore_trees[id(bank)]
                zs = []
                draped_v = total_v = 0
                for cell, piece in pieces.items():
                    xyz, tris = drape(piece, flat, terrain, drape_cfg)
                    if not len(tris):
                        continue
                    total_v += len(xyz)
                    zs.append(xyz[:, 2])
                    if dry:
                        bed = bed_colours(xyz[:, :2], ortho, ortho_tf, bed_rgb, bed_weight)
                        by_cell.setdefault(cell, []).append(
                            FeatureMesh(
                                row, xyz, tris, (*bed_rgb, 255),
                                vertex_rgba=bed, material=bed_material,
                            )
                        )  # fmt: skip
                        continue
                    if not channel:
                        draped_v += int((xyz[:, 2] > level + off + 1e-3).sum())
                    vrgba, uv = shade(shoreline, xyz, channel, mouths, f_rgba, f_shore, f_far)
                    by_cell.setdefault(cell, []).append(
                        FeatureMesh(row, xyz, tris, f_rgba, vertex_rgba=vrgba, uv=uv)
                    )
                if dry:
                    level = float("nan")
                    draped_v = total_v
                elif channel:
                    # A channel's "level" is the median of its draped surface.
                    level = float(np.median(np.concatenate(zs))) - off if zs else float("nan")
                    draped_v = total_v
                z = level + off
                pts = interior_samples(geom, SAMPLE_STEP_M)
                t = terrain(pts[:, 0], pts[:, 1]) if len(pts) else np.zeros(0)
                t = t[np.isfinite(t)]
                hidden = float((t > z).mean()) if len(t) else None
                near = float((np.abs(t - z) < off).mean()) if len(t) else None
                if not channel and not dry:  # draped surfaces sit at the offset
                    coverage.append((fid, len(t), hidden, near))
                rp = geom.representative_point()
                companion.append(
                    {
                        **row,
                        "geometry": geom,
                        "tile_ids": sorted(grid.tile_id(c) for c in pieces),
                        "surface_elev_at_point_m": None if channel or dry else round(z, 3),
                        "water_level_m": None if dry else round(level, 3),
                        "level_source": source,
                        "class9_points": n9,
                        "confidence_level": state["confidence"] if dry else CONFIDENCE[source],
                        "terrain_above_share": None
                        if hidden is None or channel or dry  # no single level here
                        else round(hidden, 4),
                        "draped_vertex_share": round(draped_v / total_v, 4) if total_v else None,
                        "is_intermittent": rec.get("is_intermittent"),
                        "vertical_datum": crs.region().vertical_crs,
                        "source_release": rec.get("source_release"),
                        "source_properties": rec.get("source_properties"),
                        # level from the DEM, or from the LiDAR water points (provenance)
                        "licence_refs": provenance.refs(
                            rec.get("licence_refs"),
                            provenance.role_ids(ctx.lock, "dem"),
                            provenance.role_ids(ctx.lock, "lidar")
                            if source == "lidar_class9_median" or (dry and state.get("lidar"))
                            else None,
                            provenance.role_ids(ctx.lock, "imagery")
                            if (dry and (state.get("imagery") or ortho is not None))
                            or obs is not None
                            else None,
                            provenance.role_ids(ctx.lock, "satellite_series")
                            if dry and "sentinel2" in str(state.get("basis", ""))
                            else None,
                        ),
                        "reconstruction_params": json.dumps(
                            {
                                "surface_offset_m": off,
                                "channel_width_m": width,
                                "state": state,
                                "rule": {k: cfg["dry"][k] for k in sorted(cfg["dry"])},
                            }
                            if dry
                            else {"surface_offset_m": off, "channel_width_m": width}
                            if channel
                            else {
                                "surface_offset_m": off,
                                "min_class9_points": cfg["min_class9_points"],
                            },
                            sort_keys=True,
                        ),
                        "algorithm_version": self.algorithm_version,
                        "style_choices": json.dumps(
                            {
                                "dry_bed": {
                                    "colour": "#{:02x}{:02x}{:02x}".format(*bed_rgb),
                                    "ortho_weight": bed_weight,
                                }
                            }
                            if dry
                            else {
                                "colour": cfg["colour"],
                                "alpha": cfg["alpha"],
                                **(
                                    {"shore_colour": cfg["shore_colour"], "gradient_m": gradient_m}
                                    if shore is not None
                                    else {}
                                ),
                                **(
                                    {"far_colour": cfg["far_colour"], "far_gradient_m": far_m}
                                    if far is not None
                                    else {}
                                ),
                                **({"sediment": sed} if sed and len(mouths) else {}),
                                **({"ripple": ripple} if ripple else {}),
                                **(
                                    {
                                        "observed_colour": {
                                            **obs_cfg,
                                            "rgb": "#{:02x}{:02x}{:02x}".format(*obs),
                                            "pixels": seen.pixels,
                                            "inset_used_m": round(seen.inset_m, 1),
                                            "share": round(seen.share, 3),
                                        }
                                    }
                                    if obs_cfg and seen is not None and obs is not None
                                    else {}
                                ),
                            },
                            sort_keys=True,
                        ),
                        "fallback_reason": f"{n9} class-9 points on {geom.area:.0f} m2: "
                        f"the level of the connected water, not {own[fid][0]:.2f} m"
                        if fid in joined
                        else ""
                        if source in ("lidar_class9_median", "dem_drape", "dry_bed")
                        else f"{n9} class-9 points (< {cfg['min_class9_points']})",
                        "subtype": rec.get("subtype"),
                        "area_m2": round(float(geom.area), 3),
                        "rep_x": rp.x,
                        "rep_y": rp.y,
                    }
                )
        if not by_cell:  # an inland AOI (Tapajós TAP_A03, ADR 0097): an empty layer
            log.info("no water surfaces inside the AOI; the water layer is empty")
            return {"water": 0}

        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        for cell in sorted(by_cell):
            uri = content_uri(cell)
            box, size = surface_glb(
                ws.path / uri,
                by_cell[cell],
                anchor,
                transformer,
                material,
                "water",
                PROPERTY_KEYS,
                level_normals=True,
                encoding=GltfEncoding.from_config(ctx.config.get("gltf")),
            )
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
        doc = layer_tileset(LAYERS["water"], contents, grid, anchor, tiles_version(ctx.config))
        write_json(ws.path / "tileset.json", doc)
        for c in companion:
            del c["rep_x"], c["rep_y"]
        self._write_companion(ws.path / "_companion.parquet", companion)

        qa = self._qa(recs, surfaces, companion, coverage, c9, aoi, cfg, sizes)
        qa["sediment"] = {"enabled": sed is not None, "bodies_with_mouths": n_mouths}
        qa["connected_level"] = {  # levels taken from the water around (ADR 0017)
            "count": len(joined),
            "change_m": {f: round(z - own[f][0], 3) for f, z in sorted(joined.items())},
            # few points, but the water around disagrees or is one body: its own level stays
            "kept_own": {
                f: {"level_m": round(own[f][0], 3), "around_m": [round(v, 3) for v in z]}
                for f, z in sorted(doubtful.items())
            },
        }
        tinted = [f for f, o in observed.items() if o.rgb is not None]
        qa["observed_colour"] = {
            "enabled": bool(obs_cfg),
            "bodies_tinted": len(tinted),
            # How trees over the water were found, and the bodies too little of which can
            # be seen: these keep the style's colours.
            "hidden_by": hidden_by,
            "style_colour": sorted(observed.keys() - set(tinted)),
        }
        # Every wet-or-dry decision with its evidence (ADR 0066), wet ones included.
        qa["wet_or_dry"] = [{"feature_id": fid, **st} for fid, st in sorted(states.items())]
        if any("s2_only" in st for st in states.values()):
            qa["sentinel2_check"] = sentinel2_check(states)
        write_json(ws.path / "water_qa.json", qa)
        layer_box = Box.union(c.box for c in contents.values())
        log.info("water done", **qa["summary"])
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "water_qa.json",
            **qa["summary"],
        }

    def _hidden(
        self, ctx: BuildContext, prep: StageResult, img: npt.NDArray[np.uint8], transform: Any
    ) -> tuple[npt.NDArray[np.bool_] | None, str]:
        """Where trees, boats and bridges hide the water in the imagery. A modelled surface
        (30 m cells at a site without LiDAR) can't show which pixels, so it isn't used."""
        out = prep.outputs
        measured = "dsm" in out and not provenance.is_modelled(ctx.lock, "dsm")
        return hidden_pixels(
            (img.shape[1], img.shape[2]),
            transform,
            prep.dir / out["dem"]["file"],
            prep.dir / out["dsm"]["file"] if measured else None,
        )

    def _states(
        self,
        ctx: BuildContext,
        prep: StageResult,
        recs: Mapping[str, Mapping[str, Any]],
        surfaces: list[tuple[str, BaseGeometry]],
        ws: Workspace,
    ) -> dict[str, dict[str, Any]]:
        """Wet or dry for every surface, from the NDWI raster, the LiDAR point counts
        (ADR 0066) and the Sentinel-2 water frequency (ADR 0067); one resumable step per
        LAZ tile and per scene."""
        dc = ctx.config["water"]["dry"]
        aoi = ctx.aoi.nztm
        cell = float(dc["cell_m"])
        ring = float(dc["ring_m"])
        x0, y0, x1, y1 = aoi.buffer(ring + cell).bounds
        x0, y1 = np.floor(x0 / cell) * cell, np.ceil(y1 / cell) * cell
        shape = (int(np.ceil((y1 - y0) / cell)), int(np.ceil((x1 - x0) / cell)))
        lidar: dict[str, Any] = prep.outputs.get("lidar") or {}
        jobs: dict[str, dict[str, Any]] = {
            f"first_returns/{Path(n).stem}": {
                "laz": str(prep.dir / lidar["dir"] / n),
                "origin": [float(x0), float(y1)],
                "shape": list(shape),
                "cell_m": cell,
                "out": str(ws.path / "_first_returns" / f"{Path(n).stem}.npz"),
            }
            for n in sorted(lidar.get("tiles", []))
        }
        ws.parallel_steps(jobs, point_counts, ctx.workers)
        from affine import Affine

        counts: PointCounts | None = None
        if jobs:
            total = np.zeros(shape, np.int32)
            c9 = np.zeros(shape, np.int32)
            for j in jobs.values():
                with np.load(j["out"]) as z:
                    total += z["total"]
                    c9 += z["c9"]
            counts = PointCounts(total, c9, Affine(cell, 0, float(x0), 0, -cell, float(y1)))
        s2 = self._water_frequency(ctx, ws)
        ndwi = (
            rasterio.open(prep.dir / prep.outputs["ndwi"]["file"])
            if "ndwi" in prep.outputs
            else None
        )
        out: dict[str, dict[str, Any]] = {}
        try:
            for fid, geom in surfaces:
                img = (
                    imagery_evidence(geom, ndwi, dc["ndwi_threshold"], int(dc["min_pixels"]))
                    if ndwi is not None
                    else None
                )
                lid = counts.evidence(geom, ring, int(dc["min_points"])) if counts else None
                sat = s2.evidence(geom, int(dc["s2_min_clear"])) if s2 else None
                inter = recs[fid].get("is_intermittent")
                state, conf, basis = decide(img, lid, inter, dc, sat)
                out[fid] = {
                    "state": state,
                    "confidence": conf,
                    "basis": basis,
                    "imagery": img,
                    "lidar": lid,
                }
                if sat is not None:
                    # The comparison asked for on #33: what Sentinel-2 alone, and with
                    # the LiDAR, would decide where the imagery is not available.
                    out[fid]["sentinel2"] = sat
                    out[fid]["s2_only"] = decide(None, None, inter, dc, sat)[0]
                    out[fid]["s2_lidar"] = decide(None, lid, inter, dc, sat)[0]
        finally:
            if ndwi is not None:
                ndwi.close()
        return out

    def _water_frequency(self, ctx: BuildContext, ws: Workspace) -> WaterFrequency | None:
        """The Sentinel-2 water frequency over the AOI (ADR 0067), or None without a
        locked ``satellite_series``. One resumable step per scene."""
        entry = ctx.entry_by_role("satellite_series", required=False)
        if entry is None:
            return None
        from affine import Affine

        dc = ctx.config["water"]["dry"]
        res = float(dc["s2_res_m"])
        x0, y0, x1, y1 = ctx.aoi.nztm.buffer(2 * res).bounds
        x0, y0 = np.floor(x0 / res) * res, np.floor(y0 / res) * res
        x1, y1 = np.ceil(x1 / res) * res, np.ceil(y1 / res) * res
        jobs: dict[str, dict[str, Any]] = {
            f"s2_scene/{sc['item']}": {
                **sc,
                "bounds": [float(x0), float(y0), float(x1), float(y1)],
                "res_m": res,
                "crs": crs.horizontal_crs(),
                "ndwi_threshold": float(dc["s2_ndwi_threshold"]),
                "out": str(ws.path / "_s2" / f"{sc['item']}.npz"),
            }
            for sc in scene_jobs(entry)
        }
        (ws.path / "_s2").mkdir(exist_ok=True)
        ws.parallel_steps(jobs, scene_water, ctx.workers)
        shape = (round((y1 - y0) / res), round((x1 - x0) / res))
        clear = np.zeros(shape, np.int32)
        water = np.zeros(shape, np.int32)
        for j in jobs.values():
            with np.load(j["out"]) as z:
                clear += z["clear"]
                water += z["water"]
        transform = Affine(res, 0, float(x0), 0, -res, float(y1))
        return WaterFrequency(clear, water, transform, len(jobs))

    @staticmethod
    def _row(
        rec: Mapping[str, Any],
        level: float,
        source: str,
        style_ref: str,
        width: float | None = None,
        confidence: float | None = None,
    ) -> dict[str, Any]:
        def s(v: Any) -> str | None:
            return None if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)

        return {
            "feature_id": rec["feature_id"],
            "feature_type": "water",
            "name": s(rec.get("name")),
            "class": s(rec.get("class")),
            "source_provider": s(rec.get("source_provider")),
            "source_record_id": s(rec.get("source_record_id")),
            "height_m": None,
            "height_confidence": CONFIDENCE[source] if confidence is None else confidence,
            "lod": "n/a",
            "reconstruction_method": (
                "dry bed (measured, ADR 0066): draped on the terrain + 0.05 m, "
                "coloured from the ortho"
                if source == "dry_bed"
                else f"channel {width:g} m wide from the water line, draped on the terrain + 0.05 m"
                if width is not None
                else f"flat at {source.replace('_', ' ')} level + 0.05 m"
            ),
            "synthetic_appearance": 1,
            "style_profile": style_ref,
        }

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")

    @staticmethod
    def _qa(
        recs: Mapping[str, Mapping[str, Any]],
        surfaces: list[tuple[str, BaseGeometry]],
        companion: list[dict[str, Any]],
        coverage: list[tuple[str, int, float | None, float | None]],
        c9: FloatArray,
        aoi: BaseGeometry,
        cfg: Mapping[str, Any],
        sizes: Mapping[str, int],
    ) -> dict[str, Any]:
        water = shapely.union_all([g for _, g in surfaces]) if surfaces else shapely.Polygon()
        buf = water.buffer(float(cfg["gap_line_buffer_m"]))
        shapely.prepare(buf)
        outside = (
            ~shapely.contains_xy(buf, c9[:, 0], c9[:, 1]) if len(c9) else np.zeros(0, dtype=bool)
        )
        lines: list[dict[str, Any]] = []
        for fid, r in recs.items():
            g = r["geometry"]
            if g.geom_type not in ("LineString", "MultiLineString"):
                continue
            inside = shapely.intersection(g, aoi)
            if inside.is_empty:
                continue
            gap = shapely.difference(inside, buf)
            lines.append(
                {
                    "feature_id": fid,
                    "class": r.get("class"),
                    "name": r.get("name") if isinstance(r.get("name"), str) else None,
                    "length_m": round(float(inside.length), 1),
                    "uncovered_m": round(float(gap.length), 1),
                }
            )
        by_source: dict[str, int] = {}
        for c in companion:
            by_source[c["level_source"]] = by_source.get(c["level_source"], 0) + 1
        n_samples = sum(n for _, n, _, _ in coverage)
        hidden = (
            sum(n * h for _, n, h, _ in coverage if h is not None) / n_samples
            if n_samples
            else None
        )
        near = (
            sum(n * x for _, n, _, x in coverage if x is not None) / n_samples
            if n_samples
            else None
        )
        gap_lines = [x for x in lines if x["uncovered_m"] > 0]
        summary = {
            "water_polygons": sum(
                c["level_source"] not in ("dem_drape", "dry_bed") for c in companion
            ),
            "dry_beds": by_source.get("dry_bed", 0),
            "dry_bed_area_m2": round(
                sum(c["area_m2"] for c in companion if c["level_source"] == "dry_bed"), 1
            ),
            "channels": by_source.get("dem_drape", 0),
            "channel_area_m2": round(
                sum(c["area_m2"] for c in companion if c["level_source"] == "dem_drape"), 1
            ),
            "area_m2": round(float(water.area), 1),
            "level_lidar": by_source.get("lidar_class9_median", 0),
            "level_dem_fallback": by_source.get("dem_p5", 0),
            "terrain_above_share": None if hidden is None else round(hidden, 4),
            "terrain_within_offset_share": None if near is None else round(near, 4),
            "class9_outside_share": round(float(outside.mean()), 4) if len(c9) else None,
            "gap_lines": len(gap_lines),
            "gap_line_length_m": round(sum(x["uncovered_m"] for x in gap_lines), 1),
        }
        return {
            "summary": summary,
            "polygons": [
                {
                    k: c[k]
                    for k in (
                        "feature_id",
                        "name",
                        "class",
                        "area_m2",
                        "water_level_m",
                        "level_source",
                        "class9_points",
                        "terrain_above_share",
                        "draped_vertex_share",
                        "is_intermittent",
                    )
                }
                for c in companion
            ],
            "class9_points_in_aoi": len(c9),
            "class9_outside_polygons": int(outside.sum()),
            "gaps": {
                "lines_in_aoi": len(lines),
                "lines_uncovered_by_polygons": sorted(gap_lines, key=lambda x: -x["uncovered_m"]),
            },
            "tiles": len(sizes),
            "glb_bytes_max": max(sizes.values()) if sizes else 0,
        }
