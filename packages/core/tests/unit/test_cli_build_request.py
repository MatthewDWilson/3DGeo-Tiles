# SPDX-License-Identifier: AGPL-3.0-or-later
"""``3dgeo-tiles build --request`` (plan §7 M12): the EDDIE plugin's worker task runs
a build request in a job directory it names. ``run_build`` is stubbed here; the real
build runs in the integration tests and the EDDIE plugin tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from three_dgeo_tiles import cli, jobs
from three_dgeo_tiles.api import store
from three_dgeo_tiles.jobs import BuildResult

AOI = {
    "type": "Polygon",
    "coordinates": [[[172.66, -43.39], [172.67, -43.39], [172.67, -43.38], [172.66, -43.38],
                     [172.66, -43.39]]],
}  # fmt: skip
RESULT = BuildResult(
    environment_id="test-aoi.0123456789abcdef",
    aoi_id="test-aoi",
    product="0123456789abcdef",
    product_dir="/x/products/test-aoi/0123456789abcdef",
    tileset="tileset.json",
    qa_status="pass",
    validator={"errors": 0},
    feature_counts={"building": 3},
    attribution=[],
)


def _request(tmp_path: Path) -> Path:
    p = tmp_path / "req.json"
    p.write_text(json.dumps({"aoi": AOI, "aoi_id": "test-aoi", "profile": "nz-poc"}))
    return p


def _run(tmp_path: Path, job: Path, *extra: str) -> Any:
    args = ["build", "--request", str(_request(tmp_path)), "--job-dir", str(job), *extra]
    return CliRunner().invoke(cli.app, args)


def test_request_succeeds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    steps: list[str] = []

    def fake(req: jobs.BuildRequest, work: Path, *, check: Any, workers: Any) -> BuildResult:
        assert req.aoi_id == "test-aoi" and work == job / "work" and workers == 2
        for s in ("sources", "terrain", "publish"):
            check(s)
            steps.append(s)
        return RESULT

    monkeypatch.setattr(store, "run_build", fake)
    job = tmp_path / "job"
    r = _run(tmp_path, job, "--workers", "2")
    assert r.exit_code == 0, r.output
    assert steps == ["sources", "terrain", "publish"]
    st = json.loads((job / "status.json").read_text())
    assert st["status"] == "succeeded" and st["step"] is None and st["aoi_id"] == "test-aoi"
    assert json.loads((job / "result.json").read_text())["product"] == RESULT.product
    assert json.loads((job / "request.json").read_text())["aoi_id"] == "test-aoi"


def test_request_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(*a: Any, **k: Any) -> BuildResult:
        raise RuntimeError("boom")

    monkeypatch.setattr(store, "run_build", fake)
    job = tmp_path / "job"
    r = _run(tmp_path, job)
    assert r.exit_code == 1
    st = json.loads((job / "status.json").read_text())
    assert st["status"] == "failed" and st["error"] == "RuntimeError: boom"
    assert not (job / "result.json").exists()


def test_request_cancelled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(req: Any, work: Path, *, check: Any, workers: Any) -> BuildResult:
        check("sources")
        (job / "cancel").touch()
        check("terrain")
        raise AssertionError("not reached")

    monkeypatch.setattr(store, "run_build", fake)
    job = tmp_path / "job"
    r = _run(tmp_path, job)
    assert r.exit_code == 3
    st = json.loads((job / "status.json").read_text())
    assert st["status"] == "cancelled" and st["step"] == "terrain"


def test_request_needs_job_dir(tmp_path: Path) -> None:
    r = CliRunner().invoke(cli.app, ["build", "--request", str(_request(tmp_path))])
    assert r.exit_code != 0


def test_request_invalid(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"aoi": AOI, "aoi_id": "Bad Id", "profile": "nz-poc"}))
    r = CliRunner().invoke(cli.app, ["build", "--request", str(bad), "--job-dir", str(tmp_path)])
    assert r.exit_code != 0
