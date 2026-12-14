# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tiles stage: product attribution covers every source a stage reads."""

from __future__ import annotations


def test_every_lock_role_a_stage_reads_is_attributed() -> None:
    """#46: a stage that reads a source (lock_roles) must credit it in the product's
    attribution (LAYER_SOURCES), or publish is blocked."""
    from three_dgeo_tiles.pipeline.build import default_pipeline
    from three_dgeo_tiles.tiles.stage import credited_roles

    credited = credited_roles()  # every layer's, even an empty one's (#52)
    for stage in default_pipeline().stages:
        assert set(stage.lock_roles) <= credited, stage.name
