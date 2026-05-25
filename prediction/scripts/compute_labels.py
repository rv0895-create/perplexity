"""Compute trend labels and the per-day base rate.

This is intentionally minimal — it shows the contract for label generation
so the user can plug in their canonical bar loader. It uses the alias-tolerant
schema loader from `prediction.data.schema`. The output CSV columns mirror the
`scores.csv` shape observed in the migration bundle (`label_*`, `target_*`).

Run:
  python -m prediction.scripts.compute_labels --start 2025-01-02 --end 2025-01-31 \
    --out runs/labels_2025_01_smoke.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterator

from prediction.config import load_settings
from prediction.data.paths import iter_bar_files, iter_date_dirs, ticker_from_file
from prediction.data.schema import inspect_file
from prediction.data.session import parse_cutoff, to_ny, SessionWindows
from prediction.labels.trend_labels import (
    BarSummary, TrendLabelConfig, classify, direction_of,
)

OUTPUT_COLUMNS = [
    "date", "ticker",
    "label_entry", "label_atr14",
    "label_term_r", "label_mfe_r", "label_mae_r",
    "target_label", "target_direction",
    "target_long", "target_short", "target_any_trend",
    "missing_1m",
]


def _date_in_range(d: str, start: str | None, end: str | None) -> bool:
    if start and d < start:
        return False
    if end and d > end:
        return False
    return True


def iter_ticker_files(root: Path, start: str | None, end: str | None) -> Iterator[tuple[str, Path]]:
    for date_dir in iter_date_dirs(root):
        if not _date_in_range(date_dir.name, start, end):
            continue
        for f in iter_bar_files(date_dir):
            yield date_dir.name, f


def summarise(path: Path, cutoff_t, atr14: float | None = None) -> BarSummary | None:
    """Build a BarSummary from a single ticker-day bar file.

    Robust to unknown column names: uses `inspect_file` for alias resolution.
    Returns None when essential fields cannot be located.
    """
    try:
        import pandas as pd  # noqa: F401  (also implicit via inspect_file)
    except ImportError:
        return None

    rep = inspect_file(path)
    if rep.error:
        return None
    cmap = rep.canonical_map
    if not all(cmap.get(k) for k in ("timestamp", "high", "low", "close")):
        return None

    import pandas as pd
    df = pd.read_parquet(path) if path.suffix.lower() == ".parquet" else pd.read_csv(path)
    ts_col = cmap["timestamp"]
    close_col = cmap["close"]
    high_col = cmap["high"]
    low_col = cmap["low"]

    df[ts_col] = pd.to_datetime(df[ts_col], utc=True, errors="coerce")
    df = df.dropna(subset=[ts_col]).sort_values(ts_col)
    if df.empty:
        return None
    df["_ny"] = df[ts_col].dt.tz_convert("America/New_York")
    df["_t"] = df["_ny"].dt.time

    pre_cutoff = df[df["_t"] < cutoff_t]
    post_cutoff = df[df["_t"] >= cutoff_t]
    if pre_cutoff.empty or post_cutoff.empty:
        return None

    entry = float(pre_cutoff.iloc[-1][close_col])
    if atr14 is None or atr14 <= 0:
        # Fallback proxy ATR: mean(high-low) over the pre-cutoff RTH window.
        rng = (pre_cutoff[high_col] - pre_cutoff[low_col]).astype(float)
        atr14 = float(rng.tail(60).mean()) if not rng.empty else 0.0
    if atr14 <= 0:
        return None

    post_close = float(post_cutoff.iloc[-1][close_col])
    post_high = float(post_cutoff[high_col].max())
    post_low = float(post_cutoff[low_col].min())
    term_r = (post_close - entry) / atr14
    mfe_r = max(post_high - entry, entry - post_low, 0.0) / atr14
    mae_r = max(entry - post_low, post_high - entry, 0.0) / atr14
    # Re-derive MFE/MAE strictly by direction for the classifier.
    mfe_up = max(post_high - entry, 0.0) / atr14
    mae_up = max(entry - post_low, 0.0) / atr14
    mfe_dn = max(entry - post_low, 0.0) / atr14
    mae_dn = max(post_high - entry, 0.0) / atr14
    if term_r >= 0:
        mfe_r, mae_r = mfe_up, mae_up
    else:
        mfe_r, mae_r = mfe_dn, mae_dn

    return BarSummary(entry=entry, atr14=atr14, term_r=term_r, mfe_r=mfe_r, mae_r=mae_r)


def main() -> int:
    settings = load_settings()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(settings.one_minute_root))
    ap.add_argument("--start", default=None, help="YYYY-MM-DD inclusive")
    ap.add_argument("--end", default=None, help="YYYY-MM-DD inclusive")
    ap.add_argument("--out", default="runs/labels_smoke.csv")
    ap.add_argument("--limit", type=int, default=0,
                    help="Stop after N (date,ticker) pairs; 0 = no limit")
    args = ap.parse_args()

    root = Path(args.root).expanduser()
    if not root.exists():
        print(f"ERROR: data root not found: {root}", file=sys.stderr)
        return 2

    cutoff = parse_cutoff(settings.cutoff_time)
    cfg = TrendLabelConfig()
    SessionWindows(cutoff=cutoff)  # validation only

    out_path = Path(args.out).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_written = 0
    counts = {"LONG_CONT": 0, "SHORT_CONT": 0, "NO_CONT": 0, "missing": 0}

    with out_path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS)
        w.writeheader()
        for date_str, path in iter_ticker_files(root, args.start, args.end):
            ticker = ticker_from_file(path)
            s = summarise(path, cutoff_t=cutoff)
            if s is None:
                counts["missing"] += 1
                w.writerow({"date": date_str, "ticker": ticker, "missing_1m": True,
                            "target_label": "NO_CONT", "target_direction": "NONE",
                            "target_long": 0, "target_short": 0, "target_any_trend": 0})
            else:
                label = classify(s, cfg)
                counts[label] += 1
                w.writerow({
                    "date": date_str, "ticker": ticker,
                    "label_entry": f"{s.entry:.4f}",
                    "label_atr14": f"{s.atr14:.6f}",
                    "label_term_r": f"{s.term_r:.4f}",
                    "label_mfe_r": f"{s.mfe_r:.4f}",
                    "label_mae_r": f"{s.mae_r:.4f}",
                    "target_label": label,
                    "target_direction": {1: "LONG", -1: "SHORT", 0: "NONE"}[direction_of(label)],
                    "target_long": int(label == "LONG_CONT"),
                    "target_short": int(label == "SHORT_CONT"),
                    "target_any_trend": int(label != "NO_CONT"),
                    "missing_1m": False,
                })
            n_written += 1
            if args.limit and n_written >= args.limit:
                break

    total = max(n_written, 1)
    print(f"wrote {n_written} rows -> {out_path}")
    print(f"base rates:")
    for k, v in counts.items():
        print(f"  {k:11s} {v:6d}  ({100.0 * v / total:.2f}%)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
