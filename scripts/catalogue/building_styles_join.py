# SPDX-License-Identifier: AGPL-3.0-or-later
"""Join and check the building-style survey tables (workstream I, ADR 0114).

Usage::

    pixi run python scripts/catalogue/building_styles_join.py [--check]

Reads ``docs/reference/building-styles/tables/<ISO3>-{regions,classes,sources}.csv`` and writes
the joined ``regions.csv``, ``classes.csv`` and ``sources.csv`` beside them, countries in
ISO order. With ``--check`` nothing is written: the exit code is 1 if a rule is broken or a
joined file is out of date. The rules are those of the survey's README.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs" / "reference" / "building-styles" / "tables"
KINDS = ("regions", "classes", "sources")
CLASSES = (
    "detached_house",
    "terrace_row",
    "apartment",
    "shop_commercial",
    "office",
    "industrial",
    "rural_farm",
)
SHARE_LISTS = (
    "roof_forms",
    "roof_materials",
    "roof_colours",
    "wall_materials",
    "wall_colours",
    "eras",
)
EVIDENCE = {"measured", "statistics", "literature", "photos", "judgement"}
CONFIDENCE = {"high", "medium", "low"}
#: ADR 0130: the basis of stock_share, the groups of evidence_detail, the basis of wall_materials.
STOCK_BASIS = {"", "dwellings", "buildings", "households", "floor_area"}
DETAIL_GROUPS = {"storeys", "eras", "walls", "roofs", "colours", "windows", "sizes"}
WALL_BASIS = {"", "finish", "structure"}
SHARE_TOL = 0.011
HEX = re.compile(r"^#[0-9a-f]{6}$")


def read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def countries(data: Path = DATA) -> list[str]:
    return sorted(p.name.split("-")[0] for p in data.glob("???-regions.csv"))


def joined_text(kind: str, data: Path = DATA) -> str:
    out = io.StringIO()
    writer: csv.DictWriter[str] | None = None
    for iso3 in countries(data):
        header, rows = read(data / f"{iso3}-{kind}.csv")
        if writer is None:
            writer = csv.DictWriter(out, header, lineterminator="\n")
            writer.writeheader()
        elif header != writer.fieldnames:
            raise ValueError(f"{iso3}-{kind}.csv: header differs from the first country's")
        writer.writerows(rows)
    return out.getvalue()


def problems(data: Path = DATA) -> list[str]:
    """Every broken rule, as text; empty when the tables are sound."""
    bad: list[str] = []
    seen_regions: set[str] = set()
    for iso3 in countries(data):
        _, regions = read(data / f"{iso3}-regions.csv")
        _, classes = read(data / f"{iso3}-classes.csv")
        _, sources = read(data / f"{iso3}-sources.csv")
        ids = {s["source_id"] for s in sources}
        if len(ids) != len(sources):
            bad.append(f"{iso3}: duplicate source ids")
        region_ids = [r["region_id"] for r in regions]
        for r in regions:
            rid = r["region_id"]
            if not rid.startswith(iso3.lower() + "-") or rid in seen_regions or r["iso3"] != iso3:
                bad.append(f"{rid}: region ids start with the lower-case ISO3 code and are unique")
            seen_regions.add(rid)
            if r["confidence"] not in CONFIDENCE:
                bad.append(f"{rid}: confidence {r['confidence']!r}")
        for rid in region_ids:
            got = [c["class"] for c in classes if c["region_id"] == rid]
            if got != list(CLASSES):
                bad.append(f"{rid}: needs one row per class, in order")
        for c in classes:
            where = f"{c['region_id']}/{c['class']}"
            if c["region_id"] not in region_ids:
                bad.append(f"{where}: unknown region")
            if c["evidence"] not in EVIDENCE or c["confidence"] not in CONFIDENCE:
                bad.append(f"{where}: evidence or confidence outside the vocabulary")
            if c["stock_basis"] not in STOCK_BASIS or c["wall_basis"] not in WALL_BASIS:
                bad.append(f"{where}: stock_basis or wall_basis outside the vocabulary")
            if c["stock_basis"] and not c["stock_share"]:
                bad.append(f"{where}: stock_basis without a stock_share")
            for part in filter(None, c["evidence_detail"].split(";")):
                group, _, term = part.partition("=")
                if group not in DETAIL_GROUPS or term not in EVIDENCE:
                    bad.append(f"{where}: evidence_detail {part!r} is not 'group=evidence'")
            for col in SHARE_LISTS:
                if not c[col]:
                    continue
                parts = [p.rsplit(":", 1) for p in c[col].split(";")]
                if any(len(p) != 2 for p in parts):
                    bad.append(f"{where}: {col} is not 'name:share;...'")
                    continue
                if abs(sum(float(p[1]) for p in parts) - 1) > SHARE_TOL:
                    bad.append(f"{where}: {col} does not sum to 1")
                if col.endswith("colours") and not all(HEX.match(p[0]) for p in parts):
                    bad.append(f"{where}: {col} needs #rrggbb colours")
        for row in [*regions, *classes]:
            for sid in filter(None, row["source_ids"].split(";")):
                if sid.strip() not in ids:
                    bad.append(f"{row['region_id']}: unknown source {sid!r}")
    for kind in KINDS:
        path = data / f"{kind}.csv"
        if not path.is_file() or path.read_text(encoding="utf-8") != joined_text(kind, data):
            bad.append(f"{kind}.csv is out of date: run scripts/catalogue/building_styles_join.py")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if not a.check:
        for kind in KINDS:
            (DATA / f"{kind}.csv").write_text(joined_text(kind), encoding="utf-8")
    bad = problems()
    for line in bad:
        sys.stderr.write(line + "\n")
    sys.stderr.write(f"{len(countries())} countries, {len(bad)} problems\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
