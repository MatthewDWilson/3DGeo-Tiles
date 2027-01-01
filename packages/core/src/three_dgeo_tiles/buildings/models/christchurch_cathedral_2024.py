# SPDX-License-Identifier: AGPL-3.0-or-later
"""ChristChurch Cathedral, Christchurch, as the survey of December 2024 found it: damaged in
the earthquakes of 2011, made safe, and with its repair paused.

It is for looking at the building's history. ``christchurch_cathedral_before_2011`` shows it
whole, is the default, and holds the parts that both share.

**Gone since 2011:** the tower and spire, the west front with its rose window, the west porch,
the vestries, all the turrets, and the roof of the north porch, which has a low cover instead.

**Measured** in the open height model of December 2024 to January 2025: which parts stand, the
nave's end, the cover over the crossing and the cover on the north porch. The parts that still
stand keep the shape that the LiDAR of 2015 and 2020 gave.

**A guess,** because no open photograph of the outside after 2022 was found: the wall that closes
the west end, the colours of the covers, how deep the crossing's cover is, and whether windows
are boarded up (they are drawn as before). The steel frames and scaffolding are left out.
"""

from __future__ import annotations

from three_dgeo_tiles.buildings.models import christchurch_cathedral_before_2011 as whole
from three_dgeo_tiles.buildings.models.mesh import Model

MATERIALS: dict[str, tuple[str, float]] = {
    **{k: v for k, v in whole.MATERIALS.items() if k not in ("spire", "copper", "louvre")},
    "cover": ("#dfe2e1", 0.7),
}
#: The nave's end in the survey, 0.3 m behind the lost west front.
WEST = -24.6


def build() -> Model:
    """What stood in December 2024, on the same anchor as the whole cathedral."""
    s = whole.Parts(Model("christchurch_cathedral_2024"))
    m = s.m
    whole.nave(s, WEST)
    whole.aisle(s, 1, WEST)
    whole.aisle(s, -1, WEST)
    whole.transepts(s)
    whole.chancel(s)
    whole.side_porch(s, -9.9, 2.4, 4.4, 8.35, -16.05)
    # the plain wall that closes the nave and its aisles
    m.prism("cover", [(-5.4, whole.FOOT), (5.4, whole.FOOT), (5.4, 14.6), (0.0, 21.9),
                      (-5.4, 14.6)], "x", WEST - 0.1, WEST + 0.3)  # fmt: skip
    # the cover over the crossing, which falls slightly to the south
    m.prism("cover", [(-6.6, 22.42), (8.4, 22.42), (8.4, 25.25), (-6.6, 23.95)], "x", 7.4, 21.4)
    # the north porch: its walls and front gable, under a low cover
    c, front = -10.0, 17.6
    s.k.body("y", c, 2.75, 7.4, 11.6, front - 0.95, front + 0.15, 0.1, 0.25)
    s.k.coping("y", c, 2.8, 7.4, 11.6, front - 0.4, front + 0.08, 0.2)
    s.light("y", c, front, 1, 1.1, 0.1, 6.6, "door", True, 0.45)
    s.light("y", c, front, 1, 0.55, 8.0, 10.1, mullion=True)
    s.w.box("wall", c - 2.65, c + 2.65, 9.0, front - 0.4, whole.FOOT, 8.0)
    m.prism("cover", [(c - 3.1, 8.0), (c + 3.1, 8.0), (c + 3.1, 8.55), (c, 9.25), (c - 3.1, 8.55)],
            "y", 9.0, front - 0.7)  # fmt: skip
    for d in (-1, 1):
        s.pier("y", c + d * 2.4, front, 1, 0.7, [(0.8, 4.4, 6.0)])
    return m.placed(whole.TURN_DEG, whole.CROSS)
