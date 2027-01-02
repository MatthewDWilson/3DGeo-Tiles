# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated Amazon trees for the tree library (first Amazon batch, ADR 0096; the owner on
hub #24, 2026-12-20). Eight forms, after the M12 scan (ter Steege et al. 2013 for what is
common):

- ``canopy_filler`` (4 variants): the closed canopy's round crowns, under 600 triangles
  each, so a 128 m detail tile of 100-120 crowns/ha stays far below its 2 M triangle
  budget (the budget check on hub #24);
- ``brazil_nut`` (alive, dying, dead): *Bertholletia excelsa*, a tall emergent with a long
  clear bole and a flat-topped crown; also the lone tree left standing in pasture;
- ``umbrella_emergent``: *Ceiba*, *Parkia*, *Dinizia*: buttress fins and a wide, flat
  umbrella crown above the canopy;
- palms (``rosette_models`` leaves): single-stemmed feather palms (*Euterpe precatoria*,
  *Oenocarpus bacaba*, *Attalea butyracea*), the stemless babaçu (*Attalea speciosa*), the
  clumping açaí (*Euterpe oleracea*) and buriti (*Mauritia flexuosa*);
- ``cecropia``: a pale trunk with a few up-curving branches, each ending in a rosette of
  large palmate leaves (the candelabra form; no open model exists);
- ``snag`` and ``stump``: dead standing trunks and cut stumps, for clearings and fire.

Crowns are lobes: low-poly ellipsoids in the alpha-cut broadleaf leaf texture, so the
outline reads as foliage while the geometry stays small. Everything is generated here.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import (
    _directions,
    _trunk,
    _unit,
    arch,
    fan_blade,
    ribbon,
)

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
LEAF = "leaves_broadleaf"
BARK = "bark"
FILLER_VARIANTS = 4
BRAZIL_NUT_STATES = ("alive", "dying", "dead")
AMAZON_PALMS = ("euterpe", "oenocarpus", "attalea", "babassu", "acai", "buriti")


#: The size of one repeat of a leaf texture on a foliage lobe (metres; judgement, about
#: an exported tree's leaf card). The lobes once wrapped the texture twice round
#: whatever their size, so a 2 m lobe drew leaves several metres across that read pale
#: and flat in full sun.
LEAF_TILE_M = 1.0


def lobe(b: Builder, centre: F, radii: tuple[float, float, float], nu: int = 8,
         nv: int = 5, mat: str = LEAF) -> None:  # fmt: skip
    """A low-poly ellipsoid of foliage: ``nu`` segments round, ``nv`` rings pole to pole
    (2 nu (nv - 1) triangles). A leaf texture repeats every ``LEAF_TILE_M`` metres over
    the surface, so its leaves keep their size on any lobe; other materials (bark, the
    mid-range crowns) wrap twice round and twice pole to pole."""
    rx, ry, rz = radii
    if mat.startswith("leaves_") and mat != "leaves_mid":
        su = 2 * math.pi * (rx + rz) / 2 / LEAF_TILE_M
        sv = math.pi * ry / LEAF_TILE_M
    else:
        su = sv = 2.0
    pos, nrm, uv = [], [], []
    for i in range(nv + 1):
        th = math.pi * i / nv
        for j in range(nu + 1):
            ph = 2 * math.pi * j / nu
            d = np.array([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)])
            pos.append(centre + d * (rx, ry, rz))
            nrm.append(_unit(d / (rx, ry, rz)))
            uv.append([j / nu * su, i / nv * sv])
    tris = []
    for i in range(nv):
        for j in range(nu):
            a = i * (nu + 1) + j
            c = a + nu + 1
            if i > 0:
                tris.append([a, c, a + 1])
            if i < nv - 1:
                tris.append([a + 1, c, c + 1])
    b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def _branch(b: Builder, start: F, end: F, r0: float, r1: float, sides: int = 5,
            lift: float = 0.0) -> None:  # fmt: skip
    """A branch from ``start`` to ``end``, bowed upward by ``lift`` metres."""
    ts = np.linspace(0.0, 1.0, 4)
    path = np.array([start + (end - start) * t + UP * lift * 4 * t * (1 - t) for t in ts])
    b.tube(BARK, path, np.linspace(r0, r1, len(ts)), sides, v_scale=0.5)


def _lean(rng: np.random.Generator, lo: float, hi: float) -> F:
    az = rng.uniform(0, 2 * math.pi)
    return np.array([math.cos(az), 0.0, math.sin(az)]) * rng.uniform(lo, hi)


def canopy_filler(variant: int = 0, seed: int = 31) -> Model:
    """A closed-canopy crown (ADR 0096), one of ``FILLER_VARIANTS`` shapes: 0 round,
    1 broad and flat, 2 tall, 3 irregular (two-tiered). Under 600 triangles."""
    if not 0 <= variant < FILLER_VARIANTS:
        raise ValueError(f"canopy_filler variant {variant} out of range")
    rng = np.random.default_rng(seed + variant)
    b = Builder()
    h = 20.0
    top = _trunk(b, BARK, h * 0.45, 0.32, 0.2, _lean(rng, 0.0, 0.04))
    # (number of lobes, crown half-width, crown half-height, centre height above the trunk)
    n, w, hh, up = ((6, 5.0, 4.2, 3.2), (6, 6.5, 3.2, 2.4), (5, 3.8, 5.4, 4.4),
                    (6, 5.2, 4.0, 3.2))[variant]  # fmt: skip
    centre = top + UP * up
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        off = np.array([math.cos(a), 0.0, math.sin(a)]) * w * rng.uniform(0.35, 0.55)
        dy = rng.uniform(-0.4, 0.4) * hh
        if variant == 3 and k % 2:
            dy -= hh * 0.7  # a lower tier
        r = w * rng.uniform(0.5, 0.65)
        lobe(b, centre + off + UP * dy, (r, hh * rng.uniform(0.7, 0.9), r), 7, 4)
    lobe(b, centre + UP * hh * 0.25, (w * 0.65, hh * 0.85, w * 0.65), 8, 5)
    for k in range(3):
        a = 2 * math.pi * k / 3 + rng.uniform(-0.4, 0.4)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        _branch(b, top - UP * 1.0, centre + out * w * 0.45, 0.16, 0.06, 4, lift=0.5)
    return b.model(
        f"canopy_filler_{variant}",
        f"three_dgeo_tiles.vegetation.amazon_models.canopy_filler({variant}, seed={seed})",
    )


def brazil_nut(state: str = "alive", seed: int = 41) -> Model:
    """*Bertholletia excelsa* (ADR 0096): a straight, clear bole to about 0.7 of the
    height, then a few thick limbs under a flat-topped, spreading crown. ``dying`` keeps
    half the foliage, ``dead`` none (bare limbs, for burnt and isolated trees)."""
    if state not in BRAZIL_NUT_STATES:
        raise ValueError(f"unknown brazil_nut state {state!r}")
    rng = np.random.default_rng(seed)
    b = Builder()
    h = 45.0
    top = _trunk(b, BARK, h * 0.72, 1.1, 0.6, _lean(rng, 0.0, 0.02))
    crown_y = top + UP * 5.0
    limbs = 6
    keep = {"alive": 1.0, "dying": 0.5, "dead": 0.0}[state]
    for k in range(limbs):
        a = 2 * math.pi * k / limbs + rng.uniform(-0.25, 0.25)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        end = crown_y + out * rng.uniform(7.0, 10.0) + UP * rng.uniform(-1.0, 1.5)
        _branch(b, top - UP * 0.8, end, 0.45, 0.18, 6, lift=1.5)
        for _ in range(2):  # secondary limbs
            a2 = a + rng.uniform(-0.6, 0.6)
            out2 = np.array([math.cos(a2), 0.0, math.sin(a2)])
            _branch(b, end, end + out2 * rng.uniform(3, 5) + UP * rng.uniform(1, 3), 0.18, 0.06, 4)
        if rng.uniform() < keep:
            lobe(b, end + UP * 2.0, (rng.uniform(4.5, 6.0), rng.uniform(2.2, 3.0),
                                      rng.uniform(4.5, 6.0)), 9, 5)  # fmt: skip
    if keep:
        lobe(b, crown_y + UP * 2.5, (7.0 * keep + 3.0, 3.0, 7.0 * keep + 3.0), 10, 5)
    return b.model(
        f"brazil_nut_{state}",
        f"three_dgeo_tiles.vegetation.amazon_models.brazil_nut({state!r}, seed={seed})",
    )


def _buttress(b: Builder, base: F, r: float, height: float, n: int,
              rng: np.random.Generator) -> None:  # fmt: skip
    """``n`` plank buttresses: thin fins from the trunk out over the ground, each a
    two-sided triangle fan from the trunk at ``height`` to ``r`` out at the foot."""
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        side = np.cross(out, UP)
        reach = r * rng.uniform(0.8, 1.2)
        pts = [base + UP * height, base, base + out * reach,
               base + out * reach * 0.45 + UP * height * 0.35]  # fmt: skip
        pos = np.array(pts)
        tris = np.array([[0, 1, 3], [1, 2, 3]])
        # the normal opposes the builder-frame winding, as ``Builder.tube`` does (bark is
        # one-sided, and the library's axes mirror the winding), so the lit face shows
        face = _unit(np.cross(pos[1] - pos[0], pos[3] - pos[0]))
        if vm.dot(face, side) > 0:
            side = -side
        nrm = np.array([side] * 4)
        uv = np.array([[0.0, height], [0.0, 0.0], [reach, 0.0], [reach * 0.45, height * 0.35]])
        uv = uv * 0.25
        b.add(BARK, pos, nrm, uv, tris)
        b.add(BARK, pos, -nrm, uv, tris[:, ::-1])  # the other face (bark is one-sided)


def umbrella_emergent(buttress: bool = True, seed: int = 51) -> Model:
    """*Ceiba pentandra*, *Parkia*, *Dinizia excelsa* (ADR 0096): plank buttresses, a
    tall bole, and a very wide, flat umbrella crown held above the canopy on near-
    horizontal limbs."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = 50.0
    if buttress:
        _buttress(b, np.zeros(3), 4.5, 5.0, 6, rng)
    top = _trunk(b, BARK, h * 0.78, 1.3, 0.7, _lean(rng, 0.0, 0.015))
    limbs = 7
    ends = []
    for k in range(limbs):
        a = 2 * math.pi * k / limbs + rng.uniform(-0.2, 0.2)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        end = top + out * rng.uniform(10.0, 14.0) + UP * rng.uniform(2.0, 4.0)
        _branch(b, top - UP * 0.5, end, 0.5, 0.2, 6, lift=1.0)
        ends.append(end)
    for end in ends:
        lobe(b, end + UP * 1.5, (rng.uniform(5.0, 6.5), rng.uniform(1.6, 2.2),
                                  rng.uniform(5.0, 6.5)), 9, 4)  # fmt: skip
    lobe(b, top + UP * 4.0, (8.0, 2.4, 8.0), 10, 4)
    return b.model(
        "umbrella_emergent",
        f"three_dgeo_tiles.vegetation.amazon_models.umbrella_emergent({buttress}, seed={seed})",
    )


def _feather_crown(b: Builder, top: F, rng: np.random.Generator, n: int,
                   length: tuple[float, float], el: tuple[float, float], sag: float,
                   width: float, droop_pinnae: bool = False) -> None:  # fmt: skip
    for d in _directions(rng, n, el[0], el[1]):
        ln = rng.uniform(*length)
        pts = arch(top, d, ln, ln * sag * (0.6 + 0.4 * (1 - d[1])))
        # Euterpe's pinnae hang down: a steeper keel reads as drooping leaflets
        ribbon(b, "leaves_frond", pts, np.linspace(width, width * 0.4, len(pts)) * ln / 4.5,
               keel=1.1 if droop_pinnae else 0.6)  # fmt: skip


def _stem(b: Builder, mat: str, base: F, h: float, r0: float, r1: float, lean: F) -> F:
    """As ``rosette_models._trunk``, from ``base``; returns the top."""
    ts = np.linspace(0.0, 1.0, 8)
    path = np.array([base + lean * h * t * t + UP * h * t for t in ts])
    b.tube(mat, path, r1 + (r0 - r1) * (1 - ts) ** 2, 8, v_scale=0.5)
    top: F = path[-1]
    return top


def _euterpe_stem(b: Builder, base: F, h: float, rng: np.random.Generator) -> None:
    top = _stem(b, "bark_palm", base, h, 0.14, 0.1, _lean(rng, 0.02, 0.08))
    shaft = np.array([top + UP * t for t in np.linspace(0.0, 1.4, 4)])
    b.tube("bark_crownshaft", shaft, np.array([0.13, 0.15, 0.13, 0.09]), 8)
    _feather_crown(b, shaft[-1], rng, 11, (2.6, 3.2), (65.0, -10.0), 0.5, 0.75,
                   droop_pinnae=True)  # fmt: skip


def amazon_palm(kind: str = "euterpe", seed: int = 61) -> Model:
    """Amazon palms (ADR 0096), by ``kind``:

    - ``euterpe``: *Euterpe precatoria*, the commonest Amazon tree: a very slender trunk,
      a green crownshaft and about 11 fronds with drooping leaflets;
    - ``oenocarpus``: *Oenocarpus bacaba*: a medium trunk, stiffly ascending fronds;
    - ``attalea``: *Attalea butyracea*: a stout trunk, huge erect fronds arching at the tips;
    - ``babassu``: *Attalea speciosa* young or stemless: the fronds rise from the ground;
    - ``acai``: *Euterpe oleracea*: a clump of 6 slender stems of different heights;
    - ``buriti``: *Mauritia flexuosa*: a tall, smooth, single trunk under a round head of
      large fan leaves (no petticoat).
    """
    if kind not in AMAZON_PALMS:
        raise ValueError(f"unknown Amazon palm kind {kind!r}")
    rng = np.random.default_rng(seed)
    b = Builder()
    if kind == "euterpe":
        _euterpe_stem(b, np.zeros(3), 18.0, rng)
    elif kind == "acai":
        for k in range(6):
            a = 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3)
            base = np.array([math.cos(a), 0.0, math.sin(a)]) * rng.uniform(0.7, 1.6)
            _euterpe_stem(b, base, rng.uniform(9.0, 16.0), rng)
    elif kind == "oenocarpus":
        top = _trunk(b, "bark_palm", 13.0, 0.25, 0.2, _lean(rng, 0.0, 0.04))
        _feather_crown(b, top, rng, 14, (4.0, 5.0), (75.0, 20.0), 0.25, 0.7)
    elif kind == "attalea":
        top = _trunk(b, "bark_phoenix", 12.0, 0.45, 0.4, _lean(rng, 0.0, 0.03))
        _feather_crown(b, top, rng, 18, (7.5, 9.0), (80.0, 30.0), 0.3, 0.8)
    elif kind == "babassu":
        _feather_crown(b, UP * 0.4, rng, 14, (6.5, 8.0), (82.0, 40.0), 0.3, 0.8)
    else:
        top = _trunk(b, "bark_palm", 22.0, 0.32, 0.26, _lean(rng, 0.0, 0.02))
        for d in _directions(rng, 16, 70.0, -20.0):
            stalk = arch(top, d, 2.5, 0.2, 4)
            b.tube("bark_palm", stalk, 0.05, 4)
            fan_blade(b, stalk[-1], _unit(stalk[-1] - stalk[-2]), rng.uniform(1.6, 2.0), rng)
    return b.model(
        f"{kind}_palm",
        f"three_dgeo_tiles.vegetation.amazon_models.amazon_palm({kind!r}, seed={seed})",
    )


def cecropia(seed: int = 71) -> Model:
    """*Cecropia* (ADR 0096), the pioneer of clearings: a slender, pale, ringed trunk
    and a few branches curving up like a candelabra, each ending in a loose rosette of
    large palmate leaves (the fan-blade leaf, tinted by the crown colour)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    top = _trunk(b, BARK, 14.0, 0.22, 0.14, _lean(rng, 0.02, 0.06))
    n = 4
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        start = top - UP * rng.uniform(1.0, 3.0)
        reach, rise = rng.uniform(2.0, 2.8), rng.uniform(2.8, 3.6)
        ts = np.linspace(0.0, 1.0, 6)
        # out first, then up: x = reach * sin(t pi/2), y = rise * (1 - cos(t pi/2))
        arm = np.array([start + out * reach * math.sin(t * math.pi / 2)
                        + UP * rise * (1 - math.cos(t * math.pi / 2)) for t in ts])  # fmt: skip
        b.tube(BARK, arm, np.linspace(0.11, 0.06, len(ts)), 5, v_scale=0.5)
        end = arm[-1]
        for d in _directions(rng, 7, 40.0, -35.0):
            fan_blade(b, end + d * 0.3, _unit(d * np.array([1.0, 0.4, 1.0])),
                      rng.uniform(0.7, 0.95), rng)  # fmt: skip
    return b.model("cecropia", f"three_dgeo_tiles.vegetation.amazon_models.cecropia(seed={seed})")


def snag(seed: int = 81) -> Model:
    """A dead standing trunk (ADR 0096): broken off at about 60% of a canopy tree's
    height, with a few short broken limbs; for burnt forest and clearings."""
    rng = np.random.default_rng(seed)
    b = Builder()
    top = _trunk(b, BARK, 18.0, 0.55, 0.35, _lean(rng, 0.0, 0.05))
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.uniform(-0.4, 0.4)
        out = np.array([math.cos(a), 0.0, math.sin(a)])
        start = top - UP * rng.uniform(1.0, 6.0)
        _branch(b, start, start + out * rng.uniform(1.5, 3.0) + UP * rng.uniform(0.5, 2.0),
                0.14, 0.08, 5)  # fmt: skip
    return b.model("snag", f"three_dgeo_tiles.vegetation.amazon_models.snag(seed={seed})")


def stump() -> Model:
    """A cut stump (ADR 0096): a short, flared trunk, slightly leaning."""
    b = Builder()
    path = np.array([[0.0, 0.0, 0.0], [0.0, 0.4, 0.0], [0.0, 0.9, 0.0], [0.05, 1.3, 0.0]])
    b.tube(BARK, path, np.array([0.75, 0.55, 0.5, 0.48]), 10, v_scale=0.5)
    return b.model("stump", "three_dgeo_tiles.vegetation.amazon_models.stump()")
