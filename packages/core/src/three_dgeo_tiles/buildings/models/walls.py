"""Shapes for square-built buildings: boxes, plates on walls, windows. Used by the models
of single buildings (ADR 0156)."""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point

Section = list[tuple[float, float]]


def span(a: float, b: float) -> tuple[float, float]:
    return min(a, b), max(a, b)


def rect(half: float, z0: float, z1: float, at: float = 0.0) -> Section:
    return [(at - half, z0), (at + half, z0), (at + half, z1), (at - half, z1)]


def arched(half: float, sill: float, spring: float, steps: int = 8) -> Section:
    """An opening with a round top."""
    ring = [math.pi * k / steps for k in range(steps + 1)]
    return [(-half, sill), (half, sill),
            *((half * math.cos(a), spring + half * math.sin(a)) for a in ring)]  # fmt: skip


def bow(half: float, rise: float, z: float, steps: int = 5) -> Section:
    """The top of a flat arch, from right to left."""
    return [(half * math.cos(math.pi * k / steps), z + rise * math.sin(math.pi * k / steps))
            for k in range(steps + 1)]  # fmt: skip


def moved(path: Section, d: float, closed: bool = True) -> Section:
    """A path on the plan moved ``d`` to its right, with its corners mitred."""
    n = len(path)
    out: Section = []
    for k, (x, y) in enumerate(path):
        ends = []
        for i, j in ((k - 1, k), (k, k + 1)):
            if closed or (i >= 0 and j < n):
                (ax, ay), (bx, by) = path[i % n], path[j % n]
                m = math.hypot(bx - ax, by - ay)
                ends.append(((by - ay) / m, (ax - bx) / m))
        (px, py), (qx, qy) = ends[0], ends[-1]
        s = d / (1 + px * qx + py * qy)
        out.append((x + (px + qx) * s, y + (py + qy) * s))
    return out


class Walls:
    """Adds boxes, wall plates and windows to a model, along its x and y axes. ``frame``
    is the material round windows."""

    frame = "stone"

    def __init__(self, model: Model) -> None:
        self.m = model

    def box(self, material: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
        self.m.prism(material, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x0, x1)

    def plate(self, material: str, section: Section, axis: str, at: float, face: float, out: int, depth: float) -> None:  # noqa: E501  # fmt: skip
        """A flat shape on a wall, standing ``depth`` in front of it."""
        self.m.prism(material, [(at + u, z) for u, z in section], axis, face - 0.1 * out,
                     face + depth * out)  # fmt: skip

    def window(self, axis: str, at: float, face: float, out: int, half: float, sill: float, top: float, hood: bool = True) -> None:  # noqa: E501  # fmt: skip
        """A straight window in a white frame, with a small pediment."""
        self.plate(self.frame, rect(half + 0.25, sill - 0.2, top + 0.25), axis, at, face, out, 0.09)
        self.plate("glass", rect(half, sill, top), axis, at, face, out, 0.13)
        if hood:
            w = half + 0.4
            self.plate(self.frame, [(-w, top + 0.2), (w, top + 0.2), (0.0, top + 0.85)], axis, at,
                       face, out, 0.25)  # fmt: skip

    def arched_window(self, axis: str, at: float, face: float, out: int, half: float, sill: float, spring: float, frame: float = 0.35) -> None:  # noqa: E501  # fmt: skip
        self.plate(self.frame, arched(half + frame, sill - 0.2, spring), axis, at, face, out, 0.09)
        self.plate("glass", arched(half, sill, spring), axis, at, face, out, 0.13)

    def pyramid(self, material: str, base: list[tuple[float, float]], z: float, apex: tuple[float, float, float]) -> None:  # noqa: E501  # fmt: skip
        """Four corners, anticlockwise from above, and the point over them."""
        v = [(x, y, z) for x, y in base] + [apex]
        self.m.add(material, v, [(0, 2, 1), (0, 3, 2), *((k, (k + 1) % 4, 4) for k in range(4))])


class Front(Walls):
    """A piece of a front in its own axes: the front's line is y = 0 and the street is -y."""

    def __init__(self, name: str) -> None:
        super().__init__(Model(name))

    def on(self, material: str, section: Section, at: float, out: float, deep: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        """A flat shape at ``at``, from ``deep`` behind to ``out`` in front of the line."""
        self.m.prism(material, [(at + u, z) for u, z in section], "y", -out, deep - out)

    def band(self, material: str, x0: float, x1: float, z0: float, z1: float, out: float, back: float = 0.8) -> None:  # noqa: E501  # fmt: skip
        self.box(material, x0, x1, -out, back, z0, z1)

    def sash(self, at: float, half: float, z0: float, z1: float, out: float) -> None:
        self.on("glass", rect(half, z0, z1), at, out + 0.02)

    def hood(self, at: float, half: float, z: float, rise: float, bowed: bool, out: float, steps: int = 5) -> None:  # noqa: E501  # fmt: skip
        top = bow(half, rise, z, steps) if bowed else [(half, z), (0.0, z + rise), (-half, z)]
        self.on("stone", [(-half, z - 0.15), (half, z - 0.15), *top], at, out, 0.7)

    def brackets(self, x0: float, x1: float, step: float, z0: float, z1: float, back: float, out: float) -> None:  # noqa: E501  # fmt: skip
        """The row of brackets under a cornice."""
        n = max(1, round((x1 - x0) / step))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.m.prism("stone", [(-back, z0), (-back, z1), (-out, z1)], "x", x - 0.15, x + 0.15)

    def mesh(self, material: str, roof: tuple[dict[str, Point], str], z0: float) -> None:
        """A roof of triangles, closed by upright sides and a flat bottom at ``z0``."""
        points, text = roof
        keys = list(points)
        faces: list[tuple[int, int, int]] = []
        for word in text.split(","):
            i, j, k = (keys.index(name) for name in word.split())
            (ax, ay, _), (bx, by, _), (cx, cy, _) = (points[keys[n]] for n in (i, j, k))
            left = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0
            faces.append((i, j, k) if left else (i, k, j))
        n = len(keys)
        verts: list[Point] = [points[k] for k in keys]
        verts += [(x, y, z0) for x, y, _ in points.values()]
        edges = {(f[a], f[(a + 1) % 3]) for f in faces for a in range(3)}
        tris = faces + [(n + i, n + k, n + j) for i, j, k in faces]
        for i, j in sorted(e for e in edges if (e[1], e[0]) not in edges):
            tris += [(i, n + i, n + j), (i, n + j, j)]
        self.m.add(material, verts, tris)

    def upright(self, material: str, plan: Section, z0: float, z1: float) -> None:
        """A solid on a convex plan, anticlockwise from above."""
        n = len(plan)
        v: list[Point] = [(x, y, z) for z in (z0, z1) for x, y in plan]
        tris = [(0, k + 1, k) for k in range(1, n - 1)]
        tris += [(n, n + k, n + k + 1) for k in range(1, n - 1)]
        for k in range(n):
            j = (k + 1) % n
            tris += [(k, j, n + j), (k, n + j, n + k)]
        self.m.add(material, v, tris)

    def along(self, material: str, path: Section, out: float, z0: float, z1: float, closed: bool = True, deep: float = 0.06) -> None:  # noqa: E501  # fmt: skip
        """A moulding along a path of walls, mitred at the corners: one solid, from ``deep``
        inside the walls to ``out`` in front. The outside lies to the right of the path."""
        a, b = moved(path, out, closed), moved(path, -deep, closed)
        n = len(path)
        v: list[Point] = [(*p, z) for o, i in zip(a, b, strict=True) for p, z in ((o, z0), (i, z0), (i, z1), (o, z1))]  # noqa: E501  # fmt: skip
        tris: list[tuple[int, int, int]] = []
        for k in range(n if closed else n - 1):
            p, q = 4 * k, 4 * ((k + 1) % n)
            for c in range(4):
                d = (c + 1) % 4
                tris += [(p + c, p + d, q + d), (p + c, q + d, q + c)]
        if not closed:
            e = 4 * (n - 1)
            tris += [(0, 2, 1), (0, 3, 2), (e, e + 1, e + 2), (e, e + 2, e + 3)]
        self.m.add(material, v, tris)

    def put(self, part: Front, turn_deg: float, at: tuple[float, float]) -> None:
        """Adds ``part``, turned about its own origin and moved to ``at``."""
        self.put_model(part.m, turn_deg, at)

    def put_model(self, part: Model, turn_deg: float, at: tuple[float, float]) -> None:
        self.m.solids += part.placed(turn_deg, (0, 0)).placed(0, (-at[0], -at[1])).solids


class Boarded(Front):
    """A piece of a wooden front: thin boards, strips and panes on a wall."""

    def flat(self, material: str, section: Section, at: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, deep, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def strip(self, material: str, x0: float, x1: float, z0: float, z1: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        self.flat(material, rect((x1 - x0) / 2, z0, z1), (x0 + x1) / 2, out, deep)

    def bar(self, material: str, a: tuple[float, float], b: tuple[float, float], half: float, out: float, deep: float = 0.1) -> None:  # noqa: E501  # fmt: skip
        """A slanting strip from ``a`` to ``b`` on the wall."""
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        x, z = -(b[1] - a[1]) / d * half, (b[0] - a[0]) / d * half
        self.flat(material, [(a[0] - x, a[1] - z), (b[0] - x, b[1] - z), (b[0] + x, b[1] + z), (a[0] + x, a[1] + z)], 0.0, out, deep)  # noqa: E501  # fmt: skip
