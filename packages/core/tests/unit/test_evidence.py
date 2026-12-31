# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0150 §3: the evidence type of each main property, from fields every layer writes."""

from __future__ import annotations

from typing import Any

import pytest

from three_dgeo_tiles.evidence import COLUMNS, VALUES, evidence_of
from three_dgeo_tiles.gltf.metadata import FEATURE_COLUMNS, build_property_table


def _row(ftype: str, provider: str, hs: Any, method: str, synth: int = 1) -> dict[str, Any]:
    return {"feature_type": ftype, "source_provider": provider, "height_source": hs,
            "reconstruction_method": method, "synthetic_appearance": synth}  # fmt: skip


O, M, I = "observed", "modelled", "invented"  # noqa: E741

CASES = [  # (row, position, shape, height, appearance): the cases in a Kaiapoi product
    (_row("building", "overture", "lidar_roofer", "roofer 1.1.0-beta.2 LoD2.2"), O, O, O, I),
    (_row("building", "overture", "dsm", "lod1 extrusion (P70)"), O, O, O, I),
    (
        {**_row("building", "overture", "dsm", "lod1 (P70)"), "roof_colour_observed": True},
        O,
        O,
        O,
        O,
    ),
    (_row("building", "overture", "official", "official 3D buildings (x)", 0), O, O, O, O),
    (
        _row(
            "building",
            "overture",
            "procedural",
            "procedural template: gable 35° on the footprint's rectangle",
        ),
        O,
        I,
        I,
        I,
    ),
    (_row("building", "overture", "procedural", "procedural block: flat roof (x)"), O, O, I, I),
    (_row("building", "overture", "model", "roofer LoD2.2"), M, M, M, I),
    (
        _row("tree", "opentopography.nz20_cant2", "lidar_percentile", "CHM peak + watershed crown"),
        O,
        O,
        O,
        I,
    ),
    (_row("tree", "model.tap_a03_points", "model", "CHM peak + watershed crown"), M, M, M, I),
    # ADR 0100 amendment: a filled tree stands on the lattice, its crown by allometry
    (_row("tree", "model.tap_a03_points", "model", "rule: crown-fill lattice"), I, I, M, I),
    (_row("canopy", "opentopography.nz20_cant2", "lidar_percentile", "smoothed CHM"), O, O, O, I),
    (_row("barrier", "", "default", "rule: side line of a plot (ADR 0038)"), I, I, I, I),
    (_row("barrier", "", "dsm", "rule: front line of a plot (ADR 0038); hedge"), I, I, O, I),
    (_row("barrier", "overture", "default", "OSM fence line, draped"), O, O, I, I),
    (_row("furniture", "", "default", "rule: parked car in a car-park bay (ADR 0116)"), I, I, I, I),
    (
        _row("furniture", "overture", "default", "mapped: OSM bench point; generated model"),
        O,
        I,
        I,
        I,
    ),
    (_row("groundcover", "overture", "default", "fern under canopy"), I, I, I, I),
    (_row("road", "overture", None, "draped on max(DEM, rendered terrain) + 0.15 m"), O, O, M, I),
    (_row("water", "overture", None, "channel 3 m wide from the water line"), O, M, M, I),
    (_row("terrain", "linz", None, "pymartini RTIN", 0), O, O, O, O),
    (_row("terrain", "model", None, "pymartini RTIN", 0), M, M, M, O),
]


@pytest.mark.parametrize(("row", "pos", "shape", "height", "look"), CASES)
def test_evidence_table(row: dict[str, Any], pos: str, shape: str, height: str, look: str) -> None:
    assert evidence_of(row) == dict(zip(COLUMNS, (pos, shape, height, look), strict=True))


def test_every_value_is_one_of_three() -> None:
    for row, *_ in CASES:
        assert set(evidence_of(row).values()) <= set(VALUES)


def test_property_tables_carry_them_without_the_stages_passing_them() -> None:
    assert all(c in FEATURE_COLUMNS for c in COLUMNS)
    row = {"feature_id": "bldg:1", **_row("building", "overture", "lidar_roofer", "roofer")}
    t = build_property_table([row])
    assert {c.name for c in t.columns} >= set(COLUMNS)
    # a value a stage does pass is kept
    t2 = build_property_table([{**row, "evidence_height": "modelled"}])
    col = next(c for c in t2.columns if c.name == "evidence_height")
    assert b"modelled" in col.values
