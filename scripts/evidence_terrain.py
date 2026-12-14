# SPDX-License-Identifier: AGPL-3.0-or-later
"""M5 evidence: docs/evidence/m5/terrain.md and docs/evidence/m5/road-alignment.jpg.

Reads the built product (``tiles`` stage output) and the canonical features:

    pixi run python scripts/evidence_terrain.py [--work DIR]

- per-level tile counts, measured geometric errors and sizes; the LiDAR ground check
  and the anchor height check (from ``terrain_qa.json``);
- the ortho-on-terrain alignment at 20 road points (``three_dgeo_tiles.terrain.align``),
  with a contact sheet of 30 m texture crops read back from the L3 GLBs: the Overture
  centreline in red, the estimated road axis in cyan.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.config import data_dir
from three_dgeo_tiles.crs import make_anchor, vertical_transformer
from three_dgeo_tiles.terrain.align import (
    TileTexture,
    alignment_report,
    road_points,
)
from three_dgeo_tiles.tiles.grid import Grid

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "evidence" / "m5"
PANEL_M, PANEL_PX = 30.0, 150


def latest(stage_root: Path) -> Path:
    dirs = sorted(stage_root.glob("*/_stage.json"), key=lambda p: p.stat().st_mtime)
    if not dirs:
        raise SystemExit(f"no finished stage under {stage_root}")
    return dirs[-1].parent


def contact_sheet(tiles: Path, transport: Path, aoi: Any, anchor: Any, grid: Grid,
                  report: dict[str, Any]) -> Image.Image:  # fmt: skip
    pts = road_points(transport, aoi, 20)
    by_id = {p["feature_id"]: p for p in report["points"]}
    cols = 5
    rows = (len(pts) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * PANEL_PX, rows * PANEL_PX), "white")
    cache: dict[str, TileTexture] = {}
    half = PANEL_M / 2
    k = np.linspace(-half, half, PANEL_PX)
    size = grid.cell_size(grid.max_level)
    for i, p in enumerate(pts):
        xs, ys = np.meshgrid(p.x + k, p.y - k)  # north up
        rgb = np.zeros((*xs.shape, 3))
        ix, iy = np.floor(xs / size).astype(int), np.floor(ys / size).astype(int)
        for cx, cy in set(zip(ix.ravel().tolist(), iy.ravel().tolist(), strict=True)):
            cell = grid.cell_at(grid.max_level, (cx + 0.5) * size, (cy + 0.5) * size)
            if cell.path not in cache:
                cache[cell.path] = TileTexture(tiles / f"{cell.path}.glb", anchor)
            sel = (ix == cx) & (iy == cy)
            rgb[sel] = cache[cell.path].rgb(xs[sel], ys[sel])
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        px = PANEL_PX / PANEL_M

        def to_px(
            x: float, y: float, cx: float = p.x, cy: float = p.y, scale: float = px
        ) -> tuple[float, float]:
            return ((x - cx + half) * scale, (cy + half - y) * scale)

        off = by_id[p.feature_id]["offset_m"]
        rx, ry = p.ty, -p.tx  # right of travel (positive offsets)
        lines = [(0.0, (255, 40, 40))] + ([] if off is None else [(off, (0, 230, 255))])
        for shift, colour in lines:
            a = to_px(p.x + shift * rx - 14 * p.tx, p.y + shift * ry - 14 * p.ty)
            b = to_px(p.x + shift * rx + 14 * p.tx, p.y + shift * ry + 14 * p.ty)
            d.line([a, b], fill=colour, width=1)
        label = "n/a" if off is None else f"{off:+.2f} m"
        d.text((3, 2), f"{i + 1}: {label}", fill=(255, 255, 0))
        sheet.paste(img, ((i % cols) * PANEL_PX, (i // cols) * PANEL_PX))
    return sheet


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, default=None)
    args = ap.parse_args()
    work = args.work or data_dir() / "work" / "kaiapoi-poc"
    product = latest(work / "tiles")
    transport = latest(work / "features") / "transport.parquet"
    tiles = product / "layers" / "terrain" / "tiles"
    aoi = load_aoi(REPO / "aoi.geojson", "kaiapoi-poc")
    c = aoi.nztm.centroid
    anchor = make_anchor(c.x, c.y, vertical_transformer())
    grid = Grid.load()
    report = alignment_report(tiles, transport, aoi.nztm, anchor, grid)
    OUT.mkdir(parents=True, exist_ok=True)
    contact_sheet(tiles, transport, aoi.nztm, anchor, grid, report).save(
        OUT / "road-alignment.jpg", quality=85, optimize=True
    )
    (OUT / "road-alignment.json").write_text(json.dumps(report, indent=1) + "\n")
    qa = json.loads((product / "layers" / "terrain" / "terrain_qa.json").read_text())
    ok = alignment_pass(report)
    (OUT / "terrain.md").write_text(markdown(qa, report, ok), encoding="utf-8")
    if not ok:
        raise SystemExit("road alignment criterion not met (see docs/evidence/m5/terrain.md)")


#: Ortho-on-terrain criterion (ADR 0015): Overture/OSM centrelines are themselves
#: accurate to about 1-2 m, so the texture's road centre must agree within that. A
#: point where no road edge is found (e.g. under tree shadow) is n/a, not a failure,
#: but at least ALIGN_MEASURED_MIN of the 20 must be measurable.
ALIGN_MEDIAN_MAX_M = 1.0
ALIGN_WITHIN_2M_MIN = 18
ALIGN_MEASURED_MIN = 18


def alignment_pass(report: dict[str, Any]) -> bool:
    return (
        report["n"] == 20
        and report["measured"] >= ALIGN_MEASURED_MIN
        and report["median_abs_offset_m"] <= ALIGN_MEDIAN_MAX_M
        and report["within_2m"] >= ALIGN_WITHIN_2M_MIN
        and report["uv_fit_max_px"] < 0.01
    )


def markdown(qa: dict[str, Any], rep: dict[str, Any], ok: bool) -> str:
    g, a, t = qa["lidar_ground"], qa["anchor_check"], qa["thresholds"]
    lines = [
        "# M5 terrain evidence (Kaiapoi POC AOI)",
        "",
        "Generated by `scripts/evidence_terrain.py` from the built product.",
        "",
        "## Tiles and measured geometric error",
        "",
        "| Level | Tiles | Triangles | Measured error max (m) | median (m) | Largest GLB (bytes) |",
        "|---|---|---|---|---|---|",
    ]
    for lv, v in sorted(qa["levels"].items()):
        lines.append(
            f"| L{lv} | {v['tiles']} | {v['triangles']:,} | {v['measured_error_max_m']} "
            f"| {v['measured_error_median_m']:.3f} | {v['glb_bytes_max']:,} |"
        )
    lines += [
        "",
        "## L3 terrain against LiDAR ground points (class 2, inside the AOI)",
        "",
        f"- Points: {g['points']:,} ({g['points_outside_mesh']} outside the mesh)",
        f"- RMSE **{g['rmse_m']} m** (threshold {t['rmse_m']} m); "
        f"P95 of |residual| **{g['p95_abs_m']} m** (threshold {t['p95_m']} m)",
        f"- Bias (mesh minus point) {g['bias_m']} m; P50 {g['p50_abs_m']} m; "
        f"P99 {g['p99_abs_m']} m",
        f"- Result: **{'PASS' if qa.get('pass') else 'FAIL'}**",
        "",
        "## Height at the anchor",
        "",
        f"- Tile {a['tile']}: DEM H = {a['dem_H_m']} m, mesh H = {a['mesh_H_m']} m (NZVD2016)",
        f"- Geoid separation N = {a['geoid_N_m']} m; mesh ellipsoidal h = "
        f"{a['mesh_h_ellipsoidal_m']} m; h - DEM = **{a['h_minus_dem_m']} m**",
        "",
        "## Ortho on terrain: 20 road points",
        "",
        "Texture read back from the L3 GLBs. `road-alignment.jpg`: 30 m crops, Overture "
        "centreline red, measured road-surface centre cyan.",
        "",
        f"- UV fit residual: {rep['uv_fit_max_px']} texels",
        f"- Measured {rep['measured']}/20 (no road edge found at the rest: n/a); "
        f"median |offset| **{rep['median_abs_offset_m']:.2f} m** "
        f"(limit {ALIGN_MEDIAN_MAX_M} m); within 1 m: {rep['within_1m']}/20; "
        f"within 2 m: **{rep['within_2m']}/20** (minimum {ALIGN_WITHIN_2M_MIN}); "
        f"max {rep['max_abs_offset_m']:.2f} m",
        f"- Result: **{'PASS' if ok else 'FAIL'}**",
        "",
        "| # | Tile | Class | Offset (m) | Surface width (m) |",
        "|---|---|---|---|---|",
    ]
    for i, q in enumerate(rep["points"], 1):
        lines.append(
            f"| {i} | {q['tile']} | {q['class']} | {q['offset_m']} | {q['surface_width_m']} |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
