# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vegetation model coverage (``docs/catalogue/vegetation-coverage.md`` and ``.csv``).

For every genus in the open species priors (``docs/reference/species-priors/
shares_by_city.csv``, genus rank: the inventory trees of each city), how the tree library
draws it, from data only (``vegetation/library/models.json`` and ``taxa.json``, ADR 0111,
resolved as ``vegetation.taxa.resolve`` does):

- **own**: a library model lists the genus, or a species of it;
- **stand-in**: the genus has a crown form whose archetype has models, so another genus's
  model is drawn;
- **form only**: the genus has a crown form with no archetype yet (the tree keeps its
  shape-rule archetype);
- **unmapped**: the genus is not in ``taxa.json``.

Family comes from the GBIF Backbone Taxonomy (CC BY 4.0), cached in
``docs/catalogue/vegetation-genus-family.csv``; ``--fetch-families`` looks up the genera
missing from it through the GBIF species-match API (network).

Region rule: a genus is listed for a region (continent) when it is at least
``REGION_MIN_SHARE`` of the genus-identified trees in the region's cities, averaged with
each city weighted equally (so one very large inventory does not decide a region).

    pixi run python scripts/catalogue/vegetation_coverage.py [--fetch-families]
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from three_dgeo_tiles.vegetation import taxa

ROOT = Path(__file__).resolve().parents[2]
PRIORS = ROOT / "docs/reference/species-priors"
LIB = ROOT / "packages/core/src/three_dgeo_tiles/vegetation/library"
OUT_MD = ROOT / "docs/catalogue/vegetation-coverage.md"
OUT_CSV = ROOT / "docs/catalogue/vegetation-coverage.csv"
FAMILIES = ROOT / "docs/catalogue/vegetation-genus-family.csv"
GBIF_MATCH = "https://api.gbif.org/v1/species/match"
GBIF_BACKBONE_DOI = "https://doi.org/10.15468/39omei"

REGION_MIN_SHARE = 0.01
TOP_ROWS = 100
#: Continent of each country in ``city_sources.csv``; an unknown country is an error.
CONTINENT = {
    "Argentina": "South America",
    "Australia": "Oceania",
    "Austria": "Europe",
    "Belgium": "Europe",
    "Canada": "North America",
    "Denmark": "Europe",
    "France": "Europe",
    "Germany": "Europe",
    "Ireland": "Europe",
    "Italy": "Europe",
    "Netherlands": "Europe",
    "New Zealand": "Oceania",
    "Spain": "Europe",
    "Sweden": "Europe",
    "Switzerland": "Europe",
    "USA": "North America",
    "United Kingdom": "Europe",
}
STATUS_ORDER = ("own", "stand-in", "form only", "unmapped")
GAP = {"own": "", "stand-in": "own model", "form only": "model + archetype", "unmapped": "form"}


def read_priors() -> tuple[dict[str, dict[str, int]], dict[str, str]]:
    """city → genus → trees, and city → continent."""
    region = {}
    with (PRIORS / "city_sources.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["country"] not in CONTINENT:
                raise SystemExit(f"no continent for country {r['country']!r}: add it to CONTINENT")
            region[r["city_slug"]] = CONTINENT[r["country"]]
    trees: dict[str, dict[str, int]] = collections.defaultdict(dict)
    with (PRIORS / "shares_by_city.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["taxon_rank"] == "genus":
                trees[r["city_slug"]][r["taxon_clean"]] = int(r["count"])
    missing = sorted(set(trees) - set(region))
    if missing:
        raise SystemExit(f"cities without a row in city_sources.csv: {missing[:5]}")
    return trees, region


def read_families() -> dict[str, dict[str, str]]:
    if not FAMILIES.exists():
        return {}
    with FAMILIES.open(encoding="utf-8") as f:
        return {r["genus"]: r for r in csv.DictReader(f)}


def fetch_families(genera: list[str], have: dict[str, dict[str, str]]) -> None:
    """Look up the genera missing from ``have`` in the GBIF Backbone (one request each)."""
    todo = [g for g in genera if g not in have or have[g]["match_type"] == "NONE"]
    for i, g in enumerate(todo):
        q = urllib.parse.urlencode(
            {"name": g, "rank": "GENUS", "kingdom": "Plantae", "verbose": "true"}
        )
        req = urllib.request.Request(f"{GBIF_MATCH}?{q}", headers={"User-Agent": "3dgeo-tiles"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            d = json.load(resp)
        ok = d.get("kingdom") == "Plantae" and d.get("rank") == "GENUS" and d.get("family")
        match = d.get("matchType", "NONE")
        if not ok:
            # a homonym (one name, several authors) gives a higher-rank match: take the
            # exact accepted plant genus among the alternatives, if there is only one family
            alts = [
                a
                for a in d.get("alternatives", [])
                if a.get("matchType") == "EXACT"
                and a.get("rank") == "GENUS"
                and a.get("kingdom") == "Plantae"
                and a.get("status") == "ACCEPTED"
                and a.get("family")
            ]
            if len({a["family"] for a in alts}) == 1:
                d, ok, match = alts[0], True, "EXACT_ALTERNATIVE"
        have[g] = {
            "genus": g,
            "family": d.get("family", "") if ok else "",
            "gbif_usage_key": str(d.get("usageKey", "")) if ok else "",
            "match_type": match if ok else "NONE",
        }
        if (i + 1) % 50 == 0:
            sys.stderr.write(f"GBIF: {i + 1}/{len(todo)}\n")
        time.sleep(0.2)
    with FAMILIES.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, ["genus", "family", "gbif_usage_key", "match_type"], lineterminator="\n"
        )
        w.writeheader()
        for g in sorted(have):
            w.writerow(have[g])


def classify(genera: list[str]) -> dict[str, tuple[str, str]]:
    """genus → (status, models or form): see the module docstring."""
    models = json.loads((LIB / "models.json").read_text(encoding="utf-8"))["models"]
    table = taxa.load_table(LIB / "taxa.json")
    index = taxa.model_index(models)
    shapes = {m["name"]: tuple(m["shapes"]) for m in models}
    by_arch: dict[str, list[str]] = collections.defaultdict(list)
    for m in models:
        if m.get("by_shape", True) and not m.get("state") and taxa.model_kind(m) == "tree":
            for s in m["shapes"]:
                by_arch[s].append(m["name"])
    own: dict[str, set[str]] = collections.defaultdict(set)
    for key, name in [*index.items(), *table.plants.items()]:
        own[key.split()[0]].add(name)
    out = {}
    for g in genera:
        genus = table.fixes.get(g, g)
        if genus in own:
            out[g] = ("own", ", ".join(sorted(own[genus])))
            continue
        res = taxa.resolve(taxa.Taxon(genus), table, index, shapes)
        if res.form is None:
            out[g] = ("unmapped", "")
        elif res.archetype is None:
            out[g] = ("form only", f"{res.form} (no archetype)")
        else:
            names = res.models or tuple(sorted(by_arch.get(res.archetype, ())))
            out[g] = ("stand-in", f"{res.form} → {', '.join(names) or res.archetype}")
    return out


def regions(trees: dict[str, dict[str, int]], region: dict[str, str]) -> dict[str, list[str]]:
    shares: dict[str, dict[str, list[float]]] = collections.defaultdict(
        lambda: collections.defaultdict(list)
    )
    n_cities = collections.Counter(region[c] for c in trees)
    for city, gs in trees.items():
        total = sum(gs.values())
        for g, n in gs.items():
            shares[region[city]][g].append(n / total)
    out: dict[str, list[str]] = collections.defaultdict(list)
    for reg in sorted(shares):
        for g, s in shares[reg].items():
            if sum(s) / n_cities[reg] >= REGION_MIN_SHARE:
                out[g].append(reg)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fetch-families", action="store_true", help="look up missing families")
    args = ap.parse_args()

    trees, region = read_priors()
    total = collections.Counter()
    cities = collections.Counter()
    for gs in trees.values():
        for g, n in gs.items():
            total[g] += n
            cities[g] += 1
    genera = sorted(total, key=lambda g: (-total[g], g))
    all_trees = sum(total.values())

    fams = read_families()
    if args.fetch_families:
        fetch_families(genera, fams)
    status = classify(genera)
    regs = regions(trees, region)

    rows = []
    cum = 0
    for rank, g in enumerate(genera, 1):
        cum += total[g]
        st, what = status[g]
        rows.append(
            {
                "rank": rank,
                "genus": g,
                "family": fams.get(g, {}).get("family", ""),
                "trees": total[g],
                "share_pct": round(100 * total[g] / all_trees, 3),
                "cumulative_pct": round(100 * cum / all_trees, 2),
                "cities": cities[g],
                "regions": "; ".join(regs.get(g, [])),
                "status": st,
                "model_or_stand_in": what,
                "gap": GAP[st],
            }
        )
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    OUT_MD.write_text(markdown(rows, all_trees, len(trees), region, trees), encoding="utf-8")


def markdown(rows, all_trees, n_cities, region, trees) -> str:
    by = collections.Counter()
    gen = collections.Counter()
    for r in rows:
        by[r["status"]] += r["trees"]
        gen[r["status"]] += 1
    per_region = collections.Counter(region[c] for c in trees)
    no_family = sum(1 for r in rows if not r["family"])
    lines = [
        "# Vegetation model coverage",
        "",
        "How the instanced tree library draws each genus found in the open city tree "
        "inventories. Generated by `scripts/catalogue/vegetation_coverage.py`; do not edit "
        "by hand. The full table (every genus) is "
        "[vegetation-coverage.csv](vegetation-coverage.csv).",
        "",
        "## Sources",
        "",
        f"- **Trees:** the genus-rank rows of the [species priors]"
        f"(../reference/species-priors/README.md) (`shares_by_city.csv`): {all_trees:,} "
        f"genus-identified inventory trees in {n_cities} cities "
        f"({', '.join(f'{k} {v}' for k, v in sorted(per_region.items()))}). Each source keeps "
        "its own licence; see the priors' [ATTRIBUTION](../reference/species-priors/"
        "ATTRIBUTION.md). The cities are mostly in Europe, Australia and North America, so "
        "the order below reflects those street-tree populations.",
        "- **Library:** `vegetation/library/models.json` (which models list which species or "
        "genus) and `vegetation/library/taxa.json` (genus → crown form → archetype), resolved "
        "as the build does (ADR 0091).",
        f"- **Family:** the GBIF Backbone Taxonomy ({GBIF_BACKBONE_DOI}, CC BY 4.0), "
        "matched by genus name through the GBIF species-match API; cached in "
        "[vegetation-genus-family.csv](vegetation-genus-family.csv)"
        + (f" ({no_family} genera without a match)." if no_family else "."),
        "",
        "## Status",
        "",
        "- **own:** a library model lists the genus or one of its species.",
        "- **stand-in:** the genus's crown form has models, so another genus's model is "
        "drawn (shown as form → models).",
        "- **form only:** the genus has a crown form but no archetype yet; the tree keeps its "
        "crown-shape archetype.",
        "- **unmapped:** the genus is not in `taxa.json`; the tree is drawn by crown shape alone.",
        "",
        f"A genus is listed for a **region** (continent) when it is at least "
        f"{REGION_MIN_SHARE:.0%} of the genus-identified trees of that region's cities, "
        "averaged with each city weighted equally.",
        "",
        "| Status | Genera | Trees | Share |",
        "|---|---:|---:|---:|",
    ]
    for s in STATUS_ORDER:
        lines.append(f"| {s} | {gen[s]} | {by[s]:,} | {100 * by[s] / all_trees:.1f}% |")
    lines += [
        "",
        f"## Top {TOP_ROWS} genera",
        "",
        "| # | Genus | Family | Share | Cum. | Cities | Regions | Status | Model or stand-in"
        " | Gap |",
        "|---:|---|---|---:|---:|---:|---|---|---|---|",
    ]
    for r in rows[:TOP_ROWS]:
        lines.append(
            f"| {r['rank']} | *{r['genus']}* | {r['family']} | {r['share_pct']:.2f}% | "
            f"{r['cumulative_pct']:.1f}% | {r['cities']} | {r['regions']} | {r['status']} | "
            f"{r['model_or_stand_in']} | {r['gap']} |"
        )
    lines += [
        "",
        "Gap: what the genus lacks: its own model (stand-in), a model and an archetype "
        "(form only), or a crown form first (unmapped).",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
