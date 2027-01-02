# SPDX-License-Identifier: AGPL-3.0-or-later
"""Wrapper for the pinned CesiumGS 3d-tiles-validator (plan D14).

The validator CLI exits 0 even when it reports errors (verified with 0.6.1 on
2026-12-09), so callers must read ``numErrors`` from the JSON report.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from three_dgeo_tiles.config import repo_root

VALIDATOR_MAIN = Path("tools/node/node_modules/3d-tiles-validator/build/main.js")


def validator_main() -> Path | None:
    root = repo_root()
    path = root / VALIDATOR_MAIN if root else None
    return path if path is not None and path.is_file() else None


def run_validator(
    path: Path, *, content: bool = False, report: Path | None = None
) -> dict[str, Any]:
    """Validate a tileset (or one tile content file) and return the parsed report."""
    main_js = validator_main()
    node = shutil.which("node")
    if not node or main_js is None:
        raise FileNotFoundError("Validator not installed: run `pixi run node-install`.")
    flag = "--tileContentFile" if content else "--tilesetFile"
    with tempfile.TemporaryDirectory() as tmp:
        out = report or Path(tmp) / "report.json"
        proc = subprocess.run(
            [node, str(main_js), flag, str(path), "--reportFile", str(out)],
            capture_output=True,
            text=True,
            check=False,
        )
        if not out.is_file():
            raise FileNotFoundError(f"Validator wrote no report:\n{proc.stdout}{proc.stderr}")
        result: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))
    return result
