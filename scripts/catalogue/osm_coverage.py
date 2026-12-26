# SPDX-License-Identifier: AGPL-3.0-or-later
"""OpenStreetMap coverage page (``docs/reference/osm-coverage.md``).

Renders the page from ``docs/reference/osm-coverage.json`` and checks that file against
the default style, so that a class added to the style is not left out of the page.

    pixi run python scripts/catalogue/osm_coverage.py [--check] [--json F] [--style F] [--out F]

``--check`` writes nothing and exits 1 when the JSON disagrees with the style or the page
is out of date.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2] if len(Path(__file__).resolve().parents) > 2 else Path()
AREAS = {"christchurch-central": "Christchurch", "zurich-central": "Zurich"}
LABELS = {
    "drawn": "Drawn",
    "other_source": "Shown from other data",
    "partial": "Partly drawn",
    "optional": "Optional, off by default",
    "not_drawn": "Received, not drawn",
    "not_received": "Not received",
    "not_applicable": "No physical form",
}
#: The statuses of features that are received and have a physical form.
SHOWN = ("drawn", "other_source", "partial", "optional", "not_drawn")
TYPES = {
    "building": "Buildings",
    "building_part": "Building parts",
    "segment": "Roads and railways",
    "water": "Water",
    "land_use": "Land use",
    "land": "Land cover, trees and landforms",
    "infrastructure": "Infrastructure and street objects",
}


def problems(doc: dict[str, Any], style: dict[str, Any]) -> list[str]:
    """Where the JSON disagrees with the style, or with itself."""
    out = []
    classes = {(c["type"], c["class"]): c["status"] for c in doc["overture_classes"]}
    for cls in style["barrier"]["mapped"]:
        if classes.get(("infrastructure", cls)) != "drawn":
            out.append(f"infrastructure/{cls}: the style draws it, the JSON does not say drawn")
    furniture = style.get("furniture", {})
    signs = furniture.get("signs", {}).get("classes", {})
    for cls in [*furniture.get("classes", {}), *signs]:
        if classes.get(("infrastructure", cls)) != "drawn":
            out.append(f"infrastructure/{cls}: the style places it, the JSON does not say drawn")
    land = {c for t, c in classes if t in ("land", "land_use")}
    for cls in style["ground"]["land"]["by_class"]:
        got = {classes[k] for k in classes if k[0] in ("land", "land_use") and k[1] == cls}
        if cls in land and got & {"not_drawn", "not_received"}:
            out.append(f"land/{cls}: the style gives it a material, the JSON says not drawn")
    seen: set[str] = set()
    for t in doc["tags"]:
        if t["tag"] in seen:
            out.append(f"{t['tag']}: listed twice")
        seen.add(t["tag"])
        if t["status"] not in doc["statuses"]:
            out.append(f"{t['tag']}: unknown status {t['status']}")
    return out


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    def line(cells: list[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    return [line(head), line(["---"] * len(head)), *map(line, rows), ""]


def render(doc: dict[str, Any]) -> str:
    c = doc["checked"]
    n = {s: sum(t["status"] == s for t in doc["tags"]) for s in doc["statuses"]}
    out = [
        "# OpenStreetMap coverage",
        "",
        "Which OpenStreetMap features 3DGeo-Tiles draws, and which it leaves out. This page is "
        "generated from [`osm-coverage.json`](osm-coverage.json) by "
        "`scripts/catalogue/osm_coverage.py`. Edit the JSON file, not this page.",
        "",
        f"Checked on {c['date']} with version {c['software_version']} (commit `{c['commit']}`), "
        f"the default style and Overture release {c['overture_release']}.",
        "",
        "## Summary",
        "",
        *_table(
            ["Status", "Meaning", "Tags"],
            [[LABELS[s], d, str(n[s])] for s, d in doc["statuses"].items()],
        ),
        "OpenStreetMap data reaches the project through Overture Maps. Overture’s places layer "
        "has no OpenStreetMap data, so shops, cafés and similar points are never received.",
        "",
        "## Share of real features drawn",
        "",
        doc["measured"]["note"],
        "",
    ]
    for area, by_type in doc["measured"]["areas"].items():
        rows: list[list[str]] = []
        total: dict[str, int] = defaultdict(int)
        for ty, label in TYPES.items():
            k = by_type.get(ty, {})
            for s, v in k.items():
                total[s] += v
            rows.append([label, *(f"{k.get(s, 0):,}" for s in SHOWN)])
        whole = sum(total.values()) - total["not_applicable"]
        rows.append(["**All**", *(f"**{total[s]:,} ({total[s] / whole:.0%})**" for s in SHOWN)])
        out += [f"### {AREAS.get(area, area)}", ""]
        out += _table(["Layer", *(LABELS[s] for s in SHOWN)], rows)
    out += ["## Tags by status", ""]
    for s in doc["statuses"]:
        groups: dict[tuple[str, str], list[str]] = defaultdict(list)
        for t in doc["tags"]:
            if t["status"] == s:
                mark = "\\*" if t["evidence"] == "schema" else ""
                key, _, val = t["tag"].partition("=")
                groups[(key, t["note"] or "")].append(("any" if val in ("", "*") else val) + mark)
        rows = [
            [f"`{k}`", ", ".join(v).replace("|", "\\|"), note]
            for (k, note), v in sorted(groups.items())
        ]
        head = ["Key", "Values", "Notes"]
        if not any(r[2] for r in rows):
            head, rows = head[:2], [r[:2] for r in rows]
        out += [f"### {LABELS[s]}", "", doc["statuses"][s], "", *_table(head, rows)]
    out += [
        "\\* Listed in Overture’s schema, but not seen in the sample.",
        "",
        "## Attributes",
        "",
        "Tags that describe a feature rather than create one.",
        "",
    ]
    use = {"used": "Used", "read_not_used": "Stored, not used", "not_read": "Not read"}
    out += _table(
        ["Tags", "Use", "Notes"],
        [[a["tags"], use[a["status"]], a["note"]] for a in doc["attributes"]],
    )
    out += [
        "## How the list was made",
        "",
        f"- **Tags:** the main tag of every feature preset in {c['tag_list']}, the list behind "
        "OpenStreetMap’s own web editor. Large families without a shape of their own, such as "
        "`shop`, are one row. Rare and undocumented tags are not covered.",
        "- **Received or not:** the original tags that Overture keeps on its land, water, land-use "
        "and infrastructure features, sampled in ten areas: Berlin, London, Tokyo, the western "
        "Alps, Christchurch, Salt Lake City, Nairobi, Rotterdam, Rio de Janeiro and southern "
        "California. “Not received” means that no feature of its own was found there. Roads and "
        "railways follow Overture’s documentation.",
        "- **Drawn or not:** read from the code and the default style.",
        "",
        "In the JSON file, `evidence` says which of these an entry rests on. `judgement` marks "
        "entries sorted by hand.",
        "",
    ]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", type=Path, default=ROOT / "docs/reference/osm-coverage.json")
    ap.add_argument("--style", type=Path, default=ROOT / "styles/default.json")
    ap.add_argument("--out", type=Path, default=ROOT / "docs/reference/osm-coverage.md")
    a = ap.parse_args()
    doc = json.loads(a.json.read_text(encoding="utf-8"))
    bad = problems(doc, json.loads(a.style.read_text(encoding="utf-8")))
    page = render(doc)
    if a.check:
        if not a.out.is_file() or a.out.read_text(encoding="utf-8") != page:
            bad.append(f"{a.out}: out of date; run this script without --check")
    else:
        a.out.write_text(page, encoding="utf-8")
    for b in bad:
        sys.stderr.write(f"{b}\n")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
