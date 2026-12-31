# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``prepare`` stage (plan §6.2): DEM/DSM, ortho mosaic, reclassified LiDAR."""

from __future__ import annotations

import json
import shutil
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import geopandas as gpd
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.features.overture import read_records
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageError,
    StageResult,
    Workspace,
    atomic_output,
)
from three_dgeo_tiles.prepare import deck_surface, ground, tall, vertical
from three_dgeo_tiles.prepare.dsm import lidar_dsm, ndvi_raster, ndwi_raster
from three_dgeo_tiles.prepare.gdalenv import data_sources
from three_dgeo_tiles.prepare.lidar import (
    assigned_srs,
    laz_name,
    lidar_inputs,
    reclassify_tile,
)
from three_dgeo_tiles.prepare.ortho import mosaic_ortho
from three_dgeo_tiles.prepare.rasters import aligned_bounds, nodata_share, warp_elevation

log = get_logger(__name__)


class NodataError(StageError):
    """An elevation raster has too much nodata inside the AOI (plan §6.2)."""


def observed_footprint(mask: Path) -> Any:
    """The observed cells of a ``*_observed.tif`` mask as one (multi)polygon in the
    build's CRS (ADR 0145), with holes smaller than 100 m² filled."""
    import rasterio
    from rasterio.features import shapes

    with rasterio.open(mask) as m:
        a = m.read(1)
        polys = [
            shapely.geometry.shape(g)
            for g, v in shapes(a, mask=a == 1, transform=m.transform)
            if v == 1
        ]
    fp = shapely.union_all(polys) if polys else shapely.Polygon()
    return shapely.make_valid(fp.buffer(5.0).buffer(-5.0)) if not fp.is_empty else fp


def write_footprint(fp: Any, dest_dir: Path) -> dict[str, Any]:
    """Write the observed footprint (WKT) for the stages after prepare (ADR 0145)."""
    name = "observed_footprint.wkt"
    with atomic_output(dest_dir / name) as tmp:
        tmp.write_text(shapely.to_wkt(fp, rounding_precision=3) + "\n", encoding="utf-8")
    return {"file": name, "area_m2": round(float(fp.area), 1)}


def height_mosaic(
    entries: Sequence[Any],
    ctx: BuildContext,
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    seam_m: float,
) -> dict[str, Any]:
    """Warp a height role's sources onto the grid in the build's datum and write
    ``dest``. One source: as before (converted only if its datum differs). An observed
    source and the modelled fallback: the observed one over the fallback, blended at the
    seam (ADR 0145); the observed cells are written as ``<dest>_observed.tif`` (1/0)."""
    import numpy as np
    import rasterio

    from three_dgeo_tiles.prepare.mosaic import blend
    from three_dgeo_tiles.prepare.rasters import NODATA

    info: dict[str, Any] = {"sources": [e.source_id for e in entries]}
    paths = []
    for k, entry in enumerate(entries):
        src_srs = vertical.source_srs(entry)
        if src_srs is not None:
            vertical.use_grids()
            c = ctx.aoi.nztm.centroid
            shift = vertical.verify_gdal(src_srs, *vertical.source_point(src_srs, c.x, c.y))
            info.setdefault("converted", {})[entry.source_id] = {
                "from": src_srs, "to": crs.region().processing_crs,
                "shift_at_aoi_centre_m": round(shift, 3),
            }  # fmt: skip
        path = dest if len(entries) == 1 else dest.with_name(f"{dest.stem}_{k}.tif")
        step = global_height_step(entry, ctx) if src_srs is not None else 0.0
        if step:
            info["converted"][entry.source_id]["ellipsoid_step_m"] = step
        with atomic_output(path) as tmp:
            warp_elevation(
                data_sources(entry, ctx.cache_root), tmp, bounds, res, src_srs, add_m=step
            )
        paths.append(path)
    if len(entries) == 1:
        return info
    with rasterio.open(paths[0]) as a, rasterio.open(paths[1]) as b:
        profile = b.profile
        obs, fb = a.read(1).astype(np.float64), b.read(1).astype(np.float64)
    out, ov, stats = blend(obs, fb, NODATA, res, seam_m)
    gt = {**profile, "driver": "GTiff"}
    with atomic_output(dest) as tmp, rasterio.open(tmp, "w", **gt) as w:
        w.write(out.astype(np.float32), 1)
    mask = dest.with_name(f"{dest.stem}_observed.tif")
    mp = {**gt, "dtype": "uint8", "nodata": None}
    with atomic_output(mask) as tmp, rasterio.open(tmp, "w", **mp) as w:
        w.write(ov.astype(np.uint8), 1)
    for p in paths:
        p.unlink()
    return {**info, "seam": {"blend_m": seam_m, **stats}, "observed_mask": mask.name}


def _sum_hist(results: Sequence[Mapping[str, Any]], key: str) -> dict[str, int]:
    total: Counter[str] = Counter()
    for r in results:
        total.update(r.get(key, {}))
    return dict(sorted(total.items(), key=lambda kv: int(kv[0])))


def _moved(hist: Mapping[str, int], points: Mapping[str, int], to_class: int) -> dict[str, int]:
    """``hist`` after ``points`` (by class) have changed to ``to_class``."""
    total = Counter(hist)
    total.subtract(points)
    total[str(to_class)] += sum(points.values())
    return dict(sorted((+total).items(), key=lambda kv: int(kv[0])))


class PrepareStage:
    name = "prepare"
    # 2: LiDAR in PDAL streaming mode (same points, in source order; ADR 0028);
    # 3: LiDAR tiles as named zip members and windowed JPEG 2000 ortho (ADR 0042);
    # 4: a DEM or DSM from several tiles is mosaicked before the warp (0.233.0 kept only
    #    the first tile; a prepare from that version is not reused);
    # 5: tops of tall buildings are taken back from the noise classes (ADR 0065);
    # 6: a surface for bridge decks (ADR 0020, amendment)
    algorithm_version = "6"
    upstream: tuple[str, ...] = ()
    lock_roles: tuple[str, ...] = ("dem", "dsm", "imagery", "lidar", "buildings")
    config_key = "prepare"

    @staticmethod
    def noise_tops(
        ctx: BuildContext,
        ws: Workspace,
        footprints: str,
        rc: Mapping[str, Any],
        jobs: Mapping[str, Mapping[str, Any]],
        results: Mapping[str, Mapping[str, Any]],
    ) -> dict[str, Any]:
        """Give tops of tall buildings that the survey marks as noise the building class in
        the prepared tiles; ``{}`` where there are none (:mod:`~.tall`)."""
        found = [r["noise_tops"] for _, r in sorted(results.items()) if r.get("noise_tops")]
        if not found:
            return {}
        outlines = gpd.read_file(ws.path / footprints).sort_values("idx").geometry.to_numpy()
        wanted = tall.candidates(found, shapely.area(outlines), rc["noise_tops"])
        if not wanted:
            return {}

        own = shapely.buffer(outlines, -float(rc["buffer_m"]))

        def restore() -> dict[str, Any]:
            tiles = [Path(jobs[s]["dest"]) for s, r in results.items() if r["points"]]
            got = tall.restore_tops(tiles, outlines[wanted], rc, ctx.aoi.nztm, own)
            got["outlines"] = [wanted[k] for k in got["outlines"]]
            return got

        got = ws.step("noise_tops", restore)
        for folder in {Path(j["dest"]).parent for j in jobs.values()}:
            tall.forget_swap(folder)
        return got if got["outlines"] else {}

    @staticmethod
    def dem_modelled(ctx: BuildContext) -> bool:
        """Whether any ground source is modelled (ADR 0097), alone or as the fallback
        beside an observed one (ADR 0145)."""
        return any((e.version or {}).get("modelled") is True for e in ctx.entries_by_role("dem"))

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The rule for modelled ground under large buildings (#321), only where the
        ground is modelled: sites on observed ground keep their fingerprints."""
        if not self.dem_modelled(ctx):
            return None
        return {
            "ground_under_buildings": {
                "version": ground.VERSION,
                "min_area_m2": ground.MIN_AREA_M2,
                "edge_m": ground.EDGE_M,
                "min_drop_m": ground.MIN_DROP_M,
                "ring_m": ground.RING_M,
                "max_observed_share": ground.MAX_OBSERVED_SHARE,
            }
        }

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = ctx.config["prepare"]
        halo = ctx.aoi.halo(ctx.halo_m)
        out: dict[str, Any] = {}

        # 1. DEM and DSM on the aligned grid; nodata check inside the AOI.
        grid_bounds = aligned_bounds(halo.bounds, cfg["raster_pad_m"], cfg["dem_res_m"])
        for role, name in (("dem", "dem_1m.tif"), ("dsm", "dsm_1m.tif")):
            entries = ctx.entries_by_role(role, required=role == "dem")
            if not entries:
                continue

            def make_raster(
                entries: Any = entries, name: str = name, role: str = role
            ) -> dict[str, Any]:
                dest = ws.path / name
                info = height_mosaic(
                    entries, ctx, dest, grid_bounds, cfg["dem_res_m"],
                    float(cfg.get("seam_blend_m", 50.0)),
                )  # fmt: skip
                # A seam step over the limit stops the build here, inside the step, so
                # that a mosaic in the wrong datum is not kept for a resumed run
                step = info.get("seam", {}).get("seam_step_median_m")
                limit = float(cfg.get("seam_max_step_m", 5.0))
                if step is not None and step > limit:
                    raise StageError(
                        f"{role}: the observed and modelled heights differ by {step:.2f} m "
                        f"(median) along the seam, over {limit:g} m: probably a vertical "
                        "datum error (ADR 0145)"
                    )
                share = nodata_share(dest, ctx.aoi.nztm)
                return {
                    "file": name, "bounds": list(grid_bounds), "nodata_share_aoi": share,
                    **info,
                }  # fmt: skip

            res = ws.step(role, make_raster)
            if res["nodata_share_aoi"] > cfg["nodata_max_share"]:
                raise NodataError(
                    f"{role}: nodata covers {res['nodata_share_aoi']:.2%} of the AOI "
                    f"(limit {cfg['nodata_max_share']:.2%})"
                )
            out[role] = res

        # 2. Ortho mosaic over the AOI + halo.
        imagery = ctx.entry_by_role("imagery", required=False)
        if imagery is not None:
            oc = cfg["ortho"]
            ortho_bounds = aligned_bounds(halo.bounds, 0.0, oc["align_m"])

            def make_ortho() -> dict[str, Any]:
                dest = ws.path / "ortho.tif"
                with atomic_output(dest) as tmp:
                    info = mosaic_ortho(
                        data_sources(imagery, ctx.cache_root),
                        tmp,
                        ortho_bounds,
                        res=oc["res_m"],
                        resampling=oc["resampling"],
                        quality=oc["jpeg_quality"],
                        window_m=oc.get("window_m", 500.0),
                        window_workers=oc.get("window_workers", 2),
                    )
                return {"file": "ortho.tif", "bounds": list(ortho_bounds), **info}

            out["ortho"] = ws.step("ortho", make_ortho)

            # NDVI where the profile names the imagery's near-infrared band (NAIP: 4).
            # Not guessed: LINZ's fourth band is alpha (ADR 0065).
            if oc.get("nir_band"):

                def make_ndvi() -> dict[str, Any]:
                    dest = ws.path / "ndvi.tif"
                    with atomic_output(dest) as tmp:
                        stats = ndvi_raster(
                            data_sources(imagery, ctx.cache_root),
                            tmp,
                            (ortho_bounds[0], ortho_bounds[1], ortho_bounds[2], ortho_bounds[3]),
                            float(oc.get("ndvi_res_m", 0.5)),
                            int(oc["nir_band"]),
                        )
                    return {"file": dest.name, "nir_band": int(oc["nir_band"]), **stats}

                out["ndvi"] = ws.step("ndvi", make_ndvi)

            # NDWI where the profile also names the green band (NAIP: 2), for the
            # wet-or-dry decision on water features (ADR 0066).
            if oc.get("nir_band") and oc.get("green_band"):

                def make_ndwi() -> dict[str, Any]:
                    dest = ws.path / "ndwi.tif"
                    with atomic_output(dest) as tmp:
                        stats = ndwi_raster(
                            data_sources(imagery, ctx.cache_root),
                            tmp,
                            (ortho_bounds[0], ortho_bounds[1], ortho_bounds[2], ortho_bounds[3]),
                            float(oc.get("ndvi_res_m", 0.5)),
                            int(oc["green_band"]),
                            int(oc["nir_band"]),
                        )
                    return {"file": dest.name, "green_band": int(oc["green_band"]), **stats}

                out["ndwi"] = ws.step("ndwi", make_ndwi)

        # 3. Buffered footprints for the reclassification overlay.
        rc = cfg["reclass"]
        buildings = ctx.entry_by_role("buildings")
        assert buildings is not None

        def make_footprints() -> dict[str, Any]:
            path = ctx.asset_file(buildings)
            polys = []
            for rec in read_records(path):
                g = shapely.make_valid(rec["geometry"])
                parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
                if parts and halo.intersects(g):
                    polys.append(shapely.MultiPolygon(parts).buffer(rc["buffer_m"]))
            gdf = gpd.GeoDataFrame(
                {"cls": [rc["to_class"]] * len(polys), "idx": range(len(polys))},
                geometry=polys,
                crs=crs.horizontal_crs(),
            )
            dest = ws.path / "footprints_buffered.fgb"
            with atomic_output(dest) as tmp:
                gdf.to_file(tmp, driver="FlatGeobuf", SPATIAL_INDEX="NO")
            return {"file": dest.name, "count": len(polys)}

        out["footprints"] = ws.step("footprints", make_footprints)

        # 3b. Modelled ground under large buildings is filled from around them (#321):
        # the stages after this one read the ground from the file named here.
        if "dem" in out and self.dem_modelled(ctx):

            def make_ground() -> dict[str, Any]:
                outlines = []
                for rec in read_records(ctx.asset_file(buildings)):
                    g = shapely.make_valid(rec["geometry"])
                    outlines += [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
                dest = ws.path / "dem_1m_ground.tif"
                mask = out["dem"].get("observed_mask")
                with atomic_output(dest) as tmp:
                    stats = ground.flatten_under(
                        ws.path / out["dem"]["file"], tmp, outlines,
                        ws.path / mask if mask else None,
                    )  # fmt: skip
                return {"file": dest.name, **stats}

            got = ws.step("ground_under_buildings", make_ground)
            out["dem"] = {
                **out["dem"],
                "file": got["file"],
                "ground_under_buildings": {k: v for k, v in got.items() if k != "file"},
            }

        # 4. LiDAR tiles in parallel; each finished tile is a resumable step.
        lidars = ctx.entries_by_role("lidar")
        (ws.path / "lidar").mkdir(exist_ok=True)
        # ADR 0145: with an observed source and the modelled fallback, the modelled points
        # are kept only outside the observed DEM's data (its footprint)
        observed_fp = None
        if len(lidars) > 1:
            mask = out["dem"].get("observed_mask")
            if mask is None:
                raise StageError(
                    "an observed and a modelled LiDAR source need an observed and a modelled "
                    "DEM too, for the footprint between them (ADR 0145)"
                )
            observed_fp = observed_footprint(ws.path / mask)
            out["observed_footprint"] = write_footprint(observed_fp, ws.path)
        jobs: dict[str, dict[str, Any]] = {}
        bridge_classes: dict[str, list[int]] = {}
        for lidar in lidars:
            crop = halo
            if observed_fp is not None and (lidar.version or {}).get("modelled") is True:
                crop = halo.difference(observed_fp)
            src_srs = vertical.source_srs(lidar)
            reproject = probe = None
            if src_srs is not None:
                reproject = [src_srs, crs.region().processing_crs]
                c = ctx.aoi.nztm.centroid
                probe = list(vertical.source_point(src_srs, c.x, c.y))
            for src, member in lidar_inputs(lidar, data_sources(lidar, ctx.cache_root)):
                if src.startswith("/vsicurl/"):
                    raise StageError(f"LiDAR tile not in the cache (run acquire): {src}")
                tile = laz_name(Path(member or src).name)
                if f"lidar/{tile}" in jobs:
                    raise StageError(f"two LiDAR sources have a tile named {tile}")
                bridge_classes[f"lidar/{tile}"] = deck_surface.deck_classes(
                    cfg.get("deck_classes", {}), lidar.source_id
                )
                jobs[f"lidar/{tile}"] = {
                    "src": src,
                    "member": member,
                    "dest": str(ws.path / "lidar" / tile),
                    # Tiles without a CRS in the header (swisstopo LAS 1.2, ADR 0040) get
                    # the source's; NZ tiles carry theirs and are read as before.
                    "srs": assigned_srs(lidar),
                    "crop_wkt": crop.wkt,
                    "aoi_wkt": ctx.aoi.nztm.wkt,
                    "dem": str(ws.path / out["dem"]["file"]),
                    "footprints": str(ws.path / out["footprints"]["file"]),
                    "reclass": rc,
                    **({"reproject": reproject, "probe_xy": probe} if reproject else {}),
                }
        results = ws.parallel_steps(jobs, reclassify_tile, ctx.workers)
        tiles = [results[s] for s in sorted(results)]
        # 4b. Tops of tall buildings that the survey marks as noise (row 68), decided once
        # per building over all its tiles.
        tops = self.noise_tops(ctx, ws, out["footprints"]["file"], rc, jobs, results)
        hist = {
            "before_aoi": _sum_hist(tiles, "before_aoi"),
            "after_aoi": _sum_hist(tiles, "after_aoi"),
            "before_all": _sum_hist(tiles, "before"),
            "after_all": _sum_hist(tiles, "after"),
            "reclassified": sum(t.get("reclassified", 0) for t in tiles),
            "points": sum(t.get("points", 0) for t in tiles),
            "points_in_aoi": sum(t.get("points_in_aoi", 0) for t in tiles),
            "tiles": len(tiles),
            "rule": {
                "from_classes": rc["from_classes"],
                "to_class": rc["to_class"],
                "hag_min_m": rc["hag_min_m"],
                "footprint_buffer_m": rc["buffer_m"],
            },
        }
        if tops:
            hist["noise_tops"] = tops
            for key, moved in (("after_aoi", "points_in_aoi"), ("after_all", "points")):
                hist[key] = _moved(hist[key], tops[moved], rc["to_class"])
            hist["reclassified"] += sum(tops["points"].values())
        (ws.path / "class_histogram.json").write_text(
            json.dumps(hist, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
        # 5. Without a DSM source (USGS 3DEP has none), a DSM from the LiDAR (ADR 0065).
        if "dsm" not in out:
            laz_files = [Path(j["dest"]) for s, j in jobs.items() if results[s]["points"]]

            def make_lidar_dsm() -> dict[str, Any]:
                dest = ws.path / "dsm_1m.tif"
                with atomic_output(dest) as tmp:
                    stats = lidar_dsm(laz_files, ws.path / out["dem"]["file"], tmp)
                return {
                    "file": dest.name,
                    "bounds": out["dem"]["bounds"],
                    "source": "lidar (highest non-noise return per cell)",
                    **stats,
                }

            out["dsm"] = ws.step("dsm_from_lidar", make_lidar_dsm)
        # 6. The surface that decks with marked bridge points are measured on.
        parts_dir = ws.path / "deck_parts"
        parts_dir.mkdir(exist_ok=True)
        deck_jobs = {
            f"deck_parts/{Path(j['dest']).stem}": {
                "laz": j["dest"],
                "dem": str(ws.path / out["dem"]["file"]),
                "dest": str(parts_dir / f"{Path(j['dest']).stem}.npz"),
                "deck_classes": bridge_classes[s],
            }
            for s, j in jobs.items()
            if results[s]["points"]
        }
        ws.parallel_steps(deck_jobs, deck_surface.tile_surface, ctx.workers)

        def make_deck_surface() -> dict[str, Any]:
            dest = ws.path / "deck_surface_1m.tif"
            with atomic_output(dest) as tmp:
                stats = deck_surface.write_surface(
                    sorted(parts_dir.glob("*.npz")),
                    ws.path / out["dem"]["file"],
                    ws.path / out["dsm"]["file"],
                    tmp,
                )
            return {"file": dest.name, **stats}

        out["deck_surface"] = ws.step("deck_surface", make_deck_surface)
        shutil.rmtree(parts_dir)
        out["lidar"] = {
            "dir": "lidar",
            "tiles": sorted(Path(j["dest"]).name for s, j in jobs.items() if results[s]["points"]),
            "histogram": "class_histogram.json",
            "points_in_aoi": hist["points_in_aoi"],
            "reclassified": hist["reclassified"],
        }
        return out


#: Heights on a global geoid (EGM2008, EGM96), whose ellipsoid is the global one.
GLOBAL_VERTICAL = frozenset({"EPSG:3855", "EPSG:5773"})


def global_height_step(entry: Any, ctx: BuildContext) -> float:
    """What PROJ leaves out when it converts a global-geoid height into a NAD83 region's
    (ADR 0153 §4): it treats NAD83 and WGS 84 as one ellipsoid, so the result is too low
    by the NAD83 step. The step at the AOI's centre (it changes by millimetres across a
    site); 0 for other sources and regions."""
    if entry.vertical_crs not in GLOBAL_VERTICAL:
        return 0.0
    import pyproj

    c = ctx.aoi.nztm.centroid
    to_ll = pyproj.Transformer.from_crs(crs.horizontal_crs(), "EPSG:4326", always_xy=True)
    lon, lat = to_ll.transform(c.x, c.y, errcheck=True)
    return round(float(crs.ellipsoid_step([lon], [lat])[0]), 4)
