# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the freeze record of the building style library (v1.0 plan, styles lead).

Usage: pixi run python scripts/catalogue/building_freeze.py [--check]

Writes docs/reference/building-styles/freeze/packs.csv: one row per style pack with its
version, confidence, number of look entries and of its own looks
(the rest refer to shared or national looks), the photo colour checks that cover it and the sha256
the library lock records for it. With --check, exits 1 if the file on disk differs from what
would be written, so a test can keep it in step with the library.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "packages/core/src/three_dgeo_tiles/buildings/library"
PHOTOS = ROOT / "docs/reference/building-styles/photos"
OUT = ROOT / "docs/reference/building-styles/freeze/packs.csv"
# Notes whose file names do not follow the pack id.
EXTRA_NOTES = {
    "che-graubunden": ["CHE-NATIONAL.md"],
    "che-jura": ["CHE-NATIONAL.md"],
    "che-mittelland": ["CHE-NATIONAL.md"],
    "che-prealps": ["CHE-NATIONAL.md"],
    "che-romandie": ["CHE-NATIONAL.md"],
    "che-ticino": ["CHE-NATIONAL.md"],
    "che-valais": ["CHE-NATIONAL.md"],
    "grc-south-aegean": ["GRC-SA.md"],
    "lux-capital": ["LUX-NATIONAL.md"],
    "lux-gutland-eislek": ["LUX-NATIONAL.md"],
    "lux-minett": ["LUX-NATIONAL.md"],
    "mlt-country": ["MLT-balconies.md"],
    "nzl-provincial-north": ["NZL-NORTHLAND-2.md", "NZL-GISBORNE-2.md", "NZL-HAWKES-BAY-2.md"],
    "nzl-otago-southland": ["NZL-SOUTHLAND-2.md"],
    "usa-alaska": ["USA-NATIONAL-WEST.md"],
    "usa-california": ["USA-NATIONAL-WEST.md"],
    "usa-florida": ["USA-NATIONAL.md"],
    "usa-hawaii": ["USA-NATIONAL-WEST.md"],
    "usa-mid-atlantic": ["USA-NATIONAL.md"],
    "usa-midwest": ["USA-NATIONAL.md"],
    "usa-mountain-west": ["USA-NATIONAL-WEST.md"],
    "usa-new-england": ["USA-NATIONAL.md"],
    "usa-pacific-northwest": ["USA-NATIONAL-WEST.md"],
    "usa-south-central": ["USA-NATIONAL.md"],
    "usa-southeast": ["USA-NATIONAL.md"],
    "usa-southwest": ["USA-NATIONAL-WEST.md"],
}
FIELDS = [
    "pack",
    "kind",
    "name",
    "version",
    "confidence",
    "looks",
    "own_looks",
    "photo_check",
    "sha256",
]


def photo_notes(pack_id: str) -> list[str]:
    """Photo-check notes that cover a pack: <ISO3>.md for <iso3>-country, else the pack id."""
    stem = pack_id[:-8] if pack_id.endswith("-country") else pack_id
    stem = stem.upper()
    notes = []
    for name in (f"{stem}.md", f"{stem}-2.md"):
        if (PHOTOS / name).is_file():
            notes.append(name)
    notes += [n for n in EXTRA_NOTES.get(pack_id, []) if (PHOTOS / n).is_file()]
    return notes


def rows() -> list[dict[str, str]]:
    lock = json.loads((LIB / "library.lock").read_text(encoding="utf-8"))["files"]
    out = []
    for path in sorted((LIB / "packs").glob("*.json")):
        pack = json.loads(path.read_text(encoding="utf-8"))
        entries = [lk for group in pack["looks"].values() for lk in group]
        own = sum(1 for lk in entries if "id" in lk)
        out.append(
            {
                "pack": pack["id"],
                "kind": "country" if pack["id"].endswith("-country") else "regional",
                "name": pack["name"],
                "version": pack["version"],
                "confidence": pack["evidence"]["confidence"],
                "looks": str(len(entries)),
                "own_looks": str(own),
                "photo_check": ";".join(photo_notes(pack["id"])),
                "sha256": lock[f"packs/{path.name}"],
            }
        )
    return out


def render() -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows())
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if the record is out of date")
    args = ap.parse_args()
    text = render()
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            sys.stderr.write(f"{OUT.relative_to(ROOT)} is out of date: run {Path(__file__).name}\n")
            return 1
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
