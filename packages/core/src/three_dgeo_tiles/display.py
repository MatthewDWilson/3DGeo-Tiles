# SPDX-License-Identifier: AGPL-3.0-or-later
"""Make text safe to paste: home-directory paths are shown as ``~`` (CLAUDE.md).

The home directory's absolute path contains the local user name, which must not
reach GitHub. Everything the CLI prints and every log line passes through
:func:`tilde`.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=8)
def _pattern(homes: tuple[str, ...]) -> re.Pattern[str] | None:
    alts = sorted({h.rstrip("/") for h in homes if h and h.rstrip("/")}, key=len, reverse=True)
    if not alts:
        return None
    # Match the home dir only as a whole path component: not /home/ab inside /home/abc.
    return re.compile("(?:" + "|".join(re.escape(h) for h in alts) + r")(?![\w.@-])")


def _homes() -> tuple[str, ...]:
    homes = {os.environ.get("HOME", ""), str(Path.home())}
    homes |= {os.path.realpath(h) for h in homes if h}
    homes.discard("/")
    return tuple(sorted(h for h in homes if h))


def tilde(text: str, homes: tuple[str, ...] | None = None) -> str:
    """Replace the home directory in ``text`` with ``~``."""
    pattern = _pattern(homes if homes is not None else _homes())
    return text if pattern is None else pattern.sub("~", text)
