# TrendMachine

US intraday directional-trend pick system. Each trading day, at the 10:00 America/New_York cutoff, select a Top-10 list of tickers with a LONG or SHORT label such that ≥4/10 develop into smooth intraday trends in the predicted direction.

> This repository contains the **source tree + small artifacts only**. Raw 1-minute price data, large feature CSVs, trained model weights (`.npz`), and per-day `runs/` outputs are intentionally **not committed**. They live on the user's local disk and are reproduced from the Polygon API.

## Status

This checkout is a clean scaffold derived from a migration bundle (`prediction_not_on_git_2026-05-23_113019.zip`) that originated on a Windows workstation. The bundle contained:

- 363 dataset CSVs (~537 MB) — **excluded from git**, see `docs/bundle_inventory.md`
- 45 model artifacts (`.npz` + manifest JSON) — **excluded from git**
- 210 per-run forecast outputs — **excluded from git**
- The `.py` source was not bundled. The Python sources here are a **fresh PoC scaffold** that reproduces the conventions discovered in the bundle's manifests (55-feature schema, 3-class labels, 10:00 NY cutoff, Polygon parquet layout).

## Layout

```
config/                    # Small text configs (universe lists, coverage CSVs)
prediction/                # The model code package
  __init__.py
  data/                    # Data IO and paths (data files themselves are gitignored)
  features/                # Feature engineering (basic_features.py)
  labels/                  # Trend label definitions (trend_labels.py)
  models/                  # Model training / scoring
  scripts/                 # CLI entrypoints (inspect data, score a day, etc.)
docs/                      # Design notes, bundle inventory
tests/                     # pytest suite
.env.example               # Copy to .env, do NOT commit secrets
```

## Quick start (VS Code terminal, macOS/Linux/WSL)

```bash
# 1. Create venv and install
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env: set POLYGON_API_KEY and TRENDMACHINE_DATA_ROOT

# 3. Smoke checks (no data needed)
python -m prediction.scripts.check_session
pytest -q

# 4. Inspect your restored 1-minute Polygon data
python -m prediction.scripts.inspect_data \
    --root "$TRENDMACHINE_DATA_ROOT" \
    --sample 5

# 5. Compute base-rate labels for a date range
python -m prediction.scripts.compute_labels \
    --start 2025-01-02 --end 2025-01-31 \
    --out runs/labels_2025_01_smoke.csv
```

## Data path expectation

`TRENDMACHINE_DATA_ROOT` must point to a directory laid out as:

```
$TRENDMACHINE_DATA_ROOT/
  polygon/
    README.md
    1m/
      2026-01-02/
        AAPL.parquet
        MSFT.parquet
        ...
    daily/
      2026-01-02/
        AAPL.parquet
        ...
```

Per-day parquet files contain 1-minute OHLCV bars. The inspector (`scripts/inspect_data.py`) is robust to unknown column names — it will report whichever schema it finds.

## Feature schema (reference, from bundle manifests)

The trained model `zip1m_2025_full_v4_v3d05_1000` used 55 named features at the 10:00 ET cutoff, grouped as:

- Daily-context (8): `daily_bars`, `atr14`, `prev_high`, `prev_low`, `prev_close`, `prev_range`, `prev_range_atr`, `close_pos_20d`
- Recent returns (5): `ret_1d`, `ret_5d`, `ret_20d`, `avg_range_5d_atr`, `avg_range_20d_atr`
- Premarket (15): `premarket_bars`, `premarket_open/last/high/low/range/range_atr/return/return_atr`, `premarket_gap_pct/gap_atr`, `premarket_volume`, `premarket_dollar_volume`, `premarket_vwap`, `premarket_missing`
- Opening 30m (RTH 0930-0959, 23): `open_bars`, `rth_open`, `cutoff_px`, `opening_high/low/range/range_atr`, `gap_pct/atr`, `open_return/_atr`, `open_to_high/low_atr`, `cutoff_pos_in_opening_range`, `volume/dollar_volume/vwap_0930_0959`, `cutoff_vwap_dist_atr`, `green_bar_share`, `body_to_range_mean`, `upper/lower_wick_share_mean`, `opening_missing`
- Cross-reference (4): `rth_open_vs_premarket_high/low_atr`, `cutoff_vs_premarket_high/low_atr`

Labels (3-class): `LONG_CONT`, `SHORT_CONT`, `NO_CONT`. The reference v4 model trained on 73,301 rows / 250 days of 2025.

See `docs/bundle_inventory.md` for the full inventory.

## Security / secrets

- `POLYGON_API_KEY` and any other secret lives **only** in `.env` (gitignored). Never commit it.
- `.env.example` is the canonical template — keep it secret-free.

## License

TBD.
