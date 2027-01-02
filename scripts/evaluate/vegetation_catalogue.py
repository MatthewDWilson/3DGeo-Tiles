# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write ``docs/catalogue/vegetation.md``: the tree archetypes, where each is used, and
every model of the instanced tree library.

Reads only files in this repository: the archetype code (triangles), the style profiles
in ``styles/`` (where each archetype is drawn), the library's ``models.json`` and
``catalogue.json`` (the models), ``docs/catalogue/vegetation-genus-family.csv`` (the family
of a model that ``catalogue.json`` doesn't describe yet), and the example pictures listed in
``docs/catalogue/vegetation/examples.json``.

    pixi run python scripts/evaluate/vegetation_catalogue.py [--check]

``--check`` writes nothing, and exits 1 when the page is out of date.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

from three_dgeo_tiles.vegetation import archetypes as arch
from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS

REPO = Path(__file__).resolve().parents[2]
DOC = REPO / "docs" / "catalogue" / "vegetation.md"
EXAMPLES = REPO / "docs" / "catalogue" / "vegetation" / "examples.json"
FAMILIES = REPO / "docs" / "catalogue" / "vegetation-genus-family.csv"
LIBRARY = REPO / "packages" / "core" / "src" / "three_dgeo_tiles" / "vegetation" / "library"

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


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _names(rec: dict[str, Any], genus: str) -> str:
    """A plant's names for the table: the scientific one, with its Wikipedia page, then the
    first English and the first Māori name."""
    sci = f"*{rec.get('scientific_name') or genus}*" if genus else ""
    if rec.get("wikipedia"):
        page = rec["wikipedia"].replace("(", "%28").replace(")", "%29")
        sci = f"[{sci}]({page})"
    common = rec.get("common_names", {})
    others = list(dict.fromkeys(common[k][0] for k in ("en", "mi", "haw") if common.get(k)))
    return "<br>".join([sci, ", ".join(others)] if others else [sci])


def model_rows() -> list[dict[str, str]]:
    """One row for every model of ``models.json``, sorted by family, genus and name.

    ``catalogue.json`` describes most models. For the others the genus comes from the
    model's species (or those of the model it is a variant of), and the family from the
    genus. Models of an unknown family come after the others, and models of no genus,
    such as a stump, last."""
    models = {m["name"]: m for m in _json(LIBRARY / "models.json")["models"]}
    records = _json(LIBRARY / "catalogue.json")["models"]
    with FAMILIES.open(encoding="utf-8", newline="") as f:
        family_of = {r["genus"]: r["family"] for r in csv.DictReader(f)}
    rows = []
    for name, m in models.items():
        rec = records.get(name, {})
        base = models.get(m.get("variant_of") or m.get("low_of") or "", {})
        species = m.get("species") or base.get("species") or ()
        genus = rec.get("genus") or (str(species[0]).split()[0] if species else "")
        rows.append(
            {
                "family": rec.get("family") or family_of.get(genus) or "",
                "genus": genus,
                "names": _names(rec, genus),
                "name": name,
                "kind": str(m.get("kind", "tree")),
                "form": str(rec.get("form") or "").replace("_", " "),
                "size": str(rec.get("size") or ""),
                "regions": ", ".join(rec.get("regions") or ()),
                "source": str(m["source"]),
                "licence": str(rec.get("licence") or ""),
                "added_in": str(rec.get("added_in") or ""),
            }
        )
    rows.sort(key=lambda r: (not r["genus"], not r["family"], r["family"], r["genus"], r["name"]))
    return rows


def page() -> str:
    """The page's text."""
    tris, use, ex = _triangles(), _usage(), _json(EXAMPLES)
    rows = model_rows()
    version = (LIBRARY / "VERSION").read_text(encoding="utf-8").strip()

    def img(name: str, r: dict[str, Any]) -> str:
        return f"![{name}](vegetation/{r['image']})<br>{r['site']}, {r['height_m']:.1f} m"

    def count(key: str, value: str) -> int:
        return sum(r[key] == value for r in rows)

    genera, families = ({r[k] for r in rows if r[k]} for k in ("genus", "family"))
    missing = sum(not r["added_in"] for r in rows)
    md = [
        "# Vegetation catalogue",
        "",
        "Every tree and plant form that a product can contain:",
        "- the **archetypes**, the simple shapes drawn for every tree in the merged tiles;",
        "- the **instanced models** of the tree library, which replace them near the camera "
        "when `vegetation.instancing` is on ([ADR 0086]"
        "(../decisions/0086-instancing-phase1-library-tint.md)). It is off by default, and "
        "[seasons.md](../seasons.md) explains how to get the models and turn it on.",
        "",
        "Generated by `scripts/evaluate/vegetation_catalogue.py`; do not edit by hand.",
        "",
        "**To see the models,** build the [tree library gallery](vegetation-gallery.md). To "
        "see which genera have a model of their own, see the [coverage table]"
        "(vegetation-coverage.md).",
        "",
        "## Archetypes",
        "",
        "Trees come from the LiDAR, and each keeps its measured height and crown radius. The "
        "style chooses its archetype by height band, then by its rules. [METHODS section 8]"
        "(../METHODS.md#8-vegetation) describes this.",
        "",
        "All archetypes are generated in code (`vegetation/archetypes.py`, "
        f"AGPL-3.0-or-later). Trees from {arch.HIGH_DETAIL_MIN_M:g} m tall get the high-detail "
        "mesh.",
        "",
        "**Models by shape** are the ones used when a tree's species isn't known. Archetypes "
        "without any keep their merged mesh near the camera.",
        "",
        "| Archetype | Form | Where it is used | Triangles (low / high detail) "
        "| Models by shape | Example |",
        "|---|---|---|---|---|---|",
    ]
    for k in arch.KINDS:
        title, form = ARCHETYPES.get(k, (k, ""))
        models = ", ".join(f"`{m}`" for m in DETAIL_MODELS.get(k, ())) or "none"
        where = "<br>".join(use[k]) or "–"
        pic = img(k, ex["archetypes"][k]) if k in ex["archetypes"] else "–"
        md.append(
            f"| **{title}** (`{k}`) | {form} | {where} | {tris[k][0]} / {tris[k][1]} | "
            f"{models} | {pic} |"
        )
    md += [
        "",
        f"## The tree library's models (library {version})",
        "",
        f"{len(rows)} models of {len(genera)} genera in {len(families)} families: "
        f"{count('kind', 'tree')} trees, {count('kind', 'shrub')} shrubs and "
        f"{count('kind', 'grass')} grasses and other tufts.",
        "",
        "- **Plant:** the scientific name of the plant the model was drawn from, linked to "
        "Wikipedia, then its English name and, for New Zealand plants, its Māori name. "
        "`catalogue.json` has more names, and the source of each.",
        "- **Kind:** `tree`, `shrub` or `grass`, as in `models.json`.",
        "- **Made:** *exported* models are made with EZ-Tree, apart from the jacaranda, which "
        "is from Poly Haven. *Generated* models come from this project's own code.",
        "- **Regions:** the continents where the genus is common, mostly from the open city tree "
        "inventories. The gallery groups by them. They don't limit where a model is used.",
        "- **Since:** the library version that added the model. It may have been reworked in a "
        "later one: see the library's [CHANGELOG](../../packages/core/src/three_dgeo_tiles/"
        "vegetation/library/CHANGELOG.md).",
        "- **Texture credits:** in the library's `library.json`, in the gallery, and in the "
        "`ATTRIBUTION.md` of every product that uses them. The sources are listed in "
        "[texture_sources.json](../../scripts/spike_instancing/texture_sources.json).",
    ]
    if missing:
        md.append(
            f"- **Empty cells:** {missing} models have no entry in `catalogue.json` yet, so only "
            "what `models.json` says is shown. [LICENCE.md](../../packages/core/src/"
            "three_dgeo_tiles/vegetation/library/LICENCE.md) gives the licences by how a model "
            "is made."
        )
    md += [
        "",
        "| Family | Plant | Model | Kind | Crown form | Size | Regions | Made | Licence | Since |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        cells = [r["family"], r["names"], f"`{r['name']}`", r["kind"], r["form"], r["size"],
                 r["regions"], r["source"], r["licence"], r["added_in"]]  # fmt: skip
        md.append("| " + " | ".join(c or "–" for c in cells) + " |")
    md += [
        "",
        f"## Example pictures (library {ex['library']})",
        "",
        f"These were made with library {ex['library']}, so later versions of the same models can "
        "look different. Each shows one tree of a built site, near the median height of its "
        "class, under the viewer's fixed sun. *Showcase* pictures come from a build that drew "
        "every tree as that model.",
        "",
        "| Model | Example |",
        "|---|---|",
    ]
    for n, r in sorted(ex["models"].items()):
        notes = [t for k, t in (("showcase", "showcase"), ("retired", "retired since")) if k in r]
        note = f" ({', '.join(notes)})" if notes else ""
        md.append(f"| **{r['title']}**<br>`{n}`{note} | {img(n, r)} |")
    md += [
        "",
        "### Leaf-on and leaf-off",
        "",
        "One tree per model, from the same camera, in two builds of the same site: in leaf, and "
        "with a style that draws deciduous trees bare (`tree.season.mode: leaf_off`, ADR 0081).",
        "",
        "| Model | Leaf-on | Leaf-off |",
        "|---|---|---|",
    ]
    for n, r in sorted(ex["seasons"].items()):
        md.append(
            f"| **{ex['models'][n]['title']}**<br>`{n}` | ![{n}](vegetation/{r['leaf_on']}) | "
            f"![{n} leaf-off](vegetation/{r['leaf_off']}) |"
        )
    return "\n".join(md) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Write docs/catalogue/vegetation.md.")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if out of date")
    a = ap.parse_args()
    text = page()
    if a.check:
        if DOC.read_text(encoding="utf-8") == text:
            return 0
        sys.stderr.write(f"{DOC.relative_to(REPO)} is out of date: run this without --check\n")
        return 1
    DOC.write_text(text, encoding="utf-8")
    sys.stdout.write(f"wrote {DOC.relative_to(REPO)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
