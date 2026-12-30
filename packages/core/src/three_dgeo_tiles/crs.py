# SPDX-License-Identifier: AGPL-3.0-or-later
"""Coordinate pipeline (plan §5.1).

The processing CRS comes from the **region** (``config/regions/<id>.yml``, ADR 0039):
a projected horizontal CRS plus a national height system and its geoid grid. The
default region, ``nz``, is NZTM2000 (EPSG:2193) + NZVD2016 height (EPSG:7839). Output
vertices are local ENU metres about a shared anchor, written to glTF as
``(E, U, -N)``; each layer's root ``transform`` is the ENU->ECEF matrix at the
anchor.

The region is chosen by the source profile, recorded in the lock, and passed to
worker processes in ``$THREEDGEO_REGION`` (they are spawned, so they do not share
module state). Names such as ``nztm_to_enu`` and ``Aoi.nztm`` predate regions and
mean "the processing CRS".

The geoid guard is mandatory: without the region's grid PROJ silently falls back
to a *ballpark* vertical transform (h == H), sinking the whole scene by the geoid
separation (about 12 m in NZ, 47 m in Switzerland). :func:`assert_geoid_available`
fails hard in that case.
"""

from __future__ import annotations

import functools
import json
import os
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import numpy.typing as npt
import pyproj
import yaml
from pydantic import BaseModel, ConfigDict
from pyproj.transformer import Transformer, TransformerGroup

from three_dgeo_tiles.config import proj_grid_dir, repo_root

NZTM = "EPSG:2193"
NZVD2016 = "EPSG:7839"  # NOT 7893 (plan C1)
PROCESSING_CRS = f"{NZTM}+7839"
WGS84_3D = "EPSG:4979"
ECEF = "EPSG:4978"
CRS84 = "OGC:CRS84"

GEOID_GRID = "nz_linz_nzgeoid2016.tif"
#: sha256 of the grid fetched on 2026-12-09 (5,232,082 bytes). A mismatch is only a
#: warning (R1 decision): PROJ-data may republish the grid; the separation check gates.
GEOID_GRID_SHA256 = "b986261d778e30b52b7d9ae24280c704c280c13bb02e51f3dca65fa862d1f027"
#: Expected NZVD2016 -> ellipsoid separation in the Kaiapoi AOI (plan C2, §5.1).
GEOID_SEPARATION_RANGE = (11.9, 12.5)
#: A point near the centre of the POC AOI (NZTM metres), used when no anchor is given.
DEFAULT_CHECK_POINT = (1571856.0, 5196643.5)

FloatArray = npt.NDArray[np.float64]

REGION_ENV = "THREEDGEO_REGION"
#: Locks written before 0.16.0 leave ``region`` out for NZ (ADR 0079); only those are
#: read as ``nz``, with a warning. Nothing else defaults to a region.
LEGACY_LOCK_REGION = "nz"


class RegionNotSetError(RuntimeError):
    """No region is active: profiles must name one (``region:``; ADR 0079)."""


class Region(BaseModel):
    """A region profile (ADR 0039): CRS, height system, geoid grid and its checks."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    #: ISO 3166-1 alpha-2 code (also the style profiles' ``country``).
    country: str
    horizontal_crs: str
    horizontal_name: str
    vertical_crs: str
    vertical_name: str
    geoid_grid: str
    #: A mismatch is only a warning (R1 decision); the separation check gates.
    geoid_sha256: str
    #: Expected ellipsoid-minus-height separation in the region's AOIs.
    separation_range: tuple[float, float]
    #: A point (processing CRS metres) for the separation check.
    check_point: tuple[float, float]
    #: The tiling grid file, relative to the repository root.
    grid: str
    #: ``proj``: PROJ's best grid-based operation for the compound CRS (NZ, CH).
    #: ``compose``: PROJ has no such operation (Luxembourg's NG95, ADR 0042), so use
    #: PROJ's best horizontal operation and add the geoid grid's separation to H.
    geoid_operation: Literal["proj", "compose"] = "proj"
    #: The side of the road traffic keeps to (give-way lines cover the approach lane).
    traffic_side: Literal["left", "right"] = "left"

    @property
    def processing_crs(self) -> str:
        """Compound horizontal + vertical CRS, e.g. ``EPSG:2193+7839``."""
        return f"{self.horizontal_crs}+{self.vertical_crs.split(':')[1]}"


#: The NZ region, also used outside a checkout (no ``config/regions``).
NZ_REGION = Region(
    id="nz",
    country="NZ",
    horizontal_crs=NZTM,
    horizontal_name="NZTM2000",
    vertical_crs=NZVD2016,
    vertical_name="NZVD2016",
    geoid_grid=GEOID_GRID,
    geoid_sha256=GEOID_GRID_SHA256,
    separation_range=GEOID_SEPARATION_RANGE,
    check_point=DEFAULT_CHECK_POINT,
    grid="config/tiling/nztm-quadtree.yml",
)


@functools.cache
def load_region(region_id: str) -> Region:
    """Read ``config/regions/<id>.yml``; ``nz`` falls back to :data:`NZ_REGION` outside
    a checkout (asked for by name, never as a default)."""
    root = repo_root()
    path = root / "config" / "regions" / f"{region_id}.yml" if root is not None else None
    if path is None or not path.is_file():
        if region_id == NZ_REGION.id:
            return NZ_REGION
        raise GeoidGridError(f"unknown region {region_id!r} (no config/regions/{region_id}.yml)")
    region = Region.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    if region.id != region_id:
        raise GeoidGridError(f"{path}: id {region.id!r} does not match the file name")
    return region


def region() -> Region:
    """The active region (``$THREEDGEO_REGION``, set by :func:`set_region` from the
    profile or the lock). There is no default (ADR 0079)."""
    region_id = os.environ.get(REGION_ENV)
    if not region_id:
        raise RegionNotSetError(
            "no region is set: the source profile must name one (region: nz, ch, lu, "
            "us-utm12, ... see config/regions), or set THREEDGEO_REGION"
        )
    return load_region(region_id)


def set_region(region_id: str) -> Region:
    """Make ``region_id`` active here and in worker processes started from now on."""
    found = load_region(region_id)
    os.environ[REGION_ENV] = region_id
    return found


def horizontal_crs() -> str:
    """The active region's projected CRS (``EPSG:2193`` in NZ)."""
    return region().horizontal_crs


@functools.cache
def _to_projected(region_id: str, src: str) -> Transformer:
    return Transformer.from_crs(src, load_region(region_id).horizontal_crs, always_xy=True)


def to_projected(src: str = "OGC:CRS84") -> Transformer:
    """A cached ``src -> processing CRS`` (horizontal) transformer for the active region."""
    return _to_projected(region().id, src)


class GeoidGridError(RuntimeError):
    """The region's geoid grid is missing, or PROJ would not use it."""


def register_grid_dir(grid_dir: Path | None = None) -> Path:
    """Add our PROJ grid directory to PROJ's search path (idempotent)."""
    grid_dir = (grid_dir or proj_grid_dir()).expanduser().resolve()
    current = pyproj.datadir.get_data_dir().split(":")
    if str(grid_dir) not in current:
        pyproj.datadir.append_data_dir(str(grid_dir))
    return grid_dir


def vertical_transformer(grid_dir: Path | None = None) -> Transformer:
    """Return the verified grid-based ``processing CRS -> 4979`` transformer.

    Raises :class:`GeoidGridError` if the best operation is unavailable or the
    chosen pipeline does not apply the region's geoid grid.
    """
    reg = region()
    if reg.geoid_operation == "compose":
        return _composed_transformer(reg, grid_dir)
    if pyproj.network.is_network_enabled():  # type: ignore[attr-defined]
        raise GeoidGridError(
            "PROJ network access is enabled; builds must not fetch grids at run time. "
            "Set PROJ_NETWORK=OFF."
        )
    path = register_grid_dir(grid_dir)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # we raise our own, clearer error
        group = TransformerGroup(reg.processing_crs, WGS84_3D, always_xy=True)
    missing = sorted(
        {g.short_name for op in group.unavailable_operations for g in op.grids if not g.available}
    )
    if not group.best_available or not group.transformers:
        raise GeoidGridError(
            f"Geoid grid not available to PROJ (missing: {', '.join(missing) or 'unknown'}). "
            f"Searched {path}. Run `pixi run fetch-geoid --region {reg.id}`."
        )
    transformer = group.transformers[0]
    definition = transformer.definition
    if reg.geoid_grid not in definition or "vgridshift" not in definition:
        raise GeoidGridError(
            f"Chosen transform does not apply {reg.geoid_grid}: {transformer.description}"
        )
    return transformer


def _composed_transformer(reg: Region, grid_dir: Path | None) -> Transformer:
    """PROJ's best horizontal operation, then H + N from the region's geoid grid.

    For height systems that PROJ cannot reach through a grid (ADR 0042). The horizontal
    path is the one :func:`to_projected` inverts, so features and meshes agree.
    """
    if pyproj.network.is_network_enabled():  # type: ignore[attr-defined]
        raise GeoidGridError("PROJ network access is enabled; set PROJ_NETWORK=OFF.")
    path = register_grid_dir(grid_dir)
    if not (path / reg.geoid_grid).is_file():
        raise GeoidGridError(
            f"Geoid grid {reg.geoid_grid} not in {path}. "
            f"Run `pixi run fetch-geoid --region {reg.id}`."
        )
    horizontal = TransformerGroup(reg.horizontal_crs, "EPSG:4326", always_xy=True).transformers[0]
    definition = horizontal.definition
    tail = "step proj=unitconvert xy_in=rad xy_out=deg"
    # Heights must pass the horizontal step unchanged: either a Helmert path that pushes
    # and pops them (Luxembourg), or no Cartesian step at all (NAD83(2011) -> WGS 84 is a
    # null transformation in PROJ, so the step is the inverse UTM projection; ADR 0065).
    keeps_height = "proj=pop v_3" in definition or "proj=cart" not in definition
    if not keeps_height or not definition.endswith(tail):
        raise GeoidGridError(f"Unexpected horizontal operation: {definition}")
    # vgridshift's forward direction subtracts the grid (h -> H); the inverse adds it.
    shift = f"step inv proj=vgridshift grids={reg.geoid_grid} multiplier=-1"
    composed = definition[: -len(tail)] + shift + " " + tail
    return Transformer.from_pipeline(composed)


def assert_geoid_available(
    grid_dir: Path | None = None, check_point: tuple[float, float] | None = None
) -> float:
    """Geoid guard (plan §5.1). Returns the measured separation h - H in metres."""
    transformer = vertical_transformer(grid_dir)
    reg = region()
    x, y = check_point or reg.check_point
    _lon, _lat, h = transformer.transform(x, y, 0.0, errcheck=True)
    lo, hi = reg.separation_range
    if not (lo <= h <= hi):
        raise GeoidGridError(f"Geoid separation {h:.3f} m at {x},{y} is outside [{lo}, {hi}]")
    return float(h)


#: The global geoid grid (EGM2008), for sources whose heights are EGM2008 (EPSG:3855).
EGM2008_GRID = "us_nga_egm08_25.tif"
#: Larger NAD83 steps than this are refused: the largest expected is about 1.6 m (Miami).
MAX_ELLIPSOID_STEP_M = 2.0


def ellipsoid_step(lon: npt.ArrayLike, lat: npt.ArrayLike) -> FloatArray:
    """The region's ellipsoidal height minus the global (ITRF) one (ADR 0153 §4).

    NAD83 is not centred on the Earth as ITRF is, and the geoid grids of North America are
    made for it. Its heights are 1.13 m greater at Burlington, 0.92 m at Tucson and 0.40 m
    in Oregon; in Alaska the sign turns. PROJ treats NAD83 to WGS 84 as no change, so the
    step is taken here, from its NAD83(2011) to ITRF2014 operation at epoch 2010.0
    (NAD83(CSRS) is the same frame to a few centimetres). The other regions' datums follow
    ITRF within about a decimetre: no step. Refuses a "Ballpark" operation or a step of
    :data:`MAX_ELLIPSOID_STEP_M` or more."""
    lon_a = np.asarray(lon, dtype=np.float64)
    lat_a = np.asarray(lat, dtype=np.float64)
    geodetic = pyproj.CRS.from_user_input(horizontal_crs()).geodetic_crs
    if geodetic is None or not geodetic.name.startswith("NAD83"):
        return np.zeros_like(lon_a)
    to_itrf = Transformer.from_crs("EPSG:6319", "EPSG:7912", always_xy=True, only_best=True)
    if "Ballpark" in to_itrf.description:
        raise GeoidGridError(f"PROJ has no real NAD83 step here: {to_itrf.description}")
    zero = np.zeros_like(lon_a)
    _, _, h, _ = to_itrf.transform(lon_a, lat_a, zero, zero + 2010.0, errcheck=True)
    step: FloatArray = -np.asarray(h, dtype=np.float64)
    if not (np.isfinite(step).all() and np.abs(step).max() < MAX_ELLIPSOID_STEP_M):
        raise GeoidGridError(f"implausible NAD83 step: {step.min()} to {step.max()} m")
    return step


def height_offset(x: npt.ArrayLike, y: npt.ArrayLike) -> FloatArray:
    """What to add to an EGM2008 height at ``x``, ``y`` (processing CRS) for the region's
    height: up to the ellipsoid with EGM2008's grid, across to the region's own ellipsoid
    (:func:`ellipsoid_step`), and down with the region's grid. Both grids must be on
    PROJ's path (``fetch-geoid``)."""
    xa, ya = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    transformer = vertical_transformer()  # checks the region's grid, registers the folder
    folder = register_grid_dir()
    if not (folder / EGM2008_GRID).is_file():
        raise GeoidGridError(
            f"{EGM2008_GRID} is missing: run `pixi run fetch-geoid --region <region>`"
        )
    if region().geoid_grid == EGM2008_GRID:
        return np.zeros_like(xa)
    lon, lat, region_n = transformer.transform(xa, ya, np.zeros_like(xa), errcheck=True)
    egm = Transformer.from_pipeline(
        "proj=pipeline step proj=unitconvert xy_in=deg xy_out=rad "
        f"step inv proj=vgridshift grids={EGM2008_GRID} multiplier=-1 "
        "step proj=unitconvert xy_in=rad xy_out=deg"
    )
    _, _, egm_n = egm.transform(lon, lat, np.zeros_like(lon), errcheck=True)
    offset: FloatArray = np.asarray(egm_n) - np.asarray(region_n) + ellipsoid_step(lon, lat)
    if not np.isfinite(offset).all() or np.abs(offset).max() > 10:
        raise GeoidGridError(f"implausible height offset: {offset.min()} to {offset.max()} m")
    return offset


@dataclass(frozen=True)
class Anchor:
    """The shared ENU origin: AOI centroid at H = 0 m in the region's height system."""

    x: float
    y: float
    H: float
    lon: float
    lat: float
    h: float
    ecef: tuple[float, float, float]
    #: The region's ellipsoidal height minus the global one at the anchor
    #: (:func:`ellipsoid_step`; 0 outside North America). Subtracted from every
    #: ellipsoidal height before it becomes ECEF, so the product sits at its true place
    #: on the globe (ADR 0153 §4, #347); ``h`` stays the region's own.
    step: float = 0.0

    @property
    def rotation(self) -> FloatArray:
        """3x3 matrix whose rows are the E, N, U unit vectors in ECEF."""
        return enu_rotation(self.lon, self.lat)


def enu_rotation(lon_deg: float, lat_deg: float) -> FloatArray:
    lon, lat = np.radians(lon_deg), np.radians(lat_deg)
    sl, cl, sp, cp = np.sin(lon), np.cos(lon), np.sin(lat), np.cos(lat)
    return np.array(
        [
            [-sl, cl, 0.0],
            [-sp * cl, -sp * sl, cp],
            [cp * cl, cp * sl, sp],
        ]
    )


_GEODETIC_TO_ECEF = Transformer.from_crs(WGS84_3D, ECEF, always_xy=True)


def geodetic_to_ecef(lon: npt.ArrayLike, lat: npt.ArrayLike, h: npt.ArrayLike) -> FloatArray:
    x, y, z = _GEODETIC_TO_ECEF.transform(lon, lat, h, errcheck=True)
    return np.stack([np.asarray(x), np.asarray(y), np.asarray(z)], axis=-1).astype(np.float64)


def ecef_to_geodetic(xyz: npt.ArrayLike) -> FloatArray:
    p = np.asarray(xyz, dtype=np.float64)
    lon, lat, h = _GEODETIC_TO_ECEF.transform(
        p[..., 0], p[..., 1], p[..., 2], direction="INVERSE", errcheck=True
    )
    return np.stack([np.asarray(lon), np.asarray(lat), np.asarray(h)], axis=-1)


def make_anchor(x: float, y: float, transformer: Transformer, H: float = 0.0) -> Anchor:
    lon, lat, h = transformer.transform(x, y, H, errcheck=True)
    step = round(float(ellipsoid_step(np.array([float(lon)]), np.array([float(lat)]))[0]), 4)
    e = geodetic_to_ecef(lon, lat, h - step)
    return Anchor(
        x,
        y,
        H,
        float(lon),
        float(lat),
        float(h),
        (float(e[0]), float(e[1]), float(e[2])),
        step,
    )


def aoi_centroid_nztm(aoi_path: Path) -> tuple[float, float]:
    """Centroid of the AOI polygon (CRS84 GeoJSON) in processing-CRS metres."""
    import shapely
    from shapely.geometry import shape

    doc = json.loads(aoi_path.read_text(encoding="utf-8"))
    geom = doc
    if doc.get("type") == "FeatureCollection":
        geom = doc["features"][0]["geometry"]
    elif doc.get("type") == "Feature":
        geom = doc["geometry"]
    to_nztm = to_projected(CRS84)
    poly = shapely.transform(
        shape(geom), lambda xy: np.column_stack(to_nztm.transform(xy[:, 0], xy[:, 1]))
    )
    c = poly.centroid
    return float(c.x), float(c.y)


def anchor_from_aoi(aoi_path: Path, transformer: Transformer | None = None) -> Anchor:
    transformer = transformer or vertical_transformer()
    x, y = aoi_centroid_nztm(aoi_path)
    return make_anchor(x, y, transformer)


def enu_to_ecef_matrix(anchor: Anchor) -> list[float]:
    """Column-major 4x4 ENU->ECEF matrix for a tileset ``root.transform``."""
    r = anchor.rotation  # rows E, N, U
    x, y, z = anchor.ecef
    return [*r[0], 0.0, *r[1], 0.0, *r[2], 0.0, x, y, z, 1.0]


def ecef_to_enu(xyz: npt.ArrayLike, anchor: Anchor) -> FloatArray:
    d = np.asarray(xyz, dtype=np.float64) - np.asarray(anchor.ecef)
    out: FloatArray = d @ anchor.rotation.T
    return out


def enu_to_ecef(enu: npt.ArrayLike, anchor: Anchor) -> FloatArray:
    out: FloatArray = np.asarray(enu, dtype=np.float64) @ anchor.rotation + np.asarray(anchor.ecef)
    return out


def nztm_to_enu(
    xyz: npt.ArrayLike, anchor: Anchor, transformer: Transformer | None = None
) -> FloatArray:
    """(x, y, H) in the processing CRS (EPSG:2193+7839 in NZ) -> local ENU metres."""
    transformer = transformer or vertical_transformer()
    p = np.asarray(xyz, dtype=np.float64)
    lon, lat, h = transformer.transform(p[..., 0], p[..., 1], p[..., 2], errcheck=True)
    return ecef_to_enu(geodetic_to_ecef(lon, lat, np.asarray(h) - anchor.step), anchor)


def enu_to_gltf(enu: npt.ArrayLike) -> npt.NDArray[np.float32]:
    """ENU (z-up) -> glTF (y-up): ``(E, N, U) -> (E, U, -N)`` as float32."""
    p = np.asarray(enu, dtype=np.float64)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], axis=-1).astype(np.float32)


def gltf_to_enu(gltf: npt.ArrayLike) -> FloatArray:
    """Inverse of :func:`enu_to_gltf`; equals the y-up -> z-up rotation 3D Tiles clients apply."""
    p = np.asarray(gltf, dtype=np.float64)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], axis=-1)
