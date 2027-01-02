# SPDX-License-Identifier: AGPL-3.0-or-later
"""Closed solids for the models of single buildings (ADR 0156).

A model is a list of closed solids, each of one material. Every solid is watertight by
itself: each edge is shared by exactly two triangles that run along it in opposite
directions. Solids may touch or overlap, as a leg does where it meets a shaft.

Axes: x east and y north on the site's map grid, z up, in metres from the anchor.
Positions are rounded to ``ROUND_M``, so that the last bits of sine and cosine, which
differ between processors, never reach the bytes.
"""

from __future__ import annotations

import hashlib
import itertools
import math
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
import numpy.typing as npt

F = npt.NDArray[np.float64]
Point = tuple[float, float, float]
#: Decimals kept in positions: 0.1 mm.
ROUND_M = 4


@dataclass(frozen=True)
class Solid:
    """A closed solid: shared ``vertices`` and outward-facing ``triangles``. Two
    triangles are shaded as one surface where their normals differ by less than
    ``smooth_deg``."""

    material: str
    vertices: F
    triangles: npt.NDArray[np.int64]
    smooth_deg: float = 30.0


@dataclass
class Model:
    """The solids of one building, in the order they were added."""

    name: str
    solids: list[Solid] = field(default_factory=list)

    @property
    def triangles(self) -> int:
        return sum(len(s.triangles) for s in self.solids)

    @property
    def bounds(self) -> tuple[F, F]:
        v = np.concatenate([s.vertices for s in self.solids])
        return v.min(axis=0), v.max(axis=0)

    def digest(self) -> str:
        """sha256 of the materials, positions (float32) and triangles, in order."""
        h = hashlib.sha256()
        for s in self.solids:
            h.update(s.material.encode())
            h.update(s.vertices.astype("<f4").tobytes())
            h.update(s.triangles.astype("<u4").tobytes())
        return h.hexdigest()

    def add(
        self, material: str, vertices: Sequence[Point], triangles: Sequence[tuple[int, int, int]],
        smooth_deg: float = 30.0,
    ) -> None:  # fmt: skip
        v = np.round(np.array(vertices, dtype=np.float64), ROUND_M) + 0.0  # no minus zero
        self.solids.append(Solid(material, v, np.array(triangles, dtype=np.int64), smooth_deg))

    # -- shapes -----------------------------------------------------------------------

    def turned(self, material: str, outline: Sequence[tuple[float, float]], sides: int) -> None:
        """A solid of revolution about the z axis. ``outline`` is (radius, height) from
        the bottom up along the outside. Its ends are closed with a flat disc, or meet
        the axis where their radius is 0."""
        ring = [2 * math.pi * k / sides for k in range(sides)]
        verts: list[Point] = []
        rows: list[list[int]] = []
        pts = list(outline)
        if pts[0][0] > 0:
            pts.insert(0, (0.0, pts[0][1]))
        if pts[-1][0] > 0:
            pts.append((0.0, pts[-1][1]))
        for r, z in pts:
            if r <= 0:
                rows.append([len(verts)] * sides)
                verts.append((0.0, 0.0, z))
            else:
                rows.append(list(range(len(verts), len(verts) + sides)))
                verts += [(r * math.cos(a), r * math.sin(a), z) for a in ring]
        self.add(material, verts, _bands(rows, sides))

    def ring(self, material: str, section: Sequence[tuple[float, float]], sides: int) -> None:
        """A ring about the z axis with a closed ``section`` of (radius, height) points,
        anticlockwise when radius runs right and height up."""
        ang = [2 * math.pi * k / sides for k in range(sides)]
        verts: list[Point] = [
            (r * math.cos(a), r * math.sin(a), z) for r, z in section for a in ang
        ]
        rows = [list(range(i * sides, (i + 1) * sides)) for i in range(len(section))]
        self.add(material, verts, _bands([*rows, rows[0]], sides))

    def rod(self, material: str, p0: Point, p1: Point, r0: float, r1: float, sides: int) -> None:
        """A straight round bar from ``p0`` to ``p1``, cut square at both ends."""
        d = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        n = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        w = (d[0] / n, d[1] / n, d[2] / n)
        ref = (0.0, 0.0, 1.0) if abs(w[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = _cross(ref, w)
        m = math.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2])
        u = (u[0] / m, u[1] / m, u[2] / m)
        v = _cross(w, u)
        verts: list[Point] = [p0]
        rows = [[0] * sides]
        for p, r in ((p0, r0), (p1, r1)):
            rows.append(list(range(len(verts), len(verts) + sides)))
            for k in range(sides):
                c, s = math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)
                verts.append((p[0] + r * (c * u[0] + s * v[0]), p[1] + r * (c * u[1] + s * v[1]),
                              p[2] + r * (c * u[2] + s * v[2])))  # fmt: skip
        rows.append([len(verts)] * sides)
        verts.append(p1)
        self.add(material, verts, _bands(rows, sides))

    def panel(
        self, material: str, section: Sequence[tuple[float, float]], azimuth_deg: float,
        width_m: float,
    ) -> None:  # fmt: skip
        """A flat plate ``width_m`` thick standing on a radius. ``section`` is its closed
        outline of (radius, height) points, anticlockwise when radius runs right."""
        a = math.radians(azimuth_deg)
        c, s, h = math.cos(a), math.sin(a), width_m / 2
        n = len(section)
        verts: list[Point] = [
            (r * c - t * s, r * s + t * c, z) for t in (-h, h) for r, z in section
        ]
        tris = [(0, i, i + 1) for i in range(1, n - 1)]
        tris += [(n, n + i + 1, n + i) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            tris += [(i, n + i, n + j), (i, n + j, j)]
        self.add(material, verts, tris)

    def prism(
        self, material: str, section: Sequence[tuple[float, float]], axis: str, lo: float,
        hi: float,
    ) -> None:  # fmt: skip
        """A straight bar from ``lo`` to ``hi`` along ``axis`` (``x`` or ``y``). ``section``
        is its outline of (position on the other axis, height) points, in either direction
        round. All of the outline must be in plain view from at least one of its corners."""
        lo, hi = min(lo, hi), max(lo, hi)
        q = list(section)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, [*q[1:], q[0]], strict=True))
        if (area > 0) != (axis == "x"):  # y with height is a right-handed pair, x is not
            q.reverse()
        q = _fan(q)
        n = len(q)
        verts: list[Point] = [
            (t, u, z) if axis == "x" else (u, t, z) for t in (lo, hi) for u, z in q
        ]
        tris = [(0, i + 1, i) for i in range(1, n - 1)]
        tris += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            tris += [(i, j, n + j), (i, n + j, n + i)]
        self.add(material, verts, tris)

    def tapered(
        self, material: str, centre: tuple[float, float], outline: Sequence[tuple[float, float]],
        sides: int = 4,
    ) -> None:  # fmt: skip
        """An upright shaft with ``sides`` flat faces, one square to the x axis. ``outline``
        is (half the width between opposite faces, height) from the bottom up."""
        grow = 1 / math.cos(math.pi / sides)
        ring = [math.pi / sides + 2 * math.pi * k / sides for k in range(sides)]
        verts: list[Point] = [
            (centre[0] + r * grow * math.cos(a), centre[1] + r * grow * math.sin(a), z)
            for r, z in outline
            for a in ring
        ]
        rows = [list(range(i * sides, (i + 1) * sides)) for i in range(len(outline))]
        top = rows[-1][0]
        tris = [(0, k + 1, k) for k in range(1, sides - 1)]
        tris += [(top, top + k, top + k + 1) for k in range(1, sides - 1)]
        self.add(material, verts, [*tris, *_bands(rows, sides)])

    def placed(self, turn_deg: float, origin: tuple[float, float], datum: float = 0.0) -> Model:
        """The model with ``origin`` moved to the z axis, turned anticlockwise, and its
        heights counted from ``datum``."""
        c, s = math.cos(math.radians(turn_deg)), math.sin(math.radians(turn_deg))
        out = Model(self.name)
        for solid in self.solids:
            x, y = solid.vertices[:, 0] - origin[0], solid.vertices[:, 1] - origin[1]
            v = np.stack([x * c - y * s, x * s + y * c, solid.vertices[:, 2] - datum], axis=1)
            out.solids.append(
                Solid(solid.material, np.round(v, ROUND_M) + 0.0, solid.triangles, solid.smooth_deg)
            )
        return out

    def arc(
        self, material: str, r0: float, r1: float, z0: float, z1: float, azimuth_deg: float,
        half_deg: float, steps: int = 2,
    ) -> None:  # fmt: skip
        """A curved slab between two radii and two heights, ``half_deg`` either side of an
        azimuth."""
        ang = [math.radians(azimuth_deg - half_deg + 2 * half_deg * k / steps)
               for k in range(steps + 1)]  # fmt: skip
        sect = [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
        verts: list[Point] = [(r * math.cos(a), r * math.sin(a), z) for a in ang for r, z in sect]
        tris: list[tuple[int, int, int]] = [(0, 1, 2), (0, 2, 3)]
        for k in range(steps):
            for i in range(4):
                j = (i + 1) % 4
                p, q = 4 * k, 4 * (k + 1)
                tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
        e = 4 * steps
        tris += [(e, e + 2, e + 1), (e, e + 3, e + 2)]
        self.add(material, verts, tris)


def _fan(q: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The outline, started from a corner that sees all of it, so that the triangles from that
    corner don't fold over each other."""
    n = len(q)
    turn = math.copysign(
        1.0, sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, [*q[1:], q[0]], strict=True))
    )
    for k in range(n):
        p = q[k:] + q[:k]
        (x, z), rest = p[0], p[1:]
        if all(
            turn * ((a[0] - x) * (b[1] - z) - (b[0] - x) * (a[1] - z)) > -1e-9
            for a, b in itertools.pairwise(rest)
        ):
            return p
    raise ValueError("no corner of the section sees all of it: make it in two parts")


def _cross(a: Point, b: Point) -> Point:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _bands(rows: Sequence[Sequence[int]], sides: int) -> list[tuple[int, int, int]]:
    """Triangles between neighbouring rows of ``sides`` vertices, leaving out those that
    shrink to nothing where a row is a single point."""
    out: list[tuple[int, int, int]] = []
    for lo, hi in itertools.pairwise(rows):
        for k in range(sides):
            j = (k + 1) % sides
            for t in ((lo[k], lo[j], hi[j]), (lo[k], hi[j], hi[k])):
                if len(set(t)) == 3:
                    out.append(t)
    return out


def open_edges(solid: Solid) -> int:
    """Edges of ``solid`` that aren't shared by exactly two triangles running opposite
    ways: 0 for a watertight solid that is wound one way throughout."""
    t = solid.triangles
    seen: dict[tuple[int, int], int] = {}
    for a, b in np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]).tolist():
        seen[(a, b)] = seen.get((a, b), 0) + 1
    return sum(1 for (a, b), n in seen.items() if n != 1 or seen.get((b, a)) != 1)


def volume(solid: Solid) -> float:
    """The enclosed volume in cubic metres: positive when the triangles face outwards."""
    p = solid.vertices[solid.triangles]
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    x = a[:, 0] * (b[:, 1] * c[:, 2] - b[:, 2] * c[:, 1])
    y = a[:, 1] * (b[:, 2] * c[:, 0] - b[:, 0] * c[:, 2])
    z = a[:, 2] * (b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0])
    return float(np.sum(x + y + z) / 6.0)


def shaded(solid: Solid) -> tuple[F, F, npt.NDArray[np.int64]]:
    """Positions, normals and triangles for drawing: a vertex is split wherever two of
    its triangles meet at more than ``smooth_deg``."""
    p = solid.vertices[solid.triangles]
    u, v = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    fn = np.stack([u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1], u[:, 2] * v[:, 0] - u[:, 0] * v[:, 2],
                   u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]], axis=1)  # fmt: skip
    size = np.sqrt(fn[:, 0] ** 2 + fn[:, 1] ** 2 + fn[:, 2] ** 2)
    unit = fn / size[:, None]
    limit = math.cos(math.radians(solid.smooth_deg))
    around: dict[int, list[int]] = {}
    for f, tri in enumerate(solid.triangles.tolist()):
        for i in tri:
            around.setdefault(i, []).append(f)
    index: dict[tuple[int, Point], int] = {}
    pos: list[F] = []
    nor: list[Point] = []
    tris = np.empty_like(solid.triangles)
    for f, tri in enumerate(solid.triangles.tolist()):
        for k, i in enumerate(tri):
            near = [g for g in around[i] if float((unit[g] * unit[f]).sum()) >= limit]
            s = fn[near].sum(axis=0)
            n = s / math.sqrt(float((s * s).sum()))
            key = (i, (round(float(n[0]), 4), round(float(n[1]), 4), round(float(n[2]), 4)))
            if key not in index:
                index[key] = len(pos)
                pos.append(solid.vertices[i])
                nor.append(key[1])
            tris[f, k] = index[key]
    m = np.array(nor)
    return np.array(pos), m / np.sqrt((m**2).sum(axis=1))[:, None], tris
