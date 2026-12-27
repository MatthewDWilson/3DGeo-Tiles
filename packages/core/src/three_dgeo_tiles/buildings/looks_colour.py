# SPDX-License-Identifier: AGPL-3.0-or-later
"""Colours a look gives relative to the wall colour (ADR 0115): trim, frames and joints.

Shared by the building gallery and the facade drawing, so that a product shows what the
gallery shows.
"""

from __future__ import annotations

import colorsys
from collections.abc import Mapping, Sequence
from typing import Any

#: The lightness shift of trim whose look gives none (ADR 0115).
TRIM_DEFAULT = 0.25


def rgb_of(colour: str) -> tuple[float, float, float]:
    return int(colour[1:3], 16) / 255, int(colour[3:5], 16) / 255, int(colour[5:7], 16) / 255


def hex_of(rgb: Sequence[float]) -> str:
    r, g, b = (round(255 * min(max(float(v), 0.0), 1.0)) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def shifted(rgb: Sequence[float], lightness: float) -> tuple[float, float, float]:
    """``rgb`` with its HLS lightness moved by ``lightness`` (ADR 0115: trim, frames and
    joints are given relative to the wall colour)."""
    h, li, s = colorsys.rgb_to_hls(*rgb)
    return colorsys.hls_to_rgb(h, min(max(li + lightness, 0.0), 1.0), s)


def tone(
    spec: Mapping[str, Any] | None, wall: Sequence[float], default: float
) -> tuple[float, float, float]:
    """A trim or frame colour: a fixed ``colour``, else the wall colour shifted by
    ``lightness`` (``default`` without a spec)."""
    if spec and "colour" in spec:
        return rgb_of(spec["colour"])
    return shifted(wall, float((spec or {}).get("lightness", default)))
