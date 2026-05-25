"""Inspect a restored Polygon-style 1-minute data tree.

Reports:
  - Per-date directory counts and ticker counts.
  - Schema of a random sample of files (columns, row counts, alias resolution).
  - Whether canonical OHLCV columns can be resolved.

Run:
  python -m prediction.scripts.inspect_data --root "$TRENDMACHINE_DATA_ROOT" --sample 5
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from prediction.config import load_settings
from prediction.data.paths import iter_bar_files, iter_date_dirs, ticker_from_file
from prediction.data.schema import inspect_file


def main() -> int:
    settings = load_settings()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(settings.data_root),
                    help="Data root (defaults to $TRENDMACHINE_DATA_ROOT)")
    ap.add_argument("--subdir", default="polygon/1m",
                    help="Subdir under root containing date-partitioned bar files")
    ap.add_argument("--sample", type=int, default=3,
                    help="Files to sample for schema inspection")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    root = Path(args.root).expanduser()
    one_m = root / args.subdir
    print(f"# Data root: {root}  (exists={root.exists()})")
    print(f"# 1-min dir: {one_m}  (exists={one_m.exists()})")
    if not one_m.exists():
        print("\nERROR: 1-min directory not found. Restore data or set TRENDMACHINE_DATA_ROOT.")
        return 2

    date_dirs = list(iter_date_dirs(one_m))
    if not date_dirs:
        print("\nERROR: no YYYY-MM-DD subdirectories under the 1-min root.")
        return 3

    print(f"\n# Found {len(date_dirs)} date directories")
    print(f"# Earliest: {date_dirs[0].name}   Latest: {date_dirs[-1].name}")
    counts = [(d.name, len(iter_bar_files(d))) for d in date_dirs]
    avg_n = sum(c for _, c in counts) / len(counts)
    print(f"# Avg tickers/day: {avg_n:.1f}   "
          f"min: {min(c for _, c in counts)}   "
          f"max: {max(c for _, c in counts)}")

    # Collect a flat pool of (date_dir, file) and sample some for schema check.
    rng = random.Random(args.seed)
    pool = [f for d in date_dirs for f in iter_bar_files(d)]
    if not pool:
        print("\nERROR: directories exist but contain no parquet/csv files.")
        return 4
    sample = rng.sample(pool, k=min(args.sample, len(pool)))

    print(f"\n# Schema sample (n={len(sample)})")
    for f in sample:
        rep = inspect_file(f)
        print(f"\n-- {f.relative_to(root)}  ticker={ticker_from_file(f)}  rows={rep.n_rows}")
        if rep.error:
            print(f"   ERROR: {rep.error}")
            continue
        print(f"   columns: {rep.columns}")
        unresolved = rep.missing_canonical()
        if unresolved:
            print(f"   MISSING canonical fields: {unresolved}")
        else:
            print(f"   OK: all canonical OHLCV fields resolved -> {rep.canonical_map}")
        if rep.sample_first:
            ts = rep.canonical_map.get("timestamp")
            if ts:
                print(f"   first {ts}: {rep.sample_first.get(ts)}")
                print(f"   last  {ts}: {rep.sample_last.get(ts)}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
