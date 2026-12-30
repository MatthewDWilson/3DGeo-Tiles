# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0153 §2 and §5: a site without a ground source takes GEDTM30; the sites without
LiDAR build their modelled terrain on it; a product says how far its ground may be off."""

from __future__ import annotations

from pathlib import Path

import pytest

from three_dgeo_tiles.qa import report
from three_dgeo_tiles.sources.config import GLOBAL_GROUND, load_descriptors, resolve_profile

ROOT = Path(__file__).resolve().parents[4]
PROFILES = ROOT / "config" / "sources" / "profiles"


def test_a_profile_without_a_ground_takes_gedtm30(tmp_path: Path) -> None:
    p = tmp_path / "outline.yml"
    p.write_text(
        "id: outline\naoi_id: outline\nregion: br-utm21\nhalo_m: 50\n"
        "sources: [overture.buildings, proj.egm2008]\n",
        encoding="utf-8",
    )
    prof, descs = resolve_profile(p)
    assert prof.sources[-1] == GLOBAL_GROUND
    assert [d.id for d in descs if d.role == "dem"] == [GLOBAL_GROUND]


@pytest.mark.parametrize("name", sorted(p.stem for p in PROFILES.glob("*.yml")))
def test_shipped_profiles_name_their_ground(name: str) -> None:
    """Every shipped profile names its ground, so none takes the default unseen."""
    raw = load_descriptors()
    prof, _ = resolve_profile(PROFILES / f"{name}.yml")
    assert GLOBAL_GROUND not in prof.sources or raw[GLOBAL_GROUND]["role"] == "dem"
    assert any(raw[s]["role"] == "dem" for s in prof.sources)


@pytest.mark.parametrize(
    ("profile", "site"),
    [("br-tapajos", "tap_a03"), ("br-mamiraua", "mam_eba1012"), ("de-emmendingen", "emmendingen")],
)
def test_sites_without_lidar_build_on_gedtm30(profile: str, site: str) -> None:
    """One ground per product: the terrain, surface and points all come from the
    GEDTM30-ground variant, and the old corrected-model sources stay for old locks."""
    raw = load_descriptors()
    _prof, descs = resolve_profile(PROFILES / f"{profile}.yml")
    model = {d.id: d for d in descs if d.adapter == "modelled_terrain"}
    assert sorted(model) == sorted(f"model.{site}_g30_{o}" for o in ("dtm", "dsm", "points"))
    for d in model.values():
        assert d.params["ground_url"] == raw[GLOBAL_GROUND]["params"]["url"]
        assert d.params["ground_expect"] == raw[GLOBAL_GROUND]["params"]["expect"]
        assert "GEDTM30" in d.attribution and "Copernicus" in d.attribution
    for o in ("dtm", "dsm", "points"):  # old locks still find their sources
        assert f"model.{site}_{o}" in raw and "ground_url" not in raw[f"model.{site}_{o}"]["params"]


def _lock(*ids: tuple[str, str]) -> dict[str, object]:
    return {"entries": [{"source_id": s, "role": r} for s, r in ids]}


def test_the_report_states_the_expected_ground_error() -> None:
    got = report.expected_ground_error(_lock((GLOBAL_GROUND, "dem"), ("overture.buildings", "x")))
    assert [g["source_id"] for g in got] == [GLOBAL_GROUND]
    lands = {c["land"]: c for c in got[0]["classes"]}
    assert lands["open ground"]["rmse_m"] == [1.2, 4.4]
    assert lands["closed forest"]["median_m"] == [-5.1, 13.4]
    assert report.expected_ground_error(_lock(("linz.elevation.dem_1m", "dem"))) == []


def test_the_modelled_sites_state_gedtm30s_error() -> None:
    """A modelled terrain whose ground is GEDTM30 states GEDTM30's expected error."""
    raw = load_descriptors()
    url = raw[GLOBAL_GROUND]["params"]["url"]
    lock = {
        "entries": [
            {"source_id": "model.tap_a03_g30_dtm", "role": "dem",
             "version": {"inputs": {"ground_url": {"url": url}}}},
            {"source_id": "model.tap_a03_dtm", "role": "dem", "version": {"inputs": {}}},
        ]
    }  # fmt: skip
    (got,) = report.expected_ground_error(lock)
    assert got["source_id"] == "model.tap_a03_g30_dtm" and got["ground_source"] == GLOBAL_GROUND
    assert "urls" not in got
