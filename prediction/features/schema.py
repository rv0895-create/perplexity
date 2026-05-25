"""Canonical 55-feature schema from the reference v4 model manifest.

This is the contract that any feature builder must satisfy if it wants to
score against the bundled `zip1m_2025_full_v4_v3d05_1000_*.npz` artifacts.
"""
from __future__ import annotations

FEATURE_NAMES: tuple[str, ...] = (
    # Daily context (8)
    "daily_bars", "atr14", "prev_high", "prev_low", "prev_close",
    "prev_range", "prev_range_atr", "close_pos_20d",
    # Recent returns (5)
    "ret_1d", "ret_5d", "ret_20d", "avg_range_5d_atr", "avg_range_20d_atr",
    # Premarket (15)
    "premarket_bars", "premarket_open", "premarket_last", "premarket_high",
    "premarket_low", "premarket_range", "premarket_range_atr",
    "premarket_return", "premarket_return_atr", "premarket_gap_pct",
    "premarket_gap_atr", "premarket_volume", "premarket_dollar_volume",
    "premarket_vwap", "premarket_missing",
    # Opening 0930-0959 (23)
    "open_bars", "rth_open", "cutoff_px", "opening_high", "opening_low",
    "opening_range", "opening_range_atr", "gap_pct", "gap_atr",
    "open_return", "open_return_atr", "open_to_high_atr", "open_to_low_atr",
    "cutoff_pos_in_opening_range", "volume_0930_0959",
    "dollar_volume_0930_0959", "vwap_0930_0959", "cutoff_vwap_dist_atr",
    "green_bar_share", "body_to_range_mean", "upper_wick_share_mean",
    "lower_wick_share_mean", "opening_missing",
    # Cross-reference (4)
    "rth_open_vs_premarket_high_atr", "rth_open_vs_premarket_low_atr",
    "cutoff_vs_premarket_high_atr", "cutoff_vs_premarket_low_atr",
)

assert len(FEATURE_NAMES) == 55, f"expected 55 features, got {len(FEATURE_NAMES)}"
