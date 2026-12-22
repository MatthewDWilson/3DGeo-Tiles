"""Build ``vegetation/phenology_profiles.json`` from the M12 agent's genus table (ADR 0092).

Usage::

    python scripts/phenology/build_profiles.py <phenology.csv>

The table (hub ``agents/3dgeo-tiles/outbox/season-amazon-scan/db/phenology.csv``, 21 Dec
2026) gives, per genus or species group: whether it is deciduous, colours from first
turning to peak to late, and day offsets for leaf-out (from the spring base) and for
colour start, peak and end of leaf fall (from the site's peak, ADR 0092). Colour words
are sourced (NC State Extension Plant Toolbox); the hex colours and the offsets are
estimates, marked as such in the table. The output keeps every source and note.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

OUT = (
    Path(__file__).resolve().parents[2]
    / "packages/core/src/three_dgeo_tiles/vegetation/phenology_profiles.json"
)

#: Species named in a group's label, by group id: "A. rubrum" -> "Acer rubrum".
SPECIES = re.compile(r"\b([A-Z])\. (x |× )?([a-z-]+)")


def _offset(v: str) -> int | None:
    return int(v) if v.strip() not in ("", "—") else None


def _profile_id(genus: str, group: str) -> str:
    g = genus.split()[0].strip('"').lower()
    if not group:
        return g
    return g + "-" + re.split(r"[ (/,]", group.strip())[0].lower()


def build(rows: list[dict[str, str]]) -> dict[str, Any]:
    profiles: dict[str, Any] = {}
    genera: dict[str, str] = {}
    species: dict[str, str] = {}
    for r in rows:
        genus = r["genus"].strip()
        if not re.fullmatch(r"[A-Z][a-z]+", genus):
            continue  # evergreen archetype rows (palms, conifers, ...): taxa.py gives "E"
        deciduous = r["deciduous"].strip().lower()
        if not deciduous.startswith(("y", "semi")):
            continue  # live oaks: evergreen, from library/taxa.json
        pid = _profile_id(genus, r["group"])
        colours = [c for c in r["colour_hexes"].split(";") if c.strip()]
        profiles[pid] = {
            "genus": genus,
            "group": r["group"].strip(),
            "habit": "semi" if deciduous.startswith("semi") else "deciduous",
            "colours": colours,
            "leafout": _offset(r["leafout_offset_days"]),
            "colour_start": _offset(r["colour_start_offset_days"]),
            "peak": _offset(r["peak_offset_days"]),
            "fall_end": _offset(r["fall_end_offset_days"]),
            "colour_words": r["colour_word"].strip(),
            "colour_source": r["colour_source"].strip(),
            "notes": r["notes"].strip(),
            "sources": r["sources"].split(),
        }
        if not r["group"].strip() or genus not in genera:
            genera.setdefault(genus, pid)
        for m in SPECIES.finditer(r["group"]):
            if m.group(1) == genus[0]:
                species[f"{genus} {m.group(3)}"] = pid
    return {
        "version": "1.0.0",
        "_note": (
            "Autumn phenology by genus (ADR 0092), from the M12 agent's table of 21 Dec "
            "2026 (scripts/phenology/build_profiles.py). Offsets are days: leafout from "
            "the spring base, the others from the site's peak. Colours run from first "
            "turning to peak to late; summer green is the renderer's own. Colour words "
            "are sourced; hex colours and offsets are estimates, marked [U] in the notes "
            "where unverified. A genus maps to its first group; species named in a group "
            "map to that group."
        ),
        "profiles": dict(sorted(profiles.items())),
        "genera": dict(sorted(genera.items())),
        "species": dict(sorted(species.items())),
    }


def main() -> int:
    with Path(sys.argv[1]).open(newline="", encoding="utf-8") as f:
        doc = build(list(csv.DictReader(f)))
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(f"wrote {OUT.name}: {len(doc['profiles'])} profiles\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
