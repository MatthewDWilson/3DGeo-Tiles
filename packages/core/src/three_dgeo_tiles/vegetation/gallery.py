# SPDX-License-Identifier: AGPL-3.0-or-later
"""The tree library gallery (owner, hub #47): every library model on a grid, for review.

A static folder, viewable with no server-side code (``docs/catalogue/vegetation-gallery.md``):

- ``lib/``: the built library as it is (``library.json``, model buffers, textures), plus
  each model's mid-range twin (``<name>_mid.bin``, ``leaf_mid.png``; ADR 0101), made by
  the products' own :func:`~three_dgeo_tiles.vegetation.instancing.mid_model`.
- ``models/<grouping>_<season>_<lod>.glb``: one instanced glTF per view, written by the
  products' :func:`~three_dgeo_tiles.vegetation.instancing.instanced_glb` (the same
  materials, leaf tint and leaf-off drawing), whose buffers and textures point into
  ``lib/``. Positions are in a local frame (glTF axes: east, up, south) at ``ANCHOR``.
- ``gallery.json``: the layout of each grouping and every model's record (catalogue
  entry, triangles, licence, texture credits), read by the page.
- the page (``viewer/gallery/``): CesiumJS, no base map, the viewer's fixed sun.

Models are rebuilt from ``models.json`` (generated, or exported from ``models_dir``) and
checked byte for byte against the built library's ``library.json``, so the gallery shows
the built library and nothing else. A model new in ``models.json``, the built library and
``catalogue.json`` appears with no code change.

Display heights are a convention of the gallery, not a property of the models (which are
normalised to ``REF_HEIGHT_M``): ``height_m`` in the catalogue entry where given, else the
middle of the model's ``height_m`` range in ``models.json``, else by catalogue ``size``
(``SIZE_HEIGHT_M``) or by ``state`` (``STATE_HEIGHT_M``).
"""

from __future__ import annotations

import hashlib
import json
import shutil
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from three_dgeo_tiles import __version__
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology

log = get_logger(__name__)

GALLERY_FORMAT = 1
#: Where the gallery stands (lon, lat): arbitrary, in the northern mid-latitudes so the
#: viewer's fixed sun (March equinox, 11:00 local solar) lights the trees from the south,
#: behind a camera looking north.
ANCHOR = (5.0, 45.0)
EARTH_RADIUS_M = 6_371_000.0
#: Display heights (m) by catalogue size, and by state for models without a size.
SIZE_HEIGHT_M: dict[str, float] = {
    "large": 25.0,
    "medium": 15.0,
    "small": 8.0,
    "shrub": 2.5,
    "palm": 12.0,
}
STATE_HEIGHT_M: dict[str, float] = {"cut": 1.2, "dead": 15.0, "dying": 25.0}
FIGURE_HEIGHT_M = 1.8
#: Room beside each model for its height pole and the figure, the gap between models,
#: the strip in front of each shelf for the labels, and the width of a shelf.
FIGURE_SPACE_M = 3.0
GAP_M = 4.0
LABEL_DEPTH_M = 10.0
SHELF_WIDTH_M = 240.0
#: The narrowest slot, so that neighbouring labels do not overlap close up.
MIN_SLOT_WIDTH_M = 9.0
#: Room per character of a group's name (its label: the name, then the count below it),
#: so a group of one narrow model does not run its label into the next group's.
LABEL_M_PER_CHAR = 2.4

GROUPINGS: dict[str, str] = {"region": "Region → genus", "family": "Family → genus"}
DEFAULT_GROUPING = "region"
SEASONS = ("leaf_on", "leaf_off", "autumn")
LODS = ("near", "mid")
UNCATALOGUED = "Uncatalogued"
REGION_RULE = (
    "Regions come from catalogue.json: the continents where the genus is at least 1% of "
    "the genus-identified inventory trees (the mean of the city shares; "
    "docs/catalogue/vegetation-coverage.md)."
)


@dataclass(frozen=True)
class GalleryModel:
    """One library model as the gallery shows it."""

    name: str
    entry: Mapping[str, Any]  # catalogue.json entry ({} if not catalogued)
    spec: Mapping[str, Any]  # models.json entry
    height_m: float
    radius_m: float  # crown radius at the display height
    seasons: tuple[str, ...]
    leaf_colour: str
    autumn_colour: str | None
    textures: tuple[str, ...] = field(default=())

    @property
    def catalogued(self) -> bool:
        return bool(self.entry)

    @property
    def genus(self) -> str:
        return str(self.entry.get("genus") or "")

    @property
    def family(self) -> str:
        return str(self.entry.get("family") or "")

    @property
    def deciduous(self) -> bool:
        return "leaf_off" in self.seasons


# -- per-model values --------------------------------------------------------------------


def display_height(spec: Mapping[str, Any], entry: Mapping[str, Any]) -> float:
    """The height (m) the model is drawn at (see the module notes)."""
    if entry.get("height_m"):
        return float(entry["height_m"])
    rng = spec.get("height_m")
    if rng and float(rng[1]) > 0:
        return round((float(rng[0]) + float(rng[1])) / 2, 2)
    if entry.get("size") in SIZE_HEIGHT_M:
        return SIZE_HEIGHT_M[str(entry["size"])]
    if spec.get("state") in STATE_HEIGHT_M:
        return STATE_HEIGHT_M[str(spec["state"])]
    return inst.REF_HEIGHT_M


def model_seasons(spec: Mapping[str, Any], entry: Mapping[str, Any]) -> tuple[str, ...]:
    """The seasons the model has: the catalogue's ``season``, else leaf-on only for an
    evergreen model (``models.json``) and all three otherwise."""
    if entry.get("season"):
        return tuple(s for s in SEASONS if s in entry["season"])
    return ("leaf_on",) if spec.get("evergreen") else SEASONS


def _hex(rgb: Sequence[float]) -> str:
    return "#" + "".join(f"{min(255, max(0, round(v * 255))):02x}" for v in rgb)


def _rgb(colour: str) -> list[float]:
    c = colour.lstrip("#")
    return [int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)]


def autumn_colour(taxon: str | None) -> str | None:
    """The leaves' colour at the peak of autumn for ``taxon`` (``Genus`` or ``Genus
    species``): its phenology profile's colours at the profile's peak, as the viewer's
    season shader draws them at full intensity (ADR 0092). None where the profile has no
    autumn window (e.g. jacaranda)."""
    p = phenology.profile(phenology.profile_of(taxon))
    start, end = p.get("colour_start"), p.get("fall_end")
    if start is None or end is None:
        return None
    cols = [_rgb(c) for c in (p.get("colours") or phenology.GENERIC_PROFILE["colours"])]
    span = max(1, int(end) - int(start))
    x = min(max((int(p.get("peak") or 0) - int(start)) / span, 0.0), 1.0) * (len(cols) - 1)
    i = min(int(x), max(0, len(cols) - 2))
    if len(cols) == 1:
        return _hex(cols[0])
    f = x - i
    return _hex([a * (1 - f) + b * f for a, b in zip(cols[i], cols[i + 1], strict=True)])


def leaf_colour(
    shapes: Sequence[str], style: Mapping[str, Any], spec: Mapping[str, Any] | None = None
) -> str:
    """The crown colour the products give the model most often: the heaviest colour of
    its own ``crown_palette`` if ``spec`` (its ``models.json`` entry) sets one, else of
    the default style's palette for its first archetype (``crown_palette_by_archetype``,
    else ``crown_palette``); then scaled by the model's ``crown_gain``, as the stage does
    (#139, #143)."""
    spec = spec or {}
    tree = style.get("tree", {})
    by = tree.get("crown_palette_by_archetype") or {}
    palette = (
        spec.get("crown_palette")
        or next((by[s] for s in shapes if s in by), None)
        or tree.get("crown_palette")
        or []
    )
    colour = (
        str(max(palette, key=lambda p: float(p["weight"]))["colour"]).lower()
        if palette
        else "#4a6b3a"
    )
    gain = spec.get("crown_gain")
    if gain is None:
        return colour
    c = colour.lstrip("#")
    rgb = [min(255, round(int(c[i : i + 2], 16) * float(gain))) for i in (0, 2, 4)]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def model_textures(m: inst.Model, materials: Mapping[str, Mapping[str, Any]]) -> tuple[str, ...]:
    """The texture files a model's parts use."""
    return tuple(
        sorted({str(materials[q.name]["texture"]) for q in m.parts if materials[q.name]["texture"]})
    )


# -- grouping and layout -----------------------------------------------------------------


def group_keys(m: GalleryModel, grouping: str) -> list[str]:
    """The groups a model stands in: every region it is listed for (a model may stand in
    several), or its family."""
    if not m.catalogued:
        return [UNCATALOGUED]
    if grouping == "region":
        return sorted(m.entry.get("regions") or ["No region"])
    if grouping == "family":
        return [m.family or "No family"]
    raise ValueError(f"unknown grouping {grouping!r}")


def groups(models: Sequence[GalleryModel], grouping: str) -> list[tuple[str, list[str]]]:
    """(group, model names) in display order: groups alphabetical (the uncatalogued
    last), models by genus, then name."""
    out: dict[str, list[GalleryModel]] = {}
    for m in models:
        for k in group_keys(m, grouping):
            out.setdefault(k, []).append(m)
    order = sorted(out, key=lambda g: (g == UNCATALOGUED, g.startswith("No "), g))
    return [(g, [m.name for m in sorted(out[g], key=lambda m: (m.genus, m.name))]) for g in order]


def slot_width(m: GalleryModel) -> float:
    return max(2 * m.radius_m + FIGURE_SPACE_M + GAP_M, MIN_SLOT_WIDTH_M)


def layout(
    models: Sequence[GalleryModel], grouping: str, shelf_width_m: float = SHELF_WIDTH_M
) -> dict[str, Any]:
    """Positions (east, north; m, from the anchor) of every model and group label.

    Groups follow each other along shelves running east; a shelf is full at
    ``shelf_width_m`` and the next one stands north of it, so the camera looks north
    over the shelves. A group starts a new shelf if it would not fit on this one; a group
    wider than a shelf wraps. Labels stand in a strip in front (south) of each shelf.
    The whole layout is centred on the anchor."""
    by_name = {m.name: m for m in models}
    slots: list[dict[str, Any]] = []
    labels: list[dict[str, Any]] = []
    x, y, depth = 0.0, 0.0, 0.0

    def new_shelf() -> None:
        nonlocal x, y, depth
        y += LABEL_DEPTH_M + depth + GAP_M
        x, depth = 0.0, 0.0

    for g, names in groups(models, grouping):
        widths = [slot_width(by_name[n]) for n in names]
        label_w = LABEL_M_PER_CHAR * len(g)
        if x > 0 and x + max(sum(widths), label_w) > shelf_width_m:
            new_shelf()
        x0, y0 = x, y
        labels.append({"group": g, "e": x, "n": y, "count": len(names)})
        for n, w in zip(names, widths, strict=True):
            if x > 0 and x + w > shelf_width_m:
                new_shelf()
            r = by_name[n].radius_m
            half = (w - FIGURE_SPACE_M - GAP_M) / 2  # = r, unless the slot is the narrowest
            slots.append({"model": n, "group": g, "e": x + half, "n": y + LABEL_DEPTH_M + r})
            x += w
            depth = max(depth, 2 * r)
        if y == y0:  # the group's label fits along its own models
            x = max(x, x0 + label_w)
    es = [s["e"] - by_name[s["model"]].radius_m for s in slots] + [0.0]
    ee = [s["e"] + by_name[s["model"]].radius_m + FIGURE_SPACE_M for s in slots] + [0.0]
    ns = [0.0]
    nn = [s["n"] + by_name[s["model"]].radius_m for s in slots] + [0.0]
    de, dn = (min(es) + max(ee)) / 2, (min(ns) + max(nn)) / 2
    for item in (*slots, *labels):
        item["e"] = round(item["e"] - de, 3)
        item["n"] = round(item["n"] - dn, 3)
    extent = [round(min(es) - de, 3), round(min(ns) - dn, 3), round(max(ee) - de, 3),
              round(max(nn) - dn, 3)]  # fmt: skip
    return {"slots": slots, "labels": labels, "extent": extent}


def drop_m(e: float, n: float) -> float:
    """How far the ground (the ellipsoid) falls below the anchor's tangent plane at
    (e, n): models are lowered by it so they stand on the ground."""
    return (e * e + n * n) / (2 * EARTH_RADIUS_M)


# -- the gallery -------------------------------------------------------------------------


class GalleryError(RuntimeError):
    """The built library and the models do not match."""


def rebuild_models(
    built: Path,
    tree_models: Sequence[Mapping[str, Any]],
    models_dir: Path | None,
    generated: Mapping[str, Callable[[], inst.Model]] | None = None,
) -> dict[str, inst.Model]:
    """The library's models, rebuilt from ``tree_models`` (``models.json``) and checked
    against the built library's ``library.json``: each model's buffer must have the
    recorded sha256. Models listed in ``models.json`` but not in the built library are
    left out (with a warning)."""
    gen = inst.GENERATED_MODELS if generated is None else generated
    doc = json.loads((built / "library.json").read_text(encoding="utf-8"))
    out: dict[str, inst.Model] = {}
    for spec in tree_models:
        name = str(spec["name"])
        if name not in doc["models"]:
            log.warning("gallery.model_not_built", model=name)
            continue
        if spec["source"] == "exported":
            if models_dir is None:
                raise GalleryError(f"{name}: an exported model needs --models-dir")
            m = inst.load_exported(
                models_dir,
                name,
                spec["leaf"],
                spec.get("bark", "broadleaf"),
                spec.get("base", "lowest"),
                fruit_part=inst.fruit_part_of(spec),
                flower_part=inst.flower_part_of(spec),
            )
        else:
            m = gen[name]()
        lm = inst.library_model(m)
        want = doc["files"].get(lm.bin_name)
        if hashlib.sha256(lm.blob).hexdigest() != want:
            raise GalleryError(f"{name}: the rebuilt model differs from {built}/library.json")
        out[name] = m
    missing = sorted(set(doc["models"]) - set(out))
    if missing:
        raise GalleryError(f"built library models not in models.json: {missing}")
    return out


def gallery_models(
    models: Mapping[str, inst.Model],
    tree_models: Sequence[Mapping[str, Any]],
    catalogue: Mapping[str, Any],
    style: Mapping[str, Any],
    materials: Mapping[str, Mapping[str, Any]] = inst.MATERIALS,
) -> list[GalleryModel]:
    specs = {str(s["name"]): s for s in tree_models}
    entries = catalogue.get("models", {})
    out = []
    for name in sorted(models):
        spec, entry = specs[name], entries.get(name, {})
        h = display_height(spec, entry)
        seasons = model_seasons(spec, entry)
        taxon = (entry.get("species") or [None])[0] or entry.get("genus")
        if not taxon and spec.get("species"):
            taxon = spec["species"][0]
        out.append(
            GalleryModel(
                name=name,
                entry=entry,
                spec=spec,
                height_m=h,
                radius_m=round(max(models[name].crown_radius_m, 0.3) * h / inst.REF_HEIGHT_M, 3),
                seasons=seasons,
                leaf_colour=leaf_colour(spec.get("shapes") or [], style, spec),
                autumn_colour=autumn_colour(taxon) if "autumn" in seasons else None,
                textures=model_textures(models[name], materials),
            )
        )
    return out


def placements(
    models: Sequence[GalleryModel], lay: Mapping[str, Any], season: str, lod: str
) -> tuple[list[inst.Placement], list[dict[str, Any]]]:
    """The instances of one view, and their property-table rows."""
    by_name = {m.name: m for m in models}
    out: list[inst.Placement] = []
    rows: list[dict[str, Any]] = []
    for k, s in enumerate(lay["slots"]):
        m = by_name[s["model"]]
        tint = m.autumn_colour if season == "autumn" and m.autumn_colour else m.leaf_colour
        sc = m.height_m / inst.REF_HEIGHT_M
        e, n = float(s["e"]), float(s["n"])
        out.append(
            inst.Placement(
                m.name + (inst.MID_SUFFIX if lod == "mid" else ""),
                (e, -drop_m(e, n), -n),  # glTF axes: east, up, south
                0.0,
                (sc, sc, sc),
                k,
                tint=tint,
                leaf_off=season == "leaf_off" and m.deciduous,
            )
        )
        rows.append(
            {
                "feature_id": m.name,
                "feature_type": "tree",
                "name": m.name,
                "class": m.genus,
                "height_m": m.height_m,
            }
        )
    return out, rows


def _record(m: GalleryModel, lib_entry: Mapping[str, Any], mid: inst.Model) -> dict[str, Any]:
    return {
        "name": m.name,
        "genus": m.genus,
        "family": m.family,
        "species": list(m.entry.get("species") or m.spec.get("species") or []),
        "catalogued": m.catalogued,
        "catalogue": dict(m.entry),
        "state": m.spec.get("state"),
        "evergreen": bool(m.spec.get("evergreen")),
        "shapes": list(m.spec.get("shapes") or []),
        "height_m": m.height_m,
        "radius_m": m.radius_m,
        "seasons": list(m.seasons),
        "leaf_colour": m.leaf_colour,
        "autumn_colour": m.autumn_colour,
        "textures": list(m.textures),
        "triangles": int(lib_entry["triangles"]),
        "mid_triangles": mid.triangles,
        "bytes": int(lib_entry["bytes"]),
        "licence": lib_entry.get("licence"),
        "source": lib_entry.get("source"),
    }


def build_gallery(
    built: Path,
    out: Path,
    *,
    catalogue: Mapping[str, Any],
    tree_models: Sequence[Mapping[str, Any]],
    models_dir: Path | None,
    style: Mapping[str, Any],
    page_dir: Path | None = None,
    generated: Mapping[str, Callable[[], inst.Model]] | None = None,
    shelf_width_m: float = SHELF_WIDTH_M,
) -> dict[str, Any]:
    """Write the gallery for the built library ``built`` into ``out`` (replaced if it
    exists) and return ``gallery.json``. ``page_dir``: the page's files
    (``viewer/gallery/``), copied in; None writes the data only."""
    models = rebuild_models(built, tree_models, models_dir, generated)
    lib_doc = json.loads((built / "library.json").read_text(encoding="utf-8"))
    gms = gallery_models(models, tree_models, catalogue, style)
    if out.exists():
        shutil.rmtree(out)
    lib_dir = out / "lib"
    shutil.copytree(built, lib_dir)
    near = {n: inst.library_model(m) for n, m in models.items()}
    mids = {n: inst.mid_model(m) for n, m in models.items()}
    mid_lib = {mm.name: inst.library_model(mm) for mm in mids.values()}
    for lm in mid_lib.values():
        (lib_dir / lm.bin_name).write_bytes(lm.blob)
    (lib_dir / "leaf_mid.png").write_bytes(inst.mid_texture())
    library = near | mid_lib
    variants: dict[str, str] = {}
    groupings: dict[str, Any] = {}
    for grouping, label in GROUPINGS.items():
        lay = layout(gms, grouping, shelf_width_m)
        groupings[grouping] = {"label": label, **lay}
        for season in SEASONS:
            for lod in LODS:
                ps, rows = placements(gms, lay, season, lod)
                rel = f"models/{grouping}_{season}_{lod}.glb"
                inst.instanced_glb(
                    out / rel, ps, rows, library, library_uri="../lib/",
                    roughness=float(style.get("tree", {}).get("roughness", 0.9)),
                )  # fmt: skip
                variants[f"{grouping}/{season}/{lod}"] = rel
    doc: dict[str, Any] = {
        "gallery": GALLERY_FORMAT,
        "generator": f"3dgeo-tiles {__version__}",
        "library": lib_doc.get("library", inst.LIBRARY_ID),
        "version": lib_doc["version"],
        "anchor": {"lon": ANCHOR[0], "lat": ANCHOR[1]},
        "earth_radius_m": EARTH_RADIUS_M,
        "reference_height_m": inst.REF_HEIGHT_M,
        "figure_height_m": FIGURE_HEIGHT_M,
        "figure_space_m": FIGURE_SPACE_M,
        "default_grouping": DEFAULT_GROUPING,
        "seasons": list(SEASONS),
        "lods": list(LODS),
        "region_rule": REGION_RULE,
        "height_rule": (
            "Display heights are the gallery's convention: the catalogue's height_m, else "
            "the middle of the model's height_m range in models.json, else by size "
            + ", ".join(f"{k} {v:g} m" for k, v in SIZE_HEIGHT_M.items())
            + ", or by state "
            + ", ".join(f"{k} {v:g} m" for k, v in STATE_HEIGHT_M.items())
            + "."
        ),
        "groupings": groupings,
        "variants": variants,
        "models": {m.name: _record(m, lib_doc["models"][m.name], mids[m.name]) for m in gms},
        "textures": lib_doc.get("textures", {}),
        "generated_licence": inst.GENERATED_TEXTURES,
    }
    (out / "gallery.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    if page_dir is not None:
        for f in sorted(page_dir.iterdir()):
            if f.is_file():
                shutil.copy2(f, out / f.name)
    log.info(
        "gallery.written", out=str(out), models=len(gms), variants=len(variants),
        version=doc["version"],
    )  # fmt: skip
    return doc
