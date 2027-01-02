# SPDX-License-Identifier: AGPL-3.0-or-later
"""Context report and contact sheet (Phase 2 plan B1): what a reviewer reads first."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import geopandas as gpd

from three_dgeo_tiles.context.labels import LABELS

#: One colour per label (and grey for unknown), fixed so maps compare across sites.
COLOURS: dict[str, str] = {
    "compact_highrise": "#67001f",
    "compact_midrise": "#b2182b",
    "compact_lowrise": "#ef6548",
    "open_midrise": "#fd8d3c",
    "open_lowrise": "#fdd49e",
    "large_lowrise": "#807dba",
    "sparse_built": "#fff7bc",
    "green_open": "#a1d99b",
    "woodland": "#238b45",
    "agricultural": "#d9f0a3",
    "scrub_bare": "#e3c99a",
    "water": "#4292c6",
    "paved_open": "#969696",
    "unknown": "#ffffff",
}
METRIC_MAPS = (
    ("bldg_coverage", "Building coverage", "viridis", (0.0, 0.6)),
    ("bldg_height_median_m", "Median building height (m)", "magma", (0.0, 25.0)),
    ("canopy_cover", "Canopy cover", "Greens", (0.0, 1.0)),
    ("impervious_share", "Impervious share (buildings + roads)", "Greys", (0.0, 1.0)),
)


def contact_sheet(
    cells: gpd.GeoDataFrame, blocks: gpd.GeoDataFrame, path: Path, title: str
) -> None:
    """Dominant label (cells, blocks), confidence and four metrics, as one PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    fig, axes = plt.subplots(2, 4, figsize=(20, 10.5), dpi=110)
    for ax, gdf, name in (
        (axes[0, 0], cells, "Cells (100 m)"),
        (axes[0, 1], blocks, "Street blocks"),
    ):
        gdf.plot(
            ax=ax, color=[COLOURS[x] for x in gdf["label"]], edgecolor="#555555", linewidth=0.1
        )
        ax.set_title(f"{name}: most probable context")
    cells.plot(ax=axes[0, 2], column="confidence", cmap="RdYlGn", vmin=0, vmax=1, legend=True,
               legend_kwds={"shrink": 0.6})  # fmt: skip
    axes[0, 2].set_title("Cells: confidence")
    for ax, (col, label, cmap, (lo, hi)) in zip(
        [axes[0, 3], *axes[1, :]], METRIC_MAPS, strict=False
    ):
        cells.plot(ax=ax, column=col, cmap=cmap, vmin=lo, vmax=hi, legend=True,
                   legend_kwds={"shrink": 0.6}, missing_kwds={"color": "#eeeeee"})  # fmt: skip
        ax.set_title(f"Cells: {label}")
    ax = axes[1, 3]
    ax.axis("off")
    present = [
        k
        for k in (*LABELS, "unknown")
        if (cells["label"] == k).any() or (blocks["label"] == k).any()
    ]
    ax.legend(handles=[Patch(facecolor=COLOURS[k], edgecolor="#555555", label=k) for k in present],
              loc="center", fontsize=12, title="Context", title_fontsize=13)  # fmt: skip
    for a in axes.flat:
        a.set_xticks([])
        a.set_yticks([])
    fig.suptitle(
        f"{title}: context layer (analysis only; no style or geometry changes)", fontsize=15
    )
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def _table(rows: list[list[str]], head: list[str]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out


def _fmt(v: Any, nd: int = 2) -> str:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return "–" if f != f else f"{f:.{nd}f}"


def report_markdown(
    aoi_id: str, cells: gpd.GeoDataFrame, blocks: gpd.GeoDataFrame, qa: Mapping[str, Any]
) -> str:
    lines = [
        f"# Context layer: {aoi_id}",
        "",
        "Analysis only (Phase 2 plan B1, ADR 0055): no geometry or style changes.",
        "",
        "Each unit has a probability mixture over the context labels (`p_<label>`), the most probable `label`, the runner-up `label_2` and a `confidence` (the top probability's margin over the second, less the share of missing LiDAR).",  # noqa: E501
        "",
    ]
    for name, gdf in (("Cells (100 m)", cells), ("Street blocks", blocks)):
        q = qa["cells" if gdf is cells else "blocks"]
        lines += [
            f"## {name}",
            "",
            f"- **Units:** {q['units']}.",
            f"- **Median confidence:** {_fmt(q['confidence_median'])}; below 0.3: {_fmt(100 * (q['low_confidence_share'] or 0), 0)}%.",  # noqa: E501
            "",
        ]
        rows = []
        for label in sorted(q["labels"], key=lambda k: -q["area_share"].get(k, 0)):
            sel = gdf[gdf["label"] == label]
            rows.append(
                [
                    f"`{label}`",
                    str(q["labels"][label]),
                    f"{100 * q['area_share'].get(label, 0):.1f}%",
                    _fmt(sel["confidence"].median()),
                    _fmt(sel["bldg_coverage"].median()),
                    _fmt(sel["bldg_height_median_m"].median(), 1),
                    _fmt(sel["canopy_cover"].median()),
                    _fmt(sel["impervious_share"].median()),
                ]
            )
        lines += _table(
            rows,
            ["Label", "Units", "Area", "Confidence", "Bldg coverage", "Bldg height (m)",
             "Canopy", "Impervious"],
        )  # fmt: skip
        lines.append("")
    lines += [
        "## Files",
        "",
        "- `context_cells.parquet` / `.gpkg`, `context_blocks.parquet` / `.gpkg`: one row per unit, in the region's CRS. Raw metrics, `*_pct` (percentile rank within this AOI), `p_<label>`, `label`, `label_2`, `confidence`.",  # noqa: E501
        "- `context_sheet.png`: maps of the labels, the confidence and four metrics.",
        "",
    ]
    agree = [
        (n, qa[k].get("lcz_agreement") or {}) for n, k in (("Cells", "cells"), ("Blocks", "blocks"))
    ]
    if any(a.get("units") for _, a in agree):
        lines += ["## Check against the Local Climate Zones map (ADR 0058)", ""]
        for name, a in agree:
            if a.get("units"):
                lines.append(
                    f"- **{name}:** {a['units']} units; the label matches the majority LCZ "
                    f"(mapped to the nearest label) in {_fmt(100 * a['top1'], 0)}%, and the label "
                    f"or runner-up in {_fmt(100 * a['top2'], 0)}%."
                )
        pairs = list(agree[0][1].get("top_pairs", {}).items())[:8]
        lines += ["", "Most common pairs (cells): " + "; ".join(f"{k} ({v})" for k, v in pairs), ""]
    sources = qa.get("sources") or []
    if sources:
        lines += ["## Global sources", ""]
        for src in sources:
            lines += [f"- `{src['source_id']}` ({src['licence']}): {src['attribution']}"]
        lines.append("")
    else:
        lines += [
            "No global raster sources in the lock: no `wc_*`, `lcz_*` or `forest_*` columns.",
            "",
        ]
    return "\n".join(lines)
