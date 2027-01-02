# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from three_dgeo_tiles import __version__, doctor
from three_dgeo_tiles.cli import app

runner = CliRunner()
SENTINEL = "sentinel-doctor-5f5f5f5f5f"


def test_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_help_lists_commands() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for cmd in ("sources", "acquire", "build", "validate", "serve", "qa", "doctor"):
        assert cmd in result.output
    sub = runner.invoke(app, ["sources", "--help"])
    assert "check" in sub.output and "resolve" in sub.output


def test_qa_rejects_non_product(tmp_path: Path) -> None:
    result = runner.invoke(app, ["qa", str(tmp_path)])
    assert result.exit_code == 2
    # rich wraps the message to the terminal width, inside a box: compare words only
    words = " ".join(result.output.replace("│", " ").split())
    assert "neither a product dir" in words


def test_ver_parse() -> None:
    assert doctor._ver("v22.23.5") == (22, 23, 5)
    assert doctor._ver("3.13.3dev") == (3, 13, 3)
    assert doctor._ver("") == ()


def test_roofer_required_from_m6(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(doctor.shutil, "which", lambda _name: None)
    monkeypatch.setattr(doctor, "repo_root", lambda: None)
    assert doctor.check_roofer().status is doctor.Status.FAIL
    monkeypatch.setattr(doctor, "ROOFER_REQUIRED", False)
    assert doctor.check_roofer().status is doctor.Status.PENDING


def test_roofer_version_must_match_pin(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fake = tmp_path / "roofer"
    fake.write_text("")
    monkeypatch.setattr(doctor, "repo_root", lambda: None)
    monkeypatch.setattr(doctor.shutil, "which", lambda _name: str(fake))
    monkeypatch.setattr(doctor, "_run", lambda _cmd: (0, "roofer 1.0.0 (bb2a85a)\n"))
    assert doctor.check_roofer().status is doctor.Status.FAIL
    monkeypatch.setattr(doctor, "_run", lambda _cmd: (0, "roofer 1.1.0-beta.2 (4c7e183)\n"))
    assert doctor.check_roofer().status is doctor.Status.OK


def test_roofer_pin_matches_stage() -> None:
    from three_dgeo_tiles.buildings.roofer import ROOFER_VERSION

    assert doctor.ROOFER_PINNED == ROOFER_VERSION


def test_pending_does_not_fail() -> None:
    results = [
        doctor.CheckResult("a", doctor.Status.OK, ""),
        doctor.CheckResult("roofer", doctor.Status.PENDING, ""),
        doctor.CheckResult("b", doctor.Status.WARN, ""),
    ]
    assert not doctor.failed(results)
    results.append(doctor.CheckResult("c", doctor.Status.FAIL, ""))
    assert doctor.failed(results)


def test_crashing_check_is_a_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom() -> doctor.CheckResult:
        raise RuntimeError("boom")

    monkeypatch.setattr(doctor, "CHECKS", {"boom": boom})
    (result,) = doctor.run_checks()
    assert result.status is doctor.Status.FAIL and "boom" in result.detail


def test_core_checks_green() -> None:
    """The checks M1 needs and that run anywhere the pixi env exists."""
    for check in (
        doctor.check_python,
        doctor.check_gdal,
        doctor.check_pdal,
        doctor.check_proj,
        doctor.check_geoid,
        doctor.check_node,
        doctor.check_forbidden_packages,
    ):
        result = check()
        assert result.status is doctor.Status.OK, result


def test_keys_check_never_shows_values(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", SENTINEL)
    monkeypatch.delenv("LINZ_BASEMAPS_API_KEY", raising=False)
    result = doctor.check_secrets()
    assert result.status is doctor.Status.OK
    assert SENTINEL not in result.detail
    assert "LINZ_DATA_SERVICE_API_KEY=set" in result.detail
    assert "LINZ_BASEMAPS_API_KEY=unset" in result.detail


def test_keys_check_lists_the_earthdata_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EARTHDATA_TOKEN", SENTINEL)
    result = doctor.check_secrets()
    assert "EARTHDATA_TOKEN=set" in result.detail and SENTINEL not in result.detail
    assert "THREEDGEO_API_TOKEN" not in result.detail


def test_doctor_json(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", SENTINEL)
    keep = {"python", "proj", "geoid", "licence", "keys"}
    skip = list(doctor.CHECKS)
    args = ["doctor", "--json"] + [a for n in skip if n not in keep for a in ("--skip", n)]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert {d["name"] for d in data} == keep
    assert SENTINEL not in result.output


def test_doctor_rejects_unknown_skip() -> None:
    result = runner.invoke(app, ["doctor", "--skip", "nonsense"])
    assert result.exit_code == 2


def test_geoid_checksum_mismatch_is_warning_only(monkeypatch: pytest.MonkeyPatch) -> None:
    from three_dgeo_tiles import crs

    assert doctor.check_geoid().status is doctor.Status.OK
    wrong = crs.region().model_copy(update={"geoid_sha256": "0" * 64})
    monkeypatch.setattr(crs, "region", lambda: wrong)
    result = doctor.check_geoid()
    assert result.status is doctor.Status.WARN
    assert "differs from recorded" in result.detail
    assert not doctor.failed([result])
