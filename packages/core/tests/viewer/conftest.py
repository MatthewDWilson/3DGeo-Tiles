# SPDX-License-Identifier: AGPL-3.0-or-later
"""Playwright viewer fixtures (plan §5.9).

One headless Chromium page is shared per module: creating a WebGL context under
SwiftShader in WSL sometimes stalls for 50-100 s (docs/STATUS.md), so tests reuse
the page instead of paying that per test.

Screenshots go to ``$THREEDGEO_SCREENSHOT_DIR`` when set, else a pytest temp dir.
"""

from __future__ import annotations

import json
import os
import shutil
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.crs import anchor_from_aoi, vertical_transformer
from three_dgeo_tiles.serve import make_server
from three_dgeo_tiles.tiles.grid import Grid
from three_dgeo_tiles.tiles.tileset import (
    LAYERS,
    LayerRef,
    TileContent,
    content_uri,
    layer_tileset,
    root_tileset,
    write_json,
)
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph

REPO = Path(__file__).resolve().parents[4]
VIEWER = REPO / "viewer"
CHROMIUM_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
#: The browser's environment without DISPLAY and WAYLAND_DISPLAY. With DISPLAY set, ANGLE's
#: Vulkan back end calls xcb_connect(), and when WSLg's X server is not up, WebGL fails
#: ("eglInitialize SwANGLE failed") and every test times out in setup.
BROWSER_ENV = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
#: Generous: WebGL start-up can stall for ~100 s in WSL, and tiles must load (§5.9: 300 s).
LOAD_TIMEOUT_MS = 300_000


def _chromium_installed() -> bool:
    cache = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", Path.home() / ".cache/ms-playwright"))
    return any(cache.glob("chromium*"))


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    skip = pytest.mark.skip(reason="Chromium not installed: `pixi run playwright-install`")
    for item in items:
        if "viewer" in str(item.path):
            item.add_marker(pytest.mark.viewer)
            if not _chromium_installed():
                item.add_marker(skip)


#: Point the viewer tests at a built product (e.g. the full-AOI ``tiles`` stage output);
#: unset, they use the synthetic walking skeleton (CI).
PRODUCT_ENV = "THREEDGEO_VIEWER_PRODUCT"


@pytest.fixture(scope="session")
def product(tmp_path_factory: pytest.TempPathFactory) -> Path:
    env = os.environ.get(PRODUCT_ENV)
    if env:
        path = Path(env).expanduser()
        if not (path / "tileset.json").is_file():
            raise FileNotFoundError(f"${PRODUCT_ENV}: no tileset.json in {path}")
        # Checks that transform coordinates use the product's region (ADR 0039).
        from three_dgeo_tiles import crs

        lock = path / "source_lock.json"
        region = json.loads(lock.read_text()).get("region") if lock.is_file() else None
        crs.set_region(region or crs.LEGACY_LOCK_REGION)
        return path
    from three_dgeo_tiles.synthetic import build_skeleton

    return build_skeleton(REPO / "aoi.geojson", tmp_path_factory.mktemp("build"))


def product_layers(product: Path) -> list[str]:
    import json

    root = json.loads((product / "tileset.json").read_text(encoding="utf-8"))
    return sorted(c["extras"]["layer"] for c in root["root"]["children"])


@pytest.fixture(scope="session")
def base_url(product: Path) -> Iterator[str]:
    srv = make_server(product, VIEWER, port=0)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


@pytest.fixture(scope="session")
def screenshot_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    env = os.environ.get("THREEDGEO_SCREENSHOT_DIR")
    if env:
        d = Path(env).expanduser()
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        return d
    return tmp_path_factory.mktemp("screenshots")


class ViewerPage:
    """A loaded viewer page plus the console errors it has logged."""

    def __init__(self, page: Any) -> None:
        self.page = page
        self.console_errors: list[str] = []
        page.on("console", self._on_console)
        page.on("pageerror", lambda e: self.console_errors.append(f"pageerror: {e}"))

    def _on_console(self, msg: Any) -> None:
        if msg.type == "error":
            self.console_errors.append(msg.text)

    def stopped(self) -> str:
        """What Cesium says when an error has stopped it drawing; empty otherwise."""
        panel = self.page.locator(".cesium-widget-errorPanel")
        return panel.first.inner_text()[:800] if panel.count() else ""

    def wait_tiles(self, timeout_ms: int = LOAD_TIMEOUT_MS) -> bool:
        # once an error has stopped Cesium drawing there is no next frame, and the viewer's
        # own wait never ends: give up when its error panel shows, or after the time is up
        return bool(
            self.page.evaluate(
                """(ms) => new Promise((done) => {
                    const t0 = performance.now();
                    const look = setInterval(() => {
                        const stopped = document.querySelector(".cesium-widget-errorPanel");
                        if (stopped || performance.now() - t0 > ms + 5000) finish(false);
                    }, 250);
                    const finish = (ok) => { clearInterval(look); done(ok); };
                    window.__test.waitForTiles(ms).then(finish);
                })""",
                timeout_ms,
            )
        )


@pytest.fixture(scope="module")
def viewer(base_url: str) -> Iterator[ViewerPage]:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(LOAD_TIMEOUT_MS)
        vp = ViewerPage(page)
        page.goto(f"{base_url}/?test=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__test && window.__test.ready")
        yield vp
        browser.close()


# -- the seasons time slider (ADR 0092; test_season.py) ---------------------------------

#: ERA5 1991-2020 monthly means, Christchurch (as in test_phenology).
CHRISTCHURCH = [16.76, 16.67, 14.83, 12.04, 9.48, 6.7, 5.94, 7.11, 9.15, 11.14, 13.05, 15.42]
LAT = -43.55
#: Left to right: two deciduous trees, then an evergreen that flowers at Christmas
#: (pōhutukawa: blossom only, hub #47).
TREES = [("acer-red-orange", -10.0), ("quercus-red-oak", 0.0), ("metrosideros", 10.0)]


#: Dry-season leaf-off (ADR 0092 amendment): a tropical site in the south (every month
#: above 18 °C, so no autumn peak), a baobab, a kapok, then an evergreen (code 0).
DRY_MONTHLY = [26.0, 26.0, 25.0, 24.0, 21.0, 18.5, 18.5, 21.0, 24.0, 26.0, 26.0, 26.0]
DRY_LAT = -20.0
DRY_TREES = [("adansonia-digitata", -10.0), ("ceiba", 0.0), (None, 10.0)]


def season_product(
    out: Path,
    trees: list[tuple[str | None, float]] | None = None,
    monthly: list[float] | None = None,
    lat: float = LAT,
) -> Path:
    """One vegetation layer, one tile of procedural cabbage trees in seasonal mode, with
    Christchurch's normals (or ``monthly`` at ``lat``) in ``extras.phenology``."""
    trees = TREES if trees is None else trees
    grid = Grid.load()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", vertical_transformer())
    layer = out / "layers" / "vegetation"
    lib = inst.write_library([inst.cabbage_tree()], out / "lib")
    pl = [
        inst.Placement(
            "cabbage_tree", (x, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k, phenology=ph.code(pid)
        )
        for k, (pid, x) in enumerate(trees)
    ]
    rows = [{"feature_id": f"tree:season:{k}", "feature_type": "tree"} for k in range(len(pl))]
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = inst.instanced_glb(
        layer / uri, pl, rows, lib, library_uri="", embed=True, seasonal=True
    )
    spec = LAYERS["vegetation"]
    doc = layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    site = ph.site({"monthly_c": CHRISTCHURCH if monthly is None else monthly}, lat)
    doc["extras"]["phenology"] = ph.viewer_table(site)
    write_json(layer / "tileset.json", doc)
    ref = LayerRef("vegetation", "layers/vegetation/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([ref], anchor))
    return out


#: Blossom cards (level 2 spike): two cherries, the first with a card (magenta, so it
#: can't be the level 1 colour), the second colour only; then a pōhutukawa.
CARD_TREES = [("cabbage_card", "prunus", -10.0), ("cabbage_tree", "prunus", 0.0),
              ("cabbage_tree", "metrosideros", 10.0)]  # fmt: skip


def season_cards_product(out: Path) -> Path:
    """As :func:`season_product`, with a blossom card on the first tree's model."""
    import dataclasses
    from io import BytesIO

    from PIL import Image

    grid = Grid.load()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", vertical_transformer())
    layer = out / "layers" / "vegetation"
    models = [inst.cabbage_tree(), dataclasses.replace(inst.cabbage_tree(), name="cabbage_card")]
    base = inst.texture_files()
    leaf = Image.open(BytesIO(base.files["leaf_strap.png"])).convert("RGBA")
    card = Image.new("RGBA", leaf.size, (255, 0, 255, 255))
    card.putalpha(leaf.getchannel("A"))
    buf = BytesIO()
    card.save(buf, "PNG")
    tex = inst.TextureSet({**base.files, "leaf_test_blossom.png": buf.getvalue()}, {})
    lib = inst.write_library(models, out / "lib", textures=tex)
    pl = [
        inst.Placement(m, (x, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k, phenology=ph.code(pid))
        for k, (m, pid, x) in enumerate(CARD_TREES)
    ]
    rows = [{"feature_id": f"tree:card:{k}", "feature_type": "tree"} for k in range(len(pl))]
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = inst.instanced_glb(
        layer / uri, pl, rows, lib, library_uri="", embed=True, seasonal=True,
        texture_set=tex, blossom_cards={"cabbage_card": "test"},
    )  # fmt: skip
    spec = LAYERS["vegetation"]
    doc = layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    doc["extras"]["phenology"] = ph.viewer_table(ph.site({"monthly_c": CHRISTCHURCH}, LAT))
    write_json(layer / "tileset.json", doc)
    ref = LayerRef("vegetation", "layers/vegetation/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([ref], anchor))
    return out


#: Fruit (§5.4 amendment, 0.118.0): a STAND-IN test fruit (cyan, so it can be no leaf,
#: bark, ground or sky colour) on a test tree's trunk; the profiles have no fruit yet, so
#: the test gives the pōhutukawa profile a window. Left to right: the fruiting tree, the
#: same model on a tree with no seasons (code 0: no fruit), a plain tree.
FRUIT_TREES = [("cabbage_fruit", "metrosideros", -10.0), ("cabbage_fruit", None, 0.0),
               ("cabbage_tree", "metrosideros", 10.0)]  # fmt: skip
#: The test window, from the summer solstice: 19 February to 20 April at Christchurch.
FRUIT_WINDOW = {"start": 60, "end": 120, "anchor": "solstice"}
FRUIT_COLOUR = "#00C8FF"


def stand_in_fruit(n: int = 10, radius: float = 0.4) -> inst.Part:
    """A stand-in fruit part: ``n`` small ellipsoids in a ring round the trunk of
    :func:`inst.cabbage_tree`, 2.5-4 m up, in model coordinates."""
    import numpy as np

    pos, nrm, uv, idx = [], [], [], []
    nu, nv = 10, 6
    for k in range(n):
        a = 2 * np.pi * k / n
        c = np.array([0.55 * np.cos(a), 2.5 + 1.5 * (k % 3) / 2, 0.55 * np.sin(a)])
        base = sum(len(q) for q in pos)
        ring = []
        for j in range(nv + 1):
            th = np.pi * j / nv
            for i in range(nu + 1):
                ph_ = 2 * np.pi * i / nu
                d = np.array([np.sin(th) * np.cos(ph_), np.cos(th), np.sin(th) * np.sin(ph_)])
                ring.append((c + d * radius * np.array([1.0, 1.3, 1.0]), d, (i / nu, j / nv)))
        pos.append(np.array([r[0] for r in ring]))
        nrm.append(np.array([r[1] for r in ring]))
        uv.append(np.array([r[2] for r in ring]))
        for j in range(nv):
            for i in range(nu):
                q = base + j * (nu + 1) + i
                idx += [q, q + 1, q + nu + 1, q + 1, q + nu + 2, q + nu + 1]
    return inst.Part(
        "fruit_test",
        np.concatenate(pos).astype(np.float32),
        np.concatenate(nrm).astype(np.float32),
        np.concatenate(uv).astype(np.float32),
        np.array(idx, dtype=np.uint32),
    )


def season_fruit_product(out: Path) -> Path:
    """As :func:`season_product`, with a stand-in fruit part on the first two trees'
    model and a fruit window in the pōhutukawa row of ``extras.phenology``."""
    import dataclasses

    grid = Grid.load()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", vertical_transformer())
    layer = out / "layers" / "vegetation"
    tree = inst.cabbage_tree()
    parts = (*tree.parts, stand_in_fruit())
    fruiting = dataclasses.replace(tree, name="cabbage_fruit", parts=parts)
    models = [tree, fruiting]
    base = inst.texture_files()
    tex = inst.TextureSet({**base.files, "fruit_test.png": inst.fruit_texture(FRUIT_COLOUR)}, {})
    lib = inst.write_library(models, out / "lib", textures=tex)
    pl = [
        inst.Placement(m, (x, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k, phenology=ph.code(pid))
        for k, (m, pid, x) in enumerate(FRUIT_TREES)
    ]
    rows = [{"feature_id": f"tree:fruit:{k}", "feature_type": "tree"} for k in range(len(pl))]
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = inst.instanced_glb(
        layer / uri, pl, rows, lib, library_uri="", embed=True, seasonal=True,
        texture_set=tex, fruits={"cabbage_fruit": "metrosideros"},
    )  # fmt: skip
    spec = LAYERS["vegetation"]
    doc = layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    table = ph.viewer_table(ph.site({"monthly_c": CHRISTCHURCH}, LAT))
    for row in table["profiles"]:
        if row["id"] == "metrosideros":
            row["fruit"] = dict(FRUIT_WINDOW)
    table["code"]["fruit_flag"] = ph.FRUIT_FLAG
    doc["extras"]["phenology"] = table
    write_json(layer / "tileset.json", doc)
    ref = LayerRef("vegetation", "layers/vegetation/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([ref], anchor))
    return out


#: Flowers (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026): a STAND-IN
#: test flower part (crossed magenta cards, so it can be no leaf, bark, ground or sky
#: colour, cut by an alpha mask) hanging round a test tree's trunk. Left to right: the
#: flowering tree, the same model on a tree with no seasons (code 0: no flowers), a plain
#: tree. Temperate: the pōhutukawa's blossom window at Christchurch; tropical: Cassia
#: fistula's at a peakless northern site with no blossom base (13.7° N); long: pampas's
#: plumes, late August to early March, at Christchurch's latitude and climate in the north.
FLOWER_TREES = [("cabbage_flower", -10.0), ("cabbage_flower", None), ("cabbage_tree", 10.0)]
FLOWER_COLOUR = (255, 0, 255)
FLOWER_SITES: dict[str, tuple[str, list[float], float]] = {
    "temperate": ("metrosideros", CHRISTCHURCH, LAT),
    "tropical": (
        "cassia-fistula",
        [26.5, 28.0, 29.5, 30.5, 30.0, 29.5, 29.0, 29.0, 28.5, 28.0, 27.5, 26.0],
        13.7,
    ),
    # a window that ends 254 days after the solstice, in the northern winter
    "long": ("grass-pampas", CHRISTCHURCH[6:] + CHRISTCHURCH[:6], -LAT),
}


def stand_in_flowers(n: int = 8, length: float = 1.2) -> inst.Part:
    """A stand-in flower part: ``n`` pairs of crossed vertical cards (0.5 m wide,
    ``length`` long) hanging in a ring round the trunk of :func:`inst.cabbage_tree`,
    from 4.2 m down, in model coordinates."""
    import numpy as np

    pos, nrm, uv, idx = [], [], [], []
    for k in range(n):
        a = 2 * np.pi * k / n
        c = np.array([1.0 * np.cos(a), 4.2, 1.0 * np.sin(a)])
        for d, nn in (((0.25, 0.0, 0.0), (0.0, 0.0, 1.0)), ((0.0, 0.0, 0.25), (1.0, 0.0, 0.0))):
            dv, down = np.array(d), np.array([0.0, length, 0.0])
            base = sum(len(q) for q in pos)
            pos.append(np.array([c - dv, c + dv, c + dv - down, c - dv - down]))
            nrm.append(np.tile(np.array(nn), (4, 1)))
            uv.append(np.array([[0, 1], [1, 1], [1, 0], [0, 0]], dtype=float))
            idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return inst.Part(
        "flower_test",
        np.concatenate(pos).astype(np.float32),
        np.concatenate(nrm).astype(np.float32),
        np.concatenate(uv).astype(np.float32),
        np.array(idx, dtype=np.uint32),
    )


def stand_in_flower_texture(size: int = 64) -> bytes:
    """Magenta blobs on a transparent ground: the alpha mask cuts the cards."""
    from io import BytesIO

    from PIL import Image, ImageDraw

    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(4, size, 12):
        for x in range(4, size, 12):
            d.ellipse([x, y, x + 9, y + 9], fill=(*FLOWER_COLOUR, 255))
    buf = BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def season_flower_product(out: Path, climate: str = "temperate") -> Path:
    """As :func:`season_product`, with a stand-in flower part on the first two trees'
    model, the flower node in the profile's blossom window, and ``code.flower_flag``."""
    import dataclasses

    pid, monthly, lat = FLOWER_SITES[climate]
    grid = Grid.load()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", vertical_transformer())
    layer = out / "layers" / "vegetation"
    tree = inst.cabbage_tree()
    flowering = dataclasses.replace(
        tree, name="cabbage_flower", parts=(*tree.parts, stand_in_flowers())
    )
    base = inst.texture_files()
    tex = inst.TextureSet({**base.files, "flower_test.png": stand_in_flower_texture()}, {})
    lib = inst.write_library([tree, flowering], out / "lib", textures=tex)
    pl = [
        inst.Placement(m, (x if x is not None else 0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k,
                       phenology=ph.code(pid) if x is not None else 0)
        for k, (m, x) in enumerate(FLOWER_TREES)
    ]  # fmt: skip
    rows = [{"feature_id": f"tree:flower:{k}", "feature_type": "tree"} for k in range(len(pl))]
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = inst.instanced_glb(
        layer / uri, pl, rows, lib, library_uri="", embed=True, seasonal=True,
        texture_set=tex, flowers={"cabbage_flower": pid},
    )  # fmt: skip
    spec = LAYERS["vegetation"]
    doc = layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    doc["extras"]["phenology"] = ph.viewer_table(ph.site({"monthly_c": monthly}, lat),
                                                 flowers=True)  # fmt: skip
    write_json(layer / "tileset.json", doc)
    ref = LayerRef("vegetation", "layers/vegetation/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([ref], anchor))
    return out


def season_far_product(out: Path) -> Path:
    """As :func:`season_product`, but the one tile is a merged canopy surface (as the
    mid-canopy levels and merged trees are written, ADR 0095): three raised squares with
    TREES' codes per vertex, the season set and its property table on the primitive."""
    import numpy as np

    from three_dgeo_tiles.gltf.writer import MaterialSpec
    from three_dgeo_tiles.surfaces import FeatureMesh, hex_rgba, surface_glb

    grid = Grid.load()
    tr = vertical_transformer()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", tr)
    layer = out / "layers" / "vegetation"
    items = []
    n = 13  # 12 x 12 quads of 0.5 m per square
    g = np.linspace(-3.0, 3.0, n)
    gx, gy = np.meshgrid(g, g)
    k = np.arange(n * n).reshape(n, n)
    a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel()
    tris = np.vstack([np.column_stack([a, b, d]), np.column_stack([a, d, c])])
    for j, (pid, x) in enumerate(TREES):
        xyz = np.column_stack(
            [anchor.x + x + gx.ravel(), anchor.y + gy.ravel(), np.full(n * n, 3.0)]
        )
        code = ph.code(pid) if pid else 0
        items.append(
            FeatureMesh(
                # dark, so that leaf fall stands out against the globe
                {"feature_id": f"tree:far:{j}", "feature_type": "tree"}, xyz, tris,
                hex_rgba("#1E3612"), season_codes=np.full(n * n, code),
            )
        )  # fmt: skip
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = surface_glb(
        layer / uri, items, anchor, tr, MaterialSpec("vegetation", roughness=0.9),
        "vegetation", ["feature_id", "feature_type"], extra_label=ph.LABEL,
        extra_table=ph.season_table, schema=ph.season_schema(),
    )  # fmt: skip
    spec = LAYERS["vegetation"]
    doc = layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    doc["extras"]["phenology"] = ph.viewer_table(ph.site({"monthly_c": CHRISTCHURCH}, LAT))
    write_json(layer / "tileset.json", doc)
    ref = LayerRef("vegetation", "layers/vegetation/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([ref], anchor))
    return out


def _season_viewer(product: Path) -> Iterator[ViewerPage]:
    from playwright.sync_api import sync_playwright

    srv = make_server(product, VIEWER, port=0)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
            page = browser.new_page(viewport={"width": 800, "height": 500})
            page.set_default_timeout(LOAD_TIMEOUT_MS)
            vp = ViewerPage(page)
            page.goto(
                f"http://127.0.0.1:{srv.server_address[1]}/?test=1", wait_until="domcontentloaded"
            )
            page.wait_for_function("window.__test && window.__test.ready")
            assert vp.wait_tiles(), f"tiles did not load: {vp.stopped() or 'no error shown'}"
            page.evaluate("""() => {
                const t = window.__test, v = t.viewer, c = t.tileset.boundingSphere.center;
                const carto = Cesium.Cartographic.fromCartesian(c);
                const target = Cesium.Cartesian3.fromRadians(
                    carto.longitude, carto.latitude, carto.height + 4);
                v.camera.lookAt(target, new Cesium.HeadingPitchRange(0, -0.12, 34));
            }""")
            assert vp.wait_tiles()
            yield vp
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_product(tmp_path))


def season_furniture_product(out: Path) -> Path:
    """As :func:`season_product`, with a street furniture layer: instanced benches and a
    plain wire span, as the furniture stage writes them in a season product (the benches
    with the phenology set, code 0; ADR 0092, update). Without the set the season shader
    does not compile; the wire, not instanced, has no set and needs none."""
    import numpy as np

    from three_dgeo_tiles.furniture import models as fm

    season_product(out)
    grid = Grid.load()
    anchor = anchor_from_aoi(REPO / "aoi.geojson", vertical_transformer())
    layer = out / "layers" / "furniture"
    lib = inst.write_library([fm.bench()], out / "furniture-lib", library_id=fm.LIBRARY_ID)
    pl = [
        inst.Placement("bench", (x, 0.0, 6.0), 0.0, (1.0, 1.0, 1.0), k)
        for k, x in enumerate((-5.0, 5.0))
    ]
    rows = [{"feature_id": f"bench:{k}", "feature_type": "street_furniture"} for k in range(2)]
    rows.append({"feature_id": "wire:0", "feature_type": "street_furniture"})
    # a wire span, written as it is (not instanced), as the furniture stage writes wires
    wire = inst.PlainMesh(
        "wires",
        "wire",
        np.array([[-5, 6, 6], [5, 6, 6], [5, 6.05, 6], [-5, 6.05, 6]], dtype=np.float32),
        np.array([[0, 0, 1]] * 4, dtype=np.float32),
        np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32),
        np.full(4, 2, dtype=np.float32),
    )
    cell = grid.cell_at(grid.max_level, anchor.x, anchor.y)
    uri = content_uri(cell)
    box, _ = inst.instanced_glb(
        layer / uri,
        pl,
        rows,
        lib,
        library_uri="",
        embed=True,
        materials=fm.MATERIALS,
        plain=[wire],
        seasonal=True,
    )
    spec = LAYERS["furniture"]
    write_json(
        layer / "tileset.json", layer_tileset(spec, {cell: TileContent(uri, box)}, grid, anchor)
    )
    veg = LayerRef(
        "vegetation", "layers/vegetation/tileset.json", box, LAYERS["vegetation"].root_error
    )
    ref = LayerRef("furniture", "layers/furniture/tileset.json", box, spec.root_error)
    write_json(out / "tileset.json", root_tileset([veg, ref], anchor))
    return out


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_furniture_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_furniture_product(tmp_path))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_cards_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_cards_product(tmp_path))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_fruit_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_fruit_product(tmp_path))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_far_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_far_product(tmp_path))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_dry_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_product(tmp_path, DRY_TREES, DRY_MONTHLY, DRY_LAT))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_flower_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_flower_product(tmp_path))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_flower_tropical_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_flower_product(tmp_path, "tropical"))


@pytest.fixture  # one test each; a second sync Playwright cannot nest
def season_flower_long_page(tmp_path: Path) -> Iterator[ViewerPage]:
    yield from _season_viewer(season_flower_product(tmp_path, "long"))
