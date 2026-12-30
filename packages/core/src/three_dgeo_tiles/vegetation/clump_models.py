# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated clump and jointed plants for the tree library: a clumping bamboo and a
cholla. Each is a :class:`instancing.Model` in metres, base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``.

- ``bamboo``: a clump (*Bambusa*, *Phyllostachys*) of 26-34 tall, straight, jointed
  culms from a tight base, arching outwards towards the top, with short side branches in
  the upper part carrying sprays of narrow leaves. About 10 m tall.
- ``cholla``: a *Cylindropuntia* (jumping or teddy-bear cholla): a short woody trunk and
  a few arms, each ending in chains of short, swollen, cylindrical joints set end to end
  at angles. About 2.5 m tall.

Materials:

- ``bark_bamboo``: the culms, a smooth green-yellow culm with one node ring per internode
  (``instancing.bark_texture(kind="bamboo")``). It is not in ``instancing.MATERIALS``
  yet: :data:`MATERIALS` and :data:`TEXTURES` here are merged there when the bamboo is
  registered, with a new library version.
- ``leaves_fine`` (alpha-cut leaflets): the bamboo's leaf sprays;
- ``leaves_succulent`` (the saguaro's spiny skin, tinted): the cholla's joints;
- ``bark_mesquite``: the cholla's woody trunk and arms; ``bark`` the bamboo's branches.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]

#: Materials these models add (merged into ``instancing.MATERIALS`` at registration).
MATERIALS: dict[str, dict[str, Any]] = {
    "bark_bamboo": {"texture": "bark_bamboo.png", "alpha": False, "color": [1, 1, 1, 1]},
}
#: Base colour of the bamboo culm texture: green-yellow.
BAMBOO_CULM_RGB = (150, 158, 78)


def _bamboo_texture() -> bytes:
    from three_dgeo_tiles.vegetation.instancing import bark_texture

    return bark_texture(seed=12, base=BAMBOO_CULM_RGB, kind="bamboo")


#: Their textures, by file name (merged into ``instancing.texture_files`` likewise).
TEXTURES: dict[str, Callable[[], bytes]] = {"bark_bamboo.png": _bamboo_texture}


def _frame(d: F) -> tuple[F, F]:
    """Two unit vectors perpendicular to ``d`` and to each other."""
    s = np.cross(d, UP)
    s = _unit(s) if vm.norm(s) > 1e-6 else np.array([1.0, 0.0, 0.0])
    return s, _unit(np.cross(s, d))


def _card(b: Builder, mat: str, p: F, d: F, length: float, width: float, roll: float) -> None:
    """Two crossed quads from ``p`` along ``d`` (a leaf spray), the first turned ``roll``
    radians about ``d`` from the horizontal."""
    s0, n0 = _frame(d)
    quad_uv = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]])  # base at the bottom
    for a in (roll, roll + math.pi / 2):
        s = s0 * math.cos(a) + n0 * math.sin(a)
        n = _unit(np.cross(s, d))
        h = s * width / 2
        quad = np.array([p - h, p + h, p + h + d * length, p - h + d * length])
        b.add(mat, quad, np.tile(n, (4, 1)), quad_uv, np.array([[0, 1, 2], [0, 2, 3]]))


def _culm_path(base: F, out: F, length: float, lean: float, arch: float, n: int) -> F:
    """``n`` + 1 points at equal arc length along a culm leaning ``lean`` radians from
    the vertical at its foot and ``lean + arch`` at its tip (the arch grows with the
    square of the height)."""
    pts = [base]
    step = length / n
    for k in range(n):
        t = (k + 0.5) / n
        th = lean + arch * t * t
        pts.append(pts[-1] + (out * math.sin(th) + UP * math.cos(th)) * step)
    return np.array(pts)


def bamboo(seed: int = 41) -> Model:
    """A clumping bamboo: 26-34 culms from a base 1.4 m across, 6-10.5 m tall (a few young
    ones shorter), 16 internodes each with a node ridge in geometry and texture, leaning
    out more the further from the clump's centre and arching at the top. From the fifth
    node from the top up, each node carries a short branch with leaf sprays along it, and
    the culm tip ends in sprays."""
    rng = np.random.default_rng(seed)
    b = Builder()
    n_culms = int(rng.integers(26, 35))
    n_int = 16
    for c in range(n_culms):
        rad = 0.7 * math.sqrt((c + rng.uniform(0.2, 0.8)) / n_culms)  # spread over the disc
        az = c * 2.399963 + rng.uniform(-0.2, 0.2)
        out = np.array([math.cos(az), 0.0, math.sin(az)])
        base = out * rad
        young = rng.uniform() < 0.15
        length = rng.uniform(3.0, 5.5) if young else rng.uniform(6.0, 10.5)
        lean = 0.02 + 0.14 * rad / 0.7 + rng.uniform(0.0, 0.04)
        arch = rng.uniform(0.15, 0.3) + 0.45 * rad / 0.7  # outer culms arch out more
        r0 = (0.022 if young else 0.032) * rng.uniform(0.85, 1.15)
        nodes = _culm_path(base, out, length, lean, arch, n_int)
        internode = length / n_int
        # each node: a ridge (1.15 r) and, 4 cm up, the culm (r); tapering to the tip
        path, radii = [], []
        for k in range(n_int + 1):
            r = r0 * (1.0 - 0.6 * k / n_int)
            path.append(nodes[k])
            radii.append(r * (1.15 if 0 < k < n_int else 1.0))
            if k < n_int:
                d = _unit(nodes[k + 1] - nodes[k])
                path.append(nodes[k] + d * 0.04)
                radii.append(r)
        b.tube("bark_bamboo", np.array(path), np.array(radii), 6, v_scale=1.0 / internode)
        # branches and leaf sprays from the upper nodes
        side_az = rng.uniform(0, 2 * math.pi)
        first = n_int - (4 if young else 8)
        for k in range(first, n_int):
            p = nodes[k]
            side_az += math.pi + rng.uniform(-0.6, 0.6)  # alternate sides
            horiz = np.array([math.cos(side_az), 0.0, math.sin(side_az)])
            horiz = _unit(horiz + out * 0.8)  # the clump's leaves face outwards
            el = rng.uniform(0.1, 0.5)
            d = _unit(horiz * math.cos(el) + UP * math.sin(el))
            bl = rng.uniform(0.35, 0.8) * (1.0 - 0.4 * (k - first) / (n_int - first))
            tip = p + d * bl - UP * 0.1 * bl
            b.tube("bark", np.array([p, (p + tip) / 2 + UP * 0.05, tip]),
                   np.array([r0 * 0.35, r0 * 0.25, r0 * 0.15]), 3, v_scale=1.0)  # fmt: skip
            for f in (0.5, 1.0):  # hanging sprays along the branch
                q = p + (tip - p) * f
                sd = _unit(horiz * 0.8 - UP * rng.uniform(0.6, 1.4))
                _card(b, "leaves_fine", q, sd, rng.uniform(0.45, 0.65), rng.uniform(0.25, 0.35),
                      rng.uniform(0, math.pi))  # fmt: skip
        top, d_top = nodes[-1], _unit(nodes[-1] - nodes[-2])
        for j in range(4):  # the culm tip's sprays, drooping round the arched tip
            sd = _unit(d_top + _unit(rng.normal(0, 1, 3)) * 0.5 - UP * (0.3 + 0.3 * j))
            _card(b, "leaves_fine", top - d_top * 0.15 * j, sd, rng.uniform(0.5, 0.75),
                  rng.uniform(0.25, 0.35), rng.uniform(0, math.pi))  # fmt: skip
    return b.model("bamboo", f"three_dgeo_tiles.vegetation.clump_models.bamboo(seed={seed})")


def _turn(d: F, angle: float, az: float) -> F:
    """``d`` turned ``angle`` radians towards the direction ``az`` round it."""
    s, n = _frame(d)
    w = s * math.cos(az) + n * math.sin(az)
    return _unit(d * math.cos(angle) + w * math.sin(angle))


def _joint(b: Builder, start: F, d: F, length: float, r: float, tip: bool) -> F:
    """A cholla joint: a tube from ``start`` along ``d``, swollen in the middle, pinched
    at its ends (a rounded point if ``tip``), with 7 low tubercle ribs. Returns its end."""
    ss = np.linspace(0.0, 1.0, 6)
    path = np.array([start + d * length * s for s in ss])
    prof = 0.6 + 0.4 * np.sin(math.pi * (0.1 + 0.8 * ss))
    if tip:  # a blunt, rounded end
        path = np.vstack([path, start + d * (length + r * 0.4)])
        prof = np.r_[prof, 0.08]
    b.tube("leaves_succulent", path, r * prof, 7, ribs=7, rib_depth=0.15, v_scale=2.0)
    end: F = start + d * length
    return end


def _chain(b: Builder, rng: np.random.Generator, start: F, d: F, depth: int, r: float) -> None:
    """Joints end to end: each joint's end bears one to three more, bent from it and
    rising, until ``depth`` runs out."""
    leaf = depth <= 0
    length = rng.uniform(0.13, 0.21)
    end = _joint(b, start, d, length, r, leaf)
    if leaf:
        return
    n = int(rng.choice([1, 2, 2, 3]))
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        nd = _turn(d, rng.uniform(0.45, 0.95), az0 + 2 * math.pi * i / n + rng.uniform(-0.4, 0.4))
        nd = _unit(nd + UP * 0.15)  # joints tend upwards
        _chain(b, rng, end - d * 0.02, nd, depth - 1 - int(rng.uniform() < 0.2), r * 0.96)


def _cholla_draw(b: Builder, seed: int) -> list[F]:
    """Draw the cholla into ``b``: a woody trunk 0.6 m tall with three or four short woody
    arms, each ending in a branching chain of three to four generations of cylindrical
    joints (0.16-0.28 m long, about 0.09 m across), forming a dense rounded head. Returns
    where each chain of joints starts (the arms' ends, then the leader's)."""
    rng = np.random.default_rng(seed)
    lean = _unit(rng.normal(0, 1, 3) * np.array([1.0, 0.0, 1.0])) * 0.06
    trunk_top = UP * 0.45 + lean
    b.tube("bark_mesquite", np.array([np.zeros(3), (trunk_top + lean) / 2, trunk_top]),
           np.array([0.075, 0.06, 0.05]), 8, v_scale=1.0)  # fmt: skip
    roots: list[F] = []
    n_arms = int(rng.integers(4, 6))
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n_arms):
        az = az0 + 2 * math.pi * i / n_arms + rng.uniform(-0.4, 0.4)
        out = np.array([math.cos(az), 0.0, math.sin(az)])
        el = rng.uniform(0.5, 1.0)
        d = _unit(out * math.cos(el) + UP * math.sin(el))
        start = trunk_top - UP * rng.uniform(0.0, 0.15)
        arm_end = start + d * rng.uniform(0.25, 0.4)
        b.tube("bark_mesquite", np.array([start, arm_end]), np.array([0.045, 0.035]), 6,
               v_scale=1.0)  # fmt: skip
        roots.append(arm_end - d * 0.02)
        _chain(b, rng, roots[-1], _unit(d + UP * 0.3), int(rng.integers(3, 5)), 0.048)
    # the trunk's own leader
    roots.append(trunk_top - UP * 0.02)
    _chain(b, rng, roots[-1], UP, 3, 0.048)
    return roots


def cholla(seed: int = 42) -> Model:
    """A cholla (``_cholla_draw``)."""
    b = Builder()
    _cholla_draw(b, seed)
    return b.model("cholla", f"three_dgeo_tiles.vegetation.clump_models.cholla(seed={seed})")


class _Paths(Builder):
    """A builder that only keeps each tube's material, path and radii."""

    def __init__(self) -> None:
        super().__init__()
        self.tubes: list[tuple[str, F, F]] = []

    def tube(self, mat: str, path: F, radius: Any, sides: int, ribs: int = 0,
             rib_depth: float = 0.0, v_scale: float = 1.0) -> None:  # fmt: skip
        path = np.asarray(path, dtype=np.float64)
        rad = np.broadcast_to(np.asarray(radius, dtype=np.float64), (len(path),))
        self.tubes.append((mat, path, rad))


def _spread(root: F, tips: list[F], k: int) -> list[F]:
    """Up to ``k`` of ``tips``: the farthest from ``root``, then each the farthest from
    those already taken, so the fan covers the cluster."""
    left = sorted(tips, key=lambda t: -float(vm.norm(t - root)))
    taken = left[:1]
    while left and len(taken) < k:
        nxt = max(left, key=lambda t: min(float(vm.norm(t - q)) for q in taken))
        if any(nxt is q for q in taken):
            break
        taken.append(nxt)
    return taken


def _cholla_twin(seed: int = 42) -> Builder:
    """The cholla seen from mid range, from the same draws as ``cholla``: its trunk and
    woody arms, and from each arm's end (and the leader) two or three thick tubes fanning
    out to the far tips of that arm's joints. An open vase with sky between the arms, as
    the full model is, not a solid ball."""
    rec = _Paths()
    roots = _cholla_draw(rec, seed)
    b = Builder()
    groups: list[list[F]] = []
    for mat, path, rad in rec.tubes:
        if mat == "bark_mesquite":
            b.tube("bark", path, rad, 6 if len(path) > 2 else 5)
        elif any(np.allclose(path[0], r) for r in roots):  # a chain begins
            groups.append([path[-1]])
        else:
            groups[-1].append(path[-1])
    for root, tips in zip(roots, groups, strict=True):
        for tip in _spread(root, tips, 3):
            b.tube("leaves_mid", np.array([root, (root + tip) / 2, tip]),
                   np.array([0.06, 0.09, 0.07]), 5)  # fmt: skip
    return b


#: Mid-range twins drawn here instead of by ``instancing.mid_model``'s general rule.
MID_TWINS: dict[str, Callable[[], Builder]] = {"cholla": _cholla_twin}
#: With the crowns' lift it was 28% brighter than the full model at 150 m; 9% darker without.
MID_LIFTS: dict[str, float] = {"cholla": 0.0}
#: Each model's maker, by name (the registration in ``instancing.GENERATED_MODELS``).
MODELS: dict[str, Callable[[], Model]] = {"bamboo": bamboo, "cholla": cholla}
