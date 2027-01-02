"""The licence gate (ADR 0105)."""

from __future__ import annotations

import pytest

from three_dgeo_tiles import licences as lic


@pytest.mark.parametrize(
    ("licence", "why"),
    [
        ("CC-BY-4.0", []),
        ("CC0-1.0", []),
        ("ODbL-1.0", []),  # share-alike for the database, not produced works
        ("Open Government Licence - Canada", []),
        ("Public domain (USGS)", []),
        ("CC-BY-NC-4.0", ["non-commercial"]),
        ("CC BY-NC 4.0", ["non-commercial"]),
        ("cc-by-sa-4.0", ["share-alike"]),
        ("CC-BY-NC-SA-4.0", ["non-commercial", "share-alike"]),
        ("CC-BY-NC-ND-4.0", ["non-commercial", "no derivatives"]),
        ("CC-BY-ND-4.0", ["no derivatives"]),
    ],
)
def test_terms_are_read_from_creative_commons_ids(licence: str, why: list[str]) -> None:
    assert lic.reasons(licence, lic.terms_of(licence)) == why


def test_declared_terms_win_over_the_id() -> None:
    """A free-text licence can't be read: the descriptor declares what it restricts."""
    terms = lic.LicenceTerms(non_commercial=True)
    assert lic.reasons(
        "Research use only (see site)", lic.terms_of("Research use only", terms)
    ) == ["non-commercial"]


def test_restrictions_unaccepted_and_marking() -> None:
    sources = [
        {"source_id": "b.osm", "licence": "ODbL-1.0"},
        {"source_id": "a.user_nc", "title": "City trees (NC)", "licence": "CC-BY-NC-4.0"},
        {"source_id": "c.lidar", "licence": "CC-BY-4.0"},
        {
            "source_id": "d.user",
            "licence": "Custom",
            "licence_terms": {"no_derivatives": True},
        },
    ]
    found = lic.restrictions(sources)
    assert [r.source_id for r in found] == ["a.user_nc", "d.user"]
    assert [r.source_id for r in lic.unaccepted(found, [])] == ["a.user_nc", "d.user"]
    assert [r.source_id for r in lic.unaccepted(found, ["cc by-nc 4.0"])] == ["d.user"]
    assert lic.unaccepted(found, ["CC-BY-NC-4.0", "custom"]) == []
    mark = lic.output_licence(found)
    assert mark["restricted"] is True
    assert mark["licences"] == ["CC-BY-NC-4.0", "Custom"]
    assert mark["reasons"] == ["no derivatives", "non-commercial"]
    assert mark["sources"] == ["a.user_nc", "d.user"]
    assert "City trees (NC) (CC-BY-NC-4.0)" in mark["notice"]
    assert lic.output_licence([]) == {}


def test_height_source_model_only_for_modelled_roles() -> None:
    """P2-23, ADR 0108: observed labels become "model" only when every lock entry of the
    role is modelled; other labels never change."""
    from types import SimpleNamespace

    from three_dgeo_tiles import provenance

    def e(role: str, modelled: bool) -> SimpleNamespace:
        return SimpleNamespace(role=role, source_id=f"{role}.x", version={"modelled": modelled})

    lock = SimpleNamespace(entries=[e("lidar", True), e("dsm", False)])
    assert provenance.is_modelled(lock, "lidar")
    assert not provenance.is_modelled(lock, "dsm")
    assert not provenance.is_modelled(lock, "dem")  # no entry: not modelled
    assert provenance.height_source("lidar_percentile", True) == "model"
    assert provenance.height_source("dsm", True) == "model"
    assert provenance.height_source("lidar_percentile", False) == "lidar_percentile"
    for other in ("overture", "official", "procedural", "default", "not_observed"):
        assert provenance.height_source(other, True) == other
