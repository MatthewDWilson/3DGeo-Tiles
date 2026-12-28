# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fine-needled foliage for generated tree models (owner, hub #65, 28 December 2026).

Three building blocks, for pines, larches, cypresses, she-oaks and the like:

- :func:`strands`: thin two-triangle ribbons, one per needle bundle or branchlet, set
  along a shoot, splayed out from it and drooping. A strand texture (alpha) gives them
  their fine edge, so a crown reads as many fine needles rather than as flat plates.
- :func:`cross_cluster`: two or three narrow crossed quads around a shoot: the cheaper
  form for small models and distant tiles.
- :func:`crown_normals`: leaf normals pointing out from the crown centre, the usual
  foliage technique, so the crown shades as one volume rather than as slabs. They are
  plain vertex normals; a model opts in (``foliage_normals: "crown"``).

All three are pure: a seeded generator gives the same bytes on every machine.
"""

from __future__ import annotations

import dataclasses
import math
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
#: Model y is up (glTF).
DOWN = np.array([0.0, -1.0, 0.0])


def _unit(v: F) -> F:
    n = float(vm.norm(v))
    return v / n if n > 1e-12 else np.array([1.0, 0.0, 0.0])


def _side(d: F, rng: np.random.Generator) -> F:
    """A unit vector across ``d``, turned by a random angle about it."""
    ref = np.array([1.0, 0.0, 0.0]) if abs(float(d[0])) < 0.9 else np.array([0.0, 0.0, 1.0])
    u = _unit(np.cross(d, ref))
    v = np.cross(d, u)
    a = float(rng.uniform(0.0, 2.0 * math.pi))
    return math.cos(a) * u + math.sin(a) * v


def strands(
    b: Any,
    rng: np.random.Generator,
    mat: str,
    shoot: F,
    count: int,
    length_m: float,
    width_m: float,
    splay_deg: float = 45.0,
    droop: float = 0.3,
) -> int:
    """Add ``count`` strands along the polyline ``shoot`` (n x 3) to builder ``b``;
    returns the triangles added (2 per strand).

    Each strand starts at a point along the shoot, leaves it at about ``splay_deg`` to
    its direction (turned at random about it), and sags by ``droop`` times its length at
    the tip. It is ``width_m`` wide, facing across its own direction; u runs across the
    strand and v from base (0) to tip (1), for a strand texture."""
    shoot = np.asarray(shoot, dtype=np.float64)
    if count <= 0 or len(shoot) < 2:
        return 0
    seg = np.diff(shoot, axis=0)
    seg_len = vm.norm(seg, axis=1)
    cum = np.r_[0.0, np.cumsum(seg_len)]
    total = float(cum[-1])
    if total <= 0:
        return 0
    pos, nrm, uv, tris = [], [], [], []
    for k in range(count):
        s = float(rng.uniform(0.0, total))
        i = min(int(np.searchsorted(cum, s, side="right")) - 1, len(seg) - 1)
        t = (s - cum[i]) / seg_len[i] if seg_len[i] > 0 else 0.0
        base = shoot[i] + t * seg[i]
        d = _unit(seg[i])
        a = math.radians(float(rng.normal(splay_deg, splay_deg * 0.2)))
        out = _unit(math.cos(a) * d + math.sin(a) * _side(d, rng))
        tip = base + out * length_m + DOWN * droop * length_m
        axis = _unit(tip - base)
        across = _unit(np.cross(axis, _side(axis, rng)))
        normal = _unit(np.cross(across, axis))
        h = across * (width_m / 2.0)
        q = 4 * k
        pos += [base - h, base + h, tip + h, tip - h]
        nrm += [normal] * 4
        uv += [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        tris += [[q, q + 1, q + 2], [q, q + 2, q + 3]]
    b.add(mat, np.asarray(pos), np.asarray(nrm), np.asarray(uv), np.asarray(tris))
    return 2 * count


def cross_cluster(
    b: Any,
    mat: str,
    centre: F,
    axis: F,
    length_m: float,
    width_m: float,
    cards: int = 3,
    turn: float = 0.0,
) -> int:
    """Add ``cards`` crossed quads (2 to 4) of ``length_m`` along ``axis`` and
    ``width_m`` across, centred on ``centre``, turned evenly about the axis (starting at
    ``turn`` radians); returns the triangles added. u runs across, v along the axis."""
    if not 2 <= cards <= 4:
        raise ValueError(f"cards must be 2 to 4, not {cards}")
    c = np.asarray(centre, dtype=np.float64)
    ax = _unit(np.asarray(axis, dtype=np.float64))
    ref = np.array([1.0, 0.0, 0.0]) if abs(float(ax[0])) < 0.9 else np.array([0.0, 0.0, 1.0])
    u0 = _unit(np.cross(ax, ref))
    v0 = np.cross(ax, u0)
    half = ax * (length_m / 2.0)
    pos, nrm, uv, tris = [], [], [], []
    for k in range(cards):
        a = turn + math.pi * k / cards
        across = math.cos(a) * u0 + math.sin(a) * v0
        normal = np.cross(across, ax)
        h = across * (width_m / 2.0)
        q = 4 * k
        pos += [c - half - h, c - half + h, c + half + h, c + half - h]
        nrm += [normal] * 4
        uv += [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        tris += [[q, q + 1, q + 2], [q, q + 2, q + 3]]
    b.add(mat, np.asarray(pos), np.asarray(nrm), np.asarray(uv), np.asarray(tris))
    return 2 * cards


def crown_centre(model: Model, prefix: str = "leaves") -> F:
    """The centroid of the model's leaf vertices (all vertices when it has no leaves)."""
    parts = [q for q in model.parts if q.name.startswith(prefix)] or list(model.parts)
    p = np.concatenate([q.positions for q in parts]).astype(np.float64)
    return p.mean(axis=0)


def crown_normals(model: Model, blend: float = 1.0, prefix: str = "leaves") -> Model:
    """``model`` with each leaf vertex's normal turned towards the unit vector from the
    crown centre (:func:`crown_centre`) to the vertex, by ``blend`` (1: fully radial).
    Other parts are unchanged. The m12 EZ-Tree export uses the same rule."""
    if not 0.0 <= blend <= 1.0:
        raise ValueError(f"blend must be within 0 and 1, not {blend}")
    c = crown_centre(model, prefix)
    parts = []
    for q in model.parts:
        if not q.name.startswith(prefix):
            parts.append(q)
            continue
        p = q.positions.astype(np.float64)
        radial = p - c
        radial /= np.maximum(vm.norm(radial, axis=1, keepdims=True), 1e-12)
        n = (1.0 - blend) * q.normals.astype(np.float64) + blend * radial
        n /= np.maximum(vm.norm(n, axis=1, keepdims=True), 1e-12)
        parts.append(dataclasses.replace(q, normals=n.astype(np.float32)))
    return dataclasses.replace(model, parts=tuple(parts))
