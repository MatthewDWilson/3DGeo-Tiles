"""Fences and porches (review on #327): no fence runs through a porch."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
import shapely
from shapely.geometry import LineString, box

from three_dgeo_tiles.barriers import porches
from three_dgeo_tiles.barriers.stage import BarriersStage
from three_dgeo_tiles.pipeline.runner import _side_tables

PORCH = box(4.0, -1.8, 8.0, 0.0)  # a veranda in front of a wall along y = 0


def test_only_the_piece_inside_a_footprint_is_cut() -> None:
    gaps = porches.PorchGaps([PORCH])
    through = LineString([(0.0, -1.0), (12.0, -1.0)])  # between the posts and the door
    out = gaps.cut(through)
    assert [list(g.coords) for g in out.geoms] == [
        [(0.0, -1.0), (4.0, -1.0)],
        [(8.0, -1.0), (12.0, -1.0)],
    ]
    clear = LineString([(0.0, -3.0), (12.0, -3.0)])  # the front fence, beyond the porch
    assert gaps.cut(clear) is clear
    along_edge = LineString([(0.0, -1.8), (12.0, -1.8)])  # on the porch's own edge
    assert gaps.cut(along_edge).length == pytest.approx(8.0)
    assert gaps.summary() == {
        "version": porches.PORCH_GAP_VERSION,
        "porches": 1,
        "lines_cut": 2,
        "removed_m": 8.0,
    }


def test_without_porches_every_line_comes_back_as_it_was() -> None:
    gaps = porches.PorchGaps([])
    line = LineString([(0.0, -1.0), (12.0, -1.0)])
    assert gaps.cut(line) is line and gaps.summary()["lines_cut"] == 0
    assert porches.read(None) == []
    assert porches.read(SimpleNamespace(outputs={"tileset": "tileset.json"})) == []


def test_the_table_is_sorted_and_reads_back(tmp_path: Path) -> None:
    other = box(20.0, 0.0, 22.0, 1.5)
    porches.write([("bldg:b", other), ("bldg:a", PORCH)], tmp_path / porches.FILE)
    res = SimpleNamespace(dir=tmp_path, outputs={porches.OUTPUT: {"file": porches.FILE}})
    got = porches.read(res)
    assert [g.equals(w) for g, w in zip(got, [PORCH, other], strict=True)] == [True, True]
    again = tmp_path / "again.parquet"
    porches.write([("bldg:a", PORCH), ("bldg:b", other)], again)
    assert again.read_bytes() == (tmp_path / porches.FILE).read_bytes()


def test_the_barriers_fingerprint_moves_only_when_the_table_exists(tmp_path: Path) -> None:
    """A product without porches keeps its barriers: the buildings stage writes the
    table only when a porch is drawn, and only then does it enter the fingerprint."""
    stage = BarriersStage()
    assert stage.optional_upstream_outputs == {"buildings": porches.OUTPUT}
    assert "buildings" not in stage.upstream
    without = SimpleNamespace(dir=tmp_path, outputs={"tileset": "tileset.json"})
    assert _side_tables(stage, None, {"buildings": without}) == {}  # type: ignore[arg-type]
    assert _side_tables(stage, None, {}) == {}  # type: ignore[arg-type]
    porches.write([("bldg:a", PORCH)], tmp_path / porches.FILE)
    with_table = SimpleNamespace(
        dir=tmp_path, outputs={"tileset": "tileset.json", porches.OUTPUT: {"file": porches.FILE}}
    )
    one = _side_tables(stage, None, {"buildings": with_table})  # type: ignore[arg-type]
    assert list(one["side_tables"]) == [f"buildings.{porches.OUTPUT}"]
    porches.write([("bldg:a", shapely.affinity.translate(PORCH, 1.0))], tmp_path / porches.FILE)
    two = _side_tables(stage, None, {"buildings": with_table})  # type: ignore[arg-type]
    assert one != two
