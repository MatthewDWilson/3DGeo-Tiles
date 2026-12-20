# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taxon → crown form → archetype → model (ADR 0091, step 1).

A tree's taxon comes from a species point (an inventory) or a style's species weights.
:func:`resolve` turns it into the model to draw, or the form and archetype to choose a
model in, from data only:

1. a cultivar rule in ``tree_taxa.json`` ('Fastigiata' is columnar, 'Pendula' weeping);
2. an exact species in a model's ``species`` list in ``tree_models.json``, then a
   species rule in ``tree_taxa.json``;
3. the genus in a model's ``species`` list;
4. the genus's form in ``tree_taxa.json``.

Names are normalised first (:func:`parse`): genus capitalised, epithet lower case,
hybrid sign, author and cultivar removed (the cultivar is kept apart: it can make a
tree columnar or weeping).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

TAXA_PATH = Path(__file__).with_name("tree_taxa.json")

_QUOTED = re.compile(r"['‘’\"“”]([^'‘’\"“”]+)['‘’\"“”]")
_RANKS = {"subsp.", "ssp.", "var.", "f.", "cv.", "subsp", "ssp", "var"}
_NOT_EPITHET = {"sp", "sp.", "spp", "spp.", "species", "hybrid", "x", "×", "cultivar", "cv", "cv."}


@dataclass(frozen=True)
class Taxon:
    genus: str
    epithet: str = ""
    cultivar: str = ""

    @property
    def species(self) -> str:
        """``Genus epithet``, or the genus alone when the epithet is unknown."""
        return f"{self.genus} {self.epithet}" if self.epithet else self.genus


@dataclass(frozen=True)
class Resolution:
    #: The model to draw, when the taxon names one.
    model: str | None
    #: The crown form (``tree_taxa.json``), when known.
    form: str | None
    #: The archetype the tree belongs to; None: keep the shape-rule archetype.
    archetype: str | None
    #: Models to choose among by crown shape (empty: every model of the archetype).
    models: tuple[str, ...]
    #: Leaf habit: "E" evergreen, "D" deciduous, "" unknown.
    leaf: str
    #: Which rule decided: species, rule, genus, form or none.
    via: str


NONE = Resolution(None, None, None, (), "", "none")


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
    for w in rest:
        lw = w.lower().strip(",")
        if lw in _RANKS:
            break
        if lw in _NOT_EPITHET:
            continue
        if lw.startswith("×"):
            lw = lw[1:]
        if lw.isalpha() and lw == w.lower().strip(","):
            epithet = lw
            break
        break  # an author (capitalised) or anything else: no epithet
    return Taxon(g, epithet, cv)


@dataclass(frozen=True)
class TaxaTable:
    forms: Mapping[str, Mapping[str, Any]]
    species: Mapping[str, Mapping[str, Any]]
    genera: Mapping[str, Mapping[str, Any]]
    cultivars: Mapping[str, re.Pattern[str]]
    fixes: Mapping[str, str]
    version: str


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
    )


def model_index(models: Iterable[Mapping[str, Any]]) -> dict[str, str]:
    """Species (or bare genus) → model, from the ``species`` lists of
    ``tree_models.json``. A name listed by two models is an error."""
    out: dict[str, str] = {}
    for m in models:
        for s in m.get("species", ()):
            t = parse(s)
            if t is None:
                raise ValueError(f"tree_models.json: unreadable species {s!r} ({m['name']})")
            key = t.species
            if key in out and out[key] != m["name"]:
                raise ValueError(f"tree_models.json: {key} listed by {out[key]} and {m['name']}")
            out[key] = str(m["name"])
    return out


def resolve(
    taxon: Taxon | None,
    table: TaxaTable,
    index: Mapping[str, str],
    shapes: Mapping[str, Sequence[str]],
) -> Resolution:
    """The model, form and archetype for ``taxon``. ``index``: :func:`model_index`;
    ``shapes``: model → archetypes (its ``shapes`` in ``tree_models.json``)."""
    if taxon is None:
        return NONE
    genus = table.genera.get(taxon.genus, {})
    leaf = str(genus.get("leaf", "")).replace("-", "")

    def by_model(name: str, via: str, form: str | None = None) -> Resolution:
        return Resolution(name, form, shapes[name][0], (name,), leaf, via)

    def by_form(form: str, via: str) -> Resolution:
        f = table.forms[form]
        arch = f["archetype"]
        ms = tuple(m for m in f["models"] if arch is not None and arch in shapes.get(m, ()))
        return Resolution(None, form, arch, ms, leaf, via)

    if taxon.cultivar:  # a fastigiate or pendulous cultivar overrides its species
        for form, pat in table.cultivars.items():
            if pat.search(taxon.cultivar):
                return by_form(form, "rule")
    if taxon.epithet and taxon.species in index:
        return by_model(index[taxon.species], "species")
    if taxon.epithet and taxon.species in table.species:
        return by_form(str(table.species[taxon.species]["form"]), "rule")
    if taxon.genus in index:
        return by_model(index[taxon.genus], "genus")
    if genus:
        return by_form(str(genus["form"]), "form")
    return NONE
