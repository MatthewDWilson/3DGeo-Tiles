def test_budgets_scale_with_aoi_area() -> None:
    """ADR 0028: wall time, working disk and product size scale with the AOI's area
    above the POC's; per-process and per-GLB budgets do not."""
    from three_dgeo_tiles.qa.report import BUDGETS, budget_limits

    assert budget_limits(None) == BUDGETS
    assert budget_limits(1e6) == BUDGETS  # smaller than the POC: unchanged
    big = budget_limits(48e6)
    k = 48e6 / 5.28e6
    assert big["product_bytes"] == BUDGETS["product_bytes"] * k
    assert big["wall_time_s"] == BUDGETS["wall_time_s"] * k
    assert big["peak_rss_mb"] == BUDGETS["peak_rss_mb"]
    assert big["glb_bytes"] == BUDGETS["glb_bytes"]
