from prediction.labels.trend_labels import (
    BarSummary, TrendLabelConfig, classify, direction_of,
)


def test_classify_long_trend():
    s = BarSummary(entry=100.0, atr14=1.0, term_r=2.0, mfe_r=2.2, mae_r=0.3)
    assert classify(s) == "LONG_CONT"


def test_classify_short_trend():
    s = BarSummary(entry=100.0, atr14=1.0, term_r=-2.0, mfe_r=2.2, mae_r=0.3)
    assert classify(s) == "SHORT_CONT"


def test_classify_choppy_is_no_cont():
    # Big terminal move but huge adverse excursion -> rejected by max_mae_r.
    s = BarSummary(entry=100.0, atr14=1.0, term_r=2.0, mfe_r=2.5, mae_r=2.0)
    assert classify(s) == "NO_CONT"


def test_classify_small_move_is_no_cont():
    s = BarSummary(entry=100.0, atr14=1.0, term_r=0.4, mfe_r=0.6, mae_r=0.4)
    assert classify(s) == "NO_CONT"


def test_classify_zero_atr_safe():
    s = BarSummary(entry=100.0, atr14=0.0, term_r=2.0, mfe_r=2.5, mae_r=0.0)
    assert classify(s) == "NO_CONT"


def test_direction_of_mapping():
    assert direction_of("LONG_CONT") == 1
    assert direction_of("SHORT_CONT") == -1
    assert direction_of("NO_CONT") == 0


def test_threshold_tunable():
    s = BarSummary(entry=100.0, atr14=1.0, term_r=1.0, mfe_r=1.2, mae_r=0.3)
    assert classify(s) == "NO_CONT"
    relaxed = TrendLabelConfig(min_terminal_r_long=0.8)
    assert classify(s, relaxed) == "LONG_CONT"
