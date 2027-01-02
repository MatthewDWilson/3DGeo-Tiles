# SPDX-License-Identifier: AGPL-3.0-or-later
"""Atomic publish (plan §5.6, §7 M9).

1. Hard-link the tiles stage output into ``<output>/<aoi_id>/.staging-<fp16>-<pid>/``.
2. Add ``qa/``: ``stages.json`` (fingerprint, seconds, peak RSS per stage),
   ``stages/<stage>_qa.json``, ``validator-report.json``, ``qa-report.{json,md}``.
3. Move it to ``<output>/<aoi_id>/<fp16>/`` (an immutable product dir).
   Shared model libraries the manifest lists (ADR 0086) are copied first from the data
   dir's store to ``<output>/libraries/<id>/<version>/`` (written once, checked by
   digest), where the tiles reference them, so the validator and QA can read them.
4. Only when the QA report has no blockers (integrity and join, validator errors,
   failed thresholds, budgets over 2×), replace ``latest.json`` atomically (tmp +
   ``os.replace``). A failed build leaves the pointer on the previous product.
"""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult
from three_dgeo_tiles.qa.report import build_report, write_report
from three_dgeo_tiles.tiles.stage import _link_tree
from three_dgeo_tiles.tiles.tileset import write_json

log = get_logger(__name__)


class PublishError(RuntimeError):
    def __init__(self, message: str, product: Path | None = None) -> None:
        super().__init__(message)
        self.product = product


def _stage_records(results: Mapping[str, StageResult]) -> dict[str, Any]:
    out = {}
    for name, r in results.items():
        meta = json.loads((r.dir / "_stage.json").read_text(encoding="utf-8"))
        out[name] = {
            "fingerprint": r.fp,
            "seconds": meta.get("seconds"),
            "peak_rss_mb": meta.get("peak_rss_mb"),
            "built_this_run": not r.skipped,
        }
    return out


def _sanitise(text: str, *roots: Path) -> str:
    for root in roots:
        text = text.replace(str(root.resolve()), ".").replace(str(root), ".")
    return text.replace(str(Path.home()), "~")


def run_validation(product: Path) -> dict[str, Any]:
    """Validator report for ``product/tileset.json``, stored with relative paths."""
    from three_dgeo_tiles.validator import run_validator

    dest = product / "qa" / "validator-report.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    result = run_validator(product / "tileset.json", report=dest)
    report = json.loads(_sanitise(dest.read_text(encoding="utf-8"), product))
    dest.write_text(json.dumps(trim_infos(report), indent=2) + "\n", encoding="utf-8")
    return result


def trim_infos(report: dict[str, Any]) -> dict[str, Any]:
    """The validator report with its info-only branches replaced by a count of each
    info message (``infoMessages``). Errors and warnings keep their full trees.

    The validator repeats every info per tile ("This object may be unused." on each
    glb), so a product with many tiles had a report of tens of MB (27 MB with
    seasons) that said nothing the counts don't."""
    counts: dict[str, int] = {}

    def keep(issue: dict[str, Any]) -> dict[str, Any] | None:
        causes = [k for c in issue.get("causes", ()) if (k := keep(c)) is not None]
        if issue.get("severity") == "INFO" and not causes:
            if not issue.get("causes"):
                counts[issue.get("message", "")] = counts.get(issue.get("message", ""), 0) + 1
            return None
        out = {k: v for k, v in issue.items() if k != "causes"}
        if causes:
            out["causes"] = causes
        return out

    issues = [k for i in report.get("issues", ()) if (k := keep(i)) is not None]
    out = {k: v for k, v in report.items() if k != "issues"}
    out["issues"] = issues
    out["infoMessages"] = dict(sorted(counts.items()))
    return out


def publish_libraries(product: Path, store: Path, dest_root: Path) -> list[Path]:
    """Copy the shared libraries ``product/manifest.json`` lists from ``store`` to
    ``dest_root`` (``<id>/<version>``), unless the same digest is already there."""
    import hashlib

    manifest = json.loads((product / "manifest.json").read_text(encoding="utf-8"))
    out = []
    for lib in manifest.get("libraries", ()):
        rel = Path(lib["id"]) / lib["version"]
        src, dest = store / rel, dest_root / rel

        def digest(d: Path) -> str:
            return hashlib.sha256((d / "library.json").read_bytes()).hexdigest()

        if not (src / "library.json").is_file() or digest(src) != lib["sha256"]:
            raise PublishError(f"library {rel} not in the store or changed: {src}")
        if dest.exists():
            if digest(dest) != lib["sha256"]:
                raise PublishError(f"library {rel} already published with other content")
        else:
            tmp = dest.with_name(f".{dest.name}-{os.getpid()}")
            shutil.copytree(src, tmp, dirs_exist_ok=True)
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                tmp.rename(dest)
            except OSError:  # published meanwhile by another build
                shutil.rmtree(tmp, ignore_errors=True)
        out.append(dest)
    return out


def read_latest(aoi_dir: Path) -> str | None:
    p = aoi_dir / "latest.json"
    if not p.is_file():
        return None
    name: str = json.loads(p.read_text(encoding="utf-8"))["product"]
    return name


def publish(
    ctx: BuildContext,
    results: Mapping[str, StageResult],
    output_root: Path,
    *,
    wall_seconds: float | None = None,
    validate: bool = True,
) -> tuple[Path, dict[str, Any]]:
    """Publish the tiles stage output; returns (product dir, QA report).

    Raises :class:`PublishError` (after writing the product and its QA report, but
    without touching ``latest.json``) when the report has blockers.
    """
    tiles = results["tiles"]
    fp16 = tiles.fp[:16]
    aoi_dir = output_root / ctx.lock.aoi_id
    aoi_dir.mkdir(parents=True, exist_ok=True)
    staging = aoi_dir / f".staging-{fp16}-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    _link_tree(tiles.dir, staging)
    publish_libraries(staging, ctx.cache_root.parent / "libraries", output_root / "libraries")

    qa = staging / "qa"
    (qa / "stages").mkdir(parents=True, exist_ok=True)
    write_json(qa / "stages.json", _stage_records(results))
    for r in results.values():
        for f in sorted(r.dir.glob("*_qa.json")):
            shutil.copyfile(f, qa / "stages" / f.name)
    if validate:
        run_validation(staging)
    report = build_report(
        staging, aoi_nztm=ctx.aoi.nztm, work_root=ctx.work_root, wall_seconds=wall_seconds
    )
    report["product"]["product_fp16"] = fp16
    write_report(staging, report)

    dest = aoi_dir / fp16
    if dest.exists():  # same fingerprint: same content; swap in the fresh QA
        old = aoi_dir / f".old-{fp16}-{os.getpid()}"
        dest.rename(old)
        staging.rename(dest)
        shutil.rmtree(old)
    else:
        staging.rename(dest)

    if report["blockers"]:
        log.error("publish blocked", product=fp16, blockers=report["blockers"])
        raise PublishError(
            f"QA blockers, latest.json not updated: {'; '.join(report['blockers'])}", dest
        )
    write_json(aoi_dir / "latest.json", {"aoi_id": ctx.lock.aoi_id, "product": fp16})
    log.info("published", product=fp16)
    return dest, report
