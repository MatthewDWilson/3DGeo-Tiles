"""Trees two cells both give, 0.5 m apart across a seam, keep one ID (ADR 0100)."""

from three_dgeo_tiles.vegetation.stage import drop_seam_duplicates, tree_id


def test_seam_duplicates_keep_the_first_cell_in_step_order() -> None:
    # 576.25 and 575.75 both round (half to even) to 576.0
    a = {"peak_x": 576.25, "peak_y": 10.25, "x": 576.25, "y": 10.25}
    b = {"peak_x": 575.75, "peak_y": 10.25, "x": 575.75, "y": 10.25}
    c = {"peak_x": 600.25, "peak_y": 10.25, "x": 600.25, "y": 10.25}
    assert tree_id("s", a["x"], a["y"]) == tree_id("s", b["x"], b["y"])
    results = {(0, 1): {"trees": [b, c]}, (0, 0): {"trees": [a]}}
    assert drop_seam_duplicates(results, "s") == 1
    assert results[(0, 0)]["trees"] == [a]
    assert results[(0, 1)]["trees"] == [c]


def test_no_duplicates_changes_nothing() -> None:
    t = [{"x": 1.0, "y": 1.0}, {"x": 5.0, "y": 1.0}]
    results = {0: {"trees": list(t)}}
    assert drop_seam_duplicates(results, "s") == 0
    assert results[0]["trees"] == t
