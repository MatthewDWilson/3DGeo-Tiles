"""A landmark look's own windows as a facade texture (ADR 0157)."""

from __future__ import annotations

import io
import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles import textures
from three_dgeo_tiles.buildings import lookwin, packs

CHURCH: dict[str, Any] = {
    "shape": "lancet", "bay_m": 4.5, "storey_m": 8.0, "width": 0.25, "height": 0.6,
    "sill_m": 2.0, "panes": [2, 4],
}  # fmt: skip


def _grey(jpeg: bytes) -> np.ndarray:
    """Brightness, rows from the storey's floor up."""
    return np.asarray(Image.open(io.BytesIO(jpeg)).convert("L"), dtype=float)[::-1] / 255


def test_which_windows_are_drawn() -> None:
    assert lookwin.drawn(CHURCH)
    assert lookwin.drawn({"shape": "none", "bay_m": 10, "storey_m": 10})
    assert not lookwin.drawn({**CHURCH, "shape": "curtain"})  # keeps the glazed group texture
    assert not lookwin.drawn(None)


def test_a_lancet_is_tall_narrow_and_pointed() -> None:
    lw = lookwin.wall(CHURCH, 7, 0.5)
    assert (lw.bay_m, lw.storey_m) == (4.5, 8.0)
    g = _grey(lw.jpeg)
    dark = g < 0.75
    rows = np.flatnonzero(dark.any(axis=1)) / len(g)
    cols = np.flatnonzero(dark.any(axis=0)) / len(g)
    # from the sill (2.0 m of 8 m) up by 0.6 of the storey, a quarter of the bay wide
    assert abs(rows.min() - 0.25) < 0.02 and abs(rows.max() - 0.85) < 0.02
    assert abs(cols.min() - 0.375) < 0.02 and abs(cols.max() - 0.625) < 0.02
    # the head narrows to a point; a flat head with the same numbers does not
    wide = dark.sum(axis=1)
    assert wide[int(0.84 * len(g))] < 0.5 * wide[int(0.5 * len(g))]
    flat = _grey(lookwin.wall({**CHURCH, "shape": "portrait"}, 7, 0.5).jpeg) < 0.75
    assert flat.sum(axis=1)[int(0.84 * len(g))] > 0.8 * flat.sum(axis=1)[int(0.5 * len(g))]


def test_an_arched_window_has_a_round_head() -> None:
    def widths(shape: str) -> np.ndarray:
        return (_grey(lookwin.wall({**CHURCH, "shape": shape}, 7, 0.5).jpeg) < 0.75).sum(axis=1)

    lancet, arched, flat = widths("lancet"), widths("arched"), widths("portrait")
    n = len(flat)
    full = flat[int(0.5 * n)]
    # 1.1 m wide on an 8 m storey: the round head rises 0.55 m, the pointed one 0.95 m
    assert arched[int(0.79 * n)] > 0.9 * full  # still full width below its springing
    assert lancet[int(0.79 * n)] < 0.9 * full  # the lancet has begun to narrow
    assert arched[int(0.84 * n)] < 0.6 * full
    assert lookwin.key_of({**CHURCH, "shape": "arched"}) != lookwin.key_of(CHURCH)


def test_the_plain_spot_and_the_window_box_match_the_drawing() -> None:
    for w in (
        CHURCH,
        {"shape": "portrait", "bay_m": 3, "storey_m": 4, "width": 0.35, "height": 0.55,
         "sill_m": 0.8, "panes": [2, 3], "shutters": 0.6},
        {"shape": "ribbon", "bay_m": 8, "storey_m": 10, "width": 0.6, "height": 0.08,
         "sill_m": 8.0, "panes": [4, 1]},
        {"shape": "portrait", "bay_m": 3, "storey_m": 3, "width": 0.5, "height": 0.9,
         "sill_m": 0.0},
    ):  # fmt: skip
        lw = lookwin.wall(w, 3, 0.5)
        g = _grey(lw.jpeg)
        n = len(g)
        u, v = lw.blank[0], -lw.blank[1]
        assert g[int(v * n), int(u * n)] > 0.9, w  # plain wall there
        marked = g < 0.93  # glass, the sill ledge, shutters
        rows = np.flatnonzero(marked.any(axis=1)) / n
        cols = np.flatnonzero(marked.any(axis=0)) / n
        assert rows.max() <= lw.window_head + 0.01 and rows.min() >= lw.window_sill - 0.01, w
        assert cols.min() >= lw.window_span[0] - 0.01 and cols.max() <= lw.window_span[1] + 0.01, w
        assert lw.window_head <= 1.0


def test_no_windows_is_plain_wall() -> None:
    lw = lookwin.wall({"shape": "none", "bay_m": 10, "storey_m": 10}, 3, 0.5)
    assert _grey(lw.jpeg).min() > 0.9
    assert lw.window_head == 0.0


def test_same_windows_share_a_texture_and_the_drawing_is_repeatable() -> None:
    assert lookwin.key_of(CHURCH) == lookwin.key_of({**CHURCH, "eaves_m": 0.3, "base": {}})
    assert lookwin.key_of(CHURCH) != lookwin.key_of({**CHURCH, "sill_m": 1.0})
    assert lookwin.key_of({**CHURCH, "shutters": 0.2}) == lookwin.key_of(CHURCH)
    a = textures.opening(5, width=0.3, height=0.5, sill=0.2, arch=0.1, panes=(2, 3))
    textures.opening.cache_clear()
    assert a == textures.opening(5, width=0.3, height=0.5, sill=0.2, arch=0.1, panes=(2, 3))


@pytest.mark.parametrize("shape", ["lancet", "arched"])
def test_the_library_schemas_take_the_new_shapes(shape: str, tmp_path: Path) -> None:
    """Every schema that lists window shapes: the landmark looks (through the pack
    schema's definitions), the packs and the national looks."""
    library = tmp_path / "library"
    shutil.copytree(packs.LIBRARY_DIR, library)
    doc = json.loads((library / "landmarks.json").read_text(encoding="utf-8"))
    church = next(e for e in doc["looks"] if e["look"]["id"] == "church")
    church["look"]["windows"]["shape"] = shape
    (library / "landmarks.json").write_text(json.dumps(doc), encoding="utf-8")
    looks = packs.load_landmarks(library)
    assert any(e["look"]["windows"]["shape"] == shape for e in looks)
    for name in ("pack", "national", "shared"):
        text = (library / f"{name}.schema.json").read_text(encoding="utf-8")
        assert f'"{shape}"' in text, name
    assert shape in lookwin.SHAPES


def test_the_drawing_key_stays_out_of_the_product(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``_look_wall`` is set on a building's record for the drawing only: the companion
    table and the tiles' properties are written from named columns, none of them it."""
    import pyarrow.parquet as pq
    import shapely

    from three_dgeo_tiles.buildings import stage
    from three_dgeo_tiles.tiles.grid import Cell

    assert stage.LOOK_WALL.startswith("_")
    assert stage.LOOK_WALL not in stage.PROPERTY_KEYS
    assert not [k for k in stage.PROPERTY_KEYS if k.startswith("_")]

    class Grid:
        def tile_id(self, cell: Any) -> str:
            return "t"

    record: dict[str, Any] = dict.fromkeys(stage.PROPERTY_KEYS)
    record.update(
        feature_id="b1", l3=Cell(3, 0, 0), geometry=shapely.box(0, 0, 10, 10),
        ground_elev_m=1.0, base_elev_m=1.0, roof_elev_max_m=9.0, roof_elev_at_point_m=9.0,
        source_release="r", source_properties="{}", roofer={}, fallback_reason=None,
        roof_rgba=(1, 2, 3, 255), roof_colour_observed=False, style_seed=1,
        style_choices="{}", roof_dsm_median_abs_m=None, base_gap_max_m=None, area_m2=100.0,
        licence_refs=["x"],
    )  # fmt: skip
    record[stage.LOOK_WALL] = "look-abc"
    record["_party"] = None
    out = tmp_path / "_companion.parquet"
    monkeypatch.setenv("THREEDGEO_REGION", "nz")
    monkeypatch.setattr(stage, "_licence_refs", lambda r, lock: "x")
    stage.BuildingsStage._write_companion(out, [record], Grid(), None)
    names = pq.read_table(out).schema.names
    assert not [n for n in names if n.startswith("_")], names
