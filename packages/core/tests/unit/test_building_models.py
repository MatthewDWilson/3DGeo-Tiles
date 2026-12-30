# SPDX-License-Identifier: AGPL-3.0-or-later
"""The models of single buildings (ADR 0157): every model and its record."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.buildings import models
from three_dgeo_tiles.buildings.models import mesh

OPEN = ("CC0-1.0", "CC-BY-4.0", "CC-BY-3.0", "CC-BY-2.0", "public domain")
#: A changed shape must be a decision: update this with the model.
DIGESTS = {"sky_tower": "dd53224ae8aba9a2"}


def test_every_model_has_a_digest_here() -> None:
    assert sorted(DIGESTS) == models.names()


@pytest.mark.parametrize("name", models.names())
def test_model_is_watertight_and_within_budget(name: str) -> None:
    m = models.build(name)
    assert 0 < m.triangles <= models.MAX_TRIANGLES
    for i, s in enumerate(m.solids):
        assert mesh.open_edges(s) == 0, (i, s.material)
        assert mesh.volume(s) > 0, (i, s.material)


@pytest.mark.parametrize("name", models.names())
def test_model_is_the_same_every_time(name: str) -> None:
    assert models.build(name).digest().startswith(DIGESTS[name])
    assert models.glb(name) == models.glb(name)


@pytest.mark.parametrize("name", models.names())
def test_record_matches_the_model(name: str) -> None:
    r, m = models.record(name), models.build(name)
    assert r.name == name == m.name
    lo, hi = m.bounds
    assert hi[2] == pytest.approx(r.height_m, abs=0.05)
    assert lo[2] < 0, "the foot goes below the anchor"
    from pyproj import Transformer

    a = r.anchor
    x, y = Transformer.from_crs("EPSG:4326", a.horizontal_crs, always_xy=True).transform(
        a.lon, a.lat
    )
    assert (x, y) == pytest.approx((a.easting, a.northing), abs=0.05)


@pytest.mark.parametrize("name", models.names())
def test_inputs_are_openly_licensed_and_traceable(name: str) -> None:
    r = models.record(name)
    assert r.ids.osm and r.ids.wikidata.startswith("Q")
    assert any(i.kind in ("lidar", "footprint") for i in r.inputs), "a measured input"
    for i in r.inputs:
        assert i.licence.startswith(OPEN), (i.title, i.licence)
        assert i.url.startswith("https://") and i.author and i.used_for
        assert i.kind != "photograph" or i.sha1
    assert r.decision.outcome != "do not use"
    assert r.decision.second_check or r.decision.open_points, "an unchecked record says so"


def test_sky_tower_matches_its_measurements() -> None:
    """The shaft is 12 m across, and the ring is the widest part, about 192 m up."""
    m = models.build("sky_tower")
    v = np.concatenate([s.vertices for s in m.solids])
    r, z = np.hypot(v[:, 0], v[:, 1]), v[:, 2]
    assert r.max() == pytest.approx(20.05, abs=0.01)
    assert z[r.argmax()] == pytest.approx(191.7, abs=0.5)
    tall = [s.vertices for s in m.solids if np.ptp(s.vertices[:, 2]) > 130]
    assert len(tall) == 1
    assert np.hypot(tall[0][:, 0], tall[0][:, 1]).max() == pytest.approx(6.02, abs=0.001)


def test_open_edges_finds_a_hole_and_a_flipped_triangle() -> None:
    m = mesh.Model("x")
    m.turned("a", [(1.0, 0.0), (1.0, 2.0)], 8)
    s = m.solids[0]
    assert mesh.open_edges(s) == 0
    assert mesh.volume(s) == pytest.approx(2 * 8 * 0.5 * np.sin(np.pi / 4), abs=1e-3)
    assert mesh.open_edges(mesh.Solid("a", s.vertices, s.triangles[1:])) == 3
    flipped = s.triangles.copy()
    flipped[0] = flipped[0][::-1]
    assert mesh.open_edges(mesh.Solid("a", s.vertices, flipped)) > 0


def test_unknown_model_is_named_in_the_error() -> None:
    with pytest.raises(KeyError, match="sky_tower"):
        models.build("no_such_building")


@pytest.mark.parametrize(
    "change", [{"opt_in": False}, {"remove_on_request": False}, {"release_alone": "yes"}]
)
def test_a_design_in_copyright_keeps_the_owners_conditions(change: dict[str, object]) -> None:
    doc = models.record("sky_tower").decision.model_dump()
    models.Decision.model_validate(doc)
    with pytest.raises(ValueError, match="owner's conditions"):
        models.Decision.model_validate({**doc, **change})
