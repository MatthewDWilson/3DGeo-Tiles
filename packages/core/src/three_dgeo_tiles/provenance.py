# SPDX-License-Identifier: AGPL-3.0-or-later
"""Licence provenance of features (#62).

Every feature in the companion layer carries ``licence_refs``: a JSON list, sorted, of
the **source IDs in the product's source lock** whose data determine the feature's
geometry or attributes. ``ATTRIBUTION.md`` gives each source's licence and credit
line, so a feature's licences are found by looking its IDs up there.

Rules:

- the source of the feature itself (an Overture theme, the LiDAR, a 3D buildings
  source) is always listed;
- so is every raster or point cloud its heights, shape or colours were taken from
  (the DEM for ground levels, the LiDAR and DSM for building heights, the imagery
  for an observed roof colour);
- data used only to *exclude* or *move* a feature (trees inside building footprints,
  trunks off streets) are not listed;
- product-wide inputs (the geoid grid, used by every height conversion) are credited
  once in ``ATTRIBUTION.md``, not on every feature.

The upstream licence of an individual Overture record (for example Esri's CC BY 4.0
building records) stays in its ``source_properties`` (the record's ``sources``).
QA checks that every ID is in the lock (``qa.report``).
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any


def refs(*groups: Iterable[str | None] | str | None) -> str:
    """``licence_refs`` value: the sorted, de-duplicated source IDs as a JSON list.

    Each argument is a source ID, an iterable of IDs, or ``None`` (ignored)."""
    ids: set[str] = set()
    for g in groups:
        if g is None:
            continue
        if isinstance(g, str):
            ids.update(parse(g) if g.startswith("[") else [g] if g else [])
        else:
            ids.update(i for i in g if i)
    return json.dumps(sorted(ids))


def parse(value: Any) -> list[str]:
    """Source IDs of a ``licence_refs`` value (a JSON list; empty for ``None``)."""
    if value is None or value == "":
        return []
    if isinstance(value, list | tuple):
        return [str(v) for v in value]
    out = json.loads(value)
    if not isinstance(out, list):
        raise ValueError(f"licence_refs is not a JSON list: {value!r}")
    return [str(v) for v in out]


def role_ids(lock: Any, *roles: str) -> list[str]:
    """Source IDs of the lock entries with any of ``roles`` (sorted)."""
    return sorted(e.source_id for e in lock.entries if e.role in roles)


#: Height sources that claim an observation (LiDAR or a surface model). A height taken
#: from a modelled source (ADR 0097) is labelled ``model`` instead (P2-23, ADR 0108).
OBSERVED_HEIGHT_SOURCES = frozenset({"lidar_roofer", "lidar_percentile", "dsm"})


def is_modelled(lock: Any, *roles: str) -> bool:
    """True when every lock entry with one of ``roles`` is modelled, not observed
    (``version.modelled``, ADR 0097), and there is at least one."""
    entries = [e for e in lock.entries if e.role in roles]
    return bool(entries) and all((e.version or {}).get("modelled") is True for e in entries)


def height_source(observed: str, modelled: bool) -> str:
    """``observed`` (e.g. ``lidar_percentile``), or ``model`` when the heights it names
    came from a modelled source (P2-23, ADR 0108)."""
    return "model" if modelled and observed in OBSERVED_HEIGHT_SOURCES else observed


def observed_footprint(prepare: Any) -> Any:
    """The prepare stage's observed footprint (ADR 0145: where the national survey
    has data, with the modelled fallback outside), prepared for point tests; ``None``
    for a build with one source per height role."""
    out = getattr(prepare, "outputs", {}).get("observed_footprint")
    if out is None:
        return None
    import shapely

    fp = shapely.from_wkt((prepare.dir / out["file"]).read_text(encoding="utf-8"))
    shapely.prepare(fp)
    return fp


def modelled_at(footprint: Any, lock: Any, role: str, x: float, y: float) -> bool:
    """Whether heights at ``(x, y)`` came from a modelled source: outside the observed
    footprint when there is one (ADR 0145), else whether the lock's source is modelled."""
    if footprint is None:
        return is_modelled(lock, role)
    import shapely

    return not bool(shapely.contains_xy(footprint, x, y))
