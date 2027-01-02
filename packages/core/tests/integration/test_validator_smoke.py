# SPDX-License-Identifier: AGPL-3.0-or-later
"""Smoke test of the pinned validator against the reference GLB spike (plan D9, D14).

Proves the Node toolchain works and that our wrapper turns validator errors into
a failure (the validator CLI itself exits 0 on errors).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from three_dgeo_tiles.validator import run_validator, validator_main

REPO = Path(__file__).resolve().parents[4]
SPIKE = REPO / "reference" / "spikes" / "make_glb_with_metadata.py"

pytestmark = [
    pytest.mark.node,
    pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`"),
]


def test_spike_tileset_has_zero_errors(tmp_path: Path) -> None:
    (tmp_path / "content").mkdir()
    subprocess.run(
        [sys.executable, str(SPIKE), str(tmp_path / "unused"), str(tmp_path), "3"], check=True
    )
    report = run_validator(tmp_path / "tileset.json")
    assert report["numErrors"] == 0, json.dumps(report, indent=2)
    glb = run_validator(tmp_path / "content" / "buildings.glb", content=True)
    assert glb["numErrors"] == 0, json.dumps(glb, indent=2)


def test_broken_tileset_reports_errors(tmp_path: Path) -> None:
    bad = tmp_path / "tileset.json"
    bad.write_text('{"asset": {"version": "9"}, "geometricError": -1, "root": {}}')
    assert run_validator(bad)["numErrors"] > 0
