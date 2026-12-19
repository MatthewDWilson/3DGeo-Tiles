# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared test setup.

The fixtures (``tests/fixtures/kaiapoi_small``) and most synthetic tests are in New
Zealand, so the test session names the ``nz`` region explicitly. The pipeline itself has
no default region (ADR 0079); tests of other regions call ``crs.set_region``.
"""

from __future__ import annotations

import os

os.environ.setdefault("THREEDGEO_REGION", "nz")
