
import pandas as pd

from src.data import audit_orders, clean_orders


def sample_data():

    return pd.DataFrame({
        "order_id": ["ORD000001", "ORD000002", "ORD000002"],
        "customer_age": [25, None, 30],
        "restaurant_rating": [4.0, None, 3.0],
        "order_value_inr": [200, 300, 300]
    })


def test_audit_detects_duplicate_order_ids():

    report = audit_orders(sample_data())

    assert report["rows"] == 3
    assert report["columns"] == 4
    assert report["duplicate_order_ids"] == 1


def test_clean_orders_removes_duplicate_ids():

    result = clean_orders(sample_data())

    assert len(result) == 2
    assert result["order_id"].is_unique


def test_clean_orders_fills_missing_values():

    result = clean_orders(sample_data())

    assert result["customer_age"].isna().sum() == 0
    assert result["restaurant_rating"].isna().sum() == 0


def test_clean_orders_creates_outlier_column():

    result = clean_orders(sample_data())

    assert "is_outlier" in result.columns


def test_clean_orders_does_not_modify_original():

    original = sample_data()
    original_copy = original.copy(deep=True)

    clean_orders(original)

    pd.testing.assert_frame_equal(original, original_copy)
