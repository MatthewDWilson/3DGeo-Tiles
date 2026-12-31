# SPDX-License-Identifier: AGPL-3.0-or-later
"""``3dgeo-tiles`` command-line interface (Typer).

M1 provides the command skeleton. Commands that later milestones implement exit
with code 2 and name the milestone, so scripts never mistake a stub for success.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

import typer

from three_dgeo_tiles import __version__, doctor
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.display import tilde
from three_dgeo_tiles.logging import configure_logging
from three_dgeo_tiles.secrets import load_dotenv, redact
from three_dgeo_tiles.validator import run_validator

app = typer.Typer(
    name="3dgeo-tiles",
    help="Build OGC 3D Tiles 1.1 from open geospatial data.",
    no_args_is_help=True,
    add_completion=False,
)
sources_app = typer.Typer(help="Inspect and resolve data sources.", no_args_is_help=True)
app.add_typer(sources_app, name="sources")


def _echo(message: object = "", *, err: bool = False) -> None:
    """All CLI output goes through here: secrets redacted, $HOME shown as ``~``."""
    typer.echo(tilde(redact(str(message))), err=err)


def _version_callback(value: bool) -> None:
    if value:
        _echo(f"3dgeo-tiles {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    log_level: Annotated[str, typer.Option(help="Log level.")] = "INFO",
    log_json: Annotated[bool, typer.Option("--log-json", help="JSON log lines.")] = False,
    version: Annotated[
        bool, typer.Option("--version", callback=_version_callback, is_eager=True)
    ] = False,
) -> None:
    configure_logging(log_level, json=log_json)
    root = repo_root()
    if root is not None:
        # Optional keys; only variable *names* are ever handled outside this call.
        load_dotenv(root / ".env")


AoiOpt = Annotated[Path, typer.Option("--aoi", help="AOI GeoJSON (CRS84 polygon).")]
ProfileOpt = Annotated[
    Path,
    typer.Option("--profile", help="Source profile YAML (config/sources/profiles/*.yml)."),
]
AoiIdOpt = Annotated[
    str | None,
    typer.Option(
        "--aoi-id",
        help="Name for this AOI's work and build folders (default: the profile's aoi_id). "
        "Give one per AOI when several AOIs share a profile.",
    ),
]
OutOpt = Annotated[
    Path | None,
    typer.Option("--out", help="Output dir (default $THREEDGEO_DATA_DIR/work/<aoi_id>/resolve)."),
]


def _context(
    aoi_path: Path,
    profile_path: Path,
    aoi_id: str | None = None,
    style: str | None = None,
    detail: bool = False,
) -> tuple[Any, Any, Any]:
    from three_dgeo_tiles import crs
    from three_dgeo_tiles.aoi import load_aoi
    from three_dgeo_tiles.config import data_dir
    from three_dgeo_tiles.sources.base import Context
    from three_dgeo_tiles.sources.config import resolve_profile, style_sources
    from three_dgeo_tiles.sources.http import HttpClient

    _read_profile(profile_path)  # a clear usage error before resolving
    profile, descs = resolve_profile(profile_path, extra=style_sources(style, detail))
    if aoi_id is not None:
        profile = profile.model_copy(update={"aoi_id": _slug(aoi_id)})
    crs.set_region(profile.region)  # before the AOI is projected (ADR 0039)
    aoi = load_aoi(aoi_path, profile.aoi_id)
    ctx = Context(aoi, profile.halo_m, data_dir() / "sources", HttpClient())
    return profile, descs, ctx


def _read_profile(path: Path) -> Any:
    """The profile model, or a usage error naming what is wrong (e.g. no region)."""
    from pydantic import ValidationError

    from three_dgeo_tiles.sources.config import Profile, _read_yaml

    try:
        return Profile.model_validate(_read_yaml(path))
    except ValidationError as exc:
        msg = "; ".join(str(e["msg"]).removeprefix("Value error, ") for e in exc.errors())
        raise typer.BadParameter(f"{path}: {msg}", param_hint="--profile") from exc


def _slug(aoi_id: str) -> str:
    """``--aoi-id`` names folders, so it must be a lower-case slug (as the API's)."""
    import re

    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", aoi_id):
        raise typer.BadParameter(
            "lower-case letters, digits, '-' and '_' (at most 64)", param_hint="--aoi-id"
        )
    return aoi_id


def _out_dir(out: Path | None, aoi_id: str) -> Path:
    from three_dgeo_tiles.config import data_dir

    return out or data_dir() / "work" / aoi_id / "resolve"


@sources_app.command("check")
def sources_check(aoi: AoiOpt, profile: ProfileOpt, aoi_id: AoiIdOpt = None) -> None:
    """Resolve every source and print its coverage of the AOI (writes nothing)."""
    from three_dgeo_tiles.sources.registry import coverage_markdown, resolve_sources

    prof, descs, ctx = _context(aoi, profile, aoi_id)
    with ctx.http:
        result = resolve_sources(prof, descs, ctx)
    _echo(coverage_markdown(result))


@sources_app.command("resolve")
def sources_resolve(
    aoi: AoiOpt, profile: ProfileOpt, aoi_id: AoiIdOpt = None, out: OutOpt = None
) -> None:
    """Resolve sources to concrete versions; write source_lock.json and coverage.md."""
    from three_dgeo_tiles.sources.registry import resolve_sources, write_outputs

    prof, descs, ctx = _context(aoi, profile, aoi_id)
    with ctx.http:
        result = resolve_sources(prof, descs, ctx)
    lock_path, cov = write_outputs(result, _out_dir(out, prof.aoi_id))
    _echo(f"{lock_path}\n{cov}")


@sources_app.command("add")
def sources_add(
    source_ids: Annotated[list[str], typer.Argument(help="Source IDs to add (from the profile).")],
    lock: Annotated[Path, typer.Option("--lock", help="The source lock to extend in place.")],
    aoi: AoiOpt,
    profile: ProfileOpt,
) -> None:
    """Resolve and acquire new sources into an existing lock, leaving its other entries
    as they are (ADR 0033). Overture sources take the lock's Overture release."""
    from three_dgeo_tiles.sources.lock import SourceLock
    from three_dgeo_tiles.sources.registry import add_sources

    prof, descs, ctx = _context(aoi, profile)
    locked = SourceLock.read(lock)
    with ctx.http:
        new = add_sources(locked, prof, {d.id: d for d in descs}, source_ids, ctx)
    backup = lock.with_suffix(".json.bak")
    backup.write_text(locked.dumps(), encoding="utf-8")
    new.write(lock)
    _echo(f"{_home(lock)}: added {', '.join(source_ids)} ({len(ctx.downloads)} downloads)")


@app.command()
def acquire(
    aoi: AoiOpt,
    profile: ProfileOpt,
    aoi_id: AoiIdOpt = None,
    lock: Annotated[
        Path | None, typer.Option("--lock", help="Use this lock only; never re-resolve.")
    ] = None,
    out: OutOpt = None,
    only: Annotated[
        list[str] | None,
        typer.Option(
            "--only",
            help="Resolve and acquire only these source IDs (repeatable), merged into the "
            "AOI's existing lock; every other entry stays as locked.",
        ),
    ] = None,
    style: Annotated[
        str | None,
        typer.Option(
            "--style",
            help=(
                "The style the build will use: auto adds the OSM boundaries source, "
                "auto-naturalearth the Natural Earth one (ADR 0144)."
            ),
        ),
    ] = None,
    detail: Annotated[
        bool,
        typer.Option(
            "--detail",
            help="The build will use --detail: fetch the sources its building packs need.",
        ),
    ] = False,
) -> None:
    """Download and verify source data for an AOI into the raw cache.

    Without --lock: resolve, download, then write source_lock.json and coverage.md.
    With --lock: fetch only what is missing from the cache, verifying every checksum.
    With --only: add or refresh just the named sources in the existing lock.
    """
    from three_dgeo_tiles.sources.lock import SourceLock
    from three_dgeo_tiles.sources.registry import (
        ResolveResult,
        SourceError,
        acquire_sources,
        merge_into,
        resolve_and_acquire,
        resolve_sources,
        write_outputs,
    )

    prof, descs, ctx = _context(aoi, profile, aoi_id, style, detail)
    by_id = {d.id: d for d in descs}
    if only:
        unknown = sorted(set(only) - set(by_id))
        if unknown:
            raise SourceError(f"--only: not in profile {prof.id}: {unknown}")
        existing = SourceLock.read(_out_dir(out, prof.aoi_id) / "source_lock.json")
        with ctx.http:
            result = resolve_sources(prof, [by_id[i] for i in only], ctx)
            new = acquire_sources(result.lock, by_id, ctx)
        merged = ResolveResult(merge_into(existing, new), result.skipped)
        lock_path, cov = write_outputs(merged, _out_dir(out, prof.aoi_id))
        _echo(f"{lock_path}\n{cov}\n{len(ctx.downloads)} downloads ({', '.join(only)})")
        return
    with ctx.http:
        if lock is not None:
            locked = SourceLock.read(lock)
            done = acquire_sources(locked, by_id, ctx)
            if done.dumps() != locked.dumps():
                _echo("warning: the lock was incomplete; checksums were filled in", err=True)
            _echo(f"acquire --lock: {len(ctx.downloads)} downloads")
            return
        result = resolve_and_acquire(prof, descs, ctx)
    lock_path, cov = write_outputs(result, _out_dir(out, prof.aoi_id))
    _echo(f"{lock_path}\n{cov}\n{len(ctx.downloads)} downloads")


def _licence_gate(ctx: Any, accepted: list[str]) -> Any:
    """ADR 0105: refuse a restricted licence the user hasn't accepted. On a terminal the
    user may accept it by typing its id; otherwise ``--accept-licence`` is needed."""
    import sys

    from three_dgeo_tiles import licences

    found = licences.restrictions(licences.build_sources(ctx.lock.entries, ctx.config))
    missing = licences.unaccepted(found, accepted)
    if missing and sys.stdin.isatty():
        _echo(licences.notice(missing), err=True)
        for lic in sorted({r.licence for r in missing}):
            typed = typer.prompt(
                f"Type {lic} to accept it for this product (Enter refuses)",
                default="",
                show_default=False,
            )
            if typed.strip().casefold() != lic.casefold():
                _echo("not accepted; nothing was built", err=True)
                raise typer.Exit(2)
            accepted = [*accepted, lic]
    try:
        return licences.gate(ctx, accepted)
    except licences.LicenceGateError as exc:
        _echo(f"licence not accepted: {exc}", err=True)
        raise typer.Exit(2) from exc


@app.command()
def build(
    aoi: Annotated[
        Path | None,
        typer.Option("--aoi", help="AOI GeoJSON (CRS84 polygon). Required unless --request."),
    ] = None,
    profile: Annotated[
        Path | None,
        typer.Option("--profile", help="Source profile; must match the one the lock records."),
    ] = None,
    aoi_id: AoiIdOpt = None,
    lock: Annotated[
        Path | None,
        typer.Option(
            "--lock", help="Source lock (default: work/<aoi_id>/resolve/source_lock.json)."
        ),
    ] = None,
    style: Annotated[
        Path | None,
        typer.Option(
            "--style",
            help=(
                "Style profile (default styles/default.json); auto: a building style pack "
                "per building by OSM boundaries, auto-naturalearth: by Natural Earth."
            ),
        ),
    ] = None,
    detail: Annotated[
        bool,
        typer.Option(
            "--detail",
            help=(
                "Add the detailed preset's street detail to the chosen style, for example a "
                "regional one (--style styles/sonoran.json --detail); the style keeps its "
                "own values where it has them (row 64)."
            ),
        ),
    ] = False,
    vehicles: Annotated[
        bool,
        typer.Option(
            "--vehicles",
            help=(
                "Add parked cars to a style with street furniture (for example "
                "--style detailed, which leaves vehicles out as transitory; ADR 0155)."
            ),
        ),
    ] = False,
    output: Annotated[
        Path, typer.Option("--output", help="Publish root: <output>/<aoi_id>/<fp16>/.")
    ] = Path("build"),
    config: Annotated[
        Path | None, typer.Option("--config", help="Pipeline config (default config/pipeline.yml).")
    ] = None,
    until: Annotated[
        str | None,
        typer.Option(
            "--until",
            help=(
                "Stop after this stage (prepare, features, terrain, transport, water, "
                "context, landcover, buildings, vegetation, barriers, furniture, groundcover, "
                "citymodel, tiles); nothing is published."
            ),
        ),
    ] = None,
    gpkg: Annotated[
        bool, typer.Option("--gpkg", help="Also write metadata/features.gpkg.")
    ] = False,
    citymodel: Annotated[
        bool,
        typer.Option(
            "--citymodel",
            help="Also write the city model: CityJSON 2.0 per level-1 tile (ADR 0054).",
        ),
    ] = False,
    citymodel_xml: Annotated[
        bool,
        typer.Option("--citymodel-xml", help="With --citymodel, also CityGML 3.0 XML."),
    ] = False,
    season: Annotated[
        str | None,
        typer.Option(
            "--season",
            help=(
                "time-slider: the viewer's Season slider. Turns on the detailed trees, sets "
                "the style's season mode and finds the site's monthly temperatures "
                "(ADR 0103; docs/seasons.md)."
            ),
        ),
    ] = None,
    accept_licence: Annotated[
        list[str] | None,
        typer.Option(
            "--accept-licence",
            help=(
                "Accept a restricted licence (non-commercial, share-alike or no "
                "derivatives) that a source or user file has, e.g. CC-BY-NC-4.0; the "
                "product is then bound by it (ADR 0105). Repeat for each licence."
            ),
        ),
    ] = None,
    validate: Annotated[
        bool, typer.Option(help="Run the 3D Tiles validator before publishing.")
    ] = True,
    workers: Annotated[
        int | None, typer.Option(help="Parallel workers (not fingerprinted).")
    ] = None,
    request: Annotated[
        Path | None,
        typer.Option(
            "--request",
            help=(
                "Run a service build request (JSON, as the API takes) instead; the other "
                "options except --workers are ignored. Needs --job-dir."
            ),
        ),
    ] = None,
    job_dir: Annotated[
        Path | None,
        typer.Option(
            "--job-dir",
            help="With --request: the job directory for status.json, result.json and cancel.",
        ),
    ] = None,
) -> None:
    """Run the pipeline from a source lock, then QA and publish (latest.json).

    With ``--request``, run a build request as a job instead (plan M12: the EDDIE
    plugin's worker task): products go to ``$THREEDGEO_DATA_DIR/products``. Exit
    status 0 succeeded, 1 failed, 3 cancelled."""
    import dataclasses
    import time

    if request is not None:
        _build_request(request, job_dir, workers)
        return
    if aoi is None:
        raise typer.BadParameter("give the AOI GeoJSON", param_hint="--aoi")

    from three_dgeo_tiles.pipeline.build import build_context, default_pipeline
    from three_dgeo_tiles.publish import PublishError, publish

    t0 = time.monotonic()
    prof = None
    if profile is not None:
        prof = _read_profile(profile)
    ctx = build_context(
        aoi,
        lock,
        config,
        workers=workers,
        style_path=style,
        aoi_id=_slug(aoi_id) if aoi_id else (prof.aoi_id if prof is not None else None),
        overrides=prof.pipeline if prof is not None else None,
        vehicles=vehicles,
        detail=detail,
    )
    if aoi_id and ctx.lock.aoi_id != aoi_id:
        raise typer.BadParameter(
            f"--aoi-id {aoi_id!r} does not match the lock's AOI {ctx.lock.aoi_id!r}"
        )
    if prof is not None and prof.id != ctx.lock.profile:
        raise typer.BadParameter(
            f"--profile {prof.id!r} does not match the lock's profile {ctx.lock.profile!r}"
        )
    if gpkg:
        tiles_cfg = {**ctx.config.get("tiles", {}), "gpkg": True}
        ctx = dataclasses.replace(ctx, config={**ctx.config, "tiles": tiles_cfg})
    if citymodel or citymodel_xml:
        cm = {**ctx.config.get("citymodel", {}), "enabled": True}
        if citymodel_xml:
            cm["xml"] = True
        ctx = dataclasses.replace(ctx, config={**ctx.config, "citymodel": cm})
    if season is not None:
        ctx = _season_context(ctx, season)
    ctx = _licence_gate(ctx, accept_licence or [])
    results = default_pipeline().run(ctx, until=until)
    for name, r in results.items():
        state = "up to date" if r.skipped else "built"
        _echo(f"{name:<10} {r.fp16}  {state}  {_home(r.dir)}")
    if "tiles" not in results:
        return
    try:
        product, report = publish(
            ctx, results, output, wall_seconds=time.monotonic() - t0, validate=validate
        )
    except PublishError as exc:
        _echo(f"publish blocked: {exc}", err=True)
        raise typer.Exit(1) from exc
    _echo(f"published {_home(product)} (QA {report['status']}); latest.json updated")


@app.command("analyze-context")
def analyze_context(
    aoi: AoiOpt,
    profile: Annotated[
        Path | None, typer.Option(help="Source profile (its aoi_id selects the lock).")
    ] = None,
    aoi_id: AoiIdOpt = None,
    lock: Annotated[Path | None, typer.Option(help="Source lock (default: the AOI's).")] = None,
    output: Annotated[
        Path | None,
        typer.Option(
            help="Where to copy the outputs (default: $THREEDGEO_DATA_DIR/context/<aoi>)."
        ),
    ] = None,
    workers: Annotated[int | None, typer.Option(help="Parallel workers.")] = None,
) -> None:
    """Context layer (Phase 2 plan B1, ADR 0055): cells and street blocks with metrics,
    a context-label mixture and a confidence. Analysis only: no product, no style change."""
    import shutil

    from three_dgeo_tiles.config import data_dir
    from three_dgeo_tiles.context.stage import context_pipeline
    from three_dgeo_tiles.pipeline.build import build_context

    prof = None
    if profile is not None:
        prof = _read_profile(profile)
    ctx = build_context(
        aoi,
        lock,
        None,
        workers=workers,
        aoi_id=_slug(aoi_id) if aoi_id else (prof.aoi_id if prof is not None else None),
        overrides=prof.pipeline if prof is not None else None,
    )
    res = context_pipeline().run(ctx)["context"]
    dest = (output or data_dir() / "context" / ctx.lock.aoi_id) / res.fp16
    dest.mkdir(parents=True, exist_ok=True)
    for p in sorted(res.dir.iterdir()):
        if p.is_file() and p.name.startswith("context_"):
            shutil.copyfile(p, dest / p.name)
    _echo(f"context {res.fp16}: {res.outputs['cells']} cells, {res.outputs['blocks']} blocks")
    _echo(f"written {_home(dest)}")


def _season_context(ctx: Any, mode: str) -> Any:
    """The build context for ``--season`` (ADR 0103)."""
    import dataclasses

    from three_dgeo_tiles.pipeline.runner import style_of
    from three_dgeo_tiles.vegetation import slider

    if mode not in slider.MODES:
        raise typer.BadParameter(f"one of {', '.join(slider.MODES)}", param_hint="--season")
    centre = ctx.aoi.crs84.centroid
    try:
        config, how = slider.slider_config(ctx.config, float(centre.y), float(centre.x))
    except slider.SeasonSetupError as exc:
        raise typer.BadParameter(str(exc), param_hint="--season") from exc
    source = (config["vegetation"].get("phenology") or {}).get("source", "latitude only")
    _echo(f"season    time slider; site temperatures: {how} ({source})")
    return dataclasses.replace(ctx, config=config, style=slider.slider_style(style_of(ctx)))


def _build_request(request: Path, job_dir: Path | None, workers: int | None) -> None:
    import shutil

    from three_dgeo_tiles.api.store import execute_dir
    from three_dgeo_tiles.jobs import MAX_REQUEST_BYTES, BuildRequest

    if job_dir is None:
        raise typer.BadParameter("--request needs --job-dir")
    if request.stat().st_size > MAX_REQUEST_BYTES:
        raise typer.BadParameter(f"request over {MAX_REQUEST_BYTES} bytes")
    req = BuildRequest.model_validate_json(request.read_text(encoding="utf-8"))
    job_dir.mkdir(parents=True, exist_ok=True)
    target = job_dir / "request.json"
    if request.resolve() != target.resolve():
        shutil.copyfile(request, target)
    state = execute_dir(job_dir, workers=workers)
    _echo(f"job {req.aoi_id}: {state}")
    if state == "succeeded":
        _echo((job_dir / "result.json").read_text(encoding="utf-8"))
        return
    raise typer.Exit(3 if state == "cancelled" else 1)


@app.command("style-calibrate")
def style_calibrate(
    aoi: AoiOpt,
    lock: Annotated[
        Path | None,
        typer.Option("--lock", help="Source lock (default: the --aoi-id's)."),
    ] = None,
    aoi_id: AoiIdOpt = None,
    config: Annotated[Path | None, typer.Option("--config", help="Pipeline config.")] = None,
    base: Annotated[
        Path | None, typer.Option("--base", help="Base profile (default styles/default.json).")
    ] = None,
    profile_id: Annotated[str, typer.Option("--id", help="New profile ID.")] = "canterbury",
    version: Annotated[str, typer.Option("--version", help="New profile version.")] = "0.1.0",
    scope: Annotated[
        str, typer.Option("--scope", help="Comma-separated ISO 3166 codes (advisory).")
    ] = "NZ,NZ-CAN",
    description: Annotated[str, typer.Option("--description")] = (
        "Provisional Canterbury profile: colours measured from open LINZ imagery and LiDAR "
        "over the Kaiapoi AOI (ADR 0027). Facades and tree forms are the default's."
    ),
    out: Annotated[Path, typer.Option("--out", help="Profile JSON to write.")] = Path(
        "styles/canterbury.json"
    ),
    report: Annotated[
        Path | None, typer.Option("--report", help="Scoring report JSON (held-out ΔE).")
    ] = None,
    sheet: Annotated[
        Path | None, typer.Option("--sheet", help="Evidence contact sheet (JPEG).")
    ] = None,
    per_stratum: Annotated[int, typer.Option(help="Features sampled per stratum.")] = 600,
) -> None:
    """Calibrate a regional style profile from the built inputs of an AOI (design §10.3).

    Runs the pipeline up to vegetation (reusing up-to-date stages), measures colours
    from the orthophoto, and writes a provisional profile with an evidence block."""
    import json

    import geopandas as gpd

    from three_dgeo_tiles.layout import apply_street_widths, street_widths
    from three_dgeo_tiles.pipeline.build import build_context, default_pipeline
    from three_dgeo_tiles.style import load_style
    from three_dgeo_tiles.stylecal import Rasters, calibrate, collect, lock_sources
    from three_dgeo_tiles.stylecal.sheet import contact_sheet

    ctx = build_context(
        aoi, lock, config, style_path=base, aoi_id=_slug(aoi_id) if aoi_id else None
    )
    base_style = load_style(base)
    res = default_pipeline().run(ctx, until="vegetation")
    prep, feat, veg = res["prepare"].dir, res["features"].dir, res["vegetation"].dir
    rasters = Rasters.open(prep / "ortho.tif", prep / "dsm_1m.tif", prep / "dem_1m.tif")
    try:
        road = base_style.section("road")
        samples = collect(
            rasters,
            buildings=gpd.read_parquet(feat / "buildings.parquet"),
            roads=apply_street_widths(
                gpd.read_parquet(feat / "transport.parquet"), street_widths(res["terrain"])
            ),
            road_widths=road["width_by_class"],
            default_width=float(road["default_width_m"]),
            trees=gpd.read_parquet(veg / "_companion.parquet"),
            water=gpd.read_parquet(feat / "water.parquet"),
            per_stratum=per_stratum,
            units=_context_units(res.get("context")),
        )
        lock_doc = json.loads(ctx.lock.model_dump_json())
        roles = ("imagery", "dsm", "dem", "buildings", "transport", "water")
        doc, rep = calibrate(
            base_style.doc,
            samples,
            profile_id=profile_id,
            version=version,
            scope=[c.strip() for c in scope.split(",") if c.strip()],
            description=description,
            sources=lock_sources(lock_doc, roles),
            aoi_id=ctx.lock.aoi_id,
        )
        if sheet is not None:
            palettes = {
                "roof": [p["colour"] for p in doc["building"]["roof_fallback_palette"]],
                "tree": [p["colour"] for p in doc["tree"]["crown_palette"]],
                "road": sorted({v["colour"] for v in doc["road"]["surface_by_class"].values()}),
                "water": [doc["water"]["colour"]],
            }
            n = contact_sheet(rasters, samples, palettes, sheet)
            _echo(f"{_home(sheet)}: {n} held-out crops")
    finally:
        rasters.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    load_style(out)  # the written profile must validate
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(rep, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _echo(f"{_home(out)}: {len(samples.items)} features measured")


@app.command("evaluate-structure")
def evaluate_structure(
    product: Annotated[Path, typer.Argument(help="Product dir, or build/<aoi_id>.")],
    report: Annotated[Path, typer.Option("--report", help="Report JSON to write.")],
    context_dir: Annotated[
        Path | None,
        typer.Option(
            "--context-dir",
            help="Context stage dir (context_cells/blocks.parquet) for street-block holdouts;"
            " without it, 250 m grid blocks.",
        ),
    ] = None,
) -> None:
    """Structural distributions by context against held-out evidence (plan E2, ADR 0084).

    Reads the product's companion layer and, per observed attribute and context, compares a
    context-conditioned and a generic distribution with held-out blocks."""
    import json

    import geopandas as gpd

    from three_dgeo_tiles.stylecal.structure import evaluate

    prod = resolve_product(product)
    comp = gpd.read_parquet(prod / "metadata" / "features.parquet")
    units: list[Any] = []
    if context_dir is not None:
        for kind in ("cells", "blocks"):
            f = context_dir / f"context_{kind}.parquet"
            if f.is_file():
                units.append(gpd.read_parquet(f, columns=["unit_id", "label", "geometry"]))
    rep = evaluate(comp, units)
    rep["product"] = prod.name
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(rep, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    for name, att in rep["attributes"].items():
        verdicts = {c: e.get("verdict", e.get("note", "")) for c, e in att["contexts"].items()}
        _echo(f"{name}: {verdicts}")
    _echo(f"{_home(report)}: written")


def _context_units(res: Any) -> list[Any]:
    """The context stage's cells and blocks (coarsest first) for the calibrator's block
    split, or none when the stage has no outputs (ADR 0083)."""
    import geopandas as gpd

    out: list[Any] = []
    for key in ("cells", "blocks"):
        name = (getattr(res, "outputs", None) or {}).get(key)
        if name and (res.dir / str(name)).is_file():
            out.append(
                gpd.read_parquet(res.dir / str(name), columns=["unit_id", "label", "geometry"])
            )
    return out


def _home(p: Path) -> str:
    """A path with $HOME written as ``~``, safe to paste."""
    s = str(p)
    home = str(Path.home())
    return "~" + s[len(home) :] if s.startswith(home) else s


def resolve_product(path: Path) -> Path:
    """A product dir, or a ``build/<aoi_id>`` dir holding ``latest.json``."""
    import json

    if (path / "tileset.json").is_file():
        return path
    latest = path / "latest.json"
    if latest.is_file():
        name: str = json.loads(latest.read_text(encoding="utf-8"))["product"]
        return path / name
    raise typer.BadParameter(f"{path} is neither a product dir nor has latest.json")


@app.command()
def serve(
    product: Annotated[
        Path, typer.Argument(help="Product dir, or build/<aoi_id> (follows latest.json).")
    ],
    port: Annotated[int, typer.Option(help="TCP port.")] = 8080,
    host: Annotated[
        str, typer.Option(help="Bind address (localhost only by default).")
    ] = "127.0.0.1",
    viewer: Annotated[
        Path | None, typer.Option(help="Viewer dir (default: <repo>/viewer).")
    ] = None,
) -> None:
    """Serve a product and the CesiumJS viewer at http://<host>:<port>/."""
    from three_dgeo_tiles.serve import make_server

    product_dir = resolve_product(product)
    root = repo_root()
    viewer_dir = viewer or (root / "viewer" if root else None)
    if viewer_dir is None:
        raise typer.BadParameter("--viewer is required outside a checkout")
    server = make_server(product_dir, viewer_dir, host, port)
    _echo(f"Serving {product_dir} at http://{host}:{port}/ (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


@app.command()
def api(
    port: Annotated[int, typer.Option(help="TCP port.")] = 8000,
    host: Annotated[
        str, typer.Option(help="Bind address (localhost only by default).")
    ] = "127.0.0.1",
    workers: Annotated[
        int | None, typer.Option(help="Pipeline workers inside a job (jobs run one at a time).")
    ] = None,
) -> None:
    """Run the standalone service API (M11, ADR 0050); needs $THREEDGEO_API_TOKEN."""
    import uvicorn

    from three_dgeo_tiles.api.app import Settings, create_app

    try:
        settings = Settings.from_env()
    except RuntimeError as exc:
        raise typer.BadParameter(str(exc)) from exc
    settings.workers = workers
    _echo(f"3DGeo-Tiles API at http://{host}:{port}/api/v1 (jobs: {_home(settings.jobs)})")
    uvicorn.run(create_app(settings), host=host, port=port, log_level="warning")


@app.command()
def skeleton(
    aoi: Annotated[Path, typer.Option(help="AOI GeoJSON (CRS84 polygon).")] = Path("aoi.geojson"),
    output: Annotated[
        Path, typer.Option(help="Output root (never the real product root, build/).")
    ] = Path("build/skeleton"),
) -> None:
    """Build the M2 synthetic walking-skeleton product (20 boxes in the AOI; NZ only).

    It refuses an output root whose AOI dir already holds a real product, so it can
    never repoint that product's ``latest.json``.
    """
    from three_dgeo_tiles import crs
    from three_dgeo_tiles.synthetic import SkeletonError, build_skeleton

    crs.set_region("nz")  # the skeleton is built in NZTM2000 (plan M2)

    try:
        _echo(_home(build_skeleton(aoi, output)))
    except SkeletonError as exc:
        _echo(str(exc), err=True)
        raise typer.Exit(1) from exc


@app.command()
def qa(
    product: Annotated[
        Path, typer.Argument(help="Product dir, or build/<aoi_id> (follows latest.json).")
    ],
    aoi: Annotated[
        Path | None, typer.Option(help="AOI GeoJSON for the terrain area check.")
    ] = None,
    validate: Annotated[bool, typer.Option(help="Re-run the 3D Tiles validator.")] = False,
) -> None:
    """(Re)write qa/qa-report.json and qa/qa-report.md for a published product."""
    import json

    from three_dgeo_tiles.aoi import load_aoi
    from three_dgeo_tiles.publish import run_validation
    from three_dgeo_tiles.qa import build_report, write_report

    product_dir = resolve_product(product)
    manifest = json.loads((product_dir / "manifest.json").read_text(encoding="utf-8"))
    aoi_nztm = None
    if aoi is not None and aoi.is_file():
        from three_dgeo_tiles import crs

        lock_file = product_dir / "source_lock.json"
        region = json.loads(lock_file.read_text()).get("region") if lock_file.is_file() else None
        crs.set_region(region or crs.LEGACY_LOCK_REGION)  # the product's own region
        a = load_aoi(aoi, manifest["aoi_id"])
        if a.sha256 == manifest["aoi_sha256"]:
            aoi_nztm = a.nztm
        else:
            _echo("warning: AOI does not match the product; area check skipped", err=True)
    if validate:
        run_validation(product_dir)
    report = build_report(product_dir, aoi_nztm=aoi_nztm)
    previous = product_dir / "qa" / "qa-report.json"
    if previous.is_file():  # keep the build-time runtime numbers
        old = json.loads(previous.read_text(encoding="utf-8"))
        report["runtime"]["build_wall_seconds"] = old["runtime"].get("build_wall_seconds")
    report["product"]["product_fp16"] = product_dir.name
    _json, md = write_report(product_dir, report)
    _echo(f"{_home(md)}: {report['status']}")
    raise typer.Exit(1 if report["blockers"] else 0)


@app.command()
def validate(
    path: Annotated[Path, typer.Argument(help="tileset.json, or a single GLB with --content.")],
    content: Annotated[
        bool, typer.Option("--content", help="Validate one tile content file.")
    ] = False,
    report: Annotated[
        Path | None, typer.Option("--report", help="Keep the JSON report at this path.")
    ] = None,
) -> None:
    """Run the CesiumGS 3d-tiles-validator; exit 1 unless it reports 0 errors.

    The validator itself exits 0 even when it finds errors (verified with 0.6.1),
    so the result is read from its JSON report.
    """
    try:
        result = run_validator(path, content=content, report=report)
    except FileNotFoundError as exc:
        _echo(str(exc), err=True)
        raise typer.Exit(1) from exc
    _echo(
        f"{path}: {result['numErrors']} errors, {result['numWarnings']} warnings, "
        f"{result['numInfos']} infos"
    )
    raise typer.Exit(1 if result["numErrors"] else 0)


@app.command("fetch-geoid")
def fetch_geoid_cmd(
    region: Annotated[
        str,
        typer.Option(
            "--region", help="Region whose grid to fetch (config/regions: nz, ch, lu, ...)."
        ),
    ],
) -> None:
    """Download a region's geoid grid into the data dir (network; run once per region)."""
    path = doctor.fetch_geoid(region_id=region)
    _echo(f"geoid grid: {path}")


@app.command("fetch-library")
def fetch_library_cmd() -> None:
    """Download the plant library's models and textures into the data dir (network; run
    once per library release). Builds with detailed trees or the season slider read it."""
    from three_dgeo_tiles.config import data_dir
    from three_dgeo_tiles.sources.http import HttpClient, SourceHTTPError
    from three_dgeo_tiles.vegetation import flora

    def progress(done: int, total: int) -> None:
        if done % 100 == 0 or done == total:
            _echo(f"{done} of {total} files")

    try:
        lock = flora.read_lock()
        with HttpClient() as http:
            where, n = flora.fetch(data_dir(), lock, http, progress)
    except (flora.LibraryError, SourceHTTPError) as exc:
        _echo(f"{exc}\nRun the command again: it carries on where it stopped.", err=True)
        raise typer.Exit(1) from exc
    got = f"{n} files downloaded" if n else "already here"
    _echo(f"plant library {lock['release']}: {got}, every file checked: {tilde(str(where))}")


@app.command("species-priors")
def species_priors_cmd(
    aoi: AoiOpt,
    out: Annotated[Path, typer.Option("--out", help="Species-area GeoJSON to write.")],
    layer: Annotated[
        str, typer.Option("--layer", help="inventory (open city inventories) or gbif.")
    ] = "inventory",
    city: Annotated[
        str | None, typer.Option("--city", help="A city by slug or name (default: the nearest).")
    ] = None,
    max_km: Annotated[
        float, typer.Option("--max-km", help="Furthest city to use, from the AOI centre.")
    ] = 50.0,
) -> None:
    """Write species priors for an AOI: the nearest city's genus and species mix, as a
    species-area file for ``vegetation.species_areas`` (ADR 0113)."""
    import json

    import shapely
    from shapely.geometry import mapping, shape

    from three_dgeo_tiles.vegetation import priors

    root = repo_root()
    if root is None:
        raise typer.BadParameter("run inside the repository (the tables are in docs/)")
    doc = json.loads(aoi.read_text(encoding="utf-8"))
    geom = shapely.union_all([shape(f.get("geometry", f)) for f in doc.get("features") or [doc]])
    try:
        lay = priors.load(root / "docs" / "reference" / "species-priors", layer)
        areas, summary = priors.species_areas(
            lay, mapping(geom), (geom.centroid.x, geom.centroid.y), _known_taxon(),
            city=city, max_km=max_km,
        )  # fmt: skip
    except priors.PriorsError as exc:
        _echo(f"species-priors: {exc}", err=True)
        raise typer.Exit(1) from None
    out.write_text(json.dumps(areas, indent=1) + "\n", encoding="utf-8")
    snippet = {
        "vegetation": {
            "species_areas": {
                "path": tilde(str(out.expanduser().resolve())),
                "licence": summary["licence"],
                "attribution": summary["attribution"],
                "title": f"Species priors ({summary['layer']}), {summary['city']}",
            }
        }
    }
    top = ", ".join(f"{k} {v:.0%}" for k, v in summary["top"])
    _echo(
        f"{summary['city']}, {summary['country']} ({summary['distance_km']} km, "
        f"{summary['layer']}): {summary['taxa']} taxa; {summary['left_out_share']:.0%} of "
        f"trees are of genera the taxa table does not know.\nTop: {top}\n"
        f"Wrote {tilde(str(out))}. Add to your config:\n\n" + json.dumps(snippet, indent=1)
    )


def _known_taxon() -> Any:
    from three_dgeo_tiles.vegetation import taxa
    from three_dgeo_tiles.vegetation.stage import TREE_MODELS

    table = taxa.load_table()
    idx = taxa.model_index(TREE_MODELS)
    shapes = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}
    groups = taxa.size_groups(TREE_MODELS)

    def known(name: str) -> bool:
        try:
            taxa.weighted({name: 1}, table, idx, shapes, groups)
        except ValueError:
            return False
        return True

    return known


@app.command("doctor")
def doctor_cmd(
    as_json: Annotated[bool, typer.Option("--json", help="Machine-readable output.")] = False,
    skip: Annotated[
        list[str] | None, typer.Option("--skip", help="Skip a check by name (repeatable).")
    ] = None,
) -> None:
    """Check the environment: GDAL, PDAL, PROJ + geoid grid, Node tools, roofer, Docker."""
    try:
        results = doctor.run_checks(set(skip or []))
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--skip") from exc
    if as_json:
        _echo(doctor.as_json(results))
    else:
        width = max(len(r.name) for r in results)
        for r in results:
            _echo(f"[{r.status.value.upper():7}] {r.name:<{width}}  {r.detail}")
        n_fail = sum(r.status is doctor.Status.FAIL for r in results)
        n_pend = sum(r.status is doctor.Status.PENDING for r in results)
        _echo(f"\n{len(results)} checks: {n_fail} failed, {n_pend} pending (later milestone).")
    raise typer.Exit(1 if doctor.failed(results) else 0)


if __name__ == "__main__":  # pragma: no cover
    app()
