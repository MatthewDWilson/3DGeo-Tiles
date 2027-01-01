# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fences, hedges and walls (issue #31, ADR 0038): rules, meshes, evidence."""

from __future__ import annotations

import io
import json
import zlib
from pathlib import Path

import numpy as np
import pytest
import rasterio
import shapely
from PIL import Image
from rasterio.transform import from_origin

from three_dgeo_tiles.barriers import rules
from three_dgeo_tiles.barriers.mesh import SINK_M, hedge_cards, wall_mesh
from three_dgeo_tiles.barriers.stage import KINDS, _texture, _write_tile, barrier_evidence
from three_dgeo_tiles.crs import Anchor, geodetic_to_ecef, vertical_transformer
from three_dgeo_tiles.gltf.writer import MaterialSpec, TextureSpec
from three_dgeo_tiles.style import default_style_path, load_style
from three_dgeo_tiles.textures import masonry, paling
from three_dgeo_tiles.validator import run_validator, validator_main
from three_dgeo_tiles.vegetation.instancing import leaf_texture

SPEC = load_style().section("barrier")
X0, Y0 = 1570000.0, 5190000.0


def rng_for(key: str) -> np.random.Generator:
    # Not hash(): Python salts it in every process, so each run would draw other fences
    return np.random.Generator(np.random.PCG64(zlib.crc32(key.encode())))


def test_mapped_barriers_lines_and_polygons() -> None:
    line = shapely.LineString([(X0, Y0), (X0 + 20, Y0)])
    hedge = shapely.box(X0, Y0 + 10, X0 + 10, Y0 + 12)
    recs = [
        {"id": "a", "subtype": "barrier", "class": "fence", "geometry": line, "height": 1.2},
        {"id": "b", "subtype": "barrier", "class": "hedge", "geometry": hedge},
        {"id": "c", "subtype": "barrier", "class": "gate", "geometry": shapely.Point(X0, Y0)},
        {"id": "d", "subtype": "barrier", "class": "bollard", "geometry": line},
        {"id": "e", "subtype": "power", "class": "fence", "geometry": line},
    ]
    got = rules.mapped_barriers(recs, SPEC, shapely.box(X0 - 50, Y0 - 50, X0 + 50, Y0 + 50))
    assert [(b.feature_id, b.type, b.height_m) for b in got] == [
        ("barrier:overture:a", "paling_fence", 1.2),
        ("barrier:overture:b", "hedge", None),
    ]
    assert got[1].line.length == pytest.approx(24.0)  # the polygon's ring


def test_houses_by_area_and_zone() -> None:
    zone = shapely.box(X0, Y0, X0 + 100, Y0 + 100)
    bl = [
        {"feature_id": "h1", "geometry": shapely.box(X0 + 10, Y0 + 10, X0 + 20, Y0 + 20)},  # 100
        {"feature_id": "shed", "geometry": shapely.box(X0 + 30, Y0 + 10, X0 + 33, Y0 + 13)},
        {"feature_id": "out", "geometry": shapely.box(X0 + 200, Y0, X0 + 210, Y0 + 10)},
        {"feature_id": "mall", "geometry": shapely.box(X0 + 40, Y0 + 40, X0 + 90, Y0 + 90)},
    ]
    assert [h[0] for h in rules.houses(bl, zone, (60, 400))] == ["h1"]


def test_blocks_are_cut_by_streets() -> None:
    zone = shapely.box(X0, Y0, X0 + 100, Y0 + 100)
    street = shapely.box(X0, Y0 + 45, X0 + 100, Y0 + 55)
    got = rules.blocks(zone, street, 2.5)
    assert len(got) == 2
    assert all(p.distance(street) == pytest.approx(2.5) for p in got)


def test_plots_divide_a_block_among_houses() -> None:
    block = shapely.box(X0, Y0, X0 + 60, Y0 + 30)
    fps = [
        (f"h{i}", shapely.box(X0 + 5 + 20 * i, Y0 + 10, X0 + 15 + 20 * i, Y0 + 20))
        for i in range(3)
    ]
    cells = rules.plots(block, fps)
    assert [fid for fid, _ in cells] == ["h0", "h1", "h2"]
    assert sum(c.area for _, c in cells) == pytest.approx(block.area, rel=1e-3)
    assert all(c.contains(g) for (_, c), (_, g) in zip(cells, fps, strict=True))


def test_plots_with_touching_footprints() -> None:
    block = shapely.box(X0, Y0, X0 + 40, Y0 + 30)
    a = shapely.box(X0 + 5, Y0 + 10, X0 + 20, Y0 + 20)
    b = shapely.box(X0 + 20, Y0 + 10, X0 + 35, Y0 + 20)  # shares a wall with a
    assert [f for f, _ in rules.plots(block, [("a", a), ("b", b)])] == ["a", "b"]


def test_plot_boundaries_run_between_walls_not_centres() -> None:
    """A large house beside a small one: the boundary lies midway between their walls
    (x = 25), not midway between their centres (x = 27.5)."""
    block = shapely.box(X0, Y0, X0 + 50, Y0 + 30)
    big = shapely.box(X0 + 5, Y0 + 5, X0 + 20, Y0 + 25)
    small = shapely.box(X0 + 30, Y0 + 10, X0 + 40, Y0 + 20)
    cells = dict(rules.plots(block, [("a", big), ("b", small)]))
    shared = cells["a"].intersection(cells["b"])
    xy = shapely.get_coordinates(shared) - [X0, Y0]
    beside = (xy[:, 1] >= 10) & (xy[:, 1] <= 20)  # where both walls face each other
    assert beside.any() and np.allclose(xy[beside, 0], 25.0, atol=0.6)


def _two_house_block() -> tuple[
    shapely.Polygon, list[tuple[str, shapely.Polygon]], dict, shapely.Polygon
]:
    block = shapely.box(X0, Y0, X0 + 40, Y0 + 30)  # street along the south edge
    street = shapely.box(X0 - 10, Y0 - 12.5, X0 + 50, Y0 - 2.5)
    fps = {
        "h0": shapely.box(X0 + 5, Y0 + 8, X0 + 15, Y0 + 18),
        "h1": shapely.box(X0 + 25, Y0 + 8, X0 + 35, Y0 + 18),
    }
    cells = rules.plots(block, list(fps.items()))
    return block, cells, fps, street


def test_rule_boundaries_front_side_and_edges() -> None:
    block, cells, fps, street = _two_house_block()
    obstacles = shapely.union_all([g.buffer(0.4) for g in fps.values()])
    spec = {**SPEC, "rules": {**SPEC["rules"], "front_weights": {"low_wall": 1.0}}}
    got = rules.rule_boundaries(block, cells, fps, street, obstacles, spec, rng_for)
    roles = {r: [b for b in got if b.role == r] for r in ("front", "side", "edge")}
    # Fronts along the street, each with a driveway gap: 2 pieces per 20 m plot.
    assert len(roles["front"]) == 4
    assert all(b.type == "low_wall" for b in roles["front"])
    # 40 m of street front, less two 3 m gaps; fronts do not turn the corners.
    assert sum(b.line.length for b in roles["front"]) == pytest.approx(40 - 2 * 3.0, abs=0.2)
    assert all(b.line.distance(street) == pytest.approx(2.5, abs=0.06) for b in roles["front"])
    # One shared side line between the plots, the full depth of the block.
    assert len(roles["side"]) == 1
    assert roles["side"][0].line.length == pytest.approx(30.0)
    # Edges: the west, east and north sides of the block.
    assert sum(b.line.length for b in roles["edge"]) == pytest.approx(30 + 30 + 40, abs=0.2)
    assert all(not b.line.intersects(obstacles) for b in got)


def test_rule_boundaries_front_none_and_obstacles() -> None:
    block, cells, fps, street = _two_house_block()
    driveway = shapely.box(X0 + 18, Y0 - 3, X0 + 22, Y0 + 31)  # covers the shared line
    obstacles = shapely.union_all([*(g.buffer(0.4) for g in fps.values()), driveway])
    spec = {**SPEC, "rules": {**SPEC["rules"], "front_weights": {"none": 1.0}}}
    got = rules.rule_boundaries(block, cells, fps, street, obstacles, spec, rng_for)
    assert not [b for b in got if b.role == "front"]
    assert not [b for b in got if b.role == "side"]


def test_rule_lines_stop_at_a_stream_mapped_as_a_line() -> None:
    """Register row 72: a line has no width, so fences crossed the stream drawn for it."""
    from three_dgeo_tiles.barriers.stage import water_obstacles
    from three_dgeo_tiles.water.stage import channels

    block, cells, fps, street = _two_house_block()
    line = shapely.LineString([(X0 - 20, Y0 + 24), (X0 + 60, Y0 + 24)])
    pond = shapely.box(X0 + 100, Y0, X0 + 110, Y0 + 10)
    recs = [
        {"feature_id": "s", "class": "stream", "geometry": line},
        {"feature_id": "p", "class": "pond", "geometry": pond},
    ]
    widths = {"stream": 3.0, "default": 2.0}
    halo = block.buffer(200)
    water = water_obstacles(recs, halo, widths)
    drawn = channels({"s": recs[0]}, halo, widths)[0][1]
    assert water == [pond, drawn]  # as mapped, and exactly what the water stage draws
    assert drawn.bounds[3] - drawn.bounds[1] == pytest.approx(3.0)

    def crossing(obstacles: list) -> tuple[float, list[float]]:
        got = rules.rule_boundaries(
            block, cells, fps, street, shapely.union_all(obstacles), SPEC, rng_for
        )
        side = sorted(b.line.length for b in got if b.role == "side")
        return sum(b.line.intersection(drawn).length for b in got), side

    assert crossing([line])[0] == pytest.approx(9.0, abs=0.1)  # two edges and the side line
    over, side = crossing(water)
    assert over == pytest.approx(0.0, abs=1e-6)
    assert side == pytest.approx([4.5, 22.5])  # the side line stops at both banks


def test_choose_type() -> None:
    line = shapely.LineString([(0, 0), (5, 0)])
    rng = np.random.Generator(np.random.PCG64(1))
    mapped = rules.Boundary("barrier:overture:x", "wall", "mapped", line)
    front = rules.Boundary("barrier:rule:a", "picket_fence", "front", line)
    side = rules.Boundary("barrier:rule:b", "", "side", line)
    assert rules.choose_type(mapped, rng, SPEC, True) == "wall"
    assert rules.choose_type(front, rng, SPEC, False) == "picket_fence"
    assert rules.choose_type(front, rng, SPEC, True) == "hedge"
    assert rules.choose_type(side, rng, SPEC, True) == "hedge"
    assert rules.choose_type(side, rng, SPEC, False) in SPEC["rules"]["side_weights"]


def test_a_dry_style_makes_no_hedge_from_green_along_a_plot_line() -> None:
    """Register row 64: desert scrub beside a rule line at Catalina."""
    line = shapely.LineString([(0, 0), (5, 0)])
    side = rules.Boundary("barrier:rule:b", "", "side", line)
    front = rules.Boundary("barrier:rule:a", "low_wall", "front", line)
    mapped = rules.Boundary("barrier:overture:x", "hedge", "mapped", line)
    sonoran = load_style(default_style_path().with_name("sonoran.json")).section("barrier")
    assert sonoran["hedge_evidence"] is False
    assert rules.hedge_seen(side, SPEC, 0.9, 0.6) and not rules.hedge_seen(side, SPEC, 0.5, 0.6)
    assert not rules.hedge_seen(mapped, SPEC, 0.9, 0.6)
    for seed in range(20):
        rng = np.random.Generator(np.random.PCG64(seed))
        seen = rules.hedge_seen(side, sonoran, 0.9, 0.6)
        assert not seen
        assert rules.choose_type(side, rng, sonoran, seen) in ("wall", "paling_fence")
        assert rules.choose_type(front, rng, sonoran, seen) == "low_wall"
        assert rules.choose_type(mapped, rng, sonoran, seen) == "hedge"


def test_a_dry_style_keeps_plot_lines_near_the_house() -> None:
    """Register row 64: the plots of Catalina's houses run into open desert."""
    block = shapely.box(X0, Y0, X0 + 120, Y0 + 90)
    house = shapely.box(X0 + 20, Y0 + 8, X0 + 32, Y0 + 18)
    other = shapely.box(X0 + 90, Y0 + 8, X0 + 100, Y0 + 18)
    fps = {"h0": house, "h1": other}
    cells = rules.plots(block, list(fps.items()))
    street = shapely.box(X0 - 10, Y0 - 12.5, X0 + 130, Y0 - 2.5)
    homes = shapely.union_all(list(fps.values()))
    far = {}
    for style in ("default", "sonoran"):
        spec = load_style(default_style_path().with_name(f"{style}.json")).section("barrier")
        # Every front has a wall: where a style may leave fronts open, there can be no line
        spec = {**spec, "rules": {**spec["rules"], "front_weights": {"wall": 1.0}}}
        got = rules.rule_boundaries(block, cells, fps, street, homes.buffer(0.4), spec, rng_for)
        assert got
        ends = [shapely.Point(c) for b in got for c in shapely.get_coordinates(b.line)]
        far[style] = max(homes.distance(p) for p in ends)
    assert far["sonoran"] <= 15.0 + 0.1 < far["default"] <= 30.0 + 0.1


def test_full_detail_keeps_the_dry_styles_barriers() -> None:
    """Catalina and Tucson are built with the desert style and ``--detail``."""
    sonoran = default_style_path().with_name("sonoran.json")
    detailed = load_style(sonoran, detail=True).section("barrier")
    assert detailed["hedge_evidence"] is False and detailed["rules"]["reach_m"] == 15
    assert detailed == load_style(sonoran).section("barrier")


def test_only_the_dry_style_sets_hedge_evidence() -> None:
    """The other styles are as they were, so their products keep their fingerprints."""
    styles = default_style_path().parent
    found = [
        p.stem
        for p in sorted(styles.glob("*.json"))
        if p.name != "schema.json" and "hedge_evidence" in json.loads(p.read_text())["barrier"]
    ]
    assert found == ["sonoran"]


def test_wall_mesh_box_on_the_ground() -> None:
    line = shapely.LineString([(0, 0), (10, 0)])
    m = wall_mesh(line, 1.8, 0.2, lambda x, y: np.full(len(x), 5.0), step=3.0)
    spans = 4  # 10 m at <= 3 m
    assert len(m.tris) == 2 * (3 * spans + 2)
    assert m.xyz[:, 2].min() == pytest.approx(5.0 - SINK_M)
    assert m.xyz[:, 2].max() == pytest.approx(6.8)
    assert m.xyz[:, 1].min() == pytest.approx(-0.1) and m.xyz[:, 1].max() == pytest.approx(0.1)
    # Every face points away from the box's centre line (outward, counter-clockwise).
    p = m.xyz[m.tris]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    centre = p.mean(axis=1) - np.array([5.0, 0.0, 5.0 + (1.8 - SINK_M) / 2])
    centre[:, 0] = np.where(np.abs(centre[:, 0]) < 4.99, 0.0, centre[:, 0])
    assert (np.einsum("ij,ij->i", n, centre) > 0).all()
    # Metric UVs: along the line and up the face.
    assert m.uv[:, 0].max() == pytest.approx(10.0)


def test_wall_mesh_follows_the_ground() -> None:
    line = shapely.LineString([(0, 0), (9, 0)])
    m = wall_mesh(line, 1.0, 0.1, lambda x, y: x * 0.5, step=3.0)
    top = m.xyz[m.xyz[:, 2] > m.xyz[:, 0] * 0.5]
    assert np.allclose(top[:, 2] - top[:, 0] * 0.5, 1.0)


@pytest.mark.parametrize("tex", [paling, masonry])
def test_barrier_textures_tile_and_are_deterministic(tex: object) -> None:
    a = tex()  # type: ignore[operator]
    assert a == tex.__wrapped__()  # type: ignore[attr-defined]
    img = np.asarray(Image.open(io.BytesIO(a)).convert("L"), dtype=float) / 255
    assert 0.7 < img.mean() < 0.95  # near white: COLOR_0 carries the colour
    # Seamless: the step across the wrap is no larger than the largest step inside.
    for axis in (0, 1):
        inner = np.abs(np.diff(img, axis=axis)).max(axis=axis).max()
        wrap = np.abs(np.take(img, 0, axis=axis) - np.take(img, -1, axis=axis)).max()
        assert wrap <= inner + 1e-9


def _raster(path: Path, data: np.ndarray, res: float) -> None:
    bands = data if data.ndim == 3 else data[None]
    with rasterio.open(
        path, "w", driver="GTiff", width=bands.shape[2], height=bands.shape[1],
        count=bands.shape[0], dtype=bands.dtype, crs="EPSG:2193",
        transform=from_origin(X0, Y0 + bands.shape[1] * res, res, res),
    ) as ds:  # fmt: skip
        ds.write(bands)


def test_evidence_finds_a_hedge(tmp_path: Path) -> None:
    n = 40  # 40 m square at 1 m; the ortho at 0.25 m
    dem = np.zeros((n, n), dtype=np.float32)
    dsm = dem.copy()
    dsm[18:22, :] = 1.5  # a 4 m strip of growth along y = 18..22 (rows from the top)
    ortho = np.full((3, 4 * n, 4 * n), 150, dtype=np.uint8)
    ortho[1, 4 * 18 : 4 * 22, :] = 200  # green there
    ortho[0, 4 * 18 : 4 * 22, :] = 90
    ortho[2, 4 * 18 : 4 * 22, :] = 80
    _raster(tmp_path / "dem.tif", dem, 1.0)
    _raster(tmp_path / "dsm.tif", dsm, 1.0)
    _raster(tmp_path / "ortho.tif", ortho, 0.25)
    y_hedge = Y0 + n - 20  # the strip's centre in NZTM
    on = shapely.LineString([(X0 + 5, y_hedge), (X0 + 35, y_hedge)])
    off = shapely.LineString([(X0 + 5, Y0 + 5), (X0 + 35, Y0 + 5)])
    job = {
        "lines": [("on", shapely.to_wkb(on, hex=True)), ("off", shapely.to_wkb(off, hex=True))],
        "dem": str(tmp_path / "dem.tif"),
        "dsm": str(tmp_path / "dsm.tif"),
        "ortho": str(tmp_path / "ortho.tif"),
        "evidence": {
            "step_m": 1.0, "offset_m": 0.75, "ndsm_min_m": 0.6, "ndsm_max_m": 3.5,
            "exg_min": 0.04, "share_min": 0.6, "hedge_height_m": [0.8, 3.0],
        },
    }  # fmt: skip
    got = barrier_evidence(job)["lines"]
    assert got["on"]["share"] > 0.9
    assert got["on"]["height"] == pytest.approx(1.5, abs=0.1)
    assert got["off"]["share"] == 0.0


needs_node = pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")


@needs_node
def test_no_photo_gives_no_evidence() -> None:
    """A site without imagery: the job carries no photo, and no file is opened."""
    line = shapely.LineString([(0, 0), (40, 0)])
    job = {
        "lines": [("a", shapely.to_wkb(line, hex=True))],
        "dem": "no-such-dem.tif",
        "dsm": "no-such-dsm.tif",
        "ortho": None,
        "evidence": {},
    }
    assert barrier_evidence(job) == {"lines": {}}


def test_barriers_tile_validates(tmp_path: Path) -> None:
    """One GLB with a primitive per material kind (fence, wall, hedge, rail), textured
    where the style has a texture, the hedge's leaf cards cut out (ADR 0102), and one
    property-table row per feature."""
    lon, lat, h = 172.652590, -43.382565, 12.168
    e = geodetic_to_ecef(lon, lat, h)
    anchor = Anchor(1571859.47, 5196641.98, 0.0, lon, lat, h, (e[0], e[1], e[2]))
    tex = SPEC["textures"]
    materials = {
        k: MaterialSpec(
            f"barriers-{k}",
            texture=TextureSpec(_texture(k, tex[k]), repeat=True) if k in tex else None,
        )
        for k in KINDS
    }
    materials["hedge_leaves"] = MaterialSpec(
        "barriers-hedge-leaves", double_sided=True, alpha_cutoff=0.5,
        texture=TextureSpec(leaf_texture("fine"), "image/png"),
    )  # fmt: skip
    flat = lambda x, y: np.full(len(x), 5.0)  # noqa: E731
    items, rows, decided = [], {}, {}
    for i, (typ, kind) in enumerate(
        [
            ("paling_fence", "fence"),
            ("low_wall", "wall"),
            ("hedge", "hedge"),
            ("guard_rail", "rail"),
        ]
    ):
        fid = f"barrier:rule:{i}"
        line = shapely.LineString([(1571859 + 10 * i, 5196640), (1571865 + 10 * i, 5196650)])
        ts = SPEC["types"][typ]
        items.append((fid, wall_mesh(line, ts["height_m"], ts["width_m"], flat), kind))
        if kind == "hedge":
            rng = np.random.default_rng(1)
            cards = hedge_cards(line, ts["height_m"], ts["width_m"], flat, rng)
            items.append((fid, cards, "hedge_leaves"))
        decided[fid] = {"kind": kind, "colour": ts["palette"][0]["colour"]}
        rows[fid] = {
            "feature_id": fid, "feature_type": "barrier", "class": typ, "height_m": 1.0,
            "lod": "n/a", "synthetic_appearance": 1,
        }  # fmt: skip
    path = tmp_path / "t.glb"
    _write_tile(path, items, rows, decided, materials, tex, anchor, vertical_transformer(), None)
    rep = run_validator(path, content=True)
    assert rep["numErrors"] == 0, rep
    doc = json.loads(
        path.read_bytes()[20 : 20 + int.from_bytes(path.read_bytes()[12:16], "little")]
    )
    leaves = [m for m in doc["materials"] if m["name"] == "barriers-hedge-leaves"]
    assert leaves and leaves[0]["alphaMode"] == "MASK" and leaves[0]["doubleSided"]


def test_hedge_cards_cover_the_hedge_and_face_out() -> None:
    """ADR 0102: per_m2 cards per square metre of sides and top, wound with their
    normals, on the hedge (not floating off it), whole-card texture coordinates."""
    line = shapely.LineString([(0, 0), (10, 0), (10, 5)])
    flat = lambda x, y: np.full(len(x), 5.0)  # noqa: E731
    m = hedge_cards(line, 1.5, 0.8, flat, np.random.default_rng(3), per_m2=3.0, size_m=0.6)
    assert len(m.xyz) // 4 == round(3.0 * 15 * (2 * 1.5 + 0.8))
    p, t = m.xyz, m.tris
    g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    assert (np.einsum("ij,ij->i", g, m.normals[t[:, 0]]) > 0).all()
    assert p[:, 2].min() > 5.0 - 0.6 and p[:, 2].max() < 5.0 + 1.5 + 0.6
    d = shapely.distance(shapely.points(p[:, :2]), line)
    assert d.max() < 0.8 / 2 + 0.25 + 0.6
    assert set(map(tuple, m.uv)) == {(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)}
    again = hedge_cards(line, 1.5, 0.8, flat, np.random.default_rng(3), per_m2=3.0, size_m=0.6)
    assert np.array_equal(m.xyz, again.xyz)  # seeded


def test_side_lines_are_straight_between_l_shaped_houses() -> None:
    """Review on #46: fence lines straight, not meandering; never through a house."""
    block = shapely.box(X0, Y0, X0 + 40, Y0 + 40)
    a = shapely.Polygon(  # an L-shaped house with a wing
        [(X0 + 4, Y0 + 5), (X0 + 16, Y0 + 5), (X0 + 16, Y0 + 15), (X0 + 11, Y0 + 15),
         (X0 + 11, Y0 + 25), (X0 + 4, Y0 + 25)]
    )  # fmt: skip
    b = shapely.box(X0 + 22, Y0 + 12, X0 + 34, Y0 + 30)  # staggered neighbour
    cells = dict(rules.plots(block, [("a", a), ("b", b)]))
    shared = shapely.line_merge(cells["a"].intersection(cells["b"]))
    assert shared.geom_type == "LineString"
    assert len(shared.coords) <= 3  # one straight run, or one bend
    for fp in (a, b):
        assert not shared.intersects(fp.buffer(-0.2))


def test_parcel_plots_follow_parcels_and_fall_back() -> None:
    """#46: with parcels, plots are the parcels; houses on one title split it, houses
    with no parcel keep the plot rules."""
    from three_dgeo_tiles.barriers.rules import parcel_plots

    block = shapely.box(0, 0, 60, 30)
    parcels = [shapely.box(0, 0, 17, 30), shapely.box(17, 0, 40, 30)]  # a crooked split
    members = [
        ("a", shapely.box(4, 10, 12, 20)),
        ("b", shapely.box(20, 5, 26, 12)),  # b and c share the second parcel
        ("c", shapely.box(30, 18, 36, 25)),
        ("d", shapely.box(48, 10, 56, 20)),  # no parcel
    ]
    out, n = parcel_plots(block, members, parcels)
    cells = dict(out)
    assert n == 1 and sorted(cells) == ["a", "b", "c", "d"]
    assert cells["a"].equals(parcels[0])
    assert cells["b"].union(cells["c"]).area == pytest.approx(parcels[1].area, rel=1e-3)
    assert cells["d"].within(shapely.box(40, 0, 60, 30).buffer(1e-6))
    assert parcel_plots(block, members, [])[1] == 0  # no parcels: the plot rules only


def test_ground_elev_is_the_ground_not_the_mesh() -> None:
    """``ground_elev_m`` samples the ground along the line (METHODS review: the median
    of the box vertices was near the top)."""
    import shapely as _shp

    from three_dgeo_tiles.barriers.stage import _ground_along

    def ground(x, y):  # a 1 % slope along x, 10 m datum
        return 10.0 + 0.01 * np.asarray(x)

    z = _ground_along([_shp.LineString([(0, 0), (100, 0)])], ground, 3.0)
    assert len(z) >= 34
    assert float(np.median(z)) == pytest.approx(10.5, abs=0.02)


def test_gates_open_mapped_barriers() -> None:
    """ADR 0126: a mapped gate within 1 m of a mapped barrier cuts an opening in it."""
    box = shapely.box(X0 - 50, Y0 - 50, X0 + 50, Y0 + 50)

    def rec(rid: str, cls: str, geom: object) -> dict:
        return {"id": rid, "subtype": "barrier", "class": cls, "geometry": geom}

    recs = [
        rec("a", "fence", shapely.LineString([(X0, Y0), (X0 + 20, Y0)])),
        rec("b", "fence", shapely.LineString([(X0, Y0 + 10), (X0 + 20, Y0 + 10)])),
        rec("g1", "gate", shapely.Point(X0 + 10, Y0 + 0.4)),
        rec("g2", "lift_gate", shapely.Point(X0 + 1, Y0)),
        rec("g3", "gate", shapely.Point(X0 + 10, Y0 + 5)),
        rec("g4", "bollard", shapely.Point(X0 + 5, Y0)),
        rec("g5", "gate", shapely.Point(X0 + 500, Y0)),
    ]
    mapped = rules.mapped_barriers(recs, SPEC, box)
    gates = rules.gate_points(recs, 3.0, box)
    assert [(round(x - X0, 1), w) for x, _, w in gates] == [(1.0, 3.0), (10.0, 3.0), (10.0, 3.0)]
    opened, n = rules.open_at_gates(mapped, gates)
    assert n == 2 and [b.feature_id for b in opened] == [b.feature_id for b in mapped]
    a, b = opened
    # g2 cuts 0 to 2.5 (the line's start), g1 cuts 8.5 to 11.5; fence b is untouched
    spans = [(round(p.coords[0][0] - X0, 2), round(p.coords[-1][0] - X0, 2)) for p in a.line.geoms]
    assert spans == [(2.5, 8.5), (11.5, 20.0)]
    assert b.line.equals(mapped[1].line) and a.type == mapped[0].type
    # a width by class: a class left out opens nothing
    by_class = rules.gate_points(recs, {"gate": 1.2}, box)
    assert [w for *_, w in by_class] == [1.2, 1.2]
    # the foot width, for a gate on a way for people on foot
    path = shapely.LineString([(X0 + 10, Y0 - 5), (X0 + 10, Y0 + 2)])
    on_foot = rules.gate_points(recs, {"gate": 3.8, "lift_gate": 4.0, "foot": 1.2}, box, [path])
    assert [w for *_, w in on_foot] == [4.0, 1.2, 3.8]
    # a sliver left at an end is dropped; a fence that is all opening goes
    line = shapely.LineString([(X0, Y0), (X0 + 1.8, Y0)])
    short = [rules.Boundary("barrier:x", "paling_fence", "mapped", line)]
    cut, n = rules.open_at_gates(short, [(X0 + 1.1, Y0, 1.0)])
    assert n == 1 and cut[0].line.length == pytest.approx(0.6)
    cut, n = rules.open_at_gates(short, [(X0 + 0.9, Y0, 1.6)])
    assert n == 1 and cut == []
    assert rules.open_at_gates(mapped, []) == (mapped, 0)
    # a closed ring: an opening at its start wraps round the seam, and the rest is one piece
    ring = shapely.LineString(shapely.box(X0, Y0, X0 + 10, Y0 + 10).exterior.coords)
    start = ring.coords[0]
    yard = [rules.Boundary("barrier:r", "paling_fence", "mapped", ring)]
    cut, n = rules.open_at_gates(yard, [(start[0], start[1], 3.0)])
    assert n == 1 and cut[0].line.geom_type == "LineString"
    assert cut[0].line.length == pytest.approx(37.0)
    assert cut[0].line.distance(shapely.Point(start)) == pytest.approx(1.5)
    cut, n = rules.open_at_gates(yard, [(X0 + 5, Y0, 3.0)])  # away from the seam
    assert n == 1 and cut[0].line.length == pytest.approx(37.0)


def test_gate_gap_is_a_style_option_no_style_sets() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.style import default_style_path

    styles = default_style_path().parent
    schema = json.loads((styles / "schema.json").read_text())
    for path in sorted(styles.glob("*.json")):
        if path.name != "schema.json":
            assert "gate_gap_m" not in json.loads(path.read_text()).get("barrier", {}), path.name
    doc = json.loads(default_style_path().read_text())
    for good in (3.0, {"gate": 1.2, "lift_gate": 3.5, "foot": 1.0}):
        doc["barrier"]["gate_gap_m"] = good
        jsonschema.validate(doc, schema)
    for bad in (0, -1, 40, {}, {"bollard": 1.0}, "wide"):
        doc["barrier"]["gate_gap_m"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


def test_gate_gap_enters_the_fingerprint_only_with_the_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import json

    from three_dgeo_tiles.barriers import stage as bs
    from three_dgeo_tiles.style import default_style_path
    from three_dgeo_tiles.water import stage as ws

    doc = json.loads(default_style_path().read_text())

    class _Style:
        def __init__(self, doc: dict) -> None:
            self.doc = doc
            self.config = {
                "transport": {"bridges": {"station_m": 2.0}, "skip_subtypes": ["water"]},
                "buildings": {},
                "water": {"channel_width_m": {"stream": 3.0}},
            }

        def section(self, name: str) -> dict:
            return self.doc[name]

    monkeypatch.setattr(bs, "style_of", lambda ctx: ctx)
    st = bs.BarriersStage()
    plain = st.extra_fingerprint(_Style(doc))  # type: ignore[arg-type]
    # always: the decks that mapped barriers may stand on, and the widths of the channels
    assert plain == {
        "bridges": {"profile": {"station_m": 2.0}, "skip_subtypes": ["water"], "roofs": {}},
        "channels": {"version": 1, "width_m": {"stream": 3.0}},
    }
    assert st.extra_fingerprint(_Style({})) is None  # type: ignore[arg-type]
    # a change of the channels' shape rebuilds the water and the barriers
    monkeypatch.setattr(bs, "CHANNELS_VERSION", 2)
    monkeypatch.setattr(ws, "CHANNELS_VERSION", 2)
    monkeypatch.setattr(ws, "style_of", lambda ctx: ctx)
    assert st.extra_fingerprint(_Style(doc))["channels"]["version"] == 2  # type: ignore
    assert ws.WaterStage().extra_fingerprint(_Style(doc))["channels"] == 2  # type: ignore
    monkeypatch.setattr(bs, "CHANNELS_VERSION", 1)
    on = {**doc, "barrier": {**doc["barrier"], "gate_gap_m": 3.8}}
    fp = st.extra_fingerprint(_Style(on))  # type: ignore[arg-type]
    assert fp == {**plain, "gate_gap": rules.GATE_GAP_VERSION}
