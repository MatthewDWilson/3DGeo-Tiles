# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write ``docs/catalogue/vegetation.md``: every tree archetype and instanced detail model,
where each is used, its source and licence, triangles, and an example render.

Inputs: the archetype code (triangles), the style profiles in ``styles/`` (where each
archetype is drawn), a tree library's ``library.json`` (instanced models), and the
render folders written by ``catalogue_renders.py`` (each with ``<key>.json``). Images
are copied to ``docs/catalogue/vegetation/``.

    pixi run python scripts/evaluate/vegetation_catalogue.py <library-dir> \\
        <render-dir> [<render-dir> ...]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from three_dgeo_tiles.vegetation import archetypes as arch
from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, EVERGREEN, SPECIES_ONLY, TREE_MODELS

REPO = Path(__file__).resolve().parents[2]
DOC = REPO / "docs" / "catalogue" / "vegetation.md"
IMG = REPO / "docs" / "catalogue" / "vegetation"

ARCHETYPES: dict[str, tuple[str, str]] = {
    # Shapes as in METHODS §8.8 and ADR 0068.
    "round_broadleaf": (
        "Round broadleaf",
        "Most broadleaf trees: a trunk to 0.45 of the height under an ellipsoid crown.",
    ),
    "conifer": (
        "Conifer",
        "Pines and other conifers: one cone (two stacked cones in high detail).",
    ),
    "columnar": (
        "Columnar",
        "Narrow trees such as poplars: an ellipsoid at 0.6 of the crown radius.",
    ),
    "mangrove": (
        "Mangrove",
        "Mānawa (grey mangrove), inside mapped mangrove areas only: a low, wide "
        "ellipsoid; neighbouring crowns merge.",
    ),
    "palm": (
        "Palm",
        "Washingtonia and Phoenix palms: a bare trunk to 0.84 of the height under a "
        "drooping frond fan.",
    ),
    "desert_broadleaf": (
        "Desert broadleaf",
        "Mesquite, palo verde: a short trunk under a wide, flat, open crown.",
    ),
    "desert_shrub": ("Desert shrub", "A mound from the ground."),
    "columnar_succulent": (
        "Columnar succulent",
        "Saguaro: a green column with two arms, 0.035 × height wide (0.2–0.4 m).",
    ),
}
MODELS: dict[str, str] = {
    "oak_medium": "Oak (EZ-Tree)",
    "ash_medium": "Ash (EZ-Tree)",
    "jacaranda": "Jacaranda (Poly Haven)",
    "cabbage_tree": "Tī kōuka, cabbage tree (generated)",
    "aspen_medium": "Aspen (EZ-Tree)",
    "pine_medium": "Narrow pine (EZ-Tree)",
    "pine_mature": "Mature Monterey pine (EZ-Tree, retuned)",
    "saguaro": "Saguaro (generated)",
    "prickly_pear": "Prickly pear (generated)",
    "ocotillo": "Ocotillo (generated)",
    "creosote": "Creosote bush (EZ-Tree, retuned)",
    "palo_verde": "Palo verde (EZ-Tree, retuned)",
    "mesquite": "Mesquite (EZ-Tree, retuned)",
    "pohutukawa": "Pōhutukawa, spreading dome (EZ-Tree, retuned; retired in library 1.16.0)",
    "pohutukawa_dome": "Pōhutukawa, spreading dome on several trunks (generated)",
    "multistem": "Small multi-stem tree (EZ-Tree, retuned)",
    "weeping": "Weeping tree (EZ-Tree, retuned)",
    "raintree": "Rain tree / flame tree umbrella (EZ-Tree, retuned)",
    "fan_palm": "Fan palm (generated)",
    "feather_palm": "Feather palm (generated)",
    "crownshaft_palm": "Crownshaft palm (generated)",
    "tree_fern": "Tree fern (generated)",
}
TEXTURE_USE: dict[str, str] = {
    "bark.png": "bark of the broadleaf and columnar models",
    "bark_pine.png": "pine bark",
    "bark_cabbage.png": "tī kōuka bark",
    "leaf_broadleaf.png": "broadleaf leaf cards (no model uses it since A3; kept for "
    "exported models with no leaf of their own)",
    "leaf_oak.png": "oak leaf cards",
    "leaf_aspen.png": "aspen leaf cards",
    "leaf_pinnate.png": "ash leaf cards",
    "leaf_fine.png": "fine leaflet cards: palo verde, mesquite, creosote, ocotillo, jacaranda",
    "leaf_succulent.png": "saguaro skin",
    "leaf_pad.png": "prickly pear pads",
    "bark_paloverde.png": "palo verde bark (green)",
    "bark_mesquite.png": "mesquite and creosote bark",
    "bark_ocotillo.png": "ocotillo stems",
    "leaf_fan.png": "fan palm blades",
    "leaf_frond.png": "feather and crownshaft palm fronds",
    "leaf_fern.png": "tree fern fronds",
    "bark_palm.png": "fan and crownshaft palm trunks",
    "bark_phoenix.png": "feather palm trunk",
    "bark_crownshaft.png": "the green crownshaft",
    "bark_fern.png": "tree fern trunk",
    "leaf_needle.png": "pine needle cards",
    "leaf_strap.png": "tī kōuka strap leaves",
}


def _swatch(src: Path, dest: Path) -> None:
    """A 160 px swatch: bark tiled 2 x 2 (to show it repeats), leaves on dark green."""
    from PIL import Image

    im = Image.open(src).convert("RGBA")
    if src.name.startswith("bark"):
        t = Image.new("RGBA", (im.width * 2, im.height * 2))
        for x in (0, im.width):
            for y in (0, im.height):
                t.paste(im, (x, y))
        im = t
    else:
        bg = Image.new("RGBA", im.size, (52, 78, 52, 255))
        bg.alpha_composite(im)
        im = bg
    im.convert("RGB").resize((160, 160), Image.Resampling.LANCZOS).save(dest, quality=85)


def _licence(text: str) -> str:
    """The model's own licence; its textures are listed (and credited) in Textures."""
    for old in ("; textures generated here", "; simplified and leaf cards generated here"):
        text = text.replace(old, "; textures: see Textures" if "cards" not in old else
                            "; simplified here; textures: see Textures")  # fmt: skip
    return text


def _triangles() -> dict[str, tuple[int, int]]:
    out = {}
    for k in arch.KINDS:
        tri = [len(arch.place(k, d, 0.0, 0.0, 0.0, 10.0, 3.0, None).tris) for d in arch.DETAILS]
        out[k] = (tri[0], tri[1])
    return out


def _usage() -> dict[str, list[str]]:
    """Per archetype: the styles and height bands (and rules) that draw it."""
    use: dict[str, list[str]] = {k: [] for k in arch.KINDS}
    bands: dict[str, dict[str, list[str]]] = {k: {} for k in arch.KINDS}  # bands -> styles
    for f in sorted((REPO / "styles").glob("*.json")):
        if f.name == "schema.json":
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        name, tree = doc["id"], doc.get("tree", {})
        lo = 0.0
        per_kind: dict[str, list[str]] = {}
        for top, weights in tree.get("archetype_weights", {}).items():
            band = f"{lo:g}–{top} m" if top != "inf" else f"≥{lo:g} m"
            for k, w in weights.items():
                if w > 0:
                    per_kind.setdefault(k, []).append(f"{band} {w:.0%}")
            lo = float(top) if top != "inf" else lo
        for k, b in per_kind.items():
            bands[k].setdefault(", ".join(b), []).append(f"`{name}`")
        for rule in tree.get("shape_rules", ()):
            use[rule["archetype"]].append(
                f"`{name}` shape rule: ≥{rule['min_height_m']:g} m and crown/height "
                f"≤{rule['max_crown_ratio']:g}"
            )
        for rule in tree.get("context_rules", ()):
            ctxs = ", ".join(rule["when"].get("vegetation_context", ()))
            for w in rule["tree"].get("archetype_weights", {}).values():
                for k in w:
                    entry = f"`{name}` context rule `{rule['id']}` ({ctxs})"
                    if entry not in use[k]:
                        use[k].append(entry)
    for k, groups in bands.items():
        use[k][:0] = [f"{', '.join(n)}: {b}" for b, n in groups.items()]
    use["mangrove"].append("every style: trees inside mapped mangrove areas")
    return use


def _renders(dirs: list[Path]) -> dict[tuple[str, str], tuple[str, dict[str, Any]]]:
    """(key, value) -> (image name in docs, pick record), the first folder winning."""
    IMG.mkdir(parents=True, exist_ok=True)
    out: dict[tuple[str, str], tuple[str, dict[str, Any]]] = {}
    for d in dirs:
        for j in sorted(d.glob("*.json")):
            doc = json.loads(j.read_text(encoding="utf-8"))
            for v, p in sorted(doc["picks"].items()):
                if (doc["key"], v) in out or "image" not in p:
                    continue
                name = f"{d.name}-{p['image']}"
                shutil.copyfile(d / p["image"], IMG / name)
                site = doc.get("aoi") or d.name
                out[(doc["key"], v)] = (name, {**p, "site": site})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("library", type=Path)
    ap.add_argument("renders", type=Path, nargs="+")
    ap.add_argument(
        "--leaf-off",
        type=Path,
        help="Detail renders of a leaf-off build, on trees drawn bare (--where leaf_off=true).",
    )
    ap.add_argument(
        "--leaf-on",
        type=Path,
        help="The same cameras (--picks) on the leaf-on build: the seasons pair shows one tree.",
    )
    a = ap.parse_args()
    lib = json.loads((a.library / "library.json").read_text(encoding="utf-8"))
    tris, use, shots = _triangles(), _usage(), _renders(a.renders)

    def img(key: str, v: str) -> str:
        if (key, v) not in shots:
            return "(no render yet)"
        name, p = shots[(key, v)]
        note = ""
        if name.startswith("show-"):  # a showcase build: every tree drawn as this model
            note = "<br>showcase build (every tree drawn as this model)"
        return f"![{v}](vegetation/{name})<br>{p['site']}, {p['height_m']:.1f} m{note}"

    md = [
        "# Vegetation catalogue",
        "",
        "Every tree form a product can contain: the **archetypes** drawn for every tree in",
        "the merged tiles, and the **instanced detail models** that replace them near the",
        "camera when instancing is on (opt-in, ADR 0082 and 0086). Generated by",
        "`scripts/evaluate/vegetation_catalogue.py`; do not edit by hand.",
        "",
        "## Method",
        "- **Trees come from the LiDAR** ([METHODS §8](../METHODS.md#8-vegetation)): canopy "
        "height model, local maxima as tree tops, watershed crowns. Each tree keeps its "
        "measured height and crown radius.",
        "- **The archetype is drawn from the style** (ADR 0018): weights per height band, "
        "context rules (ADR 0074), shape rules (ADR 0068) and mapped mangroves (ADR 0047). "
        "The crown colour comes from the style's palette for that archetype, and from the "
        "seasonal palette where the style asks for it (ADR 0081). The draw is seeded by the "
        "tree's ID, so every build draws the same.",
        "- **Detail models** (ADR 0086): among the archetype's models, those whose "
        "crown-to-height ratio is closest to the tree's, scaled to its height, with the crown "
        "stretched by at most 30% toward its measured radius (not the saguaro, whose "
        "measured crown is the CHM's blur of a narrow column), and tinted with the same crown "
        "colour as the archetype. Archetypes without a detail model keep their merged mesh "
        "near the camera.",
        "- **Renders** (`scripts/evaluate/catalogue_renders.py`): one representative tree per "
        "form (near the median height of its class, the fewest neighbours, no building in "
        "the line of sight), seen from the south (heading north) at −12° pitch (detail "
        "models: −8°) and a range of 3.2× (detail models: 2.4×) its height, under the "
        "viewer's fixed sun (the March equinox at 11:00 local solar time, ADR 0085), no HDR, "
        "no shadows, in headless Chromium (SwiftShader).",
        "",
        "## Archetypes (merged tiles, every product)",
        "",
        f"All are generated in code (`vegetation/archetypes.py`, AGPL-3.0-or-later). Trees "
        f"from {arch.HIGH_DETAIL_MIN_M:g} m tall get the high-detail mesh. Where it is used: "
        "each style's weights per height band, then its rules.",
        "",
        "| Archetype | Form | Where it is used | Triangles (low / high detail) | Detail model | Example |",  # noqa: E501
        "|---|---|---|---|---|---|",
    ]
    for k in arch.KINDS:
        title, form = ARCHETYPES.get(k, (k, ""))
        models = ", ".join(f"`{m}`" for m in DETAIL_MODELS.get(k, ())) or "none: stays merged"
        where = "<br>".join(use[k]) or "–"
        md.append(
            f"| **{title}** (`{k}`) | {form} | {where} | {tris[k][0]} / {tris[k][1]} | "
            f"{models} | {img('archetype', k)} |"
        )
    md += [
        "",
        f"## Instanced detail models (library `{lib['library']}` {lib['version']})",
        "",
        "All are normalised to a 10 m tree with the trunk base at the origin.",
        "",
        "| Model | Stands in for | Source | Licence | Triangles | Example |",
        "|---|---|---|---|---|---|",
    ]
    for n, m in sorted(lib["models"].items()):
        title = MODELS.get(n, n)
        kind = ", ".join(f"`{k}`" for k, ms in DETAIL_MODELS.items() if n in ms) or "–"
        if n in SPECIES_ONLY:
            shapes = next(m["shapes"] for m in TREE_MODELS if m["name"] == n)
            kind = "species input only (" + ", ".join(f"`{k}`" for k in shapes) + ")"
        md.append(
            f"| **{title}** (`{n}`) | {kind} | {m['source']} | {_licence(m['licence'])} | "
            f"{m['triangles']:,} | {img('detail_model', n)} |"
        )
    md += [
        "",
        "### Textures",
        "",
        "Photo textures come from open images (ADR 0088 and 0089; `scripts/spike_instancing/"
        "make_textures.py`), the others are generated. Leaf textures are neutral (mean "
        f"{lib['leaf_texture_mean']}): each tree's crown colour from the style palette tints "
        "them. Products credit the photo textures in `ATTRIBUTION.md`.",
        "",
        "| Texture | Used for | Source | Licence | Swatch |",
        "|---|---|---|---|---|",
    ]
    for n, rec in sorted(lib["textures"].items()):
        sw = f"tex-{Path(n).stem}.jpg"
        _swatch(a.library / n, IMG / sw)
        if "source" in rec:
            src = f"{rec['description']}. {rec['author']}; [file page]({rec['source']})"
            lic = (
                f"[{rec['licence']}]({rec['licence_url']})"
                if rec.get("licence_url")
                else rec["licence"]
            )
        else:
            src, lic = "generated here", rec["licence"]
        md.append(f"| `{n}` | {TEXTURE_USE.get(n, '')} | {src} | {lic} | ![{n}](vegetation/{sw}) |")
    md += [
        "",
        "Still generated (ADR 0089): the tī kōuka's strap leaves (the open herbarium sheets "
        "show dried brown leaves), and the palo verde and ocotillo bark (no open photo shows "
        "a frontal, uncluttered stem). Photo sources are from anywhere, not only New Zealand; "
        "share-alike images are not used without the owner's approval.",
        "",
    ]
    if a.leaf_off:
        md += [
            "## Seasons",
            "",
            "One tree per deciduous model, seen from the same camera in two builds of the same "
            "site: leaf-on, and with a style that draws the deciduous share leaf-off "
            "(`tree.season.mode: leaf_off`, ADR 0081). The camera is chosen on a tree drawn "
            "bare. A tree is deciduous, and its model the same, in both builds (0.30.0): with "
            "species weights a taxon's leaf habit decides, else the archetype's deciduous "
            "share. Evergreen models are left out. Deciduous conifers (swamp cypress, dawn "
            "redwood, larch) have no model of their own yet, so they are drawn as bare pines.",
            "",
            "| Model | Leaf-on | Leaf-off |",
            "|---|---|---|",
        ]
        for j in sorted(a.leaf_off.glob("*.json")):
            doc = json.loads(j.read_text(encoding="utf-8"))
            for v, p in sorted(doc["picks"].items()):
                if "image" not in p or v in EVERGREEN:
                    continue
                name = f"leafoff-{p['image']}"
                shutil.copyfile(a.leaf_off / p["image"], IMG / name)
                if a.leaf_on and (a.leaf_on / p["image"]).exists():
                    on = f"leafon-{p['image']}"
                    shutil.copyfile(a.leaf_on / p["image"], IMG / on)
                elif (doc["key"], v) in shots:
                    on = shots[(doc["key"], v)][0]
                else:
                    continue
                md.append(
                    f"| {MODELS.get(v, v)} | ![{v}](vegetation/{on}) | "
                    f"![{v} leaf-off](vegetation/{name}) |"
                )
        md.append("")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(md), encoding="utf-8")
    sys.stdout.write(f"wrote {DOC.relative_to(REPO)} ({len(shots)} renders)\n")


if __name__ == "__main__":
    main()
