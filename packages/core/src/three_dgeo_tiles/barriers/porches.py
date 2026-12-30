# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fences and porches (review on #327): no fence runs through a porch.

The buildings stage decides where a porch, veranda, canopy or arcade stands and, when
it draws at least one, writes their footprints to ``_porches.parquet``. The barriers
stage reads that table when it is there and leaves out the piece of each fence, hedge
or wall line that lies inside a footprint. Without the table nothing here runs, so a
product without porches keeps its barriers exactly.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import shapely
from shapely.geometry.base import BaseGeometry

#: Bump when the cut changes. It enters the barriers fingerprint through the table's
#: digest only, so it is recorded in the QA and not in the fingerprint.
PORCH_GAP_VERSION = "1"
#: The output of the buildings stage that holds the footprints.
OUTPUT = "porches"
FILE = "_porches.parquet"


def write(rows: Sequence[tuple[str, BaseGeometry]], path: Path) -> None:
    """``_porches.parquet``: one row per drawn porch, sorted by ``feature_id`` (the
    building's): ``feature_id`` and ``geometry`` (the porch's footprint on the ground,
    WKB, in the processing CRS). Not part of the product."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    ordered = sorted(rows, key=lambda r: (r[0], r[1].wkb_hex))
    table = pa.table(
        {
            "feature_id": pa.array([r[0] for r in ordered], pa.string()),
            "geometry": pa.array(shapely.to_wkb([r[1] for r in ordered]).tolist(), pa.binary()),
        }
    )
    pq.write_table(table, path, compression="zstd", write_statistics=True)


def read(buildings: Any | None) -> list[BaseGeometry]:
    """The porch footprints of the buildings stage's result, or none when it wrote no
    table (no porch drawn, or no buildings stage)."""
    if buildings is None or OUTPUT not in buildings.outputs:
        return []
    import pyarrow.parquet as pq

    t = pq.read_table(buildings.dir / buildings.outputs[OUTPUT]["file"]).to_pydict()
    return list(shapely.from_wkb(t["geometry"]))


class PorchGaps:
    """Cuts barrier lines clear of porch footprints, and counts what was cut."""

    def __init__(self, footprints: Sequence[BaseGeometry]) -> None:
        self.footprints = list(footprints)
        self.tree = shapely.STRtree(self.footprints) if self.footprints else None
        self.lines_cut = 0
        self.removed_m = 0.0

    def cut(self, line: BaseGeometry) -> BaseGeometry:
        """``line`` without the pieces inside a porch footprint. Only what lies inside
        a footprint goes; a line that meets none comes back as it was."""
        if self.tree is None or line.is_empty:
            return line
        hits = sorted(int(i) for i in self.tree.query(line, predicate="intersects"))
        if not hits:
            return line
        out = shapely.difference(line, shapely.union_all([self.footprints[i] for i in hits]))
        gone = float(line.length - out.length)
        if gone <= 1e-6:
            return line
        self.lines_cut += 1
        self.removed_m += gone
        return out

    def summary(self) -> Mapping[str, Any]:
        return {
            "version": PORCH_GAP_VERSION,
            "porches": len(self.footprints),
            "lines_cut": self.lines_cut,
            "removed_m": round(self.removed_m, 1),
        }
