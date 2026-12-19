# SPDX-License-Identifier: AGPL-3.0-or-later
"""No silent NZ default (ADR 0079): profiles name a region, the CLI asks for the AOI,
the profile and the geoid region, and ``--aoi-id`` names an AOI's folders."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest
import yaml
from sources_helpers import write_aoi
from typer.testing import CliRunner

from three_dgeo_tiles import crs, doctor
from three_dgeo_tiles.cli import _context, app
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.pipeline.build import build_context
from three_dgeo_tiles.pipeline.runner import StageError
from three_dgeo_tiles.sources.config import Profile

runner = CliRunner()


def _text(output: str) -> str:
    """CLI output without colour codes or box borders (CI forces colour)."""
    return " ".join(re.sub(r"\x1b\[[0-9;]*m", "", output).replace("│", " ").split())


ROOT = repo_root()
assert ROOT is not None


def test_profile_without_region_is_refused() -> None:
    with pytest.raises(ValueError, match="has no `region:`"):
        Profile.model_validate({"id": "p", "aoi_id": "a", "sources": []})


@pytest.mark.parametrize(
    "path", sorted((ROOT / "config" / "sources" / "profiles").glob("*.yml")), ids=lambda p: p.stem
)
def test_every_shipped_profile_names_a_known_region(path: Path) -> None:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc.get("region"), f"{path.name}: no region"
    assert crs.load_region(doc["region"]).id == doc["region"]


def test_pipeline_config_names_no_aoi() -> None:
    doc = yaml.safe_load((ROOT / "config" / "pipeline.yml").read_text(encoding="utf-8"))
    assert "aoi_id" not in doc


def test_build_context_needs_a_lock_or_an_aoi_id(tmp_path: Path) -> None:
    with pytest.raises(StageError, match="--lock, --aoi-id or --profile"):
        build_context(write_aoi(tmp_path), None)


@pytest.mark.parametrize(
    "args",
    [
        ["fetch-geoid"],
        ["acquire", "--aoi", "aoi.geojson"],
        ["sources", "check", "--aoi", "aoi.geojson"],
        ["acquire", "--profile", "config/sources/profiles/nz-poc.yml"],
    ],
    ids=["fetch-geoid-region", "acquire-profile", "check-profile", "acquire-aoi"],
)
def test_cli_asks_instead_of_assuming(args: list[str]) -> None:
    result = runner.invoke(app, args)
    assert result.exit_code == 2  # usage error: a required option is missing
    assert "Missing option" in _text(result.output)


def test_build_asks_for_the_aoi() -> None:
    result = runner.invoke(app, ["build"])
    assert result.exit_code == 2
    assert "--aoi" in _text(result.output)


def test_aoi_id_renames_the_aoi(tmp_path: Path) -> None:
    profile = ROOT / "config" / "sources" / "profiles" / "nz-poc.yml"
    prof, _descs, ctx = _context(write_aoi(tmp_path), profile, "kaiapoi-east")
    assert prof.aoi_id == ctx.aoi.aoi_id == "kaiapoi-east"
    assert prof.region == "nz"


@pytest.mark.parametrize("bad", ["Has Spaces", "UPPER", "../up", ""])
def test_aoi_id_must_be_a_slug(tmp_path: Path, bad: str) -> None:
    result = runner.invoke(
        app,
        [
            "sources",
            "check",
            "--aoi",
            str(write_aoi(tmp_path)),
            "--profile",
            str(ROOT / "config" / "sources" / "profiles" / "nz-poc.yml"),
            "--aoi-id",
            bad,
        ],
    )
    assert result.exit_code == 2
    assert "--aoi-id" in _text(result.output)


def test_doctor_checks_every_fetched_grid_without_a_region(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv(crs.REGION_ENV, raising=False)
    monkeypatch.setattr(doctor, "proj_grid_dir", lambda: tmp_path)
    res = doctor.check_geoid()
    assert res.status is doctor.Status.FAIL
    assert "fetch-geoid --region" in res.detail
    assert crs.REGION_ENV not in os.environ


def test_cli_names_the_missing_region(tmp_path: Path) -> None:
    profile = tmp_path / "p.yml"
    profile.write_text("id: p\naoi_id: a\nsources: []\n")
    result = runner.invoke(
        app, ["sources", "check", "--aoi", str(write_aoi(tmp_path)), "--profile", str(profile)]
    )
    assert result.exit_code == 2
    assert "has no `region:`" in _text(result.output)
