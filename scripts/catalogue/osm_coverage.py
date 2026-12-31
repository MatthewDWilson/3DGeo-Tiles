# SPDX-License-Identifier: AGPL-3.0-or-later
"""OpenStreetMap coverage pages (``docs/reference/osm-coverage.md``, ``osm-tag-usage.md``).

Renders the pages from ``docs/reference/osm-coverage.json`` and ``osm-usage.json`` (how
often each tag is used worldwide), and checks the first file against the default style, so
that a class added to the style is not left out of the pages.

    pixi run python scripts/catalogue/osm_coverage.py [--check] [--json F] [--style F] [--out F]

``--check`` writes nothing and exits 1 when the JSON disagrees with the style or the
furniture library, or a page is out of date. ``--usage DATE`` asks taginfo again how often
each listed tag is used (network, about five minutes). ``--recount DATE VERSION COMMIT`` counts
the features of the measured areas again from Overture's public bucket (network) and
writes them, with the check's date and version, into the JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from collections.abc import Callable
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
        f"the default style and Overture release {c['overture_release']}. "
        "[OpenStreetMap tags by worldwide use](osm-tag-usage.md) has the common ones, most used "
        "first, and what to add next.",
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
        "`shop`, are one row. Other tags with a physical form and at least 10,000 uses worldwide "
        "were added from taginfo. Rare tags are not covered.",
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


TAGINFO = "https://taginfo.openstreetmap.org/api/4/"
#: The least worldwide use of a tag on the usage page.
MIN_USES = 10_000
#: The statuses of features with a physical form.
PHYSICAL = (*SHOWN, "not_received")


def attribute_keys(doc: dict[str, Any]) -> list[str]:
    """The keys and tags named in the JSON's attributes, without the words in brackets."""
    names = [n.split(" (")[0].strip() for a in doc["attributes"] for n in a["tags"].split(",")]
    return [n for n in names if n and not n.endswith(")")]


def usage_names(doc: dict[str, Any]) -> list[str]:
    """Everything the usage file counts: ``key=value``, or ``key`` for a whole key."""
    tags = [t["tag"].removesuffix("=*") for t in doc["tags"]]
    gaps = [t for g in doc["gaps"] for t in g["tags"]]
    return sorted({n for n in [*tags, *gaps, *attribute_keys(doc)] if not n.endswith(":*")})


def ask_taginfo(path: str, **query: str | int) -> dict[str, Any]:
    """One request to the taginfo API, at most one a second (network)."""
    time.sleep(1.0)
    url = f"{TAGINFO}{path}?{urllib.parse.urlencode(query)}"
    req = urllib.request.Request(url, headers={"User-Agent": "osm-tag-coverage/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return dict(json.load(r))


def count_usage(
    names: list[str], ask: Callable[..., dict[str, Any]] = ask_taginfo
) -> tuple[dict[str, int], str]:
    """Objects worldwide with each tag or key, and the date the data runs to. A value
    outside its key's 500 most used ones is asked about on its own."""
    by_key: dict[str, list[str]] = defaultdict(list)
    for n in names:
        key, eq, value = n.partition("=")
        by_key[key] += [value] if eq else [""]

    def total(got: dict[str, Any]) -> int:
        return next(int(d["count"]) for d in got["data"] if d["type"] == "all")

    out: dict[str, int] = {}
    until = ""
    for key, values in sorted(by_key.items()):
        if "" in values:
            out[key] = total(ask("key/stats", key=key))
        wanted = [v for v in values if v]
        if not wanted:
            continue
        got = ask("key/values", key=key, page=1, rp=500, sortname="count", sortorder="desc")
        until = max(until, str(got["data_until"]))
        top = {d["value"]: int(d["count"]) for d in got["data"]}
        for v in wanted:
            out[f"{key}={v}"] = top[v] if v in top else total(ask("tag/stats", key=key, value=v))
    return dict(sorted(out.items())), until


def render_usage(doc: dict[str, Any], usage: dict[str, Any]) -> str:
    """The page of tags by worldwide use, with the ranked gaps."""
    n = usage["counts"]
    c = doc["checked"]

    def uses(name: str) -> str:
        return f"{n[name]:,}" if name in n else "not counted"

    rows = []
    for t in doc["tags"]:
        name = t["tag"].removesuffix("=*")
        if t["status"] in PHYSICAL and n.get(name, 0) >= MIN_USES:
            gap = next((str(i) for i, g in enumerate(doc["gaps"], 1) if t["tag"] in g["tags"]), "")
            shown = name if "=" in name else f"{name}=*"
            rows.append((-n[name], [f"`{shown}`", uses(name), LABELS[t["status"]],
                                    (t["layer"] or "").capitalize(), gap]))  # fmt: skip
    rows.sort(key=lambda r: (r[0], r[1][0]))
    by: dict[str, int] = defaultdict(int)
    for _, cells in rows:
        by[cells[2]] += 1
    use = {"used": "Used", "read_not_used": "Stored, not used", "not_read": "Not read"}
    return "\n".join(
        [
            "# OpenStreetMap tags by worldwide use",
            "",
            "Which common OpenStreetMap tags 3DGeo-Tiles draws, most used first, and what to add "
            "next. [OpenStreetMap coverage](osm-coverage.md) has every tag, with notes.",
            "",
            "This page is generated from [`osm-coverage.json`](osm-coverage.json) and "
            "[`osm-usage.json`](osm-usage.json) by `scripts/catalogue/osm_coverage.py`. Edit the "
            "JSON files, not this page.",
            "",
            f"- **Use:** the number of objects worldwide with the tag, from "
            f"[taginfo](https://taginfo.openstreetmap.org/), data to {usage['data_until'][:10]}. "
            "© OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).",
            f"- **What we draw:** the default style, checked with version {c['software_version']}.",
            "",
            "## What to add next",
            "",
            "In the order we suggest. It is a judgement: how often the tag is used, how much it "
            "changes the picture, and how much work it needs. A common tag can matter little: "
            "a manhole is hard to see, and a pylon is not.",
            "",
            *_table(
                ["", "What", "Tags and their use", "What we have", "What it needs"],
                [
                    [
                        str(i),
                        g["title"],
                        ", ".join(f"`{t}` {uses(t)}" for t in g["tags"]),
                        g["have"],
                        g["needs"],
                    ]
                    for i, g in enumerate(doc["gaps"], 1)
                ],
            ),
            "Common, but not suggested:",
            "",
            "- **Building parts** (`building:part`): parked for a later decision (ADR 0154).",
            "- **Solar panels**, most of `power=generator`: small and flat.",
            "- **Kerbs** (`barrier=kerb`): the style can already put kerbs along every street.",
            "- **Manholes, railway switches, survey and pipeline markers:** too small to see.",
            "",
            "## Tags with a physical form",
            "",
            f"The {len(rows)} tags with at least {MIN_USES:,} uses: "
            + ", ".join(f"{by[LABELS[s]]} {LABELS[s].lower()}" for s in PHYSICAL if by[LABELS[s]])
            + ". The last column gives the row of the table above. “Not received” means that "
            "Overture, our source, leaves the tag out, or brings it only on an object that has "
            "another main tag too.",
            "",
            *_table(["Tag", "Uses", "What we do", "Layer", "Next"], [r[1] for r in rows]),
            "## Tags that describe a feature",
            "",
            *_table(
                ["Tag", "Uses", "What we do", "Notes"],
                [
                    [f"`{k}`", uses(k), use[a["status"]], a["note"]]
                    for a in doc["attributes"]
                    for k in attribute_keys({"attributes": [a]})
                ],
            ),
            "## What is left out",
            "",
            "- **No physical form:** shops, offices, names, boundaries, routes and traffic rules.",
            "- **Values that only refine another tag,** such as `residential=rural`, "
            "`industrial=oil` or `crossing=zebra`, and national sign codes, such as "
            "`traffic_sign=DE:240`.",
            "",
        ]
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", type=Path, default=ROOT / "docs/reference/osm-coverage.json")
    ap.add_argument("--style", type=Path, default=ROOT / "styles/default.json")
    ap.add_argument("--models", type=Path, default=ROOT / FURNITURE_MODELS)
    ap.add_argument("--out", type=Path, default=ROOT / "docs/reference/osm-coverage.md")
    ap.add_argument("--usage-json", type=Path, default=ROOT / "docs/reference/osm-usage.json")
    ap.add_argument("--usage-out", type=Path, default=ROOT / "docs/reference/osm-tag-usage.md")
    ap.add_argument("--usage", metavar="DATE", help="count the tags' use again (network)")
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
    if a.usage and not a.check:
        counts, until = count_usage(usage_names(doc))
        usage = {
            "title": "Worldwide use of OpenStreetMap tags",
            "source": TAGINFO,
            "licence": "ODbL-1.0",
            "credit": "© OpenStreetMap contributors",
            "fetched": a.usage,
            "data_until": until,
            "counts": counts,
        }
        text = json.dumps(usage, indent=1, ensure_ascii=False) + "\n"
        a.usage_json.write_text(text, encoding="utf-8")
    usage = json.loads(a.usage_json.read_text(encoding="utf-8"))
    for out, page in ((a.out, render(doc)), (a.usage_out, render_usage(doc, usage))):
        if not a.check:
            out.write_text(page, encoding="utf-8")
        elif not out.is_file() or out.read_text(encoding="utf-8") != page:
            bad.append(f"{out}: out of date; run this script without --check")
    for b in bad:
        sys.stderr.write(f"{b}\n")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
