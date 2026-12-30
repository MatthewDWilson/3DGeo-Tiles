# SPDX-License-Identifier: AGPL-3.0-or-later
"""The software that built a product (ADR 0150 part 1): its version and git commit."""

from __future__ import annotations

import functools
import os
import subprocess
from pathlib import Path

from three_dgeo_tiles import __version__

#: Set by a packaged install, where there is no git checkout to ask.
COMMIT_ENV = "THREEDGEO_SOFTWARE_COMMIT"


def software_version() -> str:
    return __version__


@functools.cache
def software_commit() -> str:
    """The full SHA of the checkout this package runs from, with ``+dirty`` when
    tracked files have uncommitted changes; ``$THREEDGEO_SOFTWARE_COMMIT`` when set;
    else ``unknown``."""
    if env := os.environ.get(COMMIT_ENV, "").strip():
        return env
    here = Path(__file__).resolve().parent

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(here), *args],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        ).stdout.strip()

    try:
        sha = git("rev-parse", "HEAD")
        dirty = git("status", "--porcelain", "--untracked-files=no")
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    if len(sha) != 40:
        return "unknown"
    return f"{sha}+dirty" if dirty else sha
