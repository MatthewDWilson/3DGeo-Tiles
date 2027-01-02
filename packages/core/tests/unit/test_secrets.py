# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

import os
from pathlib import Path

import pytest

from three_dgeo_tiles import secrets
from three_dgeo_tiles.logging import configure_logging, get_logger

SENTINEL = "sentinel-c0ffee-0123456789abcdef"


def test_is_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", SENTINEL)
    monkeypatch.setenv("LINZ_BASEMAPS_API_KEY", "  ")
    assert secrets.is_set("LINZ_DATA_SERVICE_API_KEY")
    assert not secrets.is_set("LINZ_BASEMAPS_API_KEY")
    assert not secrets.is_set("THREEDGEO_DEFINITELY_NOT_SET")


def test_redact(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", SENTINEL)
    monkeypatch.setenv("SOME_OTHER_TOKEN", "tok-987654321")
    text = f"GET https://x/?key={SENTINEL}&t=tok-987654321"
    out = secrets.redact(text)
    assert SENTINEL not in out and "tok-987654321" not in out
    assert "REDACTED" in out


def test_load_dotenv_returns_names_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LINZ_DATA_SERVICE_API_KEY", raising=False)
    monkeypatch.delenv("THREEDGEO_TEST_EMPTY", raising=False)
    env = tmp_path / ".env"
    env.write_text(
        f"# comment\nLINZ_DATA_SERVICE_API_KEY={SENTINEL}\nTHREEDGEO_TEST_EMPTY=\n",
        encoding="utf-8",
    )
    names = secrets.load_dotenv(env)
    assert names == ["LINZ_DATA_SERVICE_API_KEY"]
    assert os.environ["LINZ_DATA_SERVICE_API_KEY"] == SENTINEL
    assert "THREEDGEO_TEST_EMPTY" not in os.environ
    assert secrets.load_dotenv(tmp_path / "missing.env") == []


def test_logs_never_contain_secret(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", SENTINEL)
    configure_logging("DEBUG", json=True)
    log = get_logger("test")
    log.info("request", url=f"https://data.linz.govt.nz/services;key={SENTINEL}/wfs")
    log.error("failure", exc=RuntimeError(f"bad key {SENTINEL}"))
    err = capsys.readouterr().err
    assert "request" in err and "failure" in err
    assert SENTINEL not in err
