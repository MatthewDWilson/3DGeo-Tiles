# SPDX-License-Identifier: AGPL-3.0-or-later
"""Instanced detail trees (ADR 0082; phase 1, ADR 0086). Opt-in; off by default.

A small library of tree models is stored once, as external glTF buffers and textures.
Detail tiles below L3 (each L3 cell split in four) hold one node per model with
``EXT_mesh_gpu_instancing`` (TRANSLATION, ROTATION, SCALE) and
``EXT_instance_features`` (``_FEATURE_ID_0`` into the tile's property table, the same
schema and rows as the merged trees). The models are referenced by relative ``uri``, so a
client that caches by URL fetches each model once; ``embed`` writes the same models into
every tile instead, for comparison.

Models (each with a licence record):

- ``ez-tree``: generated headless by ``scripts/spike_instancing/eztree_export.mjs`` from
  EZ-Tree presets (MIT). Its bundled textures have no stated source or licence, so they
  are not used: leaf and bark textures are generated here, or (A2, ADR 0088) photo
  textures from ``textures_dir`` (``scripts/spike_instancing/make_textures.py``: NZ
  open images, each with its source, author and licence in ``library.json``).
- ``cabbage_tree``: tī kōuka, generated here (a forked trunk with rosettes of strap
  leaves).
- ``gltf``: a CC0 model converted to the same layout (``scripts/spike_instancing``).

Phase 1 (ADR 0086):

- The library is versioned (``LIBRARY_ID``, ``LIBRARY_VERSION``): ``library.json`` lists
  every file's sha256, and its own sha256 is the library digest. A version is written once;
  the same version with other content is an error.
- Leaf textures are near-white luminance (mean ``LEAF_TEXTURE_MEAN``), so each tree's
  leaves take its crown colour from the style palette, as the merged trees do: a
  ``baseColorFactor`` per (part, colour), grouped per tile. Leaf-off trees draw the bark
  parts only.
- The model is chosen by crown shape: among the archetype's models, those whose
  crown-radius/height ratio is closest to the tree's (``choose_model``).

Coordinates: models are glTF (y-up), the trunk base at the origin, normalised to a
``REF_HEIGHT_M`` tree. Instances are placed in the layer frame (ENU at the anchor,
converted to glTF axes), as the merged trees are, never in ECEF.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import shutil
from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles import __version__
from three_dgeo_tiles.gltf.metadata import build_property_table, feature_schema
from three_dgeo_tiles.gltf.writer import _pack_glb
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.vegetation import vecmath as vm

REF_HEIGHT_M = 10.0
LIBRARY_ID = "trees"
#: The library's own folder (ADR 0111): VERSION, models.json, taxa.json, catalogue.json,
#: library.lock, README, CHANGELOG and LICENCE.
LIBRARY_DIR = Path(__file__).parent / "library"
MODELS_PATH = LIBRARY_DIR / "models.json"
#: Bump ``library/VERSION`` whenever any model, texture or the layout changes (ADR 0086;
#: the history is in ``library/CHANGELOG.md``).
LIBRARY_VERSION = (LIBRARY_DIR / "VERSION").read_text(encoding="utf-8").strip()
#: Triangle budgets per near model, by catalogue ``size`` (ADR 0111). ``mid`` is the
#: mid-range twin. The build warns at ``BUDGET_WARN`` of the budget and fails over it.
TRIANGLE_BUDGETS: dict[str, int] = {
    "large": 20_000,
    "medium": 20_000,
    "small": 12_000,
    "shrub": 8_000,
    "palm": 8_000,
    "mid": 700,
}
BUDGET_WARN = 0.9
CATALOGUE_SIZES = frozenset(TRIANGLE_BUDGETS) - {"mid"}
CATALOGUE_SEASONS = frozenset({"leaf_on", "leaf_off", "autumn"})
CATALOGUE_SOURCES = frozenset({"ez-tree", "generator", "gltf"})
CATALOGUE_STATUS = frozenset({"own", "refined"})
#: Licences a library model or texture may carry: attribution or none, never NC/SA/ND.
CATALOGUE_LICENCES = frozenset({"CC-BY-4.0", "CC0-1.0", "MIT"})


def budget_status(triangles: int, size: str) -> str:
    """``ok``, ``warn`` (at or over 90% of the budget) or ``over`` for a model of
    catalogue ``size`` (or ``mid`` for a mid-range twin) with ``triangles``."""
    cap = TRIANGLE_BUDGETS[size]
    if triangles > cap:
        return "over"
    return "warn" if triangles >= BUDGET_WARN * cap else "ok"


def check_catalogue(
    catalogue: dict[str, Any], model_names: set[str], state_models: frozenset[str] = frozenset()
) -> list[str]:
    """Problems in a ``catalogue.json`` document: entries for unknown models, missing
    or unknown values. The catalogue may list fewer models than ``models.json`` while
    it is being filled (ADR 0111). ``state_models`` (those with a ``state`` in
    ``models.json``, such as a snag or a stump) may leave ``genus`` and ``family`` out."""
    out: list[str] = []
    for name, e in sorted(catalogue.get("models", {}).items()):
        where = f"catalogue.json {name}"
        if name not in model_names:
            out.append(f"{where}: not in models.json")
        required = ["form", "size", "source", "licence", "added_in", "status"]
        if name not in state_models:
            required = ["genus", "family", *required]
        for key in required:
            if not e.get(key):
                out.append(f"{where}: {key} missing")
        checks = (
            ("size", CATALOGUE_SIZES),
            ("source", CATALOGUE_SOURCES),
            ("status", CATALOGUE_STATUS),
            ("licence", CATALOGUE_LICENCES),
        )
        for key, allowed in checks:
            if e.get(key) and e[key] not in allowed:
                out.append(f"{where}: {key} {e[key]!r} not one of {sorted(allowed)}")
        bad = set(e.get("season", ["leaf_on"])) - CATALOGUE_SEASONS
        if bad:
            out.append(f"{where}: season {sorted(bad)} not one of {sorted(CATALOGUE_SEASONS)}")
    return out


#: "Genus species", with an optional hybrid sign and lower rank, or "Genus spp." for a model
#: that stands for a genus. No author.
_SCIENTIFIC_NAME = re.compile(
    r"[A-Z][a-z-]+ (spp\.|(× )?[a-z][a-z-]+( (subsp\.|var\.|f\.) [a-z][a-z-]+)?)"
)
#: A language tag (BCP 47), with a country where names differ: ``en``, ``mi``, ``en-AU``.
_LANGUAGE = re.compile(r"[a-z]{2,3}(-[A-Z]{2})?")
_WIKIPEDIA = re.compile(r"https://[a-z-]+\.wikipedia\.org/wiki/\S+")


def check_names(
    catalogue: Mapping[str, Mapping[str, Any]], models: Sequence[Mapping[str, Any]]
) -> list[str]:
    """Problems in the plant names of ``catalogue.json``'s models. Each model has a
    ``scientific_name``, or says in ``no_scientific_name`` why it has none. Other names are
    lists by language in ``common_names``, the preferred one first, and ``name_sources``
    gives the source of the scientific name and of each language. A small plant's low
    version, or its variant, has the names of its base.

    ``scientific_name`` is the plant that a model was drawn from. It need not be in
    ``species``, which lists the other plants that the model stands for."""
    out: list[str] = []
    for name, e in sorted(catalogue.items()):
        where = f"catalogue.json {name}"
        sci = e.get("scientific_name")
        common = e.get("common_names", {})
        if bool(sci) == bool(e.get("no_scientific_name")):
            out.append(f"{where}: needs a scientific_name or a reason in no_scientific_name")
        if sci:
            genus = sci.split()[0]
            if not _SCIENTIFIC_NAME.fullmatch(sci):
                out.append(f"{where}: scientific_name {sci!r} is not 'Genus species'")
            if genus != e.get("genus"):
                out.append(f"{where}: {sci!r} is not of the genus {e.get('genus')}")
        for lang, names in common.items():
            if not _LANGUAGE.fullmatch(lang):
                out.append(f"{where}: {lang!r} is not a language tag")
            if not names or len(set(names)) != len(names) or any(n != n.strip() for n in names):
                out.append(f"{where}: common_names {lang}: empty or repeated")
        if sci and not e.get("name_basis"):
            out.append(f"{where}: name_basis must say why it is {sci!r}")
        wanted = {*common, *(["scientific_name"] if sci else [])}
        if {k for k, v in e.get("name_sources", {}).items() if v} != wanted:
            out.append(f"{where}: name_sources must be given for {sorted(wanted)}")
        if e.get("wikipedia") and not _WIKIPEDIA.fullmatch(e["wikipedia"]):
            out.append(f"{where}: wikipedia is not a page address")
        if e.get("wikidata") and not re.fullmatch(r"Q[1-9]\d*", e["wikidata"]):
            out.append(f"{where}: wikidata is not an item number")
    for m in models:
        base = m.get("low_of") or m.get("variant_of")
        if m.get("kind") not in SMALL_KINDS or not base:
            continue
        for key in NAME_FIELDS:
            if catalogue.get(m["name"], {}).get(key) != catalogue.get(base, {}).get(key):
                out.append(f"catalogue.json {m['name']}: {key} differs from {base}'s")
    return out


#: The names of a model's plant in ``catalogue.json``; they travel with a released model.
NAME_FIELDS = ("scientific_name", "common_names", "wikipedia", "wikidata")
#: Triangles a small plant's low version (``low_of``) may have.
LOW_MODEL_TRIANGLES = 300
SMALL_KINDS = frozenset({"shrub", "grass", "groundcover"})


def check_small_plants(
    models: Sequence[Mapping[str, Any]], triangles: Mapping[str, int]
) -> list[str]:
    """Problems in the small-plant entries of ``models.json`` (ADR 0132, second
    amendment; empty: none):

    - each has ``size_m``: its real ``height`` and its footprint ``radius`` (m);
    - a low version (``low_of``) names a small plant that is neither a low version nor a
      variant, lists no species, is in no size group, is of the same kind, and has at most
      :data:`LOW_MODEL_TRIANGLES` ``triangles`` (by model name, where given);
    - each model has at most one low version."""
    by_name = {str(m["name"]): m for m in models}
    out: list[str] = []
    seen: dict[str, str] = {}
    for name, m in sorted(by_name.items()):
        where = f"models.json {name}"
        if m.get("kind", "tree") not in SMALL_KINDS:
            out += [f"{where}: {k} is for small plants" for k in ("low_of", "size_m") if k in m]
            continue
        size = m.get("size_m") or {}
        if set(size) != {"height", "radius"} or not all(float(v) > 0 for v in size.values()):
            out.append(f"{where}: size_m needs a height and a radius over 0")
        if "low_of" not in m:
            continue
        base = by_name.get(str(m["low_of"]))
        if base is None or base.get("kind", "tree") != m["kind"]:
            out.append(f"{where}: low_of {m['low_of']!r} is not a {m['kind']} model")
        elif "low_of" in base or "variant_of" in base:
            out.append(f"{where}: low_of {m['low_of']!r} is itself a low version or a variant")
        if m.get("species") or m.get("group") or "variant_of" in m:
            out.append(f"{where}: a low version has no species, group or variant_of")
        if triangles.get(name, 0) > LOW_MODEL_TRIANGLES:
            out.append(f"{where}: {triangles[name]} triangles, over {LOW_MODEL_TRIANGLES}")
        if m["low_of"] in seen:
            out.append(f"{where}: {m['low_of']!r} already has the low version {seen[m['low_of']]}")
        seen[str(m["low_of"])] = name
    return out


#: Mean of the opaque texels of each leaf texture (0-1); the tint divides by it.
LEAF_TEXTURE_MEAN = 0.85
#: Models whose crown/height ratio is within this (log) distance of the best are drawn.
SHAPE_TOLERANCE = 0.15
#: Horizontal stretch allowed against the model's own crown/height ratio.
MAX_STRETCH = 0.3

F32 = 5126
U32 = 5125
ARRAY_BUFFER = 34962
ELEMENT_ARRAY_BUFFER = 34963
#: A part whose name starts with this is fruit (``fruit_<kind>``; §5.4 amendment,
#: 0.118.0): never drawn with its tree, only as the fruit node of seasonal near tiles.
FRUIT_PREFIX = "fruit_"
#: A generated fruit texture's colour for a kind not in FRUIT_KINDS whose profile's
#: fruit window names none.
FRUIT_COLOUR = "#7A8B3A"
#: The fruit kinds of the M12 agent's fruit exports (25 Dec 2026) and their generated
#: fallback colours (its estimates); its photo-style textures replace them. Breadfruit is
#: the mean of unripe #8DB33A and ripe #C9C24A; cassia_pod is the dark ripe pod.
FRUIT_KINDS: dict[str, str] = {
    "breadfruit": "#ABBA42",
    "cassia_pod": "#2A1E16",
    "durian": "#7F7A35",
    "fig": "#B8783F",
    "jackfruit": "#A8A040",
}
#: A part whose name starts with this is flowers (``flower_<kind>``; §5.4 amendment, the
#: owner's approval on hub #47, 25 Dec 2026): flowers that hang or stand clear of the
#: leaves (the racemes of *Cassia fistula*), never drawn with their tree, only as the
#: flower node of seasonal near tiles, in the profile's blossom window.
FLOWER_PREFIX = "flower_"
#: The flower kinds of the M12 agent's flower exports (25 Dec 2026): a photo
#: ``flower_<kind>.png`` in ``textures.json`` is accepted for these before any model in
#: ``models.json`` names them. The generated fallback takes the profile's blossom colour.
FLOWER_KINDS: frozenset[str] = frozenset(
    {
        "cassia",
        "kanuka",
        "manuka",
        # the grass heads (grass_models), drawn in their windows
        "bluestem_little",
        "grass_rough",
        "harakeke",
        "marram",
        "pampas",
        "toetoe",
        "tussock_red",
        "tussock_silver",
        # the second set of tufts (hub #65, 28 Dec 2026)
        "deergrass",
        "paspalum",
        "pingao",
        "spinifex",
        # wetland plants (wetland_models)
        "raupo",
        # desert plants (arid_models, shrub_models, grass_models)
        "barrel_cactus",
        "brittlebush",
        "calotropis",
        "desert_bunchgrass",
        "hedgehog_cactus",
        "ruschia",
        "sagebrush",
        "sotol",
        "tamarisk",
        "yucca_soaptree",
        # town plants (town_models)
        "agapanthus",
        "bird_of_paradise",
        # garden shrubs (shrub_models)
        "azalea",
        "bougainvillea",
        "camellia",
        "hebe",
        "hebe_box",
        "hibiscus",
        "hydrangea",
        "hydrangea_paniculata",
        "ixora",
        "lantana",
        "lavender",
        "lavender_large",
        "oleander",
        "photinia",
        "pittosporum_tobira",
        "rose_bush",
        "rose_rugosa",
        "rosemary",
        "viburnum_opulus",
        "viburnum_tinus",
    }
)
#: The emissive term of a flower material, as a share of its own texture
#: (``emissiveFactor``, with the base-colour texture as ``emissiveTexture``, as the glTF
#: writer's self-lit materials). Under the scene's lighting the brightest photo texture
#: (mean 243, 212, 20) still read golden-ochre; the owner asked for "very bright yellow"
#: (hub #47, 25 Dec 2026), and chose 0.6 from renders at 0, 0.35 and 0.6 (23:04 UTC). Flowers
#: only: no other material has an emissive term.
FLOWER_EMISSIVE = 0.6
#: Parts never drawn with their tree: fruit and flowers, each its own seasonal node.
SEASONAL_PREFIXES = (FRUIT_PREFIX, FLOWER_PREFIX)


@dataclass(frozen=True)
class Part:
    #: material key: "bark" (broadleaf), "bark_<kind>", "leaves_<kind>", "fruit_<kind>",
    #: "flower_<kind>"
    name: str
    positions: npt.NDArray[np.float32]
    normals: npt.NDArray[np.float32]
    uvs: npt.NDArray[np.float32]
    indices: npt.NDArray[np.uint32]


@dataclass(frozen=True)
class Model:
    name: str
    parts: tuple[Part, ...]
    licence: str
    source: str

    @property
    def bounds(self) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        p = np.concatenate([q.positions for q in self.parts]).astype(np.float64)
        return p.min(axis=0), p.max(axis=0)

    @property
    def crown_radius_m(self) -> float:
        leaves = [q for q in self.parts if q.name.startswith("leaves")]
        p = np.concatenate([q.positions for q in leaves or self.parts])
        return float(np.percentile(np.hypot(p[:, 0], p[:, 2]), 95))

    @property
    def triangles(self) -> int:
        return sum(len(q.indices) // 3 for q in self.parts)


def _normalised(parts: Sequence[Part], base: str = "lowest") -> tuple[Part, ...]:
    """Parts scaled so the model is ``REF_HEIGHT_M`` tall, base at y = 0.

    ``base="lowest"`` puts the lowest vertex at y = 0. ``base="trunk"`` keeps the
    model's own y = 0 (the trunk base) and lifts any vertex below it to 0, so a weeping
    curtain that hangs too low lies on the ground instead of lifting the whole tree
    (m12, batch 9).

    Fruit and flower parts (``fruit_<kind>``, ``flower_<kind>``) take the same scale and
    shift, but the base and the height come from branches and leaves only, so they never
    move or scale the tree."""
    if base not in ("lowest", "trunk"):
        raise ValueError(f"model base {base!r}: expected 'lowest' or 'trunk'")
    tree = [q for q in parts if not q.name.startswith(SEASONAL_PREFIXES)] or list(parts)
    p = np.concatenate([q.positions for q in tree])
    y0 = 0.0 if base == "trunk" else float(p[:, 1].min())
    y1 = float(p[:, 1].max())
    if y1 <= y0:
        raise ValueError("model has no height above its base")
    k = REF_HEIGHT_M / (y1 - y0)
    out = []
    for q in parts:
        pos = q.positions.astype(np.float64)
        pos[:, 1] -= y0
        if base == "trunk":
            pos[:, 1] = np.maximum(pos[:, 1], 0.0)
        out.append(Part(q.name, (pos * k).astype(np.float32), q.normals, q.uvs, q.indices))
    return tuple(out)


def load_exported(
    directory: Path,
    name: str,
    leaf_kind: str,
    bark_kind: str = "broadleaf",
    base: str = "lowest",
    fruit_part: str | None = None,
    flower_part: str | None = None,
    foliage_normals: Mapping[str, Any] | None = None,
) -> Model:
    """A model in the spike layout (``<name>.json`` and its ``.bin`` files), written by
    ``eztree_export.mjs`` or ``convert_gltf_tree.py``. ``base`` is the ``models.json``
    key of that name (see ``_normalised``).

    Every ``fruit_<kind>`` part of the export (the M12 agent's fruit exporter: every
    fruit of the tree, in the same coordinates as branches and leaves) is loaded as a
    part of that name, after the leaves; a model without one loads as before.
    ``fruit_part`` (the ``models.json`` ``fruit.part``) must be one of them. Every
    ``flower_<kind>`` part (§5.4 amendment, hub #47, 25 Dec 2026) loads the same way,
    after the fruit; ``flower_part`` (the ``models.json`` ``flower.part``) must be one."""
    meta = json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))
    check_foliage_normals(name, foliage_normals, meta.get("foliage_normals"))
    parts = []
    bark = "bark" if bark_kind == "broadleaf" else f"bark_{bark_kind}"
    fruit = sorted(k for k in meta["parts"] if k.startswith(FRUIT_PREFIX))
    flower = sorted(k for k in meta["parts"] if k.startswith(FLOWER_PREFIX))
    wanted = [
        ("branches", bark),
        ("leaves", f"leaves_{leaf_kind}"),
        *((k, k) for k in fruit),
        *((k, k) for k in flower),
    ]
    if flower_part is not None:
        if not flower_part.startswith(FLOWER_PREFIX) or flower_part == FLOWER_PREFIX:
            raise ValueError(
                f"{name}: flower part {flower_part!r} must start with {FLOWER_PREFIX!r}"
            )
        if flower_part not in flower:
            raise ValueError(
                f"{directory / name}.json: models.json names {flower_part}, no such part"
            )
    if fruit_part is not None:
        if not fruit_part.startswith(FRUIT_PREFIX):
            raise ValueError(f"{name}: fruit part {fruit_part!r} must start with {FRUIT_PREFIX!r}")
        if fruit_part not in fruit:
            raise ValueError(
                f"{directory / name}.json: models.json names {fruit_part}, no such part"
            )
    for part, mat in wanted:
        f = meta["parts"][part]["files"]

        def arr(key: str, n: int, files: Mapping[str, str] = f) -> npt.NDArray[np.float32]:
            return np.fromfile(directory / files[key], dtype="<f4").reshape(-1, n)

        idx = np.fromfile(directory / f["index"], dtype="<u4")
        parts.append(Part(mat, arr("position", 3), arr("normal", 3), arr("uv", 2), idx))
    licence = meta.get(
        "licence", "MIT (EZ-Tree code, generated geometry); textures: see their own credits"
    )
    return Model(
        name,
        _normalised(parts, base),
        licence=licence,
        source=f"{meta['generator']} preset {meta['preset']!r} seed {meta['seed']}",
    )


#: ``models.json`` ``foliage_normals`` modes (hub #65, needle forms): ``crown`` points
#: the leaf normals away from the crown centre (:func:`needles.crown_normals`).
FOLIAGE_NORMAL_MODES = ("crown",)


def check_foliage_normals(
    name: str, entry: Mapping[str, Any] | None, meta: Mapping[str, Any] | None
) -> None:
    """An exported model's ``models.json`` ``foliage_normals`` and its export's own record
    must agree: the exporter bakes the normals in and records ``applied: true`` with the
    same mode and blend, so the build never applies them twice. Raises ValueError."""
    want = None if not entry else (str(entry["mode"]), float(entry.get("blend", 1.0)))
    got = None
    if meta and meta.get("applied"):
        got = (str(meta.get("mode")), float(meta.get("blend", 1.0)))
    if want is not None and want[0] not in FOLIAGE_NORMAL_MODES:
        raise ValueError(
            f"{name}: foliage_normals mode {want[0]!r} not one of {FOLIAGE_NORMAL_MODES}"
        )
    if want != got:
        raise ValueError(f"{name}: models.json foliage_normals {want} but the export records {got}")


def build_model(
    entry: Mapping[str, Any],
    models_dir: Path | None,
    generated: Mapping[str, Callable[[], Model]],
) -> Model:
    """The model of one ``models.json`` entry: an export from ``models_dir`` (its foliage
    normals already baked in, checked against the entry) or a generated form, to which
    the entry's ``foliage_normals`` is applied here."""
    name = str(entry["name"])
    fn = entry.get("foliage_normals")
    if entry["source"] == "exported":
        if models_dir is None:
            raise ValueError(f"{name}: an exported model needs models_dir")
        return load_exported(
            models_dir,
            name,
            entry["leaf"],
            entry.get("bark", "broadleaf"),
            entry.get("base", "lowest"),
            fruit_part=fruit_part_of(entry),
            flower_part=flower_part_of(entry),
            foliage_normals=fn,
        )
    m = generated[name]()
    if fn:
        from three_dgeo_tiles.vegetation import needles

        if fn["mode"] not in FOLIAGE_NORMAL_MODES:
            raise ValueError(f"{name}: foliage_normals mode {fn['mode']!r} not known")
        m = needles.crown_normals(m, blend=float(fn.get("blend", 1.0)))
    return m


def cabbage_tree(seed: int = 7) -> Model:
    """Tī kōuka (A2, ADR 0088): a stout trunk that branches twice, each branch ending in
    a dense, rounded tuft of long arching strap leaves, with a skirt of dead leaves
    hanging below (``skirt_cabbage``: straw-coloured, not tinted by the palette)."""
    rng = np.random.default_rng(seed)
    pos: list[npt.NDArray[np.float64]] = []
    nrm: list[npt.NDArray[np.float64]] = []
    uv: list[npt.NDArray[np.float64]] = []
    idx: list[npt.NDArray[np.int64]] = []
    #: leaf strips per material: positions, normals, uvs, indices
    strips: dict[str, list[list[npt.NDArray[Any]]]] = {
        "leaves_strap": [[], [], [], []],
        "skirt_cabbage": [[], [], [], []],
    }
    up = np.array([0.0, 1.0, 0.0])

    def cylinder(a: npt.NDArray[np.float64], b: npt.NDArray[np.float64], r0: float,
                 r1: float, sides: int = 8) -> None:  # fmt: skip
        axis = b - a
        length = float(vm.norm(axis))
        w = axis / length
        u = np.cross(w, [0.0, 0.0, 1.0] if abs(w[2]) < 0.9 else [1.0, 0.0, 0.0])
        u /= vm.norm(u)
        v = np.cross(w, u)
        base = sum(len(x) for x in pos)
        ring = []
        for k in range(sides + 1):
            t = 2 * math.pi * k / sides
            d = math.cos(t) * u + math.sin(t) * v
            ring.append((a + r0 * d, b + r1 * d, d, k / sides))
        pos.append(np.array([p for q in ring for p in q[:2]]))
        nrm.append(np.array([q[2] for q in ring for _ in range(2)]))
        uv.append(np.array([[q[3] * 2, s * length / 2] for q in ring for s in (0, 1)]))
        tris = []
        for k in range(sides):
            i0, i1, i2, i3 = base + 2 * k, base + 2 * k + 1, base + 2 * k + 2, base + 2 * k + 3
            tris += [[i0, i2, i1], [i1, i2, i3]]
        idx.append(np.array(tris))

    def strip(mat: str, points: npt.NDArray[np.float64], width: float) -> None:
        """A leaf as a ribbon along ``points``, ``width`` wide, narrowing to the tip."""
        out = strips[mat]
        n = len(points)
        d = points[-1] - points[0]
        side = np.cross(d, up)
        if vm.norm(side) < 1e-6:
            side = np.array([1.0, 0.0, 0.0])
        side = side / vm.norm(side)
        base = sum(len(x) for x in out[0])
        verts, uvs = [], []
        for k, p in enumerate(points):
            t = k / (n - 1)
            w = width * (1.0 - 0.7 * t) / 2
            verts += [p - side * w, p + side * w]
            uvs += [[0.0, t], [1.0, t]]
        nn = np.cross(side, d)
        nn = nn / (vm.norm(nn) or 1.0)
        out[0].append(np.array(verts))
        out[1].append(np.tile(nn, (2 * n, 1)))
        out[2].append(np.array(uvs, dtype=np.float64))
        tris = []
        for k in range(n - 1):
            a, b = base + 2 * k, base + 2 * k + 2
            tris += [[a, a + 1, b + 1], [a, b + 1, b]]
        out[3].append(np.array(tris))

    def tuft(c: npt.NDArray[np.float64], n: int = 110, length: float = 0.9) -> None:
        """Strap leaves in every direction from ``c``, arching under their weight; the
        lower ones droop, so the tuft reads as a rounded head."""
        for _ in range(n):
            az = rng.uniform(0, 2 * math.pi)
            el = math.asin(rng.uniform(-0.75, 1.0))  # uniform over most of the sphere
            d = np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)])
            ln = length * rng.uniform(0.75, 1.1)
            sag = 0.35 * ln * (1.2 - math.sin(el))  # more droop for the outward leaves
            pts = np.array([c + d * ln * t - up * sag * t * t for t in (0.0, 0.35, 0.7, 1.0)])
            strip("leaves_strap", pts, 0.06)
        for _ in range(n // 4):  # the skirt of dead leaves
            az = rng.uniform(0, 2 * math.pi)
            out = np.array([math.cos(az), 0.0, math.sin(az)])
            top = c - up * 0.1 + out * 0.08
            ln = length * rng.uniform(0.6, 0.9)
            pts = np.array([top + out * 0.12 * t - up * ln * t for t in (0.0, 0.5, 1.0)])
            strip("skirt_cabbage", pts, 0.05)

    def branch(a: npt.NDArray[np.float64], d: npt.NDArray[np.float64], length: float,
               r: float, depth: int) -> None:  # fmt: skip
        b = a + d * length
        cylinder(a, b, r, r * 0.85)
        if depth == 0:
            tuft(b + d * 0.05)
            return
        k = int(rng.integers(2, 4))
        az0 = rng.uniform(0, 2 * math.pi)
        for j in range(k):
            az = az0 + 2 * math.pi * j / k + rng.uniform(-0.3, 0.3)
            tilt = rng.uniform(0.45, 0.8)  # radians from vertical
            nd = np.array(
                [math.sin(tilt) * math.cos(az), math.cos(tilt), math.sin(tilt) * math.sin(az)]
            )
            nd = nd + d * 0.15
            branch(b, nd / vm.norm(nd), length * rng.uniform(0.75, 0.95), r * 0.7, depth - 1)

    branch(np.zeros(3), up, 2.6, 0.24, 2)
    parts = [
        Part("bark_cabbage", np.concatenate(pos).astype(np.float32),
             np.concatenate(nrm).astype(np.float32), np.concatenate(uv).astype(np.float32),
             np.concatenate(idx).ravel().astype(np.uint32)),
    ]  # fmt: skip
    for mat in ("leaves_strap", "skirt_cabbage"):
        p_, n_, u_, i_ = strips[mat]
        parts.append(
            Part(mat, np.concatenate(p_).astype(np.float32), np.concatenate(n_).astype(np.float32),
                 np.concatenate(u_).astype(np.float32),
                 np.concatenate(i_).ravel().astype(np.uint32))
        )  # fmt: skip
    return Model(
        "cabbage_tree",
        _normalised(parts),
        licence=MODEL_LICENCE,
        source=f"three_dgeo_tiles.vegetation.instancing.cabbage_tree(seed={seed})",
    )


# -- textures (generated, so their licence is ours) -----------------------------------


def _png(rgba: npt.NDArray[np.uint8]) -> bytes:
    from PIL import Image

    b = io.BytesIO()
    Image.fromarray(rgba).save(b, format="PNG", optimize=True)
    return b.getvalue()


def flower_texture(colour: str, seed: int = 1, size: int = 256) -> bytes:
    """The generated fallback for a flower card (``leaf_<kind>_blossom.png``): alpha-cut
    clusters of small five-petalled flowers in ``colour`` (``#RRGGBB``, the blossom
    colour of the model's phenology profile), each a little lighter or darker, with a
    darker eye. Photo cutouts from the library replace it (``textures.json``)."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng(seed)
    base = np.array([int(colour.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(26):  # clusters
        cx, cy = rng.uniform(0.12, 0.88, 2) * size
        for _ in range(int(rng.integers(4, 9))):  # flowers in the cluster
            fx, fy = cx + rng.normal(0, size * 0.05), cy + rng.normal(0, size * 0.05)
            r = size * rng.uniform(0.018, 0.03)
            c = np.clip(base * rng.uniform(0.86, 1.06), 0, 255).astype(int)
            a0 = rng.uniform(0, 2 * math.pi)
            for k in range(5):
                a = a0 + 2 * math.pi * k / 5
                px, py = fx + math.cos(a) * r, fy + math.sin(a) * r
                d.ellipse([px - r * 0.75, py - r * 0.75, px + r * 0.75, py + r * 0.75],
                          fill=(*c, 255))  # fmt: skip
            eye = np.clip(base * 0.6, 0, 255).astype(int)
            d.ellipse(
                [fx - r * 0.35, fy - r * 0.35, fx + r * 0.35, fy + r * 0.35], fill=(*eye, 255)
            )
    return _png(np.asarray(im, dtype=np.uint8))  # its own colour: never tinted


def fruit_texture(colour: str, seed: int = 1, size: int = 64) -> bytes:
    """The generated fallback for a fruit part (``fruit_<kind>.png``): opaque, ``colour``
    (``#RRGGBB``) with a soft mottle, never tinted. Library textures replace it."""
    rng = np.random.default_rng(seed)
    base = np.array([int(colour.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)
    n = rng.normal(0.0, 1.0, (size, size))
    for _ in range(3):  # a soft mottle, wrapped so it tiles
        n = (n + np.roll(n, 1, 0) + np.roll(n, -1, 0) + np.roll(n, 1, 1) + np.roll(n, -1, 1)) / 5
    n /= max(float(n.std()), 1e-9)
    rgb = np.clip(base[None, None, :] * (1.0 + 0.08 * n[..., None]), 0, 255)
    rgba = np.concatenate([rgb, np.full((size, size, 1), 255.0)], axis=-1)
    return _png(np.round(rgba).astype(np.uint8))


def card_flowers(
    rgba: npt.NDArray[np.float64], leaf_hue: Sequence[float] | None = None
) -> npt.NDArray[np.bool_]:
    """The flower pixels of a card photo (RGBA, 0-255): opaque, not leaf (green clearly
    above red and blue, saturation over 0.2) and not dark twig or bark (luminance under
    0.15). The M12 agent's rule (25 Dec 2026): many cards hold their own leaves and buds,
    which make them read as the species. ``leaf_hue`` (degrees, ``[lo, hi]``; a card's
    textures.json key, opt-in) also counts pixels in that hue band with saturation over
    0.25 as leaf, for leaves that are not green (the bronze young leaves of 'Kanzan')."""
    r, g, b = (rgba[..., i] / 255.0 for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    leaf = (g > r * 1.1) & (g > b * 1.1) & (sat > 0.2)
    if leaf_hue is not None:
        d = np.maximum(mx - mn, 1e-6)
        hue = (
            np.where(
                mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)
            )
            * 60.0
        )
        leaf |= (hue >= leaf_hue[0]) & (hue <= leaf_hue[1]) & (sat > 0.25) & (mx > mn)
    dark = (0.2126 * r + 0.7152 * g + 0.0722 * b) < 0.15
    out: npt.NDArray[np.bool_] = (rgba[..., 3] > 127) & ~leaf & ~dark
    return out


def card_to_colour(png: bytes, colour: str, leaf_hue: Sequence[float] | None = None) -> bytes:
    """A flower-card photo with the mean colour of its flower pixels (:func:`card_flowers`)
    scaled, channel by channel, to ``colour`` (the sourced blossom colour of its
    phenology profile); leaf, bud and twig pixels keep the photo's colour. Photos carry
    their own shading and the viewer lights them again, so raw cutouts render too dark
    (jacaranda nearly black); this keeps the card's detail and the profile's colour, the
    same colour the distant tint uses. Transparent pixels take ``colour``, so mip levels
    do not darken the card from afar."""
    from PIL import Image

    im = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")).astype(np.float64)
    flowers = card_flowers(im, leaf_hue)
    if not flowers.any():
        return png
    want = np.array([int(colour.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)
    gain = np.clip(want / np.maximum(im[flowers][:, :3].mean(axis=0), 1.0), 0.25, 4.0)
    im[flowers, :3] = np.clip(im[flowers, :3] * gain, 0, 255)
    # the transparent pixels' colour bleeds into the visible ones in the mip levels, so
    # it takes the target colour too (a dark bleed made distant cards near black)
    im[im[..., 3] <= 127, :3] = want
    return _png(np.round(im).astype(np.uint8))


def leaf_texture(kind: str, seed: int = 1, size: int = 256) -> bytes:
    """An alpha-masked leaf cluster: broadleaf ovals, pine needles or a single strap."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    greens = {
        "broadleaf": [(70, 102, 48), (88, 120, 58), (60, 90, 44), (104, 132, 66)],
        "needle": [(46, 72, 46), (56, 84, 50), (40, 64, 42)],
        "strap": [(108, 128, 70), (96, 118, 62), (122, 140, 80)],
        "fine": [(88, 112, 60), (104, 126, 70), (76, 100, 54)],
        "succulent": [(96, 122, 84), (84, 110, 74), (108, 132, 92)],
        "pad": [(104, 136, 80), (92, 124, 72), (116, 146, 88)],
        "fan": [(92, 120, 70), (104, 132, 80), (84, 110, 64)],
        "frond": [(84, 112, 58), (96, 124, 66), (76, 104, 52)],
        "fern": [(80, 112, 52), (92, 124, 60), (70, 100, 46)],
    }[kind]
    if kind == "strap":
        d.rectangle([0, 0, size, size], fill=(*greens[0], 255))
        for _ in range(40):
            x = int(rng.integers(0, size))
            d.line([x, 0, x, size], fill=(*greens[int(rng.integers(0, len(greens)))], 255), width=2)
    elif kind == "succulent":
        # Saguaro skin (A3): opaque, faint vertical grooves (the ribs are geometry) and
        # rows of pale areoles with spines along each rib crest.
        d.rectangle([0, 0, size, size], fill=(*greens[0], 255))
        for x in range(0, size, size // 8):
            d.line([x, 0, x, size], fill=(*greens[1], 255), width=3)
            for y in range(int(rng.integers(0, 12)), size, 22):
                cx = x + size // 16
                d.ellipse([cx - 3, y - 3, cx + 3, y + 3], fill=(196, 190, 170, 255))
                for a in rng.uniform(0, 2 * math.pi, 4):
                    d.line([cx, y, cx + 9 * math.cos(a), y + 9 * math.sin(a)],
                           fill=(214, 208, 190, 255), width=1)  # fmt: skip
    elif kind == "pad":
        # Prickly pear pad (A3): opaque, mottled, with a grid of areoles and spines.
        d.rectangle([0, 0, size, size], fill=(*greens[0], 255))
        for _ in range(300):
            x, y = rng.uniform(0, size, 2)
            c = greens[int(rng.integers(0, len(greens)))]
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(*c, 255))
        for gx in range(16, size, 32):
            for gy in range(16, size, 32):
                x, y = gx + (gy // 32 % 2) * 16, gy
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(150, 120, 80, 255))
                for a in rng.uniform(0, 2 * math.pi, 3):
                    d.line([x, y, x + 10 * math.cos(a), y + 10 * math.sin(a)],
                           fill=(222, 214, 190, 255), width=1)  # fmt: skip
    elif kind == "fine":
        # Small leaflets (palo verde, mesquite, creosote, ocotillo; A3): many small ovals
        # along a few midribs.
        for _ in range(16):
            x0, y0 = rng.uniform(0.15, 0.85, 2) * size
            a = rng.uniform(0, 2 * math.pi)
            ln = rng.uniform(0.3, 0.5) * size
            for f in np.linspace(0.05, 1.0, 16):
                cx, cy = x0 + math.cos(a) * ln * f, y0 + math.sin(a) * ln * f
                for side in (-1, 1):
                    lx = cx + math.cos(a + side * math.pi / 2) * 9
                    ly = cy + math.sin(a + side * math.pi / 2) * 9
                    c = greens[int(rng.integers(0, len(greens)))]
                    d.ellipse([lx - 8, ly - 5, lx + 8, ly + 5], fill=(*c, 255))
    elif kind == "needle":
        # Tufts (ADR 0088): twigs from the card's edge toward its centre, each with
        # forward-swept needles, as on a radiata pine shoot.
        for _ in range(7):
            a = rng.uniform(0, 2 * math.pi)
            x0, y0 = size / 2 + math.cos(a) * size * 0.42, size / 2 + math.sin(a) * size * 0.42
            tw = a + math.pi + rng.uniform(-0.5, 0.5)
            tl = rng.uniform(0.35, 0.55) * size
            tx, ty = math.cos(tw) * tl, math.sin(tw) * tl
            d.line([x0, y0, x0 + tx, y0 + ty], fill=(70, 60, 45, 255), width=3)
            for _ in range(110):
                t = rng.uniform(0.1, 1.0)
                px, py = x0 + tx * t, y0 + ty * t
                na = tw + float(rng.choice([-1, 1])) * rng.uniform(0.35, 0.95)
                nl = rng.uniform(0.12, 0.2) * size
                c = greens[int(rng.integers(0, len(greens)))]
                d.line(
                    [px, py, px + math.cos(na) * nl, py + math.sin(na) * nl],
                    fill=(*c, 255),
                    width=2,
                )
    elif kind == "fan":
        # Palmate blade (ADR 0090): pleated segments radiating from the top centre over
        # 160 degrees (the geometry's planar UV), with split tips.
        for j in range(44):
            a = math.radians(-80 + 160 * (j + 0.5) / 44)
            half = math.radians(160 / 44 / 2) * 0.8
            r_tip = size * rng.uniform(0.86, 0.99)
            pts = [(size / 2, 0.0)]
            for aa, rr in ((a - half, r_tip * 0.92), (a, r_tip), (a + half, r_tip * 0.92)):
                pts.append((size / 2 + rr * math.sin(aa), rr * math.cos(aa)))
            c = greens[j % len(greens)]
            d.polygon(pts, fill=(*c, 255))
        d.ellipse([size / 2 - 10, -10, size / 2 + 10, 10], fill=(*greens[0], 255))
    elif kind in ("frond", "fern"):
        # Pinnate frond (palm) or bipinnate frond (fern), ADR 0090: a midrib down the
        # middle (u = 0.5) from the base (v = 0, top) to the tip, leaflets angled toward
        # the tip on both sides, longest in the middle.
        fern = kind == "fern"
        d.line([size / 2, 0, size / 2, size], fill=(*greens[0], 255), width=3)
        step = 8 if fern else 9
        for y in range(8, size - 4, step):
            t = y / size
            reach = (size / 2 - 4) * (math.sin(math.pi * min(t * 1.15, 1.0)) ** 0.6)
            for sgn in (-1, 1):
                c = greens[int(rng.integers(0, len(greens)))]
                x1 = size / 2 + sgn * reach
                y1 = y + reach * (0.35 if fern else 0.55)
                if fern:  # pinnules along each pinna
                    d.line([size / 2, y, x1, y1], fill=(*c, 255), width=3)
                    for f in np.linspace(0.08, 0.92, 11):
                        px, py = size / 2 + (x1 - size / 2) * f, y + (y1 - y) * f
                        ln = 7.0 * (1.15 - f)
                        d.line([px, py, px - sgn * ln * 0.3, py + ln * 1.2], fill=(*c, 255),
                               width=4)  # fmt: skip
                else:  # wide leaflets: thin ones vanish in the smaller mip levels
                    d.line([size / 2, y, x1, y1], fill=(*c, 255), width=6)
    else:
        for _ in range(14):
            cx, cy = rng.uniform(0.2, 0.8, 2) * size
            ang = rng.uniform(0, 180)
            w, h = rng.uniform(0.12, 0.2) * size, rng.uniform(0.25, 0.38) * size
            leaf = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            ImageDraw.Draw(leaf).ellipse(
                [size / 2 - w / 2, size / 2 - h / 2, size / 2 + w / 2, size / 2 + h / 2],
                fill=(*greens[int(rng.integers(0, len(greens)))], 255),
            )
            leaf = leaf.rotate(ang, center=(size / 2, size / 2))
            im.alpha_composite(leaf, (int(cx - size / 2), int(cy - size / 2)))
    return _png(_neutral(np.asarray(im, dtype=np.uint8)))


def _neutral(rgba: npt.NDArray[np.uint8]) -> npt.NDArray[np.uint8]:
    """Near-white luminance with the same pattern, the opaque texels' mean at
    ``LEAF_TEXTURE_MEAN``, so ``baseColorFactor`` (the crown colour) sets the colour."""
    rgb = rgba[..., :3].astype(np.float64) / 255
    lum = vm.dot(rgb, np.array([0.2126, 0.7152, 0.0722]))
    opaque = rgba[..., 3] > 0
    if not opaque.any():
        return rgba
    v = lum / lum[opaque].mean() * LEAF_TEXTURE_MEAN
    v = np.clip(v, 0, 1)
    v = v / v[opaque].mean() * LEAF_TEXTURE_MEAN  # once more after the clip
    out = rgba.copy()
    out[..., :3] = np.clip(np.round(v * 255), 0, 255).astype(np.uint8)[..., None]
    return out


#: The twins' texture brightness against the leaves' (ADR 0101). The leaf cards get
#: ``LEAF_GAIN``; at a factor of 1 the twins measured 1.29 (Ottawa) and 1.09 (Tapajós) x
#: the detailed trees on screen, and 1.03 and 1.2 x the far form, so they are set to 0.9
#: on screen (the viewer writes sRGB: factor 0.9 ** 2.2), within about 16% of both.
MID_BRIGHTNESS = round(0.9**2.2, 3)


def mid_texture(seed: int = 5, size: int = 128) -> bytes:
    """The mid-range crowns' texture (ADR 0101): opaque, neutral, clumped noise (leaf
    clusters with darker gaps) of mean ``LEAF_TEXTURE_MEAN x MID_BRIGHTNESS``, so a twin
    is as bright on screen as its detailed tree under the same tint."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0.0, 1.0, (size, size))
    for _ in range(6):  # smoothing to clumps a few texels across, wrapped so it tiles
        n = (n + np.roll(n, 1, 0) + np.roll(n, -1, 0) + np.roll(n, 1, 1) + np.roll(n, -1, 1)) / 5
    n /= max(float(n.std()), 1e-9)
    v = np.tanh(1.5 * n) * 0.22  # clusters and gaps, not a smooth wash
    v = LEAF_TEXTURE_MEAN * MID_BRIGHTNESS + v - float(v.mean())
    g = np.clip(np.rint(v * 255), 0, 255).astype(np.uint8)
    rgba = np.dstack([g, g, g, np.full_like(g, 255)])
    return _png(rgba)


def with_mid_texture(textures: TextureSet) -> TextureSet:
    """``textures`` plus the mid-range crowns' texture, for a library with the twins
    only, so a plain library stays byte for byte as it was (ADR 0101)."""
    files = dict(textures.files) | {"leaf_mid.png": mid_texture()}
    records = dict(textures.records) | {"leaf_mid.png": {"licence": GENERATED_TEXTURES}}
    return TextureSet(files, records)


#: Suffix of a model's mid-range twin (ADR 0101).
MID_SUFFIX = "_mid"
#: Bump whenever ``mid_model`` changes: a library with the twins is version
#: ``<LIBRARY_VERSION>-mid<MID_VERSION>``, so a stored library never mismatches.
MID_VERSION = "7"


#: Suffix of a model's middle version, drawn between the mid-range twin and the full
#: model (owner, hub #65, 31 December 2026: display speed; flora's interface).
MIDDLE_SUFFIX = "_middle"
#: Bump whenever ``middle_model`` changes: a library with middle versions is version
#: ``...-middle<MIDDLE_VERSION>``.
MIDDLE_VERSION = "0"
#: A model at or under this many triangles is drawn whole at the middle level too.
MIDDLE_MAX_TRIANGLES = 2500


def middle_model(m: Model, textures: TextureSet | None = None) -> Model | None:
    """A model's middle version, about 2,000 triangles, for views from about 40 to 150 m,
    with the full model's materials and textures (flora). None: the full model is drawn
    at the middle level too (already small, or a shape not handled yet).

    Placeholder until flora's reduction lands: every model is drawn whole."""
    del m, textures
    return None


def _model_digest(m: Model, textures: TextureSet | None) -> str:
    """What a middle version depends on: the model's geometry, the textures (the leaf
    cut-out) and ``MIDDLE_VERSION``."""
    h = hashlib.sha256(f"middle:{MIDDLE_VERSION}:{m.name}".encode())
    for q in m.parts:
        h.update(q.name.encode())
        for a in (q.positions, q.normals, q.uvs, q.indices):
            h.update(np.ascontiguousarray(a).tobytes())
    for name, data in sorted((textures.files if textures else {}).items()):
        h.update(name.encode())
        h.update(hashlib.sha256(data).digest())
    return h.hexdigest()[:24]


def cached_middle_model(
    m: Model, textures: TextureSet | None, cache_dir: Path | None
) -> Model | None:
    """:func:`middle_model`, kept in ``cache_dir`` (the data folder's cache, outside the
    product) by a digest of everything it depends on, since the reduction takes seconds
    to minutes per model. None is kept too. Without ``cache_dir``: no cache."""
    if cache_dir is None:
        return middle_model(m, textures)
    path = cache_dir / f"{m.name}-{_model_digest(m, textures)}.npz"
    if path.is_file():
        with np.load(path, allow_pickle=False) as z:
            if bool(z["none"]):
                return None
            parts = tuple(
                Part(str(z[f"name{i}"]), z[f"pos{i}"], z[f"nrm{i}"], z[f"uv{i}"], z[f"idx{i}"])
                for i in range(int(z["parts"]))
            )
            return Model(str(z["model"]), parts, str(z["licence"]), str(z["source"]))
    mm = middle_model(m, textures)
    arrays: dict[str, Any] = {"none": np.array(mm is None)}
    if mm is not None:
        arrays |= {"parts": np.array(len(mm.parts)), "model": np.array(mm.name),
                   "licence": np.array(mm.licence), "source": np.array(mm.source)}  # fmt: skip
        for i, q in enumerate(mm.parts):
            arrays |= {f"name{i}": np.array(q.name), f"pos{i}": q.positions,
                       f"nrm{i}": q.normals, f"uv{i}": q.uvs, f"idx{i}": q.indices}  # fmt: skip
    cache_dir.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrays)
    tmp.replace(path)  # whole or absent, with builds in parallel
    return mm


def mid_model(m: Model) -> Model:
    """A model's low-poly mid-range twin (ADR 0101), at the model's own scale, so it stands
    in the same place at the same size, on a five-sided trunk (10 triangles):

    - needle leaves (conifers): an opaque cone fitted to the leaves (16 triangles);
    - succulent (columnar cacti): an opaque column (16 triangles), no trunk;
    - no leaves (snags, stumps, dead trees): the model itself, already low-poly;
    - otherwise: an opaque crown ellipsoid fitted to the leaves (48 triangles).

    A model whose crown none of these fits (many columns, several heads) has its own twin in
    its module's ``MID_TWINS``, in metres; it is scaled here to the model's full height, so
    nothing jumps at the switch."""
    from three_dgeo_tiles.vegetation.amazon_models import lobe
    from three_dgeo_tiles.vegetation.desert_models import Builder

    own = _own_twins().get(m.name)
    if own is not None:
        return _mid(m, _to_height_of(m, own()), _own_lifts().get(m.name, MID_NORMAL_LIFT))
    leaves = [q for q in m.parts if q.name.startswith("leaves")]
    if not leaves:  # a twin never carries fruit or flowers (near tiles only)
        kept = tuple(q for q in m.parts if not q.name.startswith(SEASONAL_PREFIXES))
        return Model(m.name + MID_SUFFIX, kept, licence=m.licence,
                     source=f"mid-range twin of {m.name}")  # fmt: skip
    bark = next((q.name for q in m.parts if q.name.startswith("bark")), "bark")
    p = np.concatenate([q.positions for q in leaves]).astype(np.float64)
    lo, hi = np.percentile(p, 2, axis=0), np.percentile(p, 98, axis=0)
    hi[1] = p[:, 1].max()  # the full height: a shorter twin would shrink at the switch
    centre = (lo + hi) / 2
    centre[0] = centre[2] = 0.0  # on the trunk axis
    r_xz = max(m.crown_radius_m, 0.2)
    radii = (r_xz, max((hi[1] - lo[1]) / 2, 0.2), r_xz)
    b = Builder()
    names = {q.name for q in leaves}
    if names == {"leaves_succulent"}:
        y0, y1 = max(float(lo[1]), 0.0), float(hi[1])
        b.tube("leaves_mid", np.array([[0.0, y0, 0.0], [0.0, y1, 0.0]]),
               np.array([r_xz, r_xz * 0.8]), 8)  # fmt: skip
        return _mid(m, b)
    if "leaves_needle" in names:
        b.tube("leaves_mid", np.array([[0.0, float(lo[1]), 0.0], [0.0, float(hi[1]), 0.0]]),
               np.array([r_xz * 1.1, r_xz * 0.05]), 8)  # fmt: skip
        top = float(lo[1]) + 0.1 * (float(hi[1]) - float(lo[1]))
    else:
        lobe(b, centre, radii, nu=8, nv=4, mat="leaves_mid")
        top = max(float(lo[1]) + 0.3 * radii[1], 0.5)
    r0 = max(0.02 * REF_HEIGHT_M, 0.08)
    b.tube(bark, np.array([[0.0, 0.0, 0.0], [0.0, top, 0.0]]), np.array([r0, r0 * 0.7]), 5)
    return _mid(m, b)


MIDDLE_SUFFIX = "_middle"
#: Bumped whenever the middle versions change; joins the library version of the sites that
#: use them, as :data:`MID_VERSION` does.
MIDDLE_VERSION = "1"


def middle_model(m: Model, textures: TextureSet) -> Model | None:
    """A model's middle version (about 2,000 triangles), drawn between its full form and its
    mid-range twin; None when the full form is light enough to serve (ADR 0101)."""
    from three_dgeo_tiles.vegetation import middle

    parts = middle.middle_parts(
        m.parts, middle.cutouts(textures.files, MATERIALS), SEASONAL_PREFIXES
    )
    if parts is None:
        return None
    return Model(m.name + MIDDLE_SUFFIX, parts, licence=m.licence,
                 source=f"middle version of {m.name}")  # fmt: skip


def _own_twins() -> dict[str, Any]:
    """The twins that the generated models' modules draw themselves, by model name."""
    out: dict[str, Any] = {}
    for mod in _form_modules():
        out |= getattr(mod, "MID_TWINS", {})
    return out


def _own_lifts() -> dict[str, float]:
    """The normals' lift (:data:`MID_NORMAL_LIFT`) of twins that are not crowns, from the
    modules' ``MID_LIFTS``, by model name: upright columns catch too much light with it."""
    out: dict[str, float] = {}
    for mod in _form_modules():
        out |= getattr(mod, "MID_LIFTS", {})
    return out


def _to_height_of(m: Model, b: Any) -> Any:
    """``b`` moved and scaled to stand from the model's lowest point to its highest, flowers
    and fruit apart (:func:`_normalised`)."""
    p = np.concatenate([q.positions for q in m.parts if not q.name.startswith(SEASONAL_PREFIXES)])
    lo, hi = float(p[:, 1].min()), float(p[:, 1].max())
    ys = np.concatenate([a[:, 1] for q in b.parts.values() for a in q[0]])
    y0, y1 = float(ys.min()), float(ys.max())
    if y1 <= y0:
        raise ValueError(f"the mid-range twin of {m.name} has no height")
    k = (hi - lo) / (y1 - y0)
    shift = np.array([0.0, lo - k * y0, 0.0])
    for q in b.parts.values():
        q[0][:] = [a * k + shift for a in q[0]]
    return b


#: The twins' crown normals are bent towards up by this much (ADR 0101): an opaque
#: ellipsoid's shaded sides took the blue sky light and read blue-grey against the far
#: form, whose merged crowns face up.
MID_NORMAL_LIFT = 1.0


def _mid(m: Model, b: Any, lift: float = MID_NORMAL_LIFT) -> Model:
    for mat, q in b.parts.items():
        if mat == "leaves_mid":
            n = np.concatenate(q[1]).astype(np.float64)
            n[:, 1] += lift
            norm = vm.norm(n, axis=1, keepdims=True)
            n = np.where(norm > 1e-6, n / np.maximum(norm, 1e-9), [0.0, 1.0, 0.0])  # the pole
            q[1][:] = [n]
    parts = tuple(
        Part(mat, np.concatenate(q[0]).astype(np.float32),
             np.concatenate(q[1]).astype(np.float32),
             np.concatenate(q[2]).astype(np.float32),
             np.concatenate(q[3]).ravel().astype(np.uint32))
        for mat, q in sorted(b.parts.items())
    )  # fmt: skip
    return Model(
        m.name + MID_SUFFIX, parts, licence=m.licence, source=f"mid-range twin of {m.name}"
    )


def bark_texture(
    seed: int = 2,
    size: int = 128,
    base: tuple[int, int, int] = (92, 76, 60),
    kind: str | None = None,
) -> bytes:
    """Tileable bark: vertical streaks plus noise (grey-brown by default). ``kind``
    ``"bamboo"``: a smooth culm with one node ring per tile (see :func:`_bamboo_culm`)."""
    if kind == "bamboo":
        return _png(_bamboo_culm(seed, size, base))
    if kind is not None:
        raise ValueError(f"unknown bark kind {kind!r}")
    rng = np.random.default_rng(seed)
    cols = rng.normal(0, 1, size)
    cols = np.convolve(np.tile(cols, 3), np.ones(5) / 5, mode="same")[size : 2 * size]
    noise = rng.normal(0, 0.35, (size, size))
    v = 0.5 + 0.18 * cols[None, :] + 0.1 * noise
    base_rgb = np.array(base, dtype=np.float64)
    rgb = np.clip(base_rgb[None, None, :] * (0.6 + 0.8 * v[..., None]), 0, 255)
    rgba = np.concatenate([rgb, np.full((size, size, 1), 255.0)], axis=-1)
    return _png(rgba.astype(np.uint8))


def _bamboo_culm(seed: int, size: int, base: tuple[int, int, int]) -> npt.NDArray[np.uint8]:
    """A bamboo culm (``clump_models.bamboo``): smooth and glossy, faint fine streaks,
    and a node ring across the tile's top and bottom edge (a pale ridge over a dark
    groove), so it tiles once per internode along v."""
    rng = np.random.default_rng(seed)
    cols = rng.normal(0, 1, size)
    cols = np.convolve(np.tile(cols, 3), np.ones(3) / 3, mode="same")[size : 2 * size]
    v = 0.62 + 0.05 * cols[None, :] + 0.03 * rng.normal(0, 1, (size, size))
    rows = np.arange(size, dtype=np.float64)
    d = np.minimum(rows, size - rows) / size  # distance from the node, 0..0.5
    v += 0.12 * np.sin(math.pi * np.clip(d * 2.0, 0, 1))[:, None]  # internode sheen
    v += np.where(rows < size * 0.03, 0.22, 0.0)[:, None]  # the ridge above the node
    groove = (rows >= size * 0.97) | ((rows >= size * 0.03) & (rows < size * 0.06))
    v -= np.where(groove, 0.25, 0.0)[:, None]
    rgb = np.clip(np.array(base, dtype=np.float64)[None, None, :] * (0.5 + 0.8 * v[..., None]),
                  0, 255)  # fmt: skip
    return np.concatenate([rgb, np.full((size, size, 1), 255.0)], axis=-1).astype(np.uint8)


MATERIALS: dict[str, dict[str, Any]] = {
    "bark": {"texture": "bark.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_pine": {"texture": "bark_pine.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_cabbage": {"texture": "bark_cabbage.png", "alpha": False, "color": [1, 1, 1, 1]},
    # desert plants (A3, ADR 0089): closed succulent surfaces are opaque and tinted
    "leaves_succulent": {"texture": "leaf_succulent.png", "alpha": False, "color": [1, 1, 1, 1]},
    "leaves_pad": {"texture": "leaf_pad.png", "alpha": False, "color": [1, 1, 1, 1]},
    "leaves_fine": {"texture": "leaf_fine.png", "alpha": True, "color": [1, 1, 1, 1]},
    "bark_paloverde": {"texture": "bark_paloverde.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_mesquite": {"texture": "bark_mesquite.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_ocotillo": {"texture": "bark_ocotillo.png", "alpha": False, "color": [1, 1, 1, 1]},
    # palms and tree fern (model batch, ADR 0090)
    "leaves_fan": {"texture": "leaf_fan.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_frond": {"texture": "leaf_frond.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_fern": {"texture": "leaf_fern.png", "alpha": True, "color": [1, 1, 1, 1]},
    "bark_palm": {"texture": "bark_palm.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_phoenix": {"texture": "bark_phoenix.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_crownshaft": {"texture": "bark_crownshaft.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_fern": {"texture": "bark_fern.png", "alpha": False, "color": [1, 1, 1, 1]},
    # tī kōuka's dead-leaf skirt: straw, not the crown colour (ADR 0088)
    "skirt_cabbage": {"texture": "leaf_strap.png", "alpha": True, "color": [0.72, 0.62, 0.45, 1]},
    "leaves_broadleaf": {"texture": "leaf_broadleaf.png", "alpha": True, "color": [1, 1, 1, 1]},
    # the mid-range crowns (ADR 0101): opaque, a neutral noise of mean LEAF_TEXTURE_MEAN
    "leaves_mid": {"texture": "leaf_mid.png", "alpha": False, "color": [1, 1, 1, 1]},
    "leaves_oak": {"texture": "leaf_oak.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_aspen": {"texture": "leaf_aspen.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_pinnate": {"texture": "leaf_pinnate.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_needle": {"texture": "leaf_needle.png", "alpha": True, "color": [1, 1, 1, 1]},
    "leaves_strap": {"texture": "leaf_strap.png", "alpha": True, "color": [1, 1, 1, 1]},
}


def _kind_seed(kind: str) -> int:
    return 100 + int(hashlib.sha256(kind.encode()).hexdigest()[:6], 16) % 9000


def _kind_bark_base(kind: str) -> tuple[int, int, int]:
    """A grey-brown bark base colour from the kind's name, for its generated fallback."""
    h = hashlib.sha256(b"bark:" + kind.encode()).digest()
    v = 70 + h[0] % 50
    return (v + h[1] % 16, v - 6 + h[2] % 10, v - 16 + h[3] % 10)


def data_kinds(models: list[dict[str, Any]] | None = None) -> dict[str, dict[str, str]]:
    """Leaf and bark kinds named in ``models.json`` that have no entry in the built-in
    :data:`MATERIALS` table (library 1.6.0 on; ADR 0111). Each gets a material and a
    generated fallback texture without code: ``leaves_<kind>`` (alpha) uses
    ``leaf_<kind>.png``, ``bark_<kind>`` uses ``bark_<kind>.png``. An entry's optional
    ``leaf_card`` (``broadleaf`` by default, or another :func:`leaf_texture` kind such as
    ``needle``) picks the generated leaf. An entry's optional ``blossom_card`` names a
    flower-card kind (blossom level 2): material ``leaves_<kind>_blossom``, texture
    ``leaf_<kind>_blossom.png``, its generated fallback in the blossom colour of the
    first of the model's species with a flowering phenology profile (white without).
    An entry's optional ``fruit`` (``{"part": "fruit_<kind>", "profile": <id>}``; §5.4
    amendment, 0.118.0) names its fruit part, material ``fruit_<kind>`` (opaque, not
    tinted) and texture ``fruit_<kind>.png``, generated in the kind's colour in
    :data:`FRUIT_KINDS`, else the profile's fruit ``colour``, else :data:`FRUIT_COLOUR`;
    the profile must have a fruit window.
    An entry's optional ``flower`` (``{"part": "flower_<kind>", "profile": <id>}``; §5.4
    amendment, hub #47, 25 Dec 2026) names its flower part, material ``flower_<kind>``
    (alpha-cut, double-sided, not tinted) and texture ``flower_<kind>.png``, generated in
    the profile's blossom colour; the profile must have a blossom window.
    Returns ``{"leaf": {kind: card}, "bark": {kind: ""}, "blossom": {kind: colour},
    "fruit": {kind: colour}}``, sorted, plus ``"flower": {kind: colour}`` once a model
    has flowers."""
    if models is None:
        models = json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]
    leaf: dict[str, str] = {}
    bark: dict[str, str] = {}
    blossom: dict[str, str] = {}
    fruit: dict[str, str] = {}
    flower: dict[str, str] = {}
    for m in models:
        if m.get("flower"):
            kind, colour = _flower_kind(m)
            if flower.setdefault(kind, colour) != colour:
                raise ValueError(f"models.json: flower part {m['flower']['part']!r}: two colours")
        if m.get("fruit"):
            kind, colour = _fruit_kind(m)
            if fruit.setdefault(kind, colour) != colour:
                raise ValueError(f"models.json: fruit part {m['fruit']['part']!r}: two colours")
        if m.get("blossom_card"):
            colour = _blossom_colour(m.get("species") or [])
            if blossom.setdefault(m["blossom_card"], colour) != colour:
                raise ValueError(f"models.json: blossom card {m['blossom_card']!r}: two colours")
        if m.get("source") != "exported":
            continue
        lk, bk = m.get("leaf"), m.get("bark", "broadleaf")
        if lk and f"leaves_{lk}" not in _BUILTIN_MATERIALS:
            card = m.get("leaf_card", "broadleaf")
            if leaf.setdefault(lk, card) != card:
                raise ValueError(f"models.json: leaf kind {lk!r} has two leaf_card values")
        if bk and bk != "broadleaf" and f"bark_{bk}" not in _BUILTIN_MATERIALS:
            bark[bk] = ""
    return {
        "leaf": dict(sorted(leaf.items())),
        "bark": dict(sorted(bark.items())),
        "blossom": dict(sorted(blossom.items())),
        "fruit": dict(sorted(fruit.items())),
        **({"flower": dict(sorted(flower.items()))} if flower else {}),
    }


def _fruit_kind(m: Mapping[str, Any]) -> tuple[str, str]:
    """(kind, generated texture colour) of a ``models.json`` entry's ``fruit``, checked."""
    from three_dgeo_tiles.vegetation import phenology

    f = m["fruit"]
    part, pid = str(f.get("part") or ""), str(f.get("profile") or "")
    if not part.startswith(FRUIT_PREFIX) or part == FRUIT_PREFIX:
        raise ValueError(f"models.json {m.get('name')!r}: fruit part must be fruit_<kind>")
    if pid not in phenology.profile_ids():
        raise ValueError(f"models.json {m.get('name')!r}: unknown fruit profile {pid!r}")
    window = phenology.fruit_window(pid)
    if window is None:
        raise ValueError(f"models.json {m.get('name')!r}: profile {pid!r} has no fruit window")
    kind = part.removeprefix(FRUIT_PREFIX)
    colour = FRUIT_KINDS.get(kind) or str(window.get("colour", FRUIT_COLOUR))
    return kind, colour.upper()


def _flower_kind(m: Mapping[str, Any]) -> tuple[str, str]:
    """(kind, generated texture colour: the profile's blossom colour) of a
    ``models.json`` entry's ``flower``, checked."""
    from three_dgeo_tiles.vegetation import phenology

    f = m["flower"]
    part, pid = str(f.get("part") or ""), str(f.get("profile") or "")
    if not part.startswith(FLOWER_PREFIX) or part == FLOWER_PREFIX:
        raise ValueError(f"models.json {m.get('name')!r}: flower part must be flower_<kind>")
    if pid not in phenology.profile_ids():
        raise ValueError(f"models.json {m.get('name')!r}: unknown flower profile {pid!r}")
    b = phenology.profile(pid).get("blossom")
    if not b:
        raise ValueError(f"models.json {m.get('name')!r}: profile {pid!r} has no blossom window")
    return part.removeprefix(FLOWER_PREFIX), str(b["colour"]).upper()


def flower_part_of(entry: Mapping[str, Any]) -> str | None:
    """A ``models.json`` entry's flower part (``flower_<kind>``), or None."""
    f = entry.get("flower")
    return str(f["part"]) if f else None


def flower_profiles(models: list[dict[str, Any]] | None = None) -> dict[str, str]:
    """Model name to flower profile id, for the models in ``models.json`` with a
    ``flower`` (§5.4 amendment, hub #47, 25 Dec 2026; :func:`instanced_glb` ``flowers``)."""
    if models is None:
        models = json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: str(m["flower"]["profile"]) for m in models if m.get("flower")}


def fruit_part_of(entry: Mapping[str, Any]) -> str | None:
    """A ``models.json`` entry's fruit part (``fruit_<kind>``), or None."""
    f = entry.get("fruit")
    return str(f["part"]) if f else None


def fruit_profiles(models: list[dict[str, Any]] | None = None) -> dict[str, str]:
    """Model name to fruit profile id, for the models in ``models.json`` with a
    ``fruit`` (§5.4 amendment, 0.118.0; :func:`instanced_glb` ``fruits``)."""
    if models is None:
        models = json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: str(m["fruit"]["profile"]) for m in models if m.get("fruit")}


def _blossom_colour(species: list[str]) -> str:
    """The blossom colour of the first taxon in ``species`` whose phenology profile
    flowers, else white: the generated flower card's colour."""
    from three_dgeo_tiles.vegetation import phenology

    for taxon in species:
        pid = phenology.blossom_profile_of(taxon) or phenology.profile_of(taxon)
        b = phenology.profile(pid).get("blossom")
        if b:
            return str(b["colour"]).upper()
    return "#FFFFFF"


def blossom_cards(models: list[dict[str, Any]] | None = None) -> dict[str, str]:
    """Model name to flower-card kind, for the models in ``models.json`` with a
    ``blossom_card`` (blossom level 2; :func:`instanced_glb` ``blossom_cards``)."""
    if models is None:
        models = json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: m["blossom_card"] for m in models if m.get("blossom_card")}


_BUILTIN_MATERIALS = dict(MATERIALS)
_DATA_KINDS = data_kinds()
for _k in _DATA_KINDS["leaf"]:
    MATERIALS[f"leaves_{_k}"] = {"texture": f"leaf_{_k}.png", "alpha": True, "color": [1, 1, 1, 1]}
for _k in _DATA_KINDS["bark"]:
    MATERIALS[f"bark_{_k}"] = {"texture": f"bark_{_k}.png", "alpha": False, "color": [1, 1, 1, 1]}
for _k in _DATA_KINDS["blossom"]:  # untinted: a flower card keeps its own colour
    MATERIALS[f"leaves_{_k}_blossom"] = {
        "texture": f"leaf_{_k}_blossom.png",
        "alpha": True,
        "color": [1, 1, 1, 1],
    }
# fruit (§5.4 amendment, 0.118.0): opaque, untinted; a material and a generated texture
# only once a model in models.json has that fruit, so other libraries stay as they were
for _k in _DATA_KINDS.get("fruit", {}):
    MATERIALS[f"{FRUIT_PREFIX}{_k}"] = {
        "texture": f"{FRUIT_PREFIX}{_k}.png",
        "alpha": False,
        "color": [1, 1, 1, 1],
    }
# flowers (§5.4 amendment, hub #47, 25 Dec 2026): alpha-cut and double-sided like leaves,
# untinted; registered only once a model in models.json has that flower kind
for _k in _DATA_KINDS.get("flower", {}):
    MATERIALS[f"{FLOWER_PREFIX}{_k}"] = {
        "texture": f"{FLOWER_PREFIX}{_k}.png",
        "alpha": True,
        "color": [1, 1, 1, 1],
        "emissive": FLOWER_EMISSIVE,
    }


#: The generated forms of library 1.15.0, by module.
FORM_MODULES: dict[str, tuple[str, ...]] = {
    "tiered_models": ("norfolk_pine", "terminalia"),
    "root_models": ("banyan", "mangrove"),
    "clump_models": ("bamboo", "cholla"),
    "tropical_models": ("coconut_palm", "frangipani"),
    "nz_models": ("pohutukawa_dome", "ohia"),
    # kānuka and mānuka, for New Zealand's native scrub (V1-PLAN V3s)
    "kunzea_models": ("kanuka", "kanuka_young", "manuka"),
    # the iconic species, after the M12 agent's sourced form reports (Forms_iconic)
    "emergent_models": ("ceiba_emergent", "dinizia_emergent", "dipteryx_emergent"),
    "stiltpalm_models": ("socratea_palm", "iriartea_palm"),
    "baobab_models": ("baobab_digitata", "baobab_grandidieri", "baobab_gregorii"),
    "nzforest_models": ("kauri_mature", "kauri_ricker", "nikau_palm"),
    "africa_models": ("quiver_tree", "kigelia_sausage"),
    "samerica_models": ("wax_palm", "ombu", "silk_floss"),
    "sea_models": ("tualang", "keruing"),
    "conifer2_models": ("bristlecone_strip", "bristlecone_young", "montezuma_cypress"),
    "dryland_models": ("dragon_blood", "umbrella_thorn_flat", "umbrella_thorn_round"),
    "pandanus_models": ("pandanus",),
    "malaysia_models": (
        "meranti_red_lowland",
        "seraya_hill",
        "kapur",
        "chengal",
        "hopea_subcanopy",
    ),
    # close-view grass and tussock tufts (owner, hub #47, 26 Dec 2026; m12's target forms)
    "grass_models": (
        "alang_alang",
        "alang_alang_flowering",
        "bluestem_little",
        "grass_rough",
        "harakeke",
        "harakeke_flowering",
        "marram",
        "pampas",
        "toetoe",
        "toetoe_flowering",
        "triodia_hummock",
        "triodia_hummock_flowering",
        "tussock_red",
        "tussock_red_flowering",
        "tussock_silver",
        # the second set (hub #65, 28 Dec 2026; the small-plants agent's report)
        "deergrass",
        "desert_bunchgrass",
        "kikuyu",
        "paspalum",
        "pingao",
        "pingao_flowering",
        "spinifex",
        "spinifex_flowering",
    ),
    # wetland plants (V1-PLAN V3s, ADR 0151 section 5)
    "wetland_models": ("kuawa", "oioi", "purei", "raupo", "raupo_flowering", "wiwi"),
    # ferns for the forest floor (hub #65, 30 Dec 2026)
    "fern_models": ("bracken", "crown_fern"),
    # more plants of the forest floor (hub #65, 30 Dec 2026, set 2)
    "floor_models": (
        "bilberry",
        "bramble",
        "cottongrass",
        "prayer_plant",
        "sword_fern",
        "understorey_palm",
        "vegetable_fern",
        "wild_coffee",
        "woodland_sedge",
    ),
    # bold-leaved plants of towns (hub #65, 30 Dec 2026, set 3)
    "town_models": ("agapanthus", "bird_of_paradise", "sago_cycad", "snake_plant"),
    # cacti, euphorbias, sotol and yucca (hub #65, 30 Dec 2026)
    "arid_models": (
        "barrel_cactus",
        "candelabra_euphorbia",
        "cushion_euphorbia",
        "hedgehog_cactus",
        "organ_pipe_cactus",
        "sotol",
        "yucca_soaptree",
    ),
    # garden shrubs and succulent rosettes (hub #65, 28 Dec 2026), and desert shrubs
    "shrub_models": (
        "agave_americana",
        "agave_americana_low",
        "agave_attenuata",
        "agave_attenuata_low",
        "aloe_maculata",
        "aloe_maculata_low",
        "azalea",
        "azalea_low",
        "bougainvillea",
        "bougainvillea_low",
        "brittlebush",
        "brittlebush_low",
        "buxus",
        "buxus_ball",
        "buxus_low",
        "calotropis",
        "calotropis_low",
        "camellia",
        "camellia_low",
        "croton",
        "croton_low",
        "hebe",
        "hebe_box",
        "hebe_box_low",
        "hebe_low",
        "hibiscus",
        "hibiscus_low",
        "hydrangea",
        "hydrangea_low",
        "hydrangea_paniculata",
        "hydrangea_paniculata_low",
        "ixora",
        "ixora_low",
        "lantana",
        "lantana_low",
        "lavender",
        "lavender_large",
        "oleander",
        "oleander_low",
        "photinia",
        "photinia_low",
        "pittosporum_ball",
        "pittosporum_kohuhu",
        "pittosporum_kohuhu_low",
        "pittosporum_tobira",
        "pittosporum_tobira_low",
        "rose_bush",
        "rose_bush_low",
        "rose_rugosa",
        "rose_rugosa_low",
        "rosemary",
        "rosemary_low",
        "ruschia",
        "ruschia_low",
        "sagebrush",
        "sagebrush_low",
        "tamarisk",
        "viburnum_opulus",
        "viburnum_opulus_low",
        "viburnum_tinus",
        "viburnum_tinus_low",
    ),
}


def _form_modules() -> list[Any]:
    import importlib

    return [importlib.import_module(f"three_dgeo_tiles.vegetation.{m}") for m in FORM_MODULES]


def _form_materials() -> dict[str, dict[str, Any]]:
    """Materials the generated forms add (each module's optional ``MATERIALS``; library
    1.15.0: the bamboo's culm), merged like the data kinds, after ``_BUILTIN_MATERIALS``."""
    out: dict[str, dict[str, Any]] = {}
    for mod in _form_modules():
        out |= getattr(mod, "MATERIALS", {})
    return out


MATERIALS.update(_form_materials())


#: The licence of models and textures made by this project's generators (ADR 0111; the
#: owner's decision on hub #47): CC BY 4.0 from library 1.5.0.
MODEL_LICENCE = "CC-BY-4.0 (3DGeo-Tiles tree library, generated here)"
GENERATED_TEXTURES = MODEL_LICENCE


@dataclass(frozen=True)
class TextureSet:
    """The library's texture files and, per file, where it came from."""

    files: Mapping[str, bytes]
    records: Mapping[str, Mapping[str, Any]]

    def only(self, names: Set[str]) -> TextureSet:
        """The textures among ``names`` (which may hold other files), with their records."""
        return TextureSet(
            {n: d for n, d in self.files.items() if n in names},
            {n: r for n, r in self.records.items() if n in names},
        )


def texture_files(textures_dir: Path | None = None) -> TextureSet:
    """Generated textures, with the photo textures in ``textures_dir`` (its
    ``textures.json``, written by ``make_textures.py``) in place of the generated ones.
    Each listed file is checked against its sha256. A ``textures.json`` that says
    ``finished`` holds the cards as they are drawn (a fetched release, ADR 0149); in any
    other, the blossom cards get their colour here."""
    files = {
        "bark.png": bark_texture(),
        "bark_pine.png": bark_texture(seed=3, base=(84, 72, 66)),
        "bark_cabbage.png": bark_texture(seed=4, base=(120, 114, 104)),
        "leaf_broadleaf.png": leaf_texture("broadleaf"),
        # one leaf per broadleaf model (A3, ADR 0089); generated: the broadleaf card
        "leaf_oak.png": leaf_texture("broadleaf"),
        "leaf_aspen.png": leaf_texture("broadleaf"),
        "leaf_pinnate.png": leaf_texture("broadleaf"),
        "leaf_needle.png": leaf_texture("needle"),
        "leaf_strap.png": leaf_texture("strap"),
        "leaf_succulent.png": leaf_texture("succulent"),
        "leaf_pad.png": leaf_texture("pad"),
        "leaf_fine.png": leaf_texture("fine"),
        "bark_paloverde.png": bark_texture(seed=5, base=(128, 146, 92)),
        "bark_mesquite.png": bark_texture(seed=6, base=(74, 60, 50)),
        "bark_ocotillo.png": bark_texture(seed=7, base=(122, 116, 104)),
        "leaf_fan.png": leaf_texture("fan"),
        "leaf_frond.png": leaf_texture("frond"),
        "leaf_fern.png": leaf_texture("fern"),
        "bark_palm.png": bark_texture(seed=8, base=(128, 120, 108)),
        "bark_phoenix.png": bark_texture(seed=9, base=(110, 88, 64)),
        "bark_crownshaft.png": bark_texture(seed=10, base=(112, 140, 92)),
        "bark_fern.png": bark_texture(seed=11, base=(66, 50, 40)),
    }
    # generated forms with their own textures (each module's optional ``TEXTURES``;
    # library 1.15.0: the bamboo's culm), for the materials in use (like the data kinds)
    used = {m["texture"] for m in MATERIALS.values()}
    for mod in _form_modules():
        made = getattr(mod, "TEXTURES", {})
        files |= {n: make() for n, make in sorted(made.items()) if n in used}
    # kinds named only in models.json (data_kinds): generated fallbacks
    for kind, card in _DATA_KINDS["leaf"].items():
        files[f"leaf_{kind}.png"] = leaf_texture(card, seed=_kind_seed(kind))
    for kind in _DATA_KINDS["bark"]:
        files[f"bark_{kind}.png"] = bark_texture(seed=_kind_seed(kind), base=_kind_bark_base(kind))
    for kind, colour in _DATA_KINDS["blossom"].items():
        files[f"leaf_{kind}_blossom.png"] = flower_texture(colour, seed=_kind_seed(kind))
    for kind, colour in _DATA_KINDS.get("fruit", {}).items():
        files[f"{FRUIT_PREFIX}{kind}.png"] = fruit_texture(colour, seed=_kind_seed(kind))
    for kind, colour in _DATA_KINDS.get("flower", {}).items():
        name = f"{FLOWER_PREFIX}{kind}"
        if f"{name}.png" not in files:  # a generated form may draw its own heads
            files[f"{name}.png"] = flower_texture(colour, seed=_kind_seed(name))
    records: dict[str, Mapping[str, Any]] = {n: {"licence": GENERATED_TEXTURES} for n in files}
    if textures_dir is not None:
        doc = json.loads((textures_dir / "textures.json").read_text(encoding="utf-8"))
        for name, rec in sorted(doc["textures"].items()):
            # a photo for a known fruit kind is welcome before any model has that fruit
            known_fruit = name.removeprefix(FRUIT_PREFIX).removesuffix(".png") in FRUIT_KINDS
            # and for a known flower kind
            known_flower = name.removeprefix(FLOWER_PREFIX).removesuffix(".png") in FLOWER_KINDS
            known = (name.startswith(FRUIT_PREFIX) and known_fruit) or (
                name.startswith(FLOWER_PREFIX) and known_flower
            )
            if name not in files and not known:
                raise ValueError(f"{textures_dir}: unknown texture {name!r}")
            data = (textures_dir / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != rec["sha256"]:
                raise ValueError(f"{textures_dir / name}: sha256 differs from textures.json")
            files[name] = data
            records[name] = {k: v for k, v in rec.items() if k != "sha256"}
            kind = name.removeprefix("leaf_").removesuffix("_blossom.png")
            blossom = name.endswith("_blossom.png") and kind in _DATA_KINDS["blossom"]
            if blossom and not doc.get("finished"):
                files[name] = card_to_colour(
                    data, _DATA_KINDS["blossom"][kind], rec.get("leaf_hue")
                )
    return TextureSet(files, records)


# -- library --------------------------------------------------------------------------


@dataclass(frozen=True)
class LibraryModel:
    model: Model
    bin_name: str
    blob: bytes
    #: Per part: (material, [(attribute, offset, length, count, type)], index view)
    views: tuple[tuple[str, tuple[tuple[str, int, int, int, str], ...]], ...]


def _aligned(chunks: list[bytes], data: bytes) -> int:
    off = sum(len(c) for c in chunks)
    chunks.append(data)
    pad = (-len(data)) % 4
    if pad:
        chunks.append(b"\0" * pad)
    return off


def library_model(m: Model) -> LibraryModel:
    chunks: list[bytes] = []
    views = []
    for q in m.parts:
        entries = []
        for attr, a, typ in (
            ("POSITION", q.positions, "VEC3"),
            ("NORMAL", q.normals, "VEC3"),
            ("TEXCOORD_0", q.uvs, "VEC2"),
            ("indices", q.indices, "SCALAR"),
        ):
            data = np.ascontiguousarray(a).tobytes()
            entries.append((attr, _aligned(chunks, data), len(data), len(a), typ))
        views.append((q.name, tuple(entries)))
    return LibraryModel(m, f"{m.name}.bin", b"".join(chunks), tuple(views))


def _amazon() -> dict[str, Any]:
    """The first Amazon batch (ADR 0096), by model name."""
    from three_dgeo_tiles.vegetation import amazon_models as am

    def make(fn: Any, *args: Any) -> Any:
        return lambda: fn(*args)

    out: dict[str, Any] = {}
    for v in range(am.FILLER_VARIANTS):
        out[f"canopy_filler_{v}"] = make(am.canopy_filler, v)
    for st in am.BRAZIL_NUT_STATES:
        out[f"brazil_nut_{st}"] = make(am.brazil_nut, st)
    for k in am.AMAZON_PALMS:
        out[f"{k}_palm"] = make(am.amazon_palm, k)
    for name in ("umbrella_emergent", "cecropia", "snag", "stump"):
        out[name] = make(getattr(am, name))
    return out


#: Models generated here, by name (``library/models.json`` source ``generated``).
def _desert(name: str) -> Any:
    def make() -> Model:
        from three_dgeo_tiles.vegetation import desert_models

        return getattr(desert_models, name)()  # type: ignore[no-any-return]

    return make


def _rosette(name: str) -> Any:
    def make() -> Model:
        from three_dgeo_tiles.vegetation import rosette_models

        if name == "tree_fern":
            return rosette_models.tree_fern()
        return rosette_models.palm(name.removesuffix("_palm"))

    return make


def _form(module: str, name: str) -> Any:
    """A generated form of library 1.15.0 (``<module>.MODELS[name]``), imported when made."""

    def make() -> Model:
        import importlib

        mod = importlib.import_module(f"three_dgeo_tiles.vegetation.{module}")
        return mod.MODELS[name]()  # type: ignore[no-any-return]

    return make


GENERATED_MODELS: dict[str, Any] = {
    "cabbage_tree": cabbage_tree,
    **{n: _desert(n) for n in ("saguaro", "prickly_pear", "ocotillo")},
    **{n: _rosette(n) for n in ("fan_palm", "feather_palm", "crownshaft_palm", "tree_fern")},
    **_amazon(),
    **{n: _form(mod, n) for mod, names in FORM_MODULES.items() for n in names},
}


def texture_credits(textures: TextureSet) -> list[dict[str, Any]]:
    """The textures that are not generated here, with what their licences ask to be
    credited (source, author, licence), sorted by file. ``title`` (the source's own) and
    ``credit`` (as the source words it) come with texture sets that carry them: CC BY 2.0
    and 3.0 ask for both."""
    keys = ("description", "author", "licence", "licence_url", "source")
    return [
        {
            "file": n,
            **{k: r.get(k) for k in keys},
            **{k: r[k] for k in ("title", "credit") if k in r},
        }
        for n, r in sorted(textures.records.items())
        if r.get("licence") != GENERATED_TEXTURES
    ]


def write_library(
    models: Sequence[Model],
    directory: Path,
    version: str = LIBRARY_VERSION,
    textures: TextureSet | None = None,
    library_id: str | None = None,
) -> dict[str, LibraryModel]:
    """Model buffers, textures and ``library.json`` (each model's licence, every file's
    sha256). The content depends only on the models and ``version``.

    ``library_id`` (ADR 0112): another library than the trees', written with the same
    layout. It gets only the textures it is given (none by default), and its manifest
    leaves out the tree-only fields (the reference height, the leaf-texture mean and each
    model's crown radius). ``None`` is the tree library, as before."""
    directory.mkdir(parents=True, exist_ok=True)
    lib = {m.name: library_model(m) for m in models}
    trees = library_id is None
    if textures is None:
        textures = texture_files() if trees else TextureSet({}, {})
    blobs = {lm.bin_name: lm.blob for lm in lib.values()} | dict(textures.files)
    for name, data in blobs.items():
        (directory / name).write_bytes(data)
    manifest: dict[str, Any] = {
        "library": LIBRARY_ID if library_id is None else library_id,
        "version": version,
        "files": {n: hashlib.sha256(d).hexdigest() for n, d in sorted(blobs.items())},
        "models": {
            n: {
                "file": lm.bin_name,
                "bytes": len(lm.blob),
                "triangles": lm.model.triangles,
                "licence": lm.model.licence,
                "source": lm.model.source,
            }
            for n, lm in sorted(lib.items())
        },
        "textures": {n: dict(r) for n, r in sorted(textures.records.items())},
    }
    if trees:
        manifest["reference_height_m"] = REF_HEIGHT_M
        manifest["leaf_texture_mean"] = LEAF_TEXTURE_MEAN
        for n, lm in lib.items():
            manifest["models"][n]["crown_radius_m"] = round(lm.model.crown_radius_m, 3)
    (directory / "library.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return lib


def write_used_library(
    library: Mapping[str, LibraryModel],
    directory: Path,
    version: str,
    textures: TextureSet,
    used: Set[str],
) -> tuple[str, list[dict[str, Any]]]:
    """The part of the tree library a product's tiles use (ADR 0149 section 4): ``used``
    is the set :func:`instanced_glb` filled from the same ``library``. Returns the digest
    of what was written and the credits of the photo textures in it, so the files,
    ``library.json`` and ``ATTRIBUTION.md`` all come from the one set."""
    kept = textures.only(used)
    models = [lm.model for lm in library.values() if lm.bin_name in used]
    write_library(models, directory, version, kept)
    return library_digest(directory), texture_credits(kept)


def library_digest(directory: Path) -> str:
    """The library's identity: the sha256 of its ``library.json`` (which lists the sha256
    of every other file)."""
    return hashlib.sha256((directory / "library.json").read_bytes()).hexdigest()


class LibraryMismatchError(RuntimeError):
    """The same library version already exists with other content."""


def store_library(
    models: Sequence[Model],
    directory: Path,
    version: str = LIBRARY_VERSION,
    textures: TextureSet | None = None,
    library_id: str | None = None,
) -> tuple[dict[str, LibraryModel], str]:
    """Write the library once into ``directory`` (a shared store, ``<root>/<version>``);
    if it is already there, check that it is the same. Returns the models and digest.
    ``library_id``: as in :func:`write_library`."""
    name = LIBRARY_ID if library_id is None else library_id
    tmp = directory.with_name(f".{directory.name}-{os.getpid()}")
    if tmp.exists():
        shutil.rmtree(tmp)
    lib = write_library(models, tmp, version, textures, library_id)
    digest = library_digest(tmp)
    if directory.exists():
        have = library_digest(directory)
        shutil.rmtree(tmp)
        if have != digest:
            raise LibraryMismatchError(
                f"library {name} {version} at {directory} differs ({have[:12]} != "
                f"{digest[:12]}): bump LIBRARY_VERSION when the models change"
            )
    else:
        directory.parent.mkdir(parents=True, exist_ok=True)
        try:
            tmp.rename(directory)
        except OSError:  # another build wrote it first
            shutil.rmtree(tmp, ignore_errors=True)
            if library_digest(directory) != digest:
                raise LibraryMismatchError(f"library {name} {version} differs") from None
    return lib, digest


def choose_model(
    names: Sequence[str],
    library: Mapping[str, LibraryModel],
    height_m: float,
    crown_radius_m: float,
    rng: np.random.Generator,
    heights: Mapping[str, Sequence[float]] | None = None,
) -> str:
    """Among ``names``, a model whose crown radius/height ratio is close to the tree's:
    every model within ``SHAPE_TOLERANCE`` (log ratio) of the closest is equally likely.
    A model with a ``heights`` range [min, max] is considered only for trees in it,
    unless no model fits (ADR 0088)."""
    if heights:
        fit = [n for n in names if n not in heights or heights[n][0] <= height_m <= heights[n][1]]
        names = fit or names
    want = math.log(max(crown_radius_m, 0.1) / max(height_m, 0.5))
    dist = {n: abs(want - math.log(library[n].model.crown_radius_m / REF_HEIGHT_M)) for n in names}
    best = min(dist.values())
    near = sorted(n for n, d in dist.items() if d <= best + SHAPE_TOLERANCE)
    return near[int(rng.integers(0, len(near)))]


# -- instanced tiles -------------------------------------------------------------------


#: Label of the phenology feature-ID set (ADR 0092): ``fsInput.featureIds.phenology``.
PHENOLOGY_LABEL = "phenology"


@dataclass(frozen=True)
class Placement:
    model: str
    translation: tuple[float, float, float]  # glTF axes, layer frame
    yaw: float  # radians about +y
    scale: tuple[float, float, float]
    feature: int  # row in the tile's property table
    #: Crown colour (``#rrggbb``, from the style palette); None: the texture as it is.
    tint: str | None = None
    #: Leaf-off (ADR 0081): the bark parts only.
    leaf_off: bool = False
    #: Phenology code for the seasons time slider (ADR 0092; 0: never changes).
    phenology: int = 0


@dataclass(frozen=True)
class PlainMesh:
    """Geometry written into an instanced tile as it is, not instanced (ADR 0123: the
    wires between poles, where every span has its own shape). glTF axes, layer frame."""

    name: str
    material: str  # a key of the materials table
    positions: npt.NDArray[np.float32]  # (n, 3)
    normals: npt.NDArray[np.float32]  # (n, 3)
    indices: npt.NDArray[np.uint32]  # triangles
    features: npt.NDArray[np.float32]  # (n,): each vertex's row in the property table


def _parts(lm: LibraryModel, leaf_off: bool) -> list[tuple[str, Any]]:
    """The parts drawn with the tree: no leaves when leaf-off, and never fruit or flowers
    (only the fruit and flower nodes of seasonal near tiles draw them; §5.4 amendments,
    0.118.0 and hub #47, 25 Dec 2026)."""
    return [
        (part, e)
        for part, e in lm.views
        if not (leaf_off and part.startswith("leaves")) and not part.startswith(SEASONAL_PREFIXES)
    ]


def tile_triangles(placements: Sequence[Placement], library: Mapping[str, LibraryModel]) -> int:
    """Triangles drawn for these instances (leaf-off trees: bark only; fruit and flowers,
    drawn only in seasonal tiles and in season, are not counted)."""
    per: dict[tuple[str, bool], int] = {}
    total = 0
    for p in placements:
        key = (p.model, p.leaf_off)
        if key not in per:
            parts = dict(_parts(library[p.model], p.leaf_off))
            per[key] = sum(len(q.indices) // 3 for q in library[p.model].model.parts
                           if q.name in parts)  # fmt: skip
        total += per[key]
    return total


#: Gain on the leaf cards' tint (ADR 0101): their cutout shows shaded interior and gaps,
#: so on screen a detailed crown came out at 0.72 of an opaque crown of the same tint
#: (Ottawa) and about 0.65 of the far form (Tapajós). The viewer writes sRGB, so the
#: screen gain 1 / 0.72 needs a linear factor of (1 / 0.72) ** 2.2.
LEAF_GAIN = round((1 / 0.72) ** 2.2, 3)


def tint_factor(colour: str, gain: float = 1.0) -> list[float]:
    """``baseColorFactor`` for a leaf texture of mean ``LEAF_TEXTURE_MEAN`` so the leaves
    average the crown colour, as ``COLOR_0`` does on the merged trees. ``gain``
    brightens it; a channel over 1 scales all three down, keeping the hue."""
    c = colour.lstrip("#")
    rgb = [gain * int(c[i : i + 2], 16) / 255 / LEAF_TEXTURE_MEAN for i in (0, 2, 4)]
    top = max(max(rgb), 1.0)
    return [round(v / top, 4) for v in rgb] + [1.0]


def placement_scale(
    model: Model, height_m: float, crown_radius_m: float, stretch: bool = True
) -> tuple[float, float, float]:
    """Uniform scale to the tree's height, then the crown stretched toward its measured
    radius by at most ``MAX_STRETCH``; not with ``stretch`` False (a saguaro: its
    measured crown is the CHM's blur of a narrow column, ADR 0089)."""
    s = height_m / REF_HEIGHT_M
    if not stretch:
        return (s, s, s)
    want = crown_radius_m / max(model.crown_radius_m * s, 1e-6)
    k = float(np.clip(want, 1 - MAX_STRETCH, 1 + MAX_STRETCH))
    return (s * k, s, s * k)


def _quat_y(yaw: float) -> tuple[float, float, float, float]:
    return (0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2))


def instanced_glb(
    path: Path,
    placements: Sequence[Placement],
    rows: Sequence[Mapping[str, Any]],
    library: Mapping[str, LibraryModel],
    *,
    library_uri: str,
    embed: bool = False,
    texture_set: TextureSet | None = None,
    seasonal: bool = False,
    roughness: float = 0.9,
    materials: Mapping[str, Mapping[str, Any]] | None = None,
    blossom_cards: Mapping[str, str] | None = None,
    fruits: Mapping[str, str] | None = None,
    flowers: Mapping[str, str] | None = None,
    plain: Sequence[PlainMesh] = (),
    used: set[str] | None = None,
) -> tuple[Box, int]:
    """One node per model used, instanced; models and textures by ``uri`` under
    ``library_uri`` (or embedded with ``embed``). Returns the content box (ENU) and the
    file size.

    ``seasonal`` (ADR 0092): each model's leaves and bark are separate nodes sharing the
    instance transforms, and a second feature-ID set (``_FEATURE_ID_1``, label
    ``phenology``) carries each tree's phenology code on the leaves (0 on the bark), for
    the viewer's shader.

    ``materials`` (ADR 0112): a table to use in place of :data:`MATERIALS`, for a library
    that is not trees. An entry whose ``texture`` is ``None`` gets a flat ``color``: no
    ``baseColorTexture``, and its parts are written without ``TEXCOORD_0``.

    ``blossom_cards`` (blossom level 2, owner's §5.4 approval on hub #47, 24 Dec 2026;
    seasonal only): model name to flower-card kind (:func:`blossom_cards`).
    Such a model gets a third node, its leaf geometry with the untinted material
    ``leaves_<kind>_blossom`` (texture ``leaf_<kind>_blossom.png``), codes plus
    ``phenology.BLOSSOM_FLAG``; its leaf node's codes add ``phenology.CARD_FLAG``.

    ``fruits`` (§5.4 amendment, 0.118.0; seasonal only): model name to fruit profile id
    (:func:`fruit_profiles`). A model's ``fruit_<kind>`` parts are never drawn with the
    tree; in a seasonal tile such a model gets one more node holding only them (opaque
    material ``fruit_<kind>``, texture ``fruit_<kind>.png``), with codes
    ``phenology.code(profile, the tree's jitter) + phenology.FRUIT_FLAG``, or the flag
    alone for a tree with no seasons (code 0: never shown).

    ``flowers`` (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026; seasonal
    only): model name to flower profile id (:func:`flower_profiles`). A model's
    ``flower_<kind>`` parts are never drawn with the tree; in a seasonal tile such a
    model's trees in leaf get one more node holding only them (material ``flower_<kind>``,
    alpha-cut, double-sided, untinted; texture ``flower_<kind>.png``), with codes
    ``phenology.code(profile, the tree's jitter) + phenology.FLOWER_FLAG``, or the flag
    alone for a tree with no seasons (never shown). Leaf-off trees draw no flowers.

    ``plain`` (ADR 0123): meshes written as they are, one node each after the instanced
    ones, with ``EXT_mesh_features`` naming each vertex's row of the same property
    table. Without any, the file is what it was.

    ``used`` (ADR 0149 section 4): the names of the library files this tile links to, or
    embeds, are added to it. They are added where the link is written, so a product that
    copies only these files has every file its tiles ask for."""
    from three_dgeo_tiles.vegetation import phenology

    cards = dict(blossom_cards or {}) if seasonal else {}
    fruit_of = dict(fruits or {}) if seasonal else {}
    flower_of = dict(flowers or {}) if seasonal else {}
    base_table = MATERIALS if materials is None else materials
    used_names = {p.model for p in placements}
    table_of = {
        # fruit parts a table does not list: opaque, untinted, texture by the part's name
        **{
            part: {"texture": f"{part}.png", "alpha": False, "color": [1, 1, 1, 1]}
            for n in sorted(used_names)
            for part, _ in library[n].views
            if part.startswith(FRUIT_PREFIX) and part not in base_table
        },
        # flower parts a table does not list: alpha-cut, double-sided, untinted
        **{
            part: {
                "texture": f"{part}.png",
                "alpha": True,
                "color": [1, 1, 1, 1],
                "emissive": FLOWER_EMISSIVE,
            }
            for n in sorted(used_names)
            for part, _ in library[n].views
            if part.startswith(FLOWER_PREFIX) and part not in base_table
        },
        **base_table,
        **{
            f"leaves_{k}_blossom": {
                "texture": f"leaf_{k}_blossom.png",
                "alpha": True,
                "color": [1, 1, 1, 1],
            }
            for k in cards.values()
        },
    }
    groups: dict[tuple[str, str, bool], list[Placement]] = {}
    for p in placements:
        groups.setdefault((p.model, p.tint or "", p.leaf_off), []).append(p)
    keys = sorted(groups)
    names = sorted({k[0] for k in keys})
    chunks: list[bytes] = []
    buffers: list[dict[str, Any]] = [{}]  # 0 = the GLB BIN chunk
    views: list[dict[str, Any]] = []
    accessors: list[dict[str, Any]] = []

    def view(buffer: int, offset: int, length: int, target: int | None = None) -> int:
        v: dict[str, Any] = {"buffer": buffer, "byteOffset": offset, "byteLength": length}
        if target is not None:
            v["target"] = target
        views.append(v)
        return len(views) - 1

    def local(data: bytes, target: int | None = None) -> int:
        return view(0, _aligned(chunks, data), len(data), target)

    def accessor(v: int, ctype: int, count: int, typ: str, **kw: Any) -> int:
        accessors.append(
            {"bufferView": v, "componentType": ctype, "count": count, "type": typ, **kw}
        )
        return len(accessors) - 1

    # Textures (one per material kind used) and materials (one per part and tint)
    images: list[dict[str, Any]] = []
    textures: list[dict[str, Any]] = []
    mats: list[dict[str, Any]] = []
    tex_files: Mapping[str, bytes] = {}
    if embed and any(table_of[part]["texture"] for n in names for part, _ in library[n].views):
        tex_files = (texture_set or texture_files()).files
    tex_index: dict[str, int] = {}
    mat_index: dict[tuple[str, str], int] = {}

    def material(part: str, tint: str) -> int:
        key = (part, tint if part.startswith("leaves") else "")
        if key in mat_index:
            return mat_index[key]
        spec = table_of[part]
        if spec["texture"] is not None and spec["texture"] not in tex_index:
            if used is not None:
                used.add(spec["texture"])
            if embed:
                images.append(
                    {"bufferView": local(tex_files[spec["texture"]]), "mimeType": "image/png"}
                )
            else:
                images.append({"uri": f"{library_uri}{spec['texture']}"})
            textures.append({"sampler": 0, "source": len(images) - 1})
            tex_index[spec["texture"]] = len(textures) - 1
        gain = LEAF_GAIN if spec["alpha"] else 1.0
        leaf_factor = tint_factor(key[1], gain) if key[1] else spec["color"]
        mat: dict[str, Any] = {
            "name": f"{part}{'_' + key[1].lstrip('#') if key[1] else ''}",
            "pbrMetallicRoughness": {
                **(
                    {"baseColorTexture": {"index": tex_index[spec["texture"]]}}
                    if spec["texture"] is not None
                    else {}
                ),
                "baseColorFactor": leaf_factor,
                "metallicFactor": 0.0,
                "roughnessFactor": roughness,  # the style's tree roughness (as merged)
            },
            # alpha-cut parts are double-sided, unless they draw their own backs
            "doubleSided": bool(spec.get("double_sided", spec["alpha"])),
        }
        if spec.get("emissive") and spec["texture"] is not None:
            mat["emissiveFactor"] = [float(spec["emissive"])] * 3
            mat["emissiveTexture"] = {"index": tex_index[spec["texture"]]}
        if spec["alpha"]:
            mat["alphaMode"] = "MASK"
            mat["alphaCutoff"] = 0.5
        mats.append(mat)
        mat_index[key] = len(mats) - 1
        return mat_index[key]

    meshes: list[dict[str, Any]] = []
    nodes: list[dict[str, Any]] = []
    corners_enu: list[npt.NDArray[np.float64]] = []
    part_acc: dict[tuple[str, str], dict[str, int]] = {}
    for n in names:
        lm = library[n]
        if used is not None:
            used.add(lm.bin_name)
        if embed:
            buf, base = 0, _aligned(chunks, lm.blob)
        else:
            buffers.append({"uri": f"{library_uri}{lm.bin_name}", "byteLength": len(lm.blob)})
            buf, base = len(buffers) - 1, 0
        for part, entries in lm.views:
            acc: dict[str, int] = {}
            for attr, off, length, count, typ in entries:
                tgt = ELEMENT_ARRAY_BUFFER if attr == "indices" else ARRAY_BUFFER
                v = view(buf, base + off, length, tgt)
                if attr == "POSITION":
                    q = next(p for p in lm.model.parts if p.name == part).positions
                    acc[attr] = accessor(
                        v, F32, count, typ, min=q.min(0).tolist(), max=q.max(0).tolist()
                    )
                elif attr == "indices":
                    acc[attr] = accessor(v, U32, count, typ)
                else:
                    acc[attr] = accessor(v, F32, count, typ)
            part_acc[(n, part)] = acc

    def prim(n: str, part: str, tint: str) -> dict[str, Any]:
        return {
            "attributes": {
                k: part_acc[(n, part)][k]
                for k in ("POSITION", "NORMAL", "TEXCOORD_0")
                if k != "TEXCOORD_0" or table_of[part]["texture"] is not None
            },
            "indices": part_acc[(n, part)]["indices"],
            "material": material(part, tint),
            "mode": 4,
        }

    for n, tint, leaf_off in keys:
        lm = library[n]
        parts = _parts(lm, leaf_off)
        prims = [prim(n, part, tint) for part, _ in parts]
        label = f"{n}{'_' + tint.lstrip('#') if tint else ''}{'_leafoff' if leaf_off else ''}"
        ps = groups[(n, tint, leaf_off)]
        t = np.array([p.translation for p in ps], dtype=np.float32)
        r = np.array([_quat_y(p.yaw) for p in ps], dtype=np.float32)
        s = np.array([p.scale for p in ps], dtype=np.float32)
        f = np.array([p.feature for p in ps], dtype=np.float32)
        inst = {
            "TRANSLATION": accessor(local(t.tobytes()), F32, len(ps), "VEC3"),
            "ROTATION": accessor(local(r.tobytes()), F32, len(ps), "VEC4"),
            "SCALE": accessor(local(s.tobytes()), F32, len(ps), "VEC3"),
            "_FEATURE_ID_0": accessor(local(f.tobytes()), F32, len(ps), "SCALAR"),
        }
        tree_ids = {"featureCount": len(rows), "attribute": 0, "propertyTable": 0}
        if not seasonal:
            meshes.append({"name": label, "primitives": prims})
            nodes.append(
                {
                    "name": label,
                    "mesh": len(meshes) - 1,
                    "extensions": {
                        "EXT_mesh_gpu_instancing": {"attributes": inst},
                        "EXT_instance_features": {"featureIds": [tree_ids]},
                    },
                }
            )
        else:
            # Leaves and bark apart, sharing the transforms: the shader changes leaves only.
            codes = np.array([p.phenology for p in ps], dtype=np.float64)
            card = cards.get(n) if not leaf_off else None
            leaves = [q for (part, _), q in zip(parts, prims, strict=True)
                      if part.startswith("leaves")]  # fmt: skip
            bark = [q for (part, _), q in zip(parts, prims, strict=True)
                    if not part.startswith("leaves")]  # fmt: skip
            node_sets: list[tuple[str, list[dict[str, Any]], npt.NDArray[np.float64]]] = [
                ("leaves", leaves, codes + (codes > 0) * (phenology.CARD_FLAG if card else 0)),
                ("bark", bark, np.zeros(len(ps))),
            ]
            if card and leaves:
                bmat = material(f"leaves_{card}_blossom", "")
                node_sets.append(
                    ("blossom", [{**q, "material": bmat} for q in leaves],
                     codes + phenology.BLOSSOM_FLAG)
                )  # fmt: skip
            fpid = fruit_of.get(n)
            fruit_prims = [prim(n, part, "") for part, _ in lm.views
                           if fpid and part.startswith(FRUIT_PREFIX)]  # fmt: skip
            if fpid and fruit_prims:
                fcodes = np.array(
                    [
                        phenology.code(fpid, phenology.decode(p.phenology)[1])
                        if p.phenology > 0
                        else 0
                        for p in ps
                    ],
                    dtype=np.float64,
                )
                node_sets.append(("fruit", fruit_prims, fcodes + phenology.FRUIT_FLAG))
            wpid = flower_of.get(n) if not leaf_off else None
            flower_prims = [prim(n, part, "") for part, _ in lm.views
                            if wpid and part.startswith(FLOWER_PREFIX)]  # fmt: skip
            if wpid and flower_prims:
                wcodes = np.array(
                    [
                        phenology.code(wpid, phenology.decode(p.phenology)[1])
                        if p.phenology > 0
                        else 0
                        for p in ps
                    ],
                    dtype=np.float64,
                )
                node_sets.append(("flower", flower_prims, wcodes + phenology.FLOWER_FLAG))
            for kind, sel, pc64 in node_sets:
                if not sel:
                    continue
                pc = pc64.astype(np.float32)
                meshes.append({"name": f"{label}_{kind}", "primitives": sel})
                nodes.append(
                    {
                        "name": f"{label}_{kind}",
                        "mesh": len(meshes) - 1,
                        "extensions": {
                            "EXT_mesh_gpu_instancing": {
                                "attributes": {
                                    **inst,
                                    "_FEATURE_ID_1": accessor(
                                        local(pc.tobytes()), F32, len(ps), "SCALAR"
                                    ),
                                }
                            },
                            "EXT_instance_features": {
                                "featureIds": [
                                    tree_ids,
                                    {
                                        "featureCount": max(1, len(set(pc.tolist()))),
                                        "attribute": 1,
                                        "label": PHENOLOGY_LABEL,
                                    },
                                ]
                            },
                        },
                    }
                )
        # Content box: each instance's scaled model box (yaw-rotated corners)
        lo, hi = lm.model.bounds
        box = np.array(
            [[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        )
        for p in ps:
            c, sn = math.cos(p.yaw), math.sin(p.yaw)
            b = box * np.array(p.scale)
            rot = np.stack(
                [c * b[:, 0] + sn * b[:, 2], b[:, 1], -sn * b[:, 0] + c * b[:, 2]], axis=1
            )
            g = rot + np.array(p.translation)
            corners_enu.append(np.stack([g[:, 0], -g[:, 2], g[:, 1]], axis=1))  # glTF -> ENU

    for pm in plain:
        if not len(pm.indices):
            continue
        distinct = np.unique(pm.features)
        if distinct.min() < 0 or distinct.max() >= len(rows):
            raise ValueError(f"{pm.name}: a feature id is outside the property table")
        attrs = {
            "POSITION": accessor(
                local(pm.positions.astype("<f4").tobytes(), ARRAY_BUFFER), F32,
                len(pm.positions), "VEC3",
                min=pm.positions.min(0).tolist(), max=pm.positions.max(0).tolist(),
            ),
            "NORMAL": accessor(
                local(pm.normals.astype("<f4").tobytes(), ARRAY_BUFFER), F32,
                len(pm.normals), "VEC3",
            ),
            "_FEATURE_ID_0": accessor(
                local(pm.features.astype("<f4").tobytes(), ARRAY_BUFFER), F32,
                len(pm.features), "SCALAR",
            ),
        }  # fmt: skip
        ind = accessor(
            local(pm.indices.astype("<u4").tobytes(), ELEMENT_ARRAY_BUFFER), U32,
            len(pm.indices), "SCALAR",
        )  # fmt: skip
        meshes.append(
            {
                "name": pm.name,
                "primitives": [
                    {
                        "attributes": attrs,
                        "indices": ind,
                        "material": material(pm.material, ""),
                        "mode": 4,
                        "extensions": {
                            "EXT_mesh_features": {
                                "featureIds": [
                                    {
                                        "featureCount": len(distinct),
                                        "attribute": 0,
                                        "propertyTable": 0,
                                    }
                                ]
                            }
                        },
                    }
                ],
            }
        )
        nodes.append({"name": pm.name, "mesh": len(meshes) - 1})
        g = pm.positions.astype(np.float64)
        plo, phi = g.min(0), g.max(0)
        pbox = np.array([[x, y, z] for x in (plo[0], phi[0]) for y in (plo[1], phi[1])
                         for z in (plo[2], phi[2])])  # fmt: skip
        # glTF -> ENU
        corners_enu.append(np.stack([pbox[:, 0], -pbox[:, 2], pbox[:, 1]], axis=1))
    drawn_plain = any(len(pm.indices) for pm in plain)

    table = build_property_table(list(rows))
    props: dict[str, Any] = {}
    for col in table.columns:
        e: dict[str, Any] = {"values": local(col.values)}
        if col.string_offsets is not None:
            e["stringOffsets"] = local(col.string_offsets)
            e["stringOffsetType"] = "UINT32"
        props[col.name] = e
    blob = b"".join(chunks)
    buffers[0] = {"byteLength": len(blob)}
    doc: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": f"3dgeo-tiles {__version__}"},
        "extensionsUsed": sorted(
            ["EXT_mesh_gpu_instancing", "EXT_instance_features", "EXT_structural_metadata"]
            + (["EXT_mesh_features"] if drawn_plain else [])
        ),
        "extensionsRequired": ["EXT_mesh_gpu_instancing"],
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": mats,
        "textures": textures,
        "images": images,
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "accessors": accessors,
        "bufferViews": views,
        "buffers": buffers,
        "extensions": {
            "EXT_structural_metadata": {
                "schema": feature_schema(),
                "propertyTables": [
                    {"class": table.class_name, "count": table.count, "properties": props}
                ],
            }
        },
    }
    if not textures:  # an untextured library: glTF does not allow empty arrays
        for key in ("textures", "images", "samplers"):
            del doc[key]
    data = _pack_glb(json.dumps(doc, separators=(",", ":"), sort_keys=True), blob)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return Box.from_points(np.concatenate(corners_enu)), len(data)
