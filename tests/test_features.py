
import pandas as pd
import numpy as np

from src.features import build_features


def sample_orders():

    return pd.DataFrame({
        "order_date": ["2026-01-01", "2026-01-03"],
        "actual_delivery_min": [50, 40],
        "promised_eta_min": [30, 40],
        "order_value_inr": [200, 300],
        "items_count": [2, 3],
        "delivery_distance_km": [1.5, 7.0],
        "membership_level": ["Gold", "Basic"],
        "city_tier": ["Metro", "Tier-2"],
        "cuisine_category": ["Indian", "Chinese"],
        "payment_mode": ["UPI", "Card"],
        "weather": ["Clear", "Rain"]
    })


def test_required_features_are_created():

    result = build_features(sample_orders())

    required = [
        "order_month",
        "order_dayofweek",
        "is_weekend",
        "delay_min",
        "delay_ratio",
        "value_per_item",
        "distance_band",
        "membership_level_code"
    ]

    for column in required:
        assert column in result.columns


def test_delay_calculation():

    result = build_features(sample_orders())

    assert result.loc[0, "delay_min"] == 20
    assert result.loc[1, "delay_min"] == 0


def test_delay_ratio_calculation():

    result = build_features(sample_orders())

    assert np.isclose(result.loc[0, "delay_ratio"], 20 / 30)
    assert result.loc[1, "delay_ratio"] == 0


def test_value_per_item():

    result = build_features(sample_orders())

    assert result.loc[0, "value_per_item"] == 100
    assert result.loc[1, "value_per_item"] == 100


def test_membership_mapping():

    result = build_features(sample_orders())

    assert result.loc[0, "membership_level_code"] == 2
    assert result.loc[1, "membership_level_code"] == 0


def test_distance_bands():

    result = build_features(sample_orders())

    assert result.loc[0, "distance_band"] == "Very Short"
    assert result.loc[1, "distance_band"] == "Medium"


def test_original_data_is_not_modified():

    original = sample_orders()
    original_copy = original.copy(deep=True)

    build_features(original)

    pd.testing.assert_frame_equal(original, original_copy)


def test_zero_denominators_are_handled():

    data = sample_orders()

    data.loc[0, "promised_eta_min"] = 0
    data.loc[0, "items_count"] = 0

    result = build_features(data)

    assert pd.isna(result.loc[0, "delay_ratio"])
    assert pd.isna(result.loc[0, "value_per_item"])
