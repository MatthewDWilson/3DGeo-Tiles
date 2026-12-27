# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated rosette plants for the tree library (model batch, ADR 0090): one palm
generator with fan, feather and crownshaft variants, and a tree fern. Each is a crown of
leaves on top of a single unbranched trunk, like the tī kōuka's tufts (ADR 0088), with
the leaf detail in alpha-cut textures so the geometry stays lean (1-3 k triangles).

Materials (``instancing.MATERIALS``):

- ``leaves_fan`` (palmate blades), ``leaves_frond`` (pinnate palm fronds) and
  ``leaves_fern`` (bipinnate fern fronds): alpha-cut and tinted by the crown colour;
- ``bark_palm``, ``bark_phoenix``, ``bark_crownshaft`` and ``bark_fern``: trunks;
- ``skirt_cabbage``: the straw-coloured dead leaves of a fan palm's petticoat.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
PALMS = ("fan", "feather", "crownshaft")


def _unit(v: F) -> F:
    n = float(vm.norm(v))
    return v / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])


def ribbon(b: Builder, mat: str, pts: F, width: npt.ArrayLike, keel: float = 0.0) -> None:
    """A leaf as a ribbon along ``pts`` (n x 3), lying across the horizontal (its normal
    near up), ``width`` per point. With ``keel`` (radians), the two halves rise from the
    midrib in a V, as palm and fern leaflets do, so the leaf shows from the side too
    (ADR 0090). UV: u across (0..1, midrib at 0.5), v along (1 at the base, 0 at the
    tip: glTF's v = 0 is the image's top row, and the leaf images have their stem at the
    bottom)."""
    n = len(pts)
    w = np.broadcast_to(np.asarray(width, dtype=np.float64), (n,))
    tang = np.gradient(pts, axis=0)
    ca, sa = math.cos(keel), math.sin(keel)
    pos, nrm, uv = [], [], []
    for k in range(n):
        t = _unit(tang[k])
        side = np.cross(t, UP)
        side = _unit(side) if vm.norm(side) > 1e-6 else np.array([1.0, 0.0, 0.0])
        nn = _unit(np.cross(side, t))
        half = w[k] / 2
        pos += [pts[k] - side * half * ca + nn * half * sa, pts[k],
                pts[k] + side * half * ca + nn * half * sa]  # fmt: skip
        nrm += [_unit(nn * ca + side * sa), nn, _unit(nn * ca - side * sa)]
        v = 1.0 - k / (n - 1)
        uv += [[0.0, v], [0.5, v], [1.0, v]]
    tris = []
    for k in range(n - 1):
        a, c = 3 * k, 3 * k + 3
        for j in range(2):
            tris += [[a + j, a + j + 1, c + j + 1], [a + j, c + j + 1, c + j]]
    b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def arch(base: F, d: F, length: float, sag: float, n: int = 7) -> F:
    """Points along a leaf leaving ``base`` in direction ``d``, bending down under its
    weight (``sag`` metres at the tip, growing with the square of the distance)."""
    return np.array([base + d * length * t - UP * sag * t * t for t in np.linspace(0, 1, n)])


def fan_blade(b: Builder, c: F, fwd: F, radius: float, rng: np.random.Generator) -> None:
    """A palmate blade: a 160° sector of ``radius`` around ``fwd`` from its centre ``c``,
    cupped and drooping toward the rim. UV: the centre at (0.5, 1), the image's bottom,
    where the fan image's ribs meet; the rim towards v = 0."""
    side = np.cross(fwd, UP)
    side = _unit(side) if vm.norm(side) > 1e-6 else np.array([1.0, 0.0, 0.0])
    nn = _unit(np.cross(side, fwd))
    na, nr = 9, 3
    half = math.radians(80)
    droop = rng.uniform(0.15, 0.3) * radius
    pos, nrm, uv = [c.copy()], [nn], [[0.5, 1.0]]
    for i in range(1, nr + 1):
        r = i / nr
        for j in range(na):
            a = -half + 2 * half * j / (na - 1)
            p = c + radius * r * (math.cos(a) * fwd + math.sin(a) * side) - nn * droop * r * r
            pos.append(p)
            nrm.append(nn)
            uv.append([0.5 + 0.5 * r * math.sin(a), 1.0 - r * math.cos(a)])  # planar, as drawn
    tris = [[0, 1 + j, 2 + j] for j in range(na - 1)]
    for i in range(nr - 1):
        r0, r1 = 1 + i * na, 1 + (i + 1) * na
        for j in range(na - 1):
            tris += [[r0 + j, r1 + j, r1 + j + 1], [r0 + j, r1 + j + 1, r0 + j + 1]]
    b.add("leaves_fan", np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def _directions(rng: np.random.Generator, n: int, el_top: float, el_low: float) -> list[F]:
    """``n`` leaf directions spread round the crown (golden angle), elevation from
    ``el_top`` for the youngest (inner) leaves down to ``el_low`` for the oldest."""
    out = []
    for k in range(n):
        az = k * 2.399963 + rng.uniform(-0.15, 0.15)
        el = math.radians(el_top + (el_low - el_top) * k / max(n - 1, 1) + rng.uniform(-6, 6))
        out.append(
            np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)])
        )
    return out


def _trunk(b: Builder, mat: str, height: float, r_base: float, r_top: float, lean: F) -> F:
    """A gently curving trunk; returns its top."""
    ts = np.linspace(0.0, 1.0, 10)
    path = np.array([lean * height * t * t + UP * height * t for t in ts])
    radii = r_top + (r_base - r_top) * (1 - ts) ** 2  # flared at the foot
    b.tube(mat, path, radii, 10, v_scale=0.5)
    top: F = path[-1]
    return top


def palm(kind: str = "fan", seed: int = 21) -> Model:
    """A palm (ADR 0090), by ``kind``:

    - ``fan``: *Washingtonia*. A slender trunk with a straw petticoat of dead leaves under
      a round head of 26 palmate blades on long stalks.
    - ``feather``: *Phoenix* (Canary Island and date palms). A thick trunk under a dense
      crown of 40 long, arching pinnate fronds.
    - ``crownshaft``: king and royal palms (*Archontophoenix*, *Roystonea*). A smooth
      grey trunk, a green crownshaft, and 11 strongly arching fronds.
    """
    if kind not in PALMS:
        raise ValueError(f"unknown palm kind {kind!r}")
    rng = np.random.default_rng(seed)
    b = Builder()
    az = rng.uniform(0, 2 * math.pi)
    lean = np.array([math.cos(az), 0.0, math.sin(az)]) * rng.uniform(0.02, 0.06)
    if kind == "fan":
        top = _trunk(b, "bark_palm", 12.5, 0.42, 0.26, lean)
        for k in range(70):  # the petticoat: dead blades hanging against the trunk
            a = 2 * math.pi * k / 70 + rng.uniform(-0.05, 0.05)
            out = np.array([math.cos(a), 0.0, math.sin(a)])
            y0 = rng.uniform(-0.3, 0.0)
            ln = rng.uniform(1.6, 2.6)
            p = np.array([top + out * (0.3 + 0.1 * t) + UP * (y0 - ln * t) for t in (0, 0.5, 1)])
            ribbon(b, "skirt_cabbage", p, np.array([0.35, 0.3, 0.2]))
        for d in _directions(rng, 26, 70.0, -25.0):
            stalk = arch(top, d, 1.5, 0.15, 4)
            b.tube("bark_palm", stalk, 0.035, 4)
            fwd = _unit(stalk[-1] - stalk[-2])
            fan_blade(b, stalk[-1], fwd, rng.uniform(0.85, 1.05), rng)
    elif kind == "feather":
        top = _trunk(b, "bark_phoenix", 9.0, 0.55, 0.45, lean)
        b.tube("bark_phoenix", np.array([top - UP * 0.4, top + UP * 0.5]),
               np.array([0.5, 0.6]), 10, v_scale=0.5)  # fmt: skip
        top = top + UP * 0.45
        for d in _directions(rng, 40, 75.0, -30.0):
            ln = rng.uniform(4.2, 5.2)
            sag = ln * (0.25 + 0.25 * (1 - d[1]))
            pts = arch(top, d, ln, sag)
            ribbon(b, "leaves_frond", pts, np.linspace(0.6, 0.25, len(pts)) * ln / 4.5, keel=0.6)
    else:
        top = _trunk(b, "bark_palm", 11.0, 0.3, 0.2, lean)
        shaft = np.array([top + UP * t for t in np.linspace(0.0, 1.6, 5)])
        b.tube("bark_crownshaft", shaft, np.array([0.22, 0.25, 0.25, 0.22, 0.16]), 10)
        top = shaft[-1]
        for d in _directions(rng, 11, 70.0, 5.0):
            ln = rng.uniform(3.0, 3.6)
            pts = arch(top, d, ln, ln * 0.6, 9)
            ribbon(b, "leaves_frond", pts, np.linspace(0.9, 0.3, len(pts)), keel=0.6)
    source = f"three_dgeo_tiles.vegetation.rosette_models.palm({kind!r}, seed={seed})"
    return b.model(f"{kind}_palm", source)


def tree_fern(seed: int = 22) -> Model:
    """Tree fern (ponga, mamaku, *Dicksonia*; ADR 0090): a fibrous brown trunk under a
    flat, spreading rosette of 20 arching, finely divided fronds."""
    rng = np.random.default_rng(seed)
    b = Builder()
    az = rng.uniform(0, 2 * math.pi)
    lean = np.array([math.cos(az), 0.0, math.sin(az)]) * rng.uniform(0.03, 0.08)
    top = _trunk(b, "bark_fern", 4.0, 0.22, 0.16, lean)
    for d in _directions(rng, 20, 45.0, -10.0):
        ln = rng.uniform(2.4, 3.0)
        pts = arch(top, d, ln, ln * 0.35, 8)
        ribbon(b, "leaves_fern", pts, np.linspace(0.45, 0.9, len(pts)) * np.r_[
            np.linspace(1.0, 1.0, len(pts) - 2), [0.6, 0.15]], keel=0.35)  # fmt: skip
    return b.model(
        "tree_fern", f"three_dgeo_tiles.vegetation.rosette_models.tree_fern(seed={seed})"
    )
