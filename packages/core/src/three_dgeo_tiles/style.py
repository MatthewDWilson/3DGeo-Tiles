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
- ``building.pack`` (ADR 0115: ``{"id", "min_confidence"}``) names a building style pack
  in the library (``buildings/library/packs/<id>.json``): it is loaded and validated
  with the style, and :meth:`Style.pack_looks` gives a building's look list. Without the
  key nothing here changes a draw.
"""

from __future__ import annotations

import copy
import functools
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
#: ADR 0115 section 3: the archetype confidence a pack's archetype list needs when neither
#: ``building.pack.min_confidence`` nor ``facade_group_from_archetype.min_confidence``
#: (ADR 0077) gives one. 0.5 is the value the shipped styles use there, so ``unknown``
#: (0.2) never reaches an archetype list.
PACK_MIN_CONFIDENCE = 0.5
#: The evidence entry a calibrated profile (ADR 0083) writes for its measured roof palette.
MEASURED_ROOF_PALETTE = "building.roof_fallback_palette"


class StyleError(ValueError):
    pass


#: Loaded building style packs by (id, content hash): a pack edited while a process lives
#: (the API, the EDDIE worker) is loaded again under its new hash, so a build's looks
#: always match the hash in its fingerprint. Tests may insert one.
_PACKS: dict[tuple[str, str], Mapping[str, Any]] = {}


#: ``building.pack.id`` for a pack per building by where it stands (P2-57, ADR 0144).
AUTO_PACK = "auto"


def building_pack(pack_id: str, sha256: str | None = None) -> Mapping[str, Any]:
    """The building style pack ``pack_id`` from the library, validated against its schema
    and the materials, with its shared looks filled in (ADR 0115). ``sha256`` is the
    pack's content hash (:func:`~three_dgeo_tiles.buildings.packs.pack_sha256`); it is
    computed when not given. Raises StyleError."""
    from three_dgeo_tiles.buildings import packs

    if sha256 is None:
        known = packs.pack_ids()
        if pack_id not in known:
            near = [p for p in known if p[:3] == pack_id[:3]]
            hint = f"packs for {pack_id[:3]}: {', '.join(near)}" if near else f"{len(known)} packs"
            raise StyleError(
                f"building.pack: unknown building style pack {pack_id!r} ({hint}; see "
                "buildings/library/packs/)"
            )
        sha256 = packs.pack_sha256(pack_id)
    key = (pack_id, sha256)
    if key not in _PACKS:
        try:
            _PACKS[key] = packs.load_pack(pack_id)
        except packs.PackError as e:
            raise StyleError(f"building.pack: {e}") from None
    return _PACKS[key]


def when_matches(
    when: Mapping[str, Any] | None, context: str | None, group: str, archetype: str | None
) -> bool:
    """The ``context_rules`` matcher (ADR 0072, 0075): every key given must hold."""
    if not when:
        return True
    if "context" in when and context not in when["context"]:
        return False
    if "facade_group" in when and group not in when["facade_group"]:
        return False
    return not ("archetype" in when and archetype not in when["archetype"])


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

    def section_sha256(self, keys: tuple[str, ...], seeded: bool = True) -> str:
        """Hash of only these top-level sections (a stage that reads only them is not
        rebuilt when the rest of the profile changes). With ``seeded`` (the default) the
        profile's ``id``, ``version`` and ``global_seed`` are included too: :meth:`seed`
        and the recorded ``style_profile`` (:attr:`ref`) depend on them, so a version
        bump must rebuild a stage that draws from them. A stage that uses neither (the
        terrain, seeded by ``ground.seed``) passes ``seeded=False``."""
        extra = {"id", "version", "global_seed"} if seeded else set()
        part = {k: self.doc.get(k) for k in sorted({*keys, *extra})}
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
            if not when_matches(rule["when"], context, group, archetype):
                continue
            return merged_building(self.doc["building"], rule), str(rule["id"])
        return self.doc["building"], None

    @property
    def pack_id(self) -> str | None:
        """The building style pack the style names (``building.pack.id``, ADR 0115), or None
        (also under ``auto``: each building's own pack is :meth:`with_pack`'s)."""
        pack = self.doc["building"].get("pack")
        return None if pack is None or pack["id"] == AUTO_PACK else str(pack["id"])

    @property
    def pack_version(self) -> str | None:
        """The version of :attr:`pack_id`'s pack, which each building records with the
        pack's name (ADR 0149), or None without a pack."""
        pid = self.pack_id
        if pid is None:
            return None
        version = building_pack(pid).get("version")  # synthetic test packs may lack one
        return None if version is None else str(version)

    @property
    def pack_auto(self) -> bool:
        """Whether each building takes the pack of where it stands (P2-57, ADR 0144)."""
        return (self.doc["building"].get("pack") or {}).get("id") == AUTO_PACK

    @property
    def pack_boundaries(self) -> str:
        """Under ``auto``: ``osm`` (default) or ``naturalearth`` (ADR 0144)."""
        return str((self.doc["building"].get("pack") or {}).get("boundaries", "osm"))

    def with_pack(self, pack_id: str | None) -> Style:
        """This style with ``building.pack.id`` set to ``pack_id`` (None: no pack), for a
        building under ``auto``; ``min_confidence`` is kept."""
        doc = copy.deepcopy(dict(self.doc))
        pack = {k: v for k, v in (doc["building"].get("pack") or {}).items() if k != "boundaries"}
        if pack_id is None:
            doc["building"].pop("pack", None)
        else:
            doc["building"]["pack"] = {**pack, "id": pack_id}
        return Style(doc, self.path)

    @property
    def pack_min_confidence(self) -> float:
        """The archetype confidence a pack's archetype list needs (ADR 0115 sections 3 and
        6): ``building.pack.min_confidence`` when given; else the ``min_confidence`` of
        ``facade_group_from_archetype`` (ADR 0077, default 0) when the style has that
        option; else :data:`PACK_MIN_CONFIDENCE`."""
        pack = self.doc["building"].get("pack") or {}
        if "min_confidence" in pack:
            return float(pack["min_confidence"])
        opt = self.doc["building"].get("facade_group_from_archetype")
        if opt:
            return float(opt.get("min_confidence", 0.0))
        return PACK_MIN_CONFIDENCE

    def pack_looks(
        self,
        archetype: tuple[str, float, str] | None,
        group: str,
        context: str | None,
    ) -> list[tuple[Mapping[str, Any], float]]:
        """A building's look list from the style's pack, as ``(look, weight)`` with the
        weights normalised (ADR 0115 section 3); empty without a pack or a list.

        The list is the one under the building's archetype when its confidence reaches
        :attr:`pack_min_confidence` and the pack has one; else the one under its facade
        ``group``. Looks whose ``when`` does not match are dropped and the weights
        renormalised; if none match, the whole list is used."""
        pid = self.pack_id
        if pid is None:
            return []
        looks_by_key = building_pack(pid, self.pack_sha256)["looks"]
        looks: Sequence[Mapping[str, Any]] = ()
        name = archetype[0] if archetype is not None else None
        if archetype is not None and archetype[1] >= self.pack_min_confidence:
            looks = looks_by_key.get(archetype[0]) or ()
        if not looks:
            looks = looks_by_key.get(group) or ()
        if not looks:
            return []
        kept = [lk for lk in looks if when_matches(lk.get("when"), context, group, name)]
        kept = kept or list(looks)
        weights = _normalise([float(lk["weight"]) for lk in kept], f"{pid}: looks")
        return list(zip(kept, weights, strict=True))

    def pack_landmark(
        self, tags: Mapping[str, str] | None, year: int | None = None
    ) -> tuple[str, int, Mapping[str, Any]] | None:
        """The landmark look for a footprint with OSM ``tags``, as ``(source, index,
        entry)``: the style pack's own ``landmark_looks`` first (ADR 0133; source
        ``"pack"``), then the library's generic ones (ADR 0136; ``"generic"``), the index
        counted within its source. ``year``: the built year, for entries with
        ``built_years`` (row 47). None without a pack, an entry or a match."""
        pid = self.pack_id
        if pid is None or not tags:
            return None
        from three_dgeo_tiles.buildings import landmarks

        pack = building_pack(pid, self.pack_sha256)
        for source, key in (("pack", "landmark_looks"), ("generic", "generic_landmarks")):
            hit = landmarks.match(pack.get(key) or (), tags, year)
            if hit is not None:
                return source, hit[0], hit[1]
        return None

    def pack_has_landmarks(self) -> bool:
        """Whether any landmark look could apply: a pack is chosen and it, or the
        library's generic list, has entries (ADR 0133, 0136)."""
        if self.pack_id is None:
            return False
        pack = building_pack(self.pack_id, self.pack_sha256)
        return bool(pack.get("landmark_looks") or pack.get("generic_landmarks"))

    @functools.cached_property
    def pack_has_porch(self) -> bool:
        """Whether any look of the style's pack, or any landmark look that could apply,
        has a porch of a kind that is drawn, so that the porch renderer's version enters
        the buildings fingerprint only then (ADR 0143). Always true under ``--style
        auto``, where any pack may be chosen."""
        from three_dgeo_tiles.buildings.porch import KINDS

        if self.pack_auto:  # ADR 0144: any pack of the library may be chosen
            return True
        pid = self.pack_id
        if pid is None:
            return False
        pack = building_pack(pid, self.pack_sha256)
        looks = [lk for group in (pack.get("looks") or {}).values() for lk in group]
        for key in ("landmark_looks", "generic_landmarks"):
            looks += [e.get("look") or {} for e in pack.get(key) or ()]
        return any((lk.get("porch") or {}).get("kind") in KINDS for lk in looks)

    @functools.cached_property
    def pack_has_balcony(self) -> bool:
        """Whether any look of the style's pack, or any landmark look that could apply,
        has balconies (a ``balcony.share`` above 0), so that the balcony renderer's
        version enters the buildings fingerprint only then (ADR 0139)."""
        pid = self.pack_id
        if self.pack_auto:  # ADR 0144: any pack of the library may be chosen
            return True
        if pid is None:
            return False
        pack = building_pack(pid, self.pack_sha256)
        looks = [lk for group in (pack.get("looks") or {}).values() for lk in group]
        for key in ("landmark_looks", "generic_landmarks"):
            looks += [e.get("look") or {} for e in pack.get(key) or ()]
        return any(float((lk.get("balcony") or {}).get("share", 0)) > 0 for lk in looks)

    @functools.cached_property
    def pack_has_parapet(self) -> bool:
        """Whether any landmark look that could apply carries a ``parapet`` (ADR 0133):
        the style pack's own ``landmark_looks`` or the library's generic ones (ADR
        0136). The parapet renderer's version enters the buildings fingerprint only
        then (ADR 0137)."""
        pid = self.pack_id
        if self.pack_auto:  # ADR 0144: any pack of the library may be chosen
            return True
        if pid is None:
            return False
        pack = building_pack(pid, self.pack_sha256)
        entries = [*(pack.get("landmark_looks") or ()), *(pack.get("generic_landmarks") or ())]
        return any((e.get("look") or {}).get("parapet") for e in entries)

    @functools.cached_property
    def pack_sha256(self) -> str | None:
        """The pack's content hash for the buildings fingerprint (its file, the materials
        and the shared looks it draws on; ADR 0115 section 6), or None without a pack.
        Computed once per style object, and the looks are loaded under the same hash
        (:func:`building_pack`), so the looks a build uses match its fingerprint."""
        pid = self.pack_id
        if pid is None:
            return None
        from three_dgeo_tiles.buildings import packs

        return packs.pack_sha256(pid)

    def roof_palette_measured(self, section: Mapping[str, Any]) -> bool:
        """Whether ``section``'s roof fallback palette is a calibrated profile's measured
        palette (ADR 0083): the profile's ``evidence.measured`` lists it, and no context
        rule replaced it."""
        measured = (self.doc.get("evidence") or {}).get("measured") or ()
        if not any(str(m).split(":", 1)[0].strip() == MEASURED_ROOF_PALETTE for m in measured):
            return False
        base = self.doc["building"]["roof_fallback_palette"]
        return canonical(section["roof_fallback_palette"]) == canonical(base)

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


def pick_look(
    rng: np.random.Generator, looks: Sequence[tuple[Mapping[str, Any], float]]
) -> Mapping[str, Any]:
    """A weighted choice from :meth:`Style.pack_looks` (one draw from ``rng``)."""
    w = _normalise([wt for _, wt in looks], "looks")
    return looks[int(rng.choice(len(looks), p=w))][0]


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
    if doc.get("groundcover") is not None:  # ADR 0135: an unknown tuft model fails here
        _validate_groundcover(doc["groundcover"])
    pack = doc["building"].get("pack")
    if pack is not None and pack["id"] != AUTO_PACK:  # ADR 0115: an unknown pack fails here
        building_pack(str(pack["id"]))


def _validate_groundcover(spec: Mapping[str, Any]) -> None:
    """``groundcover`` names only the tree library's tuft models (ADR 0135)."""
    from three_dgeo_tiles.groundcover.models import check_models

    try:
        check_models(spec)
    except ValueError as e:
        raise StyleError(str(e)) from None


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


#: ``--style auto`` and ``--style auto-naturalearth`` (P2-57, ADR 0144): the default
#: profile with a pack per building, by OSM or Natural Earth boundaries.
AUTO_STYLES = {"auto": "osm", "auto-naturalearth": "naturalearth"}
#: Shipped presets (v1.0 plan V1, ADR 0155): ``--style <name>`` reads ``styles/<name>.json``.
PRESETS = ("detailed",)


def auto_style_doc(name: str) -> dict[str, Any]:
    """The default profile with ``building.pack`` set to ``auto`` (``name`` in
    :data:`AUTO_STYLES`); its id is ``name``, so the product's ``style_profile`` says so."""
    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"] = name
    doc["building"]["pack"] = {"id": AUTO_PACK, "boundaries": AUTO_STYLES[name]}
    return dict(doc)


#: The parked cars that ``--vehicles`` adds to a style with street furniture (ADR 0155):
#: vehicles are transitory, so the ``detailed`` preset leaves them out and a build adds
#: them on request (owner, hub #65, 31 December 2026). The values the preset first had.
VEHICLES: dict[str, Any] = {
    "occupancy": 0.55,
    "bays": "mapped_and_generated",
    "shapes": {"hatch": 0.3, "sedan": 0.15, "suv": 0.3, "ute": 0.17, "van": 0.08},
    "colours": {
        "white": 0.27,
        "silver": 0.17,
        "grey": 0.2,
        "black": 0.15,
        "blue": 0.12,
        "red": 0.09,
    },
}
#: Appended to the style's id when ``--vehicles`` adds them, so ``style_profile`` says so.
VEHICLES_SUFFIX = "-vehicles"


def with_vehicles(doc: dict[str, Any]) -> dict[str, Any]:
    """``doc`` with parked cars (:data:`VEHICLES`) in its ``furniture`` section, unless it
    has its own; its id gains :data:`VEHICLES_SUFFIX`. A style without street furniture
    cannot place them, so that is an error, not a silent no-op."""
    if "furniture" not in doc:
        raise StyleError(
            f"{doc['id']}: --vehicles needs a style with street furniture "
            "(for example --style detailed)"
        )
    if "parked_cars" in doc["furniture"]:
        return doc  # its own cars: nothing to add, and the id stays
    out = {**doc, "furniture": {"parked_cars": copy.deepcopy(VEHICLES), **doc["furniture"]}}
    out["id"] = f"{doc['id']}{VEHICLES_SUFFIX}"
    return out


#: Appended to the style's id when ``--detail`` adds the preset's detail, so
#: ``style_profile`` says so.
DETAIL_SUFFIX = "-detailed"


def _additions(base: Any, preset: Any) -> Any:
    """What ``preset`` adds to ``base``: the keys it has and ``base`` lacks, at any depth.
    ``None`` when it adds nothing."""
    if not (isinstance(base, dict) and isinstance(preset, dict)):
        return None
    out: dict[str, Any] = {}
    for k, v in preset.items():
        if k not in base:
            out[k] = copy.deepcopy(v)
        elif (sub := _additions(base[k], v)) is not None:
            out[k] = sub
    return out or None


def detail_additions() -> dict[str, Any]:
    """The street detail of the ``detailed`` preset (ADR 0155): what ``styles/detailed.json``
    adds to ``styles/default.json``. The preset's file stays the one place it is set."""
    default = json.loads(default_style_path().read_text(encoding="utf-8"))
    preset = json.loads(default_style_path().with_name("detailed.json").read_text(encoding="utf-8"))
    return dict(_additions(default, preset) or {})


def _add_missing(doc: dict[str, Any], add: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(doc)
    for k, v in add.items():
        if k not in out:
            out[k] = copy.deepcopy(v)
        elif isinstance(out[k], dict) and isinstance(v, Mapping):
            out[k] = _add_missing(out[k], v)
    return out


def with_detail(doc: dict[str, Any]) -> dict[str, Any]:
    """``doc`` with the ``detailed`` preset's street detail added where it has none of its
    own (row 64): a regional style keeps its own hedges, walls, trees and colours, and gains
    the furniture, kerbs, footpaths, ground detail, waves and building packs. Its id gains
    :data:`DETAIL_SUFFIX`; the preset itself is unchanged."""
    if doc.get("id") == "detailed" or str(doc.get("id", "")).endswith(DETAIL_SUFFIX):
        return doc
    out = _add_missing(doc, detail_additions())
    out["id"] = f"{doc['id']}{DETAIL_SUFFIX}"
    return out


def load_style(
    path: Path | None = None,
    *,
    country: str | None = None,
    vehicles: bool = False,
    detail: bool = False,
) -> Style:
    """Load and validate a style profile (default: ``styles/default.json``). ``auto`` and
    ``auto-naturalearth``, when no such file exists, are the default profile with a pack
    per building (:func:`auto_style_doc`); a preset name (:data:`PRESETS`) is its file in
    ``styles/``. ``detail``: add the preset's street detail (:func:`with_detail`);
    ``vehicles``: add parked cars (:func:`with_vehicles`)."""
    path = path or default_style_path()
    if str(path) in PRESETS and not Path(path).exists():  # ADR 0155: --style detailed
        path = default_style_path().with_name(f"{path}.json")
    if str(path) in AUTO_STYLES and not Path(path).exists():
        doc = auto_style_doc(str(path))
        path = default_style_path()
    else:
        try:
            doc = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise StyleError(f"{path}: {e}") from None
    if detail:  # row 64: --detail, the preset's street detail on this style
        doc = with_detail(doc)
    if vehicles:  # ADR 0155: --vehicles
        doc = with_vehicles(doc)
    schema = json.loads(_schema_path(Path(path)).read_text(encoding="utf-8"))
    validate_style(doc, schema)
    scope = doc["scope"]
    if country and scope != "global" and country not in scope:
        log.warning("style scope excludes the AOI (advisory)", style=doc["id"], scope=scope)
    return Style(doc, str(path))
