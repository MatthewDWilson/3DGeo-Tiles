"""Shapes for square-built buildings: boxes, plates on walls, windows. Used by the models
of single buildings (ADR 0156)."""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model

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
