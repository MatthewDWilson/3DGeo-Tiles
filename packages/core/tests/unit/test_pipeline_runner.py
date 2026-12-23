# SPDX-License-Identifier: AGPL-3.0-or-later
"""Stage runner: fingerprints, caching, resumable steps (plan §5.8)."""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from sources_helpers import make_aoi

from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    Pipeline,
    StageError,
    StageResult,
    Workspace,
    fingerprint,
    fingerprint_inputs,
    run_stage,
)
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry, SourceLock
from three_dgeo_tiles.tiles.grid import Grid


class Toy:
    """A stage that counts how often each step really runs."""

    def __init__(
        self, name: str = "toy", upstream: tuple[str, ...] = (), fail_at: str = ""
    ) -> None:
        self.name = name
        self.algorithm_version = "1"
        self.upstream = upstream
        self.lock_roles: tuple[str, ...] = ("dem",)
        self.config_key = "toy"
        self.calls: list[str] = []
        self.fail_at = fail_at

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        out = {}
        for step in ("a", "b", "c"):

            def work(step: str = step) -> dict[str, Any]:
                if step == self.fail_at:
                    raise RuntimeError(f"boom at {step}")
                self.calls.append(step)
                (ws.path / f"{step}.txt").write_text(step)
                return {"file": f"{step}.txt"}

            out[step] = ws.step(step, work)
        return out


def _ctx(tmp: Path, *, config: dict[str, Any] | None = None, version: str = "v1") -> BuildContext:
    entry = LockEntry(
        source_id="x.dem",
        adapter="local_file",
        role="dem",
        version={"v": version},
        licence="l",
        attribution="a",
        retrieved_at="2026-01-01T00:00:00Z",
        assets=[LockedAsset(id="d")],
    )
    aoi = make_aoi(tmp)
    lock = SourceLock(
        aoi_id="t", aoi_sha256=aoi.sha256, halo_m=10, profile="p", generator="g", entries=[entry]
    )
    return BuildContext(
        aoi=aoi,
        halo_m=10,
        lock=lock,
        cache_root=tmp / "sources",
        work_root=tmp / "work",
        config=config or {"toy": {"k": 1}},
        grid=Grid.load(),
    )


def test_fingerprint_inputs_and_sensitivity(tmp_path: Path) -> None:
    stage = Toy()
    base = fingerprint(fingerprint_inputs(stage, _ctx(tmp_path), {}))
    assert base == fingerprint(fingerprint_inputs(stage, _ctx(tmp_path), {}))
    assert base != fingerprint(
        fingerprint_inputs(stage, _ctx(tmp_path, config={"toy": {"k": 2}}), {})
    )
    assert base != fingerprint(fingerprint_inputs(stage, _ctx(tmp_path, version="v2"), {}))
    # sections of other stages and runtime options do not matter
    other = {"toy": {"k": 1}, "other": {"z": 9}, "runtime": {"workers": 99}}
    assert base == fingerprint(fingerprint_inputs(stage, _ctx(tmp_path, config=other), {}))
    # retrieval time is not an input
    ctx = _ctx(tmp_path)
    e = ctx.lock.entries[0].model_copy(update={"retrieved_at": "2030-01-01T00:00:00Z"})
    ctx2 = BuildContext(**{**ctx.__dict__, "lock": ctx.lock.model_copy(update={"entries": [e]})})
    assert base == fingerprint(fingerprint_inputs(stage, ctx2, {}))
    stage.algorithm_version = "2"
    assert base != fingerprint(fingerprint_inputs(stage, _ctx(tmp_path), {}))


def test_stage_cached_and_upstream_invalidation(tmp_path: Path) -> None:
    ctx = _ctx(tmp_path)
    a, b = Toy("a"), Toy("b", upstream=("a",))
    res = Pipeline([a, b]).run(ctx)
    assert not res["a"].skipped and not res["b"].skipped
    assert (res["a"].dir / "_stage.json").is_file()
    assert res["a"].dir.name == res["a"].fp16
    a2, b2 = Toy("a"), Toy("b", upstream=("a",))
    res2 = Pipeline([a2, b2]).run(ctx)
    assert res2["a"].skipped and res2["b"].skipped
    assert a2.calls == [] and b2.calls == []
    # changing a's config changes a, and through the upstream fingerprint, b
    ctx3 = _ctx(tmp_path, config={"toy": {"k": 5}})
    res3 = Pipeline([Toy("a"), Toy("b", upstream=("a",))]).run(ctx3)
    assert not res3["a"].skipped and not res3["b"].skipped
    assert res3["b"].fp != res["b"].fp


def test_failed_stage_resumes_only_unfinished_steps(tmp_path: Path) -> None:
    ctx = _ctx(tmp_path)
    first = Toy(fail_at="b")
    with pytest.raises(RuntimeError, match="boom"):
        run_stage(first, ctx, {})
    assert first.calls == ["a"]
    partials = list((ctx.work_root / "toy").glob(".partial-*"))
    assert len(partials) == 1
    second = Toy()
    res = run_stage(second, ctx, {})
    assert second.calls == ["b", "c"]  # "a" was not redone
    import json

    meta = json.loads((res.dir / "_stage.json").read_text())
    assert meta["resumed_from_partial"] is True
    assert meta["steps"]["a"]["resumed"] is True and meta["steps"]["b"]["resumed"] is False
    assert set(meta["files"]) == {"a.txt", "b.txt", "c.txt"}
    assert not list((ctx.work_root / "toy").glob(".partial-*"))


def test_upstream_must_run_first(tmp_path: Path) -> None:
    with pytest.raises(StageError, match="upstream"):
        run_stage(Toy("b", upstream=("a",)), _ctx(tmp_path), {})


def test_until_stops(tmp_path: Path) -> None:
    res = Pipeline([Toy("a"), Toy("b")]).run(_ctx(tmp_path), until="a")
    assert list(res) == ["a"]
    with pytest.raises(StageError, match="unknown stage"):
        Pipeline([Toy("a")]).run(_ctx(tmp_path), until="zzz")


def _with_asset(ctx: BuildContext, **asset: Any) -> BuildContext:
    e = ctx.lock.entries[0]
    # A downloading adapter: its asset paths are under the cache root (local_file paths
    # are templates, see test_local_file_assets_resolve_their_path_template).
    e2 = e.model_copy(update={"adapter": "stac_static", "assets": [LockedAsset(id="d", **asset)]})
    return dataclasses.replace(ctx, lock=ctx.lock.model_copy(update={"entries": [e2]}))


def test_asset_file_checks_the_lock_sha256(tmp_path: Path) -> None:
    """A cached file that is not the lock's (another AOI's extract) is refused."""
    import hashlib

    f = tmp_path / "sources" / "x" / "data.parquet"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"this AOI")
    good = hashlib.sha256(b"this AOI").hexdigest()
    ctx = _with_asset(_ctx(tmp_path), path="x/data.parquet", sha256=good)
    assert ctx.asset_file(ctx.lock.entries[0]) == f
    f.write_bytes(b"another AOI")
    with pytest.raises(StageError, match="does not match"):
        ctx.asset_file(ctx.lock.entries[0])
    missing = _with_asset(ctx, path="x/none.parquet", sha256=good)
    with pytest.raises(StageError, match="missing"):
        missing.asset_file(missing.lock.entries[0])


def test_fingerprint_ignores_where_an_asset_is_cached(tmp_path: Path) -> None:
    stage = Toy()
    a = _with_asset(_ctx(tmp_path), path="old/name.parquet", sha256="ab" * 32)
    b = _with_asset(_ctx(tmp_path), path="new/name-123.parquet", sha256="ab" * 32)
    c = _with_asset(_ctx(tmp_path), path="new/name-123.parquet", sha256="cd" * 32)
    fp = [fingerprint(fingerprint_inputs(stage, x, {})) for x in (a, b, c)]
    assert fp[0] == fp[1] != fp[2]


def test_glb_stages_fingerprint_the_metadata_schema(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GLBs embed the metadata schema version, so a new version rebuilds them (ADR 0046)."""
    import three_dgeo_tiles.pipeline.runner as runner

    plain, glb = Toy("plain"), Toy("glb")
    glb.writes_glb = True  # type: ignore[attr-defined]
    ctx = _ctx(tmp_path)
    before = {s.name: fingerprint(fingerprint_inputs(s, ctx, {})) for s in (plain, glb)}
    monkeypatch.setattr(runner, "SCHEMA_VERSION", "9.9.9")
    after = {s.name: fingerprint(fingerprint_inputs(s, ctx, {})) for s in (plain, glb)}
    assert before["plain"] == after["plain"]
    assert before["glb"] != after["glb"]


def test_version_recording_stages_fingerprint_the_version(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stage that writes the version into its output re-runs on a new release (ADR 0051)."""
    import three_dgeo_tiles.pipeline.runner as runner

    plain, recording = Toy("plain"), Toy("recording")
    recording.records_version = True  # type: ignore[attr-defined]
    ctx = _ctx(tmp_path)
    before = {s.name: fingerprint(fingerprint_inputs(s, ctx, {})) for s in (plain, recording)}
    monkeypatch.setattr(runner, "__version__", "9.9.9")
    after = {s.name: fingerprint(fingerprint_inputs(s, ctx, {})) for s in (plain, recording)}
    assert before["plain"] == after["plain"]
    assert before["recording"] != after["recording"]


def test_local_file_assets_resolve_their_path_template(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A ``local_file`` asset's path is a template (``~``, ``${THREEDGEO_DATA_DIR}``),
    not a path under the cache root: prepare, asset_file and the API's cache check
    all expand it."""
    import hashlib

    from three_dgeo_tiles.jobs import _cached
    from three_dgeo_tiles.prepare.gdalenv import data_sources
    from three_dgeo_tiles.sources.local_file import asset_path

    home = tmp_path / "home"
    f = home / "ortho" / "mosaic.tif"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"pixels")
    monkeypatch.setenv("HOME", str(home))
    sha = hashlib.sha256(b"pixels").hexdigest()
    ctx = _ctx(tmp_path)
    entry = ctx.lock.entries[0].model_copy(
        update={
            "adapter": "local_file",
            "assets": [LockedAsset(id="mosaic.tif", path="~/ortho/mosaic.tif", sha256=sha)],
        }
    )
    ctx = dataclasses.replace(ctx, lock=ctx.lock.model_copy(update={"entries": [entry]}))
    assert asset_path(entry, entry.assets[0], ctx.cache_root) == f
    assert ctx.asset_file(entry) == f
    assert data_sources(entry, ctx.cache_root) == [str(f)]
    assert _cached(ctx.lock, ctx.cache_root)
    # A record-only asset (no path, read over HTTP) does not make the cache incomplete.
    remote = LockedAsset(id="r", url="https://example.org/r.tif")
    entry2 = entry.model_copy(update={"assets": [*entry.assets, remote]})
    assert _cached(ctx.lock.model_copy(update={"entries": [entry2]}), ctx.cache_root)


def test_local_file_relative_path_is_under_cache_root(tmp_path: Path) -> None:
    """A relative ``local_file`` path (the fixture locks) stays under the cache root."""
    from three_dgeo_tiles.sources.local_file import asset_path

    asset = LockedAsset(id="dem.tif", path="dem/dem.tif", sha256="", size=0,
                        checksum_source="local_file")  # fmt: skip
    entry = LockEntry(
        source_id="t.dem", adapter="local_file", role="dem", version={}, licence="x",
        attribution="x", retrieved_at="2026-01-01T00:00:00Z", assets=[asset],
    )  # fmt: skip
    assert asset_path(entry, asset, tmp_path / "sources") == tmp_path / "sources/dem/dem.tif"


def test_optional_upstream_counts_only_when_it_wrote_a_layer(tmp_path: Path) -> None:
    """ADR 0112: a stage added later as an optional upstream leaves the fingerprint as it
    was while it writes no tileset, and changes it when it does."""
    ctx = _ctx(tmp_path)
    plain = Toy("down", upstream=("up",))
    with_opt = Toy("down", upstream=("up",))
    with_opt.optional_upstream = ("extra",)  # type: ignore[attr-defined]

    def res(name: str, fp: str, outputs: dict[str, Any]) -> StageResult:
        return StageResult(name=name, fp=fp, dir=tmp_path, outputs=outputs, skipped=False)

    up = res("up", "u" * 64, {})
    base = fingerprint(fingerprint_inputs(plain, ctx, {"up": up}))
    off = {"up": up, "extra": res("extra", "e" * 64, {})}
    on = {"up": up, "extra": res("extra", "e" * 64, {"tileset": "tileset.json"})}
    assert fingerprint(fingerprint_inputs(with_opt, ctx, off)) == base
    assert fingerprint(fingerprint_inputs(with_opt, ctx, on)) != base
    other = {"up": up, "extra": res("extra", "f" * 64, {"tileset": "tileset.json"})}
    assert fingerprint(fingerprint_inputs(with_opt, ctx, other)) != fingerprint(
        fingerprint_inputs(with_opt, ctx, on)
    )
    # an optional upstream must still have run
    with pytest.raises(StageError, match="upstream stages not run"):
        run_stage(with_opt, ctx, {"up": up})
