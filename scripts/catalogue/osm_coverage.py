# SPDX-License-Identifier: AGPL-3.0-or-later
"""OpenStreetMap coverage page (``docs/reference/osm-coverage.md``).

Renders the page from ``docs/reference/osm-coverage.json`` and checks that file against
the default style, so that a class added to the style is not left out of the page.

    pixi run python scripts/catalogue/osm_coverage.py [--check] [--json F] [--style F] [--out F]

``--check`` writes nothing and exits 1 when the JSON disagrees with the style or the
furniture library, or the page is out of date. ``--recount DATE VERSION COMMIT`` counts
the features of the measured areas again from Overture's public bucket (network) and
writes them, with the check's date and version, into the JSON.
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


FURNITURE_MODELS = "packages/core/src/three_dgeo_tiles/furniture/library/models.json"


def all_problems(doc: dict[str, Any], style: dict[str, Any], models: dict[str, Any]) -> list[str]:
    """Every disagreement: with the default style, the furniture library and itself."""
    return [*problems(doc, style), *model_problems(doc, models), *tag_problems(doc)]


#: The Overture theme of each counted type.
THEMES = {
    "building": "buildings",
    "building_part": "buildings",
    "segment": "transportation",
    "water": "base",
    "land_use": "base",
    "land": "base",
    "infrastructure": "base",
}
#: Model classes of the furniture library that stand for no mapped feature.
NO_FEATURE = frozenset({"parked_car"})


def model_problems(doc: dict[str, Any], models: dict[str, Any]) -> list[str]:
    """Furniture models whose mapped class the JSON does not list as drawn or optional:
    a model added to the library must be entered here too."""
    classes = {c["class"]: c["status"] for c in doc["overture_classes"] if c["layer"]}
    out = []
    for name, m in sorted(models["models"].items()):
        cls = m["class"]
        if cls not in NO_FEATURE and classes.get(cls) not in ("drawn", "optional"):
            out.append(
                f"infrastructure/{cls}: the furniture library has the model {name}, "
                "the JSON does not say drawn or optional"
            )
    return out


def tag_problems(doc: dict[str, Any]) -> list[str]:
    """Tags whose status differs from their Overture class's, without a reason in
    ``differs`` (a tag that is one case of a wider class)."""
    classes = {(c["type"], c["class"]): c["status"] for c in doc["overture_classes"]}
    out = []
    for t in doc["tags"]:
        ov = t["overture"]
        if ov is None or (ov["type"], ov["class"]) not in classes:
            continue
        if classes[(ov["type"], ov["class"])] != t["status"] and not t.get("differs"):
            out.append(
                f"{t['tag']}: {t['status']}, but its class {ov['type']}/{ov['class']} is "
                f"{classes[(ov['type'], ov['class'])]}"
            )
    return out


def class_key(type_: str, subtype: str | None, cls: str | None) -> str:
    """The ``class`` of the JSON's ``overture_classes`` for an Overture feature."""
    if type_ in ("building", "building_part"):
        return "*"
    if type_ == "segment":
        if subtype == "rail":
            return f"{cls or 'unknown'} (rail)"
        if subtype == "water":
            return "ferry"
        return cls or "unknown"
    return cls or "unknown"


def tally(
    doc: dict[str, Any], rows: list[tuple[str, str | None, str | None, int]]
) -> tuple[dict[str, dict[str, int]], list[str]]:
    """Counted features by type and status, and the classes the JSON does not list.
    ``rows`` are ``(type, subtype, class, count)``."""
    classes = {(c["type"], c["class"]): c["status"] for c in doc["overture_classes"]}
    out: dict[str, dict[str, int]] = {}
    unlisted: list[str] = []
    for type_, subtype, cls, n in rows:
        key = class_key(type_, subtype, cls)
        status = classes.get((type_, key))
        if status is None:
            unlisted.append(f"{type_}/{key}: {n} features, not in the JSON")
            continue
        by = out.setdefault(type_, {})
        by[status] = by.get(status, 0) + n
    order = list(doc["statuses"])
    ordered = {t: {st: out[t][st] for st in order if st in out[t]} for t in THEMES if t in out}
    return ordered, sorted(unlisted)


def count_area(
    release: str, bbox: tuple[float, float, float, float]
) -> list[tuple[str, str | None, str | None, int]]:
    """Overture features whose bounding box meets ``bbox`` (lon/lat), counted by type,
    subtype and class. Reads the release from Overture's public bucket (network)."""
    import duckdb

    xmin, ymin, xmax, ymax = bbox
    rows: list[tuple[str, str | None, str | None, int]] = []
    con = duckdb.connect()
    try:
        con.install_extension("httpfs")
        con.load_extension("httpfs")
        con.execute("SET s3_region='us-west-2'")
        for type_, theme in THEMES.items():
            src = f"s3://overturemaps-us-west-2/release/{release}/theme={theme}/type={type_}/*"
            keys = "NULL, NULL" if type_.startswith("building") else "subtype, class"
            got = con.execute(
                f"""SELECT {keys}, count(*) FROM read_parquet('{src}')
                    WHERE bbox.xmin < {xmax} AND bbox.xmax > {xmin}
                      AND bbox.ymin < {ymax} AND bbox.ymax > {ymin}
                    GROUP BY ALL ORDER BY ALL"""
            ).fetchall()
            rows += [(type_, st, cls, int(n)) for st, cls, n in got]
    finally:
        con.close()
    return rows


def aoi_bbox(path: Path) -> tuple[float, float, float, float]:
    """The lon/lat bounding box of an AOI file."""
    xs: list[float] = []
    ys: list[float] = []

    def walk(c: Any) -> None:
        if isinstance(c[0], (int, float)):
            xs.append(float(c[0]))
            ys.append(float(c[1]))
        else:
            for part in c:
                walk(part)

    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        walk(f["geometry"]["coordinates"])
    return min(xs), min(ys), max(xs), max(ys)


def recount(doc: dict[str, Any], checked: dict[str, str]) -> list[str]:
    """Count the features of every measured area again (network) and record with which
    version the list was checked. Returns the classes the JSON does not list."""
    unlisted: list[str] = []
    for area in doc["measured"]["areas"]:
        rows = count_area(
            doc["checked"]["overture_release"], aoi_bbox(ROOT / f"aois/{area}.geojson")
        )
        doc["measured"]["areas"][area], missing = tally(doc, rows)
        unlisted += [f"{area}: {m}" for m in missing]
    doc["checked"].update(checked)
    return unlisted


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
    ap.add_argument("--models", type=Path, default=ROOT / FURNITURE_MODELS)
    ap.add_argument("--out", type=Path, default=ROOT / "docs/reference/osm-coverage.md")
    ap.add_argument(
        "--recount",
        nargs=3,
        metavar=("DATE", "VERSION", "COMMIT"),
        help="count the measured areas again from Overture (network) and record the check",
    )
    a = ap.parse_args()
    doc = json.loads(a.json.read_text(encoding="utf-8"))
    bad = all_problems(
        doc,
        json.loads(a.style.read_text(encoding="utf-8")),
        json.loads(a.models.read_text(encoding="utf-8")),
    )
    if a.recount and not a.check:
        date, version, commit = a.recount
        bad += recount(doc, {"date": date, "software_version": version, "commit": commit})
        a.json.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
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
