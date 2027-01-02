# SPDX-License-Identifier: AGPL-3.0-or-later
"""Stage runner (plan §5.8): fingerprints, cached and resumable stages, ``_stage.json``.

A stage writes into ``work/<aoi_id>/<stage>/.partial-<fp16>/`` and the directory is
renamed to ``<fp16>/`` when the stage succeeds. A stage whose ``<fp16>/_stage.json``
holds the same fingerprint is skipped.

Inside a stage, work is split into named *steps* (``Workspace.step``). Each finished
step is recorded in ``_steps/<name>.json``, so after a crash or kill the rerun resumes
the partial directory and redoes only unfinished steps. The partial directory name is
deterministic (not ``.tmp-<uuid>``) so it can be resumed; an exclusive file lock per
stage stops two runs sharing it (ADR 0014).
"""

from __future__ import annotations

import ctypes
import fcntl
import hashlib
import json
import multiprocessing
import os
import resource
import shutil
import signal
import sys
import time
from collections.abc import Callable, Iterator, Mapping
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import yaml

from three_dgeo_tiles import __version__
from three_dgeo_tiles.aoi import Aoi
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.gltf.metadata import SCHEMA_VERSION
from three_dgeo_tiles.gltf.writer import effective_config as effective_gltf
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.software import software_commit
from three_dgeo_tiles.sources.lock import LockEntry, SourceLock
from three_dgeo_tiles.style import Style, load_style
from three_dgeo_tiles.tiles.grid import Grid
from three_dgeo_tiles.tiles.tileset import DEFAULT_TILES_VERSION, tiles_version

log = get_logger(__name__)

#: Test hook: ``<stage>:<step>`` makes the process SIGKILL itself right after that
#: step is recorded, to test restarts with a real kill.
KILL_AFTER_ENV = "THREEDGEO_KILL_AFTER_STEP"


class StageError(RuntimeError):
    pass


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_pipeline_config(path: Path | None = None) -> dict[str, Any]:
    if path is None:
        root = repo_root()
        if root is None:
            raise StageError("not running from a checkout; pass --config")
        path = root / "config" / "pipeline.yml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise StageError(f"{path}: not a mapping")
    return doc


@dataclass(frozen=True)
class BuildContext:
    aoi: Aoi
    halo_m: float
    lock: SourceLock
    cache_root: Path  # $THREEDGEO_DATA_DIR/sources
    work_root: Path  # $THREEDGEO_DATA_DIR/work/<aoi_id>
    config: Mapping[str, Any]
    grid: Grid
    style: Style | None = None  # None: styles/default.json

    @property
    def workers(self) -> int:
        n = int(self.config.get("runtime", {}).get("workers", 4))
        return max(1, min(n, os.cpu_count() or 1))

    def entry_by_role(self, role: str, *, required: bool = True) -> LockEntry | None:
        found = [e for e in self.lock.entries if e.role == role]
        if len(found) > 1:
            raise StageError(f"lock has {len(found)} sources with role {role!r}; expected one")
        if not found:
            if required:
                raise StageError(f"lock has no source with role {role!r}")
            return None
        return found[0]

    def entries_by_role(self, role: str, *, required: bool = True) -> list[LockEntry]:
        """Every lock entry with ``role``: observed sources first, then modelled ones
        (``version.modelled``, ADR 0097), each group by source id (ADR 0145: a national
        source over the global fallback). At most one of each kind."""
        found = [e for e in self.lock.entries if e.role == role]
        if not found and required:
            raise StageError(f"lock has no source with role {role!r}")

        def modelled(e: LockEntry) -> bool:
            return (e.version or {}).get("modelled") is True

        found.sort(key=lambda e: (modelled(e), e.source_id))
        for kind in (False, True):
            if sum(modelled(e) is kind for e in found) > 1:
                what = "modelled" if kind else "observed"
                raise StageError(f"lock has more than one {what} source with role {role!r}")
        return found

    def asset_file(self, entry: LockEntry, index: int = 0) -> Path:
        """The cached file of a locked asset, after checking its sha256 against the lock.

        The cache is shared by every AOI, and a stage fingerprint uses the lock's
        checksum, not the file's: without this check a stage could read another
        lock's file and be recorded as built from this one."""
        asset = entry.assets[index]
        from three_dgeo_tiles.sources.local_file import asset_path

        own = asset_path(entry, asset, self.cache_root)
        candidates = [own] if own is not None else []
        if entry.adapter == "overture":
            # A lock is a replayable input and is not rewritten when an extract moves
            # to its per-AOI name, so the canonical name is tried too (ADR 0028).
            from three_dgeo_tiles.sources.overture import cache_path

            candidates.append(cache_path(entry, self.cache_root))
        present = [p for p in candidates if p.is_file()]
        for path in present:
            if not asset.sha256 or _sha256_cached(path) == asset.sha256:
                return path
        if not present:
            raise StageError(f"{entry.source_id}: cached file missing ({asset.path}); run acquire")
        raise StageError(
            f"{entry.source_id}: cached file {asset.path} does not match the lock's sha256 "
            "(another lock's extract?); run `3dgeo-tiles acquire` for this AOI"
        )


_SHA_CACHE: dict[tuple[str, int, int], str] = {}


def _sha256_cached(path: Path) -> str:
    """sha256 of a file, remembered per (path, size, mtime) within the process."""
    st = path.stat()
    key = (str(path), st.st_size, st.st_mtime_ns)
    if key not in _SHA_CACHE:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        _SHA_CACHE[key] = h.hexdigest()
    return _SHA_CACHE[key]


@dataclass
class StageResult:
    name: str
    fp: str
    dir: Path
    outputs: dict[str, Any]
    skipped: bool

    @property
    def fp16(self) -> str:
        return self.fp[:16]


class Workspace:
    """The partial output directory of one stage run, with resumable steps."""

    @property
    def fingerprint16(self) -> str:
        """The stage run's fingerprint (16 hex), which names its final directory."""
        return self.path.name.removeprefix(".partial-")

    def __init__(self, stage: str, path: Path) -> None:
        self.stage = stage
        self.path = path
        self.steps: dict[str, dict[str, Any]] = {}
        (path / "_steps").mkdir(parents=True, exist_ok=True)

    def _marker(self, name: str) -> Path:
        return self.path / "_steps" / f"{name.replace('/', '__')}.json"

    def done(self, name: str) -> dict[str, Any] | None:
        m = self._marker(name)
        if m.is_file():
            result: dict[str, Any] = json.loads(m.read_text(encoding="utf-8"))
            return result
        return None

    def record(self, name: str, result: Mapping[str, Any], seconds: float) -> None:
        m = self._marker(name)
        tmp = m.with_suffix(".tmp")
        tmp.write_text(canonical_json(dict(result)), encoding="utf-8")
        tmp.replace(m)
        self.steps[name] = {"resumed": False, "seconds": round(seconds, 3)}
        if os.environ.get(KILL_AFTER_ENV) == f"{self.stage}:{name}":
            log.warning("test hook: killing the process", stage=self.stage, step=name)
            os.kill(os.getpid(), signal.SIGKILL)

    def step(self, name: str, fn: Callable[[], Mapping[str, Any]]) -> dict[str, Any]:
        """Run ``fn`` unless the step already finished in an earlier (killed) run."""
        prev = self.done(name)
        if prev is not None:
            self.steps[name] = {"resumed": True, "seconds": 0.0}
            log.info("step already done", stage=self.stage, step=name)
            return prev
        t0 = time.monotonic()
        result = dict(fn())
        self.record(name, result, time.monotonic() - t0)
        return result

    def parallel_steps(
        self,
        jobs: Mapping[str, Any],
        fn: Callable[[Any], Mapping[str, Any]],
        workers: int,
    ) -> dict[str, dict[str, Any]]:
        """Run ``fn(job)`` for every unfinished step in a process pool; record each.

        ``fn`` must be a picklable module-level function. Workers are *spawned*
        (forking after GDAL has started threads can deadlock) as direct children that
        die with this process, so a killed build leaves no orphaned workers.
        Returns the results keyed by step name, finished and resumed alike.
        """
        results: dict[str, dict[str, Any]] = {}
        todo: dict[str, Any] = {}
        for name, job in jobs.items():
            prev = self.done(name)
            if prev is not None:
                self.steps[name] = {"resumed": True, "seconds": 0.0}
                results[name] = prev
            else:
                todo[name] = job
        if todo:
            log.info("parallel steps", stage=self.stage, todo=len(todo), resumed=len(results))
            mp = multiprocessing.get_context("spawn")
            n = min(workers, len(todo))
            with ProcessPoolExecutor(n, mp_context=mp, initializer=die_with_parent) as ex:
                t0 = {name: time.monotonic() for name in todo}
                futs = {ex.submit(fn, job): name for name, job in todo.items()}
                for fut in as_completed(futs):
                    name = futs[fut]
                    results[name] = dict(fut.result())
                    self.record(name, results[name], time.monotonic() - t0[name])
        return results


def die_with_parent() -> None:
    """Worker initializer: on Linux, ask the kernel to SIGKILL this process when its
    parent dies (``PR_SET_PDEATHSIG``); exit at once if the parent is already gone."""
    if sys.platform != "linux":
        return
    libc = ctypes.CDLL(None, use_errno=True)
    pr_set_pdeathsig = 1
    libc.prctl(pr_set_pdeathsig, signal.SIGKILL, 0, 0, 0)
    if os.getppid() == 1:
        os._exit(1)


@contextmanager
def atomic_output(dest: Path) -> Iterator[Path]:
    """Yield a temporary path beside ``dest``; rename it onto ``dest`` on success."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.tmp")
    tmp.unlink(missing_ok=True)
    try:
        yield tmp
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)


class Stage(Protocol):
    name: str
    algorithm_version: str
    #: Upstream stage names whose fingerprints feed this one.
    upstream: tuple[str, ...]
    #: Lock roles whose entries feed this stage.
    lock_roles: tuple[str, ...]
    #: Key of this stage's section in ``pipeline.yml``.
    config_key: str

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]: ...


def _lock_inputs(ctx: BuildContext, roles: tuple[str, ...]) -> list[dict[str, Any]]:
    out = []
    for e in sorted(ctx.lock.entries, key=lambda e: e.source_id):
        if e.role in roles:
            doc = e.model_dump(mode="json")
            doc.pop("retrieved_at", None)  # re-resolving the same versions changes nothing
            # ADR 0128: describes the source, not its data; terrain's own fingerprint
            # entry says whether streets are measured.
            doc.pop("native_res_m", None)
            for asset in doc.get("assets", []):
                # Where a file is cached is not what it holds: the sha256 is (ADR 0028).
                asset.pop("path", None)
            out.append(doc)
    return out


def _lock_roles(stage: Stage, ctx: BuildContext) -> tuple[str, ...]:
    """The lock roles that count for this build: ``lock_roles``, less any the stage
    leaves out for it (``lock_roles_for(ctx)``, e.g. a role read only behind a switch)."""
    pick = getattr(stage, "lock_roles_for", None)
    return tuple(pick(ctx)) if pick is not None else stage.lock_roles


def _side_tables(
    stage: Stage, ctx: BuildContext, upstream: Mapping[str, StageResult]
) -> dict[str, Any]:
    """The digests of the optional side tables a stage reads (ADR 0134). A stage may
    say it does not want them for this build (``side_tables_wanted(ctx)``, e.g. its
    style key is off): then nothing is added, and it is not rebuilt when they change."""
    wanted = getattr(stage, "side_tables_wanted", None)
    if wanted is not None and not wanted(ctx):
        return {}
    found = {}
    for name, output in sorted(getattr(stage, "optional_upstream_outputs", {}).items()):
        res = upstream.get(name)
        if res is not None and output in res.outputs:
            found[f"{name}.{output}"] = sha256_file(res.dir / res.outputs[output]["file"])
    return {"side_tables": found} if found else {}


def fingerprint_inputs(
    stage: Stage, ctx: BuildContext, upstream: Mapping[str, StageResult]
) -> dict[str, Any]:
    return {
        "stage": stage.name,
        "algorithm_version": stage.algorithm_version,
        # ADR 0112: an optional upstream stage counts only when it wrote a layer, so a
        # stage that was added later, and is off, leaves this fingerprint as it was.
        "upstream": {
            **{n: upstream[n].fp for n in stage.upstream},
            **{
                n: upstream[n].fp
                for n in getattr(stage, "optional_upstream", ())
                if "tileset" in upstream[n].outputs
            },
        },
        # ADR 0134: a side table of another stage that this one reads when it is there
        # (``optional_upstream_outputs``: stage -> output name). Its content counts, not
        # the stage's fingerprint: this stage re-runs when the table changes, and one
        # without the table keeps the fingerprint it had.
        **_side_tables(stage, ctx, upstream),
        "lock": _lock_inputs(ctx, _lock_roles(stage, ctx)),
        "config": _stage_config(stage, ctx),
        "aoi": {"sha256": ctx.aoi.sha256, "halo_m": ctx.halo_m},
        "grid": ctx.grid.fingerprint(),
        # §5.8: the style profile hash, only for stages that consume style; a stage
        # that reads only some sections (``style_sections``) hashes only those.
        "style": (
            style_of(ctx).section_sha256(
                tuple(stage.style_sections),  # type: ignore[attr-defined]
                seeded=getattr(stage, "style_seeded", True),
            )
            if getattr(stage, "style_sections", None)
            else style_of(ctx).sha256
            if getattr(stage, "consumes_style", False)
            else None
        ),
        # ADR 0051: a stage that writes the software version into its output (the
        # tiles stage's manifest ``generator``) re-runs when the version changes.
        # ADR 0150: and the git commit, which it writes into tileset.json and the manifest.
        **(
            {"generator": __version__, "commit": software_commit()}
            if getattr(stage, "records_version", False)
            else {}
        ),
        # ADR 0054: inputs only a stage knows (the city model's QA tool versions); a
        # stage without the hook, or one returning nothing, keeps its fingerprint.
        **(
            {"extra": extra}
            if (extra := getattr(stage, "extra_fingerprint", lambda _c: None)(ctx))
            else {}
        ),
        # ADR 0087: the 3D Tiles version written, for stages that write tilesets; only
        # when it is not the default, so default products keep their fingerprints.
        **(
            {"tiles_version": v}
            if getattr(stage, "writes_tileset", False)
            and (v := tiles_version(ctx.config)) != DEFAULT_TILES_VERSION
            else {}
        ),
        # ADR 0026: how GLBs are encoded, only for stages that write them.
        # Effective: meshopt off when the library cannot be used (#24). Each GLB
        # embeds the metadata schema version, so a new one rebuilds them (ADR 0046).
        **(
            {
                "gltf": effective_gltf(ctx.config.get("gltf", {})),
                "metadata_schema": SCHEMA_VERSION,
            }
            if getattr(stage, "writes_glb", False)
            else {}
        ),
    }


def _stage_config(stage: Stage, ctx: BuildContext) -> Any:
    """The stage's config section as fingerprinted. ``tiles.version`` at its default is
    left out, so adding the setting kept existing fingerprints (ADR 0087); any other
    value is fingerprinted, here and through ``writes_tileset``."""
    section = ctx.config.get(stage.config_key, {})
    if (
        stage.config_key == "tiles"
        and isinstance(section, Mapping)
        and str(section.get("version", DEFAULT_TILES_VERSION)) == DEFAULT_TILES_VERSION
    ):
        return {k: v for k, v in section.items() if k != "version"}
    return section


def style_of(ctx: BuildContext) -> Style:
    """The build's style profile (the default profile when none was given)."""
    return ctx.style if ctx.style is not None else load_style()


def fingerprint(inputs: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(dict(inputs)).encode()).hexdigest()


def _peak_rss_mb() -> float:
    own = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(max(own, kids) / 1024, 1)  # Linux: KiB


def _describe_files(root: Path) -> dict[str, dict[str, Any]]:
    files = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and not rel.startswith("_steps/") and rel != "_stage.json":
            files[rel] = {"sha256": sha256_file(p), "size": p.stat().st_size}
    return files


def run_stage(stage: Stage, ctx: BuildContext, upstream: Mapping[str, StageResult]) -> StageResult:
    # A stage named in ``optional_upstream_outputs`` must have run, as for
    # ``optional_upstream``: every stage always runs, so this only fixes the order.
    needed = (
        *stage.upstream,
        *getattr(stage, "optional_upstream", ()),
        *getattr(stage, "optional_upstream_outputs", {}),
    )
    missing = [n for n in needed if n not in upstream]
    if missing:
        raise StageError(f"{stage.name}: upstream stages not run: {missing}")
    inputs = fingerprint_inputs(stage, ctx, upstream)
    fp = fingerprint(inputs)
    root = ctx.work_root / stage.name
    final = root / fp[:16]
    meta_path = final / "_stage.json"
    if meta_path.is_file():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("fingerprint") == fp:
            log.info("stage up to date", stage=stage.name, fp=fp[:16])
            return StageResult(stage.name, fp, final, meta["outputs"], skipped=True)
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".lock").open("w") as lockfile:
        try:
            fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise StageError(f"{stage.name}: another run holds {root / '.lock'}") from None
        partial = root / f".partial-{fp[:16]}"
        resumed = partial.is_dir()
        ws = Workspace(stage.name, partial)
        log.info("stage start", stage=stage.name, fp=fp[:16], resumed=resumed)
        t0 = time.monotonic()
        outputs = stage.run(ctx, upstream, ws)
        seconds = time.monotonic() - t0
        meta = {
            "stage": stage.name,
            "fingerprint": fp,
            "generator": f"3dgeo-tiles {__version__}",
            "inputs": inputs,
            "resumed_from_partial": resumed,
            "steps": dict(sorted(ws.steps.items())),
            "seconds": round(seconds, 3),
            "peak_rss_mb": _peak_rss_mb(),
            "outputs": outputs,
            "files": _describe_files(partial),
        }
        (partial / "_stage.json").write_text(
            json.dumps(meta, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8"
        )
        if final.exists():
            shutil.rmtree(final)  # an incomplete earlier result without _stage.json
        partial.rename(final)
    log.info("stage done", stage=stage.name, fp=fp[:16], seconds=round(seconds, 1))
    return StageResult(stage.name, fp, final, outputs, skipped=False)


@dataclass
class Pipeline:
    stages: list[Stage]
    results: dict[str, StageResult] = field(default_factory=dict)

    def run(
        self,
        ctx: BuildContext,
        until: str | None = None,
        before_stage: Callable[[str], None] | None = None,
    ) -> dict[str, StageResult]:
        """Run the stages in order. ``before_stage(name)`` is called before each one; a
        job raises from it to cancel between stages (M11)."""
        names = [s.name for s in self.stages]
        tiles_version(ctx.config)  # an unsupported tiles.version fails before any stage
        if until is not None and until not in names:
            raise StageError(f"unknown stage {until!r}; known: {names}")
        for stage in self.stages:
            if before_stage is not None:
                before_stage(stage.name)
            self.results[stage.name] = run_stage(stage, ctx, self.results)
            if stage.name == until:
                break
        return self.results
