# SPDX-License-Identifier: AGPL-3.0-or-later
"""The observed-over-modelled height mosaic and its seam (ADR 0145)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.prepare.mosaic import blend, seam_weight

ND = -9999.0


def _half(shape: tuple[int, int] = (20, 100)) -> np.ndarray:
    """Observed data in the left half only."""
    valid = np.zeros(shape, bool)
    valid[:, : shape[1] // 2] = True
    return valid


def test_the_weight_rises_across_the_seam_inside_the_observed_data() -> None:
    w = seam_weight(_half(), res_m=1.0, seam_m=10.0)
    row = w[10]
    assert row[60] == 0.0 and row[0] == 1.0  # outside, and deep inside
    assert 0.0 < row[49] < row[45] < row[40] <= 1.0  # rising away from the edge
    assert row[39] == 1.0


def test_observed_wins_inside_and_the_fallback_outside() -> None:
    obs = np.where(_half(), 102.0, ND)
    fb = np.full(obs.shape, 100.0)
    out, _ov, st = blend(obs, fb, ND, res_m=1.0, seam_m=10.0)
    assert out[10, 0] == 102.0 and out[10, 99] == 100.0
    assert 100.0 < out[10, 48] < 102.0  # blended at the seam, no step
    assert np.all(np.abs(np.diff(out[10])) <= 0.21 + 1e-9)
    assert st["observed_share"] == 0.5 and st["fallback_share"] == 0.5
    assert st["seam_step_median_m"] == pytest.approx(2.0)


def test_one_source_alone_is_unchanged() -> None:
    fb = np.full((5, 5), 50.0)
    out, ov, st = blend(np.full((5, 5), ND), fb, ND, 1.0, 10.0)
    assert np.array_equal(out, fb) and not ov.any() and st["seam_step_median_m"] is None
    obs = np.full((5, 5), 51.0)
    out, ov, st = blend(obs, fb, ND, 1.0, 10.0)
    assert np.array_equal(out, obs) and ov.all()


def test_a_cell_with_neither_stays_nodata() -> None:
    obs = np.full((3, 3), ND)
    fb = np.full((3, 3), ND)
    fb[0, 0] = 1.0
    out, _, _ = blend(obs, fb, ND, 1.0, 10.0)
    assert out[0, 0] == 1.0 and out[2, 2] == ND
