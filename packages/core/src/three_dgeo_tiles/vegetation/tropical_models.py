# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated tropical trees for the tree library (group D): the coconut palm and the
frangipani. Each is a :class:`instancing.Model` in metres, trunk base at the origin, y up;
the library normalises it to ``REF_HEIGHT_M``.

- ``coconut_palm``: *Cocos nucifera*. A slender trunk, swollen at the foot, leaning
  15-25 degrees and bowing back toward the vertical near the top, under a crown of 28
  long pinnate fronds drooping in an arc, with a cluster of coconuts under the crown.
  Unlike the upright ``feather_palm`` (``rosette_models.palm``), the crown stands well
  off the trunk's base.
- ``frangipani``: *Plumeria rubra* and *P. obtusa*. A small tree of thick, blunt,
  succulent limbs that fork again and again like a candelabra, with rosettes of large
  oblong leaves only at the branch tips: an open crown about as wide as it is tall.

Materials (``instancing.MATERIALS``; no new texture kinds):

- coconut: ``bark_palm`` (the ringed trunk), ``leaves_frond`` (pinnate fronds, alpha-cut
  and tinted by the crown colour), ``bark_crownshaft`` (green coconuts);
- frangipani: ``bark`` (grey limbs), ``leaves_strap`` (each leaf a tapered strip of the
  plain strap texture, so its outline comes from the geometry).

Bark surfaces are built with ``Builder.tube`` only, so their winding matches the other
models' one-sided bark.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _directions, _unit, arch, ribbon

if TYPE_CHECKING:
    from collections.abc import Callable

    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]


def _ball(b: Builder, mat: str, centre: F, radius: float, sides: int = 7, rings: int = 5) -> None:
    """A small sphere as a closed tube (pole to pole), so it winds like the bark."""
    phi = np.linspace(0.0, math.pi, rings + 1)
    path = np.array([centre - UP * radius * math.cos(p) for p in phi])
    radii = np.maximum(radius * np.sin(phi), radius * 0.05)
    b.tube(mat, path, radii, sides)


def _perpendicular(d: F) -> tuple[F, F]:
    """Two unit vectors perpendicular to ``d`` and to each other."""
    a = np.cross(d, UP if abs(d[1]) < 0.9 else np.array([1.0, 0.0, 0.0]))
    a = _unit(a)
    return a, _unit(np.cross(d, a))


def coconut_palm(seed: int = 91) -> Model:
    """Coconut palm (*Cocos nucifera*): a 13 m trunk leaning about 20 degrees at the foot
    and curving back toward the vertical, swollen at the base; 28 long fronds drooping
    in an arc from the top; nine coconuts under the crown."""
    rng = np.random.default_rng(seed)
    b = Builder()
    az = rng.uniform(0, 2 * math.pi)
    out = np.array([math.cos(az), 0.0, math.sin(az)])
    side = np.cross(out, UP)
    length = 13.0
    tilt0 = math.radians(rng.uniform(20.0, 25.0))  # at the foot
    tilt1 = math.radians(rng.uniform(4.0, 8.0))  # at the top: the trunk bows back up
    wander = rng.uniform(-0.04, 0.04)  # a slight sideways curve
    n = 18
    s = np.linspace(0.0, 1.0, n) ** 1.15  # rings a little closer near the foot
    path = [np.zeros(3)]
    for k in range(1, n):
        sm = 0.5 * (s[k] + s[k - 1])
        tilt = tilt0 + (tilt1 - tilt0) * sm
        d = UP * math.cos(tilt) + out * math.sin(tilt) + side * wander * math.sin(math.pi * sm)
        path.append(path[-1] + _unit(d) * length * (s[k] - s[k - 1]))
    trunk = np.array(path)
    radii = 0.15 + 0.06 * (1 - s) + 0.16 * np.exp(-s * 14.0)  # the swollen foot
    b.tube("bark_palm", trunk, radii, 10, v_scale=0.5)
    top: F = trunk[-1]
    head = _unit(trunk[-1] - trunk[-2])
    # the crown's base: the clasping frond bases, a little thicker than the trunk
    b.tube("bark_palm", np.array([top - head * 0.1, top + UP * 0.35, top + UP * 0.75]),
           np.array([0.17, 0.24, 0.12]), 10, v_scale=0.5)  # fmt: skip
    hub = top + UP * 0.55
    for d in _directions(rng, 28, 55.0, -18.0):
        ln = rng.uniform(5.5, 6.5)
        sag = ln * (0.32 + 0.3 * (1 - d[1]))  # older, lower fronds hang further
        pts = arch(hub, d, ln, sag, 12)
        ribbon(b, "leaves_frond", pts, np.linspace(2.0, 0.7, len(pts)) * ln / 5.5, keel=0.6)
    for k in range(9):  # the nut cluster, tucked under the frond bases
        a = 2 * math.pi * k / 9 + rng.uniform(-0.25, 0.25)
        r = rng.uniform(0.15, 0.17)
        c = top + np.array([math.cos(a), 0.0, math.sin(a)]) * 0.33 + UP * rng.uniform(0.0, 0.3)
        _ball(b, "bark_crownshaft", c, r)
    return b.model(
        "coconut_palm", f"three_dgeo_tiles.vegetation.tropical_models.coconut_palm(seed={seed})"
    )


def _limb(b: Builder, rng: np.random.Generator, start: F, d: F, length: float, r0: float,
          depth: int, tips: list[F]) -> None:  # fmt: skip
    """A frangipani limb from ``start`` along ``d``, curving up a little; it forks into
    two or three thinner limbs, or, at ``depth`` 0 (or by chance at 1), ends in a blunt
    rounded tip with a rosette of leaves."""
    r1 = r0 * 0.88
    ts = np.linspace(0.0, 1.0, 4)
    bend = _unit(d + UP * 0.2)
    path = [start + (d * (1 - t) + bend * t) * length * t for t in ts]
    radii = list(r0 + (r1 - r0) * ts)
    end = path[-1]
    head = _unit(path[-1] - path[-2])
    if depth == 0 or (depth == 1 and rng.uniform() < 0.3):  # some stop a fork early
        # the blunt tip: a hemisphere on the end of the tube
        for j in (1, 2, 3):
            a = math.pi / 2 * j / 3
            path.append(end + head * r1 * math.sin(a))
            radii.append(max(r1 * math.cos(a), r1 * 0.05))
        b.tube("bark", np.array(path), np.array(radii), 6, v_scale=0.5)
        _rosette(b, rng, end + head * r1 * 0.6, head)
        tips.append(end)
        return
    b.tube("bark", np.array(path), np.array(radii), 6, v_scale=0.5)
    n = 3 if rng.uniform() < 0.25 else 2
    u, v = _perpendicular(head)
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n):
        az = az0 + 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        spread = math.radians(rng.uniform(30.0, 48.0))
        cd = head * math.cos(spread) + (u * math.cos(az) + v * math.sin(az)) * math.sin(spread)
        cd = _unit(cd + UP * 0.12)
        _limb(b, rng, end - head * r1 * 0.5, cd, length * rng.uniform(0.72, 0.85), r1 * 0.82,
              depth - 1, tips)  # fmt: skip


def _rosette(b: Builder, rng: np.random.Generator, tip: F, head: F) -> None:
    """Eleven large oblong leaves radiating from a branch tip, spreading from steeply
    up (the young ones) to just below horizontal."""
    widths = np.array([0.03, 0.13, 0.15, 0.11, 0.0])
    for d in _directions(rng, 11, 72.0, -10.0):
        d = _unit(d + head * 0.25)
        ln = rng.uniform(0.55, 0.7)
        pts = arch(tip, d, ln, ln * rng.uniform(0.1, 0.22), len(widths))
        ribbon(b, "leaves_strap", pts, widths * ln / 0.5, keel=0.25)


def _frangipani(seed: int) -> tuple[Model, F]:
    """The frangipani model and its branch tips (k x 3, in the model's normalised
    frame), for the tests."""
    rng = np.random.default_rng(seed)
    b = Builder()
    tips: list[F] = []
    lean = _unit(UP + np.array([rng.uniform(-0.08, 0.08), 0.0, rng.uniform(-0.08, 0.08)]))
    trunk_h = 1.3
    ts = np.linspace(0.0, 1.0, 5)
    trunk = np.array([lean * trunk_h * t for t in ts])
    b.tube("bark", trunk, 0.17 + 0.07 * (1 - ts) ** 3, 8, v_scale=0.5)
    top = trunk[-1]
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(3):  # the first fork: three limbs out and up
        az = az0 + 2 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
        el = math.radians(rng.uniform(40.0, 55.0))
        d = np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)])
        _limb(b, rng, top - lean * 0.1, d, rng.uniform(1.1, 1.3), 0.14, 3, tips)
    m = b.model(
        "frangipani", f"three_dgeo_tiles.vegetation.tropical_models.frangipani(seed={seed})"
    )
    raw = np.concatenate([np.concatenate(p[0]) for p in b.parts.values()])
    y0, y1 = float(raw[:, 1].min()), float(raw[:, 1].max())
    from three_dgeo_tiles.vegetation.instancing import REF_HEIGHT_M

    t = np.array(tips) - np.array([0.0, y0, 0.0])
    return m, t * (REF_HEIGHT_M / (y1 - y0))


def frangipani(seed: int = 92) -> Model:
    """Frangipani (*Plumeria*): a short trunk forking into three fat limbs, each forking
    two or three more times into blunt, rounded tips, every tip carrying a rosette of eleven
    large leaves; the crown is open inside and about as wide as tall."""
    return _frangipani(seed)[0]


MODELS: dict[str, Callable[[], Model]] = {
    "coconut_palm": coconut_palm,
    "frangipani": frangipani,
}
