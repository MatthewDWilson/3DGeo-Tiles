# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shrink viewer screenshots into small evidence PNGs for docs/evidence/<milestone>/.

    pixi run python scripts/evidence_png.py <screenshot_dir> docs/evidence/m2 [--width 960]

Each PNG is resized to ``--width`` (aspect kept) and quantised to 256 colours.
Exits non-zero if the output directory's PNGs exceed ``--budget-mb`` (default 2).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--budget-mb", type=float, default=2.0)
    a = ap.parse_args()
    a.dst.mkdir(parents=True, exist_ok=True)
    for src in sorted(a.src.glob("*.png")):
        im = Image.open(src).convert("RGB")
        h = round(im.height * a.width / im.width)
        im = im.resize((a.width, h), Image.Resampling.LANCZOS)
        im = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        im.save(a.dst / src.name, optimize=True)
    total = sum(p.stat().st_size for p in a.dst.glob("*.png"))
    sys.stderr.write(f"{a.dst}: {total / 1e6:.2f} MB of PNG\n")
    return 0 if total <= a.budget_mb * 1e6 else 1


if __name__ == "__main__":
    raise SystemExit(main())
