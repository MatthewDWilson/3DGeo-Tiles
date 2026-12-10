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

NOT_IMPLEMENTED = 2


def _echo(message: object = "", *, err: bool = False) -> None:
    """All CLI output goes through here: secrets redacted, $HOME shown as ``~``."""
    typer.echo(tilde(redact(str(message))), err=err)


def _not_yet(command: str, milestone: str) -> None:
    _echo(f"`{command}` is not implemented yet (planned for {milestone}).", err=True)
    raise typer.Exit(NOT_IMPLEMENTED)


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
    lock: Annotated[
        Path | None,
        typer.Option(
            "--lock", help="Source lock (default: work/<aoi_id>/resolve/source_lock.json)."
        ),
    ] = None,
    config: Annotated[
        Path | None, typer.Option("--config", help="Pipeline config (default config/pipeline.yml).")
    ] = None,
    until: Annotated[
        str | None,
        typer.Option(
            "--until",
            help=(
                "Stop after this stage (prepare, features, terrain, buildings, transport, "
                "water, vegetation, tiles)."
            ),
        ),
    ] = None,
    workers: Annotated[
        int | None, typer.Option(help="Parallel workers (not fingerprinted).")
    ] = None,
) -> None:
    """Run the pipeline stages from a source lock (prepare to tiles)."""
    from three_dgeo_tiles.pipeline.build import build_context, default_pipeline

    ctx = build_context(aoi, lock, config, workers=workers)
    results = default_pipeline().run(ctx, until=until)
    for name, r in results.items():
        state = "up to date" if r.skipped else "built"
        _echo(f"{name:<10} {r.fp16}  {state}  {r.dir}")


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
def qa() -> None:
    """Write the QA report for a product."""
    _not_yet("qa", "M9")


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
