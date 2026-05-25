# Migration bundle inventory

Source bundle: `prediction_not_on_git_2026-05-23_113019.zip`
Size: ~265 MB compressed / ~573 MB uncompressed / 647 files
Origin: `C:\Users\Chief\Documents\AI\A I\trendmashine\prediction` (Windows)
Created: 2026-05-23 11:30 +03:00

## Top-level included content

| Folder | Files | Size | Committed to git? |
|---|---:|---:|:---:|
| `datasets/` | 363 | 536.6 MB | No (gitignored) |
| `runs/` | 210 | 4.28 MB | No (gitignored) |
| `models/artifacts/` | 45 | 0.10 MB | No (gitignored) |
| `scripts/` | 8 `.pyc` | 0.11 MB | No (bytecode only) |
| `features/` | 2 `.pyc` | 0.02 MB | No (bytecode only) |
| `labels/` | 2 `.pyc` | 0.01 MB | No (bytecode only) |
| `tests/` | 2 `.pyc` | <0.01 MB | No (bytecode only) |
| `config/` | 1 (`cached_dates_297.coverage.csv`) | <0.01 MB | Yes (small reference) |
| `inputs/` | 1 (markdown universe list) | <0.01 MB | No (private) |

## Excluded raw data (32,089 files, ~827 MB)

Listed in `excluded_data_files.csv` in the bundle. These were excluded because they
were transferred separately via SSD. Structure:

```
prediction/data/
  polygon/
    README.md
    1m/<YYYY-MM-DD>/<TICKER>.parquet     # ~101 trading days observed
    daily/<YYYY-MM-DD>/<TICKER>.parquet
```

Date range observed in the manifest: **2026-01-02 → 2026-05-22** (101 trading days).
The user also has local 1-minute data for 2025 (referenced as `zip1m_2025_*` in the
model artifact names) which must be restored to the same `polygon/` layout or to a
parallel `zip1m/` layout.

## Why the bundle is not applied wholesale

The bundle contains only **compiled** Python (`.pyc`, cpython-3.14) — no `.py` source.
Applying the overlay verbatim would commit:

- Compiled bytecode that cannot be edited or reviewed.
- Hundreds of large CSVs and `.npz` model weights.
- Per-run output directories with date-stamped CSVs.

None of these belong in git. Instead, this repo provides:

1. **A fresh `prediction/` source scaffold** that follows the conventions found in the
   bundle's manifests (feature names, label classes, cutoff, file layout).
2. **A tooling layer** (`prediction/scripts/inspect_data.py`, `check_session.py`)
   that lets the user point at their locally restored data and verify schema
   compatibility before any heavy training/scoring code is reintroduced.
3. **`.gitignore` rules** so the user can safely drop their `data/`, `runs/`, and
   `models/artifacts/` directories into the repo without polluting git history.

## Reference: discovered model & run parameters (from manifests)

- Model family: `numpy_logistic_regression`
- Reference model: `zip1m_2025_full_v4_v3d05_1000`
  - Trained on 2025-01-02 → 2025-12-31 (250 days, 73,301 rows)
  - 55 features (see `README.md`)
  - Class counts: LONG_CONT=2609, NO_CONT=67394, SHORT_CONT=3298
  - L2=0.001, lr=0.05, iterations=1500
- Daily forecast cutoff: **10:00:00 America/New_York**
- Top-K target: 10 candidates/day
- Default score threshold: 0.85, default `margin_threshold`: 0.0
- Direction selection: `model_argmax` over `p_long` vs `p_short`
