# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0150 part 1: the product's overall licence, short credits and software labels."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from three_dgeo_tiles import __version__, software
from three_dgeo_tiles.licences import (
    PRIVATE_USE_ONLY,
    SEE_SOURCES,
    product_licence,
    short_credits,
)
from three_dgeo_tiles.pipeline.runner import Workspace
from three_dgeo_tiles.tiles.stage import attribution_md, product_labels


def src(sid: str, licence: str, **kw: object) -> dict[str, object]:
    return {"source_id": sid, "title": sid, "licence": licence, **kw}


def test_any_odbl_source_makes_the_product_odbl() -> None:
    lic = product_licence(
        [
            src("linz.lidar", "CC-BY-4.0"),
            src("overture.buildings", "ODbL-1.0"),
            src("osm.barriers", "ODbL-1.0"),
        ]
    )
    assert lic == {"licence": "ODbL-1.0", "reason": ["osm.barriers", "overture.buildings"]}


def test_permissive_sources_take_the_least_permissive() -> None:
    assert product_licence([src("a", "CC0-1.0"), src("b", "CC-BY-4.0")]) == {
        "licence": "CC-BY-4.0",
        "reason": ["b"],
    }
    assert product_licence([src("a", "CC0-1.0"), src("b", "Public domain (USGS)")]) == {
        "licence": "CC0-1.0",
        "reason": ["b"],
    }


def test_free_text_licences_point_to_the_sources() -> None:
    lic = product_licence([src("a", "CC-BY-4.0"), src("swisstopo.x", "swisstopo OGD terms")])
    assert lic == {"licence": SEE_SOURCES, "reason": ["swisstopo.x"]}


def test_share_alike_with_odbl_is_private_use_only() -> None:
    lic = product_licence([src("osm.roads", "ODbL-1.0"), src("user.trees", "CC-BY-NC-SA-4.0")])
    assert lic == {"licence": PRIVATE_USE_ONLY, "reason": ["osm.roads", "user.trees"]}
    # the ADR 0105 marking names them when the licence text alone can't
    mark = {"sources": ["x.free"], "licences": ["own terms"], "reasons": ["no derivatives"]}
    marked = product_licence([src("osm.roads", "ODbL-1.0"), src("x.free", "own terms")], mark)
    assert marked["licence"] == PRIVATE_USE_ONLY


def test_non_commercial_with_odbl_adds_its_licence() -> None:
    """A non-commercial user file with Overture: both licences are stated (ADR 0150).
    How the two combine for the feature table is to be confirmed (V1-PLAN §4)."""
    lic = product_licence(
        [src("overture.buildings", "ODbL-1.0"), src("user.trees.city", "CC-BY-NC-4.0")]
    )
    assert lic == {
        "licence": "ODbL-1.0 AND CC-BY-NC-4.0",
        "reason": ["overture.buildings", "user.trees.city"],
    }


def test_a_restricted_source_without_odbl_points_to_the_sources() -> None:
    lic = product_licence([src("a", "CC-BY-4.0"), src("user.trees", "CC-BY-NC-4.0")])
    assert lic == {"licence": SEE_SOURCES, "reason": ["user.trees"]}


def test_short_credits_name_each_provider_once_in_table_order() -> None:
    ids = ["overture.water", "linz.lidar", "linz.dem", "osm.barriers"]
    sources = [src(i, "x") for i in ids] + [
        src("user.species_areas.chc", "CC-BY-4.0", title="Christchurch tree inventory")
    ]
    assert short_credits(sources) == (
        "© OpenStreetMap contributors; Overture Maps Foundation (incl. © OpenStreetMap "
        "contributors); LINZ; Christchurch tree inventory"
    )


def test_workspace_fingerprint_strips_the_partial_prefix(tmp_path: Path) -> None:
    """The product ID is the final directory's name, not the partial one's (docs, #342)."""
    ws = Workspace("tiles", tmp_path / ".partial-06c427dfb3c78721")
    assert ws.fingerprint16 == "06c427dfb3c78721"


def test_software_commit_from_env_and_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    software.software_commit.cache_clear()
    monkeypatch.setenv(software.COMMIT_ENV, "abc123")
    assert software.software_commit() == "abc123"
    software.software_commit.cache_clear()
    monkeypatch.delenv(software.COMMIT_ENV)

    def fail(*_a: object, **_k: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", fail)
    assert software.software_commit() == "unknown"
    software.software_commit.cache_clear()


def test_software_commit_in_this_checkout() -> None:
    software.software_commit.cache_clear()
    commit = software.software_commit()
    assert commit == "unknown" or len(commit.removesuffix("+dirty")) == 40


def test_product_labels_and_attribution_md(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("three_dgeo_tiles.tiles.stage.software_commit", lambda: "f" * 40)
    attr = {
        "sources": [
            src("linz.dem", "CC-BY-4.0", attribution="LINZ"),
            src("overture.buildings", "ODbL-1.0", attribution="Overture"),
        ],
        "licence": {"licence": "ODbL-1.0", "reason": ["overture.buildings"]},
    }
    assert product_labels(attr, "0123456789abcdef") == {
        "licence": "ODbL-1.0",
        "credits": "Overture Maps Foundation (incl. © OpenStreetMap contributors); LINZ",
        "software_version": __version__,
        "software_commit": "f" * 40,
        "product_id": "0123456789abcdef",
    }
    md = attribution_md(attr)
    assert "**Product licence: ODbL-1.0**, set by overture.buildings." in md
