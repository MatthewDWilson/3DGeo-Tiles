# SPDX-License-Identifier: AGPL-3.0-or-later
"""The city-model QA tools (ADR 0054): val3dity, cjval and citygml-tools.

All three are separate programs (val3dity GPL-3.0, cjval MIT, citygml-tools
Apache-2.0), pinned and installed by ``scripts/install_citymodel_tools.sh`` into
``tools/bin/``, and run as subprocesses. ``THREEDGEO_VAL3DITY``, ``THREEDGEO_CJVAL`` and
``THREEDGEO_CITYGML_TOOLS`` override where they are found.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from three_dgeo_tiles.config import repo_root

#: Pinned versions (scripts/install_citymodel_tools.sh); a different one fails doctor.
PINNED = {"val3dity": "2.7.0", "cjval": "0.10.0", "citygml-tools": "2.5.0"}
ENV = {
    "val3dity": "THREEDGEO_VAL3DITY",
    "cjval": "THREEDGEO_CJVAL",
    "citygml-tools": "THREEDGEO_CITYGML_TOOLS",
}


class ToolError(RuntimeError):
    pass


def find(tool: str) -> Path | None:
    """The tool's executable: the environment override, ``tools/bin``, then ``PATH``."""
    env = os.environ.get(ENV[tool])
    if env:
        return Path(env) if Path(env).is_file() else None
    root = repo_root()
    if root is not None and (root / "tools" / "bin" / tool).is_file():
        return root / "tools" / "bin" / tool
    found = shutil.which(tool)
    return Path(found) if found else None


def version(tool: str) -> str | None:
    """The tool's reported version (``None`` when it is not installed)."""
    exe = find(tool)
    if exe is None:
        return None
    try:
        out = subprocess.run(
            [str(exe), "--version"], capture_output=True, text=True, timeout=120, check=False
        )
    except OSError:
        return None
    text = (out.stdout + out.stderr).strip().splitlines()
    for line in text:
        for word in line.replace(",", " ").split():
            w = word.lstrip("v")
            if w[:1].isdigit() and w.count(".") >= 1:
                return w
    return text[0] if text else None


def _run(args: list[str], log: Path | None = None, timeout: int = 7200) -> str:
    out = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    text = out.stdout + out.stderr
    if log is not None:
        log.write_text(text, encoding="utf-8")
    if out.returncode != 0:
        raise ToolError(f"{Path(args[0]).name} exited {out.returncode}: {text[-400:]}")
    return text


def val3dity(path: Path, report: Path) -> dict[str, Any]:
    """Run val3dity on a CityJSON file; return its JSON report."""
    exe = find("val3dity")
    if exe is None:
        raise ToolError("val3dity is not installed: run scripts/install_citymodel_tools.sh")
    _run([str(exe), "-r", str(report), str(path)])
    doc: dict[str, Any] = json.loads(report.read_text(encoding="utf-8"))
    return doc


def errors_by_geometry(report: dict[str, Any]) -> dict[str, dict[int, list[int]]]:
    """feature ID -> geometry index -> sorted val3dity error codes."""
    out: dict[str, dict[int, set[int]]] = {}
    for f in report.get("features") or []:
        for e in f.get("errors") or []:
            parts = dict(p.split("=", 1) for p in str(e.get("id", "")).split("|") if "=" in p)
            g = int(parts.get("geom", -1))
            out.setdefault(str(f["id"]), {}).setdefault(g, set()).add(int(e["code"]))
    return {k: {g: sorted(c) for g, c in v.items()} for k, v in out.items()}


def cjval(path: Path, extension: Path) -> dict[str, Any]:
    """Validate a CityJSON file with cjval against the local copy of the extension
    schema (``-e``: no network); return its JSON report."""
    exe = find("cjval")
    if exe is None:
        raise ToolError("cjval is not installed: run scripts/install_citymodel_tools.sh")
    out = subprocess.run(
        [str(exe), "-r", "-e", str(extension), str(path)],
        capture_output=True,
        text=True,
        timeout=3600,
        check=False,
    )
    try:
        doc: dict[str, Any] = json.loads(out.stdout)
    except json.JSONDecodeError as e:
        raise ToolError(f"cjval gave no report (exit {out.returncode}): {out.stderr[-400:]}") from e
    doc.pop("timestamp", None)  # no wall-clock values in stage outputs
    return doc


def to_citygml(path: Path, crs_name: str, log: Path) -> Path:
    """Convert a CityJSON file (NCName object keys) to CityGML 3.0 beside it."""
    exe = find("citygml-tools")
    if exe is None:
        raise ToolError("citygml-tools is not installed: run scripts/install_citymodel_tools.sh")
    _run([str(exe), "from-cityjson", "-v", "3.0", "--crs-name", crs_name, str(path)], log)
    gml = path.with_suffix(".gml")
    if not gml.is_file():
        raise ToolError(f"citygml-tools wrote no {gml.name}")
    return gml


def validate_citygml(path: Path, log: Path) -> bool:
    """citygml-tools ``validate``: True when the file is schema-valid."""
    exe = find("citygml-tools")
    if exe is None:
        raise ToolError("citygml-tools is not installed: run scripts/install_citymodel_tools.sh")
    try:
        text = _run([str(exe), "validate", str(path)], log)
    except ToolError:
        return False
    return "All files are valid" in text
