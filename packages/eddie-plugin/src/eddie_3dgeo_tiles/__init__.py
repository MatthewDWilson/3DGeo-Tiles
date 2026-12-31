# SPDX-License-Identifier: AGPL-3.0-or-later
"""EDDIE v5 plugin for 3DGeo-Tiles (plan §7 M12, ADR 0060).

EDDIE imports this package through the ``eddie.plugins`` entry point and then its
optional contributions as submodules: :mod:`.tasks` (the Celery build task),
:mod:`.blueprint` (routes under ``/3dgeo-tiles``), :mod:`.processes` (the WPS process
``3dgeo_tiles.build``) and :mod:`.catalog` (a Terria group of published products).
Importing the package itself has no side effects.
"""

__version__ = "0.288.10"
