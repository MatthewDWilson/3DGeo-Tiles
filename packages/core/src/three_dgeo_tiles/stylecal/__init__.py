# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regional style calibration from open evidence (design §10.3, M10 item 8, ADR 0027).

Measures what top-down open data can support and nothing else:

- **roof colours** (fallback palette) from the orthophoto inside building footprints;
- **road surface colours** per Overture class, on the carriageway centre, under no canopy;
- **tree crown colours** inside LiDAR crowns;
- **water colour** inside water polygons, away from banks and overhanging trees.

Facades and tree archetypes are not observable from above; a calibrated profile keeps
the base profile's values for them and says so in its ``evidence`` block.

Every feature is put in a *calibration* or *held-out* half by a hash of its
``feature_id``; palettes are fitted on the calibration half and scored (CIE76 ΔE to the
nearest palette colour) on the held-out half, for both the base profile and the
calibrated one. Everything is deterministic: no random initialisation, sorted inputs.
"""

from __future__ import annotations

import copy
import hashlib
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

Rgb = npt.NDArray[np.float64]

#: Building strata by footprint area (m²): sheds/garages, houses, large houses or
#: small commercial, large commercial/industrial.
AREA_BINS: tuple[tuple[str, float, float], ...] = (
    ("lt60", 0.0, 60.0),
    ("60-250", 60.0, 250.0),
    ("250-1000", 250.0, 1000.0),
    ("ge1000", 1000.0, float("inf")),
)
#: Excess-green above which a road pixel is taken as verge vegetation.
VERGE_EXG = 20.0
#: Water classes that are often dry (stormwater basins): not sampled.
DRY_WATER = frozenset({"basin", "swimming_pool"})
#: Tree strata: the style's archetype height bands (m).
TREE_BANDS: tuple[tuple[str, float, float], ...] = (
    ("lt6", 0.0, 6.0),
    ("6-15", 6.0, 15.0),
    ("ge15", 15.0, float("inf")),
)


def split_of(feature_id: str) -> str:
    """``"cal"`` or ``"held"``: a stable 50/50 split on the feature ID."""
    return "cal" if hashlib.sha256(feature_id.encode()).digest()[0] % 2 == 0 else "held"


# ---------------------------------------------------------------- colour science


def _srgb_to_linear(c: Rgb) -> Rgb:
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def rgb_to_lab(rgb: npt.ArrayLike) -> Rgb:
    """sRGB (0–255, D65) to CIELAB."""
    lin = _srgb_to_linear(np.asarray(rgb, dtype=np.float64).reshape(-1, 3))
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack(
        [116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], axis=1
    )


def hex_to_rgb(colour: str) -> Rgb:
    h = colour.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def rgb_to_hex(rgb: Sequence[float] | npt.NDArray[np.float64]) -> str:
    return "#" + "".join(f"{int(np.clip(round(float(v)), 0, 255)):02x}" for v in rgb)


def nearest_delta_e(samples: Rgb, palette: Sequence[str]) -> npt.NDArray[np.float64]:
    """CIE76 ΔE from each sample to its nearest palette colour."""
    if len(samples) == 0:
        return np.zeros(0)
    lab = rgb_to_lab(samples)
    pal = rgb_to_lab(np.stack([hex_to_rgb(c) for c in palette]))
    d = np.linalg.norm(lab[:, None, :] - pal[None, :, :], axis=2)
    out: npt.NDArray[np.float64] = d.min(axis=1)
    return out


def fit_palette(samples: Rgb, k: int, iters: int = 50) -> list[dict[str, Any]]:
    """Weighted ``[{colour, weight}]`` from k-means in CIELAB, deterministic.

    Initial centres are the samples at evenly spaced lightness quantiles; each colour is
    the per-channel *median* RGB of its cluster (robust to mixed pixels); weights are
    cluster shares, rounded to 0.01 and renormalised by the loader. Sorted by weight."""
    samples = np.asarray(samples, dtype=np.float64)
    k = max(1, min(k, len(samples)))
    lab = rgb_to_lab(samples)
    order = np.argsort(lab[:, 0], kind="stable")
    centres = lab[order[((np.arange(k) + 0.5) / k * len(samples)).astype(int)]]
    for _ in range(iters):
        assign = np.linalg.norm(lab[:, None] - centres[None], axis=2).argmin(axis=1)
        new = np.stack(
            [lab[assign == j].mean(axis=0) if np.any(assign == j) else centres[j] for j in range(k)]
        )
        if np.allclose(new, centres):
            break
        centres = new
    found: list[tuple[float, str]] = []
    for j in range(k):
        members = samples[assign == j]
        weight = round(len(members) / len(samples), 2)
        if weight > 0:
            found.append((weight, rgb_to_hex(np.median(members, axis=0))))
    found.sort(key=lambda p: (-p[0], p[1]))
    return [{"colour": c, "weight": w} for w, c in found]


# ---------------------------------------------------------------- raster sampling


@dataclass
class Rasters:
    """The orthophoto plus a normalised DSM (DSM − DEM) on the same horizontal CRS."""

    ortho: Any
    dsm: Any
    dem: Any

    @classmethod
    def open(cls, ortho: Path, dsm: Path, dem: Path) -> Rasters:
        return cls(rasterio.open(ortho), rasterio.open(dsm), rasterio.open(dem))

    def close(self) -> None:
        for r in (self.ortho, self.dsm, self.dem):
            r.close()

    def pixels(self, geom: BaseGeometry, *, max_ndsm: float | None = None) -> npt.NDArray[np.uint8]:
        """Ortho pixels (N, 3) inside ``geom``; with ``max_ndsm``, only where the
        surface is at most that far above the ground (no canopy, no bridge deck)."""
        if geom.is_empty:
            return np.zeros((0, 3), np.uint8)
        win = _window(self.ortho, geom.bounds)
        if win is None:
            return np.zeros((0, 3), np.uint8)
        rgb = self.ortho.read([1, 2, 3], window=win)
        tf = self.ortho.window_transform(win)
        inside = ~geometry_mask([geom], out_shape=rgb.shape[1:], transform=tf)
        if max_ndsm is not None:
            inside &= self._ndsm_on(win, tf, rgb.shape[1:]) <= max_ndsm
        out: npt.NDArray[np.uint8] = rgb[:, inside].T
        return out

    def _ndsm_on(self, win: Window, tf: Any, shape: tuple[int, int]) -> npt.NDArray[np.float64]:
        """nDSM resampled (nearest) onto the ortho window's pixel centres."""
        rows, cols = np.mgrid[0 : shape[0], 0 : shape[1]]
        xs, ys = rasterio.transform.xy(tf, rows.ravel(), cols.ravel())
        out = np.full(rows.size, np.inf)
        r, c = rasterio.transform.rowcol(self.dsm.transform, xs, ys)
        r, c = np.asarray(r), np.asarray(c)
        ok = (r >= 0) & (r < self.dsm.height) & (c >= 0) & (c < self.dsm.width)
        if ok.any():
            r0, r1, c0, c1 = r[ok].min(), r[ok].max() + 1, c[ok].min(), c[ok].max() + 1
            w = Window(c0, r0, c1 - c0, r1 - r0)
            dsm = self.dsm.read(1, window=w).astype(np.float64)
            dem = self.dem.read(1, window=w).astype(np.float64)
            nd = dsm - dem
            nd[~np.isfinite(nd)] = np.inf
            out[ok] = nd[r[ok] - r0, c[ok] - c0]
        return out.reshape(shape)


def _window(src: Any, bounds: tuple[float, float, float, float]) -> Window | None:
    win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
    full = Window(0, 0, src.width, src.height)
    try:
        win = win.intersection(full)
    except Exception:  # rasterio raises WindowError when disjoint
        return None
    if win.width < 1 or win.height < 1:
        return None
    return win


def excess_green(px: npt.NDArray[np.uint8]) -> npt.NDArray[np.float64]:
    """ExG = 2G − R − B per pixel (Woebbecke et al. 1995): > 0 for vegetation."""
    p = px.astype(np.float64)
    out: npt.NDArray[np.float64] = 2 * p[:, 1] - p[:, 0] - p[:, 2]
    return out


def sunlit_median(px: npt.NDArray[np.uint8], min_pixels: int) -> Rgb | None:
    """Median colour of the brighter 75% of pixels (drops shadowed and dark-edge
    pixels); None with fewer than ``min_pixels`` pixels."""
    if len(px) < min_pixels:
        return None
    p = px.astype(np.float64)
    lum = p @ np.array([0.2126, 0.7152, 0.0722])
    keep = lum >= np.quantile(lum, 0.25)
    out: Rgb = np.median(p[keep], axis=0)
    return out


# ---------------------------------------------------------------- per-layer samples


@dataclass
class Sample:
    feature_id: str
    layer: str
    stratum: str
    split: str
    rgb: Rgb
    geom: BaseGeometry
    pixels: int


@dataclass
class Samples:
    items: list[Sample] = field(default_factory=list)

    def select(self, layer: str, split: str | None = None, stratum: str | None = None) -> Rgb:
        rows = [
            s.rgb
            for s in self.items
            if s.layer == layer
            and (split is None or s.split == split)
            and (stratum is None or s.stratum == stratum)
        ]
        return np.stack(rows) if rows else np.zeros((0, 3))


def _bin(value: float, bins: Sequence[tuple[str, float, float]]) -> str:
    for name, lo, hi in bins:
        if lo <= value < hi:
            return name
    return bins[-1][0]


def _thin(frame: gpd.GeoDataFrame, per_stratum: int | None) -> gpd.GeoDataFrame:
    """At most ``per_stratum`` rows per stratum, chosen by feature-ID hash (stable)."""
    frame = frame.assign(_h=[hashlib.sha256(f.encode()).hexdigest() for f in frame.feature_id])
    frame = frame.sort_values(["stratum_", "_h"], kind="stable")
    if per_stratum is not None:
        frame = frame.groupby("stratum_", sort=True).head(per_stratum)
    return frame.drop(columns="_h")


def collect(
    rasters: Rasters,
    *,
    buildings: gpd.GeoDataFrame,
    roads: gpd.GeoDataFrame,
    road_widths: Mapping[str, float],
    default_width: float,
    trees: gpd.GeoDataFrame,
    water: gpd.GeoDataFrame,
    per_stratum: int | None = 600,
    min_pixels: int = 40,
) -> Samples:
    """Measured colour per feature, for the features a stratified, hash-thinned sample
    keeps. ``roads`` are centrelines; they are buffered to 30% of the class width so the
    sample stays on the carriageway."""
    out = Samples()

    def add(
        frame: gpd.GeoDataFrame,
        layer: str,
        geom_of: Any,
        max_ndsm: float | None,
        green_only: bool = False,
        not_green: bool = False,
    ) -> None:
        for row in _thin(frame, per_stratum).itertuples():
            g = geom_of(row)
            px = rasters.pixels(g, max_ndsm=max_ndsm)
            if green_only:
                px = px[excess_green(px) > 0]
            if not_green:
                px = px[excess_green(px) <= VERGE_EXG]
            rgb = sunlit_median(px, min_pixels)
            if rgb is not None:
                out.items.append(
                    Sample(
                        row.feature_id,
                        layer,
                        row.stratum_,
                        split_of(row.feature_id),
                        rgb,
                        g,
                        len(px),
                    )
                )

    b = buildings[buildings.geometry.notna()].copy()
    b["stratum_"] = [_bin(a, AREA_BINS) for a in b.geometry.area]
    add(b, "roof", lambda r: r.geometry.buffer(-0.75), None)

    r = roads[roads.geometry.notna() & (roads.feature_type == "road")].copy()
    r = r[~r.is_bridge.fillna(False).astype(bool) & ~r.is_tunnel.fillna(False).astype(bool)]
    r["stratum_"] = r["class"].fillna("unknown").astype(str)

    def road_geom(row: Any) -> BaseGeometry:
        w = float(road_widths.get(row.stratum_, default_width))
        return row.geometry.buffer(0.3 * w / 2, cap_style="flat")

    # Centrelines can sit on a grass verge (footways especially): drop clearly green
    # pixels so the sample measures the paved surface.
    add(r, "road", road_geom, 1.5, not_green=True)

    t = trees[trees.feature_type == "tree"].copy()
    t["stratum_"] = [_bin(h, TREE_BANDS) for h in t.height_m.fillna(0.0)]

    def crown(row: Any) -> BaseGeometry:
        rad = row.crown_radius_m if np.isfinite(row.crown_radius_m) else 1.5
        return row.geometry.buffer(0.6 * rad)

    # The ortho is not true-ortho: crowns lean over roofs and roads, so keep only
    # vegetation-like pixels (excess green > 0).
    add(t, "tree", crown, None, green_only=True)

    w = water[(water.geometry.geom_type.isin(["Polygon", "MultiPolygon"]))].copy()
    w = w[~w["class"].fillna("").isin(DRY_WATER)]
    w["stratum_"] = w["class"].fillna("water").astype(str)
    add(w, "water", lambda row: row.geometry.buffer(-2.0), 1.0)
    out.items.sort(key=lambda s: (s.layer, s.stratum, s.feature_id))
    return out


# ---------------------------------------------------------------- the profile


def _score(held: Rgb, palette: Sequence[str]) -> dict[str, float] | None:
    if len(held) == 0:
        return None
    d = nearest_delta_e(held, palette)
    return {
        "n": len(d),
        "median_de": round(float(np.median(d)), 1),
        "p90_de": round(float(np.quantile(d, 0.9)), 1),
    }


def lock_sources(lock: Mapping[str, Any], roles: Iterable[str]) -> list[dict[str, str]]:
    """The evidence sources of a source lock: ID, role, licence and attribution."""
    want = set(roles)
    return [
        {k: str(e[k]) for k in ("source_id", "role", "licence", "attribution")}
        for e in sorted(lock["entries"], key=lambda e: e["source_id"])
        if e["role"] in want
    ]


def calibrate(
    base: Mapping[str, Any],
    samples: Samples,
    *,
    profile_id: str,
    version: str,
    scope: Sequence[str],
    description: str,
    sources: Iterable[Mapping[str, str]],
    roof_k: int = 5,
    crown_k: int = 6,
    min_class_features: int = 8,
    aoi_id: str = "the calibration AOI",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A calibrated profile (a deep copy of ``base`` with the measured keys replaced and
    an ``evidence`` block) and the scoring report. Classes with fewer than
    ``min_class_features`` calibration features keep the base value."""
    doc: dict[str, Any] = copy.deepcopy(dict(base))
    doc.update(
        id=profile_id, version=version, scope=list(scope), provisional=True, description=description
    )
    report: dict[str, Any] = {"layers": {}}

    def palette_layer(layer: str, k: int, base_pal: list[dict[str, Any]]) -> list[dict[str, Any]]:
        cal, held = samples.select(layer, "cal"), samples.select(layer, "held")
        pal = fit_palette(cal, k) if len(cal) >= k else base_pal
        report["layers"][layer] = {
            "calibration_features": len(cal),
            "held_out": {
                "base": _score(held, [p["colour"] for p in base_pal]),
                "calibrated": _score(held, [p["colour"] for p in pal]),
            },
        }
        return pal

    doc["building"]["roof_fallback_palette"] = palette_layer(
        "roof", roof_k, base["building"]["roof_fallback_palette"]
    )
    doc["tree"]["crown_palette"] = palette_layer("tree", crown_k, base["tree"]["crown_palette"])

    roads: dict[str, Any] = {}
    surface = doc["road"]["surface_by_class"]
    for cls in sorted(surface):
        cal = samples.select("road", "cal", cls)
        held = samples.select("road", "held", cls)
        base_c = base["road"]["surface_by_class"][cls]["colour"]
        entry: dict[str, Any] = {"calibration_features": len(cal)}
        if len(cal) >= min_class_features:
            surface[cls]["colour"] = rgb_to_hex(np.median(cal, axis=0))
            entry["measured"] = True
        else:
            entry["measured"] = False
        entry["held_out"] = {
            "base": _score(held, [base_c]),
            "calibrated": _score(held, [surface[cls]["colour"]]),
        }
        roads[cls] = entry
    report["layers"]["road"] = roads

    allw = samples.select("water")
    if len(allw):
        # Too few water bodies for a meaningful split: fit on all, report on all.
        doc["water"]["colour"] = rgb_to_hex(np.median(allw, axis=0))
    report["layers"]["water"] = {
        "features": len(allw),
        "note": "fitted on all water bodies (too few to hold out)",
        "all": {
            "base": _score(allw, [base["water"]["colour"]]),
            "calibrated": _score(allw, [doc["water"]["colour"]]),
        },
    }

    strata: dict[str, dict[str, int]] = {}
    for s in samples.items:
        strata.setdefault(s.layer, {}).setdefault(s.stratum, 0)
        strata[s.layer][s.stratum] += 1
    doc["evidence"] = {
        "method": (
            "Sunlit median orthophoto colour per feature (brighter 75% of pixels; tree "
            "crowns keep only excess-green > 0 pixels, roads drop excess-green > 20 "
            "verge pixels, water skips dry basins and pools), "
            "stratified sample thinned by feature-ID hash, 50/50 calibration/held-out "
            "split by feature-ID hash; palettes by deterministic k-means in CIELAB "
            "(three_dgeo_tiles.stylecal, ADR 0027)."
        ),
        "sources": [dict(s) for s in sources],
        "sample_counts": {k: dict(sorted(v.items())) for k, v in sorted(strata.items())},
        "measured": [
            "building.roof_fallback_palette",
            "road.surface_by_class (classes with enough samples; see calibration report)",
            "tree.crown_palette",
            "water.colour",
        ],
        "not_observed": [
            "building.facade_palette: facades are not visible from above",
            "tree.archetype_weights: crown shape is not classified",
            "road.width_by_class: widths stay the base profile's",
        ],
        "confidence": "low",
        "limits": [
            "Top-down colour is not a material: roofs and roads are colour distributions only.",
            "The orthophoto is not true-ortho: roof samples near eaves"
            " can include walls or ground.",
            f"One survey date and one AOI ({aoi_id}); not evidence for all of"
            f" {', '.join(scope) or 'the region'}.",
            "Provisional until the human-led sampling protocol (design §10.3, plan M13).",
        ],
    }
    return doc, report
