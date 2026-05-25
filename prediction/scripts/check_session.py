"""Verify session/timezone configuration without touching data.

Run:  python -m prediction.scripts.check_session
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from prediction.config import load_settings
from prediction.data.session import (
    DEFAULT_CUTOFF, NY, SessionWindows, parse_cutoff, to_ny,
    in_premarket, in_opening_30m, in_post_cutoff,
)


def main() -> int:
    s = load_settings()
    print(f"data_root           = {s.data_root}")
    print(f"polygon_api_key set = {bool(s.polygon_api_key)}")
    print(f"universe_file       = {s.universe_file}  (exists={s.universe_file.exists()})")
    print(f"cutoff_time         = {s.cutoff_time}")
    print(f"timezone            = {s.timezone}")

    cutoff = parse_cutoff(s.cutoff_time)
    print(f"\nParsed cutoff       = {cutoff} (default {DEFAULT_CUTOFF})")

    w = SessionWindows(cutoff=cutoff)
    print(f"Session windows     = premarket {w.premarket_start}..{w.rth_open}, "
          f"open30m {w.rth_open}..{w.cutoff}, post {w.cutoff}..{w.rth_close}")

    # Probe a few representative UTC timestamps and show the NY conversion.
    utc = ZoneInfo("UTC")
    probes = [
        datetime(2025, 1, 15, 9, 30, tzinfo=utc),    # 04:30 ET premarket
        datetime(2025, 1, 15, 14, 30, tzinfo=utc),   # 09:30 ET RTH open
        datetime(2025, 1, 15, 14, 59, tzinfo=utc),   # 09:59 ET opening 30m
        datetime(2025, 1, 15, 15, 0, tzinfo=utc),    # 10:00 ET cutoff
        datetime(2025, 7, 15, 13, 30, tzinfo=utc),   # 09:30 ET DST
    ]
    print(f"\n{'UTC':<25} -> {'NY':<25}  pm  o30  post")
    for utc_ts in probes:
        ny = to_ny(utc_ts)
        print(f"{utc_ts.isoformat():<25} -> {ny.isoformat():<25}  "
              f"{int(in_premarket(ny, w))}    "
              f"{int(in_opening_30m(ny, w))}    "
              f"{int(in_post_cutoff(ny, w))}")

    print(f"\nLocal NY now        = {datetime.now(NY).isoformat()}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
