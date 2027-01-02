# SPDX-License-Identifier: AGPL-3.0-or-later
"""3D Tiles 2.0 readiness (ADR 0087): the input version guard and the output version
setting."""

from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path
from typing import Any

import pytest
import shapely

from three_dgeo_tiles.buildings.official import UnsupportedContentError, read_b3dm
from three_dgeo_tiles.pipeline.runner import Pipeline, fingerprint, fingerprint_inputs
from three_dgeo_tiles.sources.base import CoverageError
from three_dgeo_tiles.sources.tiles3d import check_tileset, leaf_contents
from three_dgeo_tiles.tiles import tileset as ts

sys.path.insert(0, str(Path(__file__).parent))
from test_pipeline_runner import Toy, _ctx

AREA = shapely.box(6.11, 49.61, 6.115, 49.615)


def _region(w: float, s: float, e: float, n: float) -> dict[str, Any]:
    r = [math.radians(v) for v in (w, s, e, n)]
    return {"boundingVolume": {"region": [*r, 0.0, 100.0]}, "geometricError": 1.0}


def _leaf(uri: str, **extra: Any) -> dict[str, Any]:
    return {**_region(6.10, 49.60, 6.12, 49.62), "content": {"uri": uri}, **extra}


def _tileset(root: dict[str, Any], version: str | None = "1.0") -> dict[str, Any]:
    doc: dict[str, Any] = {"root": root}
    if version is not None:
        doc["asset"] = {"version": version}
    return doc


def _leaves(docs: dict[str, Any], url: str = "https://t.test/tileset.json") -> list[str]:
    fetched: list[str] = []

    def fetch(u: str) -> Any:
        fetched.append(u)
        return docs[u]

    return [u for u, _ in leaf_contents(fetch, url, AREA, [10])] + [f"fetched:{len(fetched)}"]


# ------------------------------------------------------------------ input guard


@pytest.mark.parametrize("version", ["1.0", "1.1"])
def test_supported_versions_are_read(version: str) -> None:
    docs = {"https://t.test/tileset.json": _tileset(_leaf("a.b3dm"), version)}
    assert _leaves(docs)[0] == "https://t.test/a.b3dm"


def test_a_2_0_tileset_fails_clearly() -> None:
    docs = {"https://t.test/tileset.json": _tileset(_leaf("a.glb"), "2.0")}
    with pytest.raises(CoverageError, match=r"tileset\.json: 3D Tiles 2\.0 not supported yet"):
        _leaves(docs)


def test_a_2_0_external_tileset_names_itself() -> None:
    root = {**_region(6.0, 49.5, 6.2, 49.7), "children": [_leaf("sub/tileset.json")]}
    docs = {
        "https://t.test/tileset.json": _tileset(root, "1.1"),
        "https://t.test/sub/tileset.json": _tileset(_leaf("x.glb"), "2.0"),
    }
    with pytest.raises(CoverageError, match=r"sub/tileset\.json: 3D Tiles 2\.0"):
        _leaves(docs)


def test_a_gltf_entry_document_fails_clearly() -> None:
    gltf = {"asset": {"version": "2.1"}, "scenes": [{"nodes": [0]}], "nodes": [{}]}
    with pytest.raises(CoverageError, match="glTF entry document"):
        _leaves({"https://t.test/tileset.json": gltf})
    # by its URL, before anything is fetched
    for url in ("https://t.test/scene.gltf", "https://t.test/scene.glb?v=2"):
        with pytest.raises(CoverageError, match="glTF entry document"):
            leaf_contents(lambda u: pytest.fail(f"fetched {u}"), url, AREA, [10])


def test_not_a_tileset_fails_clearly() -> None:
    with pytest.raises(CoverageError, match="not a tileset JSON with a root"):
        check_tileset("https://t.test/x.json", {"asset": {"version": "1.1"}})


def test_unknown_leaf_types_fail_instead_of_leaving_a_gap() -> None:
    """Before ADR 0087 a .gltf or .pnts leaf was skipped silently, while coverage came
    from the declared extents: the buildings in it were lost without a warning."""
    for uri in ("a.gltf", "a.pnts", "a.i3dm", "a.cmpt"):
        docs = {"https://t.test/tileset.json": _tileset(_leaf(uri))}
        with pytest.raises(CoverageError, match=rf"leaf content {uri} is a type"):
            _leaves(docs)


def test_inner_content_of_any_type_is_skipped() -> None:
    """With REPLACE refinement the leaves hold the full detail; inner content is a
    coarser copy, whatever its type."""
    inner = _leaf("coarse.pnts", children=[_leaf("fine.b3dm")])
    got = _leaves({"https://t.test/tileset.json": _tileset(inner)})
    assert got[0] == "https://t.test/fine.b3dm"


def test_multiple_contents_and_query_strings_are_read() -> None:
    tile = {**_region(6.10, 49.60, 6.12, 49.62),
            "contents": [{"uri": "a.b3dm?v=3"}, {"uri": "b.glb"}]}  # fmt: skip
    got = _leaves({"https://t.test/tileset.json": _tileset(tile, "1.1")})
    assert got[:2] == ["https://t.test/a.b3dm?v=3", "https://t.test/b.glb"]


def test_implicit_tiling_fails_clearly() -> None:
    tile = _leaf("{level}/{x}/{y}.glb", implicitTiling={"subdivisionScheme": "QUADTREE"})
    with pytest.raises(CoverageError, match="implicit tiling"):
        _leaves({"https://t.test/tileset.json": _tileset(tile, "1.1")})


def test_a_tileset_without_asset_version_is_read_as_1_0() -> None:
    docs = {"https://t.test/tileset.json": _tileset(_leaf("a.b3dm"), None)}
    assert _leaves(docs)[0] == "https://t.test/a.b3dm"


def _glb(version: int) -> bytes:
    j = json.dumps({"asset": {"version": "2.0"}}).encode()
    j += b" " * (-len(j) % 4)
    return (
        struct.pack("<4sII", b"glTF", version, 20 + len(j))
        + struct.pack("<I4s", len(j), b"JSON")
        + j
    )


def test_glb_container_version_2_is_read() -> None:
    _, _, gltf, _ = read_b3dm(_glb(2))
    assert gltf["asset"]["version"] == "2.0"


def test_a_64_bit_glb_fails_clearly() -> None:
    """glTF 2.1's 64-bit GLB is container version 3: the 32-bit header parsing would
    misread it."""
    with pytest.raises(UnsupportedContentError, match="GLB container version 3"):
        read_b3dm(_glb(3))
    ft = b"{}" + b" " * 6
    b3dm = struct.pack("<4sIIIIII", b"b3dm", 1, 28 + len(ft) + len(_glb(3)), len(ft), 0, 0, 0)
    with pytest.raises(UnsupportedContentError, match="version 3"):
        read_b3dm(b3dm + ft + _glb(3))


# ------------------------------------------------------------------ output version


def test_tiles_version_default_and_rejection() -> None:
    assert ts.tiles_version({}) == ts.DEFAULT_TILES_VERSION == "1.1"
    assert ts.tiles_version({"tiles": {"version": "1.1"}}) == "1.1"
    with pytest.raises(ValueError, match="ADR 0087"):
        ts.tiles_version({"tiles": {"version": "2.0"}})


def test_pipeline_config_names_the_default() -> None:
    from three_dgeo_tiles.pipeline.runner import load_pipeline_config

    assert load_pipeline_config()["tiles"]["version"] == ts.DEFAULT_TILES_VERSION


def test_an_unsupported_version_stops_the_build_before_any_stage(tmp_path: Path) -> None:
    toy = Toy()
    ctx = _ctx(tmp_path, config={"toy": {"k": 1}, "tiles": {"version": "2.0"}})
    with pytest.raises(ValueError, match=r"tiles\.version .2\.0. is not supported"):
        Pipeline([toy]).run(ctx)
    assert toy.calls == []


def test_the_default_keeps_fingerprints_and_another_version_changes_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Adding ``tiles.version: "1.1"`` kept every fingerprint, so default products did
    not change; any other value rebuilds the stages that write tilesets."""
    plain, writer, tiles = Toy("plain"), Toy("writer"), Toy("tiles")
    writer.writes_tileset = True  # type: ignore[attr-defined]
    tiles.writes_tileset = True  # type: ignore[attr-defined]
    tiles.config_key = "tiles"
    stages = (plain, writer, tiles)

    def fps(config: dict[str, Any]) -> dict[str, str]:
        ctx = _ctx(tmp_path, config=config)
        return {s.name: fingerprint(fingerprint_inputs(s, ctx, {})) for s in stages}

    before = fps({"toy": {"k": 1}, "tiles": {"gpkg": False}})
    assert fps({"toy": {"k": 1}, "tiles": {"gpkg": False, "version": "1.1"}}) == before
    monkeypatch.setattr(ts, "SUPPORTED_TILES_VERSIONS", ("1.1", "2.0"))
    after = fps({"toy": {"k": 1}, "tiles": {"gpkg": False, "version": "2.0"}})
    assert after["plain"] == before["plain"]
    assert after["writer"] != before["writer"] and after["tiles"] != before["tiles"]


def test_tilesets_carry_the_configured_version() -> None:
    from three_dgeo_tiles.crs import Anchor
    from three_dgeo_tiles.tiles.bounds import Box

    anchor = Anchor(x=0.0, y=0.0, H=0.0, lon=172.6, lat=-43.5, h=0.0, ecef=(0.0, 0.0, 6.4e6))
    box = Box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))
    ref = ts.LayerRef("terrain", "layers/terrain/tileset.json", box, 1.0)
    assert ts.root_tileset([ref], anchor)["asset"]["version"] == "1.1"
    assert ts.root_tileset([ref], anchor, "1.1")["asset"]["version"] == "1.1"


def test_the_plugin_tests_mirror_the_default() -> None:
    """The EDDIE plugin does not import the core (ADR 0060), so its tests keep a copy."""
    import re

    conftest = Path(__file__).parents[4] / "packages/eddie-plugin/tests/conftest.py"
    m = re.search(r'^TILES_VERSION = "([^"]+)"', conftest.read_text(encoding="utf-8"), re.M)
    assert m and m.group(1) == ts.DEFAULT_TILES_VERSION
