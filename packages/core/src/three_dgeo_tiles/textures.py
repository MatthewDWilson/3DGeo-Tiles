# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared procedural tiling textures (§5.4 as amended in M10, ADR 0021).

The textures are near white: glTF multiplies the base-colour texture by COLOR_0, so
the style's per-feature colour stays the colour and the texture adds detail. They
tile seamlessly (every filter wraps) and are deterministic: a fixed PCG64 seed, SciPy
filters and Pillow's JPEG encoder at a fixed quality. Features that carry them are
``synthetic_appearance = 1``.
"""

from __future__ import annotations

import io
from functools import cache

import numpy as np
import numpy.typing as npt
from PIL import Image
from scipy import ndimage

JPEG_QUALITY = 85


def _field(rng: np.random.Generator, size: int, sigma: float) -> npt.NDArray[np.float64]:
    """Wrapped Gaussian-filtered white noise, scaled to [0, 1]."""
    f = ndimage.gaussian_filter(rng.standard_normal((size, size)), sigma, mode="wrap")
    lo, hi = f.min(), f.max()
    return np.asarray((f - lo) / (hi - lo) if hi > lo else f * 0, dtype=np.float64)


def _jpeg(rgb: npt.NDArray[np.float64]) -> bytes:
    img = Image.fromarray(np.clip(np.rint(rgb * 255), 0, 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=False, progressive=False)
    return buf.getvalue()


@cache
def foliage(seed: int = 0, size: int = 256, contrast: float = 0.45) -> bytes:
    """Leaf clumps: bright tops of clumps, dark gaps between them, fine speckle, and a
    slight yellow-green shift in the lit parts. Mean brightness about 0.8."""
    rng = np.random.Generator(np.random.PCG64(seed))
    clumps = _field(rng, size, size / 32)  # clumps about 1/16 of the tile
    leaves = _field(rng, size, size / 128)  # single leaves
    tint = _field(rng, size, size / 12)
    shade = 0.55 * clumps + 0.45 * leaves
    shade = np.clip((shade - 0.5) * 1.8 + 0.5, 0.0, 1.0)  # sharper clump edges
    lum = 1.0 - contrast * (1.0 - shade)
    rgb = np.stack([lum, lum, lum], axis=-1)
    warm = 0.06 * (tint - 0.5)
    rgb[..., 0] *= 1.0 + warm
    rgb[..., 2] *= 1.0 - warm
    return _jpeg(rgb)


#: Facade patterns (per building class, ADR 0029).
FACADE_PATTERNS = ("punched", "glazed", "cladding", "stands")


@cache
def facade(
    seed: int = 0,
    size: int = 256,
    window: float = 0.38,
    contrast: float = 0.5,
    pattern: str = "punched",
    window_h: float = 0.5,
) -> bytes:
    """One facade bay by one storey, repeated over walls in metres (u: bay, v: storey).

    ``pattern`` (ADR 0029): ``punched`` (below; houses and the fallback), ``glazed``
    (:func:`_glazed`, commercial) or ``cladding`` (:func:`_cladding`, industrial).

    A near-white wall with faint render noise, and one window: a darker pane
    (brightness ``1 - contrast``, slightly cool) with a light frame and a sill, its
    width ``window`` of the bay plus margins, from 0.30 of the storey up by ``window_h``
    (default 0.5, so to 0.80; issue #31 varies it per building). Rows are
    image top to bottom, so v = 0 (the floor of a storey) is the bottom row.
    """
    if pattern == "glazed":
        return _jpeg(_glazed(seed, size, window, contrast))
    if pattern == "cladding":
        return _jpeg(_cladding(seed, size, window, contrast))
    if pattern == "stands":
        return _jpeg(_stands(seed, size, window, contrast))
    if pattern != "punched":
        raise ValueError(f"unknown facade pattern {pattern!r}")
    rng = np.random.Generator(np.random.PCG64(seed))
    render = 0.96 + 0.04 * _field(rng, size, size / 64)
    rgb = np.stack([render, render, render], axis=-1)
    v = (size - 1 - np.arange(size))[:, None] / size  # 0 at the bottom row
    u = np.arange(size)[None, :] / size
    half = (1 - window) / 2
    frame = 0.03
    top = min(0.30 + window_h, 0.92)
    in_frame = (
        (u >= half - frame) & (u <= 1 - half + frame) & (v >= 0.30 - frame) & (v <= top + frame)
    )
    pane = (u >= half) & (u <= 1 - half) & (v >= 0.30) & (v <= top)
    sill = (u >= half - 2 * frame) & (u <= 1 - half + 2 * frame) & (v >= 0.27) & (v < 0.30 - frame)
    glass = 1.0 - contrast * (0.85 + 0.15 * _field(rng, size, size / 16))
    rgb[in_frame] = 0.98
    rgb[sill] = 0.88
    for c, k in enumerate((0.95, 1.0, 1.08)):  # a slightly cool pane
        rgb[..., c] = np.where(pane, np.minimum(glass * k, 1.0), rgb[..., c])
    return _jpeg(rgb)


@cache
def opening(
    seed: int = 0,
    size: int = 256,
    width: float = 0.4,
    height: float = 0.5,
    sill: float = 0.3,
    frame: tuple[float, float] = (0.02, 0.02),
    panes: tuple[int, int] = (1, 1),
    arch: float = 0.0,
    contrast: float = 0.5,
    shutter: float = 0.0,
    pointed: bool = True,
) -> bytes:
    """One facade bay by one storey with a look's own window (ADR 0115, ADR 0157): a
    pane ``width`` of the bay wide and centred, from ``sill`` of the storey up by
    ``height``, with a light frame (``frame``: its width as shares of the bay and of the
    storey), glazing bars for ``panes`` (across, up) and a sill. ``arch``: the top part
    of the height (a share of the storey) taken by the head's curve: two arcs to a
    point, as a lancet's (``pointed``), or half a circle; 0 is a flat head.
    ``shutter``: the width of a darker panel each side (a share of the bay).
    ``width`` 0 draws plain wall. Tones as :func:`facade`."""
    rng = np.random.Generator(np.random.PCG64(seed))
    render = 0.96 + 0.04 * _field(rng, size, size / 64)
    rgb = np.stack([render, render, render], axis=-1)
    if width <= 0 or height <= 0:
        return _jpeg(rgb)
    v, u = _uv(size)
    fu, fv = frame
    top = sill + height
    spring = top - arch

    def inside(grow_u: float, grow_v: float) -> npt.NDArray[np.bool_]:
        """The opening, grown by a margin (the frame's outer edge)."""
        half = width / 2 + grow_u
        x = np.abs(u - 0.5)
        box = (x <= half) & (v >= sill - grow_v) & (v <= spring)
        if arch <= 0:
            return box | ((x <= half) & (v > spring) & (v <= top + grow_v))
        # Pointed: two arcs, each centred on the other side's springing point, so the
        # half-width falls from the full one at the springing to none at the point.
        t = np.clip((v - spring) / (arch + grow_v), 0.0, 1.0)
        if pointed:
            narrow = half * (np.sqrt(1.0 - 0.75 * t * t) - 0.5) / 0.5
        else:
            narrow = half * np.sqrt(1.0 - t * t)
        return box | ((v > spring) & (v <= top + grow_v) & (x <= narrow))

    pane = inside(0.0, 0.0)
    in_frame = inside(fu, fv)
    nx, ny = max(int(panes[0]), 1), max(int(panes[1]), 1)
    bars = np.zeros_like(pane)
    for k in range(1, nx):
        bars |= np.abs(u - (0.5 - width / 2 + width * k / nx)) < fu / 3
    for k in range(1, ny):
        bars |= np.abs(v - (sill + height * k / ny)) < fv / 3
    ledge = (np.abs(u - 0.5) <= width / 2 + 2 * fu) & (v >= sill - 2.5 * fv) & (v < sill - fv)
    if shutter > 0:
        side = np.abs(u - 0.5)
        panel = (
            (side > width / 2 + fu) & (side <= width / 2 + fu + shutter)
            & (v >= sill) & (v <= spring)
        )  # fmt: skip
        slat = 0.80 + 0.06 * np.cos(2 * np.pi * (v - sill) / max(height, 1e-6) * 14)
        for c in range(3):
            rgb[..., c] = np.where(panel, slat, rgb[..., c])
    glass = 1.0 - contrast * (0.85 + 0.15 * _field(rng, size, size / 16))
    rgb[in_frame] = 0.98
    rgb[ledge] = 0.88
    _cool_glass(rgb, pane & ~bars, glass)
    return _jpeg(rgb)


def _uv(size: int) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    """(v, u) grids in [0, 1); v = 0 at the bottom row."""
    v = (size - 1 - np.arange(size))[:, None] / size
    u = np.arange(size)[None, :] / size
    return np.broadcast_to(v, (size, size)), np.broadcast_to(u, (size, size))


def _cool_glass(rgb: npt.NDArray[np.float64], pane: npt.NDArray[np.bool_],
                glass: npt.NDArray[np.float64]) -> None:  # fmt: skip
    for c, k in enumerate((0.95, 1.0, 1.08)):
        rgb[..., c] = np.where(pane, np.minimum(glass * k, 1.0), rgb[..., c])


def _glazed(seed: int, size: int, window: float, contrast: float) -> npt.NDArray[np.float64]:
    """Commercial: a continuous band of glazing ``window`` of the storey high, centred
    a little above mid-storey, between light spandrel panels, with mullions at the bay
    edges and mid-bay and a transom line."""
    rng = np.random.Generator(np.random.PCG64(seed))
    v, u = _uv(size)
    panel = 0.94 + 0.03 * _field(rng, size, size / 48)
    rgb = np.stack([panel, panel, panel], axis=-1)
    lo = 0.55 - window / 2
    hi = lo + window
    band = (v >= lo) & (v <= hi)
    mull = 0.018
    frame = band & ((np.abs(u - 0.5) < mull) | (u < mull) | (u > 1 - mull))
    frame |= band & (np.abs(v - (lo + 0.78 * window)) < mull)
    sky = 0.12 * (v - lo) / max(window, 1e-6)  # reflections: lighter towards the top
    glass = 1.0 - contrast * (0.9 + 0.1 * _field(rng, size, size / 12)) + sky
    _cool_glass(rgb, band & ~frame, glass)
    rgb[frame] = 0.86
    rgb[(v >= lo - 0.02) & (v < lo)] = 0.82  # sill line
    return rgb


def _cladding(seed: int, size: int, window: float, contrast: float) -> npt.NDArray[np.float64]:
    """Industrial: profiled metal cladding with vertical ribs (8 per bay), a darker
    base course, and a high strip of small windows ``window`` of the bay wide in total
    (none when ``window`` is 0)."""
    rng = np.random.Generator(np.random.PCG64(seed))
    v, u = _uv(size)
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * 8 * u)
    lum = 1.0 - 0.35 * contrast * rib**4 - 0.02 * _field(rng, size, size / 64)
    lum = np.where(v < 0.06, lum * 0.82, lum)  # base course
    rgb = np.stack([lum, lum, lum], axis=-1)
    if window > 0:
        k = 4  # windows per bay
        cell = (u * k) % 1.0
        half = window / 2
        pane = (v >= 0.80) & (v <= 0.90) & (np.abs(cell - 0.5) <= half)
        _cool_glass(rgb, pane, np.full_like(lum, 1.0 - contrast))
    return rgb


def _stands(seed: int, size: int, window: float, contrast: float) -> npt.NDArray[np.float64]:
    """Stadium (reviews on #28): the outside of a stand, one bay by one storey (about
    8 m by 12 m), as horizontal lines only: light cladding, a darker plinth, a slab
    line at the concourse level, and a bright fascia at the top with a shadow line
    under it. No openings or vertical ribs: the human asked to drop the window
    styling and keep the horizontal lines (#28, 2026-12-14). ``window`` places the
    slab line, as the top of the former concourse band."""
    rng = np.random.Generator(np.random.PCG64(seed))
    v, _ = _uv(size)
    lum = 0.95 - 0.02 * _field(rng, size, size / 48)
    lum = np.where(v < 0.08, lum * 0.85, lum)  # plinth
    hi = 0.42 + 0.35 * min(max(window, 0.1), 1.0)
    lum = np.where((v > hi) & (v < hi + 0.02), lum * (1.0 - 0.3 * contrast), lum)  # slab line
    lum = np.where(v > 0.9, 0.98, lum)  # fascia
    lum = np.where((v > 0.88) & (v <= 0.9), 0.75, lum)  # its shadow
    rgb = np.stack([lum, lum, lum * 1.01], axis=-1)
    return np.minimum(rgb, 1.0)


def water_waves(seed: int, size: int) -> npt.NDArray[np.float64]:
    """The ripple pattern as a field from -1 (trough) to 1 (crest): wave crests
    stretched across the wind (x), with finer chop. Tiles seamlessly. It is the
    brightness of :func:`water` and the height behind the wave normal map (ADR 0117)."""
    rng = np.random.Generator(np.random.PCG64(seed))
    f = rng.standard_normal((size, size))
    waves = ndimage.gaussian_filter(f, (size / 64, size / 16), mode="wrap")
    chop = ndimage.gaussian_filter(rng.standard_normal((size, size)), size / 128, mode="wrap")
    w = (waves - waves.mean()) / (waves.std() or 1.0)
    c = (chop - chop.mean()) / (chop.std() or 1.0)
    shade: npt.NDArray[np.float64] = np.tanh(0.7 * w + 0.3 * c)
    return shade


def _water_rgb(seed: int, size: int, contrast: float) -> npt.NDArray[np.float64]:
    """Soft ripples (review on #13): wave crests stretched across the wind (x), with
    finer chop, slightly cooler in the troughs. Tiles seamlessly."""
    shade = water_waves(seed, size)  # -1 trough .. 1 crest
    lum = 1.0 - contrast * 0.5 * (1.0 - shade)
    rgb = np.stack([lum * 0.98, lum, np.minimum(lum * 1.02, 1.0)], axis=-1)
    return rgb


@cache
def water(seed: int = 0, size: int = 256, contrast: float = 0.25) -> bytes:
    """A tiling water texture (JPEG): soft ripples, addressed in metres."""
    return _jpeg(_water_rgb(seed, size, contrast))


@cache
def water_mean(seed: int = 0, size: int = 256, contrast: float = 0.25) -> float:
    """Mean brightness of :func:`water`, so COLOR_0 / mean keeps the average colour."""
    return float(_water_rgb(seed, size, contrast).mean())


#: Roof patterns (ADR 0031): procedural, never cut from the ortho.
ROOF_PATTERNS = ("corrugated", "tile", "membrane", "gravel")
#: Roof patterns that only a style pack's look can give (its roof material), never the
#: style's ``roof_patterns`` weights: ``glass``, a glazed roof on a light frame.
LOOK_ROOF_PATTERNS = ("glass",)
#: Metres a repeat of the glass roof: four panes along the eave, two down the slope.
GLASS_ROOF_TILE_M = 2.4


def _roof_rgb(pattern: str, seed: int, size: int) -> npt.NDArray[np.float64]:
    """One tile of roof, ``v`` (rows, bottom up) down the slope and ``u`` along the
    eave. Near white, so COLOR_0 (the roof's colour) stays the colour."""
    rng = np.random.Generator(np.random.PCG64(seed))
    v, u = _uv(size)
    weather = _field(rng, size, size / 24)  # broad streaks and stains
    if pattern == "corrugated":
        # 6 ribs per tile running down the slope, a sharp crest and a soft valley.
        rib = 0.5 + 0.5 * np.cos(2 * np.pi * 6 * u)
        streak = _field(rng, size, size / 48)
        lum = 0.97 - 0.30 * rib**3 + 0.05 * (np.roll(rib, size // 48, axis=1) - rib)
        lum = lum - 0.05 * weather - 0.02 * streak
    elif pattern == "tile":
        # 4 courses across the slope, 5 tiles per course, alternate courses staggered.
        course = v * 4
        row = np.floor(course)
        cu = (u * 5 + 0.5 * (row % 2)) % 1.0
        cv = course % 1.0
        shade = 0.12 * (1 - cv) ** 3  # the course below's overlap: dark at its lower edge
        gap = np.abs(cu - 0.5) > 0.47
        rows = rng.random((4, 5))  # one tone per tile; % 5 keeps the wrap seamless
        tone = rows[row.astype(int) % 4, np.floor(u * 5 + 0.5 * (row % 2)).astype(int) % 5]
        lum = 0.93 - shade - 0.10 * gap - 0.06 * tone - 0.05 * weather
    elif pattern == "membrane":
        # Seams every half tile along u, faint welds, mottling and a few patches.
        seam = np.abs(((u * 2) % 1.0) - 0.5) > 0.485
        patch = _field(rng, size, size / 10) > 0.82
        lum = 0.95 - 0.08 * weather - 0.07 * seam - 0.05 * patch
    elif pattern == "gravel":
        stones = _field(rng, size, 0.8)
        grain = _field(rng, size, 2.5)
        lum = 0.86 + 0.12 * (stones - 0.5) + 0.06 * (grain - 0.5) - 0.06 * weather
    elif pattern == "glass":
        # Four panes along the eave between glazing bars that run down the slope, and
        # two laps down it; each pane a little brighter towards its top, as a sheen.
        pu, pv = (u * 4) % 1.0, (v * 2) % 1.0
        bar = np.abs(pu - 0.5) > 0.46
        lap = pv > 0.965
        tones = rng.random((2, 4))  # one tone per pane; the wrap stays seamless
        tone = tones[np.floor(v * 2).astype(int) % 2, np.floor(u * 4).astype(int) % 4]
        lum = 0.93 + 0.05 * (0.5 - pv) - 0.04 * tone - 0.02 * weather
        lum = np.where(lap, lum - 0.18, lum)
        lum = np.where(bar, 0.58, lum)
    else:
        raise ValueError(f"unknown roof pattern {pattern!r}")
    lum = np.clip(lum, 0.0, 1.0)
    return np.stack([lum, lum, lum], axis=-1)


@cache
def roof(pattern: str, seed: int = 0, size: int = 256) -> bytes:
    """A tiling roof texture (JPEG) for ``pattern`` (:data:`ROOF_PATTERNS`)."""
    return _jpeg(_roof_rgb(pattern, seed, size))


@cache
def roof_mean(pattern: str, seed: int = 0, size: int = 256) -> float:
    """Mean brightness of :func:`roof`, so COLOR_0 = colour / mean keeps the average
    roof colour equal to the measured one."""
    return float(_roof_rgb(pattern, seed, size).mean())


@cache
def paling(seed: int = 0, size: int = 256, boards: int = 10, contrast: float = 0.35) -> bytes:
    """Timber paling fence (issue #31, ADR 0038): ``boards`` vertical boards across
    the tile with dark gaps between them, wood grain along each board and a slight
    shade per board. Tiles seamlessly."""
    rng = np.random.Generator(np.random.PCG64(seed))
    x = np.arange(size) / size * boards
    frac = x % 1.0
    gap = (frac < 0.06) | (frac > 0.97)
    board = np.floor(x).astype(int)
    shade = 1.0 - 0.12 * rng.random(boards)[board]
    grain = ndimage.gaussian_filter(rng.standard_normal((size, size)), (size / 6, 0.8), mode="wrap")
    grain = (grain - grain.min()) / max(float(np.ptp(grain)), 1e-9)
    lum = (1.0 - contrast * 0.5 * grain) * shade[None, :]
    lum = np.where(gap[None, :], 1.0 - contrast * 1.6, lum)
    return _jpeg(np.repeat(lum[..., None], 3, axis=-1))


@cache
def masonry(seed: int = 0, size: int = 256, courses: int = 8, contrast: float = 0.25) -> bytes:
    """Rendered block wall (ADR 0038): ``courses`` faint courses of blocks in stretcher
    bond, with mottled render. Tiles seamlessly."""
    rng = np.random.Generator(np.random.PCG64(seed))
    y = np.arange(size) / size * courses
    x = np.arange(size) / size * courses / 2
    row = np.floor(y).astype(int)
    xs = (x[None, :] + 0.5 * (row[:, None] % 2)) % 1.0
    joint = ((y % 1.0) < 0.05)[:, None] | (xs < 0.025)
    mottle = _field(rng, size, size / 24)
    fine = _field(rng, size, size / 96)
    lum = 1.0 - contrast * (0.6 * mottle + 0.4 * fine)
    lum = np.where(joint, lum - contrast * 0.6, lum)
    return _jpeg(np.repeat(lum[..., None], 3, axis=-1))
