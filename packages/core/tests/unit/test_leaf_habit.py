# SPDX-License-Identifier: AGPL-3.0-or-later
"""Leaf habit from land cover and user species areas (ADR 0104)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from three_dgeo_tiles.vegetation import leaf_habit as lh
from three_dgeo_tiles.vegetation import season as season_mod

UTM = "EPSG:32760"  # a metric CRS for the tests (NZ, zone 60 south)


def test_forest_share_only_for_trees_of_the_class_leaf_type() -> None:
    # evergreen broadleaf: broadleaf trees evergreen, conifers left to the style
    assert lh.forest_share(2, "round_broadleaf") == 0.0
    assert lh.forest_share(2, "columnar") == 0.0
    assert lh.forest_share(2, "conifer") is None
    # deciduous broadleaf and needleleaf
    assert lh.forest_share(4, "round_broadleaf") == 1.0
    assert lh.forest_share(3, "conifer") == 1.0
    assert lh.forest_share(1, "conifer") == 0.0
    # mixed, unknown and no forest say nothing; nor does any class for a palm
    for cls in (0, 5, 255):
        assert lh.forest_share(cls, "round_broadleaf") is None
    assert lh.forest_share(2, "palm") is None


def _grid(path: Path, data: np.ndarray, west: float, north: float, res: float) -> Path:
    with rasterio.open(
        path, "w", driver="GTiff", height=data.shape[0], width=data.shape[1], count=1,
        dtype="uint8", crs="EPSG:4326", transform=from_origin(west, north, res, res),
        nodata=255,
    ) as r:  # fmt: skip
        r.write(data.astype("uint8"), 1)
    return path


def test_sample_classes_reads_the_grid_at_each_tree(tmp_path: Path) -> None:
    # 2 x 2 cells of 0.001 deg near Porirua: [[2, 4], [5, 255]]
    g = _grid(tmp_path / "f.tif", np.array([[2, 4], [5, 255]]), 174.84, -41.13, 0.001)
    from pyproj import Transformer

    to_utm = Transformer.from_crs("OGC:CRS84", UTM, always_xy=True)
    lon = np.array([174.8405, 174.8415, 174.8405, 174.8415, 175.0])
    lat = np.array([-41.1305, -41.1305, -41.1315, -41.1315, -41.0])
    x, y = to_utm.transform(lon, lat)
    got = lh.sample_classes([g], UTM, np.asarray(x), np.asarray(y))
    assert got.tolist() == [2, 4, 5, 255, 255]  # the last point is off the grid
    assert lh.sample_classes([g], UTM, np.array([]), np.array([])).tolist() == []


def _areas_file(tmp_path: Path, features: list[dict], **extra: object) -> Path:
    p = tmp_path / "areas.geojson"
    p.write_text(json.dumps({"type": "FeatureCollection", "features": features, **extra}))
    return p


def _square(lon0: float, lat0: float, d: float = 0.01) -> dict:
    ring = [[lon0, lat0], [lon0 + d, lat0], [lon0 + d, lat0 + d], [lon0, lat0 + d], [lon0, lat0]]
    return {"type": "Polygon", "coordinates": [ring]}


def _cfg(path: Path) -> dict:
    return {"path": str(path), "licence": "CC-BY-4.0", "attribution": "Drawn by a tester"}


def test_species_areas_load_and_find_trees(tmp_path: Path) -> None:
    bush = {
        "type": "Feature",
        "geometry": _square(174.84, -41.14),
        "properties": {
            "name": "hillside bush",
            "species_weights": {"Kunzea": 3, "Melicytus ramiflorus": 1},
            "deciduous_share": 0.05,
        },
    }
    exotic = {  # overlaps the first: the first in file order wins
        "type": "Feature",
        "geometry": _square(174.845, -41.14),
        "properties": {"deciduous_share": 0.9},
    }
    areas = lh.load_species_areas(_cfg(_areas_file(tmp_path, [bush, exotic])), UTM)
    assert [a.name for a in areas.areas] == ["hillside bush", "area 1"]
    assert areas.areas[0].species_weights == {"Kunzea": 3.0, "Melicytus ramiflorus": 1.0}
    assert areas.source_id == "user.species_areas.areas"
    assert areas.credit()["licence"] == "CC-BY-4.0"
    assert len(areas.sha256) == 64
    from pyproj import Transformer

    tf = Transformer.from_crs("OGC:CRS84", UTM, always_xy=True)
    x, y = tf.transform(
        np.array([174.842, 174.847, 174.853, 174.90]), np.array([-41.135, -41.135, -41.135, -41.0])
    )
    hits = areas.at(np.asarray(x), np.asarray(y))
    assert [h.name if h else None for h in hits] == [
        "hillside bush",
        "hillside bush",  # in both: the first wins
        "area 1",
        None,
    ]


@pytest.mark.parametrize(
    ("feature", "match"),
    [
        ({"geometry": {"type": "Point", "coordinates": [174.8, -41.1]}}, "Polygon"),
        ({"properties": {"name": "x"}}, "species_weights, deciduous_share or both"),
        ({"properties": {"deciduous_share": 1.5}}, "out of range"),
        ({"properties": {"deciduous_share": "half"}}, "a number"),
        ({"properties": {"species_weights": {}}}, "non-empty"),
        ({"properties": {"species_weights": {"Kunzea": 0}}}, "all zero"),
    ],
)
def test_species_areas_reject_bad_features(tmp_path: Path, feature: dict, match: str) -> None:
    f = {"type": "Feature", "geometry": _square(174.84, -41.14), "properties": {}, **feature}
    with pytest.raises(lh.SpeciesAreasError, match=match):
        lh.load_species_areas(_cfg(_areas_file(tmp_path, [f])), UTM)


def test_species_areas_need_a_licence_and_crs84(tmp_path: Path) -> None:
    f = {
        "type": "Feature",
        "geometry": _square(174.84, -41.14),
        "properties": {"deciduous_share": 0},
    }
    path = _areas_file(tmp_path, [f])
    with pytest.raises(lh.SpeciesAreasError, match="licence is required"):
        lh.load_species_areas({"path": str(path), "attribution": "x"}, UTM)
    nztm = {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::2193"}}
    with pytest.raises(lh.SpeciesAreasError, match="CRS84"):
        lh.load_species_areas(_cfg(_areas_file(tmp_path, [f], crs=nztm)), UTM)
    with pytest.raises(lh.SpeciesAreasError, match="no features"):
        lh.load_species_areas(_cfg(_areas_file(tmp_path, [])), UTM)


def test_a_known_share_keeps_the_draw_stream() -> None:
    """The stage passes a one-entry share to ``deciduous_of``: with the style's own
    share, a tree's draw is the same as before (ADR 0104 changes only where it decides)."""
    style_shares = {"round_broadleaf": 0.6, "columnar": 0.8}
    for seed in range(50):
        for kind in ("round_broadleaf", "columnar", "conifer"):
            a = np.random.Generator(np.random.PCG64(seed))
            b = np.random.Generator(np.random.PCG64(seed))
            old = season_mod.deciduous_of(a, kind, style_shares)
            new = season_mod.deciduous_of(b, kind, {kind: style_shares.get(kind, 0.0)})
            assert old == new and a.random() == b.random()


def test_a_species_rule_can_differ_from_its_genus_leaf_habit() -> None:
    """Tree fuchsia (Fuchsia excorticata) is deciduous; garden fuchsias stay evergreen."""
    from three_dgeo_tiles.vegetation import taxa
    from three_dgeo_tiles.vegetation.stage import TREE_MODELS

    t = taxa.load_table()
    idx = taxa.model_index(TREE_MODELS)
    shapes = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}

    def leaf(name: str) -> str:
        return taxa.weighted({name: 1}, t, idx, shapes)[0].resolution.leaf

    assert leaf("Fuchsia excorticata") == "D"
    assert leaf("Fuchsia") == "E"
    assert leaf("Kunzea robusta") == "E"
