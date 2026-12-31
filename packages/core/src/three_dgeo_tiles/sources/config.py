# SPDX-License-Identifier: AGPL-3.0-or-later
"""Source descriptors and profiles (plan §5.7).

- ``config/sources/defaults.yml``: one descriptor per source id (plan §3).
- ``config/sources/profiles/<name>.yml``: which sources a build uses, plus overrides.
- ``config/sources/user.yml`` (git-ignored, optional): local overrides, e.g. a
  ``local_file`` replacement for offline work. Merged last.

A descriptor never holds a credential, only the *name* of the environment variable
that does (``credential_env``).
"""

from __future__ import annotations

import copy
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.licences import LicenceTerms

AdapterName = Literal[
    "http_bulk_tiles",
    "stac_static",
    "stac_api",
    "stac_series",
    "udata",
    "tiles3d",
    "overture",
    "lds_wfs",
    "local_file",
    "grid_tiles",
    "zenodo_cog",
    "ept",
    "tnm",
    "http_file",
    "cog_window",
    "arcgis_image",
    "url_cog",
    "modelled_terrain",
    "overpass",
]
Role = Literal[
    "lidar",
    "dem",
    "dsm",
    "imagery",
    "buildings",
    "buildings_3d",
    "transport",
    "water",
    "land_use",
    "land_cover",
    "infrastructure",
    "geoid",
    "building_outlines",
    "parcels",
    #: A global land-cover raster (WorldCover; ADR 0057), for the context layer.
    "land_cover_grid",
    #: Local Climate Zones (Demuzere et al. v3.0.0; ADR 0058): a check on the context labels.
    "lcz_grid",
    #: Forest type (CGLS-LC100 Collection 3; ADR 0058).
    "forest_type_grid",
    #: A time series of satellite scenes (Sentinel-2 L2A; ADR 0067): water evidence.
    "satellite_series",
    #: A building register (Swiss GWR; ADR 0076): use, storeys and construction period.
    "building_register",
    #: A canopy-height raster (Meta/WRI 1 m; ADR 0097): vegetation where there is no LiDAR.
    "canopy_height_grid",
    #: OpenStreetMap tags joined to Overture records by id (ADR 0131).
    "osm_tags",
    #: Country, subdivision and region codes of the area from OpenStreetMap (ADR 0142).
    "osm_boundaries",
    #: Natural Earth admin-1 boundaries (ADR 0144): --style auto without OSM data.
    "admin_boundaries",
    #: RESOLVE Ecoregions 2017 (ADR 0151): the scopes of the species mixes.
    "ecoregion",
    #: Trees that name their species or genus: OpenStreetMap or an inventory (ADR 0151).
    "tree_points",
]


class CredentialSpec(BaseModel):
    """How to inject a key at request time. The value is read from ``env`` only."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    env: str
    query_param: str | None = None
    header: str | None = None
    #: Put before the value in the header, e.g. ``"key "`` for the LINZ Data Service.
    header_prefix: str = ""

    @model_validator(mode="after")
    def _one_place(self) -> CredentialSpec:
        if (self.query_param is None) == (self.header is None):
            raise ValueError("credential needs exactly one of query_param or header")
        return self


class SourceDescriptor(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    adapter: AdapterName
    role: Role
    title: str
    licence: str
    #: What the licence restricts, where ``licence`` is free text the gate can't read
    #: (ADR 0105). Creative Commons ids are read without it.
    licence_terms: LicenceTerms | None = None
    attribution: str
    crs: str | None = None
    vertical_crs: str | None = None
    #: Grid spacing of the source's own data, metres (``role: dem`` sources). Prepare
    #: resamples every ground model to one grid, so the grid does not say whether the
    #: model can show a kerb (ADR 0128).
    native_res_m: float | None = None
    required: bool = True
    credential: CredentialSpec | None = None
    params: dict[str, Any] = Field(default_factory=dict)


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    description: str = ""
    aoi_id: str
    halo_m: float = 50.0
    #: Region profile (``config/regions/<id>.yml``, ADR 0039): CRS, height system, grid.
    #: Required (ADR 0079): no region is assumed.
    region: str
    sources: list[str]
    #: Per-source overrides, deep-merged onto the default descriptor.
    overrides: dict[str, dict[str, Any]] = Field(default_factory=dict)
    #: Pipeline settings for this site, deep-merged onto ``config/pipeline.yml`` when
    #: the build is given ``--profile`` (ADR 0042), e.g. ``buildings.unobserved``.
    pipeline: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _region_named(cls, data: Any) -> Any:
        """A clear message for the most likely omission (ADR 0079)."""
        if isinstance(data, dict) and not data.get("region"):
            raise ValueError(
                f"profile {data.get('id', '?')!r} has no `region:`; name one of "
                "config/regions (nz, ch, lu, us-utm12, ...). No region is assumed."
            )
        return data


class SourceConfigError(ValueError):
    pass


def _deep_merge(base: dict[str, Any], over: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def default_sources_path() -> Path:
    root = repo_root()
    if root is None:
        raise SourceConfigError("not running from a checkout; pass explicit config paths")
    return root / "config" / "sources" / "defaults.yml"


def load_descriptors(path: Path | None = None) -> dict[str, dict[str, Any]]:
    doc = _read_yaml(path or default_sources_path())
    out: dict[str, dict[str, Any]] = {}
    for raw in doc["sources"]:
        if raw["id"] in out:
            raise SourceConfigError(f"duplicate source id {raw['id']}")
        out[raw["id"]] = raw
    return out


#: The boundary source each ``--style auto`` name reads (P2-57, ADR 0142 and 0144); it
#: is added to the profile's sources when the build's style asks for it.
STYLE_SOURCES = {"auto": "osm.boundaries", "auto-naturalearth": "naturalearth.admin1_10m"}
#: The same by ``building.pack.boundaries``, for a style file with a pack per building
#: (the ``detailed`` preset, ADR 0155).
BOUNDARY_SOURCES = {"osm": "osm.boundaries", "naturalearth": "naturalearth.admin1_10m"}


#: The OpenStreetMap tags a style with building packs reads: the landmark looks (church,
#: castle, mosque, stadium; ADR 0131, 0133, 0136) match them. Without it a pack's
#: landmarks get ordinary looks.
LANDMARK_TAGS = "osm.way_tags"


def style_sources(style: str | None, detail: bool = False) -> list[str]:
    """The sources a style needs beyond the profile's: for a style with building packs
    (``--style auto``, a preset, or a file naming a pack), the OpenStreetMap tags its
    landmark looks match, and under a pack by region the boundaries it chooses by.
    ``detail``: the style as ``--detail`` will build it, with the preset's packs."""
    if style is None and not detail:
        return []
    sid = STYLE_SOURCES.get(str(style))
    if sid:
        return [sid, LANDMARK_TAGS]
    from three_dgeo_tiles.style import StyleError, load_style

    try:
        s = load_style(Path(style) if style else None, detail=detail)
    except StyleError:
        return []  # not a style this can read here; the build reports it
    if s.pack_auto:
        return [BOUNDARY_SOURCES[s.pack_boundaries], LANDMARK_TAGS]
    return [LANDMARK_TAGS] if s.pack_id is not None else []


#: ADR 0153 §2: the ground of a site whose profile names none (no LiDAR, no national
#: model). The corrected Copernicus model (ADR 0097) is chosen by naming its
#: ``model.*_dtm`` source in the profile instead.
GLOBAL_GROUND = "opengeohub.gedtm30_v1_2"


def resolve_profile(
    profile_path: Path,
    defaults_path: Path | None = None,
    user_path: Path | None = None,
    *,
    extra: Sequence[str] = (),
) -> tuple[Profile, list[SourceDescriptor]]:
    """Profile plus the fully merged descriptors it selects (defaults <- profile <- user).
    ``extra``: source ids added to the profile's (e.g. :func:`style_sources`). A profile
    that names no ground (``dem``) source takes :data:`GLOBAL_GROUND` (ADR 0153 §2)."""
    profile = Profile.model_validate(_read_yaml(profile_path))
    more = [s for s in extra if s not in profile.sources]
    if more:
        profile = profile.model_copy(update={"sources": [*profile.sources, *more]})
    raw = load_descriptors(defaults_path)
    if user_path is None:
        root = repo_root()
        candidate = root / "config" / "sources" / "user.yml" if root else None
        user_path = candidate if candidate is not None and candidate.is_file() else None
    user_over: dict[str, dict[str, Any]] = {}
    if user_path is not None and user_path.is_file():
        user_over = (_read_yaml(user_path) or {}).get("overrides", {}) or {}
    no_ground = not any(raw.get(sid, {}).get("role") == "dem" for sid in profile.sources)
    if no_ground and GLOBAL_GROUND in raw:
        profile = profile.model_copy(update={"sources": [*profile.sources, GLOBAL_GROUND]})
    descs = []
    for sid in profile.sources:
        if sid not in raw:
            raise SourceConfigError(f"profile {profile.id} names unknown source {sid}")
        merged = _deep_merge(raw[sid], profile.overrides.get(sid, {}))
        user = user_over.get(sid, {})
        if "adapter" in user and user["adapter"] != merged["adapter"]:
            merged["params"] = {}  # an adapter swap (e.g. to local_file) replaces params
        merged = _deep_merge(merged, user)
        descs.append(SourceDescriptor.model_validate(merged))
    unknown = (set(profile.overrides) | set(user_over)) - set(profile.sources)
    if unknown:
        raise SourceConfigError(f"overrides for sources not in the profile: {sorted(unknown)}")
    return profile, descs


class SourcesFile(BaseModel):
    """``defaults.yml``: the list of source descriptors."""

    model_config = ConfigDict(extra="forbid")
    sources: list[SourceDescriptor]


def sources_json_schema() -> dict[str, Any]:
    """JSON Schema for ``defaults.yml`` (descriptors) and profiles, for editors and CI."""
    schema: dict[str, Any] = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/MatthewDWilson/3DGeo-Tiles/config/sources/schema.json",
        "title": "3dgeo-tiles source configuration",
        "oneOf": [{"$ref": "#/$defs/SourcesFile"}, {"$ref": "#/$defs/Profile"}],
        "$defs": {},
    }
    for model in (SourcesFile, Profile):
        sub = model.model_json_schema(ref_template="#/$defs/{model}")
        schema["$defs"].update(sub.pop("$defs", {}))
        schema["$defs"][model.__name__] = sub
    return schema
