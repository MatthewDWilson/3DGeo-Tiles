# SPDX-License-Identifier: AGPL-3.0-or-later
"""Procedural ground textures (issue #31 item 3, ADR 0033).

The terrain texture is generated rather than copied from the orthophoto. The
orthophoto is used only as evidence of colour, after removing what would show as
"flat" artefacts:

1. **Class map.** OSM land use and land polygons (Overture ``base/land_use`` and
   ``base/land``) are mapped to a small set of ground *materials* (grass, pasture,
   garden, paved, bare, woodland, wetland, sand, gravel, asphalt for car parks (ADR
   0036), water, and the wet bank along water bodies, ADR 0097 amendment) and
   rasterised in priority order. Pixels with no polygon get ``auto``.
   :data:`MATERIALS` lists all 13, ``auto`` included; a style without a material in
   its ``priority`` list draws nothing with it.
2. **Evidence.** The ortho is masked where it shows things that are modelled in 3D
   or move: building footprints and anything above the ground in the nDSM (roofs,
   trees, and the layover band beside tall buildings), and road and water corridors
   (cars, which the road and water meshes cover anyway). The masked ortho is
   blurred with a normalised Gaussian (``evidence_sigma_m``), so what remains is the
   local ground colour without cars, roofs or shadows' sharp edges. Gaps are filled
   from a wider blur, then from the material colour.
3. **Greenness.** ``garden`` and ``auto`` pixels split between a green and a bare
   material by the excess-green index of a finer blur (``green_sigma_m``): lawns
   against driveways, paddocks against bare soil.
4. **Synthesis.** Each pixel's colour is the material colour blended towards the
   evidence (``evidence`` weight per material) and modulated by fractal value noise in
   world coordinates (``noise``: wavelength in metres and amplitude per octave), so
   textures are seamless across tiles and levels and deterministic.

Nothing here reads the wall clock or a global random state: the same inputs give
the same bytes.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from affine import Affine
from rasterio.features import rasterize
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

FloatArray = npt.NDArray[np.float32]

#: Materials in index order (the class raster stores the index).
MATERIALS = (
    "auto", "grass", "pasture", "garden", "paved", "woodland", "wetland", "sand",
    "gravel", "water", "bare", "asphalt", "wet_bank",
)  # fmt: skip
#: Materials split by greenness: (green material, bare material).
SPLIT = {"auto": ("pasture", "bare"), "garden": ("grass", "paved")}


def material_of(subtype: str | None, cls: str | None, mapping: Mapping[str, Any]) -> str | None:
    """The material of an Overture land/land_use record: ``class`` first, then
    ``subtype``; ``None`` when neither is mapped."""
    by_class = mapping.get("by_class", {})
    by_subtype = mapping.get("by_subtype", {})
    if cls is not None and cls in by_class:
        return str(by_class[cls])
    if subtype is not None and subtype in by_subtype:
        return str(by_subtype[subtype])
    return None


def class_raster(
    shapes: Sequence[tuple[BaseGeometry, str]],
    bounds: tuple[float, float, float, float],
    px: int,
    priority: Sequence[str],
) -> npt.NDArray[np.uint8]:
    """(px, px) material indices; row 0 is the north edge. Later materials in
    ``priority`` paint over earlier ones."""
    x0, y0, x1, y1 = bounds
    transform = Affine((x1 - x0) / px, 0, x0, 0, -(y1 - y0) / px, y1)
    out = np.zeros((px, px), dtype=np.uint8)
    rank = {m: k for k, m in enumerate(priority)}
    ordered = sorted(
        (s for s in shapes if s[1] in rank and not s[0].is_empty), key=lambda s: rank[s[1]]
    )
    if ordered:
        out = rasterize(
            [(g, MATERIALS.index(m)) for g, m in ordered],
            out_shape=(px, px), transform=transform, fill=0, dtype="uint8",
        )  # fmt: skip
    return out


def evidence(
    rgb: npt.NDArray[np.uint8], valid: npt.NDArray[np.bool_], sigma_px: float
) -> tuple[FloatArray, FloatArray]:
    """Normalised-Gaussian blur of ``rgb`` (0-1) over ``valid``: (colour, weight).
    Weight is the blurred share of valid pixels (0 where there is none nearby)."""
    m = valid.astype(np.float32)
    w = ndimage.gaussian_filter(m, sigma_px, mode="nearest")
    out = np.empty(rgb.shape, dtype=np.float32)
    for c in range(3):
        num = ndimage.gaussian_filter(rgb[..., c].astype(np.float32) / 255.0 * m, sigma_px,
                                      mode="nearest")  # fmt: skip
        out[..., c] = num / np.maximum(w, 1e-6)
    return out, w


_M64 = (1 << 64) - 1


def _hash01(ix: npt.NDArray[np.int64], iy: npt.NDArray[np.int64], seed: int) -> FloatArray:
    """Deterministic lattice values in [0, 1): a 64-bit multiply-xorshift mix in
    wrap-around unsigned arithmetic."""
    k = np.uint64((seed * 0x2545F4914F6CDD1D) & _M64)
    h = ix.astype(np.uint64) * np.uint64(0x27D4EB2F165667C5)
    h += iy.astype(np.uint64) * np.uint64(0x165667B19E3779F9)
    h += k
    h ^= h >> np.uint64(29)
    h *= np.uint64(0x5851F42D4C957F2D)
    h ^= h >> np.uint64(32)
    out: FloatArray = (h & np.uint64(0xFFFFFF)).astype(np.float32) / np.float32(0x1000000)
    return out


def value_noise(
    x: npt.NDArray[np.float64], y: npt.NDArray[np.float64], wavelength_m: float, seed: int
) -> FloatArray:
    """Smooth value noise in [-1, 1] at world coordinates (x, y)."""
    u, v = x / wavelength_m, y / wavelength_m
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = (u - iu).astype(np.float32), (v - iv).astype(np.float32)
    iu, iv = iu.astype(np.int64), iv.astype(np.int64)
    su, sv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    a = _hash01(iu, iv, seed)
    b = _hash01(iu + 1, iv, seed)
    c = _hash01(iu, iv + 1, seed)
    d = _hash01(iu + 1, iv + 1, seed)
    val = (a * (1 - su) + b * su) * (1 - sv) + (c * (1 - su) + d * su) * sv
    out: FloatArray = (val * 2 - 1).astype(np.float32)
    return out


def fbm(
    x: npt.NDArray[np.float64],
    y: npt.NDArray[np.float64],
    octaves: Sequence[Sequence[float]],
    seed: int,
    pixel_m: float,
) -> FloatArray:
    """Sum of value-noise octaves ``[(wavelength_m, amplitude), ...]`` at points
    (x, y); octaves finer than two pixels are left out (they would only alias)."""
    out = np.zeros(x.shape, dtype=np.float32)
    for k, (wl, amp) in enumerate(octaves):
        if float(wl) >= 2 * pixel_m:
            out += float(amp) * value_noise(x, y, float(wl), seed * 7919 + k)
    return out


def fbm_grid(
    xs: npt.NDArray[np.float64],
    ys: npt.NDArray[np.float64],
    octaves: Sequence[Sequence[float]],
    seed: int,
    pixel_m: float,
) -> FloatArray:
    """:func:`fbm` on the grid ``ys`` x ``xs`` (rows x columns), the same values, but
    hashing only the lattice nodes and interpolating separably."""
    out = np.zeros((len(ys), len(xs)), dtype=np.float32)
    for k, (wl, amp) in enumerate(octaves):
        wl = float(wl)
        if wl < 2 * pixel_m:
            continue
        u, v = xs / wl, ys / wl
        iu, iv = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        fu, fv = (u - iu).astype(np.float32), (v - iv).astype(np.float32)
        su, sv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        u0, v0 = int(iu.min()), int(iv.min())
        lu = np.arange(u0, int(iu.max()) + 2, dtype=np.int64)
        lv = np.arange(v0, int(iv.max()) + 2, dtype=np.int64)
        gu, gv = np.meshgrid(lu, lv)
        lat = _hash01(gu, gv, seed * 7919 + k) * 2 - 1  # (len(lv), len(lu))
        cu, cv = iu - u0, iv - v0
        rows0, rows1 = lat[cv], lat[cv + 1]  # (len(ys), len(lu))
        top = rows0[:, cu] * (1 - su) + rows0[:, cu + 1] * su
        bot = rows1[:, cu] * (1 - su) + rows1[:, cu + 1] * su
        out += float(amp) * (top * (1 - sv)[:, None] + bot * sv[:, None])
    return out


def hex_rgb01(colour: str) -> npt.NDArray[np.float32]:
    c = colour.lstrip("#")
    return np.array([int(c[i : i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def excess_green(rgb: FloatArray) -> FloatArray:
    """(2G - R - B) / (R + G + B): positive on vegetation."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    out: FloatArray = ((2 * g - r - b) / np.maximum(r + g + b, 1e-3)).astype(np.float32)
    return out


def evidence_layers(
    ortho: npt.NDArray[np.uint8] | None,
    valid: npt.NDArray[np.bool_],
    spec: Mapping[str, Any],
    res_m: float,
) -> npt.NDArray[np.float32]:
    """(n, n, 8) evidence on the evidence grid: coarse colour (3), trust (0-1), the
    excess-green index and fine colour (3), from the masked ortho. Shadows (pixels
    darker than ``shadow_ratio`` x their surroundings) and strongly blue pixels (blue
    above red and green by ``blue_max``: pools, tarpaulins) are masked too."""
    n = valid.shape[0]
    out = np.zeros((n, n, 8), dtype=np.float32)
    if ortho is None or not valid.any():
        return out
    lum = ortho.astype(np.float32).mean(axis=2)[..., None].repeat(3, axis=2).astype(np.uint8)
    around, _ = evidence(lum, valid, float(spec["fill_sigma_m"]) / res_m)
    valid = valid & (lum[..., 0] / 255.0 >= float(spec["shadow_ratio"]) * around[..., 0])
    # Pools, tarpaulins and blue roofs that escaped the masks: strongly blue pixels.
    o = ortho.astype(np.int16)
    valid &= (o[..., 2] - np.maximum(o[..., 0], o[..., 1])) < int(spec["blue_max"])
    ev, w = evidence(ortho, valid, float(spec["evidence_sigma_m"]) / res_m)
    wide, ww = evidence(ortho, valid, float(spec["fill_sigma_m"]) / res_m)
    fine, wf = evidence(ortho, valid, float(spec["green_sigma_m"]) / res_m)
    t = np.clip(w / 0.25, 0, 1)[..., None]  # trust the local blur once 25% is valid
    ev = ev * t + wide * (1 - t)
    tf = np.clip(wf / 0.25, 0, 1)[..., None]
    fine = fine * tf + ev * (1 - tf)
    out[..., :3] = ev
    out[..., 3] = np.clip(np.maximum(w, ww) / 0.05, 0, 1)
    out[..., 4] = excess_green(fine)
    out[..., 5:] = fine
    return out


def upsample(
    layers: npt.NDArray[np.float32],
    outer: tuple[float, float, float, float],
    bounds: tuple[float, float, float, float],
    px: int,
) -> npt.NDArray[np.float32]:
    """Bilinear resample of grid ``layers`` (covering ``outer``) to the ``px`` x ``px``
    pixel centres of ``bounds``."""
    n = layers.shape[0]
    ox0, _, ox1, oy1 = outer
    res = (ox1 - ox0) / n
    x0, _, x1, y1 = bounds
    step = (x1 - x0) / px
    cx = (x0 - ox0 + (np.arange(px) + 0.5) * step) / res - 0.5
    cy = (oy1 - y1 + (np.arange(px) + 0.5) * step) / res - 0.5

    def taps(c: npt.NDArray[np.float64]) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64],
                                                  npt.NDArray[np.float32]]:  # fmt: skip
        c = np.clip(c, 0, n - 1)
        i0 = np.minimum(np.floor(c).astype(np.int64), n - 2) if n > 1 else np.zeros(len(c), int)
        w = (c - i0).astype(np.float32)
        return i0, np.minimum(i0 + 1, n - 1), w

    r0, r1, wr = taps(cy)
    c0, c1, wc = taps(cx)
    rows = layers[r0] * (1 - wr)[:, None, None] + layers[r1] * wr[:, None, None]
    out: npt.NDArray[np.float32] = (
        rows[:, c0] * (1 - wc)[None, :, None] + rows[:, c1] * wc[None, :, None]
    ).astype(np.float32)
    return out


def synthesise(
    ev: npt.NDArray[np.float32],
    classes: npt.NDArray[np.uint8],
    bounds: tuple[float, float, float, float],
    spec: Mapping[str, Any],
    seed: int,
    shade: FloatArray | None = None,
) -> npt.NDArray[np.uint8]:
    """The (px, px, 3) ground texture of a cell from its class raster and the
    evidence layers resampled to it (:func:`upsample`).

    ``shade`` (#52): the DSM hillshade relative to flat ground, per pixel. Materials
    with ``canopy_shade`` are brightened or darkened by it, so bush seen from afar,
    where the trees are not loaded, shows the canopy's relief."""
    px = classes.shape[0]
    x0, _, x1, y1 = bounds
    pixel_m = (x1 - x0) / px
    mats = spec["materials"]
    colour, trust, green, fine = ev[..., :3], ev[..., 3], ev[..., 4], ev[..., 5:]
    # Pixel centres in world coordinates (row 0 north); float64, so the noise lattice
    # is exact at projected-CRS magnitudes and identical across tiles and levels.
    xs = x0 + (np.arange(px, dtype=np.float64) + 0.5) * pixel_m
    ys = y1 - (np.arange(px, dtype=np.float64) + 0.5) * pixel_m
    thr, soft = float(spec["green_threshold"]), float(spec["green_soft"])
    g_share = np.clip((green - thr) / (2 * soft) + 0.5, 0, 1)
    out = np.zeros((px, px, 3), dtype=np.float32)
    for k, name in enumerate(MATERIALS):
        here = classes == k
        if not here.any():
            continue
        if name in SPLIT:
            parts = [(SPLIT[name][0], g_share[here]), (SPLIT[name][1], 1 - g_share[here])]
        else:
            parts = [(name, np.ones(int(here.sum()), dtype=np.float32))]
        acc = np.zeros((int(here.sum()), 3), dtype=np.float32)
        for mat, share in parts:
            m = mats[mat]
            base = hex_rgb01(m["colour"])[None, :]
            we = float(m["evidence"]) * trust[here][:, None]
            dt = float(m.get("detail", 0.0))
            seen = colour[here] * (1 - dt) + fine[here] * dt
            col = base * (1 - we) + seen * we
            nz = fbm_grid(xs, ys, m.get("noise", []), seed + MATERIALS.index(mat), pixel_m)[here]
            if shade is not None and m.get("canopy_shade"):
                nz = nz + float(m["canopy_shade"]) * shade[here]
            acc += col * (1 + nz[:, None]) * share[:, None]
        out[here] = acc
    return np.clip(np.rint(out * 255), 0, 255).astype(np.uint8)


def _read_on_grid(path: str, outer: tuple[float, float, float, float], n: int) -> FloatArray:
    """A single-band raster resampled (bilinear) to the n x n grid over ``outer``."""
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.windows import from_bounds

    with rasterio.open(path) as ds:
        win = from_bounds(*outer, ds.transform)
        arr: FloatArray = ds.read(
            1, window=win, out_shape=(n, n), boundless=True, fill_value=np.nan,
            resampling=Resampling.bilinear, masked=False,
        ).astype(np.float32)  # fmt: skip
        nodata = ds.nodata
    if nodata is not None:
        arr[arr == np.float32(nodata)] = np.nan
    return arr


def above_ground(ndsm: FloatArray, spec: Mapping[str, Any], res_m: float) -> npt.NDArray[np.bool_]:
    """Where the ortho shows something above the ground: nDSM over ``ndsm_mask_m``,
    grown by ``ndsm_grow_m``, plus a band around tall structures as wide as
    ``layover_ratio`` x their height (capped at ``layover_max_m``), for layover."""
    h = np.nan_to_num(ndsm, nan=0.0)
    up = h > float(spec["ndsm_mask_m"])
    if not up.any():
        return up
    dist = ndimage.distance_transform_edt(~up) * res_m
    out = dist <= float(spec["ndsm_grow_m"])
    tall = h > float(spec["layover_min_m"])
    if tall.any():
        r = min(float(spec["layover_ratio"]) * float(np.percentile(h[tall], 95)),
                float(spec["layover_max_m"]))  # fmt: skip
        out |= ndimage.distance_transform_edt(~tall) * res_m <= r
    return np.asarray(out, dtype=bool)


#: Version of :func:`contact_shadow`; in the terrain fingerprint only where a style
#: sets ``ground.contact_shadow``. Bump it when the shading changes.
CONTACT_SHADOW_VERSION = "1"


def contact_shadow(ndsm: FloatArray, spec: Mapping[str, Any], res_m: float) -> FloatArray:
    """How much of the sky nearby things hide from the ground, 0-1 per pixel (ADR 0110).

    ``ndsm`` is the height above ground of whatever the surface model shows (walls,
    crowns, fences). At each radius in ``radii_m`` the heights, capped at twice the
    radius, are blurred with a Gaussian of that radius and divided by the cap: about 0.5
    at the foot of a wall taller than the cap, 1 under a crown, and 0 two radii away
    from anything. The result is the mean over the radii, so a small radius gives the
    dark line of contact and a large one the soft shade near tall things. Things lower
    than ``min_height_m`` (2.5 m unless set: parked cars, which the surface model shows and
    the product does not, and low fences, long grass and noise) cast nothing.
    """
    h = np.nan_to_num(ndsm, nan=0.0).astype(np.float32)
    h[h < float(spec.get("min_height_m", 2.5))] = 0.0
    radii = [float(r) for r in spec.get("radii_m", (0.5, 1.5, 4.0))]
    out = np.zeros(h.shape, dtype=np.float32)
    if not h.any():
        return out
    for r in radii:
        cap = 2.0 * r
        out += ndimage.gaussian_filter(np.minimum(h, cap), r / res_m, mode="nearest") / cap
    result: FloatArray = np.clip(out / len(radii), 0.0, 1.0)
    return result


#: Sun for the canopy hillshade (#52): from the north (southern hemisphere), 40° up.
SUN_AZIMUTH_DEG, SUN_ALTITUDE_DEG = 0.0, 40.0


#: Version of :func:`ortho_detail`; in the terrain fingerprint only where a style sets
#: ``ground.ortho_detail``. Bump it when the result changes.
ORTHO_DETAIL_VERSION = "2"


def detail_weight(
    ev: npt.NDArray[np.float32], classes: npt.NDArray[np.uint8], spec: Mapping[str, Any]
) -> FloatArray:
    """How much of each pixel is one of the materials of ``ground.ortho_detail``
    (0-1): 1 for a listed material, and for the split classes the share of the listed
    half (the bare part of ``auto``, the paved part of ``garden``)."""
    wanted = set(spec["ortho_detail"]["materials"])
    thr, soft = float(spec["green_threshold"]), float(spec["green_soft"])
    g_share = np.clip((ev[..., 4] - thr) / (2 * soft) + 0.5, 0, 1)
    w = np.zeros(classes.shape, dtype=np.float32)
    for k, name in enumerate(MATERIALS):
        here = classes == k
        if not here.any():
            continue
        if name in SPLIT:
            if not spec["ortho_detail"].get("split", False):
                continue  # only ground mapped as one of the materials
            green, bare = SPLIT[name]
            w[here] = (g_share[here] if green in wanted else 0.0) + (
                (1 - g_share[here]) if bare in wanted else 0.0
            )
        elif name in wanted:
            w[here] = 1.0
    return w


def ortho_detail(
    rgb: npt.NDArray[np.uint8],
    ortho: npt.NDArray[np.uint8],
    weight: FloatArray,
    spec: Mapping[str, Any],
    pixel_m: float,
) -> npt.NDArray[np.uint8]:
    """``rgb`` with the orthophoto's fine brightness pattern laid over it where
    ``weight`` is set (ADR 0127): painted lines, patches, joints and stains on paved
    and bare ground.

    Only brightness relative to the surroundings is taken (the photo's luminance over
    its own blur of ``sigma_m``), limited to ``limit`` either way and scaled by
    ``strength``; the generated colour stays. A pixel much darker than its wider
    surroundings (``shadow_ratio``, a shadow) gets none, nor do its neighbours."""
    lum = ortho.astype(np.float32).mean(axis=2) / 255.0
    sigma = max(float(spec["sigma_m"]) / pixel_m, 0.5)
    local = ndimage.gaussian_filter(lum, sigma, mode="nearest")
    wide = ndimage.gaussian_filter(lum, 4 * sigma, mode="nearest")
    shadow = lum < float(spec.get("shadow_ratio", 0.7)) * wide
    grow = max(1, round(0.5 / pixel_m))
    keep = ~ndimage.binary_dilation(shadow, iterations=grow)
    rel = lum / np.maximum(local, 0.05) - 1.0
    lim = float(spec["limit"])
    gain = 1.0 + np.clip(float(spec["strength"]) * rel, -lim, lim) * weight * keep
    out: npt.NDArray[np.uint8] = np.clip(
        np.rint(rgb.astype(np.float32) * gain[..., None]), 0, 255
    ).astype(np.uint8)
    return out


def hillshade(z: FloatArray, res_m: float) -> FloatArray:
    """Lambertian shading of surface ``z`` (row 0 north) minus that of flat ground:
    0 on flat ground, positive on slopes facing the sun, negative away from it."""
    z = np.nan_to_num(z, nan=float(np.nanmedian(z)) if np.isfinite(z).any() else 0.0)
    dzdy, dzdx = np.gradient(z, res_m)  # rows run south, so dz/dnorth = -dzdy
    nx, ny, nz = -dzdx, dzdy, np.ones_like(z)
    norm = np.sqrt(nx * nx + ny * ny + 1.0)
    alt, az = np.radians(SUN_ALTITUDE_DEG), np.radians(SUN_AZIMUTH_DEG)
    sx, sy, sz = np.cos(alt) * np.sin(az), np.cos(alt) * np.cos(az), np.sin(alt)
    out: FloatArray = (nx * sx + ny * sy + nz * sz) / norm - sz
    return out


def cell_ground(
    job: Mapping[str, Any],
    bounds: tuple[float, float, float, float],
    px: int,
    aoi: BaseGeometry,
) -> tuple[npt.NDArray[np.uint8], dict[str, float]]:
    """The procedural ground texture of a terrain cell and its QA numbers (worker)."""
    import shapely

    from three_dgeo_tiles.terrain.texture import cell_rgb

    g = job["ground"]
    spec = g["spec"]
    x0, y0, x1, y1 = bounds
    res = max(float(spec["evidence_res_m"]), (x1 - x0) / px)
    margin = res * np.ceil(3 * float(spec["fill_sigma_m"]) / res)
    outer = (x0 - margin, y0 - margin, x1 + margin, y1 + margin)
    n = round((outer[2] - outer[0]) / res)
    transform = Affine((outer[2] - outer[0]) / n, 0, outer[0], 0, -(outer[3] - outer[1]) / n,
                       outer[3])  # fmt: skip
    ortho = None
    valid = np.zeros((n, n), dtype=bool)
    if job["ortho"]:
        ortho, valid = cell_rgb(Path(job["ortho"]), outer, n, aoi, "average")
    share_in = float(valid.mean())
    if g.get("mask_wkb"):
        mask = shapely.from_wkb(bytes.fromhex(g["mask_wkb"]))
        valid &= ~rasterize([(mask, 1)], out_shape=(n, n), transform=transform, fill=0,
                            dtype="uint8").astype(bool)  # fmt: skip
    ndsm = None
    if g.get("dsm"):
        ndsm = _read_on_grid(g["dsm"], outer, n) - _read_on_grid(job["dem"], outer, n)
        valid &= ~above_ground(ndsm, spec, res)
    layers = evidence_layers(ortho, valid, spec, res)
    ev = upsample(layers, outer, bounds, px)
    shapes = [(shapely.from_wkb(bytes.fromhex(w)), m) for w, m in g["land"]]
    classes = class_raster(shapes, bounds, px, spec["priority"])
    shade = None
    if g.get("dsm") and any(m.get("canopy_shade") for m in spec["materials"].values()):
        shade = hillshade(_read_on_grid(g["dsm"], bounds, px), (x1 - x0) / px)
    rgb = synthesise(ev, classes, bounds, spec, int(g["seed"]), shade)
    od = spec.get("ortho_detail")
    if od and job["ortho"]:  # the photo's fine pattern on paved and bare ground (ADR 0127)
        photo, ok = cell_rgb(Path(job["ortho"]), bounds, px, aoi, "average")
        clear = valid.copy()
        if ndsm is not None:  # nothing that stands on the ground, however low
            low = np.nan_to_num(ndsm, nan=0.0) > float(od.get("ndsm_max_m", 0.5))
            clear &= ~ndimage.binary_dilation(low, iterations=max(1, round(1.0 / res)))
        clear = ndimage.binary_erosion(clear, iterations=1)
        seen = upsample(clear[..., None].astype(np.float32), outer, bounds, px)[..., 0]
        weight = detail_weight(ev, classes, spec) * np.clip(seen * 2 - 1, 0, 1) * ok
        # fade out towards the edge of each clear patch, so no patch ends in a hard line
        soft = max(1.0, float(od.get("feather_m", 1.5)) / ((x1 - x0) / px))
        weight = np.minimum(weight, ndimage.gaussian_filter(weight, soft, mode="nearest") * 2 - 1)
        weight = np.clip(weight, 0, 1)
        rgb = ortho_detail(rgb, photo, weight, od, (x1 - x0) / px)
    contact = spec.get("contact_shadow")
    if contact and ndsm is not None:  # contact shadows at walls and under trees (ADR 0110)
        hidden = contact_shadow(ndsm, contact, res)
        dark = upsample(hidden[..., None], outer, bounds, px)[..., 0]
        lit = 1.0 - float(contact["strength"]) * dark
        rgb = np.clip(np.rint(rgb * lit[..., None]), 0, 255).astype(np.uint8)
    if g.get("bays_wkb"):  # car-park bay lines (issue #31)
        from three_dgeo_tiles.terrain.parking import paint

        park = spec["parking"]
        rgb = paint(rgb, shapely.from_wkb(bytes.fromhex(g["bays_wkb"])), bounds,
                    hex_rgb01(park["colour"]) * 255, float(park["opacity"]))  # fmt: skip
    qa = {
        "evidence_share": round(float(valid.mean()) / share_in, 4) if share_in else 0.0,
        "classified_share": round(float((classes > 0).mean()), 4),
    }
    return rgb, qa
