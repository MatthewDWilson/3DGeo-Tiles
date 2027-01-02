# SPDX-License-Identifier: AGPL-3.0-or-later
"""Raw context metrics per analysis unit (Phase 2 plan B1, ADR 0055).

An analysis unit is a polygon: a 100 m grid cell or a street block. Each metric
describes what is in the unit from the canonical features, the stage companions and
the LiDAR rasters; none changes any geometry or style.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pandas as pd
import shapely

#: OSM/Overture land classes grouped into the shares the labels read.
LAND_GROUPS: dict[str, tuple[str, ...]] = {
    "residential": ("residential", "garages", "allotments"),
    "commercial": ("retail", "commercial", "office"),
    "industrial": ("industrial", "railway", "port", "quarry", "landfill", "brownfield",
                   "construction", "depot"),
    "civic": ("school", "kindergarten", "university", "college", "hospital", "religious",
              "military", "education"),
    "green": ("park", "grass", "pitch", "playground", "garden", "golf_course", "fairway",
              "green", "tee", "dog_park", "recreation_ground", "cemetery", "village_green",
              "bunker", "rough", "stadium"),
    "agricultural": ("farmland", "meadow", "orchard", "vineyard", "farmyard", "pasture",
                     "greenhouse_horticulture", "plant_nursery", "animal_keeping"),
    "natural": ("scrub", "wood", "forest", "heath", "wetland", "grassland", "nature_reserve",
                "shrub", "mangrove", "beach", "sand", "bare_rock", "scree", "moor"),
}  # fmt: skip
#: Transport classes that are not part of the street network that forms blocks.
MINOR_PATHS = ("footway", "path", "cycleway", "steps", "pedestrian", "track", "bridleway")
#: Canopy: nDSM above this, outside building footprints.
CANOPY_MIN_M = 2.0


def units_grid(aoi: shapely.Geometry, size_m: float, origin: tuple[float, float]) -> gpd.GeoSeries:
    """Grid cells of ``size_m`` aligned to ``origin`` that intersect the AOI, clipped to
    it; index ``"<ix>_<iy>"``."""
    minx, miny, maxx, maxy = aoi.bounds
    ox, oy = origin
    ix0, iy0 = int(np.floor((minx - ox) / size_m)), int(np.floor((miny - oy) / size_m))
    ix1, iy1 = int(np.floor((maxx - ox) / size_m)), int(np.floor((maxy - oy) / size_m))
    ids, geoms = [], []
    for iy in range(iy0, iy1 + 1):
        for ix in range(ix0, ix1 + 1):
            cell = shapely.box(ox + ix * size_m, oy + iy * size_m, ox + (ix + 1) * size_m,
                               oy + (iy + 1) * size_m)  # fmt: skip
            part = cell.intersection(aoi)
            if part.area >= 0.25 * size_m * size_m:  # a sliver cell says little
                ids.append(f"{ix}_{iy}")
                geoms.append(part)
    return gpd.GeoSeries(geoms, index=pd.Index(ids, name="unit_id"))


def street_blocks(
    aoi: shapely.Geometry, transport: gpd.GeoDataFrame, min_area_m2: float = 500.0
) -> gpd.GeoSeries:
    """Street blocks: the AOI cut by the street network (centrelines, minor paths left
    out), each at least ``min_area_m2``; index ``"b<n>"`` in a stable order."""
    lines = transport[~transport["class"].isin(MINOR_PATHS)].geometry
    lines = lines[lines.geom_type.isin(["LineString", "MultiLineString"])]
    edges = shapely.union_all([*lines.values, aoi.boundary])
    polys = [p for p in shapely.get_parts(shapely.polygonize(shapely.get_parts(edges)))]
    blocks = [p.intersection(aoi) for p in polys if p.representative_point().within(aoi)]
    blocks = [b for b in blocks if b.area >= min_area_m2]
    # stable: by representative point, south to north then west to east
    keyed = sorted(blocks, key=lambda b: (round(b.representative_point().y, 1),
                                          round(b.representative_point().x, 1)))  # fmt: skip
    return gpd.GeoSeries(
        keyed, index=pd.Index([f"b{i}" for i in range(len(keyed))], name="unit_id")
    )


def _share(units: gpd.GeoSeries, polys: gpd.GeoSeries) -> pd.Series:
    """Share of each unit's area covered by ``polys`` (dissolved first)."""
    if len(polys) == 0:
        return pd.Series(0.0, index=units.index)
    cover = shapely.union_all(shapely.make_valid(polys.values))
    inter = shapely.intersection(units.values, cover)
    return pd.Series(shapely.area(inter) / shapely.area(units.values), index=units.index)


def _by_point(units: gpd.GeoSeries, gdf: gpd.GeoDataFrame) -> pd.Series:
    """For each row of ``gdf``, the unit holding its representative point (or NaN)."""
    if len(gdf) == 0:
        return pd.Series(dtype=object)
    pts = gpd.GeoDataFrame(geometry=np.asarray(gdf.geometry.representative_point()),
                           index=gdf.index)  # fmt: skip
    u = gpd.GeoDataFrame(geometry=units.values, index=units.index)
    j = gpd.sjoin(pts, u.rename_axis("unit_id").reset_index(), how="left", predicate="within")
    return j[~j.index.duplicated()]["unit_id"]


#: Footprint height from the nDSM: this percentile of (DSM - DEM) inside it. Against the
#: built LoD2.2 heights, p95 is off by a median 0.16 m (MAE 0.42 m Tucson, 0.26 m
#: Christchurch); p50 reads 1 m low (ADR 0071).
FOOTPRINT_HEIGHT_PCT = 95.0


def footprint_heights(footprints: gpd.GeoSeries, dem: Any, dsm: Any) -> pd.Series:
    """Height of each footprint from the prepared 1 m DEM and DSM (ADR 0071): the
    ``FOOTPRINT_HEIGHT_PCT`` percentile of the nDSM over its cells; NaN where fewer than
    three cells have both rasters."""
    from rasterio.features import rasterize
    from rasterio.windows import from_bounds

    out = pd.Series(np.nan, index=footprints.index, dtype=float)
    for fid, g in footprints.items():
        if g is None or g.is_empty:
            continue
        win = from_bounds(*g.bounds, transform=dem.transform).round_offsets().round_lengths()
        if win.width < 1 or win.height < 1:
            continue
        z = dem.read(1, window=win, masked=True, boundless=True).astype(np.float64)
        s = dsm.read(1, window=win, masked=True, boundless=True, out_shape=z.shape)
        inside = rasterize([(g, 1)], out_shape=z.shape, transform=dem.window_transform(win))
        v = (s.astype(np.float64) - z).filled(np.nan)[inside.astype(bool)]
        v = v[np.isfinite(v)]
        if v.size >= 3:
            out[fid] = float(np.percentile(v, FOOTPRINT_HEIGHT_PCT))
    return out


def building_metrics(units: gpd.GeoSeries, b: gpd.GeoDataFrame) -> pd.DataFrame:
    """Coverage, count, heights, footprint size, volume density and adjacency, from
    footprints with a ``height_m`` (ADR 0071: the features' footprints, before buildings
    are reconstructed)."""
    out = pd.DataFrame(index=units.index)
    out["bldg_coverage"] = _share(units, b.geometry)
    if len(b) == 0:
        for k in ("bldg_count", "bldg_density_per_ha", "bldg_volume_m3_per_m2",
                  "bldg_adjacent_share"):  # fmt: skip
            out[k] = 0.0
        for k in ("bldg_height_median_m", "bldg_height_p90_m", "bldg_footprint_median_m2"):
            out[k] = np.nan
        return out
    b = b.copy()
    b["unit_id"] = _by_point(units, b)
    b["volume"] = b.geometry.area * b["height_m"].astype(float).clip(lower=0)
    # adjacency: a footprint within 0.5 m of another (terraced, semi-detached, attached)
    tree = shapely.STRtree(b.geometry.values)
    pairs = tree.query(b.geometry.values, predicate="dwithin", distance=0.5)
    touching = np.zeros(len(b), dtype=bool)
    touching[pairs[0][pairs[0] != pairs[1]]] = True
    b["adjacent"] = touching
    g = b.dropna(subset=["unit_id"]).groupby("unit_id")
    area = pd.Series(shapely.area(units.values), index=units.index)
    out["bldg_count"] = g.size().reindex(units.index).fillna(0).astype(int)
    out["bldg_density_per_ha"] = out["bldg_count"] / (area / 10_000.0)
    out["bldg_height_median_m"] = g["height_m"].median().reindex(units.index)
    out["bldg_height_p90_m"] = g["height_m"].quantile(0.9).reindex(units.index)
    out["bldg_footprint_median_m2"] = g.apply(lambda d: float(np.median(d.geometry.area)),
                                              include_groups=False).reindex(units.index)  # fmt: skip  # noqa: E501
    out["bldg_volume_m3_per_m2"] = g["volume"].sum().reindex(units.index).fillna(0.0) / area
    out["bldg_adjacent_share"] = g["adjacent"].mean().reindex(units.index).fillna(0.0)
    return out


def land_metrics(units: gpd.GeoSeries, land: gpd.GeoDataFrame) -> pd.DataFrame:
    """Share of each unit under each land group (OSM/Overture land use and cover)."""
    out = pd.DataFrame(index=units.index)
    for group, classes in LAND_GROUPS.items():
        sel = land[land["class"].isin(classes)].geometry if len(land) else gpd.GeoSeries()
        out[f"land_{group}_share"] = _share(units, sel)
    return out


def raster_metrics(
    units: gpd.GeoSeries,
    dem: Any,
    dsm: Any,
    footprints: gpd.GeoSeries,
) -> pd.DataFrame:
    """Canopy cover and height (nDSM above 2 m outside footprints), and slope, from the
    prepared 1 m rasters (open rasterio datasets on the same grid)."""
    from rasterio.features import geometry_mask
    from rasterio.windows import from_bounds

    out = pd.DataFrame(index=units.index, columns=["canopy_cover", "canopy_height_p90_m",
                                                    "slope_median_deg", "raster_nodata_share"],
                       dtype=float)  # fmt: skip
    fp_tree = shapely.STRtree(footprints.values) if len(footprints) else None
    for uid, geom in units.items():
        win = from_bounds(*geom.bounds, transform=dem.transform).round_offsets().round_lengths()
        z = dem.read(1, window=win, masked=True).astype(np.float64)
        s = dsm.read(1, window=win, masked=True, boundless=True, out_shape=z.shape).astype(
            np.float64
        )
        if z.size == 0:
            continue
        tr = dem.window_transform(win)
        inside = ~geometry_mask([geom], out_shape=z.shape, transform=tr)
        if fp_tree is not None:
            near = footprints.values[fp_tree.query(geom)]
            if len(near):
                inside &= geometry_mask(list(near), out_shape=z.shape, transform=tr)
        valid = inside & ~np.ma.getmaskarray(z) & ~np.ma.getmaskarray(s)
        total = int((~geometry_mask([geom], out_shape=z.shape, transform=tr)).sum())
        if total == 0:
            continue
        ndsm = (s - z).filled(np.nan)
        canopy = valid & (ndsm > CANOPY_MIN_M)
        n_valid = int(valid.sum())
        out.loc[uid, "canopy_cover"] = canopy.sum() / n_valid if n_valid else np.nan
        out.loc[uid, "canopy_height_p90_m"] = (
            float(np.nanpercentile(ndsm[canopy], 90)) if canopy.any() else np.nan
        )
        zz = z.filled(np.nan)
        gy, gx = np.gradient(zz, abs(tr.e), abs(tr.a))
        slope = np.degrees(np.arctan(np.hypot(gx, gy)))
        body = ~geometry_mask([geom], out_shape=z.shape, transform=tr) & np.isfinite(slope)
        out.loc[uid, "slope_median_deg"] = float(np.median(slope[body])) if body.any() else np.nan
        out.loc[uid, "raster_nodata_share"] = 1.0 - n_valid / total if total else 1.0
    return out


#: ESA WorldCover classes (product user manual v2) -> metric names (ADR 0057).
WORLDCOVER = {
    10: "tree",
    20: "shrub",
    30: "grass",
    40: "crop",
    50: "built",
    60: "bare",
    70: "snow",
    80: "water",
    90: "wetland",
    95: "mangrove",
    100: "moss",
}


#: Local Climate Zones (Stewart and Oke 2012; Demuzere et al. v3: 1-10 built, 11-17 = A-G).
LCZ = {i: str(i) for i in range(1, 11)} | dict(zip(range(11, 18), "ABCDEFG", strict=True))

#: CGLS-LC100 forest type layer (product user manual, Collection 3).
FOREST_TYPE = {
    0: "unknown",
    1: "evergreen_needle",
    2: "evergreen_broad",
    3: "deciduous_needle",
    4: "deciduous_broad",
    5: "mixed",
}


def landcover_metrics(
    units: gpd.GeoSeries, tiles: list[Any], crs: Any, res_m: float = 10.0
) -> pd.DataFrame:
    """Share of each unit in each WorldCover class (``wc_<class>_share``) and the share
    without data (``wc_nodata_share``). ``tiles`` are paths to the 10 m CRS84 tiles; they
    are resampled (nearest) onto a ``res_m`` grid in the processing CRS ``crs``."""
    return class_shares(units, tiles, crs, WORLDCOVER, "wc", nodata=0, res_m=res_m)


def categorical_grid(
    tiles: list[Any],
    crs: Any,
    bounds: tuple[float, float, float, float],
    *,
    nodata: int,
    res_m: float = 10.0,
) -> tuple[npt.NDArray[np.uint8], Any]:
    """A categorical CRS84 raster (one or more tiles) resampled by nearest neighbour onto a
    ``res_m`` grid in ``crs`` that covers ``bounds``, snapped outwards to ``res_m``:
    (grid, its affine transform). Cells no tile covers are ``nodata``."""
    import rasterio
    from rasterio.merge import merge
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject, transform_bounds

    x0, y0, x1, y1 = bounds
    x0, y0 = np.floor(x0 / res_m) * res_m, np.floor(y0 / res_m) * res_m
    x1, y1 = np.ceil(x1 / res_m) * res_m, np.ceil(y1 / res_m) * res_m
    width, height = round((x1 - x0) / res_m), round((y1 - y0) / res_m)
    dst_transform = from_origin(x0, y1, res_m, res_m)
    pad = 0.002  # degrees: more than one source pixel (WorldCover 10 m, LCZ/CGLS 100 m)
    lon0, lat0, lon1, lat1 = transform_bounds(crs, "EPSG:4326", x0, y0, x1, y1)
    srcs = [rasterio.open(t) for t in sorted(tiles)]
    try:
        mosaic, src_transform = merge(
            srcs, bounds=(lon0 - pad, lat0 - pad, lon1 + pad, lat1 + pad), nodata=nodata
        )
    finally:
        for src in srcs:
            src.close()
    grid = np.full((height, width), nodata, dtype=np.uint8)
    reproject(
        mosaic[0], grid, src_transform=src_transform, src_crs="EPSG:4326", src_nodata=nodata,
        dst_transform=dst_transform, dst_crs=crs, dst_nodata=nodata,
        resampling=Resampling.nearest,
    )  # fmt: skip
    return grid, dst_transform


def class_shares(
    units: gpd.GeoSeries,
    tiles: list[Any],
    crs: Any,
    classes: Mapping[int, str],
    prefix: str,
    *,
    nodata: int,
    res_m: float = 10.0,
) -> pd.DataFrame:
    """Share of each unit in each class of a categorical CRS84 raster
    (``<prefix>_<name>_share``), plus ``<prefix>_nodata_share``: pixels that are
    ``nodata`` or not in ``classes``. Nearest resampling onto a ``res_m`` grid in ``crs``."""
    from rasterio.features import rasterize

    cols = [f"{prefix}_{v}_share" for v in classes.values()] + [f"{prefix}_nodata_share"]
    if len(units) == 0 or not tiles:
        return pd.DataFrame(np.nan, index=units.index, columns=cols)
    grid, dst_transform = categorical_grid(
        tiles, crs, tuple(units.total_bounds), nodata=nodata, res_m=res_m
    )
    ids = rasterize(
        ((g, i + 1) for i, g in enumerate(units.values)),
        out_shape=grid.shape, transform=dst_transform, fill=0, dtype="int32",
    )  # fmt: skip
    inside = ids > 0
    counts = np.bincount(
        ids[inside].astype(np.int64) * 256 + grid[inside], minlength=(len(units) + 1) * 256
    ).reshape(len(units) + 1, 256)[1:]
    total = counts.sum(axis=1).astype(np.float64)
    out = {f"{prefix}_{v}_share": counts[:, k] for k, v in classes.items()}
    known = sum(counts[:, k] for k in classes)
    out[f"{prefix}_nodata_share"] = counts.sum(axis=1) - known
    with np.errstate(invalid="ignore", divide="ignore"):
        frame = {k: np.where(total > 0, v / total, np.nan) for k, v in out.items()}
    return pd.DataFrame(frame, index=units.index)[cols]


def all_metrics(
    units: gpd.GeoSeries,
    layers: Mapping[str, gpd.GeoDataFrame],
    dem: Any = None,
    dsm: Any = None,
    landcover: tuple[list[Any], Any] | None = None,
    grids: list[tuple[list[Any], Any, Mapping[int, str], str, int]] | None = None,
) -> pd.DataFrame:
    """Every raw metric for ``units`` (columns sorted). ``landcover``: WorldCover tile
    paths and the processing CRS, when the lock has a ``land_cover_grid`` source."""
    b = layers["buildings"]
    parts = [
        building_metrics(units, b),
        land_metrics(units, layers.get("land", gpd.GeoDataFrame({"class": []}, geometry=[]))),
    ]
    roads = layers.get("roads")
    parts.append(
        pd.DataFrame(
            {"road_share": _share(units, roads.geometry if roads is not None else gpd.GeoSeries())}
        )
    )
    water = layers.get("water")
    parts.append(
        pd.DataFrame(
            {"water_share": _share(units, water.geometry if water is not None else gpd.GeoSeries())}
        )
    )
    if dem is not None and dsm is not None:
        parts.append(raster_metrics(units, dem, dsm, b.geometry))
    if landcover is not None:
        parts.append(landcover_metrics(units, landcover[0], landcover[1]))
    for files, crs, classes, prefix, nodata in grids or []:  # LCZ, forest type (ADR 0058)
        parts.append(class_shares(units, files, crs, classes, prefix, nodata=nodata))
    out = pd.concat(parts, axis=1)
    out["area_m2"] = shapely.area(units.values)
    out["impervious_share"] = (out["bldg_coverage"] + out["road_share"]).clip(upper=1.0)
    return out[sorted(out.columns)]


def normalise(raw: pd.DataFrame) -> pd.DataFrame:
    """Percentile rank of each metric within the AOI (0-1, NaN kept): comparable across
    metrics, robust to outliers; the raw values stay for comparison across sites."""
    out = raw.rank(pct=True, na_option="keep")
    out.columns = [f"{c}_pct" for c in raw.columns]
    return out


def as_array(s: pd.Series) -> npt.NDArray[np.float64]:
    out: npt.NDArray[np.float64] = s.to_numpy(dtype=np.float64, na_value=np.nan)
    return out


#: LCZ -> the context labels consistent with it (ADR 0058), for the agreement check
#: only. LCZ classes are broader than ours in places: B (scattered trees) is also open
#: land with trees, so pasture with shelter belts (``agricultural``) or a park
#: (``green_open``) agrees with it; 9 (sparsely built) also covers open low-rise
#: edges. LCZ 4 (open high-rise) has no label of its own.
LCZ_LABELS: dict[str, frozenset[str]] = {
    k: frozenset(v)
    for k, v in {
        "1": {"compact_highrise"},
        "2": {"compact_midrise"},
        "3": {"compact_lowrise"},
        "4": {"open_midrise", "compact_highrise"},
        "5": {"open_midrise"},
        "6": {"open_lowrise"},
        "7": {"sparse_built"},
        "8": {"large_lowrise"},
        "9": {"sparse_built", "open_lowrise"},
        "10": {"large_lowrise"},
        "A": {"woodland"},
        "B": {"woodland", "green_open", "agricultural", "scrub_bare"},
        "C": {"scrub_bare", "agricultural", "woodland"},
        "D": {"agricultural", "green_open"},
        "E": {"paved_open"},
        "F": {"scrub_bare", "agricultural"},
        "G": {"water"},
    }.items()
}


def lcz_agreement(table: pd.DataFrame) -> dict[str, Any]:
    """How often the context label is consistent with the unit's majority LCZ
    (``LCZ_LABELS``): ``top1`` (the label) and ``top2`` (label or runner-up), over
    units with an LCZ and a known label; and the most common label/LCZ pairs."""
    cols = [f"lcz_{c}_share" for c in LCZ.values()]
    if not set(cols) <= set(table.columns):
        return {"units": 0}
    shares = np.nan_to_num(table[cols].to_numpy(dtype=np.float64), nan=-1.0)
    has = np.clip(shares, 0, None).sum(axis=1) > 0.5
    major = np.array(list(LCZ.values()))[np.argmax(shares, axis=1)]
    ok = has & (table["label"] != "unknown").to_numpy()
    if not ok.any():
        return {"units": 0}
    lab = table["label"].to_numpy()[ok]
    lab2 = table["label_2"].to_numpy()[ok]
    lcz = major[ok]
    in1 = np.array([a in LCZ_LABELS[c] for a, c in zip(lab, lcz, strict=True)])
    in2 = in1 | np.array([b in LCZ_LABELS[c] for b, c in zip(lab2, lcz, strict=True)])
    pairs = pd.Series([f"{a} | LCZ {c}" for a, c in zip(lab, lcz, strict=True)]).value_counts()
    return {
        "units": int(ok.sum()),
        "top1": round(float(in1.mean()), 4),
        "top2": round(float(in2.mean()), 4),
        "top_pairs": {str(k): int(n) for k, n in pairs.head(15).items()},
    }
