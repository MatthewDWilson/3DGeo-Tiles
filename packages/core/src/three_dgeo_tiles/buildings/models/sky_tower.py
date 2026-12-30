# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Sky Tower, Auckland (Craig Craig Moller, 1997).

The record beside this file, ``sky_tower.json``, gives the position, the sources and the
rights. Heights here are metres in NZVD2016, as measured; :func:`build` shifts them so
that the anchor is at 0.

**Measured** in the open 2024 Auckland LiDAR (ADR 0157 has the method):

- the shaft, a cylinder 6.02 m in radius;
- eight raking legs 1.0 m in radius, 24.4 degrees north of east and every 45 degrees on,
  and the collar that they pass through;
- the flare under the pod, the edge of the cladding, the ring with its 32 spokes, the
  roofs, the two cones, the two upper discs and the steps of the mast;
- three columns of window slots, one every 8 m, each midway between two legs.

**Read from photographs,** scaled between measured levels, because LiDAR from above sees
little of them: the bands of cladding and glass between 183 and 220 m, the glass under
the upper disc, the number of frames in the lower window row, and all colours. Expect
errors of about 1 m in height and 0.5 m in radius there.

**Simplified or left out:** cladding joints, handrails, the equipment on the roofs, most
antennas, all signs, and the night lighting. The glass drum at the foot is plain.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model

#: The anchor's height: the ground around the tower's foot, NZVD2016.
GROUND_M = 29.8
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT_M = 28.6

SHAFT_R = 6.02
LEG_AZIMUTH = 24.4
LEG_R = 1.0
RING_AZIMUTH = 1.91
SLOT_AZIMUTHS = (1.9, 46.9, 91.9)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "concrete": ("#a3a49f", 0.9),
    "concrete_stained": ("#85847d", 0.95),
    "cladding": ("#d5dade", 0.45),
    "band_dark": ("#292831", 0.4),
    "glass": ("#35525a", 0.2),
    "frame": ("#dfe2e2", 0.6),
    "steel": ("#8d9292", 0.7),
    "shadow": ("#3a3b3c", 0.95),
    "mast": ("#b3baae", 0.8),
}


def _leg_centre(z: float) -> float:
    """How far a leg's axis is from the tower's, at height ``z``."""
    return 8.42 - 0.0752 * (z - 46.5)


def build() -> Model:
    """The tower, about its axis, with the anchor height at 0."""
    m = Model("sky_tower")

    def z(*heights: float) -> tuple[float, ...]:
        return tuple(h - GROUND_M for h in heights)

    def turned(material: str, *outline: tuple[float, float], sides: int = 48) -> None:
        m.turned(material, [(r, h - GROUND_M) for r, h in outline], sides)

    def ring(material: str, *section: tuple[float, float], sides: int = 48) -> None:
        m.ring(material, [(r, h - GROUND_M) for r, h in section], sides)

    # the foot: a glass drum between the legs, and its roof
    turned("glass", (9.0, FOOT_M), (9.0, 43.5))
    turned("concrete", (9.7, 43.5), (9.7, 43.9))

    # the shaft, its legs and the collar
    turned("concrete", (SHAFT_R, 43.9), (SHAFT_R, 181.0))
    for k in range(8):
        a = math.radians(LEG_AZIMUTH + 45 * k)
        lo, hi = _leg_centre(FOOT_M), _leg_centre(92.0)
        z0, z1 = z(FOOT_M, 92.0)
        m.rod("concrete", (lo * math.cos(a), lo * math.sin(a), z0),
              (hi * math.cos(a), hi * math.sin(a), z1), LEG_R, LEG_R, 14)  # fmt: skip
    ring("concrete_stained", (5.9, 58.1), (8.70, 58.1), (8.02, 66.1), (5.9, 67.5))

    # window slots: the sills repeat every 8 m
    for az in SLOT_AZIMUTHS:
        for k in range(11):
            lo, hi = z(90.2 + 8 * k, 96.3 + 8 * k)
            m.arc("shadow", 5.8, 6.06, lo, hi, az, 8.5)

    # the flare: eight ribs in line with the legs
    flare = [(5.8, 166.0), (6.05, 166.0), (6.55, 170.0), (7.1, 172.6), (7.6, 175.2),
             (8.45, 180.6), (5.8, 180.6)]  # fmt: skip
    for k in range(8):
        m.panel("concrete", [(r, h - GROUND_M) for r, h in flare], LEG_AZIMUTH + 45 * k, 1.0)

    # the pod, from the edge of the cladding to the main deck
    turned("cladding", (8.72, 180.5), (9.15, 183.0), (9.44, 186.0), (9.65, 188.5),
           (9.88, 191.5), (10.02, 194.0), (10.1, 195.4))  # fmt: skip
    turned("band_dark", (10.05, 195.4), (10.2, 200.0), (10.25, 204.2))
    turned("cladding", (10.3, 204.2), (10.45, 207.6))
    turned("glass", (10.45, 207.6), (11.3, 211.8), (12.3, 214.9))
    ring("frame", (10.3, 207.4), (10.75, 207.4), (10.8, 207.9), (10.3, 207.9))
    ring("frame", (11.0, 211.6), (11.5, 211.6), (11.55, 212.0), (11.0, 212.0))
    for k in range(16):
        post = [(10.3, 207.6), (10.7, 207.6), (11.5, 211.8), (11.1, 211.8)]
        m.panel("frame", [(r, h - GROUND_M) for r, h in post], RING_AZIMUTH + 22.5 * k, 0.4)
    ring("steel", (11.9, 214.9), (15.2, 214.9), (16.7, 215.4), (16.7, 215.8), (11.9, 215.8))
    turned("glass", (14.7, 215.8), (15.5, 219.0), (16.4, 220.8))
    turned("steel", (16.7, 220.8), (16.7, 221.8))

    # the ring around the main deck, with its spokes and the jump platform
    ring("concrete", (18.4, 221.0), (20.05, 221.2), (20.05, 221.8), (18.4, 221.8), sides=64)
    lo, hi = z(221.2, 221.75)
    for k in range(32):
        m.arc("concrete", 16.5, 18.6, lo, hi, RING_AZIMUTH + 11.25 * k, 0.6, steps=1)
    lo, hi = z(221.5, 221.85)
    m.arc("steel", 16.5, 18.6, lo, hi, 341.0, 7.5)
    # the safety rail: a hoop held by thin rods
    ring("steel", (19.3, 225.4), (19.6, 225.4), (19.6, 225.65), (19.3, 225.65), sides=64)
    lo, hi = z(225.0, 225.5)
    for k in range(32):
        a = math.radians(RING_AZIMUTH + 11.25 * k)
        c, s = math.cos(a), math.sin(a)
        m.rod("steel", (14.4 * c, 14.4 * s, lo), (19.45 * c, 19.45 * s, hi), 0.07, 0.07, 4)

    # the roof of the pod and the plant deck
    turned("shadow", (14.4, 221.8), (14.4, 224.1))
    turned("cladding", (16.4, 224.0), (16.4, 224.3), (13.6, 225.7), (13.4, 225.95))
    turned("shadow", (10.0, 225.95), (10.0, 228.9))
    turned("steel", (10.6, 228.9), (10.6, 229.4))
    turned("shadow", (7.6, 229.4), (7.6, 232.3))

    # the lower cone, the upper level and its disc
    turned("cladding", (8.72, 232.3), (6.66, 245.1))
    ring("steel", (6.4, 244.8), (8.4, 245.0), (8.4, 245.5), (6.4, 245.5))
    turned("glass", (7.5, 245.5), (8.8, 250.1))
    turned("concrete", (8.9, 250.0), (10.7, 250.5), (10.7, 250.85))

    # the upper cone and disc
    turned("cladding", (5.58, 250.85), (3.68, 261.7))
    turned("concrete", (4.2, 261.6), (6.1, 262.1), (6.1, 262.42), sides=32)

    # the mast
    turned("mast", (2.02, 262.42), (2.02, 275.6), (1.5, 275.9), (1.5, 299.6), sides=20)
    turned("steel", (2.75, 299.6), (2.75, 300.0), sides=20)
    turned("mast", (0.94, 300.0), (0.94, 318.7), sides=14)
    turned("steel", (2.9, 318.7), (2.9, 319.05), sides=16)
    turned("mast", (0.5, 319.05), (0.5, 332.8), sides=10)
    turned("steel", (1.7, 332.8), (1.7, 333.1), sides=12)
    turned("mast", (0.28, 333.1), (0.2, 355.2), sides=8)
    # antennas: panels on the lower mast, crossed rods on the top
    for az in (22.0, 100.0, 290.0, 330.0):
        for k in range(7):
            panel = [(1.4, 277.4 + 3.1 * k), (2.45, 277.4 + 3.1 * k), (2.45, 279.9 + 3.1 * k),
                     (1.4, 279.9 + 3.1 * k)]  # fmt: skip
            m.panel("steel", [(r, h - GROUND_M) for r, h in panel], az, 0.25)
    for k in range(7):
        for az in (5.0, 95.0):
            a, (h,) = math.radians(az), z(336.0 + 2.8 * k)
            c, s = 1.8 * math.cos(a), 1.8 * math.sin(a)
            m.rod("steel", (-c, -s, h), (c, s, h), 0.09, 0.09, 4)
    return m
