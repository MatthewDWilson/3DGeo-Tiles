"""``3dgeo-tiles`` command-line interface (Typer).

M1 provides the command skeleton. Commands that later milestones implement exit
with code 2 and name the milestone, so scripts never mistake a stub for success.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from three_dgeo_tiles import __version__, doctor
from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.logging import configure_logging
from three_dgeo_tiles.secrets import load_dotenv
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


def _not_yet(command: str, milestone: str) -> None:
    typer.echo(f"`{command}` is not implemented yet (planned for {milestone}).", err=True)
    raise typer.Exit(NOT_IMPLEMENTED)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"3dgeo-tiles {__version__}")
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


@sources_app.command("check")
def sources_check() -> None:
    """Check that configured sources are reachable and cover the AOI."""
    _not_yet("sources check", "M3")


@sources_app.command("resolve")
def sources_resolve() -> None:
    """Resolve sources to concrete versions and write source_lock.json."""
    _not_yet("sources resolve", "M3")


@app.command()
def acquire() -> None:
    """Download and cache source data for an AOI."""
    _not_yet("acquire", "M3")


@app.command()
def build() -> None:
    """Run the build pipeline for an AOI."""
    _not_yet("build", "M4-M9")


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
    typer.echo(f"Serving {product_dir} at http://{host}:{port}/ (Ctrl-C to stop)")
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

    typer.echo(str(build_skeleton(aoi, output)))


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
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc
    typer.echo(
        f"{path}: {result['numErrors']} errors, {result['numWarnings']} warnings, "
        f"{result['numInfos']} infos"
    )
    raise typer.Exit(1 if result["numErrors"] else 0)


@app.command("fetch-geoid")
def fetch_geoid_cmd() -> None:
    """Download the NZGeoid2016 grid into the data dir (network; run once)."""
    path = doctor.fetch_geoid()
    typer.echo(f"geoid grid: {path}")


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
        typer.echo(doctor.as_json(results))
    else:
        width = max(len(r.name) for r in results)
        for r in results:
            typer.echo(f"[{r.status.value.upper():7}] {r.name:<{width}}  {r.detail}")
        n_fail = sum(r.status is doctor.Status.FAIL for r in results)
        n_pend = sum(r.status is doctor.Status.PENDING for r in results)
        typer.echo(f"\n{len(results)} checks: {n_fail} failed, {n_pend} pending (later milestone).")
    raise typer.Exit(1 if doctor.failed(results) else 0)


if __name__ == "__main__":  # pragma: no cover
    app()
