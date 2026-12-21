# SPDX-License-Identifier: AGPL-3.0-or-later
"""Style profiles (plan §5.10): data-only JSON, validated, with deterministic choices.

- :func:`load_style` validates against ``styles/schema.json`` (JSON Schema 2020-12) and
  then checks what a schema cannot: weights sum to something positive (and are
  normalised to 1 within 1e-6), every group has a fallback.
- :meth:`Style.rng` is the per-feature generator:
  ``seed = int(sha256(f"{feature_id}|{id}@{version}|{global_seed}")[:16], 16)``.
- :attr:`Style.sha256` is the hash of the canonical JSON; style-consuming stages put it
  in their fingerprint (§5.8), so changing the style re-runs only them.
- Scope is advisory: a profile whose scope excludes the AOI logs a warning only.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np

from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

WEIGHT_TOL = 1e-6


class StyleError(ValueError):
    pass


def default_style_path() -> Path:
    root = repo_root()
    if root is None:
        raise StyleError("not running from a checkout; pass --style")
    return root / "styles" / "default.json"


def _schema_path(style_path: Path) -> Path:
    for cand in (style_path.parent / "schema.json", default_style_path().parent / "schema.json"):
        if cand.is_file():
            return cand
    raise StyleError("styles/schema.json not found")


def canonical(doc: Any) -> str:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _normalise(weights: Sequence[float], where: str) -> list[float]:
    w = np.asarray(weights, dtype=np.float64)
    total = float(w.sum())
    if not np.isfinite(total) or total <= 0:
        raise StyleError(f"{where}: weights must not all be zero")
    out: list[float] = [float(v) for v in w / total]
    if abs(sum(out) - 1.0) > WEIGHT_TOL:  # pragma: no cover - float sanity
        raise StyleError(f"{where}: weights do not normalise")
    return out


@dataclass(frozen=True)
class Style:
    doc: Mapping[str, Any]
    path: str

    @property
    def id(self) -> str:
        return str(self.doc["id"])

    @property
    def version(self) -> str:
        return str(self.doc["version"])

    @property
    def ref(self) -> str:
        """``<id>@<version>``, the ``style_profile`` property (§5.4)."""
        return f"{self.id}@{self.version}"

    @property
    def sha256(self) -> str:
        return hashlib.sha256(canonical(self.doc).encode()).hexdigest()

    def section_sha256(self, keys: tuple[str, ...]) -> str:
        """Hash of only these top-level sections (a stage that reads only them is not
        rebuilt when the rest of the profile changes)."""
        part = {k: self.doc.get(k) for k in sorted(keys)}
        return hashlib.sha256(canonical(part).encode()).hexdigest()

    def seed(self, feature_id: str) -> int:
        key = f"{feature_id}|{self.ref}|{self.doc['global_seed']}"
        return int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)

    def rng(self, feature_id: str) -> np.random.Generator:
        return np.random.Generator(np.random.PCG64(self.seed(feature_id)))

    def section(self, name: str) -> Mapping[str, Any]:
        sec: Mapping[str, Any] = self.doc[name]
        return sec

    def building_section(
        self, context: str | None, group: str, archetype: str | None = None
    ) -> tuple[Mapping[str, Any], str | None]:
        """The building section for a building in ``context`` (a context label, or None)
        with facade ``group``: the first matching ``context_rules`` entry merged over the
        base section, and that rule's ID; else the base section and None (ADR 0072)."""
        for rule in self.doc.get("context_rules") or ():
            when = rule["when"]
            if "context" in when and context not in when["context"]:
                continue
            if "facade_group" in when and group not in when["facade_group"]:
                continue
            if "archetype" in when and archetype not in when["archetype"]:  # ADR 0075
                continue
            return merged_building(self.doc["building"], rule), str(rule["id"])
        return self.doc["building"], None

    def facade_group(self, group: str, archetype: tuple[str, float, str] | None) -> str:
        """The facade group for a building whose mapped class gave ``group``: with the
        base section's ``facade_group_from_archetype`` (ADR 0077), a building without a
        group (``other``) takes the group mapped from its archetype when the archetype's
        confidence reaches ``min_confidence``. Unchanged without the option."""
        opt = self.doc["building"].get("facade_group_from_archetype")
        if not opt or group != "other" or archetype is None:
            return group
        name, confidence, _ = archetype
        if confidence < float(opt.get("min_confidence", 0.0)):
            return group
        return str(opt["map"].get(name, group))

    def tree_section(
        self, vegetation_context: str | None, context: str | None
    ) -> tuple[Mapping[str, Any], str | None]:
        """The tree section for a tree with ``vegetation_context`` (ADR 0073) in
        ``context`` (a context label, or None): the first matching ``tree.context_rules``
        entry merged over the base section, and that rule's ID; else the base section
        and None (ADR 0074)."""
        base = self.doc["tree"]
        for rule in base.get("context_rules") or ():
            when = rule["when"]
            if (
                "vegetation_context" in when
                and vegetation_context not in when["vegetation_context"]
            ):
                continue
            if "context" in when and context not in when["context"]:
                continue
            key = canonical([base, rule["tree"]])
            if key not in _MERGED:
                _MERGED[key] = merged_tree(base, rule["tree"])
            return _MERGED[key], str(rule["id"])
        return base, None


_MERGED: dict[str, Mapping[str, Any]] = {}


def merged_tree(base: Mapping[str, Any], over: Mapping[str, Any]) -> dict[str, Any]:
    """The tree section with a rule's overrides (ADR 0074): archetype weights, crown
    palette and shape rules replace the base's whole (a rule defines its own height
    bands); crown palettes per archetype replace the base's archetype by archetype. The
    result has no ``context_rules``."""
    out = {k: v for k, v in base.items() if k != "context_rules"}
    for k, v in over.items():
        if k == "crown_palette_by_archetype":
            out[k] = {**(base.get(k) or {}), **v}
        else:
            out[k] = v
    return out


def deep_merge(base: Mapping[str, Any], over: Mapping[str, Any]) -> dict[str, Any]:
    """``over`` on ``base``: nested objects merge key by key; anything else replaces."""
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, Mapping) and isinstance(out.get(k), Mapping):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def merged_building(base: Mapping[str, Any], rule: Mapping[str, Any]) -> Mapping[str, Any]:
    """The building section with ``rule``'s overrides (cached per base and rule)."""
    key = canonical([base, rule["building"]])
    if key not in _MERGED:
        _MERGED[key] = deep_merge(base, rule["building"])
    return _MERGED[key]


def pick_colour(rng: np.random.Generator, palette: Sequence[Mapping[str, Any]]) -> str:
    """A weighted choice from ``[{colour, weight}]`` (weights already validated)."""
    w = _normalise([p["weight"] for p in palette], "palette")
    return str(palette[int(rng.choice(len(palette), p=w))]["colour"])


def jitter_colour(rng: np.random.Generator, colour: str, spec: Mapping[str, Any]) -> str:
    """``colour`` varied per building (issue #31): uniform offsets of up to
    ``lightness`` and ``saturation`` (0-1, in HLS) and ``hue_deg`` degrees."""
    import colorsys

    c = colour.lstrip("#")
    r, g, b = (int(c[i : i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    dh, dl, ds = rng.uniform(-1.0, 1.0, 3)
    hue = (hue + dh * float(spec.get("hue_deg", 0.0)) / 360.0) % 1.0
    light = min(max(light + dl * float(spec.get("lightness", 0.0)), 0.0), 1.0)
    sat = min(max(sat + ds * float(spec.get("saturation", 0.0)), 0.0), 1.0)
    out = colorsys.hls_to_rgb(hue, light, sat)
    return "#" + "".join(f"{round(v * 255):02x}" for v in out)


def tone_rgba(rgba: Sequence[int], spec: Mapping[str, Any]) -> tuple[int, ...]:
    """``rgba`` with its HLS lightness and saturation multiplied by ``spec``'s
    ``lightness`` and ``saturation`` (issue #31: measured roof colours read pale).

    The toned chroma never exceeds the measured chroma times ``saturation`` (hub #32).
    A near-white roof has little chroma but a high HLS saturation, so darkening it
    with its saturation kept turned it khaki, yellow or lime. The cap binds only for
    light colours, HLS lightness above 1 / (1 + ``lightness``) (0.625 for the default
    0.6); darker roofs tone exactly as before.
    """
    import colorsys

    r, g, b = (float(v) / 255 for v in rgba[:3])
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    k_sat = float(spec.get("saturation", 1.0))
    light = min(max(light * float(spec.get("lightness", 1.0)), 0.0), 1.0)
    sat = min(max(sat * k_sat, 0.0), 1.0)
    span = 1.0 - abs(2.0 * light - 1.0)  # chroma = span * HLS saturation
    if span > 0.0:
        chroma = max(r, g, b) - min(r, g, b)
        sat = min(sat, chroma * max(k_sat, 0.0) / span)
    out = colorsys.hls_to_rgb(hue, light, sat)
    return (*(round(v * 255) for v in out), *(int(v) for v in rgba[3:]))


def pick_variant(rng: np.random.Generator, variants: Sequence[Mapping[str, Any]]) -> int:
    """Index of a weighted choice from ``[{weight, ...}]``."""
    w = _normalise([float(v.get("weight", 1.0)) for v in variants], "variants")
    return int(rng.choice(len(variants), p=w))


def pick_weighted(rng: np.random.Generator, weights: Mapping[str, float]) -> str:
    keys = sorted(weights)
    w = _normalise([weights[k] for k in keys], "weights")
    return keys[int(rng.choice(len(keys), p=w))]


def validate_style(doc: Mapping[str, Any], schema: Mapping[str, Any]) -> None:
    """Schema plus the §5.10 rules the schema cannot express. Raises StyleError."""
    try:
        jsonschema.Draft202012Validator(schema).validate(doc)
    except jsonschema.ValidationError as e:
        loc = "/".join(str(p) for p in e.absolute_path) or "<root>"
        raise StyleError(f"{loc}: {e.message}") from None
    _validate_building(doc["building"], "building")
    for rule in doc.get("context_rules") or ():
        where = f"context_rules.{rule['id']}"
        merged = deep_merge(doc["building"], rule["building"])
        try:
            jsonschema.Draft202012Validator(schema).validate({**doc, "building": merged,
                                                              "context_rules": []})  # fmt: skip
        except jsonschema.ValidationError as e:
            loc = "/".join(str(p) for p in e.absolute_path) or "<root>"
            raise StyleError(f"{where}: merged {loc}: {e.message}") from None
        _validate_building(merged, where)
    ids = [r["id"] for r in doc.get("context_rules") or ()]
    if len(ids) != len(set(ids)):
        raise StyleError("context_rules: rule IDs must be unique")
    _validate_tree(doc["tree"], "tree")
    for rule in doc["tree"].get("context_rules") or ():
        where = f"tree.context_rules.{rule['id']}"
        merged = merged_tree(doc["tree"], rule["tree"])
        try:
            jsonschema.Draft202012Validator(schema).validate({**doc, "tree": merged})
        except jsonschema.ValidationError as e:
            loc = "/".join(str(p) for p in e.absolute_path) or "<root>"
            raise StyleError(f"{where}: merged {loc}: {e.message}") from None
        _validate_tree(merged, where)
    tids = [r["id"] for r in doc["tree"].get("context_rules") or ()]
    if len(tids) != len(set(tids)):
        raise StyleError("tree.context_rules: rule IDs must be unique")


def _validate_tree(t: Mapping[str, Any], where: str) -> None:
    _normalise([p["weight"] for p in t["crown_palette"]], f"{where}.crown_palette")
    for kind, palette in (t.get("crown_palette_by_archetype") or {}).items():
        _normalise([p["weight"] for p in palette], f"{where}.crown_palette_by_archetype.{kind}")
    season = t.get("season")
    if season:
        _normalise(
            [p["weight"] for p in season["leaf_off_palette"]], f"{where}.season.leaf_off_palette"
        )
    bands = t["archetype_weights"]
    if "inf" not in bands:
        raise StyleError(f"{where}.archetype_weights: needs an 'inf' band (the fallback)")
    for band, w in bands.items():
        _normalise(list(w.values()), f"{where}.archetype_weights.{band}")


def _validate_building(b: Mapping[str, Any], where: str) -> None:
    for group, palette in b["facade_palette"].items():
        _normalise([p["weight"] for p in palette], f"{where}.facade_palette.{group}")
    _normalise([p["weight"] for p in b["roof_fallback_palette"]], f"{where}.roof_fallback_palette")
    rt = b.get("roof_texture")
    if rt:
        for kind in ("flat", "pitched"):
            _normalise(list(rt[kind].values()), f"{where}.roof_texture.{kind}")
        for group, over in (rt.get("by_group") or {}).items():
            for kind, w in over.items():
                _normalise(list(w.values()), f"{where}.roof_texture.by_group.{group}.{kind}")


def load_style(path: Path | None = None, *, country: str | None = None) -> Style:
    """Load and validate a style profile (default: ``styles/default.json``)."""
    path = path or default_style_path()
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise StyleError(f"{path}: {e}") from None
    schema = json.loads(_schema_path(Path(path)).read_text(encoding="utf-8"))
    validate_style(doc, schema)
    scope = doc["scope"]
    if country and scope != "global" and country not in scope:
        log.warning("style scope excludes the AOI (advisory)", style=doc["id"], scope=scope)
    return Style(doc, str(path))
