# SPDX-License-Identifier: AGPL-3.0-or-later
"""Region profiles (ADR 0039): NZ is unchanged, and the region reaches the build."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from three_dgeo_tiles import crs
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.sources.lock import SourceLock


@pytest.fixture(autouse=True)
def _nz(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(crs.REGION_ENV, raising=False)


def test_nz_file_matches_builtin() -> None:
    """The NZ file and the built-in fallback (used outside a checkout) agree."""
    crs.load_region.cache_clear()
    assert crs.load_region("nz") == crs.NZ_REGION


def test_nz_is_the_default_and_keeps_its_constants() -> None:
    reg = crs.region()
    assert reg.id == "nz"
    assert reg.processing_crs == crs.PROCESSING_CRS == "EPSG:2193+7839"
    assert crs.horizontal_crs() == crs.NZTM
    assert reg.geoid_grid == crs.GEOID_GRID


def test_unknown_region_fails() -> None:
    with pytest.raises(crs.GeoidGridError, match="unknown region"):
        crs.load_region("xx-nowhere")


def test_set_region_reaches_spawned_processes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Workers are spawned, so the region must travel in the environment."""
    crs.set_region("nz")
    out = subprocess.run(
        [sys.executable, "-c", "from three_dgeo_tiles import crs; print(crs.region().id)"],
        capture_output=True,
        text=True,
        check=True,
        cwd=repo_root(),
    )
    assert out.stdout.strip() == "nz"


def test_lock_leaves_out_the_nz_region(tmp_path: Path) -> None:
    """NZ locks (and the products that publish them) are byte-for-byte unchanged."""
    base = {
        "aoi_id": "a",
        "aoi_sha256": "0" * 64,
        "halo_m": 50.0,
        "profile": "p",
        "generator": "g",
        "entries": [],
    }
    assert "region" not in json.loads(SourceLock(**base).dumps())  # type: ignore[arg-type]
    other = SourceLock(**base, region="ch")  # type: ignore[arg-type]
    assert json.loads(other.dumps())["region"] == "ch"
    path = tmp_path / "l.json"
    other.write(path)
    assert SourceLock.read(path).region == "ch"


def test_every_region_file_is_valid() -> None:
    root = repo_root()
    assert root is not None
    for path in sorted((root / "config" / "regions").glob("*.yml")):
        reg = crs.load_region(path.stem)
        assert (root / reg.grid).is_file(), reg.grid
        lo, hi = reg.separation_range
        assert lo < hi
