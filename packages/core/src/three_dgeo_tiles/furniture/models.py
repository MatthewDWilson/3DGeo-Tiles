# SPDX-License-Identifier: AGPL-3.0-or-later
"""Street-furniture models, generated here (ADR 0112).

Each model is in glTF axes (y up) and in metres at its real size, with its base at the
origin. Its front is +z: a lamp's arm reaches towards +z, and a bench or shelter is used
from the +z side. Faces are flat-shaded and untextured; a part's name is its material in
:data:`MATERIALS`.

The models are made of boxes and eight-sided posts only, so each stays within the
triangle budget in ``library/models.json``.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.instancing import Model, Part

LIBRARY_ID = "furniture"
LIBRARY_DIR = Path(__file__).parent / "library"
LIBRARY_VERSION = (LIBRARY_DIR / "VERSION").read_text(encoding="utf-8").strip()
MODELS_PATH = LIBRARY_DIR / "models.json"

#: The licence of the models made here: CC BY 4.0, as for the tree library's own models
#: (the owner on hub #47, ADR 0111).
MODEL_LICENCE = "CC-BY-4.0 (3DGeo-Tiles furniture library, generated here)"
MODEL_SOURCE = "three_dgeo_tiles.furniture.models"

#: The materials table for ``instancing.instanced_glb(materials=...)``: flat colours.
MATERIALS: dict[str, dict[str, Any]] = {
    "steel": {"texture": None, "alpha": False, "color": [0.62, 0.64, 0.65, 1.0]},
    "dark": {"texture": None, "alpha": False, "color": [0.16, 0.22, 0.19, 1.0]},
    "timber": {"texture": None, "alpha": False, "color": [0.42, 0.33, 0.24, 1.0]},
    "lamp": {"texture": None, "alpha": False, "color": [0.92, 0.91, 0.84, 1.0]},
    "panel": {"texture": None, "alpha": False, "color": [0.66, 0.74, 0.78, 1.0]},
    "sign": {"texture": None, "alpha": False, "color": [0.95, 0.76, 0.12, 1.0]},
    # Road signs (ADR 0121): the red and the white of a give-way or stop sign.
    "sign_red": {"texture": None, "alpha": False, "color": [0.72, 0.08, 0.08, 1.0]},
    "sign_white": {"texture": None, "alpha": False, "color": [0.93, 0.93, 0.91, 1.0]},
    # Traffic signals (ADR 0122): the three lenses, unlit, and the yellow of a US housing.
    "lens_red": {"texture": None, "alpha": False, "color": [0.70, 0.10, 0.08, 1.0]},
    "lens_amber": {"texture": None, "alpha": False, "color": [0.85, 0.55, 0.08, 1.0]},
    "lens_green": {"texture": None, "alpha": False, "color": [0.10, 0.55, 0.28, 1.0]},
    "signal_yellow": {"texture": None, "alpha": False, "color": [0.88, 0.70, 0.10, 1.0]},
    # Small street objects (ADR 0124): the green of a bin.
    "bin_green": {"texture": None, "alpha": False, "color": [0.16, 0.36, 0.22, 1.0]},
    # Gates and blocks across a way (ADR 0125): the grey of a concrete block.
    "concrete": {"texture": None, "alpha": False, "color": [0.66, 0.65, 0.62, 1.0]},
    # Overhead wires (ADR 0123): not a model's material; the wires are a mesh of their own.
    "wire": {"texture": None, "alpha": False, "color": [0.10, 0.10, 0.11, 1.0]},
    # Parked cars (ADR 0116): one body material per paint colour, and one dark
    # material for the glass and the tyres (a third material costs 0.6 KB per model per tile).
    "glass": {"texture": None, "alpha": False, "color": [0.10, 0.13, 0.16, 1.0]},
    "paint_white": {"texture": None, "alpha": False, "color": [0.90, 0.90, 0.88, 1.0]},
    "paint_silver": {"texture": None, "alpha": False, "color": [0.62, 0.64, 0.66, 1.0]},
    "paint_grey": {"texture": None, "alpha": False, "color": [0.33, 0.35, 0.37, 1.0]},
    "paint_black": {"texture": None, "alpha": False, "color": [0.08, 0.08, 0.09, 1.0]},
    "paint_blue": {"texture": None, "alpha": False, "color": [0.14, 0.24, 0.42, 1.0]},
    "paint_red": {"texture": None, "alpha": False, "color": [0.55, 0.10, 0.09, 1.0]},
}

SIDES = 8  # of a round post

Quad = tuple[Sequence[float], Sequence[float], Sequence[float], Sequence[float]]


class _Mesh:
    """Flat-shaded faces gathered per material."""

    def __init__(self) -> None:
        self._faces: dict[str, list[npt.NDArray[np.float64]]] = {}

    def face(self, material: str, corners: Sequence[Sequence[float]]) -> None:
        """A flat polygon, counter-clockwise seen from outside."""
        self._faces.setdefault(material, []).append(np.asarray(corners, dtype=np.float64))

    def box(self, material: str, lo: Sequence[float], hi: Sequence[float]) -> None:
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        quads: tuple[Quad, ...] = (
            ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),  # +z
            ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),  # -z
            ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),  # +x
            ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),  # -x
            ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)),  # +y
            ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),  # -y
        )
        for q in quads:
            self.face(material, q)

    def post(
        self,
        material: str,
        y0: float,
        y1: float,
        r0: float,
        r1: float | None = None,
        *,
        x: float = 0.0,
        z: float = 0.0,
        base: bool = False,
    ) -> None:
        """An upright eight-sided post from ``y0`` (radius ``r0``) to ``y1`` (``r1``),
        with a top cap, and a bottom one with ``base`` (when it does not stand on the
        ground)."""
        r1 = r0 if r1 is None else r1
        ang = [2 * math.pi * k / SIDES for k in range(SIDES)]
        # counter-clockwise seen from above is +z towards +x: (sin, cos)
        lo = [(x + r0 * math.sin(a), y0, z + r0 * math.cos(a)) for a in ang]
        hi = [(x + r1 * math.sin(a), y1, z + r1 * math.cos(a)) for a in ang]
        for k in range(SIDES):
            j = (k + 1) % SIDES
            self.face(material, (lo[k], lo[j], hi[j], hi[k]))
        self.face(material, hi)
        if base:
            self.face(material, lo[::-1])

    def parts(self) -> tuple[Part, ...]:
        out = []
        for material in sorted(self._faces):
            pos: list[npt.NDArray[np.float64]] = []
            nrm: list[npt.NDArray[np.float64]] = []
            idx: list[int] = []
            n = 0
            for f in self._faces[material]:
                normal = np.cross(f[1] - f[0], f[2] - f[0])
                normal = normal / np.linalg.norm(normal)
                pos.append(f)
                nrm.append(np.tile(normal, (len(f), 1)))
                for k in range(1, len(f) - 1):  # a fan
                    idx += [n, n + k, n + k + 1]
                n += len(f)
            out.append(
                Part(
                    material,
                    np.concatenate(pos).astype("<f4"),
                    np.concatenate(nrm).astype("<f4"),
                    np.zeros((n, 2), dtype="<f4"),
                    np.asarray(idx, dtype="<u4"),
                )
            )
        return tuple(out)


def _model(name: str, mesh: _Mesh) -> Model:
    return Model(name, mesh.parts(), licence=MODEL_LICENCE, source=MODEL_SOURCE)


def street_lamp() -> Model:
    """A road lamp: an 8 m tapered post, a 1.5 m arm towards the road (+z), a lantern."""
    m = _Mesh()
    m.post("steel", 0.0, 8.0, 0.09, 0.06)
    m.box("steel", (-0.04, 7.9, 0.0), (0.04, 7.98, 1.5))
    m.box("dark", (-0.14, 7.82, 1.0), (0.14, 7.9, 1.7))
    m.box("lamp", (-0.11, 7.8, 1.05), (0.11, 7.82, 1.65))
    return _model("street_lamp", m)


def path_lamp() -> Model:
    """A post-top lamp for paths and squares: a 4.6 m post and a lantern on top."""
    m = _Mesh()
    m.post("dark", 0.0, 4.6, 0.06, 0.05)
    m.post("lamp", 4.6, 4.95, 0.16, 0.2, base=True)
    m.post("dark", 4.95, 5.0, 0.24, 0.06, base=True)
    return _model("path_lamp", m)


def power_pole() -> Model:
    """A 9 m timber pole with one cross-arm (along x). No wires."""
    m = _Mesh()
    m.post("timber", 0.0, 9.0, 0.14, 0.1)
    m.box("timber", (-1.1, 8.3, -0.05), (1.1, 8.42, 0.05))
    for x in (-1.0, 0.0, 1.0):
        m.box("steel", (x - 0.03, 8.42, -0.03), (x + 0.03, 8.56, 0.03))
    return _model("power_pole", m)


def bench() -> Model:
    """A 1.8 m bench: timber seat and back on two steel frames. The sitter faces +z."""
    m = _Mesh()
    m.box("timber", (-0.9, 0.42, -0.2), (0.9, 0.47, 0.25))
    m.box("timber", (-0.9, 0.55, -0.25), (0.9, 0.9, -0.21))
    for x in (-0.7, 0.7):
        m.box("steel", (x - 0.025, 0.0, -0.25), (x + 0.025, 0.9, -0.2))
        m.box("steel", (x - 0.025, 0.0, 0.17), (x + 0.025, 0.42, 0.22))
        m.box("steel", (x - 0.025, 0.37, -0.2), (x + 0.025, 0.42, 0.17))
    return _model("bench", m)


def bollard() -> Model:
    """A 0.9 m post, slightly tapered."""
    m = _Mesh()
    m.post("dark", 0.0, 0.9, 0.085, 0.07)
    return _model("bollard", m)


def waste_basket() -> Model:
    """A round litter bin, 0.9 m tall, on a short foot."""
    m = _Mesh()
    m.box("steel", (-0.07, 0.0, -0.07), (0.07, 0.1, 0.07))
    m.post("dark", 0.1, 0.85, 0.24, 0.26)  # its underside, 0.1 m up, is left open
    m.post("dark", 0.85, 0.9, 0.27, 0.2)
    return _model("waste_basket", m)


def bus_stop() -> Model:
    """A bus-stop pole with a flag sign, facing +z."""
    m = _Mesh()
    m.post("steel", 0.0, 2.7, 0.035)
    m.box("sign", (0.035, 2.2, -0.015), (0.485, 2.65, 0.015))
    return _model("bus_stop", m)


def _plate(
    m: _Mesh, outline: Sequence[tuple[float, float]], inner: float, rim: str, face: str
) -> None:
    """A flat sign plate on a post, facing +z: ``outline`` (x, y), counter-clockwise seen
    from the front, in the ``rim`` colour; the same shape shrunk to ``inner`` about its
    centre in the ``face`` colour, just in front; a steel back."""
    z = 0.04
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)
    m.face(rim, [(x, y, z) for x, y in outline])
    m.face(face, [(cx + (x - cx) * inner, cy + (y - cy) * inner, z + 0.004) for x, y in outline])
    m.face("steel", [(x, y, z - 0.004) for x, y in reversed(outline)])


def give_way_sign() -> Model:
    """A give-way sign: a 0.9 m triangle, point down, red with a white centre, on a
    2.6 m post. It faces +z."""
    m = _Mesh()
    m.post("steel", 0.0, 2.6, 0.03)
    _plate(m, [(-0.45, 2.6), (0.0, 1.82), (0.45, 2.6)], 0.6, "sign_red", "sign_white")
    return _model("give_way_sign", m)


def stop_sign() -> Model:
    """A stop sign: a red octagon 0.75 m across with a white rim, on a 2.7 m post. It
    faces +z. No lettering."""
    m = _Mesh()
    m.post("steel", 0.0, 2.7, 0.03)
    r = 0.375 / math.cos(math.pi / 8)
    ring = [
        (
            r * math.cos(math.pi / 8 + k * math.pi / 4),
            2.3 + r * math.sin(math.pi / 8 + k * math.pi / 4),
        )
        for k in range(8)
    ]
    _plate(m, ring, 0.9, "sign_white", "sign_red")
    return _model("stop_sign", m)


def _signal_head(
    m: _Mesh, body: str, x: float, y: float, z: float, size: float = 0.2, across: bool = False
) -> None:
    """A three-lens signal head facing +z: a ``body`` box whose bottom centre is at
    (``x``, ``y``) and whose back is at ``z``, with red, amber and green lenses ``size``
    across on its front. Red is on top, or at -x with ``across`` (a head lying on its
    side)."""
    long, short, depth = 3 * size + 0.14, size + 0.1, 0.18
    w, h = (long, short) if across else (short, long)
    m.box(body, (x - w / 2, y, z), (x + w / 2, y + h, z + depth))
    r, front = size / 2, z + depth + 0.004
    for k, lens in enumerate(("lens_red", "lens_amber", "lens_green")):
        step = (size + 0.02) * (k - 1)
        cx, cy = (x + step, y + h / 2) if across else (x, y + h / 2 - step)
        m.face(
            lens,
            [
                (cx + r * math.cos(math.pi / 8 + j * math.pi / 4),
                 cy + r * math.sin(math.pi / 8 + j * math.pi / 4), front)
                for j in range(8)
            ],
        )  # fmt: skip


def traffic_signal() -> Model:
    """A generic traffic signal: a 3.4 m dark post beside the road with one three-lens
    head on top, facing +z."""
    m = _Mesh()
    m.post("dark", 0.0, 2.7, 0.06)
    _signal_head(m, "dark", 0.0, 2.7, -0.09)
    return _model("traffic_signal", m)


def _mast_arm_signal(name: str, side: float) -> Model:
    """A 6 m steel pole with a mast arm reaching 7 m to ``side`` (-1: towards -x, the
    driver's left; 1: the driver's right) and two yellow heads hanging from it."""
    m = _Mesh()
    m.post("steel", 0.0, 6.0, 0.13, 0.1)
    m.box("steel", (min(0.0, 7.0 * side), 5.6, -0.06), (max(0.0, 7.0 * side), 5.72, 0.06))
    for x in (3.2, 6.4):
        _signal_head(m, "signal_yellow", x * side, 4.6, -0.09, size=0.3)
    return _model(name, m)


def traffic_signal_us() -> Model:
    """A signal as in the USA: a 6 m steel pole with a mast arm reaching 7 m over the
    road (towards -x, the driver's left where traffic keeps right) and two yellow
    heads hanging from it, facing +z."""
    return _mast_arm_signal("traffic_signal_us", -1.0)


def traffic_signal_us_left() -> Model:
    """``traffic_signal_us`` mirrored, for a region that keeps left: the arm reaches
    towards +x, the driver's right, which is over the road there."""
    return _mast_arm_signal("traffic_signal_us_left", 1.0)


def traffic_signal_fr() -> Model:
    """A signal as in France: a 3.4 m post with the main head on a black backboard
    with a white edge, and a small repeater head at the driver's eye height. It faces
    +z."""
    m = _Mesh()
    m.post("dark", 0.0, 2.45, 0.05)
    m.box("sign_white", (-0.3, 2.37, -0.1), (0.3, 3.4, -0.09))
    m.box("dark", (-0.27, 2.4, -0.09), (0.27, 3.37, -0.08))
    _signal_head(m, "dark", 0.0, 2.5, -0.08)
    _signal_head(m, "dark", 0.0, 1.25, 0.05, size=0.08)
    return _model("traffic_signal_fr", m)


def fire_hydrant() -> Model:
    """A red pillar hydrant, 0.72 m tall, with two side outlets and one facing +z."""
    m = _Mesh()
    m.post("sign_red", 0.0, 0.05, 0.13)
    m.post("sign_red", 0.05, 0.62, 0.09)
    m.post("sign_red", 0.62, 0.72, 0.11, 0.05, base=True)
    m.box("sign_red", (-0.16, 0.42, -0.04), (0.16, 0.5, 0.04))
    m.box("sign_red", (-0.05, 0.38, 0.08), (0.05, 0.48, 0.17))
    return _model("fire_hydrant", m)


def fire_hydrant_plate() -> Model:
    """An underground hydrant as it shows at the surface: a yellow cover plate, 0.4 m
    square, as in New Zealand, Britain, Ireland and Australia."""
    m = _Mesh()
    m.box("sign", (-0.2, 0.0, -0.2), (0.2, 0.02, 0.2))
    return _model("fire_hydrant_plate", m)


def _slot(m: _Mesh, half: float, y: float, z: float) -> None:
    """A dark posting slot ``2 * half`` wide on a front at ``z``."""
    m.box("dark", (-half, y, z), (half, y + 0.03, z + 0.006))


def post_box() -> Model:
    """A red post box on a post, 1.45 m tall, its slot facing +z."""
    m = _Mesh()
    m.post("dark", 0.0, 0.9, 0.05)
    m.box("sign_red", (-0.22, 0.9, -0.16), (0.22, 1.45, 0.16))
    _slot(m, 0.14, 1.28, 0.16)
    return _model("post_box", m)


def post_box_us() -> Model:
    """A blue collection box as in the USA: a wide body on four short legs with a
    stepped, rounded top, 1.18 m tall, facing +z."""
    m = _Mesh()
    for x in (-0.25, 0.21):
        for z in (-0.22, 0.18):
            m.box("dark", (x, 0.0, z), (x + 0.04, 0.12, z + 0.04))
    m.box("paint_blue", (-0.28, 0.12, -0.25), (0.28, 1.0, 0.25))
    m.box("paint_blue", (-0.28, 1.0, -0.18), (0.28, 1.12, 0.18))
    m.box("paint_blue", (-0.28, 1.12, -0.09), (0.28, 1.18, 0.09))
    _slot(m, 0.2, 0.9, 0.25)
    return _model("post_box_us", m)


def post_box_yellow() -> Model:
    """A yellow post box on a pedestal, 1.35 m tall, as in France, Germany and much of
    Europe. Its slot faces +z."""
    m = _Mesh()
    m.box("dark", (-0.12, 0.0, -0.1), (0.12, 0.7, 0.1))
    m.box("sign", (-0.24, 0.7, -0.17), (0.24, 1.35, 0.17))
    _slot(m, 0.16, 1.18, 0.17)
    return _model("post_box_yellow", m)


def post_box_pillar() -> Model:
    """A red pillar box as in Britain: a round pillar with a domed cap, 1.6 m tall,
    its slot facing +z."""
    m = _Mesh()
    m.post("dark", 0.0, 0.12, 0.21)
    m.post("sign_red", 0.12, 1.45, 0.2)
    m.post("sign_red", 1.45, 1.6, 0.23, 0.08, base=True)
    _slot(m, 0.07, 1.2, 0.2)
    return _model("post_box_pillar", m)


def drinking_fountain() -> Model:
    """A steel drinking fountain: a pedestal with a bowl, 0.95 m tall."""
    m = _Mesh()
    m.post("steel", 0.0, 0.85, 0.09, 0.07)
    m.post("steel", 0.85, 0.95, 0.07, 0.17, base=True)
    return _model("drinking_fountain", m)


def vending_machine() -> Model:
    """A vending machine, 1 m wide and 1.83 m tall, its dark window facing +z."""
    m = _Mesh()
    m.box("paint_white", (-0.5, 0.0, -0.4), (0.5, 1.83, 0.4))
    m.box("glass", (-0.42, 0.6, 0.4), (0.42, 1.7, 0.41))
    return _model("vending_machine", m)


def information_board() -> Model:
    """An information board: a white panel between two timber posts, 1.9 m tall,
    facing +z."""
    m = _Mesh()
    for x in (-0.62, 0.54):
        m.box("timber", (x, 0.0, -0.04), (x + 0.08, 1.9, 0.04))
    m.box("sign_white", (-0.54, 1.0, -0.02), (0.54, 1.8, 0.02))
    return _model("information_board", m)


def recycling_bin() -> Model:
    """A green recycling bin with a yellow lid, 1.05 m tall."""
    m = _Mesh()
    m.box("bin_green", (-0.3, 0.0, -0.35), (0.3, 0.95, 0.35))
    m.box("sign", (-0.32, 0.95, -0.37), (0.32, 1.05, 0.37))
    return _model("recycling_bin", m)


def waste_container() -> Model:
    """A large green waste container on wheels with a dark lid, 1.8 m long."""
    m = _Mesh()
    for x in (-0.8, 0.68):
        for z in (-0.5, 0.42):
            m.box("dark", (x, 0.0, z), (x + 0.12, 0.15, z + 0.08))
    m.box("bin_green", (-0.9, 0.15, -0.55), (0.9, 1.15, 0.55))
    m.box("dark", (-0.92, 1.15, -0.57), (0.92, 1.25, 0.57))
    return _model("waste_container", m)


def charging_station() -> Model:
    """A charging post for electric cars: a slim white pedestal, 1.45 m tall, its dark
    screen facing +z."""
    m = _Mesh()
    m.box("paint_white", (-0.12, 0.0, -0.1), (0.12, 1.45, 0.1))
    m.box("glass", (-0.09, 1.0, 0.1), (0.09, 1.3, 0.106))
    return _model("charging_station", m)


def street_cabinet() -> Model:
    """A grey street cabinet on a dark plinth, 1.1 m wide and 1.15 m tall."""
    m = _Mesh()
    m.box("dark", (-0.57, 0.0, -0.22), (0.57, 0.05, 0.22))
    m.box("steel", (-0.55, 0.05, -0.2), (0.55, 1.15, 0.2))
    return _model("street_cabinet", m)


def gate() -> Model:
    """A closed pedestrian gate across a path (along x): two timber posts 1.1 m apart
    and a steel leaf of two rails and four bars, 1.2 m tall."""
    m = _Mesh()
    for x in (-0.6, 0.5):
        m.box("timber", (x, 0.0, -0.05), (x + 0.1, 1.25, 0.05))
    for y in (0.15, 1.1):
        m.box("steel", (-0.5, y, -0.02), (0.5, y + 0.05, 0.02))
    for x in (-0.3, -0.1, 0.1, 0.3):
        m.box("steel", (x - 0.012, 0.2, -0.012), (x + 0.012, 1.1, 0.012))
    return _model("gate", m)


def gate_wide() -> Model:
    """A closed vehicle gate across a way (along x): two timber posts 3.6 m apart and a
    steel leaf of five rails and three stiles, 1.2 m tall."""
    m = _Mesh()
    for x in (-1.9, 1.78):
        m.box("timber", (x, 0.0, -0.06), (x + 0.12, 1.3, 0.06))
    for y in (0.15, 0.38, 0.61, 0.84, 1.1):
        m.box("steel", (-1.78, y, -0.02), (1.78, y + 0.05, 0.02))
    for x in (-1.76, -0.02, 1.72):
        m.box("steel", (x, 0.15, -0.022), (x + 0.04, 1.15, 0.022))
    return _model("gate_wide", m)


def lift_gate() -> Model:
    """A lowered barrier arm across a way (along x): a grey cabinet, a white arm 3.6 m
    long at 1 m with three red bands, and a rest post at its tip."""
    m = _Mesh()
    m.box("steel", (-2.05, 0.0, -0.17), (-1.7, 1.1, 0.17))
    m.box("paint_white", (-1.7, 0.95, -0.04), (1.9, 1.05, 0.04))
    for x in (-1.0, 0.1, 1.2):
        m.box("sign_red", (x, 0.945, -0.045), (x + 0.45, 1.055, 0.045))
    m.box("steel", (1.82, 0.0, -0.04), (1.9, 0.95, 0.04))
    return _model("lift_gate", m)


def barrier_block() -> Model:
    """A concrete block that closes a way to vehicles: 1 m wide (along x), 0.6 m tall,
    its top narrower than its foot."""
    m = _Mesh()
    lo = ((-0.5, 0.0, 0.3), (0.5, 0.0, 0.3), (0.5, 0.0, -0.3), (-0.5, 0.0, -0.3))
    hi = ((-0.42, 0.6, 0.22), (0.42, 0.6, 0.22), (0.42, 0.6, -0.22), (-0.42, 0.6, -0.22))
    for k in range(4):
        j = (k + 1) % 4
        m.face("concrete", (lo[k], lo[j], hi[j], hi[k]))
    m.face("concrete", hi)
    return _model("barrier_block", m)


def cycle_barrier() -> Model:
    """A staggered cycle barrier across a path (along x): two steel hoops 0.95 m wide
    and 1 m tall, one from each side, 1 m apart along the path."""
    m = _Mesh()
    for x0, z in ((-0.9, -0.5), (-0.05, 0.5)):
        for x in (x0, x0 + 0.95):
            m.post("steel", 0.0, 1.0, 0.03, x=x, z=z)
        m.box("steel", (x0 - 0.03, 0.97, z - 0.03), (x0 + 0.98, 1.03, z + 0.03))
    return _model("cycle_barrier", m)


def _hoop(m: _Mesh, z: float) -> None:
    for x in (-0.35, 0.35):
        m.post("steel", 0.0, 0.78, 0.025, x=x, z=z)
    m.box("steel", (-0.375, 0.75, z - 0.025), (0.375, 0.8, z + 0.025))


def bike_stand() -> Model:
    """One bicycle stand: a steel hoop 0.75 m wide and 0.8 m tall, for two bicycles."""
    m = _Mesh()
    _hoop(m, 0.0)
    return _model("bike_stand", m)


def bike_rack() -> Model:
    """Three bicycle stands in a row, 0.9 m apart, for six bicycles."""
    m = _Mesh()
    for z in (-0.9, 0.0, 0.9):
        _hoop(m, z)
    return _model("bike_rack", m)


def bus_shelter() -> Model:
    """A three-sided shelter, 3.2 m by 1.5 m, open towards +z, with a bench inside."""
    m = _Mesh()
    for x in (-1.55, 1.55):
        for z in (-0.7, 0.7):
            m.box("dark", (x - 0.04, 0.0, z - 0.04), (x + 0.04, 2.4, z + 0.04))
    m.box("dark", (-1.7, 2.4, -0.85), (1.7, 2.48, 0.9))
    m.box("panel", (-1.51, 0.25, -0.71), (1.51, 2.3, -0.69))
    for x in (-1.55, 1.55):
        m.box("panel", (x - 0.01, 0.25, -0.66), (x + 0.01, 2.3, 0.66))
    m.box("timber", (-1.2, 0.42, -0.62), (1.2, 0.47, -0.27))
    for x in (-1.0, 1.0):
        m.box("steel", (x - 0.025, 0.0, -0.6), (x + 0.025, 0.42, -0.3))
    return _model("bus_shelter", m)


#: Car body shapes (ADR 0116): length, width and height, the body's top, and where the
#: cabin starts and ends along the car (0 is the rear, 1 the front), and how far the
#: rear window and the windscreen lean in at the roof; in metres.
CAR_SHAPES: dict[str, dict[str, float]] = {
    "hatch": {
        "l": 3.9,
        "w": 1.72,
        "h": 1.48,
        "body": 0.85,
        "c0": 0.02,
        "c1": 0.70,
        "r0": 0.30,
        "r1": 0.50,
    },
    "sedan": {
        "l": 4.6,
        "w": 1.80,
        "h": 1.45,
        "body": 0.85,
        "c0": 0.20,
        "c1": 0.70,
        "r0": 0.45,
        "r1": 0.50,
    },
    "suv": {
        "l": 4.6,
        "w": 1.85,
        "h": 1.70,
        "body": 0.98,
        "c0": 0.02,
        "c1": 0.72,
        "r0": 0.25,
        "r1": 0.50,
    },
    "ute": {
        "l": 5.3,
        "w": 1.85,
        "h": 1.80,
        "body": 1.02,
        "c0": 0.38,
        "c1": 0.74,
        "r0": 0.10,
        "r1": 0.45,
    },
    "van": {
        "l": 5.0,
        "w": 1.90,
        "h": 1.95,
        "body": 1.05,
        "c0": 0.01,
        "c1": 0.84,
        "r0": 0.05,
        "r1": 0.35,
    },
}
CAR_COLOURS = ("white", "silver", "grey", "black", "blue", "red")
WHEEL_M = 0.64  # tyre diameter
WHEEL_SIDES = 8
#: How far the bonnet's leading edge and the boot's trailing edge sit below the
#: beltline, by shape (m). A van's short bonnet drops steeply; a ute's tray is level.
CAR_NOSE_DROP = {"hatch": 0.14, "sedan": 0.13, "suv": 0.12, "ute": 0.10, "van": 0.28}
CAR_TAIL_DROP = {"hatch": 0.0, "sedan": 0.06, "suv": 0.0, "ute": 0.12, "van": 0.0}
_CAR_FLOOR_M = 0.20  # the underside
_CAR_SILL_M = 0.34  # where the bumpers turn under
_CAR_ROUND_M = 0.10  # the chamfer of the bonnet's and the boot's edge


def _strip(
    m: _Mesh,
    lo0: Sequence[float],
    lo1: Sequence[float],
    hi0: Sequence[float],
    hi1: Sequence[float],
    breaks: Sequence[float],
    materials: Sequence[str],
) -> None:
    """The flat quad lo0-lo1-hi1-hi0 (counter-clockwise from outside) cut across
    into pieces at ``breaks`` (shares of its length), each in its own material."""
    a0, a1, b0, b1 = (np.asarray(v, dtype=np.float64) for v in (lo0, lo1, hi0, hi1))
    for t0, t1, mat in zip(breaks[:-1], breaks[1:], materials, strict=True):
        quad = (a0 + t0 * (a1 - a0), a0 + t1 * (a1 - a0), b0 + t1 * (b1 - b0), b0 + t0 * (b1 - b0))
        m.face(mat, np.stack(quad).tolist())


def car(shape: str, colour: str) -> Model:
    """A parked car, generic and of no make (ADR 0116, reshaped in ADR 0140):

    - a body with a bonnet that slopes down to a chamfered nose, a chamfered tail and
      bumpers that turn under;
    - a cabin of leaning windows between painted pillars, with a chamfered roof edge;
    - four eight-sided wheels in dark wheel arches.

    Two materials, the paint and one dark one for glass, tyres and arches. Its front
    is +z and it stands centred on the origin."""
    d = CAR_SHAPES[shape]
    length, half = d["l"], d["w"] / 2
    paint = f"paint_{colour}"
    z0, z1 = -length / 2, length / 2
    belt, top = d["body"], d["h"]
    c0, c1 = z0 + d["c0"] * length, z0 + d["c1"] * length
    nose, tail = belt - CAR_NOSE_DROP[shape], belt - CAR_TAIL_DROP[shape]
    m = _Mesh()

    # The body: a side profile (z, y), convex, counter-clockwise seen from -x, pushed
    # across the car's width.
    profile = [
        (z0 + 0.06, _CAR_FLOOR_M),
        (z1 - 0.06, _CAR_FLOOR_M),
        (z1, _CAR_SILL_M),
        (z1, nose - _CAR_ROUND_M),
        (z1 - _CAR_ROUND_M, nose),
        (c1, belt),
        (c0, belt),
        (min(z0 + _CAR_ROUND_M, c0), tail),
        (z0, tail - _CAR_ROUND_M),
        (z0, _CAR_SILL_M),
    ]
    ring = [profile[0]]
    for pt in profile[1:]:
        if math.dist(pt, ring[-1]) > 1e-6:
            ring.append(pt)
    n = len(ring)
    m.face(paint, [(-half, y, z) for z, y in ring])
    m.face(paint, [(half, y, z) for z, y in reversed(ring)])
    for k in range(n):
        (za, ya), (zb, yb) = ring[k], ring[(k + 1) % n]
        m.face(paint, ((half, ya, za), (half, yb, zb), (-half, yb, zb), (-half, ya, za)))

    # The cabin: windows that lean in to a glass line, then a painted chamfer to the roof.
    inset, lean, edge, drop = 0.06, 0.11, 0.05, 0.06
    r0, r1 = d["r0"], d["r1"]
    f = (top - drop - belt) / (top - belt)  # the glass line's share of the cabin's height

    def rect(y: float, x: float, za: float, zb: float) -> list[tuple[float, float, float]]:
        return [(-x, y, za), (x, y, za), (x, y, zb), (-x, y, zb)]

    lo = rect(belt, half - inset, c0, c1)
    mid = rect(top - drop, half - inset - lean, c0 + f * r0, c1 - f * r1)
    hi = rect(top, half - inset - lean - edge, c0 + r0 + edge, c1 - r1 - edge)
    side = ((0.0, 0.05, 0.47, 0.53, 0.95, 1.0), (paint, "glass", paint, "glass", paint))
    end = ((0.0, 0.04, 0.96, 1.0), (paint, "glass", paint))
    for i in range(4):
        j = (i + 1) % 4
        breaks, mats = end if i % 2 == 0 else side
        _strip(m, lo[j], lo[i], mid[j], mid[i], breaks, mats)
        m.face(paint, (mid[j], mid[i], hi[i], hi[j]))
    m.face(paint, hi[::-1])

    # Wheels: eight-sided, their axis across the car, standing 1 cm proud of a dark arch.
    r = WHEEL_M / 2
    ang = [2 * math.pi * k / WHEEL_SIDES for k in range(WHEEL_SIDES)]
    for zc in (z0 + 0.19 * length, z1 - 0.17 * length):
        for s in (-1.0, 1.0):
            xo, xi = s * (half + 0.012), s * (half - 0.2)
            rim = [(r + r * math.cos(a), zc + r * math.sin(a)) for a in ang]
            if s < 0:  # counter-clockwise seen from outside
                rim = rim[::-1]
            m.face("glass", [(xo, y, z) for y, z in rim])
            for k in range(WHEEL_SIDES):
                (ya, za), (yb, zb) = rim[k], rim[(k + 1) % WHEEL_SIDES]
                m.face("glass", ((xo, yb, zb), (xo, ya, za), (xi, ya, za), (xi, yb, zb)))
            # the arch: the part of a wider circle that is above the floor
            ra, xa = r + 0.07, s * (half + 0.004)
            a0 = math.asin((_CAR_FLOOR_M - r) / ra)
            arc = [a0 + (math.pi - 2 * a0) * k / 6 for k in range(7)]
            arch = [(r + ra * math.sin(a), zc + ra * math.cos(a)) for a in arc]
            if s > 0:
                arch = arch[::-1]
            m.face("glass", [(xa, y, z) for y, z in arch])
    return _model(f"car_{shape}_{colour}", m)


def _car_maker(shape: str, colour: str) -> Callable[[], Model]:
    return lambda: car(shape, colour)


#: Every model of the library, by name.
GENERATED_MODELS: dict[str, Callable[[], Model]] = {
    **{f"car_{sh}_{c}": _car_maker(sh, c) for sh in CAR_SHAPES for c in CAR_COLOURS},
    "bench": bench,
    "bike_rack": bike_rack,
    "bike_stand": bike_stand,
    "gate": gate,
    "gate_wide": gate_wide,
    "lift_gate": lift_gate,
    "barrier_block": barrier_block,
    "cycle_barrier": cycle_barrier,
    "bollard": bollard,
    "bus_shelter": bus_shelter,
    "bus_stop": bus_stop,
    "charging_station": charging_station,
    "drinking_fountain": drinking_fountain,
    "fire_hydrant": fire_hydrant,
    "fire_hydrant_plate": fire_hydrant_plate,
    "give_way_sign": give_way_sign,
    "information_board": information_board,
    "path_lamp": path_lamp,
    "post_box": post_box,
    "post_box_pillar": post_box_pillar,
    "post_box_us": post_box_us,
    "post_box_yellow": post_box_yellow,
    "power_pole": power_pole,
    "recycling_bin": recycling_bin,
    "stop_sign": stop_sign,
    "street_cabinet": street_cabinet,
    "street_lamp": street_lamp,
    "traffic_signal": traffic_signal,
    "traffic_signal_fr": traffic_signal_fr,
    "traffic_signal_us": traffic_signal_us,
    "traffic_signal_us_left": traffic_signal_us_left,
    "vending_machine": vending_machine,
    "waste_basket": waste_basket,
    "waste_container": waste_container,
}


SIGNALS_PATH = LIBRARY_DIR / "signals.json"


def signal_models() -> Mapping[str, Any]:
    """``library/signals.json``: the signal model by country (ADR 0122)."""
    doc: Mapping[str, Any] = json.loads(SIGNALS_PATH.read_text(encoding="utf-8"))
    return doc


def signal_model(country: str, override: str | None = None, traffic_side: str = "right") -> str:
    """The signal model for a region's ``country`` (ISO 3166-1 alpha-2): the style's
    ``override``, or the country's entry of ``signals.json``, or its default. Where the
    region keeps left, a model with a ``keep_left`` entry gives way to its mirror image,
    so that a mast arm reaches over the road."""
    doc = signal_models()
    name = override or doc["by_country"].get(country.upper(), doc["default"])
    if name in GENERATED_MODELS and traffic_side == "left":
        name = doc["keep_left"].get(name, name)
    if name not in GENERATED_MODELS:
        raise ValueError(f"furniture: unknown signal model {name!r}")
    return str(name)


COUNTRIES_PATH = LIBRARY_DIR / "countries.json"


def country_models() -> Mapping[str, Mapping[str, str]]:
    """``library/countries.json``: for a model, the model that stands for it in a
    country (ADR 0124)."""
    doc = json.loads(COUNTRIES_PATH.read_text(encoding="utf-8"))
    models: Mapping[str, Mapping[str, str]] = doc["models"]
    return models


def country_model(model: str, country: str) -> str:
    """``model`` as it looks in a region's ``country`` (ISO 3166-1 alpha-2): the entry
    of ``countries.json``, or ``model`` itself. A style that names a country's model
    directly keeps it everywhere, since only the general names have entries."""
    return str(country_models().get(model, {}).get(country.upper(), model))


def model_table() -> Mapping[str, Mapping[str, Any]]:
    """``library/models.json``: per model its class, triangle budget and size."""
    doc = json.loads(MODELS_PATH.read_text(encoding="utf-8"))
    models: Mapping[str, Mapping[str, Any]] = doc["models"]
    return models


def all_models() -> list[Model]:
    """Every model, sorted by name."""
    return [GENERATED_MODELS[n]() for n in sorted(GENERATED_MODELS)]
