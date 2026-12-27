# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated trees with aerial and stilt roots for the tree library (group B): the
banyan and the red mangrove. Each is a :class:`instancing.Model` in metres, trunk base at
the origin, y up; the library normalises it to ``REF_HEIGHT_M``. Every root ends on the
ground (y = 0) with a vertical tangent, so nothing reaches below it.

- ``banyan``: *Ficus benghalensis* (also *F. macrophylla* and *F. microcarpa* grown with
  prop roots): a short, fluted complex of fused stems, long near-horizontal limbs, a
  dome crown about twice as wide as tall, and many vertical prop roots from the limbs,
  a few thick and trunk-like, most thin, some still hanging free;
- ``mangrove``: *Rhizophora mangle* / *R. mucronata*: a slender trunk standing on an
  arching cage of stilt roots, a few thin drop roots from the lower branches, and a
  rounded, dense crown about as wide as tall.

Materials (``instancing.MATERIALS``): ``bark`` for wood and roots, ``leaves_broadleaf``
for the crowns (low-poly lobes in the alpha-cut leaf texture, as ``amazon_models``).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
LEAF = "leaves_broadleaf"
BARK = "bark"


def _out(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _bezier(p0: F, p1: F, p2: F, p3: F, n: int) -> F:
    t = np.linspace(0.0, 1.0, n)[:, None]
    s = 1.0 - t
    out: F = s**3 * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t**3 * p3
    return out


def _drop_root(b: Builder, top: F, r: float, rng: np.random.Generator, end_y: float = 0.0,
               flare: float = 1.0, sides: int = 6) -> None:  # fmt: skip
    """A hanging root from ``top`` straight down to ``end_y`` (the ground at 0), with a
    slight sway; ``flare`` widens the foot of a rooted one."""
    n = max(4, min(9, int((top[1] - end_y) / 1.2) + 3))
    ts = np.linspace(0.0, 1.0, n)
    sway = _out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.05, 0.25)
    path = np.array([top + sway * math.sin(math.pi * t) + UP * (end_y - top[1]) * t for t in ts])
    radii = r * (1.0 + (flare - 1.0) * ts**3)
    if end_y > 0.0:  # a free root tapers to a tip
        radii = r * np.linspace(1.0, 0.35, n)
    b.tube(BARK, path, radii, sides, v_scale=0.5)


def banyan(seed: int = 91) -> Model:
    """*Ficus benghalensis*: a short fluted trunk complex (fused stems) about 6 m tall,
    nine near-horizontal limbs reaching 11-15 m, a dome crown about 30 m across and
    14 m tall, and 50-70 vertical prop roots dropping from the limbs: a few thick,
    trunk-like pillars, many thin ones, a quarter still hanging free."""
    rng = np.random.default_rng(seed)
    b = Builder()
    trunk_h = 6.5
    ts = np.linspace(0.0, 1.0, 10)
    path = np.array([UP * trunk_h * t for t in ts])
    b.tube(BARK, path, 0.95 + 0.6 * (1 - ts) ** 2, 18, ribs=7, rib_depth=0.22, v_scale=0.4)
    for k in range(6):  # fused stems round the core, leaning in toward the top
        az = 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3)
        foot = _out(az) * rng.uniform(1.2, 1.7)
        top_y = rng.uniform(4.0, 6.0)
        stem = np.array([foot * (1 - 0.55 * t * t) + UP * top_y * t for t in np.linspace(0, 1, 6)])
        b.tube(BARK, stem, np.linspace(rng.uniform(0.38, 0.55), 0.3, 6), 8, v_scale=0.4)

    crown_r, crown_top, crown_low = 15.5, 14.0, 7.6

    def dome(r: float) -> float:
        return crown_low + (crown_top - crown_low) * math.sqrt(max(0.0, 1 - (r / crown_r) ** 2))

    limbs = 9
    thick_on = set(rng.choice(limbs, 5, replace=False).tolist())
    for k in range(limbs):
        az = 2 * math.pi * k / limbs + rng.uniform(-0.2, 0.2)
        out = _out(az)
        side = np.cross(out, UP)
        y0 = rng.uniform(4.6, 6.2)
        reach = rng.uniform(11.0, 14.5)
        rise = rng.uniform(1.0, 2.2)
        ts = np.linspace(0.0, 1.0, 11)
        wob = rng.uniform(-0.6, 0.6)
        limb = np.array([out * (0.4 + reach * t) + side * wob * math.sin(math.pi * t)
                         + UP * (y0 + rise * (1 - (1 - t) ** 2)) for t in ts])  # fmt: skip
        b.tube(BARK, limb, np.linspace(0.6, 0.14, len(ts)), 9, v_scale=0.4)

        def at(t: float, limb: F = limb) -> F:
            i = t * (len(limb) - 1)
            j = min(int(i), len(limb) - 2)
            p: F = limb[j] + (limb[j + 1] - limb[j]) * (i - j)
            return p

        ends = [limb[-1]]
        for _ in range(3):  # secondary limbs, out and up into the crown
            t = rng.uniform(0.3, 0.85)
            p = at(t)
            d = out * rng.uniform(0.4, 0.9) + side * rng.choice([-1.0, 1.0]) * rng.uniform(0.6, 1)
            d = d / vm.norm(d)
            ln = rng.uniform(3.0, 5.5)
            end = p + d * ln + UP * rng.uniform(1.0, 2.2)
            br = np.array(
                [p + (end - p) * s + UP * 0.6 * s * (1 - s) for s in np.linspace(0, 1, 5)]
            )
            b.tube(BARK, br, np.linspace(0.22, 0.06, 5), 6, v_scale=0.5)
            ends.append(end)
            if rng.uniform() < 0.6:  # a thin root from the secondary limb
                q = p + (end - p) * rng.uniform(0.3, 0.7)
                _drop_root(b, q, rng.uniform(0.035, 0.06), rng)
        if k in thick_on:  # a trunk-like pillar root
            p = at(rng.uniform(0.38, 0.62))
            _drop_root(b, p, rng.uniform(0.28, 0.42), rng, flare=1.5, sides=10)
        for _ in range(int(rng.integers(4, 7))):  # thin prop roots, some still free
            p = at(rng.uniform(0.2, 0.97)) + side * rng.uniform(-0.1, 0.1)
            free = rng.uniform() < 0.25
            end_y = rng.uniform(1.5, max(2.0, p[1] - 1.5)) if free else 0.0
            _drop_root(b, p, rng.uniform(0.04, 0.1), rng, end_y=end_y, flare=1.3)
        for t in (0.45, 0.75):  # foliage along the limb, under the dome
            e = at(t)
            r = float(np.hypot(e[0], e[2]))
            w = rng.uniform(3.2, 4.2)
            radii = (w, rng.uniform(1.6, 2.2), rng.uniform(3.2, 4.2))
            lobe(b, np.array([e[0], dome(r) - 1.6 - t, e[2]]), radii, 9, 5)
        for e in ends:  # foliage over the limb tips
            r = min(float(np.hypot(e[0], e[2])), crown_r - 1.5)
            c = e * (r / max(float(np.hypot(e[0], e[2])), 1e-6))
            w = rng.uniform(2.8, 3.8)
            radii = (w, rng.uniform(1.4, 2.0), rng.uniform(2.8, 3.8))
            lobe(b, np.array([c[0], dome(r) - 1.4, c[2]]), radii, 9, 5)
    # the dome itself: rings of lobes following the crown surface
    for rad, n in ((0.0, 1), (4.5, 6), (8.5, 10), (12.0, 13)):
        for j in range(n):
            az = 2 * math.pi * j / n + rng.uniform(-0.2, 0.2)
            c = _out(az) * rad * rng.uniform(0.9, 1.1)
            r = float(np.hypot(c[0], c[2]))
            w = 5.5 if rad == 0.0 else rng.uniform(3.0, 4.0)
            lobe(b, np.array([c[0], dome(r) - 1.7, c[2]]), (w, rng.uniform(1.7, 2.3), w), 9, 5)
    return b.model("banyan", f"three_dgeo_tiles.vegetation.root_models.banyan(seed={seed})")


def mangrove(seed: int = 92) -> Model:
    """*Rhizophora mangle* / *R. mucronata*: a slender trunk, narrowest at the foot, held
    up by 14 stilt roots that arch out from 0.6-2.4 m up the trunk and down into the mud
    1.5-3.8 m away (some forking once), a few thin drop roots from the lower branches,
    and a rounded, dense crown about 7.5 m across on a tree about 8 m tall."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = 4.3
    ts = np.linspace(0.0, 1.0, 10)
    lean = _out(rng.uniform(0, 2 * math.pi)) * 0.08
    path = np.array([lean * h * t * t + UP * h * t for t in ts])
    ys = path[:, 1]
    # stilt-rooted trunks taper downward below the root cage
    radii = np.where(ys < 1.8, 0.1 + 0.11 * np.clip(ys / 1.8, 0, 1), 0.21 - 0.05 * (ys - 1.8) / h)
    b.tube(BARK, path, radii, 10, v_scale=0.5)

    n = 14
    for k in range(n):
        az = k * 2.399963 + rng.uniform(-0.15, 0.15)
        out = _out(az)
        h0 = 0.6 + 1.8 * (k / (n - 1)) ** 0.8 + rng.uniform(-0.15, 0.15)
        reach = 1.0 + 1.05 * h0 + rng.uniform(-0.2, 0.4)
        p0 = lean * h0 * h0 / h + UP * h0 + out * 0.15
        land = out * reach
        side = np.cross(out, UP) * rng.uniform(-0.35, 0.35)  # stilt roots wander a little
        p1 = p0 + out * reach * rng.uniform(0.35, 0.55) + UP * (0.25 + 0.15 * h0) + side
        p2 = land + UP * (0.55 * h0 + 0.3) * rng.uniform(0.8, 1.2) - side * 0.5
        root = _bezier(p0, p1, p2, land, 10)
        r0 = rng.uniform(0.06, 0.085)
        b.tube(BARK, root, np.linspace(r0, r0 * 0.7, 10), 6, v_scale=0.5)
        if rng.uniform() < 0.45:  # a fork from the arch, landing farther out
            q0 = root[4]
            az2 = az + rng.choice([-1.0, 1.0]) * rng.uniform(0.3, 0.6)
            land2 = _out(az2) * (reach + rng.uniform(0.6, 1.2))
            q1 = q0 + (land2 - q0) * 0.4 * np.array([1.0, 0.0, 1.0]) + UP * 0.25
            q2 = land2 + UP * q0[1] * 0.6
            b.tube(BARK, _bezier(q0, q1, q2, land2, 8), np.linspace(r0 * 0.75, r0 * 0.55, 8), 5,
                   v_scale=0.5)  # fmt: skip

    top = path[-1]
    crown_c = top + UP * 0.9
    ends = []
    for k in range(7):  # branches into the crown
        az = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        out = _out(az)
        start = path[int(rng.integers(6, 10))]
        end = crown_c + out * rng.uniform(2.0, 2.9) + UP * rng.uniform(-0.6, 1.2)
        br = np.array(
            [start + (end - start) * s + UP * 0.4 * s * (1 - s) for s in np.linspace(0, 1, 5)]
        )
        b.tube(BARK, br, np.linspace(0.1, 0.035, 5), 6, v_scale=0.5)
        ends.append(end)
        if k % 2 == 0:  # a thin drop root from the lower branch
            q = start + (end - start) * rng.uniform(0.5, 0.8)
            _drop_root(b, q, 0.025, rng, flare=1.2, sides=5)
    # a rounded crown: a shell of lobes on an ellipsoid, plus a core
    rx, ry = 3.4, 2.3
    lobe(b, crown_c, (rx * 0.8, ry * 0.85, rx * 0.8), 12, 7)
    m = 30
    for j in range(m):
        yv = 1 - 2 * (j + 0.5) / m  # Fibonacci sphere, skipping the very bottom
        if yv < -0.75:
            continue
        rr = math.sqrt(1 - yv * yv)
        az = j * 2.399963
        d = np.array([math.cos(az) * rr, yv, math.sin(az) * rr])
        c = crown_c + d * np.array([rx, ry, rx]) * rng.uniform(0.72, 0.85)
        s = rng.uniform(1.1, 1.5)
        lobe(b, c, (s, s * 0.75, s), 9, 6)
    for e in ends:
        lobe(b, e, (rng.uniform(1.0, 1.3), rng.uniform(0.7, 0.9), rng.uniform(1.0, 1.3)), 8, 5)
    return b.model("mangrove", f"three_dgeo_tiles.vegetation.root_models.mangrove(seed={seed})")


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {"banyan": banyan, "mangrove": mangrove}
