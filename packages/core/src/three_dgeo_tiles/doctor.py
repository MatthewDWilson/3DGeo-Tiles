# SPDX-License-Identifier: AGPL-3.0-or-later
"""Environment checks for ``3dgeo-tiles doctor`` (plan M1).

Each check returns a :class:`CheckResult`. ``FAIL`` makes the command exit
non-zero. ``PENDING`` marks a tool that a *later* milestone installs (roofer,
M6): it is reported but does not fail the run until that milestone flips its
``required`` flag.
"""

from __future__ import annotations

import dataclasses
import enum
import hashlib
import importlib.metadata as md
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

from three_dgeo_tiles import __version__
from three_dgeo_tiles.config import data_dir, proj_grid_dir, repo_root
from three_dgeo_tiles.display import tilde
from three_dgeo_tiles.secrets import KNOWN_SECRET_VARS, is_set

#: Pinned expectations (plan Appendix A, pixi.toml, tools/node/package.json).
MIN_GDAL = (3, 10)
PDAL_SERIES = (2, 10)
NODE_MAJOR = 22
NODE_TOOLS = {"3d-tiles-validator": "0.6.1", "@gltf-transform/cli": "4.5.1"}
#: roofer is required from M6 (plan §6.6, ADR 0016): scripts/install_roofer.sh.
ROOFER_REQUIRED = True
DISK_LIMIT = 0.80  # plan §8.4


class Status(enum.StrEnum):
    OK = "ok"
    WARN = "warn"
    PENDING = "pending"
    FAIL = "fail"


@dataclass
class CheckResult:
    name: str
    status: Status
    detail: str


def _run(cmd: list[str], timeout: float = 30) -> tuple[int, str]:
    # A scratch working directory: some tools (roofer) drop log files into it.
    try:
        with tempfile.TemporaryDirectory(prefix="3dgeo-doctor-") as cwd:
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout, check=False, cwd=cwd
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def _ver(text: str) -> tuple[int, ...]:
    parts: list[int] = []
    for piece in text.strip().lstrip("v").split("."):
        digits = "".join(ch for ch in piece if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def check_python() -> CheckResult:
    v = sys.version_info
    ok = (v.major, v.minor) == (3, 12)
    return CheckResult(
        "python",
        Status.OK if ok else Status.FAIL,
        f"{v.major}.{v.minor}.{v.micro}; three_dgeo_tiles {__version__}",
    )


def check_gdal() -> CheckResult:
    from osgeo import gdal

    version = gdal.__version__
    problems: list[str] = []
    if _ver(version)[:2] < MIN_GDAL:
        problems.append(f"GDAL {version} < {MIN_GDAL}")
    for drv in ("GTiff", "COG", "Parquet", "WEBP", "GPKG", "JPEG"):
        if gdal.GetDriverByName(drv) is None:
            problems.append(f"driver {drv} missing")
    gtiff = gdal.GetDriverByName("GTiff")
    options = (gtiff.GetMetadataItem("DMD_CREATIONOPTIONLIST") or "") if gtiff else ""
    for codec in ("LERC", "WEBP", "JPEG"):
        if codec not in options:
            problems.append(f"GTiff codec {codec} missing")
    detail = f"GDAL {version}; drivers GTiff/COG/Parquet/WEBP/GPKG/JPEG; codecs LERC/WEBP/JPEG"
    return CheckResult(
        "gdal", Status.FAIL if problems else Status.OK, "; ".join(problems) or detail
    )


def check_pdal() -> CheckResult:
    try:
        import pdal
    except ImportError as exc:
        return CheckResult("pdal", Status.FAIL, f"python-pdal import failed: {exc}")
    code, out = _run(["pdal", "--version"])
    lib = ""
    for token in out.split():
        if token[:1].isdigit():
            lib = token
            break
    if code != 0 or _ver(lib)[:2] != PDAL_SERIES:
        return CheckResult("pdal", Status.FAIL, f"pdal CLI {lib or 'not found'} (need 2.10.x)")
    return CheckResult("pdal", Status.OK, f"PDAL {lib}; python-pdal {pdal.__version__}")


def check_proj() -> CheckResult:
    import pyproj

    if pyproj.network.is_network_enabled():  # type: ignore[attr-defined]
        return CheckResult("proj", Status.FAIL, "PROJ network enabled; set PROJ_NETWORK=OFF")
    return CheckResult(
        "proj",
        Status.OK,
        f"PROJ {pyproj.proj_version_str}; pyproj {pyproj.__version__}; network off",
    )


def check_geoid() -> CheckResult:
    """The active region's grid (``$THREEDGEO_REGION``); with none set, every region
    whose grid has been fetched (there is no default region, ADR 0079)."""
    from three_dgeo_tiles import crs

    if os.environ.get(crs.REGION_ENV):
        return _check_region_geoid()
    root = repo_root()
    ids = sorted(p.stem for p in (root / "config" / "regions").glob("*.yml")) if root else ["nz"]
    fetched = [i for i in ids if (proj_grid_dir() / crs.load_region(i).geoid_grid).is_file()]
    if not fetched:
        return CheckResult(
            "geoid",
            Status.FAIL,
            f"no geoid grid in {proj_grid_dir()}; run `pixi run fetch-geoid --region <id>` "
            f"({', '.join(ids)})",
        )
    results = []
    try:
        for i in fetched:
            os.environ[crs.REGION_ENV] = i
            results.append(_check_region_geoid())
    finally:
        os.environ.pop(crs.REGION_ENV, None)
    worst = max(results, key=lambda r: list(Status).index(r.status))
    return CheckResult("geoid", worst.status, " | ".join(r.detail for r in results))


def _check_region_geoid() -> CheckResult:
    from three_dgeo_tiles import crs

    try:
        sep = crs.assert_geoid_available()
    except crs.GeoidGridError as exc:
        return CheckResult("geoid", Status.FAIL, str(exc))
    reg = crs.region()
    detail = f"{reg.geoid_grid} in {proj_grid_dir()}; h-H at the {reg.id} check point = {sep:.3f} m"
    grid = proj_grid_dir() / reg.geoid_grid
    if grid.is_file():
        digest = hashlib.sha256(grid.read_bytes()).hexdigest()
        if digest != reg.geoid_sha256:
            # Warning only (R1, issue #3): the separation check above is the safeguard.
            return CheckResult(
                "geoid",
                Status.WARN,
                f"{detail}; sha256 {digest[:12]}… differs from recorded "
                f"{reg.geoid_sha256[:12]}… (grid republished?)",
            )
    return CheckResult("geoid", Status.OK, detail)


def check_node() -> CheckResult:
    node = shutil.which("node")
    if not node:
        return CheckResult("node", Status.FAIL, "node not on PATH (run inside `pixi run`)")
    _, out = _run([node, "--version"])
    if _ver(out)[:1] != (NODE_MAJOR,):
        return CheckResult("node", Status.FAIL, f"node {out}, need {NODE_MAJOR}.x")
    return CheckResult("node", Status.OK, f"node {out}")


def check_node_tools() -> CheckResult:
    root = repo_root()
    if root is None:
        return CheckResult("node-tools", Status.WARN, "not running from a checkout")
    modules = root / "tools" / "node" / "node_modules"
    found: list[str] = []
    problems: list[str] = []
    for name, want in NODE_TOOLS.items():
        pkg = modules / name / "package.json"
        if not pkg.is_file():
            problems.append(f"{name} not installed")
            continue
        have = json.loads(pkg.read_text(encoding="utf-8")).get("version")
        (found if have == want else problems).append(f"{name}@{have}")
    if problems:
        return CheckResult(
            "node-tools", Status.FAIL, "; ".join(problems) + " (run `pixi run node-install`)"
        )
    return CheckResult("node-tools", Status.OK, ", ".join(found))


#: The pinned roofer release (ADR 0016); kept equal to buildings.roofer.ROOFER_VERSION.
ROOFER_PINNED = "1.1.0-beta.2"


def check_roofer() -> CheckResult:
    root = repo_root()
    candidates: list[str | None] = []
    if root is not None:
        candidates.append(str(root / "tools" / "bin" / "roofer"))
    candidates.append(shutil.which("roofer"))
    for cand in candidates:
        if cand and Path(cand).is_file():
            code, out = _run([cand, "--version"])
            if code == 0:
                first = out.splitlines()[0] if out else ""
                shown = cand
                if ROOFER_PINNED not in first.split():
                    return CheckResult(
                        "roofer", Status.FAIL, f"{shown}: {first} (pinned {ROOFER_PINNED})"
                    )
                return CheckResult("roofer", Status.OK, f"{shown}: {first}")
    status = Status.FAIL if ROOFER_REQUIRED else Status.PENDING
    return CheckResult("roofer", status, "not installed: run scripts/install_roofer.sh")


def check_citymodel_tools() -> CheckResult:
    """The city-model QA tools (ADR 0054): optional, needed only for ``--citymodel``."""
    from three_dgeo_tiles.citymodel import tools

    found, wrong, missing = [], [], []
    for tool, pinned in sorted(tools.PINNED.items()):
        v = tools.version(tool)
        if v is None:
            missing.append(tool)
        elif v != pinned:
            wrong.append(f"{tool} {v} (pinned {pinned})")
        else:
            found.append(f"{tool} {v}")
    if wrong:
        return CheckResult("citymodel-tools", Status.FAIL, "; ".join(wrong))
    if missing:
        return CheckResult(
            "citymodel-tools",
            Status.WARN,
            f"optional, for --citymodel: {', '.join(missing)} not installed"
            " (scripts/install_citymodel_tools.sh)",
        )
    return CheckResult("citymodel-tools", Status.OK, ", ".join(found))


def check_docker() -> CheckResult:
    # Optional: builds don't use Docker; only the EDDIE plugin and 3DCityDB checks do.
    why = "optional, for the EDDIE plugin and 3DCityDB checks"
    if not shutil.which("docker"):
        return CheckResult("docker", Status.WARN, f"{why}: docker CLI not found")
    code, out = _run(["docker", "version", "--format", "{{.Server.Version}}"])
    if code != 0:
        return CheckResult("docker", Status.WARN, f"{why}: daemon not reachable: {out[:200]}")
    return CheckResult("docker", Status.OK, f"Docker Engine {out}")


def check_forbidden_packages() -> CheckResult:
    """C16: the ``triangle`` package must never be installed."""
    present = []
    for name in ("triangle", "gltfpack", "py3dtiles"):
        try:
            md.version(name)
            present.append(name)
        except md.PackageNotFoundError:
            pass
    if present:
        return CheckResult("licence", Status.FAIL, f"forbidden packages installed: {present}")
    return CheckResult("licence", Status.OK, "triangle, py3dtiles, gltfpack absent")


def check_disk() -> CheckResult:
    path = data_dir()
    probe = path if path.exists() else Path.home()
    usage = shutil.disk_usage(probe)
    frac = usage.used / usage.total
    detail = f"{probe}: {frac:.0%} used, {usage.free / 1e9:.0f} GB free"
    return CheckResult("disk", Status.FAIL if frac > DISK_LIMIT else Status.OK, detail)


def check_secrets() -> CheckResult:
    """Optional keys: report presence only (never values). Never fails."""
    names = [n for n in KNOWN_SECRET_VARS if n != "THREEDGEO_API_TOKEN"]  # the API's own
    flags = [f"{name}={'set' if is_set(name) else 'unset'}" for name in names]
    return CheckResult("keys", Status.OK, "optional; " + ", ".join(flags))


#: Check name (as reported) -> check function, in display order.
CHECKS: dict[str, Callable[[], CheckResult]] = {
    "python": check_python,
    "gdal": check_gdal,
    "pdal": check_pdal,
    "proj": check_proj,
    "geoid": check_geoid,
    "node": check_node,
    "node-tools": check_node_tools,
    "docker": check_docker,
    "roofer": check_roofer,
    "citymodel-tools": check_citymodel_tools,
    "licence": check_forbidden_packages,
    "disk": check_disk,
    "keys": check_secrets,
}


def run_checks(skip: set[str] | None = None) -> list[CheckResult]:
    unknown = (skip or set()) - set(CHECKS)
    if unknown:
        raise ValueError(f"unknown checks: {sorted(unknown)}")
    results = []
    for name, check in CHECKS.items():
        if skip and name in skip:
            continue
        try:
            results.append(check())
        except Exception as exc:  # a broken check must not hide the others
            results.append(CheckResult(name, Status.FAIL, f"check crashed: {exc!r}"))
    # Output is meant for pasting into issues: never show the expanded home dir.
    return [dataclasses.replace(r, detail=tilde(r.detail)) for r in results]


def failed(results: list[CheckResult]) -> bool:
    return any(r.status is Status.FAIL for r in results)


def as_json(results: list[CheckResult]) -> str:
    return json.dumps([asdict(r) for r in results], indent=2)


def fetch_geoid(target: Path | None = None, region_id: str | None = None) -> Path:
    """Download a region's geoid grid (default: the active region) with ``projsync``
    (explicit, network)."""
    from three_dgeo_tiles import crs

    grid_file = (crs.load_region(region_id) if region_id else crs.region()).geoid_grid
    target = (target or proj_grid_dir()).expanduser()
    target.mkdir(parents=True, exist_ok=True)
    projsync = shutil.which("projsync")
    if not projsync:
        raise RuntimeError("projsync not found (run inside `pixi run`)")
    subprocess.run(
        [projsync, "--file", grid_file, "--target-dir", str(target), "--quiet"], check=True
    )
    return target / grid_file
