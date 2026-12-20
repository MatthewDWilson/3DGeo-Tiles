# SPDX-License-Identifier: AGPL-3.0-or-later
"""Share tables for the buildings catalogue (``docs/catalogue/buildings.md``).

For each product given, reads ``metadata/features.parquet`` and prints Markdown tables:

- **Levels:** buildings by how they were made: official, roofer LoD2.2, roofer LoD1.2, LoD1
  extrusion, a newer footprint record, procedural, or flagged as not observed.
- **Roof forms** of the roofer LoD2.2 buildings, from roofer's own attributes in
  ``reconstruction_params`` (``rf_roof_type``, ``rf_roof_planes``, ``rf_ridgelines``). This
  classification is for the catalogue only; products do not store a roof form.
- **Appearance:** share of roof colours observed in the orthophoto, and of buildings with
  ``synthetic_appearance`` = 1.

    pixi run python scripts/catalogue/building_stats.py <label>=<product dir> ...
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import pandas as pd

LEVELS = ["official", "LoD2.2", "LoD1.2", "LoD1", "newer record", "procedural", "not observed"]
FORMS = ["flat", "stepped flat", "shed", "gable", "hip", "pyramid", "complex"]


def roof_form(params: dict) -> str | None:
    """flat, stepped flat, shed, gable, hip, pyramid or complex, from roofer's attributes."""
    kind = params.get("rf_roof_type")
    planes = params.get("rf_roof_planes") or 0
    ridges = params.get("rf_ridgelines") or 0
    if kind == "horizontal":
        return "flat"
    if kind == "multiple horizontal":
        return "stepped flat"
    if kind != "slanted":
        return None
    if planes <= 1:
        return "shed"
    if planes == 2:
        return "gable"
    if planes <= 4:
        return "hip" if ridges >= 1 else "pyramid"
    return "complex"


def level(row: pd.Series) -> str:
    hs, method = row.height_source, str(row.reconstruction_method)
    if hs == "official":
        return "official"
    if hs == "procedural":
        return "procedural"
    if hs == "not_observed":
        return "not observed"
    if method.startswith("footprint record edited"):
        return "newer record"
    return str(row.lod)


def pct(n: int, total: int) -> str:
    return f"{100 * n / total:.1f}%" if total and n else "–"


def main() -> None:
    cols = [
        "feature_type",
        "lod",
        "height_source",
        "reconstruction_method",
        "reconstruction_params",
        "roof_colour_observed",
        "synthetic_appearance",
    ]
    rows_l, rows_f, rows_a = [], [], []
    for arg in sys.argv[1:]:
        label, path = arg.split("=", 1)
        d = pd.read_parquet(Path(path) / "metadata" / "features.parquet", columns=cols)
        b = d[d.feature_type == "building"]
        n = len(b)
        lev = collections.Counter(level(r) for r in b.itertuples())
        forms: collections.Counter[str] = collections.Counter()
        for r in b.itertuples():
            if r.lod == "LoD2.2" and r.height_source == "lidar_roofer" and r.reconstruction_params:
                f = roof_form(json.loads(r.reconstruction_params))
                if f:
                    forms[f] += 1
        nf = sum(forms.values())
        cells_l = " | ".join(pct(lev[k], n) for k in LEVELS)
        cells_f = " | ".join(pct(forms[k], nf) for k in FORMS)
        rows_l.append(f"| {label} | {n:,} | {cells_l} |")
        rows_f.append(f"| {label} | {nf:,} | {cells_f} |")
        obs = b.roof_colour_observed.fillna(False).astype(bool).mean()
        syn = (b.synthetic_appearance == 1).mean()
        rows_a.append(f"| {label} | {100 * obs:.1f}% | {100 * syn:.1f}% |")
    out = [
        "| Site | Buildings | " + " | ".join(LEVELS) + " |",
        "|---|---:|" + "---:|" * len(LEVELS),
        *rows_l,
        "",
        "| Site | roofer LoD2.2 | " + " | ".join(FORMS) + " |",
        "|---|---:|" + "---:|" * len(FORMS),
        *rows_f,
        "",
        "| Site | Roof colour observed | synthetic_appearance = 1 |",
        "|---|---:|---:|",
        *rows_a,
    ]
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
