from datetime import datetime, time
from zoneinfo import ZoneInfo

from prediction.data.session import (
    SessionWindows, parse_cutoff, to_ny,
    in_premarket, in_opening_30m, in_post_cutoff,
)


def test_parse_cutoff_variants():
    assert parse_cutoff("10:00") == time(10, 0)
    assert parse_cutoff("10:00:00") == time(10, 0)
    assert parse_cutoff("9:30") == time(9, 30)


def test_to_ny_handles_naive_utc():
    naive = datetime(2025, 1, 15, 14, 30)
    ny = to_ny(naive)
    assert ny.tzinfo is not None
    assert ny.hour == 9 and ny.minute == 30  # EST


def test_session_windows():
    w = SessionWindows()
    utc = ZoneInfo("UTC")
    pre = to_ny(datetime(2025, 1, 15, 10, 0, tzinfo=utc))   # 05:00 ET
    o30 = to_ny(datetime(2025, 1, 15, 14, 45, tzinfo=utc))  # 09:45 ET
    post = to_ny(datetime(2025, 1, 15, 15, 30, tzinfo=utc)) # 10:30 ET
    assert in_premarket(pre, w)
    assert in_opening_30m(o30, w)
    assert in_post_cutoff(post, w)
    assert not in_premarket(o30, w)
