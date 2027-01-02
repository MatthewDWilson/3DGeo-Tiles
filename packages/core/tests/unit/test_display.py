# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pasted output must never show the expanded home directory (CLAUDE.md, M3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import structlog
from typer.testing import CliRunner

from three_dgeo_tiles import doctor
from three_dgeo_tiles.cli import app
from three_dgeo_tiles.display import tilde
from three_dgeo_tiles.logging import configure_logging, get_logger

FAKE_HOME = "/home/sentinel-user-q7"


def test_tilde_replaces_whole_components_only() -> None:
    homes = (FAKE_HOME,)
    assert tilde(f"{FAKE_HOME}/3dgeo-data/proj", homes) == "~/3dgeo-data/proj"
    assert tilde(f"in {FAKE_HOME}; and {FAKE_HOME}", homes) == "in ~; and ~"
    assert tilde(f'"{FAKE_HOME}/x"', homes) == '"~/x"'
    assert tilde(f"{FAKE_HOME}2/x", homes) == f"{FAKE_HOME}2/x"  # a different user
    assert tilde("/home/other/x", homes) == "/home/other/x"
    assert tilde("/x", ("/",)) == "/x"


@pytest.fixture
def fake_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    home = tmp_path / "home-sentinel-q7"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(home / "3dgeo-data"))
    return home


def test_doctor_output_uses_tilde(fake_home: Path) -> None:
    runner = CliRunner()
    for args in (["doctor"], ["doctor", "--json"]):
        result = runner.invoke(app, args)
        assert str(fake_home) not in result.output, args
    data = json.loads(runner.invoke(app, ["doctor", "--json"]).output)
    geoid = next(r for r in data if r["name"] == "geoid")
    assert "~/3dgeo-data" in geoid["detail"]


def test_doctor_results_use_tilde(fake_home: Path) -> None:
    for r in doctor.run_checks():
        assert str(fake_home) not in r.detail


def test_log_lines_use_tilde(fake_home: Path, capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging()
    get_logger("t").info("wrote", path=fake_home / "out.json", text=f"{fake_home}/a")
    err = capsys.readouterr().err
    assert str(fake_home) not in err
    assert "~/out.json" in err and "~/a" in err
    structlog.reset_defaults()
