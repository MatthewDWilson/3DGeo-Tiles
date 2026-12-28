"""Which library models are tufts, and the check of a style's ``groundcover`` section
(ADR 0135). Kept apart from the stage, so that loading a style does not load it."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.vegetation import instancing as inst


def tuft_entries() -> dict[str, dict[str, Any]]:
    """The library's tuft models (ADR 0132) by name: their ``models.json`` entries."""
    names = set(inst.FORM_MODULES["grass_models"])
    doc = json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: m for m in doc if m["name"] in names}


def shrub_entries() -> dict[str, dict[str, Any]]:
    """The library's shrub models by name: their ``models.json`` entries, the low
    versions (``low_of``) included."""
    names = set(inst.FORM_MODULES["shrub_models"])
    doc = json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]
    return {m["name"]: m for m in doc if m["name"] in names and m.get("kind") == "shrub"}


def low_versions(entries: Mapping[str, Mapping[str, Any]]) -> dict[str, str]:
    """Shrub model name to its low version, drawn where it is seen from further off."""
    return {str(m["low_of"]): n for n, m in sorted(entries.items()) if "low_of" in m}


def check_models(spec: Mapping[str, Any]) -> None:
    """A style's ``groundcover`` section names only tuft models under ``tufts`` and
    shrub models under ``shrubs``, and only base models where a model has a flowering
    variant or a low version. Raises ValueError with the offending name."""
    known = tuft_entries()
    cfg = place.settings(spec)
    if cfg["shrubs"] is not None:
        shrubs = shrub_entries()
        for land, entries in sorted(cfg["shrubs"]["by_land"].items()):
            for e in entries:
                name = str(e["model"])
                if name not in shrubs:
                    raise ValueError(
                        f"groundcover.shrubs.by_land.{land}: {name!r} is not a shrub model of "
                        f"the tree library (one of "
                        f"{', '.join(sorted(n for n, m in shrubs.items() if 'low_of' not in m))})"
                    )
                if "low_of" in shrubs[name]:
                    raise ValueError(
                        f"groundcover.shrubs.by_land.{land}: {name!r} is a low version; name "
                        f"its model {shrubs[name]['low_of']!r}"
                    )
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
