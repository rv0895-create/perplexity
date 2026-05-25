from prediction.features.schema import FEATURE_NAMES


def test_feature_count_matches_reference_model():
    # The v4 reference manifest declares 55 feature columns.
    assert len(FEATURE_NAMES) == 55


def test_feature_names_unique():
    assert len(set(FEATURE_NAMES)) == len(FEATURE_NAMES)


def test_required_anchors_present():
    # Sanity-check a handful of names that any honest re-derivation must keep.
    for must_have in ("atr14", "cutoff_px", "gap_pct", "opening_range_atr",
                      "premarket_gap_atr", "vwap_0930_0959"):
        assert must_have in FEATURE_NAMES
