"""Which library models are tufts, and the check of a style's ``groundcover`` section
(ADR 0135). Kept apart from the stage, so that loading a style does not load it."""

from __future__ import annotations

import hashlib
import importlib
import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.vegetation import instancing as inst

#: The modules of generated models that are tufts: grasses, wetland plants, forest-floor
#: ferns and the other forest-floor plants, where the library has them (ADR 0151
#: section 5).
GRASS_MODULE = "grass_models"
TUFT_MODULES = (GRASS_MODULE, "wetland_models", "fern_models", "floor_models")


def tuft_modules() -> list[Any]:
    """The tuft modules this library version has, in a fixed order."""
    return [
        importlib.import_module(f"three_dgeo_tiles.vegetation.{m}")
        for m in TUFT_MODULES
        if m in inst.FORM_MODULES
    ]


def tuft_forms() -> dict[str, Any]:
    """Each tuft model's form (it has a ``height_m``), from the module that makes it."""
    return {n: f for mod in tuft_modules() for n, f in sorted(mod.FORMS.items())}


def generator_digest() -> str:
    """The digest of the grass module's file, as it has always been: a change to the
    code that makes the grass tufts rebuilds the layer. It must not change form, or
    every ground cover layer made with a style would be rebuilt."""
    from three_dgeo_tiles.vegetation import grass_models

    return hashlib.sha256(Path(grass_models.__file__).read_bytes()).hexdigest()


def other_generators_digest(names: Iterable[str] | None) -> str | None:
    """A digest of the other tuft modules (not the grasses) that make any of ``names``,
    or of all of them when ``names`` is None. None when there is no such module, so that
    a build with grasses only keeps its fingerprint."""
    wanted = None if names is None else set(names)
    h, found = hashlib.sha256(), False
    for mod in tuft_modules():
        if mod.__name__.rsplit(".", 1)[-1] == GRASS_MODULE:
            continue
        if wanted is not None and not wanted & set(mod.FORMS):
            continue
        h.update(hashlib.sha256(Path(str(mod.__file__)).read_bytes()).digest())
        found = True
    return h.hexdigest() if found else None


def tuft_entries() -> dict[str, dict[str, Any]]:
    """The library's tuft models (ADR 0132) by name: their ``models.json`` entries."""
    names = {n for m in TUFT_MODULES for n in inst.FORM_MODULES.get(m, ())}
    doc = json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: m for m in doc if m["name"] in names}


def check_models(spec: Mapping[str, Any]) -> None:
    """A style's ``groundcover`` section names only tuft models, and only base models
    where a model has a flowering variant. Raises ValueError with the offending name."""
    known = tuft_entries()
    cfg = place.settings(spec)
    for land, entries in sorted(cfg["by_land"].items()):
        for e in entries:
            name = str(e["model"])
            if name not in known:
                raise ValueError(
                    f"groundcover.tufts.by_land.{land}: {name!r} is not a tuft model of the "
                    f"tree library (one of {', '.join(sorted(known))})"
                )
            if "variant_of" in known[name]:
                raise ValueError(
                    f"groundcover.tufts.by_land.{land}: {name!r} is a variant; name its base "
                    f"model {known[name]['variant_of']!r} and set flowering_share"
                )
    variants = variants_of(known)
    for name in sorted(cfg["flowering_share"]):
        if name not in variants:
            raise ValueError(
                f"groundcover.tufts.flowering_share: {name!r} has no flowering variant "
                f"(those that do: {', '.join(sorted(variants))})"
            )


def variants_of(entries: Mapping[str, Mapping[str, Any]]) -> dict[str, str]:
    """Base model name to its flowering variant."""
    return {str(m["variant_of"]): n for n, m in sorted(entries.items()) if "variant_of" in m}
