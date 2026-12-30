# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write ``docs/reference/defaults.md``: every setting in ``config/pipeline.yml`` with its
default and the reason the file gives for it (v1.0 plan, V1).

The reason is the comment on the setting's line, or the comment block just above it.
A section's own comment block goes with the section's first setting. ADR and plan
references in the comments are the evidence. ``--check`` exits 1 when the page is out
of date, so a setting can't be added or changed without the page.

    python scripts/defaults_table.py [--check]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "pipeline.yml"
PAGE = ROOT / "docs" / "reference" / "defaults.md"
KEY = re.compile(r"^(?P<ind> *)(?P<key>[A-Za-z0-9_]+):(?P<rest>.*)$")

#: The hand-written part of the page: what it is, and the optional features.
HEAD = ROOT / "scripts" / "defaults_table_head.md"


def _open(value: str) -> int:
    """How many brackets ``value`` leaves open (flow maps and lists over several lines)."""
    return sum(value.count(c) for c in "{[") - sum(value.count(c) for c in "}]")


def rows(lines: list[str]) -> list[tuple[str, str, str]]:
    """(dotted key, default, reason) for every setting, in file order. A section is a
    row with an empty default and its own comment. A value that runs over several lines
    (a flow map or list) is joined into one row."""
    out: list[tuple[str, str, str]] = []
    path: list[tuple[int, str]] = []
    block: list[str] = []
    depth = 0
    for line in lines:
        s = line.strip()
        if depth > 0 and s and not s.startswith("#"):  # the next line of a flow value
            value, _, note = s.partition(" #")
            k, v, r = out[-1]
            out[-1] = (k, f"{v} {value.strip()}", " ".join(x for x in (r, note.strip()) if x))
            depth += _open(value)
            continue
        if s.startswith("#"):
            block.append(s.lstrip("#").strip())
            continue
        if not s:
            block = []
            continue
        m = KEY.match(line)
        if not m:
            raise ValueError(f"not a setting: {line!r}")
        ind, key, rest = len(m["ind"]), m["key"], m["rest"]
        while path and path[-1][0] >= ind:
            path.pop()
        value, _, note = rest.partition(" #")
        value = value.strip()
        reason = " ".join(x for x in (*block, note.strip()) if x)
        block = []
        dotted = ".".join([p for _, p in path] + [key])
        out.append((dotted, value, reason))
        if value == "":
            path.append((ind, key))
        depth = _open(value)
    return out


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def page() -> str:
    body = [
        HEAD.read_text(encoding="utf-8"),
        "## Every setting",
        "",
        "| Setting | Default | Reason and evidence |",
        "|---|---|---|",
    ]
    for key, value, reason in rows(CONFIG.read_text(encoding="utf-8").splitlines()):
        default = f"`{_cell(value)}`" if value else "*(section)*"
        body.append(f"| `{key}` | {default} | {_cell(reason) or '—'} |")
    return "\n".join(body) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Write docs/reference/defaults.md.")
    ap.add_argument("--check", action="store_true", help="exit 1 if the page is out of date")
    a = ap.parse_args()
    text = page()
    if a.check:
        return 0 if PAGE.is_file() and PAGE.read_text(encoding="utf-8") == text else 1
    PAGE.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
