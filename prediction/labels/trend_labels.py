"""Trend-label skeleton.

Three-class label matching the v4 reference model:
  LONG_CONT   ticker trended cleanly UP after 10:00 cutoff to the close.
  SHORT_CONT  ticker trended cleanly DOWN after 10:00 cutoff to the close.
  NO_CONT     no smooth directional trend.

A "smooth" trend is defined heuristically: terminal R must clear a threshold
AND the adverse excursion (MAE) must stay shallow relative to favourable
excursion (MFE). The exact thresholds the user trained on are not captured
in the manifests we have access to in the bundle. This module exposes
defaults that the user can tune; the contract (column names) follows the
fields seen in the bundle's `scores.csv`:

    label_entry, label_atr14, label_term_r, label_mfe_r, label_mae_r, target_*
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

LabelClass = Literal["LONG_CONT", "SHORT_CONT", "NO_CONT"]


@dataclass(frozen=True)
class TrendLabelConfig:
    """Thresholds defining a 'smooth' intraday trend in ATR-normalised units.

    These defaults are a starting point; tune against the user's historical
    labels CSVs (e.g. `runs/<run_id>/scores.csv`) to recover the exact
    operating point of the reference model.
    """
    min_terminal_r_long: float = 1.5
    min_terminal_r_short: float = 1.5
    max_mae_r: float = 1.0
    min_mfe_to_mae: float = 1.5


@dataclass
class BarSummary:
    """Post-cutoff path summary in ATR-normalised units, signed relative to entry."""
    entry: float
    atr14: float
    term_r: float   # (close - entry) / atr14, signed
    mfe_r: float    # max favourable excursion magnitude (positive for either direction)
    mae_r: float    # max adverse excursion magnitude (positive)


def classify(summary: BarSummary, cfg: TrendLabelConfig = TrendLabelConfig()) -> LabelClass:
    """Classify a single ticker-day's post-cutoff path.

    Notes:
      - `term_r` is signed: positive => up-trend, negative => down-trend.
      - `mfe_r` and `mae_r` are unsigned magnitudes.
      - Returns NO_CONT when the path is choppy or the move is too small.
    """
    if summary.atr14 <= 0:
        return "NO_CONT"

    long_ok = (
        summary.term_r >= cfg.min_terminal_r_long
        and summary.mae_r <= cfg.max_mae_r
        and summary.mfe_r >= cfg.min_mfe_to_mae * max(summary.mae_r, 1e-6)
    )
    if long_ok:
        return "LONG_CONT"

    short_ok = (
        -summary.term_r >= cfg.min_terminal_r_short
        and summary.mae_r <= cfg.max_mae_r
        and summary.mfe_r >= cfg.min_mfe_to_mae * max(summary.mae_r, 1e-6)
    )
    if short_ok:
        return "SHORT_CONT"

    return "NO_CONT"


def direction_of(label: LabelClass) -> int:
    """+1 for LONG_CONT, -1 for SHORT_CONT, 0 for NO_CONT."""
    return {"LONG_CONT": 1, "SHORT_CONT": -1, "NO_CONT": 0}[label]
