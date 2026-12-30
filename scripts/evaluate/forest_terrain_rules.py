# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare rules for the ground under trees where no LiDAR exists (v1.0 plan V5b).

``score_terrain.py`` scores one model at a time. This script compares ways to choose
between two: GEDTM30, and Copernicus GLO-30 corrected by the canopy height map (ADR 0097)
with a canopy share. The rule under test takes the lower of the two where the smoothed
canopy map is above a threshold, and GEDTM30 elsewhere. No product uses it: the owner
decided against mixing two sources (ADR 0097).

``site`` measures one site against its LiDAR and writes a JSON; ``table`` reads those of
several sites and fits each rule's share on the other sites, so that no site is scored
with a share chosen on it.

    python scripts/evaluate/forest_terrain_rules.py site --ground G.tif --surface S.tif \\
        --gedtm30 D.tif --glo30 C.tif --canopy H.tif --json site.json
    python scripts/evaluate/forest_terrain_rules.py table site-a.json site-b.json ...
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.ndimage import uniform_filter

sys.path.insert(0, str(Path(__file__).parent))
import score_terrain as st
import tapajos_lidar as tl

BLOCK_M = 30.0
#: A canopy share of the corrected model: 0.70 to 1.50.
SHARES = [round(0.70 + 0.05 * i, 2) for i in range(17)]
#: The canopy height above which the rule applies (m).
THRESHOLDS = (3.0, 10.0)
#: Classes of 30 m block by the share of their LiDAR cells with something above 2 m.
FOREST, OPEN = 0.80, 0.05


def lower_under_canopy(
    gedtm30: np.ndarray, corrected: np.ndarray, canopy: np.ndarray, above_m: float, res: float
) -> np.ndarray:
    """The lower of the two models where the canopy map, averaged over 30 m, is above
    ``above_m``; ``gedtm30`` elsewhere."""
    size = max(3, round(BLOCK_M / res) | 1)
    smooth = uniform_filter(np.nan_to_num(canopy).astype(np.float32), size)
    return np.where(smooth > above_m, np.minimum(gedtm30, corrected), gedtm30)


def summary(error: np.ndarray, which: np.ndarray) -> dict[str, float] | None:
    e = error[which & np.isfinite(error)]
    if e.size < 20:
        return None
    return {
        "blocks": int(e.size),
        "median": round(float(np.median(e)), 2),
        "rmse": round(float(np.sqrt(np.mean(e**2))), 2),
    }


def measure(a: argparse.Namespace) -> dict[str, Any]:
    grid = st.grid_of(a.ground)
    n = round(BLOCK_M / grid.res)
    ground, surface = tl.read(a.ground), tl.read(a.surface)
    offset = st.offset_grid(grid) + a.reference_shift_m

    def block(x: np.ndarray) -> np.ndarray:
        return st.blocks(x, n, a.min_share)

    ged = st.warp(a.gedtm30, grid, 1.0) + offset
    models = {k: v + offset for k, v in st.corrected(a.glo30, a.canopy, SHARES, grid).items()}
    canopy = st.warp(a.canopy, grid)
    height = surface - ground
    cover = block(np.where(np.isfinite(height), (height > 2).astype(np.float32), np.nan))
    tall = block(height)
    classes = {
        "all": np.isfinite(cover),
        "open": cover < OPEN,
        "forest": (cover > FOREST) & (tall > 3),
    }

    def rows(model: np.ndarray) -> dict[str, Any]:
        e = block(model - ground)
        return {k: summary(e, which) for k, which in classes.items()}

    forest = classes["forest"]
    return {
        "canopy_m": {
            "lidar": round(float(np.nanmedian(tall[forest])), 1),
            "map": round(float(np.nanmedian(block(canopy)[forest])), 1),
        },
        "gedtm30": rows(ged),
        "corrected": {str(k): rows(v) for k, v in models.items()},
        "lower": {
            f"{t:g}": {
                str(k): rows(lower_under_canopy(ged, v, canopy, t, grid.res))
                for k, v in models.items()
            }
            for t in THRESHOLDS
        },
    }


def held_out(errors: dict[str, dict[str, float]], site: str) -> tuple[str, float]:
    """The share with the least mean error over the other sites, and its error at ``site``."""
    others = [v for k, v in errors.items() if k != site]
    share = min(errors[site], key=lambda s: sum(o[s] for o in others))
    return share, errors[site][share]


def table(sites: dict[str, Any]) -> dict[str, Any]:
    rules = {"corrected": {s: d["corrected"] for s, d in sites.items()}}
    for t in THRESHOLDS:
        rules[f"lower, canopy over {t:g} m"] = {s: d["lower"][f"{t:g}"] for s, d in sites.items()}
    out: dict[str, Any] = {}
    for name, by_site in rules.items():
        errors = {s: {k: v["forest"]["rmse"] for k, v in d.items()} for s, d in by_site.items()}
        chosen = {s: held_out(errors, s) for s in errors}
        out[name] = {
            "held_out": {s: {"share": float(k), "rmse": e} for s, (k, e) in chosen.items()},
            "held_out_mean": round(float(np.mean([e for _, e in chosen.values()])), 2),
        }
    out["gedtm30_mean"] = round(
        float(np.mean([d["gedtm30"]["forest"]["rmse"] for d in sites.values()])), 2
    )
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("site", help="measure one site against its LiDAR")
    for name in ("ground", "surface", "gedtm30", "glo30", "canopy", "json"):
        s.add_argument(f"--{name}", type=Path, required=True)
    s.add_argument("--reference-shift-m", type=float, default=0.0)
    s.add_argument("--min-share", type=float, default=0.6, help="share of a block with ground")
    t = sub.add_parser("table", help="score each rule with its share fitted on the other sites")
    t.add_argument("sites", type=Path, nargs="+")
    a = p.parse_args(argv)
    if a.cmd == "site":
        a.json.write_text(json.dumps(measure(a), indent=1) + "\n")
    else:
        doc = table({f.stem: json.loads(f.read_text()) for f in a.sites})
        sys.stdout.write(json.dumps(doc, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
