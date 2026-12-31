# SPDX-License-Identifier: AGPL-3.0-or-later
"""Parts that Gothic churches share: gabled bodies and roofs, copings, pointed windows and
buttresses. The materials are ``wall``, ``trim``, ``slate`` and ``glass``."""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model

Section = list[tuple[float, float]]


def lancet(half: float, sill: float, spring: float) -> Section:
    """A pointed opening: two arcs that spring at ``spring`` and meet over the middle."""
    right = [(half, sill), (half, spring)]
    for deg in (20, 40):
        a = math.radians(deg)
        right.append((-half + 2 * half * math.cos(a), spring + 2 * half * math.sin(a)))
    top = (0.0, spring + 2 * half * math.sin(math.radians(60)))
    return [*right, top, *((-x, z) for x, z in reversed(right))]


def pointed(half: float, rise: float, spring: float, sill: float, steps: int = 4) -> Section:
    """An opening with a pointed top of any ``rise``, from two equal arcs."""
    off = (rise * rise - half * half) / (2 * half)
    r = half + off
    right = [(half, sill)]
    for k in range(steps):
        a = math.asin(rise / r) * k / steps
        right.append((r * math.cos(a) - off, spring + r * math.sin(a)))
    return [*right, (0.0, spring + rise), *((-y, z) for y, z in reversed(right))]


def arch(half: float, rise: float, spring: float, y: float) -> float:
    """The height of the same arch at ``y``."""
    off = (rise * rise - half * half) / (2 * half)
    return spring + math.sqrt(max(0.0, (half + off) ** 2 - (abs(y) + off) ** 2))


def disc(radius: float, height: float) -> Section:
    ring = [2 * math.pi * (k + 0.5) / 12 for k in range(12)]
    return [(radius * math.cos(a), height + radius * math.sin(a)) for a in ring]


class Church:
    """Adds the parts of a church to a model. ``axis`` is the way a roof runs, or the way
    a wall faces; ``out`` is +1 or -1, the side of the wall that is outdoors. ``foot`` is the
    height that the walls go down to."""

    def __init__(self, model: Model, foot: float) -> None:
        self.m, self.foot = model, foot

    def body(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        inset: float = 0.45, thick: float = 0.35,
    ) -> None:  # fmt: skip
        """The walls and gables under a pitched roof."""
        w = half - inset
        z = ridge - (ridge - eave) / half * w - thick
        self.m.prism("wall", [(c - w, self.foot), (c + w, self.foot), (c + w, z),
                              (c, ridge - thick), (c - w, z)],
                     axis, lo + 0.15, hi - 0.15)  # fmt: skip

    def roof(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        thick: float = 0.35,
    ) -> None:  # fmt: skip
        for s in (1, -1):
            self.m.prism("slate", [(c, ridge - thick), (c + s * half, eave - thick),
                                   (c + s * half, eave), (c, ridge)], axis, lo, hi)  # fmt: skip

    def coping(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        up: float = 0.35,
    ) -> None:  # fmt: skip
        """The raised edge along the top of a gable wall."""
        w, drop = half + 0.1, 0.1 * (ridge - eave) / half
        for s in (1, -1):
            self.m.prism("trim", [(c, ridge - 0.4), (c + s * w, eave - 0.4 - drop),
                                  (c + s * w, eave + up - drop), (c, ridge + up)],
                         axis, lo, hi)  # fmt: skip

    def plate(
        self, material: str, section: Section, axis: str, at: float, face: float, out: int,
        depth: float,
    ) -> None:  # fmt: skip
        """A flat shape on a wall, standing ``depth`` in front of it."""
        self.m.prism(material, [(at + u, z) for u, z in section], axis, face - 0.1 * out,
                     face + depth * out)  # fmt: skip

    def opening(
        self, axis: str, at: float, face: float, out: int, half: float, sill: float,
        spring: float, material: str = "glass", frame: float = 0.14, mullion: bool = False,
    ) -> None:  # fmt: skip
        """A pointed window or door in its frame."""
        self.plate("trim", lancet(half + frame, sill - frame, spring), axis, at, face, out, 0.07)
        self.plate(material, lancet(half, sill, spring), axis, at, face, out, 0.11)
        if mullion:
            top = spring + 1.2 * half
            bar = [(-0.05, sill), (0.05, sill), (0.05, top), (-0.05, top)]
            self.plate("trim", bar, axis, at, face, out, 0.15)

    def round_window(
        self, axis: str, at: float, z: float, face: float, out: int, radius: float,
        material: str = "glass",
    ) -> None:  # fmt: skip
        self.plate("trim", disc(radius + 0.13, z), axis, at, face, out, 0.07)
        self.plate(material, disc(radius, z), axis, at, face, out, 0.11)

    def buttress(self, axis: str, at: float, face: float, out: int, top: float) -> None:
        """A buttress in two steps, each with a sloping top."""
        deep = 0.85
        along = "y" if axis == "x" else "x"
        lower = [(0.0, self.foot), (deep, self.foot), (deep, top * 0.42), (deep * 0.55, top * 0.55),
                 (0.0, top * 0.62)]  # fmt: skip
        upper = [(0.0, self.foot), (deep * 0.55, self.foot), (deep * 0.55, top * 0.8), (0.0, top)]
        for part in (lower, upper):
            section = [(face + out * (d if d else -0.1), z) for d, z in part]
            self.m.prism("wall", section, along, at - 0.32, at + 0.32)

    def pier(
        self, axis: str, at: float, face: float, out: int, width: float,
        steps: list[tuple[float, float, float]],
    ) -> None:  # fmt: skip
        """A buttress in any number of steps: (depth, height in front, height at the wall)."""
        along = "y" if axis == "x" else "x"
        for deep, front, back in steps:
            section = [(face - 0.1 * out, self.foot), (face + out * deep, self.foot),
                       (face + out * deep, front), (face - 0.1 * out, back)]  # fmt: skip
            self.m.prism("wall", section, along, at - width / 2, at + width / 2)
