# SPDX-License-Identifier: AGPL-3.0-or-later
"""Water lines as narrow channels (ADR 0023)."""

from __future__ import annotations

import shapely

from three_dgeo_tiles.surfaces import non_overlapping
from three_dgeo_tiles.water.stage import channel_width, channels

WIDTHS = {"stream": 3.0, "ditch": 1.5, "default": 2.0}


def test_width_by_class_with_default() -> None:
    assert channel_width("stream", WIDTHS) == 3.0
    assert channel_width("weird", WIDTHS) == 2.0
    assert channel_width(None, WIDTHS) == 2.0


def test_channels_buffer_clip_and_yield_to_polygons() -> None:
    aoi = shapely.box(0, 0, 100, 100)
    recs = {
        "w-pond": {"geometry": shapely.box(60, 40, 90, 60), "class": "pond"},
        # A stream running into the pond and out of the AOI on the left.
        "w-stream": {"geometry": shapely.LineString([(-20, 50), (75, 50)]), "class": "stream"},
        "w-ditch": {"geometry": shapely.LineString([(30, 0), (30, 100)]), "class": "ditch"},
        "w-far": {"geometry": shapely.LineString([(200, 0), (300, 0)]), "class": "stream"},
    }
    lines = channels(recs, aoi, WIDTHS)
    assert [f for f, _ in lines] == ["w-ditch", "w-stream"]
    ditch = dict(lines)["w-ditch"]
    assert abs(ditch.area - 1.5 * 100) < 1e-6  # flat ends, clipped to the AOI
    placed = dict(non_overlapping([("w-pond", recs["w-pond"]["geometry"]), *lines]))
    stream = placed["w-stream"]
    # The stream stops at the pond edge and loses the crossing already taken by the ditch.
    assert stream.bounds[0] == 0 and abs(stream.bounds[2] - 60) < 1e-9
    assert abs(stream.area - 3.0 * (60 - 1.5)) < 1e-6
    assert not stream.intersects(placed["w-pond"].buffer(-1e-6))
