"""A look's own windows on the walls (ADR 0157).

A building-style look (ADR 0115) carries a ``windows`` block: the bay and storey it
repeats in, and the window's shape, width, height and sill. The stage draws walls with
one facade texture per facade group; here a look's block becomes a facade texture of its
own, so that a church has tall, narrow, pointed windows on 8 m storeys and not the
office windows of its group.

Which looks: the landmark looks (ADR 0133, 0136). Class looks keep their group's
texture. A look glazed from side to side (``curtain``) keeps its group's texture too,
which is the glazed one.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from three_dgeo_tiles import textures

#: Bump when the drawing changes: it joins the buildings stage's fingerprint.
LOOKWIN_VERSION = "1"

#: Shapes drawn as one opening in each bay. ``none`` is plain wall.
SHAPES = frozenset({"portrait", "landscape", "square", "ribbon", "lancet", "arched", "none"})
#: How high a curved head rises, as a share of the window's width: a lancet's two arcs
#: (each centred on the other side's springing point) and a round arch's half circle.
#: The head takes at most half the window's height.
ARCH_RISE = {"lancet": 0.866, "arched": 0.5}
#: The window's top stays this far (m) below the next storey, as in the gallery.
TOP_CLEAR_M = 0.05
#: Shutters are drawn where at least this share of a look's buildings have them.
SHUTTER_SHARE = 0.5
#: A shutter is this share of the window's width, each side.
SHUTTER_WIDTH = 0.5


@dataclass(frozen=True)
class LookWall:
    """What the stage needs to draw walls with a look's windows: the texture, the cell
    it repeats in, and where its window is (shares of the bay and the storey)."""

    key: str
    jpeg: bytes
    bay_m: float
    storey_m: float
    blank: tuple[float, float]
    window_head: float
    window_span: tuple[float, float]
    window_sill: float


def drawn(windows: Mapping[str, Any] | None) -> bool:
    """Whether a ``windows`` block gets a facade texture of its own."""
    return bool(windows) and str((windows or {}).get("shape")) in SHAPES


def key_of(windows: Mapping[str, Any]) -> str:
    """A short name for what is drawn: looks with the same windows share a texture."""
    fields = ("shape", "bay_m", "storey_m", "width", "height", "sill_m", "frame_m", "panes")
    part: dict[str, Any] = {k: windows.get(k) for k in fields}
    part["shutters"] = float(windows.get("shutters") or 0.0) >= SHUTTER_SHARE
    text = json.dumps(part, sort_keys=True)
    return "look-" + hashlib.sha256(text.encode()).hexdigest()[:10]


def wall(windows: Mapping[str, Any], seed: int, contrast: float) -> LookWall:
    """The facade texture of a look's ``windows`` block (one that is :func:`drawn`)."""
    bay, storey = float(windows["bay_m"]), float(windows["storey_m"])
    key = key_of(windows)
    shape = str(windows["shape"])
    if shape == "none":
        return LookWall(
            key, textures.opening(seed, width=0.0), bay, storey, (0.5, -0.5), 0.0, (0.0, 1.0), 0.0
        )
    width = min(max(float(windows["width"]), 0.0), 0.98)
    sill = float(windows.get("sill_m", 0.0)) / storey
    top = min(sill + float(windows["height"]), 1.0 - TOP_CLEAR_M / storey)
    height = max(top - sill, 0.0)
    frame_m = float(windows.get("frame_m", 0.06))
    frame = (frame_m / bay, frame_m / storey)
    arch = 0.0
    if shape in ARCH_RISE:
        arch = min(ARCH_RISE[shape] * width * bay / storey, height / 2)
    shutter = 0.0
    if float(windows.get("shutters") or 0.0) >= SHUTTER_SHARE:
        shutter = min(SHUTTER_WIDTH * width, max((1 - width) / 2 - 2 * frame[0], 0.0))
    panes = tuple(int(n) for n in (windows.get("panes") or (1, 1)))
    jpeg = textures.opening(
        seed, width=width, height=height, sill=sill, frame=frame,
        panes=(panes[0], panes[1]), arch=arch, contrast=contrast, shutter=shutter,
        pointed=shape != "arched",
    )  # fmt: skip
    half = (1 - width) / 2
    reach = 2 * frame[0] + shutter  # the sill ledge, or the shutter
    span = (max(half - reach, 0.0), min(1 - half + reach, 1.0))
    # Plain wall: below the sill ledge where there is room, else beside the window.
    low = sill - 2.5 * frame[1]
    blank = (0.5, -low / 2) if low > 0.04 else (max(span[0] / 2, 0.01), -0.5)
    return LookWall(
        key, jpeg, bay, storey, (float(blank[0]), float(blank[1])),
        min(top + frame[1], 1.0), span, max(low, 0.0),
    )  # fmt: skip
