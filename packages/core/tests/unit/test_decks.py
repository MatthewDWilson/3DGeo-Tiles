# SPDX-License-Identifier: AGPL-3.0-or-later
"""Buildings under a bridge (ADR 0016, second amendment of 30 December 2026; #381)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pytest
import rasterio
import shapely
import yaml
from rasterio.transform import from_origin

from three_dgeo_tiles.buildings import decks, stage, surface_check
from three_dgeo_tiles.buildings.cityjson import Feature
from three_dgeo_tiles.transport.bridges import DeckProfile

X, Y = 1_570_000.0, 5_180_000.0
CONFIG = yaml.safe_load(
    (Path(__file__).parents[4] / "config" / "pipeline.yml").read_text(encoding="utf-8")
)
CFG = CONFIG["buildings"]["deck_check"]
LINE = shapely.LineString([(X, Y + 5), (X + 200, Y + 5)])


def _deck(z: float = 40.0) -> decks.Deck:
    st = np.array([0.0, 200.0])
    return decks.Deck(LINE, 9.0, DeckProfile(st, np.full(2, z), np.zeros(2), "dsm_median", 1.0))


def _points(heights: list[tuple[int, float, float]], y: tuple[float, float] = (0, 10)) -> Any:
    """``n`` points spread from ``z0`` to ``z1`` each, on a 10 x 10 m building."""
    rng = np.random.default_rng(1)
    z = np.concatenate([rng.uniform(a, b, n) for n, a, b in heights])
    return np.column_stack([X + rng.uniform(50, 60, len(z)), Y + rng.uniform(*y, len(z)), z])


def _limit(p: Any, top: float = 41.0, deck: float = 40.0) -> float | None:
    return decks.deck_limit(p, np.zeros(len(p)), top, [_deck(deck)], CFG)


def test_the_deck_above_a_low_building_is_left_out() -> None:
    p = _points([(300, 9.0, 11.0), (150, 39.8, 41), (50, 41, 42.5)])  # railings up to 2.5 m
    limit = _limit(p)
    assert limit == pytest.approx(32.0)
    assert int((p[:, 2] > limit).sum()) == 200
    assert (
        _limit(_points([(300, 9.0, 11.0), (150, 39.8, 41), (50, 41, 42.5), (10, 45, 48)]))
        is not None
    )  # masts


@pytest.mark.parametrize(
    ("heights", "top"),
    [
        ([(300, 9, 11), (100, 0, 40), (200, 39.8, 42)], 42.0),  # a lift tower: points all the way
        ([(150, 5, 7), (200, 39.8, 42), (200, 42, 48)], 48.0),  # a building taller than the deck
        ([(150, 5, 7), (200, 42, 43.8)], 43.8),  # a roof 2 to 4 m above a footbridge
        ([(5, 5, 7), (200, 39.8, 42)], 42.0),  # nothing left below to make a roof from
        ([(300, 9, 11), (20, 39.8, 41)], 12.0),  # roofer's model does not reach the deck
        ([(300, 9, 11)], 41.0),  # no point at the deck
    ],
)
def test_other_buildings_are_left_alone(heights: Any, top: float) -> None:
    assert _limit(_points(heights), top) is None


def test_a_tall_part_away_from_the_bridge_stays() -> None:
    low, tall = _points([(300, 9, 11)]), _points([(200, 39.8, 42)], y=(30, 40))
    assert _limit(np.concatenate([low, tall, _points([(20, 39.8, 41)])])) is None


def test_a_low_deck_and_no_deck_do_nothing() -> None:
    p = _points([(300, 0.0, 1.0), (200, 3.9, 4.2)])
    assert _limit(p, 4.2, deck=4.0) is None
    assert decks.deck_limit(p, np.zeros(len(p)), 4.2, [], CFG) is None


def test_bridge_parts_and_their_widths() -> None:
    recs = [
        {"geometry": LINE, "class": "primary", "width_m": None, "level": 1, "is_bridge": True},
        {"geometry": LINE, "class": "footway", "width_m": 3.0, "level": 1, "is_bridge": True},
        {"geometry": LINE, "class": "primary", "width_m": None, "level": 0},
        {"geometry": None, "class": "primary", "level": 1},
    ]
    lines = decks.deck_lines(recs, {"primary": 12.0}, 5.0)
    assert [d.width_m for d in lines] == [12.0, 3.0]
    assert [d.level for d in lines] == [1, 1]
    no_level = {"geometry": LINE, "class": "primary", "level": 0, "is_bridge": True}
    assert [d.level for d in decks.deck_lines([no_level], {}, 5.0)] == [1]
    assert decks.mapped_level('{"level": 2}') == 2
    assert decks.mapped_level('{"level": null}') == 0 == decks.mapped_level(None)
    near, far = shapely.box(X, Y + 16, X + 5, Y + 20), shapely.box(X, Y + 90, X + 5, Y + 95)
    assert decks.lines_near(lines, [near], 6.0) == lines[:1]  # 11 m away: 12/2 + 6 reaches it
    assert decks.lines_near(lines, [far], 6.0) == [] == decks.lines_near([], [near], 6.0)


def _raster(path: Path, z: np.ndarray) -> str:
    with rasterio.open(
        path, "w", driver="GTiff", height=z.shape[0], width=z.shape[1], count=1, dtype="float32",
        crs="EPSG:2193", transform=from_origin(X, Y + 40, 1, 1), nodata=-9999.0,
    ) as ds:  # fmt: skip
        ds.write(z.astype(np.float32), 1)
    return str(path)


@pytest.mark.parametrize("first", ["tower", "footprint", "empty", "none"])
def test_check_decks_makes_the_roof_again(
    first: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The deck is measured on the DSM; only the building below it is made again, also when
    roofer gave it no model: only the flat footprint, or nothing."""
    surface = np.zeros((60, 200))
    surface[30:40, :] = 40.0  # the deck, y from 0 to 10
    job = {
        "dsm": _raster(tmp_path / "dsm.tif", surface),
        "deck_surfaces": [str(tmp_path / "dsm.tif"), ""],
        "dem": _raster(tmp_path / "dem.tif", np.zeros((60, 200))),
        "deck_check": CFG, "deck_profile": CONFIG["transport"]["bridges"],
        "laz": [], "roofer": "roofer",
    }  # fmt: skip
    under, away = (
        shapely.box(X + 50, Y, X + 60, Y + 10),
        shapely.box(X + 50, Y + 25, X + 60, Y + 35),
    )
    line = shapely.LineString([(X + 5, Y + 5), (X + 195, Y + 5)])
    job["decks"] = [(shapely.to_wkb(line, hex=True), 10.0, 2)]
    job["levels"] = {"under": 1}

    made = {"rf_success": True, "rf_extrusion_mode": "standard"}

    def model(fid: str, g: Any, top: float) -> Feature:
        xy = np.asarray(g.exterior.coords)[:4]
        return Feature(
            fid, dict(made), np.column_stack([np.tile(xy, (2, 1)), np.repeat([0.0, top], 4)]), {}
        )

    features = {"under": model("under", under, 42.0), "away": model("away", away, 12.0)}
    class6 = {"under": _points([(300, 9, 11), (200, 39.8, 42)]), "away": _points([(300, 9, 11)])}
    if first == "footprint":
        flat = features["under"].vertices[:4]
        skipped = {"rf_success": True, "rf_extrusion_mode": "skip"}
        features["under"] = Feature("under", skipped, flat, {})
    elif first == "empty":
        features["under"] = Feature("under", {}, np.zeros((0, 3)), {})
    elif first == "none":
        del features["under"]
    seen: dict[str, Any] = {}

    def clean(_laz: Any, polys: Any, limits: Any, path: Path) -> None:
        path.parent.mkdir(parents=True)
        path.write_bytes(b"")
        seen.update(polys=sorted(polys), limits=dict(limits))

    monkeypatch.setattr(surface_check, "write_clean_laz", clean)
    monkeypatch.setattr(stage, "run_batch", lambda _job: {"cityjsonseq": "again.city.jsonl"})
    monkeypatch.setattr(
        stage, "read_cityjsonseq", lambda _p: ({}, iter([model("under", under, 11.0)]))
    )
    # mapped at the bridge's level or above, it stands on the deck (Grafton Bridge's shelters)
    for level in (2, 3):
        on_it = {**job, "levels": {"under": level}}
        assert not stage.check_decks(on_it, tmp_path, dict(features), {"under": under}, class6)
        assert not seen and len(class6["under"]) == 500
    removed = stage.check_decks(job, tmp_path, features, {"under": under, "away": away}, class6)
    assert removed == {"under": 200}
    assert seen["polys"] == ["under"]
    assert seen["limits"]["under"] == pytest.approx(32.0, abs=0.1)
    assert features["under"].vertices[:, 2].max() == 11.0
    assert features["away"].vertices[:, 2].max() == 12.0
    assert len(class6["under"]) == 300 == len(class6["away"])


ROOF_CFG = CONFIG["buildings"]["bridge_roof"]
PROFILE_CFG = CONFIG["transport"]["bridges"]


def _on_bridges(
    *footprints: tuple[str, str | None, int, shapely.Geometry],
    deck_m: float = 37.0,
    lines: tuple[decks.DeckLine, ...] = (
        decks.DeckLine(shapely.LineString([(0, 0), (200, 0)]), 12.0, 1),
    ),
) -> dict[str, float]:
    """The rule over flat ground at 10 m, with the surface at ``deck_m`` above it on the
    bridge."""

    def ground(x: Any, y: Any) -> Any:
        return np.full(len(np.asarray(x)), 10.0)

    def surface(x: Any, y: Any) -> Any:
        return np.where(np.abs(np.asarray(y)) <= 8.0, 10.0 + deck_m, 10.0)

    return decks.roofs_on_bridges(
        footprints, lines, lambda box: (surface, ground), PROFILE_CFG, ROOF_CFG
    )


def test_a_shelter_on_a_high_bridge_is_found_with_the_deck_height() -> None:
    roof = shapely.box(20, 3, 180, 5)  # Grafton Bridge: 2 m wide along the footpath
    assert _on_bridges(("a", "roof", 2, roof)) == {"a": 37.0}
    assert _on_bridges(("a", "shelter", 1, roof)) == {"a": 37.0}  # mapped at the deck's level


@pytest.mark.parametrize(
    ("cls", "level", "geom", "deck_m"),
    [
        ("roof", 1, shapely.box(20, 3, 60, 5), 37.0),  # mapped below a bridge at level 2
        ("roof", 0, shapely.box(20, 3, 60, 5), 37.0),  # at the ground
        (None, 3, shapely.box(20, 3, 60, 5), 37.0),  # a building: it may have walls
        ("roof", 3, shapely.box(20, 0, 60, 40), 37.0),  # mostly beside the bridge
        ("roof", 3, shapely.box(20, 60, 60, 70), 37.0),  # nowhere near it
        ("roof", 3, shapely.box(20, 3, 60, 5), 0.5),  # a "bridge" at the ground (Zurich)
    ],
)
def test_other_roofs_are_left_alone(
    cls: str | None, level: int, geom: shapely.Geometry, deck_m: float
) -> None:
    line = decks.DeckLine(shapely.LineString([(0, 0), (200, 0)]), 12.0, 2)
    assert _on_bridges(("a", cls, level, geom), deck_m=deck_m, lines=(line,)) == {}


def test_no_bridges_no_roofs_on_them() -> None:
    assert _on_bridges(("a", "roof", 2, shapely.box(0, 0, 5, 5)), lines=()) == {}
