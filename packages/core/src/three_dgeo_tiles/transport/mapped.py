# SPDX-License-Identifier: AGPL-3.0-or-later
"""Lane counts and kerbside parking as mapped in OpenStreetMap (ADR 0131).

Overture drops these tags. Where the features stage wrote ``osm_tags`` (the optional
``osm_tags`` source is in the lock), each road reads the tags of the way its Overture
record names and gains three fields that the parking-strip rule (ADR 0129) reads:

- ``lanes``: the mapped number of traffic lanes;
- ``parking_left``, ``parking_right``: the value of ``parking:left`` and
  ``parking:right``, with ``parking:both`` standing for either side that has no value
  of its own. Left and right are by the direction of the way, which an Overture
  segment keeps.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from three_dgeo_tiles.features.osm import osm_ref

#: A traffic lane narrower than this (m) is not believed: the mapped lane count does not
#: fit the measured street, so the count is set aside and the mismatch counted.
MIN_LANE_M = 2.5


def derive(tags: Mapping[str, str]) -> dict[str, Any]:
    """``lanes``, ``parking_left`` and ``parking_right`` from a way's tags (only the
    ones that are mapped). A lane count that is not a whole number above zero is
    ignored."""
    out: dict[str, Any] = {}
    raw = str(tags.get("lanes", "")).strip()
    if raw.isdigit() and int(raw) > 0:
        out["lanes"] = int(raw)
    both = tags.get("parking:both")
    for side in ("left", "right"):
        value = tags.get(f"parking:{side}", both)
        if value:
            out[f"parking_{side}"] = str(value)
    return out


def apply(
    rows: Mapping[str, dict[str, Any]],
    tags_by_way: Mapping[tuple[str, int], str],
    widths: Mapping[str, float],
) -> tuple[dict[str, Any], set[str]]:
    """Set the mapped fields on the road ``rows`` in place. Returns the counts for QA
    and the ids of the roads that gained a field.

    ``tags_by_way`` maps ``("w", way id)`` to the way's tags as JSON; ``widths`` gives
    the carriageway width of each road that has one. A mapped lane count that would
    need lanes narrower than :data:`MIN_LANE_M` is not set (``lanes_too_many``): the
    width was measured, or is the mapped or class width, and is kept.
    """
    stats = dict.fromkeys(
        ("roads", "with_tags", "lanes", "lanes_too_many", "parking_left", "parking_right"), 0
    )
    changed: set[str] = set()
    for fid in sorted(rows):
        rec = rows[fid]
        if not str(fid).startswith("road:"):
            continue
        stats["roads"] += 1
        ref = osm_ref(rec.get("source_properties"), tags_by_way, "w")
        if ref is None:
            continue
        stats["with_tags"] += 1
        got = derive(json.loads(tags_by_way[(ref[0], ref[1])]))
        lanes = got.pop("lanes", None)
        if lanes is not None:
            width = widths.get(fid)
            if width is not None and lanes * MIN_LANE_M > float(width):
                stats["lanes_too_many"] += 1
            else:
                rec["lanes"] = lanes
                stats["lanes"] += 1
                changed.add(fid)
        for key, value in got.items():
            rec[key] = value
            stats[key] += 1
            changed.add(fid)
    return stats, changed
