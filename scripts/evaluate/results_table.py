# SPDX-License-Identifier: AGPL-3.0-or-later
"""One page with the validation results of every site (v1.0 plan, V5(f)).

    results_table.py site PRODUCT ...
    results_table.py check SITE --version V (--buildings | --trees | --terrain) SCORES.json
        --against TEXT [--candidate NAME] [--note TEXT]
    results_table.py page [--check]

``site`` reads the QA report of finished products: what each was built from, and how closely
it follows **its own** data. ``check`` adds one score against data that the build did **not**
use, from the JSON that ``score_buildings.py``, ``score_trees.py`` or ``score_terrain.py``
wrote. The two kinds are kept apart on the page, because only the second is independent.
A check needs the site's row first, and a terrain score only counts for a site that was built
from that raster, without LiDAR: elsewhere it would read as an error of the product.

Both write ``docs/reference/validation.json``, which is committed; ``page`` writes
``docs/reference/validation.md`` from it, and ``page --check`` fails if the page is out of
date. Adding a site or a check again replaces its row. Nothing is measured here, and the files
have no timestamps.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "docs" / "reference" / "validation.json"
PAGE = DATA.with_suffix(".md")
KINDS = {
    "buildings": "Building roofs (height above sea level)",
    "trees": "Trees",
    "terrain": "Ground",
}

HEAD = """# Validation results

<!-- Written by scripts/evaluate/results_table.py. Don't edit it by hand. -->

How the finished sites were checked, site by site. How each figure is measured is in
[METHODS.md](../METHODS.md), section 12.

"""
OWN = """## Each site against its own data

These figures say how closely a product follows the data it was built from. They are **not**
an independent check: an error in the source is an error in the product, and doesn't show here.

- **Ground:** the finest terrain mesh minus the LiDAR ground points, RMSE of the points
  within 1 m.
- **Roofs:** the median distance between a reconstructed roof and the LiDAR surface.
- **Roofs from LiDAR:** the share of buildings whose roof shape comes from LiDAR. The others
  are plain blocks or get a roof by rule.
- **Heights observed:** the share of buildings whose height was measured or comes from an
  official register, not estimated.

A dash means that the ground is modelled from global data, at least in part (Basel lies in three
countries, and only some of it has LiDAR), so there is nothing measured to compare with.

"""
INDEPENDENT = """## Checked against data the build didn't use

Every difference is ours minus the reference, as median / RMSE in metres. "By chance" is the
share found after the register is shifted, so read a share against it.

"""


def site_row(report: Mapping[str, Any]) -> tuple[str, dict[str, Any]]:
    """What the page shows of one product, from its ``qa/qa-report.json``."""
    product, modelled = report["product"], bool(report["modelled_sources"])
    if report["status"] != "pass":
        raise SystemExit(f"{product['aoi_id']}: the QA status is {report['status']!r}")
    limits = {t["id"]: t["value"] for t in report["thresholds"]}
    b = report["features"].get("buildings") or {}
    kinds = report["features"]["by_type"]
    ground = [s["source_id"] for s in report["sources"] if s["role"] == "dem"]
    return product["aoi_id"], {
        "version": product["generator"].split()[-1],
        "product": product["product_fp16"],
        "ground": ground[0] if ground else None,
        "lidar": not modelled,
        "buildings": kinds.get("building", 0),
        "roof_lidar_share": b.get("roof_lidar_share"),
        "height_known_share": None
        if not b.get("count")
        else round(b["height_observed_share"] + b["height_official_share"], 4),
        "trees": kinds.get("tree", 0),
        "ground_rmse_m": None if modelled else limits.get("terrain.rmse"),
        "roof_median_abs_m": None if modelled else limits.get("buildings.roof_dsm"),
        "qa": report["status"],
    }


def _errors(e: Mapping[str, Any]) -> dict[str, Any]:
    return {k: e[k] for k in ("n", "median", "rmse")}


def check_row(kind: str, score: Mapping[str, Any], candidate: str | None = None) -> dict[str, Any]:
    """The headline figures of one score file."""
    if kind == "buildings":
        a = score["all"]
        return {
            "n": a["official"], "found_share": a["found_share"],
            "error_m": _errors(a["height_m"]),
        }  # fmt: skip
    if kind == "trees":
        return {
            "n": score["registered"], "found_share": score["found_share"],
            "found_by_chance": score["found_by_chance"], "error_m": _errors(score["height_m"]),
        }  # fmt: skip
    if candidate not in score["error_m"]:
        raise SystemExit(f"--candidate is one of {', '.join(sorted(score['error_m']))}")
    e = _errors(score["error_m"][candidate]["cells"]["all"])
    return {"n": e["n"], "error_m": e}


def _num(x: float | None, digits: int = 2, sign: bool = False) -> str:
    if x is None:
        return "–"
    text = f"{x:+,.{digits}f}" if sign else f"{x:,.{digits}f}"
    return text.replace("-", "−")


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{100 * x:.1f}%"


def _table(head: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(r) + " |" for r in lines) + "\n"


def render(data: Mapping[str, Any]) -> str:
    out = [HEAD]
    if data["sites"]:
        rows = [
            [
                name, r["version"], f"`{r['ground']}`" if r["ground"] else "–",
                _num(r["ground_rmse_m"]), f"{r['buildings']:,}", _pct(r["roof_lidar_share"]),
                _num(r["roof_median_abs_m"]), _pct(r["height_known_share"]), f"{r['trees']:,}",
            ]
            for name, r in sorted(data["sites"].items())
        ]  # fmt: skip
        head = ["Site", "Version", "Ground from", "Ground (m)", "Buildings", "Roofs from LiDAR",
                "Roofs (m)", "Heights observed", "Trees"]  # fmt: skip
        out += [OWN, _table(head, rows), "\n"]
    if data["checks"]:
        order = list(KINDS)
        rows = []
        for c in sorted(data["checks"], key=lambda c: (order.index(c["kind"]), _key(c))):
            share = _pct(c.get("found_share"))
            if c.get("found_by_chance") is not None:
                share += f" ({_pct(c['found_by_chance'])} by chance)"
            e = c["error_m"]
            rows.append([
                c["site"], KINDS[c["kind"]], c["against"], c["version"], f"{c['n']:,}", share,
                f"{_num(e['median'], sign=True)} / {_num(e['rmse'])}", c.get("note") or "",
            ])  # fmt: skip
        head = ["Site", "What", "Against", "Version", "Compared", "Found",
                "Difference (m)", "Note"]  # fmt: skip
        out += [INDEPENDENT, _table(head, rows)]
    return "".join(out).rstrip("\n") + "\n"


def _key(c: Mapping[str, Any]) -> tuple[str, ...]:
    return (c["site"], c["kind"], c["against"], c.get("note") or "")


def load(path: Path) -> dict[str, Any]:
    if path.exists():
        return dict(json.loads(path.read_text(encoding="utf-8")))
    return {"checks": [], "sites": {}}


def save(path: Path, data: dict[str, Any]) -> None:
    data["checks"].sort(key=_key)
    text = json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--data", type=Path, default=DATA)
    ap.add_argument("--page", type=Path, default=PAGE)
    sub = ap.add_subparsers(dest="do", required=True)
    s = sub.add_parser("site")
    s.add_argument("products", type=Path, nargs="+")
    s.add_argument("--name", help="the site's name on the page, if not the area's id")
    c = sub.add_parser("check")
    c.add_argument("site")
    what = c.add_mutually_exclusive_group(required=True)
    for kind in KINDS:
        what.add_argument(f"--{kind}", type=Path, metavar="SCORES.json")
    c.add_argument("--candidate", help="the raster's name in a terrain score")
    c.add_argument("--version", required=True, help="the version that built the product")
    c.add_argument("--against", required=True)
    c.add_argument("--note")
    p = sub.add_parser("page")
    p.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    data = load(args.data)
    if args.do == "site":
        if args.name and len(args.products) > 1:
            raise SystemExit("--name goes with one product")
        for product in args.products:
            report = json.loads((product / "qa" / "qa-report.json").read_text(encoding="utf-8"))
            name, row = site_row(report)
            data["sites"][args.name or name] = row
        save(args.data, data)
    elif args.do == "check":
        kind = next(k for k in KINDS if getattr(args, k))
        score = json.loads(getattr(args, kind).read_text(encoding="utf-8"))
        if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
            raise SystemExit("--version is a release, such as 0.260.2")
        if args.site not in data["sites"]:
            raise SystemExit(f"add the product of {args.site} first (site)")
        if kind == "terrain" and data["sites"][args.site]["lidar"]:
            raise SystemExit(f"{args.site} was built from LiDAR, not from this raster")
        row = {
            "site": args.site, "kind": kind, "against": args.against, "version": args.version,
            **({"note": args.note} if args.note else {}), **check_row(kind, score, args.candidate),
        }  # fmt: skip
        data["checks"] = [c for c in data["checks"] if _key(c) != _key(row)] + [row]
        save(args.data, data)
    text = render(data)
    if args.do == "page" and args.check:
        if not args.page.exists() or args.page.read_text(encoding="utf-8") != text:
            sys.stderr.write(f"{args.page.name} is out of date: run results_table.py page\n")
            return 1
        return 0
    args.page.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
