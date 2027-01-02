# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared test setup.

The fixtures (``tests/fixtures/kaiapoi_small``) and most synthetic tests are in New
Zealand, so the test session names the ``nz`` region explicitly. The pipeline itself has
no default region (ADR 0079); tests of other regions call ``crs.set_region``.
"""

from __future__ import annotations

import os
from collections.abc import Callable

import pytest

os.environ.setdefault("THREEDGEO_REGION", "nz")


@pytest.fixture
def need_grid() -> Callable[..., None]:
    """``need_grid()`` skips a test when the geoid grid of the region it set is not in the
    data directory; ``need_grid("ch", "lu")`` checks the grids of those regions. With
    ``THREEDGEO_REQUIRE_GRIDS`` set, as in CI, a missing grid fails the test: there the
    grids are fetched, and a test must not stop running unnoticed."""

    def check(*regions: str) -> None:
        from three_dgeo_tiles import crs
        from three_dgeo_tiles.config import proj_grid_dir

        for reg in [crs.load_region(r) for r in regions] or [crs.region()]:
            if (proj_grid_dir().expanduser() / reg.geoid_grid).is_file():
                continue
            why = f"{reg.geoid_grid} not fetched (pixi run fetch-geoid --region {reg.id})"
            if os.environ.get("THREEDGEO_REQUIRE_GRIDS"):
                pytest.fail(why)
            pytest.skip(why)

    return check
