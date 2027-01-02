# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measured building-style statistics from built products, for the regional building-style
survey (``docs/reference/building-styles/``, ADR 0114).

For each product given, reads ``metadata/features.parquet`` and writes, per site and per
archetype (ADR 0075):

- the number of buildings and their share;
- height, eaves height and footprint area (P10, P50, P90), and storeys estimated from the
  eaves height;
- roof-form shares of the roofer LoD2.2 buildings (the plane-count classes of
  ``building_stats.roof_form``, which are not a semantic classification);
- the observed roof colours: shares by colour family and a clustered palette.

Roof colours in a product are *toned* by the style's ``building.roof_tone`` (issue #31). This
script undoes the tone approximately (HLS lightness and saturation divided back), so the
colours are close to what the orthophoto showed. Light roofs lose a little chroma on the way
(the tone caps it), so pale colours come out slightly greyer than measured.

    pixi run python scripts/catalogue/building_style_stats.py --out DIR <label>=<product dir> ...

``--out`` receives ``measured.json`` and ``measured.md``. Output is deterministic.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from building_stats import FORMS, roof_form

STOREY_M = 3.0  # eaves height per storey, for the estimate only
FAMILIES = (
    "white or light grey",
    "mid grey",
    "dark grey or black",
    "red, terracotta or orange",
    "brown",
    "tan or cream",
    "green",
    "blue or blue-grey",
    "other",
)
MIN_ROWS = 30  # archetypes with fewer buildings are reported as counts only


def hex_rgb(h: str) -> tuple[float, float, float]:
    return int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255


def rgb_hex(rgb: Any) -> str:
    r, g, b = (round(255 * min(max(float(v), 0.0), 1.0)) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def untone(h: str, tone: dict[str, float] | None) -> tuple[float, float, float]:
    """The colour before ``roof_tone`` was applied, approximately."""
    r, g, b = hex_rgb(h)
    if not tone:
        return r, g, b
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    light = min(light / float(tone.get("lightness", 1.0)), 1.0)
    sat = min(sat / float(tone.get("saturation", 1.0)), 1.0)
    return colorsys.hls_to_rgb(hue, light, sat)


def family(rgb: tuple[float, float, float]) -> str:
    hue, light, sat = colorsys.rgb_to_hls(*rgb)
    chroma = max(rgb) - min(rgb)
    if chroma < 0.08 or sat < 0.10:
        if light >= 0.62:
            return FAMILIES[0]
        return FAMILIES[1] if light >= 0.38 else FAMILIES[2]
    deg = hue * 360
    if deg >= 340 or deg < 28:
        return FAMILIES[4] if light < 0.30 else FAMILIES[3]
    if deg < 70:
        return FAMILIES[4] if light < 0.30 else FAMILIES[5]
    if deg < 170:
        return FAMILIES[6]
    if deg < 265:
        return FAMILIES[7]
    return FAMILIES[8]


def palette(rgb: np.ndarray, k: int = 6, rounds: int = 25) -> list[dict[str, Any]]:
    """A k-colour palette by k-means, started from evenly spaced brightness quantiles so the
    result does not depend on a random seed."""
    if len(rgb) < k:
        return []
    order = np.argsort(rgb.sum(axis=1), kind="stable")
    centres = rgb[order[np.linspace(0, len(rgb) - 1, k).astype(int)]].copy()
    for _ in range(rounds):
        d = ((rgb[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        lab = d.argmin(axis=1)
        for j in range(k):
            if (lab == j).any():
                centres[j] = rgb[lab == j].mean(axis=0)
    d = ((rgb[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
    lab = d.argmin(axis=1)
    out = [
        {"colour": rgb_hex(centres[j]), "share": round(float((lab == j).mean()), 3)}
        for j in range(k)
        if (lab == j).any()
    ]
    return sorted(out, key=lambda e: (-e["share"], e["colour"]))


def quantiles(v: pd.Series) -> list[float] | None:
    v = v.dropna()
    if len(v) == 0:
        return None
    return [round(float(x), 1) for x in np.percentile(v, [10, 50, 90])]


def site_stats(product: Path, styles_dir: Path) -> dict[str, Any]:
    cols = [
        "feature_type", "lod", "height_source", "height_m", "area_m2", "style_profile",
        "reconstruction_params", "roof_colour", "roof_colour_observed", "style_choices",
    ]  # fmt: skip
    d = pd.read_parquet(product / "metadata" / "features.parquet", columns=cols)
    b = d[d.feature_type == "building"].copy()
    profile = str(b.style_profile.iloc[0]) if len(b) else ""
    tone = None
    style_file = styles_dir / f"{profile.split('@')[0]}.json"
    if style_file.is_file():
        tone = json.loads(style_file.read_text(encoding="utf-8"))["building"].get("roof_tone")
    choices = b.style_choices.map(lambda s: json.loads(s) if isinstance(s, str) and s else {})
    b["archetype"] = choices.map(lambda c: c.get("archetype") or "not recorded")
    params = b.reconstruction_params.map(
        lambda s: json.loads(s) if isinstance(s, str) and s else {}
    )
    roofer = (b.lod == "LoD2.2") & (b.height_source == "lidar_roofer")
    b["form"] = [roof_form(p) if ok else None for p, ok in zip(params, roofer, strict=True)]
    b["eaves_m"] = [
        (p["rf_h_roof_min"] - p["rf_h_ground"])
        if ok and p.get("rf_h_roof_min") is not None and p.get("rf_h_ground") is not None
        else np.nan
        for p, ok in zip(params, roofer, strict=True)
    ]
    out: dict[str, Any] = {
        "product": product.name,
        "style_profile": profile,
        "roof_tone_undone": tone,
        "buildings": len(b),
        "archetypes": {},
    }
    groups = [("all", b)] + [(str(a), g) for a, g in sorted(b.groupby("archetype"))]
    for name, g in groups:
        entry: dict[str, Any] = {"n": len(g), "share": round(len(g) / max(len(b), 1), 4)}
        if len(g) >= MIN_ROWS:
            entry["height_m_p10_p50_p90"] = quantiles(g.height_m)
            entry["eaves_m_p10_p50_p90"] = quantiles(g.eaves_m)
            entry["footprint_m2_p10_p50_p90"] = quantiles(g.area_m2)
            eaves = g.eaves_m.dropna()
            if len(eaves) >= MIN_ROWS:
                st = np.clip(np.round(eaves / STOREY_M), 1, None).astype(int)
                top = st.value_counts(normalize=True).sort_index()
                entry["storeys_estimated"] = {str(k): round(float(v), 3) for k, v in top.items()}
            forms = g.form.dropna()
            if len(forms) >= MIN_ROWS:
                entry["roof_forms_n"] = len(forms)
                entry["roof_forms"] = {
                    f: round(float((forms == f).mean()), 3) for f in FORMS if (forms == f).any()
                }
            obs = g[g.roof_colour_observed.fillna(False).astype(bool)].roof_colour.dropna()
            if len(obs) >= MIN_ROWS:
                rgb = np.array([untone(h, tone) for h in obs])
                fam = pd.Series([family(tuple(c)) for c in rgb])
                entry["roof_colours_n"] = len(obs)
                entry["roof_colour_families"] = {
                    f: round(float((fam == f).mean()), 3) for f in FAMILIES if (fam == f).any()
                }
                entry["roof_palette"] = palette(rgb)
        out["archetypes"][name] = entry
    return out


def markdown(stats: dict[str, Any]) -> str:
    lines: list[str] = []
    for label, s in stats.items():
        lines += [
            f"### {label}",
            "",
            f"Product `{s['product']}`, style `{s['style_profile']}`, {s['buildings']:,} buildings.",  # noqa: E501
            "",
            "| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | "
            "Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |",
            "|---|---:|---:|---|---:|---|---|---|",
        ]
        for name, e in s["archetypes"].items():
            h = e.get("height_m_p10_p50_p90")
            a = e.get("footprint_m2_p10_p50_p90")
            ev = e.get("eaves_m_p10_p50_p90")
            forms = "; ".join(f"{k} {100 * v:.0f}%" for k, v in e.get("roof_forms", {}).items())
            fams = "; ".join(
                f"{k} {100 * v:.0f}%"
                for k, v in sorted(e.get("roof_colour_families", {}).items(), key=lambda t: -t[1])
            )
            lines.append(
                f"| {name} | {e['n']:,} | {100 * e['share']:.1f}% | "
                f"{' / '.join(map(str, h)) if h else '–'} | {ev[1] if ev else '–'} | "
                f"{' / '.join(f'{x:.0f}' for x in a) if a else '–'} | {forms or '–'} | {fams or '–'} |"  # noqa: E501
            )
        pal = s["archetypes"]["all"].get("roof_palette")
        if pal:
            cells = ", ".join(f"`{p['colour']}` {100 * p['share']:.0f}%" for p in pal)
            lines += ["", f"Roof palette, all buildings (tone undone): {cells}."]
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("products", nargs="+", metavar="LABEL=DIR")
    args = ap.parse_args(argv)
    styles_dir = Path(__file__).resolve().parents[2] / "styles"
    stats = {}
    for arg in args.products:
        label, path = arg.split("=", 1)
        stats[label] = site_stats(Path(path).expanduser(), styles_dir)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "measured.json").write_text(
        json.dumps(stats, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (args.out / "measured.md").write_text(markdown(stats), encoding="utf-8")
    sys.stderr.write(f"wrote {args.out / 'measured.json'} and measured.md\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
