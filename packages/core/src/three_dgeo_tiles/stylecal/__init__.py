# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regional style calibration from open evidence (design §10.3, M10 item 8, ADR 0027).

Measures what top-down open data can support and nothing else:

- **roof colours** (fallback palette) from the orthophoto inside building footprints;
- **road surface colours** per Overture class, on the carriageway centre, under no canopy;
- **tree crown colours** inside LiDAR crowns;
- **water colour** inside water polygons, away from banks and overhanging trees.

Facades and tree archetypes are not observable from above; a calibrated profile keeps
the base profile's values for them and says so in its ``evidence`` block.

Every feature is put in a *calibration* or *held-out* half by a hash of its spatial
*block* (calibration v2, ADR 0083): the street block holding it, else its 100 m context
cell, else a 250 m grid cell. Neighbouring features (often near-copies) therefore never
fall on both sides. Palettes are fitted on the calibration half and scored (CIE76 ΔE to
the nearest palette colour) on the held-out half, for both the base profile and the
calibrated one, overall and per context label, with block-bootstrap confidence intervals.
Contexts with too few samples or blocks are pooled as ``unknown``. Everything is
deterministic: no random initialisation, sorted inputs, seeded bootstraps.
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
from shapely.geometry import box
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
#: Largest ortho window read per feature (pixels): bigger features are sampled on a
#: square of this size around a point inside them (ADR 0083).
MAX_WINDOW_PX = 4_000_000
#: Longest piece of a road centreline sampled (m), around its middle.
ROAD_PIECE_M = 100.0
#: Water classes that are often dry (stormwater basins): not sampled.
DRY_WATER = frozenset({"basin", "swimming_pool"})
#: Tree strata: the style's archetype height bands (m).
TREE_BANDS: tuple[tuple[str, float, float], ...] = (
    ("lt6", 0.0, 6.0),
    ("6-15", 6.0, 15.0),
    ("ge15", 15.0, float("inf")),
)


def split_of(key: str) -> str:
    """``"cal"`` or ``"held"``: a stable 50/50 split on a key (a block ID in v2)."""
    return "cal" if hashlib.sha256(key.encode()).digest()[0] % 2 == 0 else "held"


#: Fallback block size (m) where no context block or cell covers a feature.
GRID_BLOCK_M = 250.0
#: Label for features outside every context unit, and for pooled sparse contexts.
UNKNOWN = "unknown"
#: A context is reported on its own only with at least this many held-out samples
#: from at least this many held-out blocks; otherwise it is pooled into ``unknown``.
MIN_CONTEXT_SAMPLES = 30
MIN_CONTEXT_BLOCKS = 5
#: Block-bootstrap resamples and seed for confidence intervals.
BOOTSTRAP_N = 400
BOOTSTRAP_SEED = 20261219


def grid_block(x: float, y: float, size: float = GRID_BLOCK_M) -> str:
    """The fallback block key of a point: its ``size`` m grid cell."""
    return f"grid:{int(np.floor(x / size))}_{int(np.floor(y / size))}"


def block_keys(
    geoms: Sequence[BaseGeometry],
    units: Sequence[gpd.GeoDataFrame | None] = (),
) -> tuple[list[str], list[str]]:
    """(block key, context label) per geometry, from its representative point.

    ``units`` are context unit frames (``unit_id``, ``label``, geometry), coarsest first
    (cells, then blocks): later ones win, as in ``context.lookup``. Points outside every
    unit take a grid block and the ``unknown`` label."""
    pts = [g.representative_point() for g in geoms]
    keys = [grid_block(p.x, p.y) for p in pts]
    labels = [UNKNOWN] * len(pts)
    if not pts:
        return keys, labels
    frame = gpd.GeoDataFrame(geometry=np.asarray(pts, dtype=object))
    for kind, u in enumerate(units):
        if u is None or not len(u):
            continue
        f = frame.set_crs(u.crs, allow_override=True) if u.crs else frame
        j = gpd.sjoin(f, u[["unit_id", "label", "geometry"]], how="inner", predicate="within")
        j = j[~j.index.duplicated(keep="first")]
        for i, uid, lab in zip(j.index, j["unit_id"], j["label"], strict=True):
            keys[int(i)] = f"u{kind}:{uid}"
            labels[int(i)] = str(lab) if lab is not None and str(lab) else UNKNOWN
    return keys, labels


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
        geom = self.bounded(geom)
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

    def bounded(self, geom: BaseGeometry) -> BaseGeometry:
        """``geom``, clipped to a square of at most ``MAX_WINDOW_PX`` ortho pixels around
        a point inside it when its bounds are larger (rivers, large roofs, long roads):
        a fixed-size sample of a big feature instead of a window of gigabytes."""
        x0, y0, x1, y1 = geom.bounds
        res = abs(self.ortho.transform.a)
        if (x1 - x0) * (y1 - y0) / (res * res) <= MAX_WINDOW_PX:
            return geom
        p = geom.representative_point()
        h = np.sqrt(MAX_WINDOW_PX) * res / 2
        return geom.intersection(box(p.x - h, p.y - h, p.x + h, p.y + h))

    def _ndsm_on(self, win: Window, tf: Any, shape: tuple[int, int]) -> npt.NDArray[np.float64]:
        """nDSM resampled (nearest) onto the ortho window's pixel centres.

        Both rasters are north-up, so the lookup is separable: one DSM row per ortho row
        and one DSM column per ortho column (no per-pixel coordinate arrays, which ran
        to gigabytes on long road windows)."""
        d = self.dsm.transform
        if tf.b or tf.d or d.b or d.d:
            raise ValueError("rotated rasters are not supported")
        ys = tf.f + (np.arange(shape[0]) + 0.5) * tf.e
        xs = tf.c + (np.arange(shape[1]) + 0.5) * tf.a
        r = np.floor((ys - d.f) / d.e).astype(np.int64)
        c = np.floor((xs - d.c) / d.a).astype(np.int64)
        okr = (r >= 0) & (r < self.dsm.height)
        okc = (c >= 0) & (c < self.dsm.width)
        out = np.full(shape, np.inf)
        if okr.any() and okc.any():
            r0, r1 = int(r[okr].min()), int(r[okr].max()) + 1
            c0, c1 = int(c[okc].min()), int(c[okc].max()) + 1
            w = Window(c0, r0, c1 - c0, r1 - r0)
            nd = self.dsm.read(1, window=w).astype(np.float32) - self.dem.read(1, window=w)
            nd[~np.isfinite(nd)] = np.inf
            ri, ci = np.flatnonzero(okr), np.flatnonzero(okc)
            out[np.ix_(ri, ci)] = nd[np.ix_(r[ri] - r0, c[ci] - c0)]
        return out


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
    block: str = ""
    context: str = UNKNOWN


@dataclass
class Samples:
    items: list[Sample] = field(default_factory=list)

    def pick(
        self,
        layer: str,
        split: str | None = None,
        stratum: str | None = None,
        context: str | None = None,
    ) -> list[Sample]:
        return [
            s
            for s in self.items
            if s.layer == layer
            and (split is None or s.split == split)
            and (stratum is None or s.stratum == stratum)
            and (context is None or s.context == context)
        ]

    def select(
        self,
        layer: str,
        split: str | None = None,
        stratum: str | None = None,
        context: str | None = None,
    ) -> Rgb:
        rows = [s.rgb for s in self.pick(layer, split, stratum, context)]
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
    units: Sequence[gpd.GeoDataFrame | None] = (),
) -> Samples:
    """Measured colour per feature, for the features a stratified, hash-thinned sample
    keeps. ``roads`` are centrelines; they are buffered to 30% of the class width so the
    sample stays on the carriageway. ``units`` are the context stage's cells and blocks
    (coarsest first) for the block split and context labels; without them every sample
    takes a 250 m grid block and the ``unknown`` label."""
    out = Samples()

    def add(
        frame: gpd.GeoDataFrame,
        layer: str,
        geom_of: Any,
        max_ndsm: float | None,
        green_only: bool = False,
        not_green: bool = False,
    ) -> None:
        kept = _thin(frame, per_stratum)
        keys, labels = block_keys(list(kept.geometry), units)
        for row, key, label in zip(kept.itertuples(), keys, labels, strict=True):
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
                        split_of(key),
                        rgb,
                        g,
                        len(px),
                        key,
                        label,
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
        g = row.geometry
        if g.length > ROAD_PIECE_M:  # a bounded piece around the middle: small windows
            p = g.interpolate(0.5, normalized=True) if g.geom_type == "LineString" else (
                g.representative_point())  # fmt: skip
            h = ROAD_PIECE_M / 2
            g = g.intersection(box(p.x - h, p.y - h, p.x + h, p.y + h))
        return g.buffer(0.3 * w / 2, cap_style="flat")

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


def _bootstrap_ci(
    d: npt.NDArray[np.float64], blocks: Sequence[str], seed: int
) -> tuple[float, float] | None:
    """95% interval of the median ΔE by resampling whole blocks (cluster bootstrap)."""
    keys = sorted(set(blocks))
    if len(keys) < 2:
        return None
    idx = {k: np.flatnonzero(np.asarray(blocks) == k) for k in keys}
    rng = np.random.default_rng(seed)
    meds = np.empty(BOOTSTRAP_N)
    for i in range(BOOTSTRAP_N):
        pick = rng.integers(0, len(keys), len(keys))
        meds[i] = np.median(d[np.concatenate([idx[keys[j]] for j in pick])])
    lo, hi = np.quantile(meds, [0.025, 0.975])
    return round(float(lo), 1), round(float(hi), 1)


def _score_ci(held: Sequence[Sample], palette: Sequence[str], seed: int) -> dict[str, Any] | None:
    """Held-out ΔE with sample and block counts and a block-bootstrap 95% CI."""
    if not held:
        return None
    d = nearest_delta_e(np.stack([s.rgb for s in held]), palette)
    blocks = [s.block for s in held]
    ci = _bootstrap_ci(d, blocks, seed)
    return {
        "n": len(d),
        "blocks": len(set(blocks)),
        "median_de": round(float(np.median(d)), 1),
        "median_de_ci95": list(ci) if ci else None,
        "p90_de": round(float(np.quantile(d, 0.9)), 1),
    }


def context_groups(samples: Sequence[Sample]) -> dict[str, str]:
    """Reported context per raw label: the label itself when its held-out samples are
    numerous and spread enough, else ``unknown`` (sparse strata are pooled, not scored
    on a handful of blocks)."""
    held: dict[str, list[Sample]] = {}
    for s in samples:
        if s.split == "held":
            held.setdefault(s.context, []).append(s)
    out: dict[str, str] = {}
    for label in sorted({s.context for s in samples}):
        h = held.get(label, [])
        ok = len(h) >= MIN_CONTEXT_SAMPLES and len({s.block for s in h}) >= MIN_CONTEXT_BLOCKS
        out[label] = label if ok and label != UNKNOWN else UNKNOWN
    return out


def _seed(*parts: str) -> int:
    return BOOTSTRAP_SEED ^ int.from_bytes(hashlib.sha256("|".join(parts).encode()).digest()[:4])


def by_context(
    samples: Samples,
    layer: str,
    base_palette: Sequence[str],
    palette: Sequence[str],
    k: int,
    stratum: str | None = None,
) -> dict[str, Any]:
    """Per-context held-out scores of the base palette, the region-wide calibrated one and
    (where the context has enough calibration samples) a palette fitted to the context
    alone, so the gain from conditioning on context is measured, not assumed."""
    items = samples.pick(layer, stratum=stratum)
    groups = context_groups(items)
    out: dict[str, Any] = {}
    for ctx in sorted(set(groups.values())):
        members = [s for s in items if groups[s.context] == ctx]
        cal = [s for s in members if s.split == "cal"]
        held = [s for s in members if s.split == "held"]
        entry: dict[str, Any] = {
            "calibration": {"n": len(cal), "blocks": len({s.block for s in cal})},
            "pooled_labels": sorted({s.context for s in members} - {ctx}),
            "held_out": {
                "base": _score_ci(held, base_palette, _seed(layer, ctx, "base")),
                "calibrated": _score_ci(held, palette, _seed(layer, ctx, "cal")),
            },
        }
        if ctx != UNKNOWN and len(cal) >= max(k * 5, MIN_CONTEXT_SAMPLES):
            own = [p["colour"] for p in fit_palette(np.stack([s.rgb for s in cal]), k)]
            entry["context_palette"] = own
            entry["held_out"]["context_fitted"] = _score_ci(held, own, _seed(layer, ctx, "own"))
        out[ctx] = entry
    return out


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
    groups = context_groups(samples.items)
    report: dict[str, Any] = {
        "split": {
            "method": "spatial block (street block, else 100 m context cell, else 250 m grid)",
            "blocks": {
                sp: len({s.block for s in samples.items if s.split == sp}) for sp in ("cal", "held")
            },
            "min_context_samples": MIN_CONTEXT_SAMPLES,
            "min_context_blocks": MIN_CONTEXT_BLOCKS,
            "pooled_as_unknown": sorted(
                k for k, v in groups.items() if v == UNKNOWN and k != UNKNOWN
            ),
        },
        "layers": {},
    }

    def palette_layer(layer: str, k: int, base_pal: list[dict[str, Any]]) -> list[dict[str, Any]]:
        cal = samples.select(layer, "cal")
        pal = fit_palette(cal, k) if len(cal) >= k else base_pal
        base_c, cal_c = [p["colour"] for p in base_pal], [p["colour"] for p in pal]
        held_s = samples.pick(layer, "held")
        report["layers"][layer] = {
            "calibration_features": len(cal),
            "held_out": {
                "base": _score_ci(held_s, base_c, _seed(layer, "all", "base")),
                "calibrated": _score_ci(held_s, cal_c, _seed(layer, "all", "cal")),
            },
            "by_context": by_context(samples, layer, base_c, cal_c, k),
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
        base_c = base["road"]["surface_by_class"][cls]["colour"]
        entry: dict[str, Any] = {"calibration_features": len(cal)}
        if len(cal) >= min_class_features:
            surface[cls]["colour"] = rgb_to_hex(np.median(cal, axis=0))
            entry["measured"] = True
        else:
            entry["measured"] = False
        held_s = samples.pick("road", "held", cls)
        entry["held_out"] = {
            "base": _score_ci(held_s, [base_c], _seed("road", cls, "base")),
            "calibrated": _score_ci(held_s, [surface[cls]["colour"]], _seed("road", cls, "cal")),
        }
        entry["by_context"] = by_context(
            samples, "road", [base_c], [surface[cls]["colour"]], 1, stratum=cls
        )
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
            "split by spatial block (street block, else context cell, else 250 m grid); "
            "held-out ΔE per context with block-bootstrap 95% intervals, sparse contexts "
            "pooled as unknown; palettes by deterministic k-means in CIELAB "
            "(three_dgeo_tiles.stylecal, ADR 0027, ADR 0083)."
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
