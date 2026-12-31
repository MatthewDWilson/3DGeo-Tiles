# SPDX-License-Identifier: AGPL-3.0-or-later
"""The surface that marked bridge decks are measured on (register row 69)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pdal
import pytest
import rasterio
import shapely
import yaml

from three_dgeo_tiles.prepare.deck_surface import (
    NODATA,
    cell_medians,
    deck_classes,
    merge,
    tile_surface,
    without_sides,
    write_surface,
)
from three_dgeo_tiles.transport.bridges import (
    DeckHeights,
    DeckLine,
    DeckProbe,
    deck_profile,
    surface_files,
)

NAN, NONE = np.nan, -np.inf


def _row(*v: float) -> np.ndarray:
    return np.array([v], dtype=np.float32)


def test_cell_medians_are_not_the_railing() -> None:
    cell = np.array([7, 3, 7, 7, 3, 7])
    z = np.array([10.0, 5.0, 10.1, 11.2, 6.0, 10.0], dtype=np.float32)
    cells, mid = cell_medians(cell, z)
    assert cells.tolist() == [3, 7] and mid.tolist() == pytest.approx([5.0, 10.0])
    assert [len(v) for v in cell_medians(cell[:0], z[:0])] == [0, 0]


def test_what_a_marked_deck_is_measured_on() -> None:
    """Bridge points win over a sail; nothing beside them; elsewhere no trees, and never
    more than the surface model."""
    deck = _row(10.0, NAN, NAN, NAN, NAN)
    rest = _row(16.0, 16.0, 3.0, NONE, 8.0)
    marked, surface = merge(deck, rest, _row(16.0, 16.0, 12.0, 12.0, 7.0))
    assert np.array_equal(marked, deck, equal_nan=True)
    assert np.array_equal(surface, _row(10.0, NAN, 3.0, NAN, 7.0), equal_nan=True)


def _raster(path: Path, z: np.ndarray) -> Path:
    t = rasterio.transform.from_origin(1000.0, 2010.0, 1.0, 1.0)
    kind = {"driver": "GTiff", "dtype": "float32", "crs": "EPSG:32612", "nodata": NODATA}
    h, w = z.shape
    with rasterio.open(path, "w", height=h, width=w, count=1, transform=t, **kind) as ds:
        ds.write(z.astype(np.float32), 1)
    return path


@pytest.mark.parametrize("cls", [17, 13])
def test_a_sail_over_a_footway(tmp_path: Path, cls: int) -> None:
    """As on the Cushing Street bridge: deck 10 m, railing 11 m, sail 16 m, channel 0 m."""
    rows = []
    for x in range(20):
        for y in range(10):
            deck = 3 <= y < 6
            rows += [(x + 0.5, y + 0.5, 10.0 if deck else 0.0, cls if deck else 2)] * 3
            if deck:
                rows += [(x + 0.4, y + 0.5, 11.0, cls), (x + 0.6, y + 0.5, 16.0, 1)]
            if y == 8:
                rows.append((x + 0.5, y + 0.5, 7.0, 5))
    pts = np.array(
        [(1000 + x, 2000 + y, z, c) for x, y, z, c in rows],
        dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1")],
    )
    dem = _raster(tmp_path / "dem.tif", np.zeros((10, 30)))
    top = np.zeros((10, 30))
    top[4:7, :20], top[1, :20], top[:, 28:] = 16.0, 7.0, 4.0
    dsm = _raster(tmp_path / "dsm.tif", top)
    parts = []
    for k, part in enumerate((pts[pts["X"] < 1010], pts[pts["X"] >= 1010])):
        laz = tmp_path / f"{k}.laz"
        w = {"type": "writers.las", "filename": str(laz), "minor_version": 4, "dataformat_id": 6}
        pdal.Pipeline(json.dumps([w]), arrays=[part]).execute()
        parts.append(tmp_path / f"{k}.npz")
        job = {"laz": str(laz), "dem": str(dem), "dest": str(parts[-1])}
        got = tile_surface({**job, "deck_classes": [cls]})
        assert got["deck_points"] == 10 * 3 * 4
    dest = tmp_path / "deck.tif"
    stats = write_surface(parts, dem, dsm, dest)
    assert stats["deck_cells"] == 60
    with rasterio.open(dest) as ds:
        marked, z = ds.read(masked=True).filled(np.nan)
    assert (z[4:7, :20] == 10.0).all()  # not the railing, not the sail
    assert np.isnan(z[3, :20]).all() and np.isnan(z[7, :20]).all()  # beside the deck
    assert (z[1, :20] == 0.0).all()  # the ground seen below a tree
    assert np.isnan(z[:, 28:]).all()  # outside the points
    assert np.isfinite(marked).sum() == 60 and (marked[4:7, :20] == 10.0).all()


def test_the_side_of_a_bridge_is_not_its_deck() -> None:
    """Grafton Bridge: bridge points on its side and arch, up to 7 m below the deck."""
    deck = np.full((9, 30), np.nan, dtype=np.float32)
    deck[2:7] = 70.0 + np.arange(30) * 0.05
    side = deck.copy()
    side[2, ::3] -= 7.0
    out = without_sides(side)
    assert np.isnan(out[2, ::3]).all()
    keep = np.isfinite(out)
    assert keep.sum() == np.isfinite(deck).sum() - 10 and (out[keep] == deck[keep]).all()


def test_the_bridge_class_is_the_surveys_own() -> None:
    """Luxembourg's bridges are class 13, which is wires in the ASPRS list: read that way,
    Pont Adolphe fell 43 m to the river."""
    path = Path(__file__).parents[4] / "config" / "pipeline.yml"
    cfg = yaml.safe_load(path.read_text())["prepare"]["deck_classes"]
    assert deck_classes(cfg, "act.lidar2024") == [13]
    assert deck_classes(cfg, "linz.lidar") == [17]
    assert deck_classes({}, "linz.lidar") == []  # a config from before the key


def _deck(tmp_path: Path, marked_m: int) -> tuple[DeckProbe, dict[str, float]]:
    """A deck 6 m up and 40 m long, marked as a bridge along ``marked_m``, that the surface
    model shows 6 m too high."""
    marked = np.full((10, 40), np.nan)
    marked[:, :marked_m] = 6.0
    files = [str(_raster(tmp_path / "dsm.tif", np.full((10, 40), 12.0))), str(tmp_path / "d.tif")]
    t = rasterio.transform.from_origin(1000.0, 2010.0, 1.0, 1.0)
    kind = {"driver": "GTiff", "dtype": "float32", "crs": "EPSG:32612", "nodata": NODATA}
    with rasterio.open(files[1], "w", height=10, width=40, count=2, transform=t, **kind) as ds:
        for band in (1, 2):
            ds.write(np.where(np.isnan(marked), NODATA, marked).astype(np.float32), band)
    cfg = yaml.safe_load((Path(__file__).parents[4] / "config" / "pipeline.yml").read_text())
    return DeckProbe(files, (1000.0, 2000.0, 1040.0, 2010.0)), cfg["transport"]["bridges"]


@pytest.mark.parametrize(("marked_m", "h"), [(40, 6.0), (24, 6.0), (12, 12.0), (0, 12.0)])
def test_only_a_deck_with_half_of_it_marked_leaves_the_surface_model(
    tmp_path: Path, marked_m: int, h: float
) -> None:
    probe, cfg = _deck(tmp_path, marked_m)
    line = shapely.LineString([(1001, 2005), (1039, 2005)])
    ground = lambda x, y: np.zeros(len(x))  # noqa: E731
    got = deck_profile(line, 2.0, probe, ground, cfg)
    assert got.z == pytest.approx(np.full(len(got.z), h))
    if h == 12.0:  # exactly what the surface model alone gives
        alone = DeckProbe([str(tmp_path / "dsm.tif"), ""], (1000.0, 2000.0, 1040.0, 2010.0))
        assert got.to_json() == deck_profile(line, 2.0, alone, ground, cfg).to_json()


def test_a_marked_deck_under_an_open_roof(tmp_path: Path) -> None:
    """Grafton Bridge: the choice of surface holds where part of the deck is under a roof."""
    probe, cfg = _deck(tmp_path, 40)
    deck = DeckLine(shapely.LineString([(1001, 2005), (1039, 2005)]), 2.0)
    roof = shapely.box(1010, 2000, 1020, 2010)
    heights = DeckHeights([deck], [roof], probe, lambda x, y: np.zeros(len(x)), cfg, 2.0)
    assert heights.profile(deck)[0].z == pytest.approx(np.full(20, 6.0))


def _ramp(tmp_path: Path, marked: bool, grade: float) -> tuple[DeckProbe, dict[str, float]]:
    """A deck that climbs from 2 m at ``grade`` along 40 m, the same in both rasters."""
    ramp = np.tile(2.0 + grade * (np.arange(40) + 0.5), (10, 1))
    files = [str(_raster(tmp_path / "dsm.tif", ramp)), str(tmp_path / "d.tif")]
    t = rasterio.transform.from_origin(1000.0, 2010.0, 1.0, 1.0)
    kind = {"driver": "GTiff", "dtype": "float32", "crs": "EPSG:32612", "nodata": NODATA}
    with rasterio.open(files[1], "w", height=10, width=40, count=2, transform=t, **kind) as ds:
        ds.write((ramp if marked else np.full_like(ramp, NODATA)).astype(np.float32), 1)
        ds.write(ramp.astype(np.float32), 2)
    cfg = yaml.safe_load((Path(__file__).parents[4] / "config" / "pipeline.yml").read_text())
    return DeckProbe(files, (1000.0, 2000.0, 1040.0, 2010.0)), cfg["transport"]["bridges"]


@pytest.mark.parametrize(
    ("marked", "stairs", "grade", "steepest"),
    [
        (True, False, 0.11, 0.11),  # a real ramp is kept
        (True, False, 0.30, 0.12),
        (False, False, 0.11, 0.08),  # it may be a tree
        (True, True, 0.50, 0.50),  # stairs keep their own limit on either surface
        (False, True, 0.50, 0.50),
    ],
)
@pytest.mark.parametrize("roof", [False, True])
def test_only_marked_decks_may_be_steeper_than_a_road(
    tmp_path: Path, marked: bool, stairs: bool, grade: float, steepest: float, roof: bool
) -> None:
    probe, cfg = _ramp(tmp_path, marked, grade)
    deck = DeckLine(shapely.LineString([(1001, 2005), (1039, 2005)]), 2.0, stairs=stairs)
    roofs = [shapely.box(1018, 2000, 1021, 2010)] if roof else []
    ground = lambda x, y: np.zeros(len(x))  # noqa: E731
    got = DeckHeights([deck], roofs, probe, ground, cfg, 2.0).profile(deck)[0]
    slopes = np.diff(got.z) / np.diff(got.stations)
    assert slopes.max() == pytest.approx(steepest, abs=0.02 * steepest + 0.002)


def test_a_config_from_before_the_key_keeps_the_road_limit(tmp_path: Path) -> None:
    probe, cfg = _ramp(tmp_path, True, 0.11)
    old = {k: v for k, v in cfg.items() if k != "max_grade_marked"}
    line = shapely.LineString([(1001, 2005), (1039, 2005)])
    got = deck_profile(line, 2.0, probe, lambda x, y: np.zeros(len(x)), old)
    assert (np.diff(got.z) / np.diff(got.stations)).max() == pytest.approx(0.08, abs=0.003)


def test_surface_files(tmp_path: Path) -> None:
    prep = SimpleNamespace(dir=tmp_path, outputs={"dsm": {"file": "dsm_1m.tif"}})
    assert surface_files(prep) == (str(tmp_path / "dsm_1m.tif"), "")  # type: ignore[arg-type]
    prep.outputs["deck_surface"] = {"file": "deck.tif"}
    assert surface_files(prep) == tuple(  # type: ignore[arg-type]
        str(tmp_path / f) for f in ("dsm_1m.tif", "deck.tif")
    )
    prep.outputs = {}
    assert surface_files(prep) is None  # type: ignore[arg-type]
