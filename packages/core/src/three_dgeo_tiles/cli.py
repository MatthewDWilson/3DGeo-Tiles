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
ProfileOpt = Annotated[Path, typer.Option("--profile", help="Source profile YAML.")]
OutOpt = Annotated[
    Path | None,
    typer.Option("--out", help="Output dir (default $THREEDGEO_DATA_DIR/work/<aoi_id>/resolve)."),
]
DEFAULT_AOI = Path("aoi.geojson")
DEFAULT_PROFILE = Path("config/sources/profiles/nz-poc.yml")


def _context(aoi_path: Path, profile_path: Path) -> tuple[Any, Any, Any]:
    from three_dgeo_tiles.aoi import load_aoi
    from three_dgeo_tiles.config import data_dir
    from three_dgeo_tiles.sources.base import Context
    from three_dgeo_tiles.sources.config import resolve_profile
    from three_dgeo_tiles.sources.http import HttpClient

    profile, descs = resolve_profile(profile_path)
    aoi = load_aoi(aoi_path, profile.aoi_id)
    ctx = Context(aoi, profile.halo_m, data_dir() / "sources", HttpClient())
    return profile, descs, ctx


def _out_dir(out: Path | None, aoi_id: str) -> Path:
    from three_dgeo_tiles.config import data_dir

    return out or data_dir() / "work" / aoi_id / "resolve"


@sources_app.command("check")
def sources_check(aoi: AoiOpt = DEFAULT_AOI, profile: ProfileOpt = DEFAULT_PROFILE) -> None:
    """Resolve every source and print its coverage of the AOI (writes nothing)."""
    from three_dgeo_tiles.sources.registry import coverage_markdown, resolve_sources

    prof, descs, ctx = _context(aoi, profile)
    with ctx.http:
        result = resolve_sources(prof, descs, ctx)
    _echo(coverage_markdown(result))


@sources_app.command("resolve")
def sources_resolve(
    aoi: AoiOpt = DEFAULT_AOI, profile: ProfileOpt = DEFAULT_PROFILE, out: OutOpt = None
) -> None:
    """Resolve sources to concrete versions; write source_lock.json and coverage.md."""
    from three_dgeo_tiles.sources.registry import resolve_sources, write_outputs

    prof, descs, ctx = _context(aoi, profile)
    with ctx.http:
        result = resolve_sources(prof, descs, ctx)
    lock_path, cov = write_outputs(result, _out_dir(out, prof.aoi_id))
    _echo(f"{lock_path}\n{cov}")


@app.command()
def acquire(
    aoi: AoiOpt = DEFAULT_AOI,
    profile: ProfileOpt = DEFAULT_PROFILE,
    lock: Annotated[
        Path | None, typer.Option("--lock", help="Use this lock only; never re-resolve.")
    ] = None,
    out: OutOpt = None,
) -> None:
    """Download and verify source data for an AOI into the raw cache.

    Without --lock: resolve, download, then write source_lock.json and coverage.md.
    With --lock: fetch only what is missing from the cache, verifying every checksum.
    """
    from three_dgeo_tiles.sources.lock import SourceLock
    from three_dgeo_tiles.sources.registry import (
        ResolveResult,
        acquire_sources,
        resolve_sources,
        write_outputs,
    )

    prof, descs, ctx = _context(aoi, profile)
    by_id = {d.id: d for d in descs}
    with ctx.http:
        if lock is not None:
            locked = SourceLock.read(lock)
            done = acquire_sources(locked, by_id, ctx)
            if done.dumps() != locked.dumps():
                _echo("warning: the lock was incomplete; checksums were filled in", err=True)
            _echo(f"acquire --lock: {len(ctx.downloads)} downloads")
            return
        result = resolve_sources(prof, descs, ctx)
        result = ResolveResult(acquire_sources(result.lock, by_id, ctx), result.skipped)
    lock_path, cov = write_outputs(result, _out_dir(out, prof.aoi_id))
    _echo(f"{lock_path}\n{cov}\n{len(ctx.downloads)} downloads")


@app.command()
def build(
    aoi: AoiOpt = DEFAULT_AOI,
    profile: Annotated[
        Path | None,
        typer.Option("--profile", help="Source profile; must match the one the lock records."),
    ] = None,
    lock: Annotated[
        Path | None,
        typer.Option(
            "--lock", help="Source lock (default: work/<aoi_id>/resolve/source_lock.json)."
        ),
    ] = None,
    style: Annotated[
        Path | None, typer.Option("--style", help="Style profile (default styles/default.json).")
    ] = None,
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
                "Stop after this stage (prepare, features, terrain, buildings, transport, "
                "water, vegetation, tiles); nothing is published."
            ),
        ),
    ] = None,
    gpkg: Annotated[
        bool, typer.Option("--gpkg", help="Also write metadata/features.gpkg.")
    ] = False,
    validate: Annotated[
        bool, typer.Option(help="Run the 3D Tiles validator before publishing.")
    ] = True,
    workers: Annotated[
        int | None, typer.Option(help="Parallel workers (not fingerprinted).")
    ] = None,
) -> None:
    """Run the pipeline from a source lock, then QA and publish (latest.json)."""
    import dataclasses
    import time

    from three_dgeo_tiles.pipeline.build import build_context, default_pipeline
    from three_dgeo_tiles.publish import PublishError, publish

    t0 = time.monotonic()
    ctx = build_context(aoi, lock, config, workers=workers, style_path=style)
    if profile is not None:
        from three_dgeo_tiles.sources.config import Profile, _read_yaml

        prof = Profile.model_validate(_read_yaml(profile))
        if prof.id != ctx.lock.profile:
            raise typer.BadParameter(
                f"--profile {prof.id!r} does not match the lock's profile {ctx.lock.profile!r}"
            )
    if gpkg:
        tiles_cfg = {**ctx.config.get("tiles", {}), "gpkg": True}
        ctx = dataclasses.replace(ctx, config={**ctx.config, "tiles": tiles_cfg})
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
def skeleton(
    aoi: Annotated[Path, typer.Option(help="AOI GeoJSON (CRS84 polygon).")] = Path("aoi.geojson"),
    output: Annotated[Path, typer.Option(help="Output root.")] = Path("build"),
) -> None:
    """Build the M2 synthetic walking-skeleton product (20 boxes in the AOI)."""
    from three_dgeo_tiles.synthetic import build_skeleton

    _echo(str(build_skeleton(aoi, output)))


@app.command()
def qa(
    product: Annotated[
        Path, typer.Argument(help="Product dir, or build/<aoi_id> (follows latest.json).")
    ],
    aoi: Annotated[
        Path | None, typer.Option(help="AOI GeoJSON for the terrain area check.")
    ] = DEFAULT_AOI,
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
def fetch_geoid_cmd() -> None:
    """Download the NZGeoid2016 grid into the data dir (network; run once)."""
    path = doctor.fetch_geoid()
    _echo(f"geoid grid: {path}")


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
