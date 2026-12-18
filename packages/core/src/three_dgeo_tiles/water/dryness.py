# SPDX-License-Identifier: AGPL-3.0-or-later
"""Wet or dry: the state of each water feature from measured evidence (ADR 0066).

Mapped rivers and streams in arid places are usually dry: OSM's ``intermittent`` tag
is a hint at best, and absent on some dry washes. The decision uses what the build
measured:

- **Imagery** (when the profile names the green and near-infrared bands, e.g. NAIP):
  the share of the feature's pixels with NDWI above ``ndwi_threshold``. Open water
  is about 0.6 to 0.85 of the pixels (pools in the Catalina Foothills); dry washes and
  the Santa Cruz River at most 0.07.
- **LiDAR:** the point density inside the feature against the ring around it, and the
  share of class-9 (water) points. Water absorbs or mirrors the pulse, so returns are
  sparse (pools: 2.4 to 8 points/m², against 10 to 34 on dry beds); a survey that
  classifies water marks most returns there class 9.

Rule (all thresholds in ``water.dry``):
1. Wet if the imagery says wet (share >= ``ndwi_wet_share``) or the LiDAR has a
   class-9 share >= ``class9_wet_share``.
2. Dry if the imagery says dry (share <= ``ndwi_dry_share``). Sparse returns alone do
   not overturn it: in Tucson, narrow drains and plazas between buildings had a
   density ratio of 0.26 to 0.49 with no open-water pixel at all (occlusion).
3. Wet if the imagery is missing or unclear and the returns are sparse (density
   ratio <= ``density_wet_ratio``).
4. Without imagery evidence, dry only if the LiDAR says dry (density ratio >=
   ``density_dry_ratio`` and no class-9 points to speak of) **and** the source tags
   the feature intermittent: a narrow channel under trees can look dry to the LiDAR.
5. Otherwise wet, as before this ADR.

**Sentinel-2** (ADR 0067; only where there is no imagery evidence): the highest water
frequency among the 10 m pixels the feature touches (:mod:`.satellite`). The spike showed
that it can confirm water but not rule it out: at Christchurch it saw no water on 22 of
22 drains, 86 of 88 streams and the Avon River. So:

- wet if the frequency is >= ``s2_wet_freq``, unless the LiDAR says dry (a 10 m pixel
  at the edge of a wash can hold part of a pool);
- dry only if the frequency is <= ``s2_dry_freq`` **and** the source tags the feature
  intermittent (the analogue of rule 4), and the returns are not sparse.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
import rasterio
import shapely
from affine import Affine
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry.base import BaseGeometry

FloatArray = npt.NDArray[np.float64]

WET, DRY = "wet", "dry"


def _window_values(src: Any, geom: BaseGeometry) -> npt.NDArray[np.float32]:
    """The finite raster values whose pixel centres fall inside ``geom``."""
    x0, y0, x1, y1 = geom.bounds
    win = from_bounds(x0, y0, x1, y1, src.transform).round_offsets().round_lengths()
    win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
    if win.width < 1 or win.height < 1:
        return np.zeros(0, np.float32)
    data: npt.NDArray[np.float32] = src.read(1, window=win, masked=False).astype(np.float32)
    inside: npt.NDArray[np.bool_] = geometry_mask(
        [geom], out_shape=data.shape, transform=src.window_transform(win), invert=True
    )
    v = data[inside]
    return v[np.isfinite(v)]


def imagery_evidence(
    geom: BaseGeometry, ndwi: Any, threshold: float, min_pixels: int
) -> dict[str, Any] | None:
    """``{"ndwi_water_share", "pixels"}`` for one feature, or None with too few pixels."""
    v = _window_values(ndwi, geom)
    if len(v) < min_pixels:
        return None
    return {"ndwi_water_share": round(float((v > threshold).mean()), 4), "pixels": len(v)}


class PointCounts:
    """LiDAR point counts per cell of a regular grid: all points and class 9."""

    def __init__(self, total: npt.NDArray[np.int32], c9: npt.NDArray[np.int32], transform: Affine):
        self.total, self.c9, self.transform = total, c9, transform
        self.cell_area = abs(transform.a * transform.e)

    def _cells(self, geom: BaseGeometry) -> npt.NDArray[np.bool_]:
        if geom.is_empty:
            return np.zeros(self.total.shape, bool)
        cells: npt.NDArray[np.bool_] = geometry_mask(
            [geom], out_shape=self.total.shape, transform=self.transform, invert=True
        )
        return cells

    def evidence(self, geom: BaseGeometry, ring_m: float, min_points: int) -> dict[str, Any] | None:
        """Density inside ``geom`` against the ring ``ring_m`` wide around it, and the
        class-9 share; None when fewer than ``min_points`` points are expected there."""
        inside = self._cells(geom)
        ring = self._cells(shapely.difference(geom.buffer(ring_m), geom)) & ~inside
        n_in, n_ring = int(inside.sum()), int(ring.sum())
        if not n_in or not n_ring:
            return None
        ring_density = float(self.total[ring].sum()) / (n_ring * self.cell_area)
        if ring_density * n_in * self.cell_area < min_points:
            return None  # no LiDAR here, or too small to tell
        pts = int(self.total[inside].sum())
        density = pts / (n_in * self.cell_area)
        c9 = int(self.c9[inside].sum())
        return {
            "points": pts,
            "density_m2": round(density, 3),
            "ring_density_m2": round(ring_density, 3),
            "density_ratio": round(density / ring_density, 4),
            "class9_points": c9,
            "class9_share": round(c9 / pts, 4) if pts else 0.0,
        }


def decide(
    imagery: Mapping[str, Any] | None,
    lidar: Mapping[str, Any] | None,
    intermittent: bool | None,
    cfg: Mapping[str, Any],
    satellite: Mapping[str, Any] | None = None,
) -> tuple[str, float, str]:
    """``(state, confidence, basis)`` by the module rule; ``basis`` names the evidence."""
    img_wet = imagery is not None and imagery["ndwi_water_share"] >= cfg["ndwi_wet_share"]
    img_dry = imagery is not None and imagery["ndwi_water_share"] <= cfg["ndwi_dry_share"]
    c9_wet = lidar is not None and lidar["class9_share"] >= cfg["class9_wet_share"]
    sparse = lidar is not None and lidar["density_ratio"] <= cfg["density_wet_ratio"]
    lid_dry = (
        lidar is not None
        and lidar["density_ratio"] >= cfg["density_dry_ratio"]
        and lidar["class9_share"] < cfg["class9_dry_share"]
    )
    if img_wet or c9_wet:
        both = img_wet and (c9_wet or sparse or lidar is None)
        return WET, 0.9 if both else 0.7, "imagery" if img_wet else "lidar"
    if img_dry:
        # Sparse returns alone do not outweigh dry imagery: narrow drains and plazas
        # between buildings are occluded at some scan angles (Tucson, ADR 0066).
        conf = 0.9 if lid_dry else 0.6 if sparse else 0.7
        return DRY, conf, "imagery+lidar" if lid_dry else "imagery"
    s2 = satellite if imagery is None else None
    s2_wet = s2 is not None and s2["s2_water_freq_max"] >= cfg["s2_wet_freq"]
    s2_dry = s2 is not None and s2["s2_water_freq_max"] <= cfg["s2_dry_freq"]
    if s2_wet and not lid_dry:
        return WET, 0.8 if sparse else 0.7, "sentinel2"
    if sparse:
        return WET, 0.6, "lidar"
    if imagery is None and lid_dry and intermittent:
        if s2_dry:
            return DRY, 0.7, "lidar+sentinel2+intermittent"
        return DRY, 0.6, "lidar+intermittent"
    if s2_dry and intermittent:
        return DRY, 0.5, "sentinel2+intermittent"
    return WET, 0.5, "default"


def bed_colours(
    xy: FloatArray,
    ortho: npt.NDArray[np.uint8] | None,
    ortho_transform: Affine | None,
    base_rgb: tuple[int, int, int],
    weight: float,
) -> npt.NDArray[np.uint8]:
    """RGBA per vertex for a dry bed: the style colour blended by ``weight`` towards the
    (pre-blurred) ortho colour under each vertex; the style colour off the ortho."""
    base = np.asarray(base_rgb, float)
    rgb = np.tile(base, (len(xy), 1))
    if ortho is not None and ortho_transform is not None and len(xy):
        inv = ~ortho_transform
        cols = inv.a * xy[:, 0] + inv.b * xy[:, 1] + inv.c
        rows = inv.d * xy[:, 0] + inv.e * xy[:, 1] + inv.f
        r = np.floor(rows).astype(int)
        c = np.floor(cols).astype(int)
        ok = (r >= 0) & (r < ortho.shape[1]) & (c >= 0) & (c < ortho.shape[2])
        sample = ortho[:3, r[ok], c[ok]].T.astype(float)
        rgb[ok] = (1 - weight) * base + weight * sample
    out = np.empty((len(xy), 4), np.uint8)
    out[:, :3] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    out[:, 3] = 255
    return out
