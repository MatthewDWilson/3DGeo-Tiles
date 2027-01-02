# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plugin settings, as an extension of EDDIE's ``EnvVariable`` (plan §7 M12: this
replaces the ``Config`` contribution that EDDIE never implemented).

Values are read once, at import, like EDDIE's own. Code reads them through the
helpers below at call time, so tests can patch the class attributes.
"""

from __future__ import annotations

import os
import pathlib

from eddie.config import EnvVariable as _CoreEnvVariable

#: Where the plugin's API is mounted on the backend (EDDIE registers blueprints
#: without a prefix, so the plugin sets its own).
URL_PREFIX = "/3dgeo-tiles"


class EnvVariable(_CoreEnvVariable):  # pylint: disable=too-few-public-methods
    """EDDIE's settings plus the 3DGeo-Tiles ones."""

    #: Products, jobs and the source cache; on the shared ``/stored_data`` volume, so
    #: products survive worker restarts and the backend can serve them.
    THREEDGEO_DATA_DIR = pathlib.Path(
        _CoreEnvVariable._get_env_variable("THREEDGEO_DATA_DIR", default="/stored_data/3dgeo-tiles")
    )
    #: The core's command, in its own environment (ADR 0060).
    THREEDGEO_CLI = _CoreEnvVariable._get_env_variable(
        "THREEDGEO_CLI", default="/opt/3dgeo-tiles/bin/3dgeo-tiles"
    )
    #: The backend's URL as browsers see it, for tileset URLs in the catalogue and in
    #: job results. Unset: ``EDDIE_PUBLIC_URL`` + ``/api`` behind an ingress, else
    #: ``BACKEND_HOST:BACKEND_PORT`` (the values Terria is given), else localhost:5000.
    THREEDGEO_PUBLIC_URL = (
        _CoreEnvVariable._get_env_variable("THREEDGEO_PUBLIC_URL", allow_empty=True) or ""
    ).rstrip("/")
    #: Default source profile and style for WPS requests (registered IDs).
    THREEDGEO_DEFAULT_PROFILE = _CoreEnvVariable._get_env_variable(
        "THREEDGEO_DEFAULT_PROFILE", default="nz-poc"
    )
    #: Parallel workers inside one build; empty lets the core decide.
    THREEDGEO_BUILD_WORKERS = (
        _CoreEnvVariable._get_env_variable("THREEDGEO_BUILD_WORKERS", allow_empty=True) or ""
    )
    #: A build that runs longer than this (seconds) is stopped and fails.
    THREEDGEO_BUILD_TIMEOUT = int(
        _CoreEnvVariable._get_env_variable("THREEDGEO_BUILD_TIMEOUT", default="14400")
    )
    #: Seconds the Terria catalogue group is cached for.
    THREEDGEO_CATALOG_TTL = float(
        _CoreEnvVariable._get_env_variable("THREEDGEO_CATALOG_TTL", default="30")
    )


def data_dir() -> pathlib.Path:
    return pathlib.Path(EnvVariable.THREEDGEO_DATA_DIR)


def products_dir() -> pathlib.Path:
    return data_dir() / "products"


def jobs_dir() -> pathlib.Path:
    return data_dir() / "eddie-jobs"


def public_url() -> str:
    """Base URL of the backend as browsers see it, without a trailing slash."""
    if EnvVariable.THREEDGEO_PUBLIC_URL:
        return EnvVariable.THREEDGEO_PUBLIC_URL
    eddie_public = getattr(EnvVariable, "EDDIE_PUBLIC_URL", "")
    if eddie_public:
        return f"{eddie_public}/api"
    host = os.environ.get("BACKEND_HOST", "").strip().rstrip("/") or "http://localhost"
    if "://" not in host:
        host = f"http://{host}"
    port = os.environ.get("BACKEND_PORT", "").strip() or "5000"
    return f"{host}:{port}"


def plugin_url(path: str = "") -> str:
    """Absolute URL of a plugin route, e.g. ``plugin_url("/products/x/tileset.json")``."""
    return f"{public_url()}{URL_PREFIX}{path}"
