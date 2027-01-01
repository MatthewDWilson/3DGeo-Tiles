"""Two crown colours per tree model at mid range (ADR 0101, amendment).

A tile draws each model once per colour, so a palette of six made most of the draw calls
beyond 150 m. There each model's colours are merged into a darker and a lighter one, the
same two over the whole site. The near tiles keep every colour."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

import numpy as np

from three_dgeo_tiles.vegetation import vecmath as vm

if TYPE_CHECKING:
    import numpy.typing as npt

#: The rule's version, in the vegetation fingerprint where the mid-range level is on.
VERSION = "1"
#: Weights of linear red, green and blue in the luminance (Rec. 709).
_LUMINANCE = np.array([0.2126, 0.7152, 0.0722])


def _linear(colour: str) -> npt.NDArray[np.float64]:
    v = np.array([int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _hex(linear: npt.NDArray[np.float64]) -> str:
    v = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return "#" + "".join(f"{round(float(c) * 255):02x}" for c in v)


def two_tints(trees: Mapping[str, int]) -> dict[str, str]:
    """The colour each of a model's crown colours (``#rrggbb``: its number of trees) is
    drawn in at mid range.

    The colours are put in order of luminance and cut where the trees' colours change least,
    in linear light. Each half gets its trees' mean, so the whole stays as bright."""
    colours = sorted(c for c, n in trees.items() if n > 0)
    if len(colours) <= 2:
        return {c: c for c in colours}
    rgb = np.array([_linear(c) for c in colours])
    weight = np.array([float(trees[c]) for c in colours])
    order = np.argsort(vm.dot(rgb, _LUMINANCE), kind="stable")
    best: tuple[float, dict[str, str]] | None = None
    for cut in range(1, len(order)):
        change = 0.0
        drawn: dict[str, str] = {}
        for half in (order[:cut], order[cut:]):
            share = weight[half, None]
            mean = (rgb[half] * share).sum(axis=0) / share.sum()
            change += float((share * (rgb[half] - mean) ** 2).sum())
            drawn |= {colours[i]: _hex(mean) for i in half}
        if best is None or change < best[0]:
            best = (change, drawn)
    assert best is not None
    return best[1]
