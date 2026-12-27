# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated African icons for the tree library: the quiver tree and the sausage tree,
drawn after the M12 agent's sourced form report (``Forms_iconic/africa.md``, 25 Dec 2026;
sources there: SANBI PlantZAfrica (Voigt 2002, Joffe 2003), PROTA (Grace & Davis 2002),
*Flora of Zimbabwe*, Jack et al. 2014, Namah et al. 2019 and, marked secondary, LLIFLE, as
that report gives them). Each generator draws its tree's numbers per seed, uniformly
within the report's proposed value ± range (clipped to its range where it gives one).

- ``quiver_tree``: *Aloidendron dichotomum*, the mature adult:
  - 4.5 ± 1 m tall (3-7 m; Jack 2014 "generally 3-5.5", SANBI "approximately 7
    metres"), a canopy 3 ± 0.7 m across (Jack 2014: 2-3.5 m);
  - a strongly tapered conical trunk, 60 ± 15 cm across at the base (Jack 2014: mean
    basal circumference 197 cm), forking first at 45-55% of the height (LLIFLE
    "about halfway up the trunk", secondary), 0.45-0.55 x the base's diameter there (the
    report's judgement);
  - strict binary (dichotomous) forks above it (SANBI; the name), each fork's two arms at
    25-40 degrees from the parent's axis and 0.7 x its thickness (judgements), each
    fork's plane turned 70-110 degrees from the last (a judgement), with ten fork nodes
    in all, three to four levels deep. Jack 2014 counts 6-10 dichotomous nodes and more
    than 10 rosettes on mature adults; in a strict binary tree the rosettes are the
    nodes plus one, so only ten nodes give both (eleven rosettes); the report's "3-4
    levels deep" agrees. Which arms fork again varies per seed;
  - the tips end flush on a rounded crown surface (the report), each with a rosette of
    15-25 stiff, erect-spreading, blue-green leaves 25 ± 5 cm long (LLIFLE, secondary;
    the count a judgement) about 0.5 m across (judgement), the leaves drawn as thin,
    tapering three-sided blades (succulent leaves are thick). The trunk's golden scales
    and the pale branches are a texture matter. The yellow winter candles are left out.
- ``kigelia_sausage``: *Kigelia africana*:
  - 13 ± 4 m tall (8-20 m; PROTA "up to 25(-35) m", SANBI "18 m high, 20 m wide"), a
    dense, broad dome 15 ± 4 m across (SANBI's example; crown about 1.1 x the height);
  - a short, squat trunk (SANBI), "widely and low branching" (PROTA): DBH 40 ± 12 cm
    (at most 60 cm, PROTA; the typical value unsourced), clear for 2-4 m (unsourced);
  - 3-5 heavy limbs spreading at 45-70 degrees from vertical (unsourced), forking to
    clumps of foliage that fill the dome down to its lower edge;
  - the hanging fruit: 60 ± 40 a tree (20-100; the report's estimate from Namah 2019,
    whose maximum is 225), each 45 ± 12 cm long and 10 ± 2 cm thick (the typical values
    the report's estimate; PROTA's maximum is 100 x 18 cm), hanging vertically on a
    cord-like stalk 1.0 ± 0.5 m long (PROTA "peduncle up to 100 cm long"), one fruit a
    stalk (FZim), from the outer and lower branches of the crown (the report). The
    fruits and their stalks are their own part, ``pods_kigelia``, grey-brown ("grey-brown
    when mature", PROTA; the tint a judgement). They are drawn all year: the name is not
    ``fruit_*``, which would make them a seasonal fruit node (§5.4 amendment, 0.118.0);
    moving them there with a December-June window (SANBI) is a later step.
  The maroon flowers on long cords are left out.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for the wood, ``leaves_succulent`` for the quiver tree's rosettes (the closed, opaque
succulent surface the cholla uses, tinted), ``leaves_broadleaf`` for the sausage tree's
foliage, and the new ``pods_kigelia`` (:data:`MATERIALS`: the bark texture, tinted). No
new textures.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import bark_fallback, draw, out, raw_top, renamed
from three_dgeo_tiles.vegetation.nzforest_models import cap_crown
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
ROSETTE = "leaves_succulent"
FRUIT = "pods_kigelia"

#: Materials these models add (merged into ``instancing.MATERIALS`` at registration): the
#: sausage tree's fruit, the generic bark texture tinted grey-brown (as ``skirt_cabbage``
#: tints the strap texture; the tree library has no untextured materials).
MATERIALS: dict[str, dict[str, Any]] = {
    FRUIT: {"texture": "bark.png", "alpha": False, "color": [0.85, 0.8, 0.66, 1.0]},
    # the quiver tree's own bark (the M12 agent's photo texture, 26 Dec 2026): golden,
    # papery sheets
    "bark_aloidendron": {"texture": "bark_aloidendron.png", "alpha": False, "color": [1, 1, 1, 1]},
}
TEXTURES: dict[str, Callable[[], bytes]] = {
    "bark_aloidendron.png": bark_fallback((196, 170, 120), 33),  # pale gold
}


def _rotate(v: F, axis: F, angle: float) -> F:
    """``v`` turned ``angle`` radians about the unit ``axis`` (Rodrigues)."""
    c, s = math.cos(angle), math.sin(angle)
    r: F = v * c + np.cross(axis, v) * s + axis * vm.dot(axis, v) * (1 - c)
    return r


# --- quiver tree -------------------------------------------------------------------------


def _leaf_blade(b: Builder, base: F, d: F, length: float, width: float, sag: float) -> None:
    """A stiff succulent leaf from ``base`` along ``d``: a three-sided blade tapering to
    a point, bending down ``sag`` of its length at the tip."""
    ts = np.linspace(0.0, 1.0, 4)
    path = np.array([base + d * length * t - UP * sag * length * t * t for t in ts])
    b.tube(ROSETTE, path, width / 2 * (1.0 - ts) ** 0.8 + 0.002, 3, v_scale=1.0)


def _rosette(b: Builder, rng: np.random.Generator, tip: F, head: F, n: int, length: float) -> None:
    """A rosette of ``n`` leaves from a branch tip, spreading from erect (the inner ones)
    to near horizontal round the branch's heading ``head``."""
    side = _unit(np.cross(head, UP) + np.array([1e-6, 0.0, 0.0]))
    other = _unit(np.cross(head, side))
    for k in range(n):
        az = k * 2.399963 + rng.uniform(-0.2, 0.2)
        f = k / max(n - 1, 1)
        el = math.radians(75.0 - 70.0 * f + rng.uniform(-6.0, 6.0))  # from head out
        around = side * math.cos(az) + other * math.sin(az)
        d = _unit(head * math.sin(el) + around * math.cos(el) + UP * 0.25)
        ln = length * rng.uniform(0.85, 1.1)
        _leaf_blade(b, tip - head * 0.04, d, ln, 0.05, rng.uniform(0.05, 0.15) * f)


def _hit(p: F, d: F, c: F, rad: tuple[float, float]) -> float:
    """How far from ``p`` (inside) along the unit ``d`` the ellipsoid about ``c`` with
    horizontal radius ``rad[0]`` and vertical ``rad[1]`` is."""
    s = np.array([1.0 / rad[0], 1.0 / rad[1], 1.0 / rad[0]])
    q, e = (p - c) * s, d * s
    a, bq, cc = vm.dot(e, e), 2 * vm.dot(q, e), vm.dot(q, q) - 1.0
    return float((-bq + math.sqrt(max(bq * bq - 4 * a * cc, 0.0))) / (2 * a))


def _quiver(seed: int) -> tuple[Model, dict[str, float]]:
    """The quiver tree and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 4.5, 1.0, 3.0, 7.0)
    canopy_r = draw(rng, 3.0, 0.7) / 2
    r0 = draw(rng, 0.6, 0.15) / 2
    fork_y = h * rng.uniform(0.45, 0.55)
    r_f = r0 * rng.uniform(0.45, 0.55)
    leaf_len = draw(rng, 0.25, 0.05)
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.05)
    ts = np.linspace(0.0, 1.0, 7)
    trunk = np.array([lean * fork_y * t + UP * fork_y * t for t in ts])
    b.tube(BARK, trunk, r0 + (r_f - r0) * ts**0.6, 12, v_scale=0.5)  # a strongly tapered cone
    # the crown surface: tips end flush on a rounded dome above the first fork
    top_y = h - leaf_len * 0.8
    c = np.array([0.0, fork_y + 0.15 * (top_y - fork_y), 0.0])
    rad = (canopy_r - leaf_len * 0.6, top_y - c[1])
    # which nodes fork: a full tree three levels deep (7 nodes) and three more forks at
    # the fourth level, on arms chosen per seed (10 nodes, 11 rosettes)
    deeper = set(rng.choice(8, size=3, replace=False).tolist())
    nodes, tips, levels = [], [], []

    def arm(p: F, d: F, r: float, level: int, plane: F, path_id: int) -> None:
        forks = level < 3 or (level == 3 and path_id in deeper)
        if forks:
            nodes.append(p)
            levels.append(level)
            turn = math.radians(rng.uniform(70.0, 110.0))
            pl = _unit(_rotate(plane, d, turn)) if level > 0 else plane
            for k, sgn in enumerate((-1.0, 1.0)):
                a = math.radians(rng.uniform(25.0, 40.0))
                cd = _unit(_rotate(d, pl, sgn * a))
                # an arm reaches a share of the way to the crown surface
                ln = _hit(p, cd, c, rad) * (0.42 if level < 2 else 0.55) * rng.uniform(0.85, 1.1)
                q = p + cd * ln
                b.tube(BARK, np.array([p - d * r * 0.5, (p + q) / 2, q]),
                       np.array([r, r * 0.85, r * 0.72]), 7, v_scale=0.5)  # fmt: skip
                arm(q, cd, r * 0.72, level + 1, _unit(np.cross(cd, pl)), 2 * path_id + k)
            return
        # a tip: the last arm runs on to the crown surface and carries a rosette
        ln = _hit(p, d, c, rad)
        q = p + d * ln
        b.tube(BARK, np.array([p - d * r * 0.3, (p + q) / 2, q]),
               np.array([r, r * 0.9, r * 0.8]), 6, v_scale=0.5)  # fmt: skip
        _rosette(b, rng, q, d, int(rng.integers(15, 26)), leaf_len)
        tips.append(q)

    az = rng.uniform(0, 2 * math.pi)
    plane0 = np.array([-math.sin(az), 0.0, math.cos(az)])
    # the trunk's top runs into the first fork
    arm(trunk[-1], _unit(trunk[-1] - trunk[-2]), r_f, 0, plane0, 0)
    m = b.model("quiver_tree", f"three_dgeo_tiles.vegetation.africa_models.quiver(seed={seed})")
    tp = np.array(tips)
    facts = {"top": raw_top(b), "height": h, "canopy_r": canopy_r, "base_d": 2 * r0,
             "fork_y": fork_y, "fork_d": 2 * r_f, "nodes": float(len(nodes)),
             "rosettes": float(len(tips)), "depth": float(max(levels) + 1),
             "tip_spread": float(np.ptp(tp[:, 0]))}  # fmt: skip
    return m, facts


def quiver(seed: int = 331) -> Model:
    """Quiver tree (*Aloidendron dichotomum*): a strongly tapered trunk forking at about
    half its height, then strict binary forks to a rounded crown of blue-green leaf
    rosettes."""
    return renamed(_quiver(seed)[0], {BARK: "bark_aloidendron"})


# --- sausage tree ------------------------------------------------------------------------


def _sausage(b: Builder, top: F, stalk: float, length: float, radius: float) -> None:
    """A fruit hanging from ``top``: a cord-like stalk ``stalk`` long, then the fruit, a
    long capsule ``length`` long and ``radius`` thick, slightly fatter low down."""
    b.tube(FRUIT, np.array([top + UP * 0.02, top - UP * stalk]), np.array([0.012, 0.01]), 3,
           v_scale=0.5)  # fmt: skip
    c = top - UP * (stalk + length / 2)
    lobe(b, c, (radius, length / 2, radius), 6, 5, FRUIT)


def _kigelia(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 13.0, 4.0, 8.0, 20.0)
    crown_r = draw(rng, 15.0, 4.0) * min(1.3, max(0.75, h / 13.0)) / 2
    r = min(0.6, draw(rng, 0.4, 0.12)) / 2
    bole = draw(rng, 3.0, 1.0)
    n_limbs = int(rng.integers(3, 6))
    n_fruit = round(draw(rng, 60.0, 40.0))
    ys = np.linspace(0.0, bole + 0.4, 6)
    b.tube(BARK, np.array([UP * y for y in ys]), r * (1.0 + 0.25 * np.exp(-ys / 0.4)), 12,
           v_scale=0.4)  # fmt: skip
    lobe(b, UP * (bole + 0.4), (r, r * 0.6, r), 8, 3, BARK)
    y_edge = bole + (h - bole) * rng.uniform(0.25, 0.35)

    def dome(rr: float) -> float:  # a dense, broad dome
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.5)

    segs, deps, _ = cap_crown(
        b, rng, UP * bole, n_limbs, (20.0, 45.0), crown_r, dome, r * 0.6, (9, 13),
        (crown_r * 0.2, crown_r * 0.27), 0.6, 3, bare=0.55, layer=(h - y_edge) * 0.4,
        climb=(0.3, 0.5), limb_taper=0.75, taper=0.75,
    )  # fmt: skip
    # the fruit: one a stalk, from points on the outer and lower branches
    cands = []
    for path, _, _ in segs[n_limbs:]:
        for p in path[1:]:
            rr = float(np.hypot(p[0], p[2]))
            if rr > 0.4 * crown_r and p[1] < dome(rr) - 0.5:
                cands.append(p)
    cands.sort(key=lambda p: float(p[1]))
    low = cands[: max(n_fruit * 3, len(cands) // 2)]  # the lower half of them
    pick = rng.choice(len(low), size=min(n_fruit, len(low)), replace=False)
    fruits = []
    for i in sorted(pick.tolist()):
        p = low[i] + out(rng.uniform(0, 2 * math.pi)) * 0.05
        stalk = draw(rng, 1.0, 0.5)
        ln = draw(rng, 0.45, 0.12, 0.25, 0.8)
        rad = draw(rng, 0.10, 0.02) / 2
        _sausage(b, p, stalk, ln, rad)
        fruits.append((float(p[0]), float(p[1]), float(p[2]), stalk, ln, rad))
    m = b.model(
        "kigelia_sausage", f"three_dgeo_tiles.vegetation.africa_models.kigelia(seed={seed})"
    )
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "crown_r": crown_r, "dbh": 2 * r,
                             "bole": bole, "limbs": float(n_limbs), "fruit": float(len(fruits)),
                             "fruits": fruits, "limb_el_min": min(deps),
                             "limb_el_max": max(deps)}  # fmt: skip
    return m, facts


def kigelia(seed: int = 341) -> Model:
    """Sausage tree (*Kigelia africana*): a short, squat, low-branching trunk under a
    dense, broad dome, with long grey-brown fruits hanging on cord-like stalks below
    the outer and lower branches."""
    return _kigelia(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "quiver_tree": quiver,
    "kigelia_sausage": kigelia,
}
