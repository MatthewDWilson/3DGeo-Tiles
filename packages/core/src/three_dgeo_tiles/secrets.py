# SPDX-License-Identifier: AGPL-3.0-or-later
"""Secret handling: presence checks and redaction only.

Values are never returned to callers for display, logged or written anywhere.
Full credential injection arrives with the source adapters (plan M3, §5.7).
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable, Mapping
from pathlib import Path

#: Environment variables that may hold credentials. All are optional (builds
#: must succeed with none of them set).
KNOWN_SECRET_VARS: tuple[str, ...] = (
    "LINZ_DATA_SERVICE_API_KEY",
    "LINZ_BASEMAPS_API_KEY",
    "THREEDGEO_API_TOKEN",
    # NASA Earthdata (GEDI and other LP DAAC / ORNL DAAC downloads; P2-21)
    "EARTHDATA_TOKEN",
)

_SECRET_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)$")
_REDACTED = "***REDACTED***"
_MIN_SECRET_LEN = 6  # never redact trivially short values (avoids mangling text)


def is_set(name: str) -> bool:
    """True when the variable is present and non-empty. Never exposes the value."""
    return bool(os.environ.get(name, "").strip())


def load_dotenv(path: Path, *, override: bool = False) -> list[str]:
    """Load ``KEY=VALUE`` lines from ``path`` into ``os.environ``.

    Returns only the *names* that were loaded. Missing files are ignored.
    Existing environment variables win unless ``override`` is true.
    """
    if not path.is_file():
        return []
    loaded: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip().removeprefix("export ").strip()
        value = value.strip().strip("'\"")
        if not name or not value:
            continue
        if override or not os.environ.get(name):
            os.environ[name] = value
            loaded.append(name)
    return sorted(loaded)


def secret_values(env: Mapping[str, str] | None = None) -> list[str]:
    """Current values of secret-looking variables, longest first (for redaction)."""
    env = os.environ if env is None else env
    names: Iterable[str] = set(KNOWN_SECRET_VARS) | {n for n in env if _SECRET_NAME.search(n)}
    values = {env[n] for n in names if len(env.get(n, "")) >= _MIN_SECRET_LEN}
    return sorted(values, key=len, reverse=True)


def redact(text: str, env: Mapping[str, str] | None = None) -> str:
    """Replace every current secret value in ``text`` with a placeholder."""
    for value in secret_values(env):
        text = text.replace(value, _REDACTED)
    return text
