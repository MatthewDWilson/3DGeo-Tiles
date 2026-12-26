# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated desert plants for the tree library (A3, ADR 0089): saguaro, prickly pear and
ocotillo. Each is a :class:`instancing.Model` in metres, trunk base at the origin, y up;
the library normalises it to ``REF_HEIGHT_M``. Materials (see ``instancing.MATERIALS``):

- ``leaves_succulent``: the saguaro's ribbed skin, tinted by the crown colour;
- ``leaves_pad``: prickly pear pads, tinted;
- ``bark_ocotillo`` and ``leaves_fine``: ocotillo stems and their small leaves.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
UP = np.array([0.0, 1.0, 0.0])


class Builder:
    """Triangle lists per material."""

    def __init__(self) -> None:
        self.parts: dict[str, list[list[npt.NDArray[Any]]]] = {}

    def add(self, mat: str, pos: F, nrm: F, uv: F, tris: npt.NDArray[np.int64]) -> None:
        """Add a triangle list. Each triangle is wound counter-clockwise seen from the side
        its vertex normals face (glTF's front face): one that comes in the other way round
        is flipped, so single-sided bark is not culled on the outside and lit from behind."""
        tris = np.asarray(tris, dtype=np.int64).reshape(-1, 3)
        pos_f = np.asarray(pos, dtype=np.float64)
        if len(tris):
            a, b, c = pos_f[tris[:, 0]], pos_f[tris[:, 1]], pos_f[tris[:, 2]]
            face = np.cross(b - a, c - a)
            nsum = np.asarray(nrm, dtype=np.float64)[tris].sum(axis=1)
            dot = np.einsum("ij,ij->i", face, nsum)
            area = np.linalg.norm(face, axis=1)
            size = area * np.linalg.norm(nsum, axis=1)
            edge2 = np.max(
                [((b - a) ** 2).sum(1), ((c - b) ** 2).sum(1), ((a - c) ** 2).sum(1)], axis=0
            )
            # only a clearly reversed triangle with a real area flips: an edge-on one, or a
            # zero-area one (its cross product is rounding noise pointing anywhere), keeps
            # its order, so rounding, which differs between CPUs, never decides the bytes
            back = (dot < -1e-6 * size) & (area > 1e-6 * edge2)
            tris = tris.copy()
            tris[back] = tris[back][:, [0, 2, 1]]
        p = self.parts.setdefault(mat, [[], [], [], []])
        base = sum(len(x) for x in p[0])
        p[0].append(pos)
        p[1].append(nrm)
        p[2].append(uv)
        p[3].append(tris + base)

    def tube(self, mat: str, path: F, radius: npt.ArrayLike, sides: int, ribs: int = 0,
             rib_depth: float = 0.0, v_scale: float = 1.0) -> None:  # fmt: skip
        """A tube along ``path`` (n x 3), radius per point; ``ribs`` > 0 fluting."""
        path = np.asarray(path, dtype=np.float64)
        rad = np.broadcast_to(np.asarray(radius, dtype=np.float64), (len(path),))
        n = len(path)
        tang = np.gradient(path, axis=0)
        tang /= np.linalg.norm(tang, axis=1, keepdims=True)
        ref = np.array([1.0, 0.0, 0.0])
        pos, nrm, uv = [], [], []
        dist = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        for i in range(n):
            t = tang[i]
            u = np.cross(t, ref if abs(t @ ref) < 0.9 else UP)
            u /= np.linalg.norm(u)
            v = np.cross(t, u)
            for k in range(sides + 1):
                a = 2 * math.pi * k / sides
                flute = 1.0 - rib_depth * (0.5 - 0.5 * math.cos(ribs * a)) if ribs else 1.0
                d = math.cos(a) * u + math.sin(a) * v
                pos.append(path[i] + d * rad[i] * flute)
                nrm.append(d)
                uv.append((k / sides * max(ribs, 1) / 4, dist[i] * v_scale))
        tris = []
        for i in range(n - 1):
            for k in range(sides):
                a0 = i * (sides + 1) + k
                b0 = a0 + sides + 1
                tris += [[a0, b0, a0 + 1], [a0 + 1, b0, b0 + 1]]
        self.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))

    def model(self, name: str, source: str) -> Model:
        from three_dgeo_tiles.vegetation.instancing import MODEL_LICENCE, Model, Part, _normalised

        parts = [
            Part(mat, np.concatenate(p[0]).astype(np.float32),
                 np.concatenate(p[1]).astype(np.float32),
                 np.concatenate(p[2]).astype(np.float32),
                 np.concatenate(p[3]).ravel().astype(np.uint32))
            for mat, p in sorted(self.parts.items())
        ]  # fmt: skip
        return Model(name, _normalised(parts), licence=MODEL_LICENCE,
                     source=source)  # fmt: skip


def _rounded(radius: float, n_cap: int, length: float, n_body: int) -> tuple[F, F]:
    """Heights and radii of a column of ``length`` whose top is a hemisphere."""
    ys = [float(v) for v in np.linspace(0.0, length - radius, n_body)]
    rs = [radius] * n_body
    for j in range(1, n_cap + 1):
        a = math.pi / 2 * j / n_cap
        ys.append(length - radius + radius * math.sin(a))
        rs.append(max(radius * math.cos(a), radius * 0.02))
    return np.array(ys), np.array(rs)


def saguaro(seed: int = 11) -> Model:
    """Saguaro: a fluted column (16 ribs) with a rounded top and two or three arms that
    leave the trunk horizontally, bend and rise. 8 m tall, 0.33 m across the ribs."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h, r = 8.0, 0.33
    ys, rs = _rounded(r, 5, h, 26)
    b.tube("leaves_succulent", np.c_[np.zeros_like(ys), ys, np.zeros_like(ys)], rs, 32,
           ribs=16, rib_depth=0.12, v_scale=0.5)  # fmt: skip
    az0 = rng.uniform(0, 2 * math.pi)
    for j in range(int(rng.integers(2, 4))):
        az = az0 + j * 2 * math.pi / 3 + rng.uniform(-0.4, 0.4)
        out = np.array([math.cos(az), 0.0, math.sin(az)])
        y0 = rng.uniform(3.2, 4.8)
        ar = r * rng.uniform(0.62, 0.75)
        reach = rng.uniform(0.55, 0.8)
        rise = rng.uniform(1.6, 2.6)
        pts = []
        for t in np.linspace(0.0, 1.0, 9):  # out, curving up: a quarter circle
            a = t * math.pi / 2
            pts.append(out * (reach * math.sin(a)) + UP * (y0 + reach * (1 - math.cos(a))))
        top = y0 + reach
        ays, ars = _rounded(ar, 4, rise, 8)
        pts += [out * reach + UP * (top + y) for y in ays[1:]]
        radii = [ar] * 9 + list(ars[1:])
        b.tube("leaves_succulent", np.array(pts), np.array(radii), 24, ribs=12, rib_depth=0.12,
               v_scale=0.5)  # fmt: skip
    return b.model("saguaro", f"three_dgeo_tiles.vegetation.desert_models.saguaro(seed={seed})")


def _pad(b: Builder, centre: F, normal: F, up: F, w: float, h: float) -> None:
    """A flat oval pad (a flattened ellipsoid, 0.18 of its width thick)."""
    side = np.cross(up, normal)
    side /= np.linalg.norm(side)
    nu, nv = 14, 8
    pos, nrm, uv, tris = [], [], [], []
    for i in range(nv + 1):
        phi = math.pi * i / nv - math.pi / 2
        for k in range(nu + 1):
            th = 2 * math.pi * k / nu
            x, y, z = math.cos(phi) * math.cos(th), math.sin(phi), math.cos(phi) * math.sin(th)
            pos.append(centre + side * x * w / 2 + up * y * h / 2 + normal * z * w * 0.09)
            n = side * x / w + up * y / h + normal * z / (w * 0.18)
            nrm.append(n / np.linalg.norm(n))
            uv.append((k / nu, i / nv))
    for i in range(nv):
        for k in range(nu):
            a0 = i * (nu + 1) + k
            b0 = a0 + nu + 1
            tris += [[a0, a0 + 1, b0], [a0 + 1, b0 + 1, b0]]
    b.add("leaves_pad", np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def prickly_pear(seed: int = 12) -> Model:
    """Prickly pear: a clump of jointed oval pads, about 1.4 m tall and 2 m across:
    five to seven chains from the ground, each two to four pads set edge-on, each pad
    tilted and turned from the one below."""
    rng = np.random.default_rng(seed)
    b = Builder()
    for _ in range(int(rng.integers(5, 8))):
        az = rng.uniform(0, 2 * math.pi)
        base = np.array([math.cos(az), 0.0, math.sin(az)]) * rng.uniform(0.0, 0.5)
        up = UP.copy()
        for _k in range(int(rng.integers(2, 5))):
            w, h = rng.uniform(0.22, 0.32), rng.uniform(0.3, 0.42)
            tilt = rng.uniform(-0.6, 0.6)
            yaw = rng.uniform(0, 2 * math.pi)
            up = up * math.cos(tilt) + np.array([math.cos(yaw), 0, math.sin(yaw)]) * math.sin(tilt)
            up /= np.linalg.norm(up)
            normal = np.cross(up, np.array([math.sin(yaw), 0.0, -math.cos(yaw)]))
            if np.linalg.norm(normal) < 1e-6:
                normal = np.array([1.0, 0.0, 0.0])
            normal /= np.linalg.norm(normal)
            centre = base + up * h / 2
            _pad(b, centre, normal, up, w, h)
            base = centre + up * h * 0.45
    return b.model(
        "prickly_pear", f"three_dgeo_tiles.vegetation.desert_models.prickly_pear(seed={seed})"
    )


def ocotillo(seed: int = 13) -> Model:
    """Ocotillo: 15-25 thin, unbranched stems from one base, fanning out and up (4-5 m),
    with small leaves along their upper two thirds."""
    rng = np.random.default_rng(seed)
    b = Builder()
    for _ in range(int(rng.integers(15, 26))):
        az = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.08, 0.45)
        out = np.array([math.cos(az), 0.0, math.sin(az)])
        length = rng.uniform(3.2, 5.0)
        ts = np.linspace(0.0, 1.0, 9)
        path = np.array([out * (math.sin(lean) * length * t + 0.15 * t * t) + UP * (
            math.cos(lean) * length * t) for t in ts])  # fmt: skip
        b.tube("bark_ocotillo", path, np.linspace(0.035, 0.012, len(ts)), 5, v_scale=1.0)
        for t in rng.uniform(0.35, 0.98, 18):  # leaf tufts
            p = np.array(out * (math.sin(lean) * length * t + 0.15 * t * t)
                         + UP * (math.cos(lean) * length * t))  # fmt: skip
            a = rng.uniform(0, 2 * math.pi)
            s = np.array([math.cos(a), 0.0, math.sin(a)]) * 0.07
            quad = np.array([p - s, p + s, p + s + UP * 0.1, p - s + UP * 0.1])
            n = np.cross(s, UP)
            n = n / (np.linalg.norm(n) or 1.0)
            b.add("leaves_fine", quad, np.tile(n, (4, 1)),
                  np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]),
                  np.array([[0, 1, 2], [0, 2, 3]]))  # fmt: skip
    return b.model("ocotillo", f"three_dgeo_tiles.vegetation.desert_models.ocotillo(seed={seed})")
