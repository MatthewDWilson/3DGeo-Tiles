# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taxon → crown form → archetype → model (ADR 0091, step 1).

A tree's taxon comes from a species point (an inventory) or a style's species weights.
:func:`resolve` turns it into the model to draw, or the form and archetype to choose a
model in, from data only:

1. a cultivar rule in ``library/taxa.json`` ('Fastigiata' is columnar, 'Pendula' weeping);
2. an exact species in a model's ``species`` list in ``library/models.json``, then a
   species rule in ``library/taxa.json``;
3. the genus in a model's ``species`` list;
4. a model that lists another species of the same genus, kept only when it belongs to
   the genus form's archetype (so an unmodelled ash takes the ash model, but a genus
   whose crown differs from its modelled species falls through), and narrowed to the
   form's own models where it names some of them;
5. the genus's form in ``library/taxa.json``.

Names are normalised first (:func:`parse`): genus capitalised, epithet lower case,
hybrid sign, author and cultivar removed (the cultivar is kept apart: it can make a
tree columnar or weeping).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

TAXA_PATH = Path(__file__).parent / "library" / "taxa.json"

#: The resolution order's version, in the fingerprint of products that draw tree models:
#: 2 adds the genus-model step (ADR 0091 amendment, 28 December 2026).
RESOLVE_VERSION = 2

_QUOTED = re.compile(r"['‘’\"“”]([^'‘’\"“”]+)['‘’\"“”]")
_RANKS = {"subsp.", "ssp.", "var.", "f.", "cv.", "subsp", "ssp", "var"}
_NOT_EPITHET = {"sp", "sp.", "spp", "spp.", "species", "hybrid", "x", "×", "cultivar", "cv", "cv."}


@dataclass(frozen=True)
class Taxon:
    genus: str
    epithet: str = ""
    cultivar: str = ""
    #: An unquoted form after the epithet (``var. italica``), read by the cultivar rules
    #: only; not part of the taxon's identity (review on #140).
    form_word: str = field(default="", compare=False)

    @property
    def species(self) -> str:
        """``Genus epithet``, or the genus alone when the epithet is unknown."""
        return f"{self.genus} {self.epithet}" if self.epithet else self.genus


@dataclass(frozen=True)
class Resolution:
    #: The model to draw, when the taxon names one.
    model: str | None
    #: The crown form (``library/taxa.json``), when known.
    form: str | None
    #: The archetype the tree belongs to; None: keep the shape-rule archetype.
    archetype: str | None
    #: Models to choose among by crown shape (empty: every model of the archetype).
    models: tuple[str, ...]
    #: Leaf habit: "E" evergreen, "D" deciduous, "" unknown.
    leaf: str
    #: Which rule decided: species, rule, genus, genus_model, form or none.
    via: str


NONE = Resolution(None, None, None, (), "", "none")


_EPITHET = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)?")  # letters, as str.isalpha


def parse(
    name: str | None = None,
    genus: str | None = None,
    species: str | None = None,
    cultivar: str | None = None,
    fixes: Mapping[str, str] | None = None,
) -> Taxon | None:
    """A :class:`Taxon` from a full name (``"Quercus robur 'Fastigiata'"``) or from
    separate fields; ``species`` may be the epithet alone or the full binomial. None
    when no genus can be read."""
    text = " ".join(s for s in (genus, species, name) if s and s.strip())
    cv = (cultivar or "").strip()
    m = _QUOTED.search(text)
    if m:
        cv = cv or m.group(1).strip()
        text = text[: m.start()] + text[m.end() :]
    words = [w for w in re.split(r"\s+", text.strip()) if w]
    if not words or not re.match(r"^[A-Za-z×]", words[0]):
        return None
    if words[0] in {"×", "x", "X"} and len(words) > 1:  # "× Cupressocyparis leylandii"
        words = words[1:]
    g = words[0].lstrip("×").strip(".,").capitalize()
    if not g.isalpha():
        return None
    g = (fixes or {}).get(g, g)
    rest = [w for w in words[1:] if w.lower() != g.lower()]  # genus repeated in species
    epithet = ""
    w = ""
    for w in rest:
        lw = w.lower().strip(",")
        if lw in _RANKS:
            break
        if lw in _NOT_EPITHET:
            continue
        if lw.startswith("×"):
            lw = lw[1:]
        # an epithet is lower case letters, with at most one hyphen between letters
        # (``crus-galli``, ``uva-ursi``, ``nova-angliae``)
        if _EPITHET.fullmatch(lw) and lw == w.lower().strip(","):
            epithet = lw
            break
        break  # an author (capitalised) or anything else: no epithet
    form = "" if cv or not epithet else _unquoted_form(rest[rest.index(w) + 1 :])
    return Taxon(g, epithet, cv, form)


def _unquoted_form(words: list[str]) -> str:
    """The word after the epithet (after a rank such as ``var.``), offered to the
    cultivar rules only (review on #140): "Populus nigra var. italica" and "Populus nigra
    Italica" are the Lombardy poplar as much as "Populus nigra 'Italica'". An author
    abbreviation (``L.``) is skipped; a word no cultivar rule matches changes nothing."""
    for w in words:
        lw = w.lower().strip(",")
        if lw in _RANKS:
            continue
        return w.strip(",") if _EPITHET.fullmatch(w.strip(",")) else ""
    return ""


@dataclass(frozen=True)
class TaxaTable:
    forms: Mapping[str, Mapping[str, Any]]
    species: Mapping[str, Mapping[str, Any]]
    genera: Mapping[str, Mapping[str, Any]]
    cultivars: Mapping[str, re.Pattern[str]]
    fixes: Mapping[str, str]
    version: str
    #: Species synonyms, "Genus epithet" -> accepted "Genus epithet" (taxa.json
    #: ``species_fixes``), applied before any lookup: a name that moved genus, such as
    #: Sophora japonica -> Styphnolobium japonicum, must not take the old genus's model.
    species_fixes: Mapping[str, str] = field(default_factory=dict)
    #: Species or bare genus -> the small-plant model an inventory record of it is drawn
    #: as (taxa.json ``plants``; ADR 0132 amendment). Models of a ``kind`` other than
    #: "tree" are in no index a tree uses, so this is the only way to one.
    plants: Mapping[str, str] = field(default_factory=dict)


@lru_cache(maxsize=4)
def load_table(path: Path = TAXA_PATH) -> TaxaTable:
    d = json.loads(path.read_text(encoding="utf-8"))
    return TaxaTable(
        forms=d["forms"],
        species=d["species"],
        genera=d["genera"],
        cultivars={f: re.compile(p, re.I) for f, p in d["cultivars"].items()},
        fixes=d["genus_fixes"],
        version=str(d["version"]),
        species_fixes=d.get("species_fixes", {}),
        plants=d.get("plants", {}),
    )


#: What a library model is for (``kind`` in ``library/models.json``, "tree" when not
#: given). A tree, measured or from an inventory, is drawn as a "tree" model, or as a
#: small plant only where taxa.json ``plants`` names that model for its taxon (a flax in
#: an inventory; ADR 0132 amendment). Other small plants are placed by their kind.
MODEL_KINDS: tuple[str, ...] = ("tree", "shrub", "grass", "groundcover")


def model_kind(m: Mapping[str, Any]) -> str:
    """The ``kind`` of a ``library/models.json`` entry, checked."""
    kind = str(m.get("kind", "tree"))
    if kind not in MODEL_KINDS:
        raise ValueError(
            f"models.json {m.get('name')!r}: kind {kind!r} is not one of {', '.join(MODEL_KINDS)}"
        )
    return kind


def model_index(models: Iterable[Mapping[str, Any]], kind: str = "tree") -> dict[str, str]:
    """Species (or bare genus) → model, from the ``species`` lists of the models of
    ``kind`` in ``library/models.json``. A name listed by two models of one kind is an
    error; a tree and a shrub model may both list it (a *Pittosporum* is either)."""
    out: dict[str, str] = {}
    for m in models:
        if model_kind(m) != kind:
            continue
        for s in m.get("species", ()):
            t = parse(s)
            if t is None:
                raise ValueError(f"models.json: unreadable species {s!r} ({m['name']})")
            key = t.species
            if key in out and out[key] != m["name"]:
                raise ValueError(f"models.json: {key} listed by {out[key]} and {m['name']}")
            out[key] = str(m["name"])
    return out


def check_plants(table: TaxaTable, models: Iterable[Mapping[str, Any]]) -> list[str]:
    """Problems in taxa.json ``plants`` against ``library/models.json`` (empty: none), so
    that a typo or a renamed model fails the library check rather than quietly drawing the
    record as a tree. Each value is a model that exists, is not of kind "tree" and lists
    the name itself; each key is a species or bare genus in the form :func:`resolve` looks
    up (after the genus and species fixes), and is not taken first by a tree model or a
    species rule."""
    models = list(models)
    by_name = {str(m["name"]): m for m in models}
    trees = model_index(models)
    out = []
    for key, name in sorted(table.plants.items()):
        t = parse(key, fixes=table.fixes)
        if t is None or t.species != key or key in table.species_fixes:
            out.append(f"plants {key!r}: not an accepted species or genus name")
        elif key in trees or (t.epithet and key in table.species):
            out.append(f"plants {key!r}: a tree model or species rule takes this name first")
        m = by_name.get(name)
        if m is None:
            out.append(f"plants {key!r}: no model {name!r} in models.json")
        elif model_kind(m) == "tree":
            out.append(f"plants {key!r}: {name!r} is a tree model")
        elif key not in m.get("species", ()):
            out.append(f"plants {key!r}: {name!r} does not list it in its species")
    return out


def genus_models(index: Mapping[str, str]) -> dict[str, tuple[str, ...]]:
    """Genus → the models that list one of its species (not the bare genus), sorted:
    the candidates for a species of that genus with no model of its own."""
    out: dict[str, set[str]] = {}
    for key, model in index.items():
        g, _, epithet = key.partition(" ")
        if epithet:
            out.setdefault(g, set()).add(model)
    return {g: tuple(sorted(ms)) for g, ms in out.items()}


def size_groups(models: Iterable[Mapping[str, Any]]) -> dict[str, tuple[str, ...]]:
    """Model → every model of its ``group`` in ``library/models.json`` (the sizes of one
    genus, such as ``platanus_medium`` and ``platanus_small``), sorted. A taxon that
    names one of them may be drawn as any of them, chosen by the tree's height against
    each model's ``height_m``. Models without a group are left out."""
    by_group: dict[str, list[str]] = {}
    for m in models:
        if m.get("group"):
            by_group.setdefault(str(m["group"]), []).append(str(m["name"]))
    return {n: tuple(sorted(ms)) for ms in by_group.values() for n in ms}


def resolve(
    taxon: Taxon | None,
    table: TaxaTable,
    index: Mapping[str, str],
    shapes: Mapping[str, Sequence[str]],
    groups: Mapping[str, Sequence[str]] | None = None,
) -> Resolution:
    """The model, form and archetype for ``taxon``. ``index``: :func:`model_index`;
    ``shapes``: model → archetypes (its ``shapes`` in ``library/models.json``);
    ``groups``: :func:`size_groups`, so that a named model's sizes are all candidates."""
    if taxon is None:
        return NONE
    if taxon.epithet and taxon.species in table.species_fixes:
        g, e = table.species_fixes[taxon.species].split(" ", 1)
        taxon = Taxon(g, e, taxon.cultivar, taxon.form_word)
    genus = table.genera.get(taxon.genus, {})
    leaf = str(genus.get("leaf", "")).replace("-", "")
    rule = table.species.get(taxon.species, {}) if taxon.epithet else {}
    if rule.get("leaf"):  # a species whose habit differs from its genus's (ADR 0104)
        leaf = str(rule["leaf"])

    def by_model(name: str, via: str, form: str | None = None) -> Resolution:
        ms = tuple((groups or {}).get(name, (name,)))
        return Resolution(name, form, shapes[name][0], ms, leaf, via)

    def by_form(form: str, via: str) -> Resolution:
        f = table.forms[form]
        arch = f["archetype"]
        ms = tuple(m for m in f["models"] if arch is not None and arch in shapes.get(m, ()))
        return Resolution(None, form, arch, ms, leaf, via)

    cultivar = taxon.cultivar or taxon.form_word
    if cultivar:  # a fastigiate or pendulous cultivar overrides its species
        for form, pat in table.cultivars.items():
            if pat.search(cultivar):
                return by_form(form, "rule")
    if taxon.epithet and taxon.species in index:
        return by_model(index[taxon.species], "species")
    if taxon.epithet and taxon.species in table.plants:
        return by_model(table.plants[taxon.species], "species")
    if taxon.epithet and taxon.species in table.species:
        return by_form(str(table.species[taxon.species]["form"]), "rule")
    if taxon.genus in index:
        return by_model(index[taxon.genus], "genus")
    if taxon.genus in table.plants:
        return by_model(table.plants[taxon.genus], "genus")
    kin = _genus_models(index).get(taxon.genus, ())
    if kin and genus:
        form = str(genus["form"])
        arch = table.forms[form]["archetype"]
        kin = tuple(m for m in kin if arch is not None and arch in shapes.get(m, ()))
        # the form's own list is curated: where it names some of them, keep only those
        # (a bare Metrosideros stays pohutukawa, not the Hawaiian ohia)
        kin = tuple(m for m in kin if m in table.forms[form]["models"]) or kin
        if kin:
            ms = tuple(sorted({s for m in kin for s in (groups or {}).get(m, (m,))}))
            one = kin[0] if len(kin) == 1 else None
            return Resolution(one, form, arch, ms, leaf, "genus_model")
    if genus:
        return by_form(str(genus["form"]), "form")
    return NONE


_GENUS_MODELS: dict[int, tuple[Mapping[str, str], dict[str, tuple[str, ...]]]] = {}


def _genus_models(index: Mapping[str, str]) -> dict[str, tuple[str, ...]]:
    """:func:`genus_models`, cached per index object (resolve runs once per taxon)."""
    hit = _GENUS_MODELS.get(id(index))
    if hit is None or hit[0] is not index:
        hit = (index, genus_models(index))
        _GENUS_MODELS[id(index)] = hit
    return hit[1]


# -- style species weights (ADR 0091, step 2) --------------------------------------------


@dataclass(frozen=True)
class Weighted:
    """A taxon of a style's ``species_weights`` with its weight and resolution."""

    name: str
    weight: float
    resolution: Resolution


def weighted(
    weights: Mapping[str, float],
    table: TaxaTable,
    index: Mapping[str, str],
    shapes: Mapping[str, Sequence[str]],
    groups: Mapping[str, Sequence[str]] | None = None,
) -> tuple[Weighted, ...]:
    """The style's weighted taxa that resolve to an archetype, sorted by name. A name
    that does not resolve is an error: the style should not carry it."""
    out = []
    for name in sorted(weights):
        r = resolve(parse(name, fixes=table.fixes), table, index, shapes, groups)
        if r.archetype is None:
            raise ValueError(f"species_weights: {name!r} does not resolve to an archetype")
        out.append(Weighted(name, float(weights[name]), r))
    return tuple(out)


def draw(
    rng: Any,
    archetype: str,
    height_m: float,
    candidates: Sequence[Weighted],
    heights: Mapping[str, Sequence[float]] | None = None,
) -> tuple[str, tuple[str, ...]] | None:
    """A taxon for a tree of ``archetype`` and ``height_m``, drawn by weight among the
    candidates of that archetype: its name and the models to choose among by shape
    (empty: the archetype's own). A taxon whose models all have a height range the tree
    is outside is left out. None when no candidate fits: the model is then chosen by
    shape as without weights."""

    def fits(w: Weighted) -> bool:
        ms = w.resolution.models
        if not ms or not heights:
            return True
        return any(m not in heights or heights[m][0] <= height_m <= heights[m][1] for m in ms)

    pool = [w for w in candidates if w.resolution.archetype == archetype and fits(w)]
    if not pool:
        return None
    p = [w.weight for w in pool]
    total = sum(p)
    k = int(rng.choice(len(pool), p=[x / total for x in p]))
    return pool[k].name, pool[k].resolution.models
